import sqlite3
import hashlib
from config import TABLE_SQL_CACHE

class RouterCache:
    def __init__(self, db_path=TABLE_SQL_CACHE):
        self.db_path = db_path
        self._init()

    def _init(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
            CREATE TABLE IF NOT EXISTS router_embeddings (
                table_name TEXT PRIMARY KEY,
                embedding_hash TEXT,
                embedding BLOB
            )
            """)

    def get(self, table_name: str):
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT embedding FROM router_embeddings WHERE table_name=?",
                (table_name,)
            ).fetchone()
            return row[0] if row else None

    def set(self, table_name: str, embedding: list[float]):
        blob = sqlite3.Binary(
            ",".join(map(str, embedding)).encode()
        )
        h = hashlib.md5(blob).hexdigest()

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
            INSERT INTO router_embeddings (table_name, embedding_hash, embedding)
            VALUES (?, ?, ?)
            ON CONFLICT(table_name)
            DO UPDATE SET embedding=?, embedding_hash=?
            """, (table_name, h, blob, blob, h))
