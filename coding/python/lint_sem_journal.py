"""Linter for Semantic Journal Markdown documents.

Detects common authoring mistakes that otherwise drop metadata or entries silently:
- blank-before-meta: blank line detaching an indented key: value line from its entry
- tag-in-action: #tag placed after " -> " (captured inside action instead of tags)
- invalid-header-priority: priority outside p0..p4 (e.g., p5) or placed after @scope
- malformed-header: almost-valid header (@meu projeto >, [X] >, @a>, @meu.projeto >)
- meta-missing-space: indented key:value missing a space after ":" (excludes URLs/times)
- meta-key-casing: uppercase/mixed-case key matching a conventional lowercase key
- invalid-due-date: due: value that is not a valid ISO YYYY-MM-DD calendar date
- unclosed-fence: fenced code block opened without a matching closing fence
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import pathlib
import re
import sys

from sem_journal import _FENCE_OPEN_RE, _IDENT_ALPHA, _META_LINE_RE, parse_entry


_RECOMMENDED_KEYS = {"when", "due", "why", "where", "who"}
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TAG_IN_ACTION_RE = re.compile(rf"(?:^|\s)#({_IDENT_ALPHA}(?:/{_IDENT_ALPHA})*)(?=\s|$)")
_BAD_PRIO_RANGE_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?P<prio>p(?:[5-9]|\d{2,}))\s+(?:@\S+\s+)?>"
)
_PRIO_AFTER_SCOPE_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?@\S+\s+(?P<prio>p\d+)\s+>"
)
_BAD_STATUS_RE = re.compile(r"^\s*(?:[-*]\s+)?\[(?P<st>[^\]])\]\s*(?:p\d+\s+)?(?:@\S+\s+)?>")
_SCOPE_WITH_SPACE_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?@[^\s>]+\s+[^\s>@]+(?:\s+[^\s>@]+)*\s+>"
)
_MISSING_SPACE_AROUND_GT_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?:"
    r"(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?@[^\s>]+>"
    r"|(?:\[[ ~!x-]\]|p[0-4])>"
    r"|(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?(?:@[^\s>]+\s+)?>\S"
    r")"
)
_INVALID_SCOPE_CHARS_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?@(?P<scope>[^\s>]+)\s+>"
)
_META_NO_SPACE_RE = re.compile(rf"^(?:[-*]\s+)?({_IDENT_ALPHA}):([^\s/].*)$")


@dataclass(frozen=True)
class LintWarning:
    line: int
    code: str
    message: str


def _is_valid_iso_date(value: str) -> bool:
    if not _ISO_DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def lint_document(text: str | None) -> list[LintWarning]:
    """Return lint warnings for a Semantic Journal Markdown document."""
    if not isinstance(text, str):
        return []

    warnings: list[LintWarning] = []
    stack: list[int] = []
    had_entry_before_blank = False
    fence_char: str | None = None
    fence_len = 0
    fence_start_line = 0

    for lineno, line in enumerate(text.splitlines(), start=1):
        trimmed = line.strip()

        if fence_char is not None:
            if len(trimmed) >= fence_len and set(trimmed) == {fence_char}:
                fence_char = None
                fence_len = 0
                fence_start_line = 0
            continue

        if fm := _FENCE_OPEN_RE.match(trimmed):
            indent = len(line) - len(line.lstrip(" \t"))
            while stack and stack[-1] >= indent:
                stack.pop()
            fence_char = fm.group(1)[0]
            fence_len = len(fm.group(1))
            fence_start_line = lineno
            had_entry_before_blank = False
            continue

        if not trimmed:
            had_entry_before_blank = bool(stack)
            stack.clear()
            continue

        indent = len(line) - len(line.lstrip(" \t"))
        entry = parse_entry(line, allow_empty_content=True)

        if entry is not None:
            had_entry_before_blank = False
            while stack and stack[-1] >= indent:
                stack.pop()
            stack.append(indent)

            if entry.action and _TAG_IN_ACTION_RE.search(entry.action):
                warnings.append(
                    LintWarning(
                        line=lineno,
                        code="tag-in-action",
                        message="Found #tag after ' -> '; move tags before ' -> ' to extract them.",
                    )
                )
            continue

        # Not a valid header — check header-like mistakes first
        if m := _BAD_PRIO_RANGE_RE.match(line):
            warnings.append(
                LintWarning(
                    line=lineno,
                    code="invalid-header-priority",
                    message=f"Priority '{m.group('prio')}' is out of range (valid: p0..p4).",
                )
            )
            had_entry_before_blank = False
            stack.clear()
            continue

        if m := _PRIO_AFTER_SCOPE_RE.match(line):
            warnings.append(
                LintWarning(
                    line=lineno,
                    code="invalid-header-priority",
                    message=f"Priority '{m.group('prio')}' must appear before @scope (and within p0..p4).",
                )
            )
            had_entry_before_blank = False
            stack.clear()
            continue

        if m := _BAD_STATUS_RE.match(line):
            if m.group("st") not in {" ", "~", "!", "x", "-"}:
                warnings.append(
                    LintWarning(
                        line=lineno,
                        code="malformed-header",
                        message=f"Invalid status '[{m.group('st')}]' (valid: [ ], [~], [!], [x], [-]).",
                    )
                )
                had_entry_before_blank = False
                stack.clear()
                continue

        if m := _INVALID_SCOPE_CHARS_RE.match(line):
            warnings.append(
                LintWarning(
                    line=lineno,
                    code="malformed-header",
                    message=f"Invalid @scope '{m.group('scope')}' (use letters, digits, '_', '-', '/').",
                )
            )
            had_entry_before_blank = False
            stack.clear()
            continue

        if _SCOPE_WITH_SPACE_RE.match(line):
            warnings.append(
                LintWarning(
                    line=lineno,
                    code="malformed-header",
                    message="Spaces are not allowed inside @scope (use CamelCase, '-', '_' or '/').",
                )
            )
            had_entry_before_blank = False
            stack.clear()
            continue

        if _MISSING_SPACE_AROUND_GT_RE.match(line) and (
            "@" in line.split(">", 1)[0] or "[" in line.split(">", 1)[0] or line.lstrip().startswith(">")
        ):
            warnings.append(
                LintWarning(
                    line=lineno,
                    code="malformed-header",
                    message="Header separator '>' requires space before (after @scope/[status]) and after.",
                )
            )
            had_entry_before_blank = False
            stack.clear()
            continue

        while stack and stack[-1] >= indent:
            stack.pop()

        if stack:
            if m := _META_LINE_RE.match(trimmed):
                key = m.group(1)
                val = m.group(2).strip()
                if key.lower() in _RECOMMENDED_KEYS and key != key.lower():
                    warnings.append(
                        LintWarning(
                            line=lineno,
                            code="meta-key-casing",
                            message=f"Use lowercase '{key.lower()}:' instead of '{key}:'.",
                        )
                    )
                if key.lower() == "due" and not _is_valid_iso_date(val):
                    warnings.append(
                        LintWarning(
                            line=lineno,
                            code="invalid-due-date",
                            message=f"Invalid due date '{val}' (expected valid ISO YYYY-MM-DD).",
                        )
                    )
            elif m := _META_NO_SPACE_RE.match(trimmed):
                key = m.group(1)
                if not trimmed.startswith(("http://", "https://")):
                    warnings.append(
                        LintWarning(
                            line=lineno,
                            code="meta-missing-space",
                            message=f"Missing space after ':' in '{key}:' (parsed as content instead of meta).",
                        )
                    )
        else:
            if had_entry_before_blank and indent > 0 and _META_LINE_RE.match(trimmed):
                warnings.append(
                    LintWarning(
                        line=lineno,
                        code="blank-before-meta",
                        message="Blank line before indented metadata detaches it from the previous entry.",
                    )
                )
            had_entry_before_blank = False

    if fence_char is not None:
        warnings.append(
            LintWarning(
                line=fence_start_line,
                code="unclosed-fence",
                message="Unclosed fenced code block swallows the rest of the file.",
            )
        )

    return warnings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python3 lint_sem_journal.py <file.md> [...]", file=sys.stderr)
        return 2

    exit_code = 0
    for arg in argv[1:]:
        path = pathlib.Path(arg)
        for w in lint_document(path.read_text(encoding="utf-8")):
            print(f"{path}:{w.line}: [{w.code}] {w.message}")
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
