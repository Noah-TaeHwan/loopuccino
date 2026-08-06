"""Diagnose and apply updates for a checkout-installed loopuccino.

The update command is the only part of loopuccino that leaves the local
filesystem: it may query the GitHub releases API, run git, and reinstall
the CLI binary. Report mode is read-only; ``--apply`` performs changes.
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path
from typing import Callable, Optional, Tuple

from .install import SKILL_NAME, SYMLINK_PLATFORMS

UV_TOOL_DIR_RELATIVE = Path(".local/share/uv/tools")

_VERSION_RE = re.compile(r'^version\s*=\s*"([^"]+)"', re.MULTILINE)
_RECEIPT_DIR_RE = re.compile(r'directory\s*=\s*"([^"]+)"')


def _is_checkout(candidate: Path) -> bool:
    return (
        (candidate / "pyproject.toml").is_file()
        and (candidate / "skills" / SKILL_NAME / "SKILL.md").is_file()
    )


def find_checkout(cwd: Path, home: Path) -> Optional[Path]:
    """Locate the loopuccino checkout: cwd ancestors, then skill
    symlinks, then the uv tool receipt. Returns None when nothing
    matches; never touches the network."""
    cwd = cwd.resolve()
    for base in [cwd, *cwd.parents]:
        if _is_checkout(base):
            return base
    for relative in SYMLINK_PLATFORMS.values():
        link = home / relative / SKILL_NAME
        if link.is_symlink():
            resolved = link.resolve()
            candidate = resolved.parent.parent
            if resolved.name == SKILL_NAME and _is_checkout(candidate):
                return candidate
    receipt = home / UV_TOOL_DIR_RELATIVE / SKILL_NAME / "uv-receipt.toml"
    if receipt.is_file():
        try:
            text = receipt.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return None
        match = _RECEIPT_DIR_RE.search(text)
        if match:
            candidate = Path(match.group(1))
            if _is_checkout(candidate):
                return candidate.resolve()
    return None


def read_checkout_version(checkout: Path) -> Optional[str]:
    """Read ``version = "..."`` from the checkout's pyproject.toml.
    Regex, not tomllib: the runtime floor is Python 3.9."""
    pyproject = checkout / "pyproject.toml"
    if not pyproject.is_file():
        return None
    try:
        text = pyproject.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None
    match = _VERSION_RE.search(text)
    return match.group(1) if match else None


LATEST_RELEASE_URL = (
    "https://api.github.com/repos/Noah-TaeHwan/loopuccino/releases/latest"
)
FETCH_TIMEOUT_SECONDS = 3.0


def _default_fetcher(url: str) -> str:
    request = urllib.request.Request(
        url, headers={"Accept": "application/vnd.github+json"}
    )
    with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8")


def fetch_latest_release(fetcher: Optional[Callable[[str], str]] = None) -> Optional[str]:
    """Ask GitHub for the newest release tag. Any failure — offline,
    timeout, bad payload — returns None; the report shows it as
    unavailable instead of erroring."""
    fetch = fetcher if fetcher is not None else _default_fetcher
    try:
        payload = json.loads(fetch(LATEST_RELEASE_URL))
        tag = payload["tag_name"]
    except Exception:
        return None
    if not isinstance(tag, str):
        return None
    return tag[1:] if tag.startswith("v") else tag


def parse_version(text: str) -> Optional[Tuple[int, ...]]:
    cleaned = text.strip()
    if cleaned.startswith("v"):
        cleaned = cleaned[1:]
    try:
        return tuple(int(part) for part in cleaned.split("."))
    except ValueError:
        return None
