"""Wire the loopuccino Agent Skill into per-agent skill directories.

Symlink platforms (claude/codex/agents) point back at the checkout so the
skill updates with the repository. Hermes deployments consume a copy inside
their own repository, so ``hermes`` copies instead of linking. This module
only touches the filesystem: no network, git, or shell calls.
"""
from __future__ import annotations

import shutil
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Optional

SKILL_NAME = "loopuccino"

SYMLINK_PLATFORMS = {
    "claude": Path(".claude") / "skills",
    "codex": Path(".codex") / "skills",
    "agents": Path(".agents") / "skills",
}


@dataclass(frozen=True)
class TargetState:
    platform: str
    path: Path
    status: str  # OK | MISSING | STALE | CONFLICT
    detail: str


def resolve_skill_source(explicit: Optional[Path], start: Path) -> Path:
    """Find the canonical skills/loopuccino package directory."""
    if explicit is not None:
        if (explicit / "SKILL.md").is_file():
            return explicit.resolve()
        raise FileNotFoundError("no SKILL.md under {0}".format(explicit))
    start = start.resolve()
    for base in [start, *start.parents]:
        candidate = base / "skills" / SKILL_NAME
        if (candidate / "SKILL.md").is_file():
            return candidate.resolve()
    raise FileNotFoundError(
        "cannot find skills/{0}/SKILL.md at or above {1}; "
        "run from a loopuccino checkout or pass --skill-dir".format(SKILL_NAME, start)
    )


def target_path(platform: str, home: Path, dest: Optional[Path]) -> Path:
    if platform == "hermes":
        if dest is None:
            raise ValueError("--platform hermes requires --dest <skills directory>")
        return dest / SKILL_NAME
    return home / SYMLINK_PLATFORMS[platform] / SKILL_NAME


def inspect_target(platform: str, path: Path, source: Path) -> TargetState:
    if platform == "hermes":
        if not path.exists():
            return TargetState(platform, path, "MISSING", "copy not present")
        if (path / "SKILL.md").is_file():
            return TargetState(platform, path, "OK", "copy present (contents not compared; use --force to refresh)")
        return TargetState(platform, path, "CONFLICT", "path exists without SKILL.md; refusing to touch")
    if path.is_symlink():
        if path.resolve() == source.resolve():
            return TargetState(platform, path, "OK", "symlink -> {0}".format(source))
        return TargetState(platform, path, "STALE", "symlink -> {0}".format(path.resolve()))
    if path.exists():
        return TargetState(platform, path, "CONFLICT", "real path exists; refusing to touch")
    return TargetState(platform, path, "MISSING", "not installed")


def apply_target(state: TargetState, source: Path, force: bool = False) -> TargetState:
    if state.status == "CONFLICT":
        return state
    if state.platform == "hermes":
        if state.status == "OK" and not force:
            return state
        # A symlink at the target must be unlinked, not rmtree'd: shutil.rmtree
        # refuses a top-level symlink and raises, so a refresh over a symlinked
        # destination would crash instead of replacing it with the copy.
        if state.path.is_symlink():
            state.path.unlink()
        elif state.path.exists():
            shutil.rmtree(state.path)
        shutil.copytree(source, state.path)
        return replace(state, status="OK", detail="copied from {0}".format(source))
    if state.status == "STALE":
        if not force:
            return state
        state.path.unlink()
    if state.status == "OK":
        return state
    state.path.parent.mkdir(parents=True, exist_ok=True)
    state.path.symlink_to(source)
    return replace(state, status="OK", detail="symlink -> {0}".format(source))
