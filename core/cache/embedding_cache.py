# cache/embedding_cache.py
import sqlite3
import hashlib
import json
from threading import Lock
from config import EMBEDDING_CACHE

class EmbeddingCache:
    def __init__(self, path=EMBEDDING_CACHE):
        self.lock = Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                hash TEXT PRIMARY KEY,
                vector TEXT
            )
        """)

    def _hash(self, text: str) -> str:
        return hashlib.sha1(text.encode("utf-8")).hexdigest()

    def get(self, text: str):
        h = self._hash(text)
        with self.lock:
            cur = self.conn.execute(
                "SELECT vector FROM embeddings WHERE hash=?",
                (h,)
            )
            row = cur.fetchone()
        return json.loads(row[0]) if row else None

    def set(self, text: str, vector):
        h = self._hash(text)
        with self.lock:
            self.conn.execute(
                "INSERT OR IGNORE INTO embeddings VALUES (?, ?)",
                (h, json.dumps(vector))
            )
            self.conn.commit()
