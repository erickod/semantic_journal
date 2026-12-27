---
title: Semantic Journal
minimal: Sem Journal
version: 1.0.0-draft
date: "2026-12-27"
author: Erick Duarte
email: erickod@gmail.com
license: CC BY 4.0
---

# Semantic Journal DSL — Formal Specification

**Semantic Journal** is a practical alternative to **Bullet Journal**: a minimal, human-readable DSL in plain Markdown (`.md`) that is deterministic for parsers. Its primary goal is to preserve the agility of **manual writing** (on paper or e-ink tablets) with an immediate transition to **Markdown dumps** or integration with **software and scripts**, maintaining zero *lock-in*.

---

## 1. Design Principles

1. **Single homogeneous format**: Tasks and Notes share the same grammar and the same header separator (`>`).
2. **Minimal core + optional rest**: `> <content>` alone is a valid entry; status, priority, scope, tags, action, metadata, and sublines are all optional.
3. **Minimal sigils, zero noise**:
   - `[status]` in the header for task state (`[ ]`, `[~]`, `[!]`, `[x]`, `[-]`); absent means **Note**.
   - `p0..p4` in the header for priority (no Shift, no dead keys).
   - `@scope[/project]` in the header for context/project hierarchy.
   - `>` as the single header separator (content may follow inline or on indented lines below).
   - `#tag` inline for cross-cutting tags (native Obsidian/SilverBullet support).
   - `-> <action>` inline for next step / expected outcome / derived action.
   - Indented `key: value` lines (one per line) for all structured metadata — conventional keys (`when:`, `due:`, `why:`, `where:`, `who:`) plus any custom key (`delegated_for:`, `decision:`, `id:`, etc.) — allowing spaces and free text without quotes or parentheses.
4. **Pure indentation for blocks**: Indented lines beneath an entry belong to that entry — no trailing marker required.
5. **Native Markdown compatibility**: Accepts `- ` or `* ` as a list prefix for native rendering of checkboxes (`- [ ]`) and lists (`- >`) in Obsidian and SilverBullet.

---

## 2. Unified Format

```text
[list_prefix]? [status]? [p0..p4]? @scope[/project]? > [<content>]? [#tag...] [-> <action>]?
  [<content continuation>]
  [key: value]
  [<child entry>]
status: [ ] open | [~] doing | [!] blocked | [x] done | [-] canceled | (none = note)
```

### Canonical Forms

- **Minimal note (Markdown blockquote):**
  ```markdown
  > Quick idea about cache invalidation
  ```
- **Minimal note in a list (without blockquote styling):**
  ```markdown
  - > Quick idea about cache invalidation
  ```
- **Header with next-line indented content (handwriting-friendly):**
  ```markdown
  [ ] @CasaDosPais/Natal >
    Chegamos tarde
  ```
- **Rich entry with indented `key: value` metadata and child task:**
  ```markdown
  - [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family
    when: 2026-12-25 22:30
    why: trânsito na estrada
    where: Monte Claro
    who: família
    due: 2026-12-30
    - [ ] > Desfazer as malas -> Organizar quarto
  ```
- **Single-line clickable task (Obsidian / SilverBullet):**
  ```markdown
  - [ ] p1 @work/lend/bope > Refactor auth #architecture -> Open PR
  ```

---

## 3. Token Table and Anti-Collision Rules

| Token | Role | Required | States / Format | Anti-Collision Protection |
| :--- | :--- | :---: | :--- | :--- |
| `- ` / `* ` | Markdown list prefix | No | `- ` or `* ` | Only at the start of the line (`^\s*[-*]\s+`) |
| `[status]` | Task state (absent = **Note**) | No | `[ ]` open, `[~]` doing, `[!]` blocked, `[x]` done, `[-]` canceled | Only in the header, before `p0..p4` / `@scope` / `>` |
| `p[0-4]` | Priority | No | `p0` (critical) through `p4` (lowest) | Only in the header, between `[status]` and `@scope` / `>` (`p0..p4` in body text is ignored) |
| `@scope` | Context and project hierarchy | No | `@ctx1/ctx2/Project` | Only in the header; `@mention` in body text is ignored |
| `>` | Single entry separator | **Yes** | `>` followed by space (inline content) or end of line (indented content below) | Anchored to the header; `> 100ms` in body text does not split |
| `#tag` | Cross-cutting tag (supports subtags) | No | `#perf`, `#infra/k8s` | Letter-anchored in trailing block (`#123` stays in body text) |
| `-> action` | Next step / expected outcome | No | ` -> <text until end of line>` | Splits only on the **last** space-padded ` -> ` |
| `key: value` | Structured metadata (indented, one per line) | No | `when:`, `due:`, `why:`, `where:`, `who:`, or any custom key (optional `- ` / `* ` prefix) | Must be indented under a parent entry, start with a letter, and have `: ` (`https://...` and `14:30` stay in content) |

### Task Statuses

