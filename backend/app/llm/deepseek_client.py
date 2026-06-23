"""
deepseek_client.py
──────────────────
DeepSeek API client via NVIDIA NIM gateway.
Primary provider for: analysis, recommendation, acquisition, roi_analysis, risk_analysis.

Retry policy (within this client):
  - 429 / rate-limit → immediately raise to trigger router's provider switch
  - timeout / network → retry up to MAX_RETRIES with exponential backoff
  - model not available → switch to FALLBACK_MODEL, then retry
"""

import os
import time
from openai import OpenAI, RateLimitError, APITimeoutError, APIConnectionError

# Prefer DEEPSEEK_API_KEY; fall back to legacy NVIDIA_API_KEY
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY") or os.getenv("NVIDIA_API_KEY", "")
MODEL_NAME       = os.getenv("DEEPSEEK_MODEL", "deepseek-ai/deepseek-v4-pro")
FALLBACK_MODEL   = "deepseek-ai/deepseek-v4-flash"
MAX_RETRIES      = 1

SYSTEM_PROMPT = (
    "You are an expert land acquisition and infrastructure investment analyst "
    "specialising in Kerala, India. Provide precise, factual, actionable answers."
)

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not DEEPSEEK_API_KEY:
            raise ValueError("[DEEPSEEK] DEEPSEEK_API_KEY (or NVIDIA_API_KEY) is not set.")
        _client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=DEEPSEEK_API_KEY,
            timeout=5.0,
        )
    return _client


def _is_rate_limit(err: Exception) -> bool:
    s = str(err).lower()
    return "429" in str(err) or "rate" in s or "too many requests" in s or "limit" in s or "quota" in s


def generate_deepseek(prompt: str) -> dict:
    """
    Call DeepSeek (via NVIDIA NIM) with automatic retry and model fallback.

    Returns:
        dict: {response, prompt_tokens, completion_tokens}

    Raises immediately on 429 so the LLM Router can switch providers instantly.
    """
    client = _get_client()
    current_model = MODEL_NAME

    for attempt in range(MAX_RETRIES):
        try:
            print(f"[DEEPSEEK] Attempt {attempt + 1}/{MAX_RETRIES} | model={current_model}")
            resp = client.chat.completions.create(
                model=current_model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": prompt},
                ],
                temperature=0.2,
            )
            text  = resp.choices[0].message.content or ""
            usage = resp.usage
            return {
                "response":          text,
                "prompt_tokens":     usage.prompt_tokens     if usage else len(prompt) // 4,
                "completion_tokens": usage.completion_tokens if usage else len(text)   // 4,
            }

        except (RateLimitError, Exception) as e:
            if _is_rate_limit(e):
                print(f"[DEEPSEEK] Rate limited (429) — raising immediately for router fallback")
                raise   # Let router switch to Gemini right away

            # Model-specific error — try the flash variant once
            err_str = str(e)
            if "model" in err_str.lower() and current_model == MODEL_NAME:
                print(f"[DEEPSEEK] Model '{current_model}' unavailable. Switching to '{FALLBACK_MODEL}'.")
                current_model = FALLBACK_MODEL
                continue   # immediate retry with new model, no sleep

            sleep = [2, 4, 8][min(attempt, 2)]
            print(f"[DEEPSEEK] Attempt {attempt + 1} failed: {e}. Retrying in {sleep}s...")
            if attempt == MAX_RETRIES - 1:
                raise
            time.sleep(sleep)

    raise RuntimeError("[DEEPSEEK] All retries exhausted.")
