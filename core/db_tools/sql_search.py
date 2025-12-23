import pandas as pd
import sqlite3
import requests
from core.router.table_router import TableRouter
from core.router.list_of_schemas import get_schemas
from config import DB_AI_MODEL, CHAT_URL, DB_PATH

class SqlSearch:
    def __init__(self):
        self.router = TableRouter()
        self.schemas = get_schemas(DB_PATH)

    def generate_sql_query(self, user_message: str, prompt: str) -> str:
        tables = self.router.route(user_message)

        if not tables:
            raise ValueError("هیچ جدول مرتبطی پیدا نشد")

        schema_parts = []
        for t in tables:
            cols = self.schemas[t]
            schema_parts.append(
                f"Table: {t}\nColumns:\n" +
                "\n".join(f"- {c}" for c in cols)
            )

        schema = "\n\n".join(schema_parts)

        sql_prompt = f"""
        تو یک متخصص SQL هستی.

        فقط از جدول‌های زیر استفاده کن:
        {', '.join(tables)}

        Schema:
        {schema}

        سؤال:
        {user_message}

        فقط یک query SELECT aggregation معتبر برگردان.
        بدون توضیح.
        """

        payload = {
            "model": DB_AI_MODEL,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": sql_prompt}
            ],
            "options": {"temperature": 0.05}
        }

        r = requests.post(CHAT_URL, json=payload)
        r.raise_for_status()
        return r.json()["message"]["content"].strip()

    def execute_aggregate(self, sql_query):
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql_query(sql_query, conn)
            return df.to_json(orient="records")
