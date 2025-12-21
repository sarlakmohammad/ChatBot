# vector_db.py
import requests
import chromadb
from config import EMBEDDING_MODEL, VDB_PATH, EMBEDDING_URL
from core.cache.embedding_cache import EmbeddingCache

class VectorDB:
    def __init__(
        self,
        path: str = VDB_PATH,
        collection_name: str = "default"
    ):
        self._embedding_model = EMBEDDING_MODEL
        self._cache = EmbeddingCache()

        self.client = chromadb.PersistentClient(path=path)

        if collection_name in [c.name for c in self.client.list_collections()]:
            self.collection = self.client.get_collection(collection_name)
        else:
            self.collection = self.client.create_collection(collection_name)

    # ---------- Embedding (with cache) ----------
    def _embed(self, text: str) -> list[float]:
        cached = self._cache.get(text)
        if cached:
            return cached

        r = requests.post(
            EMBEDDING_URL,
            json={
                "model": self._embedding_model,
                "prompt": text
            },
        )
        r.raise_for_status()

        vec = r.json()["embedding"]
        self._cache.set(text, vec)
        return vec

    # ---------- Add / Upsert ----------
    def upsert(
        self,
        documents: list[str],
        metadatas: list[dict],
        ids: list[str]
    ):
        embeddings = [self._embed(doc) for doc in documents]

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    # ---------- Search ----------
    def search(self, query: str, top_k: int = 10):
        q_emb = self._embed(query)

        return self.collection.query(
            query_embeddings=[q_emb],
            n_results=top_k
        )

    # ---------- Debug / Utils ----------
    def get_all(self):
        return self.collection.get()