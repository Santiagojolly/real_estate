"""
gemini_client.py
────────────────
Google Gemini API client (REST).
Primary provider for: summary, rag, property_extraction, news_extraction.

Retry policy:
  - 429 → raise immediately (router switches to DeepSeek or OpenRouter)
  - other HTTP errors / network issues → retry with backoff
"""

import os
import time
import requests

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL   = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
_BASE_URL      = "https://generativelanguage.googleapis.com/v1beta/models"
MAX_RETRIES    = 1


def _endpoint() -> str:
    return f"{_BASE_URL}/{GEMINI_MODEL}:generateContent"


def _is_rate_limit(status_code: int, text: str) -> bool:
    s = text.lower()
    return status_code == 429 or "rate" in s or "too many requests" in s or "quota" in s


def generate_gemini(prompt: str, response_format: str = "text") -> dict:
    """
    Call Gemini via REST API with retry / backoff.

    Args:
        prompt:          User prompt.
        response_format: "text" or "json" (sets responseMimeType).

    Returns:
        dict: {response, prompt_tokens, completion_tokens}

    Raises immediately on 429 so the LLM Router can switch providers instantly.
    """
    if not GEMINI_API_KEY:
        raise ValueError("[GEMINI] GEMINI_API_KEY is not set.")

    url     = f"{_endpoint()}?key={GEMINI_API_KEY}"
    headers = {"Content-Type": "application/json"}

    gen_config: dict = {"temperature": 0.2}
    if response_format == "json":
        gen_config["responseMimeType"] = "application/json"

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": gen_config,
    }

    for attempt in range(MAX_RETRIES):
        try:
            print(f"[GEMINI] Attempt {attempt + 1}/{MAX_RETRIES}")
            resp = requests.post(url, headers=headers, json=payload, timeout=5.0)

            if _is_rate_limit(resp.status_code, resp.text):
                print(f"[GEMINI] Rate limited (429) — raising immediately for router fallback")
                raise Exception(f"HTTP 429: Rate Limit — {resp.text[:200]}")

            if resp.status_code != 200:
                raise Exception(f"HTTP {resp.status_code}: {resp.text[:300]}")

            data       = resp.json()
            candidates = data.get("candidates", [])
            if not candidates:
                raise Exception(f"Empty candidates: {data}")

            parts = candidates[0].get("content", {}).get("parts", [])
            if not parts:
                raise Exception(f"Empty parts in candidate: {candidates[0]}")

            text  = parts[0].get("text", "")
            usage = data.get("usageMetadata", {})
            return {
                "response":          text,
                "prompt_tokens":     usage.get("promptTokenCount",     len(prompt) // 4),
                "completion_tokens": usage.get("candidatesTokenCount", len(text)   // 4),
            }

        except Exception as e:
            err_str = str(e)
            # Re-raise 429 immediately — don't sleep
            if "429" in err_str or "rate limit" in err_str.lower():
                raise

            sleep = [2, 4, 8][min(attempt, 2)]
            print(f"[GEMINI] Attempt {attempt + 1} failed: {e}. Retrying in {sleep}s...")
            if attempt == MAX_RETRIES - 1:
                raise
            time.sleep(sleep)

    raise RuntimeError("[GEMINI] All retries exhausted.")
