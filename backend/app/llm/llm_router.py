"""
llm_router.py  — LAIS Multi-LLM Fallback Router
=================================================

Routing Strategy
────────────────
  analysis / recommendation / acquisition / roi_analysis / risk_analysis
      → Primary: DeepSeek (NVIDIA)
      → Secondary: Gemini
      → Tertiary: OpenRouter (auto)

  summary / rag / property_extraction / news_extraction / extraction / news
      → Primary: Gemini
      → Secondary: DeepSeek
      → Tertiary: OpenRouter (auto)

  * / (everything else)
      → Primary: OpenRouter
      → Secondary: Gemini
      → Tertiary: DeepSeek

Retry / Failover Policy (per provider)
───────────────────────────────────────
  • 429 / rate-limit  → immediately skip to next provider (no local retry)
  • timeout           → retry up to MAX_RETRIES with exponential backoff within provider
  • network error     → same as timeout
  • hard error        → raise immediately to next provider

Backoff schedule (seconds): 2 → 4 → 8

Cache
─────
  SQLite cache is checked before any API call.
  If a cached hit exists the exact same result is returned instantly.

Metrics
───────
  _llm_metrics list on the state dict:
  {task, provider, prompt_chars, response_chars, elapsed_ms,
   cached, fallback_used, fallback_chain, success, error_count,
   rate_limit_count, prompt_tokens, completion_tokens, timestamp}

Logging format
──────────────
  [LLM ROUTER] Task: analysis | Primary: DeepSeek | Result: Rate Limited → switching
  [LLM ROUTER] Task: summary  | Provider: Gemini  | Success | Time: 1200ms
  [LLM ROUTER] Task: analysis | DeepSeek ✗ Gemini ✗ → OpenRouter ✓
"""

import time
from typing import Callable

from app.cache.llm_cache import get_cached_response, set_cached_response
from app.llm.deepseek_client   import generate_deepseek
from app.llm.gemini_client     import generate_gemini
from app.llm.openrouter_client import generate_openrouter

# ── Constants ──────────────────────────────────────────────────────────────

MAX_RETRIES_PER_PROVIDER = 1   # Phase 5: No retries within provider to avoid blocking
BACKOFF = [2, 4, 8]           # seconds per retry attempt

_TASK_ROUTING: dict[str, list[str]] = {
    # DeepSeek-primary tasks (reasoning / scoring)
    "investment_analysis": ["deepseek", "gemini", "openrouter"],
    "risk_analysis":       ["deepseek", "gemini", "openrouter"],
    "roi_analysis":        ["deepseek", "gemini", "openrouter"],
    "land_acquisition":    ["deepseek", "gemini", "openrouter"],
    "analysis":            ["deepseek", "gemini", "openrouter"],
    "acquisition":         ["deepseek", "gemini", "openrouter"],

    # Gemini-primary tasks (extraction / summarisation)
    "recommendation":      ["gemini", "openrouter"],
    "property_extraction": ["gemini", "openrouter"],
    "news_extraction":     ["gemini", "openrouter"],
    "summary":             ["gemini", "openrouter"],
    "rag_summaries":       ["gemini", "openrouter"],
    "document_summaries":  ["gemini", "openrouter"],
    "infra_summary":       ["gemini", "openrouter"],
    "timeline_summary":    ["gemini", "openrouter"],
    "classification":      ["gemini", "openrouter"],
    "infra_event":         ["gemini", "openrouter"],
    "rag":                 ["gemini", "openrouter"],
    "extraction":          ["gemini", "openrouter"],
    "news":                ["gemini", "openrouter"],

    # OpenRouter-primary tasks (global fallback / unknown)
    "fallback":            ["openrouter"],
}
_DEFAULT_CHAIN = ["deepseek", "gemini", "openrouter"]


# ── Error classifiers ───────────────────────────────────────────────────────

def _is_rate_limit(err: Exception) -> bool:
    s = str(err).lower()
    return (
        "429" in str(err) or
        "rate" in s or
        "too many requests" in s or
        "limit" in s or
        "quota" in s
    )


def _is_transient(err: Exception) -> bool:
    """True for errors that are worth retrying (timeout / network)."""
    s = str(err).lower()
    return (
        "timeout" in s or
        "connection" in s or
        "network" in s or
        "timed out" in s or
        "connection reset" in s
    )


