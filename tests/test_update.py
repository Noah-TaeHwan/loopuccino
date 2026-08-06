"""update 명령의 진단·적용 로직 검사 (네트워크·git·셸 호출 없음)."""
from __future__ import annotations

from pathlib import Path

from loopuccino.update import fetch_latest_release, find_checkout, parse_version, read_checkout_version


def make_checkout(root: Path, version: str = "0.9.0") -> Path:
    checkout = root / "loopuccino"
    (checkout / "skills" / "loopuccino").mkdir(parents=True)
    (checkout / "skills" / "loopuccino" / "SKILL.md").write_text(
        "---\nname: loopuccino\n---\n", encoding="utf-8"
    )
    (checkout / "pyproject.toml").write_text(
        '[project]\nname = "loopuccino"\nversion = "{0}"\n'.format(version),
        encoding="utf-8",
    )
    return checkout


def test_find_checkout_from_cwd(tmp_path):
    checkout = make_checkout(tmp_path)
    home = tmp_path / "home"
    home.mkdir()
    assert find_checkout(checkout / "skills", home) == checkout


def test_find_checkout_from_skill_symlink(tmp_path):
    checkout = make_checkout(tmp_path)
    home = tmp_path / "home"
    link = home / ".claude" / "skills" / "loopuccino"
    link.parent.mkdir(parents=True)
    link.symlink_to(checkout / "skills" / "loopuccino")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    assert find_checkout(elsewhere, home) == checkout


def test_find_checkout_from_uv_receipt(tmp_path):
    checkout = make_checkout(tmp_path)
    home = tmp_path / "home"
    receipt = home / ".local" / "share" / "uv" / "tools" / "loopuccino" / "uv-receipt.toml"
    receipt.parent.mkdir(parents=True)
    receipt.write_text(
        '[tool]\nrequirements = [{{ name = "loopuccino", directory = "{0}" }}]\n'.format(checkout),
        encoding="utf-8",
    )
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    assert find_checkout(elsewhere, home) == checkout


def test_find_checkout_returns_none_when_nothing_matches(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    assert find_checkout(elsewhere, home) is None


def test_read_checkout_version(tmp_path):
    checkout = make_checkout(tmp_path, version="1.2.3")
    assert read_checkout_version(checkout) == "1.2.3"


def test_read_checkout_version_missing_file(tmp_path):
    assert read_checkout_version(tmp_path) is None


def test_fetch_latest_release_parses_tag():
    def fake_fetcher(url):
        assert "releases/latest" in url
        return '{"tag_name": "v0.9.0", "name": "v0.9.0 - update"}'

    assert fetch_latest_release(fetcher=fake_fetcher) == "0.9.0"


def test_fetch_latest_release_returns_none_on_error():
    def failing_fetcher(url):
        raise OSError("offline")

    assert fetch_latest_release(fetcher=failing_fetcher) is None


def test_fetch_latest_release_returns_none_on_bad_json():
    assert fetch_latest_release(fetcher=lambda url: "not json") is None


def test_parse_version():
    assert parse_version("0.9.0") == (0, 9, 0)
    assert parse_version("v0.10.1") == (0, 10, 1)
    assert parse_version("garbage") is None
