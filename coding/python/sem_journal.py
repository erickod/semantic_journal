"""4-phase deterministic parser for the Semantic Journal DSL (v1.0.0.draft)."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Literal


_PHASE1_RE = re.compile(
    r"^\s*(?:[-*]\s+)?"
    r"(?:\[(?P<status>[ ~!x-])\]\s+)?"
    r"(?:@(?P<scope>[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+(?:/[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+)*)\s+)?"
    r">\s+(?P<body>.+?)\s*$"
)
_PHASE2_RE = re.compile(r"^(?P<main>.+)\s+->\s+(?P<action>.+)$")

_PRIORITY_RE = re.compile(r"^p([0-3])$")
_DUE_RE = re.compile(r"^d:(\d{4}-\d{2}-\d{2})$")
_IDENT_ALPHA = r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9_-]*"
_TOKEN_RE = re.compile(rf"%{_IDENT_ALPHA}\([^)]*\)|\S+")
_SEM_TYPE_RE = re.compile(rf"^%({_IDENT_ALPHA})(?:\(([^)]*)\))?$")
_LOCATION_RE = re.compile(rf"^\+({_IDENT_ALPHA})$")
_TAG_RE = re.compile(rf"^#({_IDENT_ALPHA}(?:/{_IDENT_ALPHA})*)$")


@dataclass(frozen=True)
class JournalEntry:
    """Structured representation of a Semantic Journal entry."""

    kind: Literal["task", "note"]
    status: str | None
    scope: str | None
    content: str
    priority: str | None = None
    sem_types: list[str] = field(default_factory=list)
    sem_values: dict[str, str] = field(default_factory=dict)
    location: str | None = None
    due: str | None = None
    tags: list[str] = field(default_factory=list)
    action: str | None = None
    has_sublines: bool = False
    children: list[JournalEntry] = field(default_factory=list)


def parse_entry(line: str | None) -> JournalEntry | None:
    """Run the 4-phase deterministic parser on a single line."""
    if not isinstance(line, str):
        return None

    # Phase 1: Anchored header (^)
    m1 = _PHASE1_RE.match(line)
    if not m1:
        return None

    status = m1.group("status")
    scope = m1.group("scope")
    body = m1.group("body")

    has_sublines = False
    if re.search(r"\s+:$", body):
        body = re.sub(r"\s+:$", "", body)
        has_sublines = True

    # Phase 2: Split on the last " -> "
    m2 = _PHASE2_RE.match(body)
    if m2:
        main = m2.group("main")
        action: str | None = m2.group("action")
    else:
        main = body
        action = None

    # Phase 3: Right-to-left metadata consumption
    tokens = _TOKEN_RE.findall(main)
    priority: str | None = None
    due: str | None = None
    location: str | None = None
    sem_types: list[str] = []
    sem_values: dict[str, str] = {}
    tags: list[str] = []

    while tokens:
        tok = tokens[-1]

        if (m := _PRIORITY_RE.match(tok)) and priority is None:
            priority = f"p{m.group(1)}"
        elif (m := _DUE_RE.match(tok)) and due is None:
            due = m.group(1)
        elif m := _SEM_TYPE_RE.match(tok):
            sem_types.insert(0, m.group(1))
            if m.group(2) is not None:
                sem_values[m.group(1)] = m.group(2)
        elif (m := _LOCATION_RE.match(tok)) and location is None:
            location = m.group(1)
        elif m := _TAG_RE.match(tok):
            tags.insert(0, m.group(1))
        else:
            break

        tokens.pop()

    content = " ".join(tokens)
    if not content:
        return None

    # Phase 4: Classification
    return JournalEntry(
        kind="task" if status is not None else "note",
        status=status,
        scope=scope,
        content=content,
        priority=priority,
        sem_types=sem_types,
        sem_values=sem_values,
        location=location,
        due=due,
        tags=tags,
        action=action,
        has_sublines=has_sublines,
    )


def parse_document(text: str | None) -> list[JournalEntry]:
    """Parse a multi-line Markdown document into a tree of JournalEntry items."""
    if not isinstance(text, str):
        return []

    roots: list[JournalEntry] = []
    stack: list[tuple[int, JournalEntry]] = []

    for line in text.splitlines():
        entry = parse_entry(line)
        if entry is None:
            stack.clear()
            continue

        indent = len(line) - len(line.lstrip(" \t"))
        while stack and (stack[-1][0] >= indent or not stack[-1][1].has_sublines):
            stack.pop()

        if stack:
            parent = stack[-1][1]
            if entry.scope is None and parent.scope is not None:
                entry = JournalEntry(
                    kind=entry.kind,
                    status=entry.status,
                    scope=parent.scope,
                    content=entry.content,
                    priority=entry.priority,
                    sem_types=entry.sem_types,
                    sem_values=entry.sem_values,
                    location=entry.location,
                    due=entry.due,
                    tags=entry.tags,
                    action=entry.action,
                    has_sublines=entry.has_sublines,
                )
            parent.children.append(entry)
        else:
            roots.append(entry)

        stack.append((indent, entry))

    return roots
