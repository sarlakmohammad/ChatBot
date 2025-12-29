import sqlite3
import pandas as pd

from core.safe_sql.sanitizer import sanitize_sql
from core.safe_sql.table_guard import validate_tables
from core.safe_sql.sql_result import SQLResult

class SafeSQLExecutor:
    def __init__(self, db_path: str):
        self._db_path = db_path

    def execute(self, sql: str, allowed_tables: list[str]) -> SQLResult:
        ok, err = sanitize_sql(sql)
        if not ok:
            return SQLResult(False, error=err, stage="sanitize")

        ok, err = validate_tables(sql, allowed_tables)
        if not ok:
            return SQLResult(False, error=err, stage="table_check")

        try:
            with sqlite3.connect(self._db_path) as conn:
                df = pd.read_sql_query(sql, conn)
                return SQLResult(True, data=df.to_json(orient="records"))
        except Exception as e:
            return SQLResult(False, error=str(e), stage="execute")
