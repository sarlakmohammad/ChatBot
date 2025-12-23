import sqlite3
import time

def ingest_needed(db_path: str, ttl_seconds: int = 3600) -> bool:
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ingest_state (
                id INTEGER PRIMARY KEY,
                last_run INTEGER
            )
        """)

        row = conn.execute(
            "SELECT last_run FROM ingest_state WHERE id = 1"
        ).fetchone()

        now = int(time.time())

        if not row:
            conn.execute(
                "INSERT INTO ingest_state (id, last_run) VALUES (1, ?)",
                (now,)
            )
            conn.commit()
            return True

        last_run = row[0]
        if now - last_run > ttl_seconds:
            conn.execute(
                "UPDATE ingest_state SET last_run = ? WHERE id = 1",
                (now,)
            )
            conn.commit()
            return True

        return False
