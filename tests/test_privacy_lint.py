"""공개 저장소 유출 게이트: 금칙 토큰이 어떤 tracked 파일에도 없어야 한다.

유출 위험은 공개 아티팩트, 즉 git이 추적하는 파일에만 있다. 워킹 트리에
굴러다니는 untracked·git-ignored 파일(에이전트 워크스페이스 보고서 등)은
커밋되지 않으므로 검사 대상이 아니며, 이를 스캔하면 로컬에서만 붉어지는
오탐이 된다. 그래서 git repo 안에서는 ``git ls-files``의 추적 집합만 훑고,
git이 없는 환경(sdist 압축 해제 등)에서만 트리 순회로 폴백한다.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import List, Optional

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


def tracked_files() -> Optional[List[Path]]:
    """git이 추적하는 파일 목록. git repo가 아니면 None(폴백 신호)."""
    try:
        result = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "ls-files", "-z"],
            capture_output=True,
            check=False,
        )
    except (OSError, ValueError):
        return None
    if result.returncode != 0:
        return None
    names = result.stdout.decode("utf-8", "surrogateescape").split("\0")
    return [REPO_ROOT / name for name in names if name]


def _eligible(path: Path) -> bool:
    if not path.is_file() or path.resolve() == SELF:
        return False
    if any(part in SKIP_DIRS for part in path.parts):
        return False
    if path.suffix.lower() in SKIP_SUFFIXES:
        return False
    return True


def iter_text_files():
    tracked = tracked_files()
    candidates = tracked if tracked is not None else sorted(REPO_ROOT.rglob("*"))
    for path in candidates:
        if _eligible(path):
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


def test_scan_ignores_untracked_files():
    """워킹 트리의 untracked 파일은 유출 위험이 아니므로 스캔 대상이 아니다.

    이전에는 트리 전체를 rglob 순회해 에이전트 워크스페이스의 git-ignored
    보고서까지 잡아, 커밋 트리는 깨끗한데 로컬 pytest만 붉어졌다.
    """
    if tracked_files() is None:
        return  # git repo가 아니면(sdist) 이 회귀는 성립하지 않는다.
    scratch = REPO_ROOT / "test_untracked_privacy_probe.md"
    scratch.write_text("leak marker /Users/noah/secret", encoding="utf-8")
    try:
        scanned = {p.resolve() for p in iter_text_files()}
        assert scratch.resolve() not in scanned
    finally:
        scratch.unlink()
