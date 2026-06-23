import os
import chromadb

CHROMA_PATH = os.getenv(
    "CHROMA_PATH",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "chroma_db"))
)

class VectorStoreManager:
    def __init__(self):
        self._client = None
        self._collection = None

    def get_client(self):
        if not self._client:
            os.makedirs(CHROMA_PATH, exist_ok=True)
            # Use PersistentClient for local disk persistence
            self._client = chromadb.PersistentClient(path=CHROMA_PATH)
        return self._client

    def get_collection(self, name: str = "lais_reports"):
        if not self._collection:
            client = self.get_client()
            # Retrieve or create collection
            self._collection = client.get_or_create_collection(name=name)
        return self._collection

vector_store_manager = VectorStoreManager()
