import sqlite3
import pandas as pd
from config import DB_PATH

# _schema_cache: dict[str, list[str]] = None

def get_schemas(path: str = DB_PATH):
    # global _schema_cache
    # if _schema_cache is not None:
    #     return _schema_cache

    with sqlite3.connect(path) as conn:
        tables_query = "SELECT name FROM sqlite_master WHERE type='table';"
        tables = pd.read_sql_query(tables_query, conn)['name'].tolist()

        table_columns = {}
        for table in tables:
            schema_query = f"PRAGMA table_info({table});"
            schema_df = pd.read_sql_query(schema_query, conn)
            table_columns[table] = schema_df['name'].tolist()

    # _schema_cache = table_columns
    return table_columns


# print(get_schemas(DB_PATH))