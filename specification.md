---
title: Semantic Journal
minimal: Sem Journal
version: 1.0.0.draft
date: "2026-12-25"
author: Erick Duarte
email: erickod@gmail.com
license: CC BY 4.0
---

# Semantic Journal DSL — Formal Specification

**Semantic Journal** is a practical alternative to **Bullet Journal**: a single-line DSL (domain-specific language) for fast capture in plain text (`.md`), human-readable and deterministic for parsers. Its primary goal is to preserve the agility of **manual writing** with an immediate transition to **Markdown dumps** or integration with **software and scripts**, maintaining zero *lock-in*.

---

## 1. Design Principles

1. **Single homogeneous format**: Tasks and Notes share the same grammar and the same separator (`>`).
2. **Minimal core + optional rest**: `> <content>` alone is a valid entry; status, scope, metadata, and action are all optional.
3. **One sigil per role**:
   - `@` exclusive for scope/project in the header.
   - `>` exclusive as the header separator.
   - `p0..p3` for priority (no Shift, no dead keys).
   - `%type` or `%key(value)` for semantics (`%insight`, `%decision(testing)`, `%why(goal defined last year)`, `%risk`, `%question`, `%learning`).
   - `+location` for place (`+meeting`, `+home`, `+terminal`).
   - `d:YYYY-MM-DD` for date/due date.
   - `#tag` for cross-cutting tags.
   - `->` for next step / expected outcome / derived action.
4. **Free order in the metadata block**: Optional tokens after `<content>` may appear in any order.
5. **Native Markdown compatibility**: Accepts `- ` or `* ` as a list prefix for native rendering of checkboxes (`- [ ]`) and lists (`- >`) in Obsidian and SilverBullet.

---

## 2. Unified Format

```text
[list_prefix]? [status]? @scope[/project]? > <content> [metadata...] [-> <action>]? [ :]?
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
- **Rich note with scope and semantics:**
  ```markdown
  @studies/architecture > Latency > 100ms at p99 %insight +meeting #perf -> Measure impact on gateway
  ```
- **Clickable task (Obsidian / SilverBullet):**
  ```markdown
  - [ ] @work/lend/bope > Refactor auth p1 +meeting d:2026-12-30 #architecture -> Open PR
  ```
- **Ultra-fast task (mobile, without `- `):**
  ```markdown
  [ ] @personal/home > Buy water filter p2 -> Install in the kitchen
  ```

---

## 3. Token Table and Anti-Collision Rules

| Token | Role | Required | States / Format | Anti-Collision Protection |
| :--- | :--- | :---: | :--- | :--- |
| `- ` / `* ` | Markdown list prefix | No | `- ` or `* ` | Only at the start of the line (`^\s*[-*]\s+`) |
| `[status]` | Task state (absent = **Note**) | No | `[ ]` open, `[~]` doing, `[!]` blocked, `[x]` done, `[-]` canceled | Only in the header, before `@scope` / `>` |
| `@scope` | Context and project hierarchy | No | `@ctx1/ctx2/Project` | Only in the header; `@mention` in body text is ignored |
| `>` | Single entry separator | **Yes** | `>` followed by a space | Anchored to the header; `> 100ms` in body text does not split |
| `p[0-3]` | Priority | No | `p0` (critical) through `p3` (low) | Only `0..3` in the trailing block (`p4+` stays in body text) |
| `%type` / `%key(val)` | Semantic qualifier | No | `%insight`, `%decision(testing)`, `%why(goal defined last year)` | Letter-anchored (`100%` and `%50` stay in body text); `(...)` delimits multi-word values |
| `+location` | Context location | No | `+meeting`, `+home`, `+terminal` | Letter-anchored (`+50ms` stays in body text) |
| `d:date` | Date or due date | No | `d:YYYY-MM-DD` | Explicit ISO date format |
| `#tag` | Cross-cutting tag (supports subtags) | No | `#perf`, `#infra/k8s` | Letter-anchored (`#123` stays in body text) |
| `-> action` | Next step / expected outcome | No | ` -> <text until end of line>` | Splits only on the **last** space-padded ` -> ` |
| ` :` | Subline block opener | No | ` :` at the end of the line | Requires leading space (`\s+:$`); URLs, times (`14:30`), and `d:YYYY-MM-DD` are unaffected |

### Task Statuses

| Status | Name | Meaning | Parser `status` |
| :--- | :--- | :--- | :---: |
| `[ ]` | **Open** | Task captured and ready to be started | `" "` |
| `[~]` | **Doing** | Task currently in progress | `"~"` |
| `[!]` | **Blocked** | Task paused due to a dependency, blocker, or external wait | `"!"` |
| `[x]` | **Done** | Task completed | `"x"` |
| `[-]` | **Canceled** | Task intentionally dropped or no longer relevant (kept for history) | `"-"` |
| *(absent)* | **Note** | Not a task — a log entry, idea, decision, or observation (`kind = "note"`) | `nil` |

