import pandas as pd
import sqlite3
import requests
from core.suitable_table.list_of_schemas import get_schemas
from config import DB_AI_MODEL, CHAT_URL, DB_PATH

class SqlDB:
    def setup_db(self, data_dict: dict[str, list[dict] | pd.DataFrame], table_names: list[str]) -> None:
        with sqlite3.connect(DB_PATH) as conn:
            for table_name in table_names:
                data = data_dict.get(table_name)
                if data:
                    df = pd.DataFrame(data) if not isinstance(data, pd.DataFrame) else data
                    df.to_sql(table_name, conn, if_exists='replace', index=False)

    def generate_sql_query(self, user_message: str, prompt: str) -> str:
        schemas = get_schemas()
        table_names = list(schemas.keys())

        schema_parts = []
        for table_name in table_names:
            columns = schemas.get(table_name, [])
            if columns:
                schema_str = "\n".join([f"  - {col}" for col in columns])
                schema_parts.append(f"Table: {table_name}\nColumns:\n{schema_str}\n")
            else:
                schema_parts.append(f"Table: {table_name} (جدول وجود ندارد یا خالی است)\n")

        all_schemas = "\n".join(schema_parts)

        sql_prompt = f"""
            تو یک متخصص SQL هستی.
             سؤال کاربر:
            {user_message}
            
            جدول‌های موجود:
            {', '.join(table_names)}
            
            Schema تمام جدول‌ها:
            {all_schemas}
            
            یک query SQL معتبر بنویس که aggregation مورد نیاز را انجام دهد (مثل COUNT, SUM, AVG, JOIN بین جدول‌ها اگر لازم باشد).
            فقط query SQL را برگردان، بدون توضیح و بدون هیچ متن اضافی.
            مثال: SELECT COUNT(*) FROM users
            یا: SELECT u.name, COUNT(o.id) FROM users u JOIN orders o ON u.id = o.user_id GROUP BY u.name
        """

        payload = {
            "model": DB_AI_MODEL,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": sql_prompt}
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 150
            }
        }

        try:
            r = requests.post(CHAT_URL, json=payload)
            r.raise_for_status()
            sql_query = r.json()["message"]["content"].strip()
            print(f"Generated SQL query:\n{sql_query}")
            return sql_query
        except Exception as e:
            raise ValueError(f"Error generating SQL: {str(e)}")

    def execute_aggregate(self, sql_query):
        with sqlite3.connect(DB_PATH) as conn:
            try:
                df_result = pd.read_sql_query(sql_query, conn)
                result_str = df_result.to_json(orient='records')
                print(f"Query result:\n{result_str}")
                return result_str
            except Exception as e:
                raise ValueError(f"Error executing query: {str(e)}\nQuery was: {sql_query}")