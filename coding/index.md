# Semantic Journal — Implementations and Parsing Architecture

This directory contains the reference implementations of the deterministic parser defined in [`specification.md`](../specification.md), along with their test suites.

---

## Available Implementations

| Language / Target | File | Tests | Verification Command |
| :--- | :--- | :--- | :--- |
| **Lua / Space Lua** (SilverBullet) | [`lua/sem_journal.lua`](./lua/sem_journal.lua) | [`lua/test_sem_journal.lua`](./lua/test_sem_journal.lua) | `luajit test_sem_journal.lua` |
| **Python 3** | [`python/sem_journal.py`](./python/sem_journal.py) | [`python/test_sem_journal.py`](./python/test_sem_journal.py) | `python3 -m unittest test_sem_journal.py` |
| **Python 3 Linter** | [`python/lint_sem_journal.py`](./python/lint_sem_journal.py) | [`python/test_lint_sem_journal.py`](./python/test_lint_sem_journal.py) | `python3 -m unittest test_lint_sem_journal.py` |

---

## Parsing Pipeline

### Single-Line Header (`parse` / `parse_entry`)

1. **Anchored header (`^`)**: optionally extracts the list prefix (`- ` / `* `), `[status]`, `priority` (`p0..p4`), and `@scope`, requiring the first `>` as the separator to isolate `body`.
2. **Split on the last ` -> `**: separates the final derived action without breaking arrows (`->`, `=>`) inside the content.
3. **Right-to-left `#tag` consumption**: consumes trailing `#tag` / `#sub/tag` tokens, stopping immediately upon encountering the first ordinary content word.
4. **Classification**: sets `kind = "task"` when `status` is present and `kind = "note"` otherwise.

### Document Block Pass (`parse_document`)

- Ignores fenced code blocks (```` ``` ```` and `~~~`).
- Maintains an indentation stack of `(indent, entry)`.
- Indented header lines become `children` (inheriting `parent.scope` when `@scope` is omitted).
- Indented `key: value` lines (`^(?:[-*]\s+)?[A-Za-z...]:\s+(.+)$`, accepting optional `- ` / `* ` list prefixes) populate `meta[key]` (string on first occurrence, list if the same key repeats).
- Any other indented text line appends to `content` (supporting next-line content right after `>`).

---

## Output Schema

All implementations produce the same logical structure:

```text
{
  kind:     "task" | "note",
  status:   " " | "~" | "!" | "x" | "-" | null,
  priority: "p0" | "p1" | "p2" | "p3" | "p4" | null,
  scope:    string | null,
  content:  string,
  tags:     string[],
  action:   string | null,
  meta:     Record<string, string | string[]>,
  children: Entry[]
}
```
