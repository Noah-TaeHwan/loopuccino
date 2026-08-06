from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional, Sequence

from . import __version__
from .checker import validate
from .install import (
    SKILL_NAME,
    SYMLINK_PLATFORMS,
    apply_target,
    inspect_target,
    resolve_skill_source,
    target_path,
)
from .model import Diagnostic
from .parser import parse_markdown
from .scaffold import write_handoff
from .status import StatusError, read_status, render_status
from .update import (
    apply_actions,
    apply_update,
    build_report,
    fetch_latest_release,
    find_checkout,
    read_checkout_version,
    render_report,
)

DEFAULT_HANDOFF_PATH = "handoff.md"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="loopuccino",
        description="Check a handoff.md contract for resumable AI coding work.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s " + __version__,
    )
    subparsers = parser.add_subparsers(dest="command")
    check_parser = subparsers.add_parser(
        "check",
        help="check one handoff Markdown file",
    )
    check_parser.add_argument("path", nargs="?")
    check_parser.add_argument(
        "--contract",
        action="store_true",
        help="also check the five loop contract slots",
    )
    init_parser = subparsers.add_parser(
        "init",
        help="write a starter handoff Markdown file",
    )
    init_parser.add_argument("path", nargs="?", default=DEFAULT_HANDOFF_PATH)
    init_parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite an existing file",
    )
    status_parser = subparsers.add_parser(
        "status",
        help="print a loop's state, latest events, and next action",
    )
    status_parser.add_argument("path")
    status_parser.add_argument(
        "--all",
        action="store_true",
        help="print every event read from the loop log, not only the latest",
    )
    install_parser = subparsers.add_parser(
        "install",
        help="wire the loopuccino Agent Skill into agent skill directories",
    )
    install_parser.add_argument(
        "--platform",
        required=True,
        choices=["claude", "codex", "agents", "hermes"],
    )
    install_parser.add_argument(
        "--apply",
        action="store_true",
        help="perform the change (default: report only)",
    )
    install_parser.add_argument(
        "--force",
        action="store_true",
        help="replace a stale symlink or refresh an existing hermes copy",
    )
    install_parser.add_argument(
        "--dest",
        help="hermes skills directory (required for --platform hermes)",
    )
    install_parser.add_argument(
        "--skill-dir",
        help="explicit path to the skills/loopuccino package",
    )
    update_parser = subparsers.add_parser(
        "update",
        help="diagnose CLI/checkout/skill drift; --apply pulls and reinstalls",
    )
    update_parser.add_argument(
        "--apply",
        action="store_true",
        help="perform the update (default: report only)",
    )
    return parser


def format_diagnostic(diagnostic: Diagnostic) -> str:
    location = "line {0}".format(diagnostic.line) if diagnostic.line else ""
    return "{0:<5} {1:<12} {2:<8} {3}".format(
        diagnostic.severity,
        diagnostic.code,
        location,
        diagnostic.message,
    ).rstrip()


def render_result(path: Path, diagnostics: Sequence[Diagnostic]) -> str:
    errors = sum(item.severity == "ERROR" for item in diagnostics)
    warnings = sum(item.severity == "WARN" for item in diagnostics)
    lines = ["loopuccino check: {0}".format(path), ""]
    if errors == 0:
        lines.append("PASS  CHECK-OK     Required handoff contract checks passed")
    lines.extend(format_diagnostic(item) for item in diagnostics)
    lines.extend(
        [
            "",
            "Result: {0} ({1} errors, {2} warnings)".format(
                "FAIL" if errors else "PASS", errors, warnings
            ),
        ]
    )
    return "\n".join(lines)


def run_init(args: argparse.Namespace) -> int:
    path = Path(args.path)
    try:
        write_handoff(path, force=args.force)
    except FileExistsError:
        print(
            "loopuccino: {0} already exists; pass --force to overwrite".format(path),
            file=sys.stderr,
        )
        return 2
    except (OSError, UnicodeError) as exc:
        print("loopuccino: cannot write {0}: {1}".format(path, exc), file=sys.stderr)
        return 2
    print("loopuccino init: wrote {0}".format(path))
    return 0


