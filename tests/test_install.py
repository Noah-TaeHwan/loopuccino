from __future__ import annotations

from pathlib import Path

import pytest

from loopuccino.install import (
    SKILL_NAME,
    TargetState,
    apply_target,
    inspect_target,
    resolve_skill_source,
    target_path,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def make_skill_source(tmp_path):
    source = tmp_path / "checkout" / "skills" / SKILL_NAME
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text("---\nname: loopuccino\n---\n", encoding="utf-8")
    return source


def test_resolve_explicit_and_walk_up(tmp_path):
    source = make_skill_source(tmp_path)
    assert resolve_skill_source(source, tmp_path) == source.resolve()
    nested = source.parents[1] / "sub" / "dir"
    nested.mkdir(parents=True)
    assert resolve_skill_source(None, nested) == source.resolve()
    with pytest.raises(FileNotFoundError):
        resolve_skill_source(None, tmp_path / "elsewhere")


def test_resolve_repo_checkout_finds_real_package():
    assert resolve_skill_source(None, REPO_ROOT).name == SKILL_NAME


def test_target_path_per_platform(tmp_path):
    home = tmp_path / "home"
    assert target_path("claude", home, None) == home / ".claude" / "skills" / SKILL_NAME
    assert target_path("codex", home, None) == home / ".codex" / "skills" / SKILL_NAME
    assert target_path("agents", home, None) == home / ".agents" / "skills" / SKILL_NAME
    assert target_path("hermes", home, tmp_path / "v") == tmp_path / "v" / SKILL_NAME
    with pytest.raises(ValueError):
        target_path("hermes", home, None)


def test_symlink_lifecycle(tmp_path):
    source = make_skill_source(tmp_path)
    home = tmp_path / "home"
    path = target_path("claude", home, None)

    state = inspect_target("claude", path, source)
    assert state.status == "MISSING"

    applied = apply_target(state, source)
    assert applied.status == "OK" and path.is_symlink()
    assert path.resolve() == source.resolve()

    other = tmp_path / "other-skill"
    other.mkdir()
    (other / "SKILL.md").write_text("x", encoding="utf-8")
    path.unlink()
    path.symlink_to(other)
    stale = inspect_target("claude", path, source)
    assert stale.status == "STALE"
    assert apply_target(stale, source, force=False).status == "STALE"
    assert apply_target(stale, source, force=True).status == "OK"


def test_real_directory_is_never_touched(tmp_path):
    source = make_skill_source(tmp_path)
    home = tmp_path / "home"
    path = target_path("claude", home, None)
    path.parent.mkdir(parents=True)
    path.mkdir()
    (path / "keep.txt").write_text("keep", encoding="utf-8")
    state = inspect_target("claude", path, source)
    assert state.status == "CONFLICT"
    assert apply_target(state, source, force=True).status == "CONFLICT"
    assert (path / "keep.txt").exists()


def test_hermes_copy_lifecycle(tmp_path):
    source = make_skill_source(tmp_path)
    dest = tmp_path / "vault-skills"
    path = target_path("hermes", tmp_path / "home", dest)

    state = inspect_target("hermes", path, source)
    assert state.status == "MISSING"
    applied = apply_target(state, source)
    assert applied.status == "OK"
    assert (path / "SKILL.md").is_file() and not path.is_symlink()

    existing = inspect_target("hermes", path, source)
    assert existing.status == "OK"
    assert apply_target(existing, source, force=False).status == "OK"

    (path / "SKILL.md").write_text("stale", encoding="utf-8")
    refreshed = apply_target(inspect_target("hermes", path, source), source, force=True)
    assert refreshed.status == "OK"
    assert "name: loopuccino" in (path / "SKILL.md").read_text(encoding="utf-8")


def test_hermes_force_over_symlink_target_does_not_crash(tmp_path):
    """심링크가 hermes 타깃에 있으면 rmtree가 아니라 unlink로 대체해야 한다.

    이전에는 shutil.rmtree가 최상위 심링크에서 OSError를 던져 --force 새로고침이
    링크를 실복사로 교체하는 대신 크래시했다. 링크만 제거되고 링크 대상은 온전해야 한다.
    """
    source = make_skill_source(tmp_path)
    real = tmp_path / "linked-skill"
    real.mkdir()
    (real / "SKILL.md").write_text("---\nname: loopuccino\n---\n", encoding="utf-8")
    (real / "sentinel.txt").write_text("keep", encoding="utf-8")

    dest = tmp_path / "vault-skills"
    dest.mkdir()
    path = target_path("hermes", tmp_path / "home", dest)
    path.symlink_to(real)

    state = inspect_target("hermes", path, source)
    assert state.status == "OK"  # 심링크가 SKILL.md를 가리키니 OK로 보인다

    refreshed = apply_target(state, source, force=True)
    assert refreshed.status == "OK"
    assert not path.is_symlink()
    assert (path / "SKILL.md").is_file()
    assert (real / "sentinel.txt").exists()  # 링크 대상은 손대지 않는다
