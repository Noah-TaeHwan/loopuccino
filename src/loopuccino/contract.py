from __future__ import annotations

import re
from typing import List, Optional, Sequence, Tuple

from .model import Diagnostic, HandoffDocument, Section
from .parser import visible_text

# Each loop contract slot names the heading that declares it. A slot may list
# more than one accepted heading set; the first set whose headings all carry a
# visible body satisfies the slot. The pair form exists because the baseline
# handoff contract already declares slot three as two separate sections, and a
# third near-identical heading would be a trap rather than a check.
CONTRACT_SLOTS = (
    ("outcome and non-goals", (("outcome and non-goals",),)),
    ("authority and action boundary", (("authority and action boundary",),)),
    (
        "current state and next action",
        (("current state and next action",), ("current state", "next action")),
    ),
    ("acceptance evidence", (("acceptance evidence",),)),
    ("bounds, stopping, and handoff", (("bounds, stopping, and handoff",),)),
)

ACCEPTANCE_SLOT = "acceptance evidence"

# A placeholder line is exactly one `<...>` token containing no angle bracket,
# optionally preceded by a list marker and a `label:`, and optionally wrapped in
# backticks. Anything else on the line -- including a second token -- makes it
# real content, so CONTRACT-003 under-reports rather than guesses.
PLACEHOLDER_LINE_RE = re.compile(
    r"^\s*(?:[*-]\s+|\d+\.\s+)?"
    r"(?:[A-Za-z][A-Za-z0-9 _/-]*:\s*)?"
    r"`?<[^<>]*>`?\s*$"
)

# A declared evidence plane or success label, such as "- Structural: ..." or
# "- **Semantic**: ..." or "- Success conjunction: ...".
EVIDENCE_PLANE_RE = re.compile(
    r"^\s*(?:[*-]\s+)?\**(?:structural|semantic|operational|success)\b[^:\n]{0,32}:",
    re.IGNORECASE | re.MULTILINE,
)


def _resolve_slot(
    document: HandoffDocument,
    alternatives: Sequence[Sequence[str]],
) -> Tuple[List[Section], bool, bool]:
    """Return the sections that declare a slot, plus declared and satisfied flags."""
    declared: Optional[List[Section]] = None
    for headings in alternatives:
        sections = [document.sections.get(heading) for heading in headings]
        if any(section is None for section in sections):
            continue
        found = [section for section in sections if section is not None]
        if all(visible_text(section.body) for section in found):
            return found, True, True
        if declared is None:
            declared = found
    if declared is None:
        return [], False, False
    return declared, True, False


def _is_placeholder_only(text: str) -> bool:
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return False
    return all(PLACEHOLDER_LINE_RE.match(line) for line in lines)


def validate_contract(document: HandoffDocument) -> List[Diagnostic]:
    """Check that the five loop contract slots are declared, filled, and labelled.

    This layer reads structure only. It does not judge whether a declared
    outcome, boundary, oracle, or bound is the right one for the work.
    """
    diagnostics: List[Diagnostic] = []
    for slot, alternatives in CONTRACT_SLOTS:
        sections, declared, satisfied = _resolve_slot(document, alternatives)
        if not declared:
            diagnostics.append(
                Diagnostic(
                    severity="ERROR",
                    code="CONTRACT-001",
                    message="Loop contract slot is not declared: {0}".format(slot),
                    line=None,
                )
            )
            continue
        anchor = sections[0].start_line
        if not satisfied:
            diagnostics.append(
                Diagnostic(
                    severity="ERROR",
                    code="CONTRACT-002",
                    message="Loop contract slot is empty: {0}".format(slot),
                    line=anchor,
                )
            )
            continue
        if all(_is_placeholder_only(visible_text(item.body)) for item in sections):
            diagnostics.append(
                Diagnostic(
                    severity="ERROR",
                    code="CONTRACT-003",
                    message="Loop contract slot holds only unfilled placeholders: {0}".format(
                        slot
                    ),
                    line=anchor,
                )
            )
            continue
        if slot == ACCEPTANCE_SLOT and not EVIDENCE_PLANE_RE.search(
            visible_text(sections[0].body)
        ):
            diagnostics.append(
                Diagnostic(
                    severity="WARN",
                    code="CONTRACT-004",
                    message=(
                        "Acceptance evidence declares no structural, semantic, "
                        "operational, or success label"
                    ),
                    line=anchor,
                )
            )
    return diagnostics
