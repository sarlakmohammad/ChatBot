import requests
from core.router.table_router import TableRouter
from core.router.list_of_schemas import get_schemas
from core.safe_sql.safe_excuter import SafeSQLExecutor
from config import DB_AI_MODEL, CHAT_URL, DB_PATH

class SqlSearch:
    def __init__(self):
        self.router = TableRouter()
        self.schemas = get_schemas(DB_PATH)
        self.tables = []

    def generate_sql_query(self, user_message: str, prompt: str) -> str:
        self.tables = self.router.route(user_message)

        if not self.tables:
            raise ValueError("هیچ جدول مرتبطی پیدا نشد")

        schema_parts = []
        for t in self.tables:
            cols = self.schemas[t]
            schema_parts.append(
                f"Table: {t}\nColumns:\n" +
                "\n".join(f"- {c}" for c in cols)
            )

        schema = "\n\n".join(schema_parts)

        sql_prompt = f"""
        تو یک متخصص SQL هستی.

        فقط از جدول‌های زیر استفاده کن:
        {', '.join(self.tables)}

        Schema:
        {schema}

        سؤال:
        {user_message}
        
        نکاتی که *باید* رعایت بشن:
        - مجاز  SELECT,JOIN
        - ممنوع subquery
        - فقط روی یک یا چند جدول
        -خروجی فقط یک sql query بدون توضیح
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

    def execute_aggregate(self, sql_query: str):
        executor = SafeSQLExecutor(DB_PATH)
        return executor.execute(sql_query, self.tables)
