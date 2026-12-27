"""Deterministic parser for the Semantic Journal DSL (v1.0.0-draft)."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Literal


_IDENT_ALPHA = r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9_-]*"
_PHASE1_RE = re.compile(
    r"^\s*(?:[-*]\s+)?"
    r"(?:\[(?P<status>[ ~!x-])\]\s+)?"
    r"(?:(?P<priority>p[0-4])\s+)?"
    r"(?:@(?P<scope>[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+(?:/[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+)*)\s+)?"
    r">(?:\s+(?P<body>.+?))?\s*$"
)
_PHASE2_RE = re.compile(r"^(?P<main>.+)\s+->\s+(?P<action>.+)$")
_TAG_RE = re.compile(rf"^#({_IDENT_ALPHA}(?:/{_IDENT_ALPHA})*)$")
_META_LINE_RE = re.compile(rf"^(?:[-*]\s+)?({_IDENT_ALPHA}):\s+(.+)$")
_FENCE_OPEN_RE = re.compile(r"^(`{3,}|~{3,})")


@dataclass
class JournalEntry:
    """Structured representation of a Semantic Journal entry."""

    kind: Literal["task", "note"]
    status: str | None
    priority: str | None
    scope: str | None
    content: str
    tags: list[str] = field(default_factory=list)
    action: str | None = None
    meta: dict[str, str | list[str]] = field(default_factory=dict)
    children: list[JournalEntry] = field(default_factory=list)


def parse_entry(line: str | None, *, allow_empty_content: bool = False) -> JournalEntry | None:
    """Run the 4-phase deterministic header parser on a single line."""
    if not isinstance(line, str):
        return None

    # Phase 1: Anchored header (^)
    m1 = _PHASE1_RE.match(line)
    if not m1:
        return None

    status = m1.group("status")
    priority = m1.group("priority")
    scope = m1.group("scope")
    body = m1.group("body") or ""

    if not body and not allow_empty_content:
        return None

    # Phase 2: Split on the last " -> "
    m2 = _PHASE2_RE.match(body)
    if m2:
        main = m2.group("main")
        action: str | None = m2.group("action")
    else:
        main = body
        action = None

    # Phase 3: Right-to-left #tag consumption
    tokens = main.split()
    tags: list[str] = []

    while tokens:
        if m := _TAG_RE.match(tokens[-1]):
            tags.insert(0, m.group(1))
            tokens.pop()
        else:
            break

    content = " ".join(tokens)
    if not content and not allow_empty_content:
        return None

    # Phase 4: Classification
    return JournalEntry(
        kind="task" if status is not None else "note",
        status=status,
        priority=priority,
        scope=scope,
        content=content,
        tags=tags,
        action=action,
    )


def _add_meta(meta: dict[str, str | list[str]], key: str, value: str) -> None:
    existing = meta.get(key)
    if existing is None:
        meta[key] = value
    elif isinstance(existing, list):
        existing.append(value)
    else:
        meta[key] = [existing, value]


def _prune_empty(entries: list[JournalEntry]) -> list[JournalEntry]:
    result: list[JournalEntry] = []
    for entry in entries:
        entry.children = _prune_empty(entry.children)
        if entry.content or entry.meta or entry.children:
            result.append(entry)
    return result


def parse_document(text: str | None) -> list[JournalEntry]:
    """Parse a multi-line Markdown document into a tree of JournalEntry blocks."""
    if not isinstance(text, str):
        return []

    roots: list[JournalEntry] = []
    stack: list[tuple[int, JournalEntry]] = []
    fence_char: str | None = None
    fence_len = 0

    for line in text.splitlines():
        trimmed = line.strip()

        if fence_char is not None:
            if (
                len(trimmed) >= fence_len
                and set(trimmed) == {fence_char}
            ):
                fence_char = None
                fence_len = 0
            continue

        if fm := _FENCE_OPEN_RE.match(trimmed):
            indent = len(line) - len(line.lstrip(" \t"))
            while stack and stack[-1][0] >= indent:
                stack.pop()
            fence_char = fm.group(1)[0]
            fence_len = len(fm.group(1))
            continue

        if not trimmed:
            stack.clear()
            continue

        indent = len(line) - len(line.lstrip(" \t"))
        entry = parse_entry(line, allow_empty_content=True)

        if entry is not None:
            while stack and stack[-1][0] >= indent:
                stack.pop()

            if stack:
                parent = stack[-1][1]
                if entry.scope is None and parent.scope is not None:
                    entry.scope = parent.scope
                parent.children.append(entry)
            else:
                roots.append(entry)

            stack.append((indent, entry))
        else:
            while stack and stack[-1][0] >= indent:
                stack.pop()

            if stack:
                owner = stack[-1][1]
                if m := _META_LINE_RE.match(trimmed):
                    _add_meta(owner.meta, m.group(1), m.group(2))
                else:
                    owner.content = f"{owner.content}\n{trimmed}" if owner.content else trimmed
            else:
                stack.clear()

    return _prune_empty(roots)
