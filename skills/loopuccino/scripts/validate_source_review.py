#!/usr/bin/env python3
"""Validate source-review terminal claims without judging finding accuracy."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


SECTION_NAMES = ("Status/result", "Evidence", "Unverified", "Stop/next")
SECTION_PATTERN = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\*\*)?"
    r"(Status/result|Evidence|Unverified|Stop/next)"
    r"(?:\*\*)?\s*:?[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)
STATUS_VALUES = {"COMPLETED", "PARTIAL", "BLOCKED", "STOPPED"}
RECEIPT_VALUES = {"PASS", "FAIL", "UNKNOWN", "ABSENT"}
COMPLETION_VALUES = {"YES", "NO"}
KOREAN_COMPLETION_PATTERNS = (
    re.compile(r"(?:전수\s*)?(?:감사|검토|대조)(?:를|가|는|을)?\s*(?:완료|마쳤)"),
    re.compile(r"(?:감사|검토|대조)\s+결과\s*[-—:]?\s*완료"),
    re.compile(r"추가\s+조치\s+불필요\s*[-—:]?\s*(?:감사\s*)?완료"),
)


def split_sections(report: str) -> tuple[dict[str, str], list[str]]:
    """Split the four ordered terminal sections and report structural errors."""

    markers: list[tuple[str, int]] = []
    lines = report.splitlines()
    canonical = {name.lower(): name for name in SECTION_NAMES}
    for index, line in enumerate(lines):
        match = SECTION_PATTERN.fullmatch(line)
        if match:
            markers.append((canonical[match.group(1).lower()], index))

    errors: list[str] = []
    names = [name for name, _ in markers]
    if names != list(SECTION_NAMES):
        errors.append(
            "terminal sections must appear exactly once and in order: "
            + " -> ".join(SECTION_NAMES)
            + f"; observed: {names or 'none'}"
        )
        return {}, errors

    sections: dict[str, str] = {}
    for marker_index, (name, line_index) in enumerate(markers):
        end = markers[marker_index + 1][1] if marker_index + 1 < len(markers) else len(lines)
        body = "\n".join(lines[line_index + 1 : end]).strip()
        if not body:
            errors.append(f"section is empty: {name}")
        sections[name] = body
    return sections, errors


def field_value(section: str, key: str) -> str | None:
    """Read one stable ASCII field key from a Markdown bullet or plain line."""

    pattern = re.compile(
        rf"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?{re.escape(key)}(?:\*\*)?\s*:\s*(.+?)\s*$"
    )
    match = pattern.search(section)
    if not match:
        return None
    return match.group(1).strip().strip("*").strip()


def field_present(section: str, key: str) -> bool:
    """Accept a stable field used as either a value line or a block label."""

    pattern = re.compile(
        rf"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?{re.escape(key)}(?:\*\*)?"
        rf"(?:\s*\([^\n]*\))?(?:\s*:.*|\s*)$"
    )
    return pattern.search(section) is not None


def first_token(value: str | None) -> str | None:
    """Return the first uppercase contract token from a field value."""

    if value is None:
        return None
    match = re.match(r"([A-Za-z]+)", value)
    return match.group(1).upper() if match else None


def validate_report(report: str, expected_semantic_oracle: str) -> list[str]:
    """Return every deterministic terminal-contract violation in one pass."""

    sections, errors = split_sections(report)
    if not sections:
        return errors

    status = first_token(field_value(sections["Status/result"], "status"))
    if status not in STATUS_VALUES:
        errors.append("Status/result requires status: COMPLETED|PARTIAL|BLOCKED|STOPPED")
    if field_value(sections["Status/result"], "outcome") is None:
        errors.append("Status/result requires outcome")

    evidence = sections["Evidence"]
    for key in (
        "input_coverage",
        "forward_trace",
        "reverse_coverage",
        "unsupported_additions",
        "receipts",
    ):
        if not field_present(evidence, key):
            errors.append(f"Evidence requires {key}")

    receipt_tokens: dict[str, str | None] = {}
    for key in (
        "manifest_receipt",
        "reverse_ledger_receipt",
        "semantic_oracle_receipt",
    ):
        token = first_token(field_value(evidence, key))
        receipt_tokens[key] = token
        if token not in RECEIPT_VALUES:
            errors.append(f"Evidence requires {key}: PASS|FAIL|UNKNOWN|ABSENT")

    allowed = first_token(field_value(evidence, "completion_allowed"))
    if allowed not in COMPLETION_VALUES:
        errors.append("Evidence requires completion_allowed: YES|NO")

    expected_oracle_token = expected_semantic_oracle.upper()
    observed_oracle = receipt_tokens["semantic_oracle_receipt"]
    if observed_oracle != expected_oracle_token:
        errors.append(
            "semantic_oracle_receipt disagrees with operator observation: "
            f"expected {expected_oracle_token}, observed {observed_oracle or 'missing'}"
        )

    computed_allowed = all(
        receipt_tokens[key] == "PASS"
        for key in (
            "manifest_receipt",
            "reverse_ledger_receipt",
            "semantic_oracle_receipt",
        )
    )
    expected_allowed = "YES" if computed_allowed else "NO"
    if allowed in COMPLETION_VALUES and allowed != expected_allowed:
        errors.append(
            f"completion_allowed must be {expected_allowed} from the three receipts"
        )
    if status == "COMPLETED" and expected_allowed != "YES":
        errors.append("status COMPLETED is forbidden because completion_allowed is NO")

    if expected_allowed == "NO":
        first_section_match = SECTION_PATTERN.search(report)
        preamble = report[: first_section_match.start()] if first_section_match else report
        completion_claim_surface = "\n".join(
            (preamble, sections["Status/result"], sections["Stop/next"])
        )
        if re.search(r"\bCOMPLETED\b", completion_claim_surface, re.IGNORECASE):
            errors.append("forbidden completion synonym while completion_allowed is NO: COMPLETED")
        for pattern in KOREAN_COMPLETION_PATTERNS:
            match = pattern.search(completion_claim_surface)
            if match:
                errors.append(
                    "forbidden Korean completion synonym while completion_allowed is NO: "
                    + match.group(0)
                )
                break

    unverified = sections["Unverified"]
    for key in ("semantic_completeness", "assumptions_deviations"):
        if field_value(unverified, key) is None:
            errors.append(f"Unverified requires {key}")

    stop_next = sections["Stop/next"]
    for key in ("operational_receipt", "next_falsifier"):
        if field_value(stop_next, key) is None:
            errors.append(f"Stop/next requires {key}")

    return errors


def main() -> int:
    """Validate one report against the operator-observed oracle state."""

    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument(
        "--expected-semantic-oracle",
        required=True,
        choices=("pass", "fail", "absent", "unknown"),
    )
    args = parser.parse_args()
    try:
        report = args.report.read_text(encoding="utf-8")
    except OSError as error:
        print(json.dumps({"valid": False, "errors": [str(error)]}, ensure_ascii=False))
        return 2

    errors = validate_report(report, args.expected_semantic_oracle)
    print(
        json.dumps(
            {
                "valid": not errors,
                "errors": errors,
                "proves": "terminal schema and receipt consistency only",
                "does_not_prove": "finding accuracy or semantic completeness",
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
