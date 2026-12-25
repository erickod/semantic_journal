# Semantic Journal — Practical Examples

This document collects usage examples of the DSL defined in the [formal specification](./specification.md), covering minimal forms, metadata, anti-collision edge cases, and a daily page template.

---

## 1. Notes (`kind = "note"`)

When `[status]` is absent, the entry is classified as a **note**.

```markdown
> Quick idea about cache invalidation
- > List note without blockquote styling
* > List note using an asterisk
@work/bope > Default cache TTL is 5m
@studies/architecture > Latency > 100ms at p99 %insight +meeting #perf -> Measure impact on gateway
```

---

## 2. Tasks (`kind = "task"`)

When `[status]` is present in the header, the entry is classified as a **task**.

### Available states

```markdown
- [ ] @work/lend/bope > Refactor auth p1 +meeting d:2026-12-30 #architecture -> Open PR
- [~] @work/lend/bope > Investigate worker timeout p0 #infra/k8s
- [!] @work/lend/bope > Publish release v2.1 d:2026-12-28 -> Waiting for security sign-off
- [x] @personal/home > Replace living room light bulb +home
- [-] @studies/rust > Read chapter on macros -> Deferred to next quarter
```

### Ultra-fast mode (without list prefix)

```markdown
[ ] @personal/home > Buy water filter p2 -> Install in the kitchen
[~] > Review meeting notes
```

---

## 3. Free-Order Metadata

All metadata tokens after `<content>` can appear in any order:

```markdown
- [ ] @product/api > Standardize error codes #backend p1 d:2026-12-31 +terminal %decision -> Document in OpenAPI
- [ ] @product/api > Standardize error codes +terminal d:2026-12-31 %decision p1 #backend -> Document in OpenAPI
```

Both lines produce the exact same structured fields in the parser:
- `priority`: `"p1"`
- `due`: `"2026-12-31"`
- `location`: `"terminal"`
- `sem_types`: `["decision"]`
- `tags`: `["backend"]`
- `action`: `"Document in OpenAPI"`

---

## 4. Anti-Collision Protection (Edge Cases)

The 4-phase parser ensures that similar symbols inside free text are not interpreted as delimiters or metadata.

```markdown
# ">" in the middle of text does not split the header
@infra > Latency > 100ms and throughput > 5k req/s %risk

# "->" and "=>" in the middle of text are preserved; only the last " -> " splits the action
> Flow A -> B and function x => x + 1 -> Validate final diagram

# Numeric values after %, +, # or priority >= p4 stay in content
> CPU spiked +50ms and hit 100% on shard #123 with profile p4 %insight

# @mention in the body does not override the scope
- [ ] @work/docs > Align review with @maria and @john d:2026-12-29

# Multi-word identifiers use CamelCase, kebab-case, snake_case, or "/" (spaces live in %key(...) and text)
[ ] @home/bathroom > Take a shower p1 %why(Christmas party) +PadreBernardo #tech-debt
```

---

## 5. Multi-Task and Multi-Project Subline Blocks (` :`)

End a parent entry with ` :` to open an indented subline block. Child entries inherit the parent's `@scope` when they omit their own, or can specify a different `@scope` for cross-project tasks:

```markdown
- [ ] @work/bope > Refactor auth p1 d:2026-12-30 #architecture %decision(testing) %why(goal defined last year) :
  - > Decision: use short-lived JWT %decision
  - [ ] > Update unit tests p2 -> Open PR :
    - > Mock token clock edge case %insight
  - [ ] @work/docs > Update auth runbook p3 -> Share with team
```

---

## 6. Daily Page Example (`2026-12-25.md`)

```markdown
# 2026-12-25

## Quick Capture

- [~] @work/bope > Finish parser migration p0 +terminal d:2026-12-25 #parser -> Run test suite
- > @team mentioned the legacy endpoint will be retired in January %risk #api
- [ ] @work/bope > Write onboarding guide d:2026-12-27 #docs -> Review with the team
> Using SQLite in WAL mode reduces write contention by 4x %learning #db/sqlite
- [!] @personal/finance > Renew home insurance p1 d:2026-12-28 -> Waiting for broker quote
- [x] @personal/home > Organize desk setup +home
```

---

## 7. Quick Queries with `ripgrep`

```bash
# All active tasks ([ ], [~], [!])
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+(?:@\S+\s+)?>\s+' examples.md

# All entries for the @work/bope scope
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?@work/bope\S*\s+>' examples.md

# Critical/high priority tasks (p0 or p1) with a due date
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+.*\bp[01]\b.*\bd:\d{4}-\d{2}-\d{2}\b' examples.md

# Notes with %risk or %learning
rg '^\s*(?:[-*]\s+)?(?:@\S+\s+)?>\s+.*%(?:risk|learning)\b' examples.md
```
