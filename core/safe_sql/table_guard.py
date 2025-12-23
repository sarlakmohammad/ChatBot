import re

TABLE_REGEX = re.compile(
    r"(from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)",
    re.IGNORECASE
)

def extract_tables(sql: str) -> set[str]:
    return {
        match.group(2)
        for match in TABLE_REGEX.finditer(sql)
    }

def validate_tables(sql: str, allowed_tables: list[str]) -> tuple[bool, str | None]:
    tables = extract_tables(sql)

    illegal = tables - set(allowed_tables)
    if illegal:
        return False, f"Illegal tables used: {', '.join(illegal)}"

    if not tables:
        return False, "No table detected in SQL"

    return True, None