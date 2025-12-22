# cache/page_state.py
import sqlite3
import hashlib

class PageState:
    def __init__(self, path="cache/page_state.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS pages (
                url TEXT PRIMARY KEY,
                content_hash TEXT
            )
        """)

    def _hash(self, text: str) -> str:
        return hashlib.md5(text.encode("utf-8")).hexdigest()

    def is_changed(self, url: str, text: str) -> bool:
        new_hash = self._hash(text)
        cur = self.conn.execute(
            "SELECT content_hash FROM pages WHERE url=?",
            (url,)
        )
        row = cur.fetchone()

        if row and row[0] == new_hash:
            return False  # unchanged

        self.conn.execute(
            "INSERT OR REPLACE INTO pages VALUES (?, ?)",
            (url, new_hash)
        )
        self.conn.commit()
        return True