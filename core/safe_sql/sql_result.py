from dataclasses import dataclass
from typing import Optional

@dataclass
class SQLResult:
    ok: bool
    data: Optional[str] = None
    error: Optional[str] = None
    stage: Optional[str] = None