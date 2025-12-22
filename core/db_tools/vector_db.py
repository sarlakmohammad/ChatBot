# vector_db.py
import requests
import chromadb
from config import EMBEDDING_MODEL, VDB_PATH, EMBEDDING_URL
from core.cache.embedding_cache import EmbeddingCache

class VectorDB:
    def __init__(self, path: str = VDB_PATH):
        self._embedding_model = EMBEDDING_MODEL
        self._cache = EmbeddingCache()
        self.client = chromadb.PersistentClient(path=path)

    # ---------- Embedding ----------
    def _embed(self, text: str) -> list[float]:
        cached = self._cache.get(text)
        if cached:
            return cached

        r = requests.post(
            EMBEDDING_URL,
            json={"model": self._embedding_model, "prompt": text},
            timeout=30
        )
        r.raise_for_status()

        vec = r.json()["embedding"]
        self._cache.set(text, vec)
        return vec

    # ---------- Upsert ----------
    def upsert(
        self,
        collection_name: str,
        documents: list[str],
        metadatas: list[dict],
        ids: list[str]
    ):
        if collection_name in [c.name for c in self.client.list_collections()]:
            col = self.client.get_collection(collection_name)
        else:
            col = self.client.create_collection(collection_name)

        embeddings = [self._embed(doc) for doc in documents]

        col.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    # ---------- Multi-Collection Search ----------
    def search(
        self,
        query: str,
        collections: list[str] | None = None,
        top_k: int = 10
    ):
        q_emb = self._embed(query)

        # اگر collection مشخص نشده → همه
        if not collections:
            collections = [c.name for c in self.client.list_collections()]

        all_results = []

        for name in collections:
            col = self.client.get_collection(name)
            res = col.query(
                query_embeddings=[q_emb],
                n_results=top_k
            )

            for i in range(len(res["ids"][0])):
                all_results.append({
                    "id": res["ids"][0][i],
                    "document": res["documents"][0][i],
                    "metadata": res["metadatas"][0][i],
                    "distance": res["distances"][0][i],
                    "collection": name
                })

        # sort by distance (lower = better)
        all_results.sort(key=lambda x: x["distance"])
        return all_results[:top_k]