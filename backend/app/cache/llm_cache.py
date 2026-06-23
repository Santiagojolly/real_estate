import hashlib
import time
from app.core.local_db import get_connection

CACHE_EXPIRY_SECONDS = 86400  # 24 Hours

def _hash_prompt(prompt: str) -> str:
    """Generate SHA-256 hash of prompt string."""
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()

def get_cached_response(prompt: str) -> dict:
    """
    Check if a cached response exists for the prompt and is not expired.
    Returns:
        dict: {"response": str, "provider": str} if hit, else None
    """
    prompt_hash = _hash_prompt(prompt)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT response, provider, timestamp FROM llm_cache WHERE prompt_hash = ?",
            (prompt_hash,)
        )
        row = cursor.fetchone()
        if row:
            cached_response, provider, timestamp = row["response"], row["provider"], row["timestamp"]
            current_time = time.time()
            if current_time - timestamp < CACHE_EXPIRY_SECONDS:
                print(f"[LLM CACHE] Hit for prompt ({prompt_hash[:8]}...) from provider '{provider}'")
                return {"response": cached_response, "provider": provider}
            else:
                # Expired, clean up
                print(f"[LLM CACHE] Expired cache for prompt ({prompt_hash[:8]}...)")
                cursor.execute("DELETE FROM llm_cache WHERE prompt_hash = ?", (prompt_hash,))
                conn.commit()
    except Exception as e:
        print(f"[LLM CACHE] Read failed: {e}")
    finally:
        conn.close()
    return None

def set_cached_response(prompt: str, provider: str, response: str):
    """Store the response and provider in the SQLite cache."""
    prompt_hash = _hash_prompt(prompt)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT OR REPLACE INTO llm_cache (prompt_hash, provider, response, timestamp)
            VALUES (?, ?, ?, ?)
            """,
            (prompt_hash, provider, response, time.time())
        )
        conn.commit()
        print(f"[LLM CACHE] Stored prompt ({prompt_hash[:8]}...) for provider '{provider}'")
    except Exception as e:
        print(f"[LLM CACHE] Write failed: {e}")
    finally:
        conn.close()