> **Identifier naming (multi-word terms):** Identifiers (`@scope`, `+location`, `#tag`, and `%key`) do **not** allow spaces, because whitespace delimits tokens. For multi-word names (e.g., *Padre Bernardo*, *tech debt*), use **CamelCase / PascalCase** (`+PadreBernardo`), **kebab-case** (`+padre-bernardo`, `#tech-debt`), **snake_case** (`+padre_bernardo`), or `/` hierarchy (`@work/my-project`, `#infra/k8s`). Spaces are supported inside `<content>`, `-> <action>`, and `%key(<value>)`.

> **Rendering tip for Obsidian / SilverBullet:**
> - Use `- [ ] ...` when you want a clickable checkbox in the UI.
> - Use `- > ...` when you want a note in a plain list instead of a blockquote (`> ...`).

---

## 4. Formal Grammar (EBNF — ISO/IEC 14977 style)

```ebnf
entry           = [ list_prefix ] , [ status , wsp ] , [ scope , wsp ] ,
                  ">" , wsp , content , { wsp , meta_token } ,
                  [ wsp , "->" , wsp , action ] , [ wsp , ":" ] ;

list_prefix     = { " " | "\t" } , ( "-" | "*" ) , wsp ;
status          = "[" , ( " " | "~" | "!" | "x" | "-" ) , "]" ;
scope           = "@" , ident , { "/" , ident } ;

meta_token      = priority | sem_type | location | due_date | tag ;
priority        = "p" , ( "0" | "1" | "2" | "3" ) ;
sem_type        = "%" , ident_alpha , [ "(" , sem_value , ")" ] ;
sem_value       = ? any characters except ")" ? ;
location        = "+" , ident_alpha ;
due_date        = "d:" , digit , digit , digit , digit , "-" , digit , digit , "-" , digit , digit ;
tag             = "#" , ident_alpha , { "/" , ident_alpha } ;

ident           = ident_char , { ident_char } ;
ident_alpha     = letter , { ident_char } ;   (* avoids collision with +50ms, #123, %50 *)
ident_char      = letter | digit | "_" | "-" ;
letter          = "A".."Z" | "a".."z" | "À".."Ö" | "Ø".."ö" | "ø".."ÿ" ;
digit           = "0".."9" ;
wsp             = ( " " | "\t" ) , { " " | "\t" } ;

content         = ? non-empty text (excludes trailing meta_tokens, " -> action", and trailing " :") ? ;
action          = ? non-empty text until end of line (excludes trailing " :") ? ;
```

---

## 5. Deterministic Parsing Algorithm (4 Phases)

To guarantee zero ambiguity even with free text containing `>`, `->`, `=>`, URLs (`https://...`), `#123`, or `+50ms`, the parser runs 4 phases in strict order:

1. **Phase 1 — Anchored header (`^`)**:
   Optionally extracts `list_prefix`, `[status]`, and `@scope`, requiring the first `>` followed by a space. Everything after that `>` forms `body`. When present, ` :` (`\s+:$`) is always the final marker on the line; it is stripped at the end of Phase 1 to set `has_sublines = true` before splitting ` -> <action>`.
   ```regex
   ^\s*(?:[-*]\s+)?(?:\[(?P<status>[ ~!x-])\]\s+)?(?:@(?P<scope>[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+(?:/[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+)*)\s+)?\>\s+(?P<body>.+?)\s*$
   ```
2. **Phase 2 — Split on the last ` -> `**:
   Uses a greedy left-hand match to isolate only the final ` -> <action>` arrow, preserving expressions like `a -> b` or `x => x + 1` inside `content`.
   ```regex
   ^(?P<main>.+)\s+->\s+(?P<action>.+)$
   ```
3. **Phase 3 — Right-to-left metadata consumption**:
   Tokenizes `main` by whitespace while keeping any `%key(value)` expression as a single atomic token, then pops from right to left as long as the last token matches `priority`, `due_date`, `sem_type`, `location`, or `tag`. `priority`, `due_date`, and `location` are single-valued (at most one), whereas `sem_type` (`sem_types`) and `tag` (`tags`) are repeatable. Stops immediately upon encountering the first ordinary content word.
4. **Phase 4 — Classification**:
   - `status != nil` → `kind = "task"`
   - `status == nil` → `kind = "note"`

---

## 6. Unification: Task vs. Note

| Aspect | Task (`[status]` present) | Note / Log (`[status]` absent) |
| :--- | :--- | :--- |
| **Minimal form** | `- [ ] > Review cache` | `> Cache TTL is 5m` (or `- > Cache TTL is 5m`) |
| **With scope** | `- [ ] @work/bope > Review cache` | `@work/bope > Cache TTL is 5m` |
| **Separator** | `>` | `>` |
| **Metadata** | `p0..p3`, `%type` / `%key(val)`, `+location`, `d:YYYY-MM-DD`, `#tag` | `p0..p3`, `%type` / `%key(val)`, `+location`, `d:YYYY-MM-DD`, `#tag` |
| **Follow-up** | `-> <definition of done / next step>` | `-> <derived action>` |
| **Parser output** | `kind = "task"`, `status ∈ {" ","~","!","x","-"}` | `kind = "note"`, `status = nil` |

