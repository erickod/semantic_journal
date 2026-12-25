# Semantic Journal — Implementations and Parsing Architecture

This directory contains the reference implementations of the 4-phase deterministic parser defined in [`specification.md`](../specification.md), along with their test suites.

---

## Available Implementations

| Language / Target | File | Tests | Verification Command |
| :--- | :--- | :--- | :--- |
| **Lua / Space Lua** (SilverBullet) | [`lua/sem_journal.lua`](./lua/sem_journal.lua) | [`lua/test_sem_journal.lua`](./lua/test_sem_journal.lua) | `luajit test_sem_journal.lua` |
| **Python 3** | [`python/sem_journal.py`](./python/sem_journal.py) | [`python/test_sem_journal.py`](./python/test_sem_journal.py) | `python3 -m unittest test_sem_journal.py` |

---

## Parsing Pipeline (4 Phases)

1. **Anchored header (`^`)**: optionally extracts the list prefix (`- ` / `* `), `[status]`, and `@scope`, requiring the first `> ` as the separator to isolate `body`. If `body` ends with ` :` (`\s+:$`), strips it and sets `has_sublines = true`.
2. **Split on the last ` -> `**: separates the final derived action without breaking arrows (`->`, `=>`) inside the content.
3. **Right-to-left consumption**: tokenizes `main` keeping `%key(value)` expressions atomic, and consumes `p0..p3`, `d:YYYY-MM-DD`, `%type` / `%key(value)`, `+location`, and `#tag` in any order, stopping immediately upon encountering the first ordinary content word.
4. **Classification**: sets `kind = "task"` when `status` is present and `kind = "note"` otherwise.

---

## Output Schema

All implementations produce the same logical structure:

```text
{
  kind:         "task" | "note",
  status:       " " | "~" | "!" | "x" | "-" | null,
  scope:        string | null,
  content:      string,
  priority:     "p0" | "p1" | "p2" | "p3" | null,
  sem_types:    string[],
  sem_values:   Record<string, string>,
  location:     string | null,
  due:          "YYYY-MM-DD" | null,
  tags:         string[],
  action:       string | null,
  has_sublines: boolean,
  children?:    Entry[]   // populated by parse_document
}
```
