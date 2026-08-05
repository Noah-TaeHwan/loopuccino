from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

from . import __version__
from .checker import validate
from .model import Diagnostic
from .parser import parse_markdown
from .scaffold import write_handoff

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


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "init":
        return run_init(args)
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
