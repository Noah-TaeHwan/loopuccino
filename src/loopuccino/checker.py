from __future__ import annotations

import re
from typing import Dict, FrozenSet, List, Optional

from .contract import validate_contract
from .model import Diagnostic, HandoffDocument, Section
from .parser import parse_key_values, visible_text

REQUIRED_SECTIONS = (
    "state",
    "goal",
    "current state",
    "done",
    "blocked",
    "changed files",
    "verification",
    "next action",
    "resume command",
)

ALLOWED_STATES: FrozenSet[str] = frozenset(
    {
        "planned",
        "in_progress",
        "blocked",
        "ready_for_review",
        "verified",
        "handed_off",
        "closed",
    }
)

# ``in_progress`` and ``blocked`` may stay themselves: a durable loop lives in
# ``in_progress`` across rounds, and a ``blocked`` loop can record a fresh reason
# while still blocked. The card is a living handoff, so a same-state update that
# records progress is legitimate, not a contract violation. ``planned`` keeps its
# self-loop for the same reason; the checkpoint states (ready_for_review,
# verified, handed_off, closed) do not, because re-declaring them in a handoff
# signals a real transition rather than continued work.
ALLOWED_TRANSITIONS: Dict[str, FrozenSet[str]] = {
    "planned": frozenset({"planned", "in_progress"}),
    "in_progress": frozenset({"in_progress", "blocked", "ready_for_review", "handed_off"}),
    "blocked": frozenset({"blocked", "in_progress", "closed"}),
    "ready_for_review": frozenset({"verified", "in_progress"}),
    "verified": frozenset({"handed_off", "closed"}),
    "handed_off": frozenset({"in_progress", "closed"}),
    "closed": frozenset(),
}

PASSING_RESULTS: FrozenSet[str] = frozenset(
    {"pass", "passed", "success", "successful", "green"}
)
BLOCKED_NONE_VALUES: FrozenSet[str] = frozenset(
    {"", "none", "n/a", "na", "not blocked", "no"}
)
VERIFICATION_FIELD_RE = re.compile(
    r"^\s*[*-]\s+(command|result)\s*:\s*(.*?)\s*$", re.IGNORECASE
)
RESUME_HINT_RE = re.compile(
    r"`[^`]+`|(?:^|\s)/(?:[^\s]+)|"
    r"(?:^|\s)[A-Za-z0-9_.-]+/[^\s]+|"
    r"(?:^|\s)[A-Za-z0-9_.-]+\.(?:md|py|toml|yaml|yml)|"
    r"(?:^|\s)(?:pytest|python\d*|uv|npm|pnpm|yarn|git|make|"
    r"cargo|go|node|bun|ruby|bash|sh|zsh)(?:\s|$)",
    re.IGNORECASE,
)
BLOCKED_FIELDS = ("reason", "owner", "decision_needed")


def _visible_body(section: Optional[Section]) -> str:
    if section is None:
        return ""
    return visible_text(section.body)


def _diagnostic(
    severity: str,
    code: str,
    message: str,
    section: Optional[Section],
) -> Diagnostic:
    return Diagnostic(
        severity=severity,
        code=code,
        message=message,
        line=section.start_line if section else None,
    )


def _verification_entries(section: Optional[Section]) -> List[Dict[str, str]]:
    if section is None:
        return []
    entries: List[Dict[str, str]] = []
    current: Dict[str, str] = {}
    for line in section.body.splitlines():
        match = VERIFICATION_FIELD_RE.match(line)
        if not match:
            continue
        key = match.group(1).casefold()
        if key == "command" and current:
            entries.append(current)
            current = {}
        current[key] = match.group(2).strip()
    if current:
        entries.append(current)
    return entries


def _has_passing_verification(section: Optional[Section]) -> bool:
    for entry in _verification_entries(section):
        command = entry.get("command", "").strip()
        result = entry.get("result", "").casefold().strip()
        if command and result in PASSING_RESULTS:
            return True
    return False


