import os
import json
import hashlib
from typing import Optional, Dict, Any
try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

class SemanticCache:
    def __init__(self):
        self.is_connected = False
        self.collection = None
        
        if not CHROMA_AVAILABLE:
            print("[SEMANTIC CACHE] chromadb not installed. Semantic caching disabled.")
            return
            
        try:
            # Initialize local ChromaDB in the data directory
            persist_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "chroma_cache")
            os.makedirs(persist_dir, exist_ok=True)
            
            self.client = chromadb.PersistentClient(path=persist_dir)
            self.collection = self.client.get_or_create_collection(
                name="semantic_cache_collection",
                metadata={"hnsw:space": "cosine"}
            )
            self.is_connected = True
            print("[SEMANTIC CACHE] Connected successfully to local ChromaDB.")
        except Exception as e:
            print(f"[SEMANTIC CACHE] Failed to initialize ChromaDB: {e}")

    def get_similar_response(self, query: str, threshold: float = 0.9) -> Optional[Dict[str, Any]]:
        if not self.is_connected or not self.collection:
            return None
            
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=1
            )
            
            if not results["distances"] or not results["distances"][0]:
                print(f"[SEMANTIC MISS] Query: {query[:50]}...")
                return None
                
            distance = results["distances"][0][0]
            similarity = 1.0 - distance
            
            if similarity >= threshold:
                print(f"[SEMANTIC HIT] Similarity: {similarity:.2f} | Query: {query[:50]}...")
                # The document is stored as a JSON string
                document = results["documents"][0][0]
                return json.loads(document)
            else:
                print(f"[SEMANTIC MISS] Highest similarity {similarity:.2f} < {threshold} | Query: {query[:50]}...")
                return None
                
        except Exception as e:
            print(f"[SEMANTIC ERROR] Query failed: {e}")
            return None

    def store_response(self, query: str, response: Dict[str, Any]):
        if not self.is_connected or not self.collection:
            return
            
        try:
            doc_id = hashlib.md5(query.encode()).hexdigest()
            doc_str = json.dumps(response)
            
            self.collection.add(
                documents=[doc_str],
                metadatas=[{"query": query}],
                ids=[doc_id]
            )
            print(f"[SEMANTIC SAVED] Cached new response for query: {query[:50]}...")
        except Exception as e:
            print(f"[SEMANTIC ERROR] Store failed: {e}")


semantic_cache = SemanticCache()
