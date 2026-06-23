"""
openrouter_client.py
────────────────────
OpenRouter API client — the global safety net / final fallback.
Uses the OpenAI-compatible SDK pointed at https://openrouter.ai/api/v1.
Falls back to `openrouter/auto` which lets OpenRouter pick the best
available model automatically.
"""

import os
import time
from openai import OpenAI, RateLimitError, APITimeoutError, APIConnectionError

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL   = os.getenv("OPENROUTER_MODEL", "openrouter/auto")
OPENROUTER_BASE    = "https://openrouter.ai/api/v1"

# System prompt used across all LAIS tasks
SYSTEM_PROMPT = (
    "You are an expert land acquisition and real-estate investment analyst "
    "specialising in Kerala, India. Provide precise, factual, actionable answers."
)

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not OPENROUTER_API_KEY:
            raise ValueError("[OPENROUTER] OPENROUTER_API_KEY is not set.")
        _client = OpenAI(
            base_url=OPENROUTER_BASE,
            api_key=OPENROUTER_API_KEY,
            timeout=5.0,
            default_headers={
                "HTTP-Referer": "https://lais.app",
                "X-Title": "LAIS - Land Acquisition Intelligence System",
            },
        )
    return _client


def _is_rate_limit(err: Exception) -> bool:
    s = str(err).lower()
    return "429" in str(err) or "rate" in s or "too many requests" in s or "limit" in s


def generate_openrouter(
    prompt: str,
    response_format: str = "text",
    model: str | None = None,
    max_retries: int = 0,
) -> dict:
    """
    Send a prompt to OpenRouter with exponential-backoff retry.

    Args:
        prompt:          The user prompt.
        response_format: "text" or "json"
        model:           Override the default openrouter/auto model.
        max_retries:     Number of retries after transient failures.

    Returns:
        dict with keys: response (str), prompt_tokens (int), completion_tokens (int)
    """
    client = _get_client()
    chosen_model = model or OPENROUTER_MODEL

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": prompt},
    ]

    extra_body: dict = {}
    if response_format == "json":
        extra_body["response_format"] = {"type": "json_object"}

    for attempt in range(max_retries + 1):
        try:
            print(f"[OPENROUTER] Attempt {attempt + 1}/{max_retries + 1} | model={chosen_model}")
            resp = client.chat.completions.create(
                model=chosen_model,
                messages=messages,
                temperature=0.2,
                extra_body=extra_body if extra_body else None,
            )
            text = resp.choices[0].message.content or ""
            usage = resp.usage
            return {
                "response":          text,
                "prompt_tokens":     usage.prompt_tokens     if usage else len(prompt) // 4,
                "completion_tokens": usage.completion_tokens if usage else len(text)   // 4,
            }

        except (RateLimitError, APITimeoutError, APIConnectionError) as e:
            sleep_time = 2 ** (attempt + 1)   # 2 → 4 → 8 s
            print(f"[OPENROUTER] Transient error ({type(e).__name__}): {e}. "
                  f"Retrying in {sleep_time}s...")
            if attempt == max_retries:
                raise
            time.sleep(sleep_time)

        except Exception as e:
            sleep_time = 2 ** attempt
            if _is_rate_limit(e):
                sleep_time = 2 ** (attempt + 1)
            print(f"[OPENROUTER] Attempt {attempt + 1} failed: {e}. "
                  f"Retrying in {sleep_time}s...")
            if attempt == max_retries:
                raise
            time.sleep(sleep_time)

    raise RuntimeError("[OPENROUTER] All retries exhausted.")


# ── Convenience wrappers (mirrors gemini / deepseek API surface) ────────────

def generate(prompt: str, **kwargs) -> dict:
    return generate_openrouter(prompt, **kwargs)


def chat(messages: list[dict], model: str | None = None) -> str:
    """Multi-turn chat interface."""
    client = _get_client()
    chosen_model = model or OPENROUTER_MODEL
    resp = client.chat.completions.create(
        model=chosen_model,
        messages=messages,
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""


def analyze(prompt: str) -> str:
    return generate_openrouter(prompt, response_format="text")["response"]


def summarize(prompt: str) -> str:
    return generate_openrouter(
        f"Summarize the following concisely:\n\n{prompt}",
        response_format="text"
    )["response"]


def extract_json(prompt: str) -> str:
    return generate_openrouter(prompt, response_format="json")["response"]