def _has_resume_hint(document: HandoffDocument) -> bool:
    bodies = [
        _visible_body(document.sections.get("next action")),
        _visible_body(document.sections.get("resume command")),
    ]
    if any(not body for body in bodies):
        return False
    return bool(RESUME_HINT_RE.search("\n".join(bodies)))


def _validate_blocked(document: HandoffDocument) -> List[Diagnostic]:
    section = document.sections.get("blocked")
    visible_body = _visible_body(section)
    if section is None or not visible_body:
        return []
    values = parse_key_values(visible_body)
    if values and all(
        key in values
        and values[key].casefold().strip() in BLOCKED_NONE_VALUES
        for key in BLOCKED_FIELDS
    ):
        return []
    missing = [
        key
        for key in BLOCKED_FIELDS
        if key not in values
        or values[key].casefold().strip() in BLOCKED_NONE_VALUES
    ]
    if not missing:
        return []
    return [
        _diagnostic(
            "ERROR",
            "RESUME-001",
            "Blocked requires non-empty reason, owner, and decision_needed",
            section,
        )
    ]


def validate(document: HandoffDocument, contract: bool = False) -> List[Diagnostic]:
    """Validate the handoff contract, and the loop contract when asked.

    The loop contract layer is opt-in. Without ``contract`` the returned
    diagnostics are exactly the handoff contract diagnostics, so a document that
    never adopted the loop contract is never failed for omitting it.
    """
    diagnostics: List[Diagnostic] = []
    for required in REQUIRED_SECTIONS:
        section = document.sections.get(required)
        if section is None:
            diagnostics.append(
                _diagnostic(
                    "ERROR",
                    "STRUCT-001",
                    "Missing required section: {0}".format(required),
                    None,
                )
            )
        elif not _visible_body(section):
            diagnostics.append(
                _diagnostic(
                    "ERROR",
                    "STRUCT-002",
                    "Required section is empty: {0}".format(required),
                    section,
                )
            )

    state_section = document.sections.get("state")
    state = document.state_fields.get("state", "").casefold().strip()
    previous_state = document.state_fields.get("previous_state", "").casefold().strip()
    if state not in ALLOWED_STATES:
        diagnostics.append(
            _diagnostic(
                "ERROR",
                "STATE-001",
                "State must be one of: {0}".format(", ".join(sorted(ALLOWED_STATES))),
                state_section,
            )
        )
    elif previous_state:
        if previous_state not in ALLOWED_STATES:
            diagnostics.append(
                _diagnostic(
                    "ERROR",
                    "STATE-002",
                    "previous_state is not a recognized state: {0}".format(previous_state),
                    state_section,
                )
            )
        elif state not in ALLOWED_TRANSITIONS[previous_state]:
            diagnostics.append(
                _diagnostic(
                    "ERROR",
                    "STATE-002",
                    "Invalid state transition: {0} -> {1}".format(previous_state, state),
                    state_section,
                )
            )

    diagnostics.extend(_validate_blocked(document))

    verification_section = document.sections.get("verification")
    has_passing_verification = _has_passing_verification(verification_section)
    if not has_passing_verification:
        if state in {"verified", "closed"}:
            diagnostics.append(
                _diagnostic(
                    "ERROR",
                    "STATE-003",
                    "verified and closed states require a passing verification result",
                    verification_section,
                )
            )
        else:
            diagnostics.append(
                _diagnostic(
                    "WARN",
                    "EVIDENCE-001",
                    "Verification has no passing command or result",
                    verification_section,
                )
            )

    if not _has_resume_hint(document):
        diagnostics.append(
            _diagnostic(
                "WARN",
                "RESUME-002",
                "Next action or Resume command has no explicit target or command",
                document.sections.get("next action")
                or document.sections.get("resume command"),
            )
        )

    if contract:
        diagnostics.extend(validate_contract(document))
    return diagnostics
