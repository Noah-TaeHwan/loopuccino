"""skills/loopuccino 패키지의 구조·링크 무결성 검사."""
from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "loopuccino"

LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)#\s]+)\)")


def iter_markdown_links(text):
    """마크다운 본문에서 상대 링크 대상만 추린다(외부 URL 제외)."""
    return [
        target
        for target in LINK_PATTERN.findall(text)
        if not target.startswith(("http://", "https://", "mailto:"))
    ]


def test_skill_md_exists_with_loopuccino_name():
    skill = SKILL_DIR / "SKILL.md"
    assert skill.is_file()
    text = skill.read_text(encoding="utf-8")
    assert text.startswith("---")
    assert "name: loopuccino" in text
    assert "루프 엔지니어링" in text  # 한국어 트리거
    assert "loop engineering" in text.lower()  # 영어 트리거


def test_all_relative_links_resolve():
    broken = []
    for md in sorted(SKILL_DIR.rglob("*.md")):
        for target in iter_markdown_links(md.read_text(encoding="utf-8")):
            if not (md.parent / target).exists():
                broken.append("{0} -> {1}".format(md.relative_to(REPO_ROOT), target))
    assert broken == [], "broken links: {0}".format(broken)


def test_harness_reference_and_templates_exist():
    assert (SKILL_DIR / "references" / "claude-code-goal-loop.md").is_file()
    goal = SKILL_DIR / "references" / "templates" / "goal.md"
    loop = SKILL_DIR / "references" / "templates" / "loop.md"
    assert goal.is_file() and loop.is_file()
    assert "{{ORACLE_COMMANDS}}" in goal.read_text(encoding="utf-8")
    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "references/claude-code-goal-loop.md" in skill_text


def test_contract_card_gate_present():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "## Contract card and approval gate" in text
    assert "Assumptions" in text
    assert "loopuccino check" in text
    goal = (SKILL_DIR / "references" / "templates" / "goal.md").read_text(encoding="utf-8")
    assert "contract card" in goal


def test_interview_mode_reference_present():
    ref = SKILL_DIR / "references" / "interview.md"
    assert ref.is_file()
    ref_text = ref.read_text(encoding="utf-8")
    assert "six questions" in ref_text.lower()
    assert "execution tier" in ref_text.lower()
    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "five-question" not in skill_text
    assert "references/interview.md" in skill_text
    assert "future reference" not in skill_text


def test_ledger_patterns_reference_present():
    ref = SKILL_DIR / "references" / "ledger-patterns.md"
    assert ref.is_file()
    assert "Minimal adoption ladder" in ref.read_text(encoding="utf-8")
    assert "references/ledger-patterns.md" in (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "ledger-patterns.md" in (SKILL_DIR / "references" / "loop-state.md").read_text(encoding="utf-8")


def test_research_basis_reference_present():
    ref = SKILL_DIR / "references" / "research-basis.md"
    assert ref.is_file()
    assert "Rejected on evidence" in ref.read_text(encoding="utf-8")
    assert "references/research-basis.md" in (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")


def test_decision_split_guidance_present():
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "Decision split" in skill
    interview = (SKILL_DIR / "references" / "interview.md").read_text(encoding="utf-8")
    assert "user's vocabulary" in interview
    assert "before/after excerpts" in interview
    card = (SKILL_DIR / "assets" / "loop-contract.md").read_text(encoding="utf-8")
    assert "Decision split" in card


def test_loop_log_guidance_present():
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "loop log" in skill
    assert "loop-log.jsonl" in skill
    ledger = (SKILL_DIR / "references" / "ledger-patterns.md").read_text(encoding="utf-8")
    assert "loop-log.jsonl" in ledger
    assert "structure, not content" in ledger.lower() or "structure rather than content" in ledger.lower()


def test_retrospective_guidance_present():
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "## Retrospectives" in skill
    assert "loop-lessons.md" in skill
    ledger = (SKILL_DIR / "references" / "ledger-patterns.md").read_text(encoding="utf-8")
    assert "### Lesson:" in ledger
    orch = (SKILL_DIR / "references" / "orchestration.md").read_text(encoding="utf-8")
    assert "dispatch brief" in orch.lower()
    assert (SKILL_DIR / "assets" / "loop-lessons.md").is_file()
    basis = (SKILL_DIR / "references" / "research-basis.md").read_text(encoding="utf-8")
    assert "Self-Correct" in basis


def test_execution_tier_reference_present():
    ref = SKILL_DIR / "references" / "execution-tier.md"
    assert ref.is_file()
    text = ref.read_text(encoding="utf-8")
    for token in ("deep", "standard", "light", "## Presets", "## Recommendation signals"):
        assert token in text, "missing: {0}".format(token)


def test_execution_tier_in_skill_gate():
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "Execution tier" in skill
    assert "references/execution-tier.md" in skill


def test_execution_tier_in_dispatch_brief():
    orch = (SKILL_DIR / "references" / "orchestration.md").read_text(encoding="utf-8")
    assert "execution tier" in orch.lower()


def test_execution_tier_harness_mapping():
    adapter = (SKILL_DIR / "references" / "claude-code-goal-loop.md").read_text(encoding="utf-8")
    assert "## Execution tier mapping" in adapter
    assert "execution-tier.md" in adapter
