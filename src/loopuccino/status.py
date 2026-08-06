"""Report where a loop stands, from its contract card and the loop log.

A persistent loop keeps two surfaces beside each other: the contract card,
which a human reads, and ``loop-log.jsonl``, an append-only machine record
of what each round did. ``loopuccino status`` reads both and prints three
lines — state, latest event, next action — so progress can be checked
without interrupting the executor.

Like ``check``, this reads and writes nothing. Malformed log lines are
skipped rather than fatal: the log is append-only and written while the
loop runs, so a half-written final line is an expected state, not a
reason to refuse to report the events before it.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .parser import parse_markdown, visible_text

LOG_NAME = "loop-log.jsonl"
LOG_TAIL = 3

# The card and loop log are written by other agents, so their strings are
# untrusted. They are printed to a human's terminal, where C0/C1 control bytes
# (escape sequences, carriage returns) could rewrite the line or drive the
# terminal. Strip them before rendering; the status surface is single-line text.
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")


def sanitize(value: str) -> str:
    """Remove terminal control characters from an untrusted display string."""
    return _CONTROL_RE.sub("", value)

NO_LOG = "no loop log beside the card"
NO_EVENTS = "no readable events in the loop log"
NO_NEXT = "no next action recorded in the card"

LABEL_WIDTH = 6


class StatusError(Exception):
    """The file is not a loop contract card this command can report on."""


@dataclass(frozen=True)
class LoopStatus:
    card: Path
    state: str
    mode: Optional[str]
    next_action: Optional[str]
    log_path: Path
    log_exists: bool
    events: List[Dict[str, object]]  # newest first, at most LOG_TAIL
    skipped: int


def clean_value(value: str) -> str:
    """Reduce a card field to the value itself.

    Card fields carry Markdown backticks, and the template writes mode as
    ``<mode> because <reason>``. The status line wants the mode, not the
    justification, which stays in the card where it was approved.
    """
    text = sanitize(value).replace("`", "").strip()
    head, separator, _ = text.partition(" because ")
    return head.strip() if separator else text


def first_line(body: str) -> Optional[str]:
    """Return the first line of a section's first paragraph, if it has one."""
    for line in visible_text(body).splitlines():
        if line.strip():
            return sanitize(line.strip())
    return None


def read_log(path: Path, limit: int = LOG_TAIL) -> Tuple[List[Dict[str, object]], int]:
    """Read the trailing events of a loop log, newest first.

    Returns the events and the number of lines that could not be parsed as
    a JSON object. Blank lines are not counted: they are formatting, not
    corruption.
    """
    events: List[Dict[str, object]] = []
    skipped = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            skipped += 1
            continue
        if not isinstance(event, dict):
            skipped += 1
            continue
        events.append(event)
    tail = events[-limit:] if limit > 0 else []
    tail.reverse()
    return tail, skipped


def read_status(card: Path) -> LoopStatus:
    """Collect a loop's status from its card and any log beside it."""
    document = parse_markdown(card.read_text(encoding="utf-8"), card)
    if "state" not in document.sections:
        raise StatusError("{0} has no `## State` section".format(card))
    state = document.state_fields.get("state")
    if not state:
        raise StatusError("{0} declares no `state` value".format(card))
    mode = document.state_fields.get("mode")
    next_section = document.sections.get("next action")

    log_path = card.parent / LOG_NAME
    log_exists = log_path.is_file()
    events, skipped = read_log(log_path) if log_exists else ([], 0)

    return LoopStatus(
        card=card,
        state=clean_value(state),
        mode=clean_value(mode) if mode else None,
        next_action=first_line(next_section.body) if next_section else None,
        log_path=log_path,
        log_exists=log_exists,
        events=events,
        skipped=skipped,
    )


def format_event(event: Dict[str, object]) -> str:
    """Render one log event as a status line, tolerating missing fields."""
    result = event.get("result")
    if not isinstance(result, dict):
        result = {}
    prefix = ""
    if event.get("round") is not None:
        prefix = "[round {0}] ".format(sanitize(str(event["round"])))
    line = "{0}{1}: {2}".format(
        prefix,
        sanitize(str(event.get("actor") or "unknown")),
        sanitize(str(result.get("status") or "unknown")),
    )
    reason = result.get("reason")
    if reason:
        line += " — {0}".format(sanitize(str(reason)))
    return line


def render_row(label: str, value: str) -> str:
    return "{0:<{1}} {2}".format(label, LABEL_WIDTH, value)


def render_status(status: LoopStatus, show_all: bool = False) -> str:
    """Render the three-line status report."""
    state = status.state
    if status.mode:
        state += " (mode: {0})".format(status.mode)
    lines = [render_row("state", state)]

    if not status.log_exists:
        lines.append(render_row("last", NO_LOG))
    elif not status.events:
        lines.append(render_row("last", NO_EVENTS))
    else:
        shown = status.events if show_all else status.events[:1]
        lines.extend(render_row("last", format_event(event)) for event in shown)

    lines.append(render_row("next", status.next_action or NO_NEXT))
    return "\n".join(lines)
