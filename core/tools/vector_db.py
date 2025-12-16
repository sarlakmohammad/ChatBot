import requests
import chromadb
import os
from dotenv import load_dotenv

# load .evv
load_dotenv()

# vars
embedding_model = os.getenv("embedding_model")
embedding_url = "http://localhost:11434/api/embeddings"

class VectorDB:
    def __init__(self, data: list, path: str, collection_name: str):
        self.__data = data
        chroma = chromadb.PersistentClient(path=path)

        if collection_name in [c.name for c in chroma.list_collections()]:
            self.collection = chroma.get_collection(collection_name)
        else:
            self.collection = chroma.create_collection(collection_name)
            self.build_vector_db()

    def _embed(self, text: str):
        r = requests.post(
            embedding_url,
            json={
                "model": embedding_model,
                "prompt": text
            }
        )
        r.raise_for_status()
        return r.json()["embedding"]

    def build_vector_db(self):
        for i, rec in enumerate(self.__data):
            chunk = "\n".join(f"{k}: {v}" for k, v in rec.items())
            emb = self._embed(chunk)

            self.collection.add(
                ids=[f"emp_{i}"],
                documents=[chunk],
                embeddings=[emb],
                metadatas=[rec]
            )

    def search_info(self, query, top_k=10):
        q_emb = self._embed(query)

        results = self.collection.query(
            query_embeddings=[q_emb],
            n_results=top_k
        )
        return results

    def get_all_info(self):
        return self.collection.get()