| Status | Name | Meaning | Parser `status` |
| :--- | :--- | :--- | :---: |
| `[ ]` | **Open** | Task captured and ready to be started | `" "` |
| `[~]` | **Doing** | Task currently in progress | `"~"` |
| `[!]` | **Blocked** | Task paused due to a dependency, blocker, or external wait | `"!"` |
| `[x]` | **Done** | Task completed | `"x"` |
| `[-]` | **Canceled** | Task intentionally dropped or no longer relevant (kept for history) | `"-"` |
| *(absent)* | **Note** | Not a task — a log entry, idea, decision, or observation (`kind = "note"`) | `nil` |

### Recommended Metadata Keys (Open Convention)

Metadata keys are **open and extensible** — any valid `key: value` line is accepted by the parser. As a shared convention for day-to-day capture and cross-tool queries, the following 5 keys are recommended:

| Key | Purpose | Example |
| :--- | :--- | :--- |
| `when` | When an event occurred or is scheduled | `when: 2026-12-27 14:30` |
| `due` | Deadline or due date (ISO `YYYY-MM-DD`) | `due: 2026-12-30` |
| `why` | Reason, motivation, or decision context | `why: trânsito na estrada` |
| `where` | Place or context location | `where: Monte Claro` |
| `who` | Responsible person / owner | `who: Nathan` |

Any domain-specific key (e.g., `delegated_for: Nathan`, `decision:`, `risk:`, `learning:`, `id:`) works identically in `meta`.

> **Identifier naming (multi-word terms):** Header/inline identifiers (`@scope`, `#tag`, and `key` in `key: value`) do **not** allow spaces. Use **CamelCase / PascalCase** (`@CasaDosPais/Natal`), **kebab-case** (`#tech-debt`), **snake_case** (`story_points:`), or `/` hierarchy (`@work/my-project`, `#infra/k8s`). Free spaces are supported everywhere else: `<content>`, `-> <action>`, and `value` in `key: value`.

> **Rendering tip for Obsidian / SilverBullet:**
> - Use `- [ ] ...` when you want a clickable checkbox in the UI.
> - Use `- > ...` when you want a note in a plain list instead of a blockquote (`> ...`).

---

## 4. Formal Grammar (EBNF — ISO/IEC 14977 style)

```ebnf
document        = { entry_block | blank_or_other } ;
entry_block     = header_line , { indented_line } ;

header_line     = [ list_prefix ] , [ status , wsp ] , [ priority , wsp ] , [ scope , wsp ] ,
                  ">" , [ wsp , inline_body ] ;
inline_body     = content , { wsp , tag } , [ wsp , "->" , wsp , action ] ;

indented_line   = indent , ( header_line | meta_line | content_line ) ;
meta_line       = [ ( "-" | "*" ) , wsp ] , meta_key , ":" , wsp , meta_value ;

list_prefix     = { " " | "\t" } , ( "-" | "*" ) , wsp ;
indent          = ( " " | "\t" ) , { " " | "\t" } ;
status          = "[" , ( " " | "~" | "!" | "x" | "-" ) , "]" ;
priority        = "p" , ( "0" | "1" | "2" | "3" | "4" ) ;
scope           = "@" , ident , { "/" , ident } ;
tag             = "#" , ident_alpha , { "/" , ident_alpha } ;
meta_key        = ident_alpha ;

ident           = ident_char , { ident_char } ;
ident_alpha     = letter , { ident_char } ;   (* avoids collision with #123 and 14:30 *)
ident_char      = letter | digit | "_" | "-" ;
letter          = "A".."Z" | "a".."z" | "À".."Ö" | "Ø".."ö" | "ø".."ÿ" ;
digit           = "0".."9" ;
wsp             = ( " " | "\t" ) , { " " | "\t" } ;

content         = ? non-empty text (excludes trailing #tags and trailing " -> action") ? ;
action          = ? non-empty text until end of line ? ;
meta_value      = ? non-empty text until end of line ? ;
content_line    = ? indented non-empty text not matching header_line or meta_line ? ;
```

---

## 5. Deterministic Parsing Algorithm

### Single-Line Header Parsing (4 Phases)

1. **Phase 1 — Anchored header (`^`)**:
   Optionally extracts `list_prefix`, `[status]`, `priority` (`p0..p4`), and `@scope`, requiring the first `>` followed by a space (or end of line in document mode when content follows on indented lines). Everything after `>` forms `body`.
   ```regex
   ^\s*(?:[-*]\s+)?(?:\[(?P<status>[ ~!x-])\]\s+)?(?:(?P<priority>p[0-4])\s+)?(?:@(?P<scope>[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+(?:/[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+)*)\s+)?\>(?:\s+(?P<body>.+?))?\s*$
   ```
2. **Phase 2 — Split on the last ` -> `**:
   Uses a greedy left-hand match to isolate only the final ` -> <action>` arrow, preserving expressions like `a -> b` or `x => x + 1` inside `content`.
   ```regex
   ^(?P<main>.+)\s+->\s+(?P<action>.+)$
   ```
