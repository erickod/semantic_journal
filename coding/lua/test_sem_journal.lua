package.path = "./?.lua;" .. package.path
local sem_journal = require("sem_journal")
local parse = sem_journal.parse
local parse_document = sem_journal.parse_document

local function assert_eq(actual, expected, label)
  if actual ~= expected then
    error(string.format("[%s] expected=%s, got=%s", label, tostring(expected), tostring(actual)))
  end
end

local function assert_list_eq(actual, expected, label)
  assert_eq(#actual, #expected, label .. ".len")
  for i = 1, #expected do
    assert_eq(actual[i], expected[i], string.format("%s[%d]", label, i))
  end
end

-- 1. Minimal note
local r1 = parse("> Quick idea about cache invalidation")
assert(r1 ~= nil, "r1 nil")
assert_eq(r1.kind, "note", "r1.kind")
assert_eq(r1.status, nil, "r1.status")
assert_eq(r1.priority, nil, "r1.priority")
assert_eq(r1.scope, nil, "r1.scope")
assert_eq(r1.content, "Quick idea about cache invalidation", "r1.content")

-- 2. List note
local r2 = parse("- > Quick idea about cache invalidation")
assert(r2 ~= nil, "r2 nil")
assert_eq(r2.kind, "note", "r2.kind")
assert_eq(r2.content, "Quick idea about cache invalidation", "r2.content")

-- 3. Rich note with header priority, scope, ">" in body, tags and action
local r3 = parse("p2 @studies/architecture > Latency > 100ms at p99 #perf #infra/k8s -> Measure impact on gateway")
assert(r3 ~= nil, "r3 nil")
assert_eq(r3.kind, "note", "r3.kind")
assert_eq(r3.priority, "p2", "r3.priority")
assert_eq(r3.scope, "studies/architecture", "r3.scope")
assert_eq(r3.content, "Latency > 100ms at p99", "r3.content")
assert_list_eq(r3.tags, { "perf", "infra/k8s" }, "r3.tags")
assert_eq(r3.action, "Measure impact on gateway", "r3.action")

-- 4. Full task with header priority p0..p4
local r4 = parse("- [ ] p1 @work/lend/bope > Refactor auth #architecture -> Open PR")
assert(r4 ~= nil, "r4 nil")
assert_eq(r4.kind, "task", "r4.kind")
assert_eq(r4.status, " ", "r4.status")
assert_eq(r4.priority, "p1", "r4.priority")
assert_eq(r4.scope, "work/lend/bope", "r4.scope")
assert_eq(r4.content, "Refactor auth", "r4.content")
assert_list_eq(r4.tags, { "architecture" }, "r4.tags")
assert_eq(r4.action, "Open PR", "r4.action")

-- 5. Anti-collision for tokens inside content (p1, p4, #123, %insight, +50ms stay in content)
local r5 = parse("> CPU +50ms, 100%, %insight, #123, p1, p4 and a -> b -> Validate")
assert(r5 ~= nil, "r5 nil")
assert_eq(r5.content, "CPU +50ms, 100%, %insight, #123, p1, p4 and a -> b", "r5.content")
assert_eq(r5.priority, nil, "r5.priority")
assert_list_eq(r5.tags, {}, "r5.tags")
assert_eq(r5.action, "Validate", "r5.action")

-- 6. Indented key:value metadata, next-line content, repeated keys and nested children
local doc = parse_document(table.concat({
  "[ ] @CasaDosPais/Natal >",
  "  Chegamos tarde",
  "",
  "- [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family",
  "  why: trânsito na estrada",
  "  why: saída atrasada",
  "  location: Monte Claro",
  "  due: 2026-12-30",
  "  https://maps.example.com/route",
  "  14:30 chegada prevista",
  "  - [ ] > Desfazer as malas -> Organizar quarto",
  "  - [ ] p2 @work/docs > Update runbook",
}, "\n"))

assert_eq(#doc, 2, "doc.roots")
assert_eq(doc[1].scope, "CasaDosPais/Natal", "doc[1].scope")
assert_eq(doc[1].content, "Chegamos tarde", "doc[1].content")

local d2 = doc[2]
assert_eq(d2.priority, "p4", "d2.priority")
assert_eq(d2.scope, "CasaDosPais/Natal", "d2.scope")
assert_eq(d2.content, "Chegamos tarde\nhttps://maps.example.com/route\n14:30 chegada prevista", "d2.content")
assert_list_eq(d2.tags, { "family" }, "d2.tags")
assert_list_eq(d2.meta.why, { "trânsito na estrada", "saída atrasada" }, "d2.meta.why")
assert_eq(d2.meta.location, "Monte Claro", "d2.meta.location")
assert_eq(d2.meta.due, "2026-12-30", "d2.meta.due")
assert_eq(#d2.children, 2, "d2.children.len")
assert_eq(d2.children[1].scope, "CasaDosPais/Natal", "d2.children[1].scope")
assert_eq(d2.children[1].content, "Desfazer as malas", "d2.children[1].content")
assert_eq(d2.children[1].action, "Organizar quarto", "d2.children[1].action")
assert_eq(d2.children[2].scope, "work/docs", "d2.children[2].scope")
assert_eq(d2.children[2].priority, "p2", "d2.children[2].priority")

-- 7. List-prefixed metadata (- key: value), indented fence preserves parent, top-level fences ignored
local doc_obs = parse_document(table.concat({
  "- [ ] @trip/Natal > Travel plan",
  "  - from: Valória",
  "  ```",
  "  > ignored inside indented fence",
  "  ```",
  "  * where: Monte Claro",
  "  due: 2026-01-01",
  "```markdown",
  "- [ ] p0 @fake > Inside backtick fence",
  "```",
  "~~~",
  "> Inside tilde fence",
  "~~~",
  "> Real note after fences",
}, "\n"))
assert_eq(#doc_obs, 2, "doc_obs.roots")
assert_eq(doc_obs[1].meta.from, "Valória", "doc_obs.meta.from")
assert_eq(doc_obs[1].meta.where, "Monte Claro", "doc_obs.meta.where")
assert_eq(doc_obs[1].meta.due, "2026-01-01", "doc_obs.meta.due")
assert_eq(doc_obs[2].content, "Real note after fences", "doc_obs.after_fences")

-- 8. Invalid single lines (including invalid @scope matching Python parity)
assert_eq(parse("Plain text without separator"), nil, "invalid.plain")
assert_eq(parse("-> arrow without list space"), nil, "invalid.arrow_prefix")
assert_eq(parse("-foo > missing space after dash"), nil, "invalid.dash_no_space")
assert_eq(parse("@meu.projeto > invalid dot in scope"), nil, "invalid.dot_scope")
assert_eq(parse("@a//b > empty scope segment"), nil, "invalid.empty_seg_scope")
assert_eq(parse(">   "), nil, "invalid.empty_body")
assert_eq(parse(nil), nil, "invalid.nil")

print("Lua tests passed!")
