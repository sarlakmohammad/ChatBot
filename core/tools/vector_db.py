from openai import OpenAI
import chromadb

class VectorDB:
    def __init__(self, client:OpenAI, data:list):
        self.__client = client
        self.__data = data
        chroma = chromadb.PersistentClient(path="./chroma_db")
        # if exists → load it
        if "employees" in [c.name for c in chroma.list_collections()]:
            self.collection = chroma.get_collection("employees")
        else:
            self.collection = chroma.create_collection("employees")
            self.build_vector_db()

    def build_vector_db(self):
        data = self.__data

        for i, rec in enumerate(data):
            chunk = "\n".join(f"{k}: {v}" for k, v in rec.items())

            emb = self.__client.embeddings.create(
                model="text-embedding-3-large",
                input=chunk
            ).data[0].embedding

            self.collection.add(
                ids=[f"emp_{i}"],
                documents=[chunk],
                embeddings=[emb],
                metadatas=[rec]
            )

    def search_employee(self, query, top_k=15):
        q_emb = self.__client.embeddings.create(
            model="text-embedding-3-large",
            input=query
        ).data[0].embedding

        results = self.collection.query(
            query_embeddings=[q_emb],
            n_results=top_k
        )
        return results