"""Diagnose and apply updates for a checkout-installed loopuccino.

The update command is the only part of loopuccino that leaves the local
filesystem: it may query the GitHub releases API, run git, and reinstall
the CLI binary. Report mode is read-only; ``--apply`` performs changes.
"""
from __future__ import annotations

import json
import re
import subprocess
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from .install import SKILL_NAME, SYMLINK_PLATFORMS, TargetState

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


@dataclass(frozen=True)
class UpdateReport:
    checkout: Path
    cli_version: str
    checkout_version: Optional[str]
    latest_release: Optional[str]
    skill_states: List[TargetState] = field(default_factory=list)
    verdict: str = ""
    actions: List[str] = field(default_factory=list)


def _older(left: Optional[str], right: Optional[str]) -> bool:
    """True when ``left`` is a strictly older version than ``right``."""
    if left is None or right is None:
        return False
    left_parsed = parse_version(left)
    right_parsed = parse_version(right)
    if left_parsed is None or right_parsed is None:
        return left != right
    return left_parsed < right_parsed


def build_report(
    checkout: Path,
    cli_version: str,
    checkout_version: Optional[str],
    latest_release: Optional[str],
    skill_states: List[TargetState],
) -> UpdateReport:
    verdicts = []
    actions = []
    if checkout_version is None:
        verdicts.append("cannot read the checkout version from pyproject.toml")
    if _older(checkout_version, latest_release):
        verdicts.append(
            "checkout {0} < latest {1}".format(checkout_version, latest_release)
        )
        actions.append("git pull --ff-only in {0}".format(checkout))
    if checkout_version is not None and cli_version != checkout_version:
        verdicts.append(
            "cli {0} < checkout {1}".format(cli_version, checkout_version)
            if _older(cli_version, checkout_version)
            else "cli {0} != checkout {1}".format(cli_version, checkout_version)
        )
        actions.append("reinstall the CLI from {0}".format(checkout))
    for state in skill_states:
        if state.status != "OK":
            actions.append(
                "fix {0} skill wiring ({1}): loopuccino install --platform {0} --apply".format(
                    state.platform, state.status
                )
            )
    verdict = "; ".join(verdicts) if verdicts else "up to date"
    return UpdateReport(
        checkout=checkout,
        cli_version=cli_version,
        checkout_version=checkout_version,
        latest_release=latest_release,
        skill_states=skill_states,
        verdict=verdict,
        actions=actions,
    )


def apply_actions(report: UpdateReport) -> List[str]:
    """Actions ``--apply`` can actually perform: pull and reinstall.
    Skill-wiring fixes are prescriptions for ``loopuccino install``."""
    return [
        action
        for action in report.actions
        if action.startswith(("git pull", "reinstall the CLI"))
    ]


def render_report(report: UpdateReport) -> str:
    lines = ["loopuccino update: checkout {0}".format(report.checkout)]
    lines.append("cli      {0} (installed)".format(report.cli_version))
    lines.append(
        "checkout {0} (pyproject)".format(report.checkout_version or "unknown")
    )
    if report.latest_release is None:
        lines.append("latest   unavailable (offline or rate-limited)")
    else:
        lines.append("latest   {0} (github)".format(report.latest_release))
    for state in report.skill_states:
        lines.append(
            "skill    {0:<7} {1:<8} {2}".format(state.platform, state.status, state.detail)
        )
    lines.append("verdict  {0}".format(report.verdict))
    for action in report.actions:
        lines.append("action   {0}".format(action))
    if apply_actions(report):
        lines.append("run again with --apply to perform the update")
    elif report.actions:
        lines.append("nothing for --apply to do; run the install commands above")
    return "\n".join(lines)


def detect_reinstall_command(checkout: Path, home: Path) -> Optional[List[str]]:
    """Detect how the CLI was installed. Only the uv tool layout is
    recognized today; anything else gets a prescription instead of an
    execution."""
    if (home / UV_TOOL_DIR_RELATIVE / SKILL_NAME).is_dir():
        return ["uv", "tool", "install", "--reinstall", str(checkout)]
    return None


def apply_update(
    checkout: Path,
    home: Path,
    runner: Callable[[List[str]], "subprocess.CompletedProcess"],
) -> Tuple[int, List[str]]:
    lines = []
    pull = runner(["git", "-C", str(checkout), "pull", "--ff-only"])
    if pull.returncode != 0:
        lines.append("git pull failed: {0}".format((pull.stderr or "").strip()))
        return 1, lines
    lines.append("pulled  {0}".format((pull.stdout or "").strip() or "ok"))
    reinstall = detect_reinstall_command(checkout, home)
    if reinstall is None:
        lines.append("cannot detect how the CLI was installed; run this yourself:")
        lines.append("  uv tool install --reinstall {0}".format(checkout))
        return 1, lines
    result = runner(reinstall)
    if result.returncode != 0:
        lines.append("reinstall failed: {0}".format((result.stderr or "").strip()))
        return 1, lines
    lines.append("reinstalled the CLI from {0}".format(checkout))
    verify = runner(["loopuccino", "--version"])
    if verify.returncode == 0:
        lines.append("verify  {0}".format((verify.stdout or "").strip()))
    else:
        lines.append("verify  could not run the reinstalled CLI")
    return 0, lines
