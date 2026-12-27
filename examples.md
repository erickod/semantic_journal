# Semantic Journal — Practical Examples

This document collects usage examples of the DSL defined in the [formal specification](./specification.md), covering minimal forms, indented `key: value` metadata, multi-line content, nested subentries, anti-collision edge cases, and a daily page template.

---

## 1. Notes (`kind = "note"`)

When `[status]` is absent, the entry is classified as a **note**.

```markdown
> Quick idea about cache invalidation
- > List note without blockquote styling
* > List note using an asterisk
@work/bope > Default cache TTL is 5m
p2 @studies/architecture > Latency > 100ms at p99 #perf -> Measure impact on gateway
  insight: gateway p99 spikes under burst traffic
  where: meeting
```

---

## 2. Tasks (`kind = "task"`)

When `[status]` is present in the header, the entry is classified as a **task**.

### Available states

```markdown
- [ ] p1 @work/lend/bope > Refactor auth #architecture -> Open PR
  where: meeting
  due: 2026-12-30
- [~] p0 @work/lend/bope > Investigate worker timeout #infra/k8s
- [!] @work/lend/bope > Publish release v2.1 -> Waiting for security sign-off
  due: 2026-12-28
- [x] @personal/home > Replace living room light bulb
  where: home
- [-] @studies/rust > Read chapter on macros -> Deferred to next quarter
```

### Ultra-fast mode (without list prefix)

```markdown
[ ] p2 @personal/home > Buy water filter -> Install in the kitchen
[~] > Review meeting notes
```

---

## 3. Header with Next-Line Content & Indented `key: value` Metadata

Content can start on an indented line right after `>`, and metadata lives cleanly as `key: value` lines (one per line) using the recommended convention (`when`, `due`, `why`, `where`, `who`) plus any custom key (`delegated_for`, `id`, etc.):

```markdown
[ ] @CasaDosPais/Natal >
  Chegamos tarde

- [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family
  when: 2026-12-25 22:30
  why: trânsito na estrada
  - from: Valória
  where: Monte Claro
  who: família
  due: 2026-12-30
  - [ ] > Desfazer as malas -> Organizar quarto
```

---

## 4. Multi-Task and Multi-Project Trees

Any indented header line below a parent becomes a child entry in `children`. Child entries inherit the parent's `@scope` when they omit their own, or can specify a different `@scope` for cross-project tasks:

```markdown
- [ ] p1 @work/bope > Refactor auth #architecture
  due: 2026-12-30
  decision: use short-lived JWT
  why: goal defined last year
  - > Token lifetime capped at 5m
  - [ ] p2 > Update unit tests -> Open PR
    - > Mock token clock edge case
  - [ ] p3 @work/docs > Update auth runbook -> Share with team
```

---

## 5. Anti-Collision Protection (Edge Cases)

```markdown
# ">" in the middle of text does not split the header
@infra > Latency > 100ms and throughput > 5k req/s

# "->" and "=>" in the middle of text are preserved; only the last " -> " splits the action
> Flow A -> B and function x => x + 1 -> Validate final diagram

# #123, p0..p4, and @mention inside body text stay in content
- [ ] @work/docs > Align p1 review with @maria on shard #123

# URLs (https://...) and timestamps (14:30) on indented lines stay in content, not meta
> Check production alert
  https://status.example.com/incident/42
  14:30 latency recovered
  why: autoscaler added 2 replicas
```

---

## 6. Daily Page Example (`2026-12-27.md`)

```markdown
# 2026-12-27

## Quick Capture

- [~] p0 @work/bope > Finish parser simplification #parser -> Run test suite
  where: terminal
  due: 2026-12-27
  delegated_for: Nathan
- > @team mentioned the legacy endpoint will be retired in January #api
  risk: breaking change for older clients
- [ ] @work/bope > Write onboarding guide #docs -> Review with the team
  who: Maria
  due: 2026-12-29
> Using SQLite in WAL mode reduces write contention by 4x #db/sqlite
  learning: benchmarked with 100k writes
- [!] p1 @personal/finance > Renew home insurance -> Waiting for broker quote
  due: 2026-12-28
- [x] @personal/home > Organize desk setup
  where: home
```

---

## 7. Quick Queries with `ripgrep`

```bash
# All active tasks ([ ], [~], [!])
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+(?:p[0-4]\s+)?(?:@\S+\s+)?>' examples.md

# All entries for the @work/bope scope
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?(?:p[0-4]\s+)?@work/bope\S*\s+>' examples.md

# Critical/high priority tasks (p0 or p1)
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+p[01]\s+(?:@\S+\s+)?>' examples.md

# Entries with due date metadata (-B 2 shows header only if due: is within 2 lines; prefer -U for deeper blocks)
rg -B 2 '^\s+(?:[-*]\s+)?due:\s+\d{4}-\d{2}-\d{2}\b' examples.md

# Critical/high priority tasks (p0 or p1) with a due date (multiline, any block depth)
rg -U '^[ \t]*(?:[-*][ \t]+)?\[[ ~!]\][ \t]+p[01]\b[^\n]*\n(?:[ \t]+\S[^\n]*\n)*?[ \t]+(?:[-*][ \t]+)?due:[ \t]+\d{4}-\d{2}-\d{2}\b' examples.md

# Entries with risk or learning metadata
rg -B 2 '^\s+(?:[-*]\s+)?(?:risk|learning):\s+' examples.md
```
