# Semantic Journal (`Sem Journal`)

**Semantic Journal** is a direct, frictionless alternative to the traditional **Bullet Journal**: a single-line DSL (domain-specific language) for fast capture in plain text (`.md`), human-readable and deterministic for parsers.

Its primary goal is to combine the natural flow of **manual writing** (on paper or in quick notes) with the portability of a **faithful Markdown dump** and structured processing by **software, editors, and scripts** — all with zero *lock-in*.

- **Version:** `1.0.0.draft`
- **Date:** `2026-12-25`
- **Author:** Erick Duarte (`erickod@gmail.com`)
- **License:** CC BY 4.0

---

## Overview

**Semantic Journal** unifies **notes** and **tasks** under the same grammar and the same separator (`>`). `> <content>` alone is enough for a valid entry; status, scope, metadata, and derived action are all optional.

```text
[list_prefix]? [status]? @scope[/project]? > <content> [metadata...] [-> <action>]? [ :]?
status: [ ] open | [~] doing | [!] blocked | [x] done | [-] canceled | (none = note)
```

### Quick Examples

```markdown
> Quick idea about cache invalidation

- > List note without blockquote styling

@studies/architecture > Latency > 100ms at p99 %insight +meeting #perf -> Measure impact on gateway

- [ ] @work/lend/bope > Refactor auth p1 +meeting d:2026-12-30 #architecture -> Open PR

- [ ] @work/bope > Launch v1.0.0.draft p1 #release :
  - > Freeze scope for subline blocks %decision(keep single-line core)
  - [ ] > Update Lua and Python parsers p2 -> Run test suites

[ ] @personal/home > Buy water filter p2 -> Install in the kitchen
```

---

## Tokens and States

| Token | Role | Required | Formats / Values |
| :--- | :--- | :---: | :--- |
| `- ` / `* ` | Markdown list prefix | No | `- ` or `* ` at the start of the line |
| `[status]` | Task state (absent = **Note**) | No | `[ ]` open, `[~]` doing, `[!]` blocked, `[x]` done, `[-]` canceled |
| `@scope` | Context and project hierarchy | No | `@ctx1/ctx2/Project` |
| `>` | Single entry separator | **Yes** | `>` followed by a space |
| `p0`..`p3` | Priority | No | `p0` (critical) through `p3` (low) |
| `%type` / `%key(val)` | Semantic qualifier | No | `%insight`, `%decision(testing)`, `%why(goal defined last year)` |
| `+location` | Context location | No | `+meeting`, `+home`, `+terminal` |
| `d:date` | Date or due date | No | `d:YYYY-MM-DD` |
| `#tag` | Cross-cutting tag (supports subtags) | No | `#perf`, `#infra/k8s` |
| `-> action` | Next step / expected outcome | No | ` -> <text until end of line>` |
| ` :` | Subline block opener | No | ` :` at the end of the line (with indented children below) |

### Task Statuses

| Status | Name | Meaning |
| :--- | :--- | :--- |
| `[ ]` | **Open** | Task captured and ready to be started |
| `[~]` | **Doing** | Task currently in progress |
| `[!]` | **Blocked** | Task paused waiting on a dependency or external response |
| `[x]` | **Done** | Task completed |
| `[-]` | **Canceled** | Task intentionally dropped (preserved for history) |
| *(absent)* | **Note** | Not a task — a note, insight, decision, or log entry |

> **Multi-word identifiers:** `@scope`, `+location`, `#tag`, and `%key` do not allow spaces. Use **CamelCase** (`+PadreBernardo`), **kebab-case** (`#tech-debt`), **snake_case** (`+home_office`), or `/` hierarchy (`@work/my-project`). Spaces are allowed in `<content>`, `-> <action>`, and `%key(<value>)`.

---

## Repository Structure

- [`specification.md`](./specification.md) — Full formal specification: design principles, anti-collision table, EBNF grammar, 4-phase deterministic algorithm, Space Lua implementation, and `ripgrep` queries.
- [`examples.md`](./examples.md) — Practical examples catalog, anti-collision edge cases, and a Markdown daily journal template.
- [`coding/`](./coding/index.md) — Technical index of reference implementations (`Lua` and `Python`), output schema, and test suites.

---

## Compatibility

- **Plain Markdown / CLI:** Works with any text editor and tools like `ripgrep` (`rg`).
- **Obsidian / SilverBullet:**
  - Use `- [ ] ...` to render clickable checkboxes.
  - Use `- > ...` to render notes as a plain list instead of a blockquote (`> ...`).
