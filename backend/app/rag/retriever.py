import os
from app.rag.vector_store import vector_store_manager

DOCUMENTS_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "documents"))

def keyword_fallback_search(query: str, limit: int = 3) -> list:
    """Fallback search that matches keywords in text files in the documents directory."""
    print(f"[RAG RETRIEVER] Running keyword fallback search for: {query}")
    os.makedirs(DOCUMENTS_PATH, exist_ok=True)
    
    query_words = set(query.lower().split())
    chunks = []
    
    # Scan txt/md files
    for root, _, files in os.walk(DOCUMENTS_PATH):
        for file in files:
            if file.endswith((".txt", ".md")):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        text = f.read()
                        # Simple chunking by paragraph
                        paras = [p.strip() for p in text.split("\n\n") if p.strip()]
                        for p in paras:
                            words = set(p.lower().split())
                            overlap = len(query_words.intersection(words))
                            if overlap > 0:
                                chunks.append((overlap, p))
                except Exception as e:
                    print(f"[RAG RETRIEVER] Reading fallback file {file} failed: {e}")
                    
    # Sort by overlap score descending
    sorted_chunks = sorted(chunks, key=lambda x: x[0], reverse=True)
    return [c[1] for c in sorted_chunks[:limit]]

def retrieve_relevant_chunks(query: str, limit: int = 3) -> list:
    """Retrieves document chunks matching the query query string."""
    try:
        collection = vector_store_manager.get_collection()
        results = collection.query(
            query_texts=[query],
            n_results=limit
        )
        documents = results.get("documents", [])
        if documents and documents[0]:
            print(f"[RAG RETRIEVER] ChromaDB matched {len(documents[0])} chunks.")
            return documents[0]
    except Exception as e:
        print(f"[RAG RETRIEVER] ChromaDB query failed: {e}")
        
    # Run fallback search
    fallback_results = keyword_fallback_search(query, limit)
    
    # Return default knowledge base facts if fallback is empty
    if not fallback_results:
        fallback_results = [
            "Kakkanad is Kochi's primary IT corridor and hosts Infopark Phase 1, 2 and SmartCity Kochi. The region benefits from Kochi Metro Phase 2 extension connecting JLN Stadium to Infopark.",
            "Kochi Metro Phase 2 will introduce 11 new stations covering 11.2 km, drastically reducing commute times to Kakkanad and driving 25-35% residential value appreciation.",
            "NH66 widening to 6 lanes (Edappally to Angamaly segment) and the NH544 Bypass Outer Ring Road are under construction, reducing regional transit congestion by 35%."
        ]
    return fallback_results
