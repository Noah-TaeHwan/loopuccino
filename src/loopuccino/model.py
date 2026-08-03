from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional


@dataclass(frozen=True)
class Section:
    title: str
    body: str
    start_line: int


@dataclass(frozen=True)
class HandoffDocument:
    path: Path
    sections: Dict[str, Section]
    state_fields: Dict[str, str]


@dataclass(frozen=True)
class Diagnostic:
    severity: str
    code: str
    message: str
    line: Optional[int] = None
