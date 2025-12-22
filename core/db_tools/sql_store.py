# sql_store.py
import sqlite3
from datetime import datetime
from threading import Lock
from config import DB_PATH
from core.cache.sql_cache import SQLCache

class SQLStore:
    def __init__(self, path: str = DB_PATH):
        self.lock = Lock()
        self.__conn = sqlite3.connect(path, check_same_thread=False)
        self.cache = SQLCache()

        self._init_db()

    def _init_db(self):
        with self.lock:
           self.__conn.execute("""
                CREATE TABLE IF NOT EXISTS pages (
                    id TEXT PRIMARY KEY,
                    url TEXT,
                    title TEXT,
                    content TEXT,
                    collection TEXT,
                    updated_at TEXT
                )
            """)
           self.__conn.commit()

    def exists(self, page_id: str) -> bool:
        cur =self.__conn.execute(
            "SELECT 1 FROM pages WHERE id=?",
            (page_id,)
        )
        return cur.fetchone() is not None

    def upsert_page(
        self,
        page_id: str,
        url: str,
        title: str,
        content: str,
        collection: str
    ):
        if not self.cache.is_changed(page_id, content):
            return False

        with self.lock:
           self.__conn.execute("""
                INSERT INTO pages (
                id, url, title, content, collection, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    url=excluded.url,
                    title=excluded.title,
                    content=excluded.content,
                    collection=excluded.collection,
                    updated_at=excluded.updated_at
            """, (
                page_id,
                url,
                title,
                content,
                collection,
                datetime.utcnow().isoformat()
            ))
           self.__conn.commit()

        self.cache.update(page_id, content)
        return True