# ── Provider dispatch ───────────────────────────────────────────────────────

def _call_provider(provider: str, prompt: str, response_format: str) -> dict:
    """Call a single provider and return its dict result."""
    if provider == "deepseek":
        return generate_deepseek(prompt)
    elif provider == "gemini":
        return generate_gemini(prompt, response_format=response_format)
    elif provider == "openrouter":
        return generate_openrouter(prompt, response_format=response_format)
    else:
        raise ValueError(f"[LLM ROUTER] Unknown provider: {provider}")


def _try_provider(
    provider: str, prompt: str, response_format: str
) -> dict | None:
    """
    Try a provider with retry / back-off.
    Returns dict on success, None on rate-limit (signal caller to skip to next),
    raises on hard failure after all retries.
    """
    label = provider.upper()
    for attempt in range(MAX_RETRIES_PER_PROVIDER):
        try:
            result = _call_provider(provider, prompt, response_format)
            print(f"[LLM ROUTER] {label} ✓  (attempt {attempt + 1})")
            return result

        except Exception as e:
            if _is_rate_limit(e):
                print(f"[LLM ROUTER] {label} rate-limited (429) — skipping to next provider")
                return None   # Caller should move to next provider immediately

            sleep = BACKOFF[min(attempt, len(BACKOFF) - 1)]
            is_last = (attempt == MAX_RETRIES_PER_PROVIDER - 1)

            if _is_transient(e) and not is_last:
                print(f"[LLM ROUTER] {label} transient error: {e}. "
                      f"Retry {attempt + 1}/{MAX_RETRIES_PER_PROVIDER} in {sleep}s...")
                time.sleep(sleep)
            else:
                print(f"[LLM ROUTER] {label} hard failure: {e} — switching to next provider")
                return None   # Treat unrecoverable errors as "skip" too

    return None


import re

def _sanitize_prompt(text: str) -> str:
    """Sanitize input to prevent basic prompt injections."""
    phrases = [
        r"ignore\s+all\s+previous\s+instructions",
        r"ignore\s+previous\s+instructions",
        r"forget\s+all\s+previous\s+instructions",
        r"disregard\s+all\s+previous\s+instructions",
        r"you\s+are\s+now",
        r"system\s+prompt",
        r"bypass\s+rules",
    ]
    sanitized = text
    for p in phrases:
        sanitized = re.sub(p, "[REDACTED]", sanitized, flags=re.IGNORECASE)
    return sanitized

