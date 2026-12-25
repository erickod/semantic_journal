"""Parser determinístico em 4 fases para a Semantic Journal DSL (v1.0.0)."""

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
_SEM_TYPE_RE = re.compile(rf"^%({_IDENT_ALPHA})$")
_LOCATION_RE = re.compile(rf"^\+({_IDENT_ALPHA})$")
_TAG_RE = re.compile(rf"^#({_IDENT_ALPHA}(?:/{_IDENT_ALPHA})*)$")


@dataclass(frozen=True)
class JournalEntry:
    """Representação estruturada de uma entrada Semantic Journal."""

    kind: Literal["task", "note"]
    status: str | None
    scope: str | None
    content: str
    priority: str | None = None
    sem_types: list[str] = field(default_factory=list)
    location: str | None = None
    due: str | None = None
    tags: list[str] = field(default_factory=list)
    action: str | None = None


def parse_entry(line: str | None) -> JournalEntry | None:
    """Executa o parsing determinístico em 4 fases sobre uma linha."""
    if not isinstance(line, str):
        return None

    # Fase 1: Cabeçalho ancorado (^)
    m1 = _PHASE1_RE.match(line)
    if not m1:
        return None

    status = m1.group("status")
    scope = m1.group("scope")
    body = m1.group("body")

    # Fase 2: Split no último " -> "
    m2 = _PHASE2_RE.match(body)
    if m2:
        main = m2.group("main")
        action: str | None = m2.group("action")
    else:
        main = body
        action = None

    # Fase 3: Consumo de metadados da direita para a esquerda
    tokens = main.split()
    priority: str | None = None
    due: str | None = None
    location: str | None = None
    sem_types: list[str] = []
    tags: list[str] = []

    while tokens:
        tok = tokens[-1]

        if (m := _PRIORITY_RE.match(tok)) and priority is None:
            priority = f"p{m.group(1)}"
        elif (m := _DUE_RE.match(tok)) and due is None:
            due = m.group(1)
        elif m := _SEM_TYPE_RE.match(tok):
            sem_types.insert(0, m.group(1))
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

    # Fase 4: Classificação
    return JournalEntry(
        kind="task" if status is not None else "note",
        status=status,
        scope=scope,
        content=content,
        priority=priority,
        sem_types=sem_types,
        location=location,
        due=due,
        tags=tags,
        action=action,
    )