3. **Phase 3 — Right-to-left tag consumption**:
   Splits `main` by whitespace and pops from right to left while the last token matches `#tag` (`ident_alpha` with optional `/` subtags). Stops immediately upon encountering the first ordinary content word.
4. **Phase 4 — Classification**:
   - `status != nil` → `kind = "task"`
   - `status == nil` → `kind = "note"`

### Document-Level Indentation Pass (`parse_document`)

Maintains a stack of `(indent, entry)` pairs:

1. **Fenced code blocks (```` ``` ```` / `~~~`)**: pops entries with `indent >= fence_indent` (clearing the stack on top-level fences while preserving the parent entry when a fence is indented inside it) and ignores all lines until the closing fence.
2. **Blank line or non-indented non-header line**: clears the active stack.
3. **Header line**: pops entries with `indent >= current_indent`. If a parent remains on the stack, attaches as a child in `parent.children` (inheriting `parent.scope` when the child omits `@scope`); otherwise appends to `roots`. Pushes `(current_indent, entry)`.
4. **Indented non-header line** (attached to the nearest ancestor with `indent < current_indent`):
   - Matches `^(?:[-*]\s+)?(?P<key>[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9_-]*):\s+(?P<value>.+)$` → stored in `entry.meta[key]` (a string on first occurrence; promoted to a list if the same key repeats). Accepts optional `- ` or `* ` prefixes so indented lists in Obsidian (`- from: Valória`) parse cleanly as metadata.
   - Otherwise → appended to `entry.content` (joined by `\n` if `content` already has text).

---

## 6. Unification: Task vs. Note

| Aspect | Task (`[status]` present) | Note / Log (`[status]` absent) |
| :--- | :--- | :--- |
| **Minimal form** | `- [ ] > Review cache` | `> Cache TTL is 5m` (or `- > Cache TTL is 5m`) |
| **Header options** | `[status]`, `p0..p4`, `@scope` | `p0..p4`, `@scope` |
| **Separator** | `>` | `>` |
| **Inline extras** | `#tag`, `-> <next step>` | `#tag`, `-> <derived action>` |
| **Block metadata** | Indented `key: value` lines (`when:`, `due:`, `why:`, `where:`, `who:`, ...) | Indented `key: value` lines (`when:`, `why:`, `where:`, `who:`, `decision:`, ...) |
| **Subentries** | Indented child tasks/notes (`children`) | Indented child tasks/notes (`children`) |
| **Parser output** | `kind = "task"`, `status ∈ {" ","~","!","x","-"}` | `kind = "note"`, `status = nil` |

---

## 7. Reference Implementations & Linter

To avoid spec/code drift, the complete single-line (`parse` / `parse_entry`) and document-level (`parse_document`) reference implementations live directly under [`coding/`](./coding/index.md):

- **Lua / Space Lua (SilverBullet):** [`coding/lua/sem_journal.lua`](./coding/lua/sem_journal.lua) · tests in [`coding/lua/test_sem_journal.lua`](./coding/lua/test_sem_journal.lua)
- **Python 3:** [`coding/python/sem_journal.py`](./coding/python/sem_journal.py) · tests in [`coding/python/test_sem_journal.py`](./coding/python/test_sem_journal.py)
- **Linter (Python 3):** [`coding/python/lint_sem_journal.py`](./coding/python/lint_sem_journal.py) — flags common authoring mistakes (`blank-before-meta`, `tag-in-action`, `invalid-header-priority`, `malformed-header`, `meta-missing-space`, `meta-key-casing`, `invalid-due-date`, `unclosed-fence`).

---

## 8. Quick Queries (`ripgrep` & Obsidian)

```bash
# All active tasks ([ ], [~], [!])
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+(?:p[0-4]\s+)?(?:@\S+\s+)?>'

# All entries for a hierarchical scope (@work/lend...)
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?@work/lend\S*\s+>'

# Critical/high priority tasks (p0 or p1)
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+p[01]\s+(?:@\S+\s+)?>'

# Entries with due date metadata (-B 2 shows header only if due: is within 2 lines; adjust -B N or use -U below)
rg -B 2 '^\s+(?:[-*]\s+)?due:\s+\d{4}-\d{2}-\d{2}\b'

# Critical/high priority tasks (p0 or p1) with a due date (multiline, any block depth)
rg -U '^[ \t]*(?:[-*][ \t]+)?\[[ ~!]\][ \t]+p[01]\b[^\n]*\n(?:[ \t]+\S[^\n]*\n)*?[ \t]+(?:[-*][ \t]+)?due:[ \t]+\d{4}-\d{2}-\d{2}\b'

# Entries with why/decision metadata
rg -B 2 '^\s+(?:[-*]\s+)?(?:why|decision):\s+'

# Entries with an explicit derived action (" -> ")
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?(?:@\S+\s+)?>\s+.*\s+->\s+'
```
