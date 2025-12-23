import chromadb
from core.cache.embedding_cache import EmbeddingCache
from core.db_tools.sql_store import SQLStore
from config import EMBEDDING_MODEL, EMBEDDING_URL, VDB_PATH, COLLECTION_EMBEDDING_CACHE
import requests

class CollectionRouter:
    def __init__(self):
        self.sql = SQLStore()
        self.cache = EmbeddingCache(COLLECTION_EMBEDDING_CACHE)
        self.client = chromadb.PersistentClient(path=VDB_PATH)
        self.model = EMBEDDING_MODEL

    def _embed(self, text: str) -> list[float]:
        cached = self.cache.get(text)
        if cached:
            return cached

        r = requests.post(
            EMBEDDING_URL,
            json={"model": self.model, "prompt": text}
        )
        r.raise_for_status()

        vec = r.json()["embedding"]
        self.cache.set(text, vec)
        return vec

    def route(self, query: str, top_k: int = 5) -> list[str]:
        q_emb = self._embed(query)

        scores = []

        for col in self.client.list_collections():
            name = col.name

            summary = self.sql.get_collection_summary(name)
            if not summary:
                continue

            c_emb = self._embed(f"collection: {name}\n{summary}")

            # cosine similarity
            score = sum(a*b for a, b in zip(q_emb, c_emb))
            scores.append((name, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return [name for name, _ in scores[:top_k]]
