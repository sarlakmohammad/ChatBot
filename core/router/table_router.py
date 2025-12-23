from core.router.list_of_schemas import get_schemas
from core.cache.router_cache import RouterCache
from core.db_tools.vector_db import VectorDB

class TableRouter:
    def __init__(self):
        self.schemas = get_schemas()
        self.cache = RouterCache()
        self.vdb = VectorDB()
        self._embeddings = self._load()
        self._table_embeddings = self._prepare()

    def _load(self):
        out = {}
        for table, cols in self.schemas.items():
            emb = self.cache.get(table)
            if not emb:
                profile = self._build_table_profile(table, cols)
                emb = self.vdb._embed(profile)
                self.cache.set(table, emb)
            out[table] = emb
        return out

    def _build_table_profile(self, table: str, columns: list[str]) -> str:
        cols = ", ".join(columns)
        return f"""
        Table: {table}
        Columns: {cols}
        Description:
        جدول {table} شامل ستون‌هایی برای ذخیره اطلاعات مرتبط با {table}
        """

    def _prepare(self):
        embeddings = {}

        for table, cols in self.schemas.items():
            cached = self.cache.get(table)
            if cached:
                embeddings[table] = cached
                continue

            profile = self._build_table_profile(table, cols)
            emb = self.vdb._embed(profile)

            embeddings[table] = emb
            self.cache.set(table, emb)

        return embeddings

    def _cosine(self, a, b):
        import numpy as np
        a, b = np.array(a), np.array(b)
        return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

    def route(self, question: str, top_k: int = 3):
        q_emb = self.vdb._embed(question)

        scored = []
        for table, emb in self._table_embeddings.items():
            score = self._cosine(q_emb, emb)
            scored.append((table, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return [t for t, s in scored[:top_k] if s > 0.2]