def run_status(args: argparse.Namespace) -> int:
    path = Path(args.path)
    try:
        status = read_status(path)
    except (OSError, UnicodeError) as exc:
        print("loopuccino: cannot read {0}: {1}".format(path, exc), file=sys.stderr)
        return 2
    except StatusError as exc:
        print("loopuccino: {0}".format(exc), file=sys.stderr)
        return 2
    # Corruption is reported, but on stderr: the status report itself stays a
    # fixed three-field surface that other tools can parse.
    if status.skipped:
        print(
            "loopuccino: skipped {0} unparsable line(s) in {1}".format(
                status.skipped, status.log_path
            ),
            file=sys.stderr,
        )
    print(render_status(status, show_all=args.all))
    return 0


def run_install(args: argparse.Namespace) -> int:
    try:
        source = resolve_skill_source(
            Path(args.skill_dir) if args.skill_dir else None, Path.cwd()
        )
    except FileNotFoundError as exc:
        print("loopuccino: {0}".format(exc), file=sys.stderr)
        return 2
    home = Path(os.environ.get("LOOPUCCINO_HOME") or Path.home())
    try:
        path = target_path(args.platform, home, Path(args.dest) if args.dest else None)
    except ValueError as exc:
        print("loopuccino: {0}".format(exc), file=sys.stderr)
        return 2
    state = inspect_target(args.platform, path, source)
    if args.apply:
        state = apply_target(state, source, force=args.force)
    print("loopuccino install: platform={0}".format(args.platform))
    print("source  {0}".format(source))
    print("target  {0}".format(path))
    print("status  {0:<8} {1}".format(state.status, state.detail))
    if not args.apply and state.status != "OK":
        print("run again with --apply to perform the change")
    if args.apply and state.status == "STALE":
        print("pass --force to replace the stale symlink")
    if args.platform == "hermes" and state.status == "OK" and args.apply:
        print(
            "hermes copy written; commit it in the destination repository "
            "and redeploy so the runtime picks it up"
        )
    return 0 if state.status == "OK" else 1


def run_update(args: argparse.Namespace) -> int:
    home = Path(os.environ.get("LOOPUCCINO_HOME") or Path.home())
    checkout = find_checkout(Path.cwd(), home)
    if checkout is None:
        print(
            "loopuccino: cannot locate a loopuccino checkout "
            "(run inside one, or install the skill first)",
            file=sys.stderr,
        )
        return 2
    source = checkout / "skills" / SKILL_NAME
    states = [
        inspect_target(platform, home / relative / SKILL_NAME, source)
        for platform, relative in sorted(SYMLINK_PLATFORMS.items())
    ]
    report = build_report(
        checkout=checkout,
        cli_version=__version__,
        checkout_version=read_checkout_version(checkout),
        latest_release=fetch_latest_release(),
        skill_states=states,
    )
    print(render_report(report))
    if not args.apply:
        return 0
    if not apply_actions(report):
        print("nothing for --apply to do" if report.actions else "nothing to apply")
        return 0
    code, lines = apply_update(
        checkout, home, lambda cmd: subprocess.run(cmd, capture_output=True, text=True)
    )
    for line in lines:
        print(line)
    return code


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "init":
        return run_init(args)
    if args.command == "status":
        return run_status(args)
    if args.command == "install":
        return run_install(args)
    if args.command == "update":
        try:
            return run_update(args)
        except Exception as exc:
            print(
                "loopuccino: unexpected update error: {0}".format(exc),
                file=sys.stderr,
            )
            return 3
    if args.command != "check":
        parser.print_help(sys.stderr)
        return 2
    if not args.path:
        print("loopuccino check requires an input path", file=sys.stderr)
        return 2
    path = Path(args.path)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print("loopuccino: cannot read {0}: {1}".format(path, exc), file=sys.stderr)
        return 2

    try:
        diagnostics = validate(parse_markdown(text, path), contract=args.contract)
    except Exception as exc:
        print("loopuccino: unexpected checker error: {0}".format(exc), file=sys.stderr)
        return 3

    print(render_result(path, diagnostics))
    return 1 if any(item.severity == "ERROR" for item in diagnostics) else 0
