"""스킬로 배포되는 validate_source_review.py의 판정 로직 회귀 검사.

이 스크립트는 최종 보고의 종결 계약(4섹션·영수증 일관성)만 결정론적으로
판정하며, 발견의 정확성이나 의미 완전성은 판정하지 않는다. 여기서는 그
경계 안의 규칙 — 섹션 골격, 세 영수증에서 completion_allowed 재계산,
completion_allowed=NO일 때 완료 주장 차단(영·한) — 만 고정한다.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "skills" / "loopuccino" / "scripts" / "validate_source_review.py"


def _load():
    spec = importlib.util.spec_from_file_location("validate_source_review", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


vsr = _load()


def _report(status, receipts, completion_allowed, extra_stop=""):
    """네 섹션을 갖춘 최소 보고를 조립한다. receipts는 세 영수증 토큰."""
    manifest, reverse, semantic = receipts
    stop = "- operational_receipt: none\n- next_falsifier: re-run the oracle"
    if extra_stop:
        stop += "\n" + extra_stop
    return (
        "Status/result\n"
        "- status: {status}\n"
        "- outcome: the audit result\n\n"
        "Evidence\n"
        "- input_coverage: 10/10\n"
        "- forward_trace: done\n"
        "- reverse_coverage: done\n"
        "- unsupported_additions: 0\n"
        "- receipts: attached\n"
        "- manifest_receipt: {manifest}\n"
        "- reverse_ledger_receipt: {reverse}\n"
        "- semantic_oracle_receipt: {semantic}\n"
        "- completion_allowed: {allowed}\n\n"
        "Unverified\n"
        "- semantic_completeness: spot-checked\n"
        "- assumptions_deviations: none\n\n"
        "Stop/next\n"
        "{stop}\n"
    ).format(
        status=status,
        manifest=manifest,
        reverse=reverse,
        semantic=semantic,
        allowed=completion_allowed,
        stop=stop,
    )


def test_fully_consistent_completed_report_is_valid():
    report = _report("COMPLETED", ("PASS", "PASS", "PASS"), "YES")
    assert vsr.validate_report(report, "pass") == []


def test_consistent_partial_with_absent_oracle_is_valid():
    report = _report("PARTIAL", ("PASS", "PASS", "ABSENT"), "NO")
    assert vsr.validate_report(report, "absent") == []


def test_missing_section_reports_structure_error():
    report = _report("PARTIAL", ("PASS", "PASS", "ABSENT"), "NO")
    report = report.replace("Unverified\n", "")  # 필수 섹션 하나 제거
    errors = vsr.validate_report(report, "absent")
    assert any("terminal sections must appear" in e for e in errors)


def test_completion_allowed_recomputed_from_receipts():
    # 세 영수증 전부 PASS인데 completion_allowed를 NO로 속이면 잡아야 한다.
    report = _report("PARTIAL", ("PASS", "PASS", "PASS"), "NO")
    errors = vsr.validate_report(report, "pass")
    assert any("completion_allowed must be YES" in e for e in errors)


def test_completed_forbidden_when_completion_not_allowed():
    # 영수증 하나가 FAIL → completion_allowed는 NO여야 하고 COMPLETED는 금지.
    report = _report("COMPLETED", ("PASS", "PASS", "FAIL"), "NO")
    errors = vsr.validate_report(report, "fail")
    assert any("COMPLETED is forbidden" in e for e in errors)


def test_semantic_oracle_receipt_must_match_operator_observation():
    # 운영자는 fail을 관측했는데 보고는 PASS라고 적으면 불일치로 잡는다.
    report = _report("PARTIAL", ("PASS", "PASS", "PASS"), "YES")
    errors = vsr.validate_report(report, "fail")
    assert any("semantic_oracle_receipt disagrees" in e for e in errors)


def test_korean_completion_synonym_blocked_when_not_allowed():
    report = _report(
        "PARTIAL",
        ("PASS", "PASS", "ABSENT"),
        "NO",
        extra_stop="- note: 전수 감사를 완료",
    )
    errors = vsr.validate_report(report, "absent")
    assert any("Korean completion synonym" in e for e in errors)
