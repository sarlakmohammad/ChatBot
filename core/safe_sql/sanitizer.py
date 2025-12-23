import re

FORBIDDEN = {
    "insert", "update", "delete",
    "drop", "alter", "create",
    "attach", "detach", "pragma",
    "truncate", "replace"
}

def sanitize_sql(sql: str) -> tuple[bool, str | None]:
    if not sql:
        return False, "Empty SQL"

    s = sql.strip().lower()

    if not s.startswith("select"):
        return False, "Only SELECT queries are allowed"

    if ";" in s:
        return False, "Multiple statements are not allowed"

    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", s):
            return False, f"Forbidden keyword: {word}"

    if "sqlite_master" in s:
        return False, "Access to sqlite internal tables is forbidden"

    return True, None