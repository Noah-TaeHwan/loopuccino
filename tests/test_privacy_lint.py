"""공개 저장소 유출 게이트: 금칙 토큰이 어떤 tracked 파일에도 없어야 한다."""
from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()

SKIP_DIRS = {".git", ".venv", "build", "dist", "__pycache__", ".pytest_cache", "node_modules"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".whl", ".gz", ".zip"}

DENY_LITERALS = [
    "gentone",
    "젠톤",          # 제품명 한글
    "노아",          # 소유자 이름 한글
    "/Users/noah",
    "docs.google.com/spreadsheets",
    "Tinker",
    "noah-personal-ai",
]
DENY_PATTERNS = [
    re.compile(r"\b(run|task|ctx|term|msg|delivery)_[0-9a-f]{8,}\b"),
]


def iter_text_files():
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or path.resolve() == SELF:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        yield path


def scan_text(text):
    hits = [lit for lit in DENY_LITERALS if lit.lower() in text.lower()]
    hits.extend(p.pattern for p in DENY_PATTERNS if p.search(text))
    return hits


def test_scanner_detects_planted_tokens(tmp_path):
    planted = tmp_path / "bad.md"
    planted.write_text("see /Users/noah/x and run_0123abcd4567", encoding="utf-8")
    hits = scan_text(planted.read_text(encoding="utf-8"))
    assert "/Users/noah" in hits and len(hits) == 2


def test_repo_contains_no_private_tokens():
    offenders = {}
    for path in iter_text_files():
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        hits = scan_text(text)
        if hits:
            offenders[str(path.relative_to(REPO_ROOT))] = hits
    assert offenders == {}, "private tokens found: {0}".format(offenders)
