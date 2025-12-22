# sql_cache.py
import sqlite3
import hashlib
from threading import Lock
from config import SQL_CACHE

class SQLCache:
    def __init__(self, path: str = SQL_CACHE):
        self.lock = Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self._init()

    def _init(self):
        with self.lock:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    id TEXT PRIMARY KEY,
                    hash TEXT
                )
            """)
            self.conn.commit()

    def _hash(self, text: str) -> str:
        return hashlib.sha1(text.encode("utf-8")).hexdigest()

    def is_changed(self, page_id: str, content: str) -> bool:
        h = self._hash(content)

        cur = self.conn.execute(
            "SELECT hash FROM cache WHERE id=?",
            (page_id,)
        )
        row = cur.fetchone()

        return row is None or row[0] != h

    def update(self, page_id: str, content: str):
        h = self._hash(content)
        with self.lock:
            self.conn.execute("""
                INSERT INTO cache VALUES (?, ?)
                ON CONFLICT(id) DO UPDATE SET hash=excluded.hash
            """, (page_id, h))
            self.conn.commit()
