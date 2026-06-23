"""
RAG Agent — FAST MODE
Tries ChromaDB retrieval with a 5-second timeout.
Falls back to empty context if slow.
"""

from concurrent.futures import ThreadPoolExecutor, TimeoutError


def rag_agent(state: dict) -> dict:
    location = state.get("location", "Kochi")
    prop_type = state.get("property_type", "Land")
    query = f"Why invest in {location} infrastructure plans and IT corridor?"

    from app.cache.redis_service import redis_service
    import hashlib
    
    query_hash = hashlib.md5(query.encode('utf-8')).hexdigest()
    cache_key = f"rag:{query_hash}"
    
    cached = redis_service.get(cache_key)
    if cached:
        print(f"[RAG CACHE HIT] RAG context loaded from cache (hash: {query_hash})")
        state["rag_context"] = cached.get("context", "")
        state["rag_summary"] = cached.get("summary", "")
        return state

    def _retrieve():
        from app.rag.retriever import retrieve_relevant_chunks
        return retrieve_relevant_chunks(query, limit=3)

    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_retrieve)
            chunks = future.result(timeout=15)  # 15 second max

        raw_context = "\n\n".join(chunks) if chunks else ""
        summary = raw_context[:500] if raw_context else "No reports found."
        
        state["rag_context"] = raw_context
        state["rag_summary"] = summary
        
        # Save to Redis with 7 days TTL (Phase 9)
        redis_service.set(cache_key, {"context": raw_context, "summary": summary}, ttl_seconds=86400 * 7)
    except (TimeoutError, Exception) as e:
        print(f"[RAG AGENT] Skipped (too slow or unavailable): {e}")
        state["rag_context"] = ""
        state["rag_summary"] = "Document intelligence unavailable."

    return state
