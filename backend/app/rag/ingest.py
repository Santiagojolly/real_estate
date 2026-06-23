import os
import uuid
from app.rag.vector_store import vector_store_manager

DOCUMENTS_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "documents"))

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> list:
    """Splits text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def ingest_documents():
    """Indexes all text reports in the documents directory to ChromaDB."""
    print(f"[RAG INGEST] Scanning documents in: {DOCUMENTS_PATH}")
    os.makedirs(DOCUMENTS_PATH, exist_ok=True)
    
    collection = vector_store_manager.get_collection()
    
    document_count = 0
    chunk_count = 0
    
    for root, _, files in os.walk(DOCUMENTS_PATH):
        for file in files:
            if file.endswith((".txt", ".md")):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                        
                    chunks = chunk_text(content)
                    ids = [f"chunk-{uuid.uuid4()}" for _ in chunks]
                    metadatas = [{"source": file} for _ in chunks]
                    
                    # Ingest into ChromaDB
                    collection.add(
                        documents=chunks,
                        ids=ids,
                        metadatas=metadatas
                    )
                    
                    document_count += 1
                    chunk_count += len(chunks)
                    print(f"[RAG INGEST] Indexed {file} ({len(chunks)} chunks).")
                except Exception as e:
                    print(f"[RAG INGEST] Failed to index {file}: {e}")
                    
    print(f"[RAG INGEST] Completed. Indexed {document_count} documents ({chunk_count} total chunks).")
    return chunk_count

if __name__ == "__main__":
    ingest_documents()
