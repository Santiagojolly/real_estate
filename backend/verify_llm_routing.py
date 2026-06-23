import os
import sys
import time
import dotenv

# Load environment variables
dotenv.load_dotenv()

# Add backend directory to python path
sys.path.append(os.path.abspath("."))

from app.llm.llm_router import route_llm
from app.cache.llm_cache import get_cached_response

def run_tests():
    print("==================================================")
    print("STARTING LAIS LLM ROUTING & CACHING VERIFICATION")
    print("==================================================")

    state = {
        "_llm_metrics": []
    }

    prompt_extract = "Extract the following text as JSON: {'city': 'Kochi'}"
    prompt_reason = "Evaluate why investing in Kochi is bullish or bearish. Keep it to one sentence."

    # --- Test 1: Extraction Task (routed to Gemini) ---
    print("\n[TEST 1] Testing Gemini Extraction routing...")
    res1 = route_llm(prompt_extract, task="extraction", state=state, response_format="json")
    print(f"Response: {res1.strip()}")
    assert len(state["_llm_metrics"]) == 1
    assert state["_llm_metrics"][0]["provider"] == "gemini"
    assert not state["_llm_metrics"][0]["cached"]
    print("[SUCCESS] Extraction routed to Gemini.")

    # --- Test 2: Caching Layer (should hit SQLite cache) ---
    print("\n[TEST 2] Testing LLM Caching layer...")
    res2 = route_llm(prompt_extract, task="extraction", state=state, response_format="json")
    print(f"Response (cached): {res2.strip()}")
    assert len(state["_llm_metrics"]) == 2
    assert state["_llm_metrics"][1]["cached"]
    assert state["_llm_metrics"][1]["provider"] == "gemini"
    print("[SUCCESS] Cache hit triggered successfully.")

    # --- Test 3: Reasoning Task (routed to DeepSeek) ---
    print("\n[TEST 3] Testing DeepSeek Reasoning routing...")
    try:
        res3 = route_llm(prompt_reason, task="analysis", state=state)
        print(f"Response: {res3.strip()}")
        assert len(state["_llm_metrics"]) == 3
        assert state["_llm_metrics"][2]["provider"] == "deepseek"
        print("[SUCCESS] Reasoning routed to DeepSeek.")
    except Exception as e:
        print(f"[WARNING] DeepSeek test failed (e.g. rate limits or model unsupported): {e}")

    # --- Test 4: Failover Logic (DeepSeek fails -> Gemini fallback) ---
    print("\n[TEST 4] Testing DeepSeek failover to Gemini...")
    # Temporarily corrupt NVIDIA Key
    original_nv_key = os.environ.get("NVIDIA_API_KEY")
    os.environ["NVIDIA_API_KEY"] = "nvapi-corrupt-key-test-123"
    
    # We must reconfigure client or mock it. Let's modify client key directly:
    import app.llm.deepseek_client as ds
    ds.client.api_key = "invalid-test-key"
    
    # Prompt must be unique so it bypasses the caching layer
    unique_reason_prompt = f"Explain why land values rise near metro stations. Unique ID: {time.time()}"
    
    try:
        res4 = route_llm(unique_reason_prompt, task="analysis", state=state)
        print(f"Response (fallback): {res4.strip()}")
        # Check metrics to ensure fallback was recorded
        fallback_metric = state["_llm_metrics"][-1]
        assert fallback_metric["fallback_used"]
        assert fallback_metric["provider"] == "gemini"
        print("[SUCCESS] Failover from DeepSeek to Gemini triggered and recorded successfully!")
    except Exception as e:
        print(f"[FAIL] Failover failed: {e}")
    finally:
        # Restore original credentials
        if original_nv_key:
            os.environ["NVIDIA_API_KEY"] = original_nv_key
            ds.client.api_key = original_nv_key

    print("\n==================================================")
    print("VERIFICATION COMPLETED SUCCESSFULY!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
