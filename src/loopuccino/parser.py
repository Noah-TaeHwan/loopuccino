from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional

from .model import HandoffDocument, Section

H2_RE = re.compile(r"^##\s+(.+?)\s*$")
KEY_VALUE_RE = re.compile(
    r"^\s*[*-]\s+([A-Za-z][A-Za-z0-9_-]*)\s*:\s*(.*?)\s*$"
)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def normalize_heading(value: str) -> str:
    return " ".join(value.split()).casefold()


def strip_html_comments(value: str) -> str:
    return HTML_COMMENT_RE.sub("", value)


def visible_text(body: str) -> str:
    return strip_html_comments(body).strip()


def parse_key_values(body: str) -> Dict[str, str]:
    values: Dict[str, str] = {}
    for line in body.splitlines():
        match = KEY_VALUE_RE.match(line)
        if match:
            values[match.group(1).casefold()] = match.group(2).strip()
    return values


def parse_markdown(text: str, path: Path) -> HandoffDocument:
    sections: Dict[str, Section] = {}
    current_title: Optional[str] = None
    current_start = 0
    current_body: List[str] = []

    def flush_section() -> None:
        if current_title is None:
            return
        key = normalize_heading(current_title)
        sections[key] = Section(
            title=current_title,
            body="\n".join(current_body).strip("\n"),
            start_line=current_start,
        )

    for line_number, line in enumerate(text.splitlines(), start=1):
        match = H2_RE.match(line)
        if match:
            flush_section()
            current_title = match.group(1).strip()
            current_start = line_number
            current_body = []
            continue
        if current_title is not None:
            current_body.append(line)

    flush_section()
    state_section = sections.get("state")
    state_fields = parse_key_values(state_section.body) if state_section else {}
    return HandoffDocument(path=path, sections=sections, state_fields=state_fields)