---

## 7. Reference Implementation (Space Lua — SilverBullet)

```lua
local function semJournal(line)
  if not line or type(line) ~= "string" then return nil end

  -- Phase 1: Anchored header (list_prefix?, [status]?, @scope?, required >)
  local rest = line:match("^%s*[-*]%s+(.+)$") or line:match("^%s*(.+)$")
  if not rest then return nil end

  local status = rest:match("^%[([ ~!x-])%]%s+")
  if status then
    rest = rest:gsub("^%[[ ~!x-]%]%s+", "", 1)
  end

  local scope = rest:match("^@([^%s>]+)%s+>%s+")
  local body = scope and rest:match("^@[^%s>]+%s+>%s+(.+)$") or rest:match("^>%s+(.+)$")
  if not body then return nil end
  body = body:gsub("%s+$", "")

  local has_sublines = false
  if body:match("%s+:$") then
    body = body:gsub("%s+:$", "")
    has_sublines = true
  end

  -- Phase 2: Split on the last " -> "
  local main, action = body:match("^(.+)%s+%->%s+(.+)$")
  main = main or body

  -- Phase 3: Right-to-left consumption (free order, anti-collision)
  local tokens = {}
  local i, len = 1, #main
  while i <= len do
    local s, e = main:find("^%s+", i)
    if s then
      i = e + 1
    else
      local ks, ke = main:find("^%%[A-Za-z\192-\255][A-Za-z0-9_%-\128-\255]*%([^%)]*%)", i)
      if ks then
        tokens[#tokens + 1] = main:sub(ks, ke)
        i = ke + 1
      else
        local ws, we = main:find("^%S+", i)
        tokens[#tokens + 1] = main:sub(ws, we)
        i = we + 1
      end
    end
  end

  local priority, due, location
  local sem_types, tags = {}, {}

  while #tokens > 0 do
    local t = tokens[#tokens]
    local matched = false

    local p = t:match("^p([0-3])$")
    if p and not priority then
      priority = "p" .. p
      matched = true
    end

    if not matched then
      local d = t:match("^d:(%d%d%d%d%-%d%d%-%d%d)$")
      if d and not due then
        due = d
        matched = true
      end
    end

    if not matched then
      local st, sv = t:match("^%%([A-Za-z\192-\255][A-Za-z0-9_%-\128-\255]*)%(([^%)]*)%)$")
      if not st then
        st = t:match("^%%([A-Za-z\192-\255][A-Za-z0-9_%-\128-\255]*)$")
      end
      if st then
        table.insert(sem_types, 1, { key = st, value = sv })
        matched = true
      end
    end

    if not matched then
      local loc = t:match("^%+([A-Za-z\192-\255][A-Za-z0-9_%-\128-\255]*)$")
      if loc and not location then
        location = loc
        matched = true
      end
    end

    if not matched then
      local tg = t:match("^#([A-Za-z\192-\255][A-Za-z0-9_/%-\128-\255]*)$")
      if tg then
        table.insert(tags, 1, tg)
        matched = true
      end
    end

    if matched then
      tokens[#tokens] = nil
    else
      break
    end
  end

  local content = table.concat(tokens, " ")
  if content == "" then return nil end

  -- Phase 4: Classification
  return {
    kind = status and "task" or "note",
    status = status,
    scope = scope,
    content = content,
    priority = priority,
    sem_types = sem_types,
    location = location,
    due = due,
    tags = tags,
    action = action,
    has_sublines = has_sublines,
  }
end
```

### Multi-Line Subline Blocks (Multi-Task & Multi-Project)

When a parent entry at any nesting depth ends with ` :` (`has_sublines = true`), subsequent indented entries (`indent > parent.indent`) are attached to `parent.children`. Every level that opens nested sublines must follow the same ` :` convention; indented lines under an entry without ` :` are not attached as children. If a child entry omits `@scope`, it inherits `parent.scope`:

```markdown
- [ ] @work/bope > Refactor auth p1 d:2026-12-30 #architecture :
  - > Decision: use short-lived JWT %decision
  - [ ] > Update unit tests p2 -> Open PR :
    - > Mock token clock edge case %insight
  - [ ] @work/docs > Update auth runbook p3 -> Share with team
```

---

## 8. Quick Queries (`ripgrep` & Obsidian)

```bash
# All active tasks ([ ], [~], [!])
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+(?:@\S+\s+)?>\s+'

# All entries for a hierarchical scope (@work/lend...)
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?@work/lend\S*\s+>'

# Critical/high priority tasks (p0 or p1) with a due date
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+.*\bp[01]\b.*\bd:\d{4}-\d{2}-\d{2}\b'

# Notes with %decision or %insight
rg '^\s*(?:[-*]\s+)?(?:@\S+\s+)?>\s+.*%(?:decision|insight)\b'

# Entries with an explicit derived action (" -> ")
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?:@\S+\s+)?>\s+.*\s+->\s+'
```