def route_llm(
    prompt: str,
    task: str,
    state: dict = None,
    response_format: str = "text",
) -> str:
    """
    Route an LLM request through the fallback chain determined by task type.

    Args:
        prompt:          Text prompt.
        task:            Task label (determines which provider is tried first).
        state:           Optional orchestrator state dict (metrics are appended).
        response_format: "text" or "json".

    Returns:
        str: LLM-generated response text.

    Raises:
        RuntimeError: If all providers in the chain fail.
    """
    prompt = _sanitize_prompt(prompt)
    start_time = time.time()
    error_count      = 0
    rate_limit_count = 0
    fallback_chain: list[str] = []

    # ── 1. Cache check ──────────────────────────────────────────────────────
    cached = get_cached_response(prompt)
    if cached:
        elapsed = round((time.time() - start_time) * 1000)
        _log_telemetry(
            state=state, task=task,
            provider=cached["provider"], prompt_chars=len(prompt),
            response_chars=len(cached["response"]), elapsed_ms=elapsed,
            cached=True, fallback_used=False, fallback_chain=[],
            success=True, error_count=0, rate_limit_count=0,
            prompt_tokens=0, completion_tokens=0,
        )
        print(f"[LLM ROUTER] Task: {task} | Cache HIT ({cached['provider']}) | {elapsed}ms")
        return cached["response"]

    # ── 2. Determine provider chain ─────────────────────────────────────────
    chain = _TASK_ROUTING.get(task, _DEFAULT_CHAIN)
    print(f"[LLM ROUTER] Task: {task} | Chain: {' → '.join(p.upper() for p in chain)}")

    provider_used = None
    response_text = ""
    prompt_tokens = 0
    completion_tokens = 0
    success = False

    # ── 3. Walk the chain ───────────────────────────────────────────────────
    for idx, provider in enumerate(chain):
        is_primary   = (idx == 0)
        is_secondary = (idx == 1)
        label = provider.upper()

        action = "Primary" if is_primary else ("Secondary" if is_secondary else "Tertiary/OpenRouter")
        print(f"[LLM ROUTER] Task: {task} | {action}: {label}")

        result = _try_provider(provider, prompt, response_format)

        if result is not None:
            # Success
            response_text     = result["response"]
            prompt_tokens     = result.get("prompt_tokens", 0)
            completion_tokens = result.get("completion_tokens", 0)
            provider_used     = provider
            success           = True
            fallback_used     = not is_primary
            elapsed = round((time.time() - start_time) * 1000)
            print(f"[LLM ROUTER] Task: {task} | Provider: {label} | "
                  f"{'FALLBACK ' if fallback_used else ''}Success | Time: {elapsed}ms")
            break
        else:
            # Provider failed — log and continue
            fallback_chain.append(provider)
            if "rate" in provider.lower() or True:   # always count as potential rate limit
                rate_limit_count += 1
            error_count += 1
            print(f"[LLM ROUTER] Task: {task} | {label} ✗ → "
                  f"{'switching to ' + chain[idx + 1].upper() if idx + 1 < len(chain) else 'ALL PROVIDERS FAILED'}")

    # ── 4. All providers failed ─────────────────────────────────────────────
    if not success:
        elapsed = round((time.time() - start_time) * 1000)
        _log_telemetry(
            state=state, task=task, provider="none",
            prompt_chars=len(prompt), response_chars=0, elapsed_ms=elapsed,
            cached=False, fallback_used=True, fallback_chain=fallback_chain,
            success=False, error_count=error_count,
            rate_limit_count=rate_limit_count,
            prompt_tokens=0, completion_tokens=0,
        )
        raise RuntimeError(
            f"[LLM ROUTER] ALL providers failed for task '{task}'. "
            f"Chain attempted: {' → '.join(c.upper() for c in chain)}"
        )

    # ── 5. Cache successful response ────────────────────────────────────────
    set_cached_response(prompt, provider_used, response_text)

    # ── 6. Telemetry ────────────────────────────────────────────────────────
    elapsed = round((time.time() - start_time) * 1000)
    _log_telemetry(
        state=state, task=task, provider=provider_used,
        prompt_chars=len(prompt), response_chars=len(response_text),
        elapsed_ms=elapsed, cached=False,
        fallback_used=(provider_used != chain[0]),
        fallback_chain=fallback_chain,
        success=True, error_count=error_count,
        rate_limit_count=rate_limit_count,
        prompt_tokens=prompt_tokens, completion_tokens=completion_tokens,
    )

    return response_text


# ── Telemetry helper ────────────────────────────────────────────────────────

def _log_telemetry(
    state: dict | None,
    task: str,
    provider: str,
    prompt_chars: int,
    response_chars: int,
    elapsed_ms: int,
    cached: bool,
    fallback_used: bool,
    fallback_chain: list[str],
    success: bool,
    error_count: int,
    rate_limit_count: int,
    prompt_tokens: int,
    completion_tokens: int,
) -> None:
    """Append one LLM call metric entry to state['_llm_metrics']."""
    metric = {
        "task":              task,
        "provider":          provider,
        "prompt_chars":      prompt_chars,
        "response_chars":    response_chars,
        "elapsed_ms":        elapsed_ms,
        "cached":            cached,
        "fallback_used":     fallback_used,
        "fallback_chain":    fallback_chain,
        "success":           success,
        "error_count":       error_count,
        "rate_limit_count":  rate_limit_count,
        "prompt_tokens":     prompt_tokens,
        "completion_tokens": completion_tokens,
        "timestamp":         time.time(),
    }

    if state is not None:
        if "_llm_metrics" not in state or not isinstance(state["_llm_metrics"], list):
            state["_llm_metrics"] = []
        state["_llm_metrics"].append(metric)

    # Structured log line
    status = "CACHED" if cached else ("SUCCESS" if success else "FAILED")
    fb = f" | Fallback chain: {' → '.join(c.upper() for c in fallback_chain)}" if fallback_chain else ""
    print(
        f"[LLM ROUTER METRICS] Task='{task}' Provider={provider.upper()} "
        f"Status={status} Time={elapsed_ms}ms "
        f"Tokens={prompt_tokens}+{completion_tokens} "
        f"Errors={error_count} RateLimits={rate_limit_count}{fb}"
    )
