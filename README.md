# Semantic Journal (`Sem Journal`)

**Semantic Journal** is a direct, frictionless alternative to the traditional **Bullet Journal**: a minimal, human-readable DSL in plain Markdown (`.md`) that is deterministic for parsers.

Its primary goal is to combine the natural flow of **manual writing** (on paper or e-ink tablets) with the portability of a **faithful Markdown dump** and structured processing by **software, editors, and scripts** — all with zero *lock-in*.

- **Version:** `1.0.0-draft`
- **Date:** `2026-12-27`
- **Author:** Erick Duarte (`erickod@gmail.com`)
- **License:** CC BY 4.0

---

## Overview

**Semantic Journal** unifies **notes** and **tasks** under the same grammar and the same separator (`>`). `> <content>` alone is enough for a valid entry; status, priority, scope, tags, derived action, indented `key: value` metadata, and nested child entries are all optional.

```text
[list_prefix]? [status]? [p0..p4]? @scope[/project]? > [<content>]? [#tag...] [-> <action>]?
  [<content continuation>]
  [key: value]
  [<child entry>]
status: [ ] open | [~] doing | [!] blocked | [x] done | [-] canceled | (none = note)
```

### Quick Examples

```markdown
> Quick idea about cache invalidation

- > List note without blockquote styling

[ ] @CasaDosPais/Natal >
  Chegamos tarde

- [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family
  when: 2026-12-25 22:30
  why: trânsito na estrada
  where: Monte Claro
  who: família
  due: 2026-12-30
  - [ ] > Desfazer as malas -> Organizar quarto

- [ ] p1 @work/lend/bope > Refactor auth #architecture -> Open PR
```

---

## Tokens and States

| Token | Role | Required | Formats / Values |
| :--- | :--- | :---: | :--- |
| `- ` / `* ` | Markdown list prefix | No | `- ` or `* ` at the start of the line |
| `[status]` | Task state (absent = **Note**) | No | `[ ]` open, `[~]` doing, `[!]` blocked, `[x]` done, `[-]` canceled |
| `p0`..`p4` | Priority (header) | No | `p0` (critical) through `p4` (lowest), between `[status]` and `@scope` |
| `@scope` | Context and project hierarchy | No | `@ctx1/ctx2/Project` |
| `>` | Single entry separator | **Yes** | `>` followed by space (inline) or newline (indented content below) |
| `#tag` | Cross-cutting tag (supports subtags) | No | `#perf`, `#infra/k8s` |
| `-> action` | Next step / expected outcome | No | ` -> <text until end of line>` |
| `key: value` | Structured metadata (indented, one per line) | No | `when:`, `due:`, `why:`, `where:`, `who:` (optional `- ` / `* ` prefix, plus any custom key) |

### Task Statuses

| Status | Name | Meaning |
| :--- | :--- | :--- |
| `[ ]` | **Open** | Task captured and ready to be started |
| `[~]` | **Doing** | Task currently in progress |
| `[!]` | **Blocked** | Task paused waiting on a dependency or external response |
| `[x]` | **Done** | Task completed |
| `[-]` | **Canceled** | Task intentionally dropped (preserved for history) |
| *(absent)* | **Note** | Not a task — a note, insight, decision, or log entry |

### Recommended Metadata Keys (Open Convention)

Any `key: value` line is valid, and these 5 keys are recommended by convention:

| Key | Purpose | Example |
| :--- | :--- | :--- |
| `when` | Event date/time or schedule | `when: 2026-12-27 14:30` |
| `due` | Deadline (`YYYY-MM-DD`) | `due: 2026-12-30` |
| `why` | Reason or context | `why: trânsito na estrada` |
| `where` | Place or context location | `where: Monte Claro` |
| `who` | Responsible person / owner | `who: Nathan` |

Custom keys like `delegated_for: Nathan`, `decision:`, `risk:`, or `id:` work out of the box.

> **Multi-word identifiers:** `@scope`, `#tag`, and `key` in `key: value` do not allow spaces. Use **CamelCase** (`@CasaDosPais/Natal`), **kebab-case** (`#tech-debt`), **snake_case** (`story_points:`), or `/` hierarchy (`@work/my-project`). Free spaces are supported everywhere else: `<content>`, `-> <action>`, and `value` in `key: value`.

---

## Repository Structure

- [`specification.md`](./specification.md) — Full formal specification: design principles, anti-collision table, EBNF grammar, deterministic algorithm, Space Lua implementation, and `ripgrep` queries.
- [`examples.md`](./examples.md) — Practical examples catalog, indented metadata blocks, anti-collision edge cases, and a Markdown daily journal template.
- [`coding/`](./coding/index.md) — Technical index of reference implementations (`Lua` and `Python`), Python linter, output schema, and test suites.

---

## Compatibility

- **Plain Markdown / CLI:** Works with any text editor and tools like `ripgrep` (`rg`).
- **Obsidian / SilverBullet:**
  - Use `- [ ] ...` to render clickable checkboxes.
  - Use `- > ...` to render notes as a plain list instead of a blockquote (`> ...`).
  - Inline `#tag` works natively without plugins.
