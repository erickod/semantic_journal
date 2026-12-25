package.path = "./?.lua;" .. package.path
local sem_journal = require("sem_journal")
local parse = sem_journal.parse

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
assert_eq(r1.scope, nil, "r1.scope")
assert_eq(r1.content, "Quick idea about cache invalidation", "r1.content")

-- 2. List note
local r2 = parse("- > Quick idea about cache invalidation")
assert(r2 ~= nil, "r2 nil")
assert_eq(r2.kind, "note", "r2.kind")
assert_eq(r2.content, "Quick idea about cache invalidation", "r2.content")

-- 3. Rich note with scope and anti-collision for ">" in body
local r3 = parse("@studies/architecture > Latency > 100ms at p99 %insight +meeting #perf -> Measure impact on gateway")
assert(r3 ~= nil, "r3 nil")
assert_eq(r3.kind, "note", "r3.kind")
assert_eq(r3.scope, "studies/architecture", "r3.scope")
assert_eq(r3.content, "Latency > 100ms at p99", "r3.content")
assert_eq(#r3.sem_types, 1, "r3.sem_types.len")
assert_eq(r3.sem_types[1].key, "insight", "r3.sem_types[1].key")
assert_eq(r3.sem_types[1].value, nil, "r3.sem_types[1].value")
assert_eq(r3.location, "meeting", "r3.location")
assert_list_eq(r3.tags, { "perf" }, "r3.tags")
assert_eq(r3.action, "Measure impact on gateway", "r3.action")

-- 4. Full task
local r4 = parse("- [ ] @work/lend/bope > Refactor auth p1 +meeting d:2026-12-30 #architecture -> Open PR")
assert(r4 ~= nil, "r4 nil")
assert_eq(r4.kind, "task", "r4.kind")
assert_eq(r4.status, " ", "r4.status")
assert_eq(r4.scope, "work/lend/bope", "r4.scope")
assert_eq(r4.content, "Refactor auth", "r4.content")
assert_eq(r4.priority, "p1", "r4.priority")
assert_eq(r4.location, "meeting", "r4.location")
assert_eq(r4.due, "2026-12-30", "r4.due")
assert_list_eq(r4.tags, { "architecture" }, "r4.tags")
assert_eq(r4.action, "Open PR", "r4.action")

-- 5. Anti-collision for tokens inside content
local r5 = parse("> CPU +50ms and 100% on shard #123 with p4 and a -> b -> Validate")
assert(r5 ~= nil, "r5 nil")
assert_eq(r5.content, "CPU +50ms and 100% on shard #123 with p4 and a -> b", "r5.content")
assert_eq(r5.priority, nil, "r5.priority")
assert_eq(r5.location, nil, "r5.location")
assert_list_eq(r5.tags, {}, "r5.tags")
assert_eq(r5.action, "Validate", "r5.action")

-- 6. Subline opener " :" and document tree
local r6 = parse("- [ ] @work/bope > Refactor auth p1 #arch :")
assert(r6 ~= nil, "r6 nil")
assert_eq(r6.has_sublines, true, "r6.has_sublines")
assert_list_eq(r6.tags, { "arch" }, "r6.tags")

local doc = sem_journal.parse_document(table.concat({
  "- [ ] @work/bope > Refactor auth p1 #arch :",
  "  - > Use short-lived JWT %decision",
  "  - [ ] > Update unit tests p2 :",
  "    - > Mock token clock %insight",
  "  - [ ] @work/docs > Update runbook p3",
}, "\n"))
assert_eq(#doc, 1, "doc.roots")
assert_eq(#doc[1].children, 3, "doc.children")
assert_eq(doc[1].children[1].scope, "work/bope", "doc.inherit_scope_1")
assert_eq(doc[1].children[2].has_sublines, true, "doc.nested_has_sublines")
assert_eq(#doc[1].children[2].children, 1, "doc.nested_children")
assert_eq(doc[1].children[2].children[1].scope, "work/bope", "doc.inherit_scope_2")
assert_eq(doc[1].children[3].scope, "work/docs", "doc.override_scope")

local doc_no_colon = sem_journal.parse_document(table.concat({
  "- [ ] @work/bope > Parent without colon",
  "  - > Not attached because parent has no trailing colon",
}, "\n"))
assert_eq(#doc_no_colon, 2, "doc_no_colon.roots")
assert_eq(#doc_no_colon[1].children, 0, "doc_no_colon.children")

-- 7. Semantic key(value) with spaces
local r7 = parse("- [ ] @work/bope > Refactor auth %decision(testing) %why(goal defined last year) p1 #arch")
assert(r7 ~= nil, "r7 nil")
assert_eq(r7.content, "Refactor auth", "r7.content")
assert_eq(r7.priority, "p1", "r7.priority")
assert_eq(#r7.sem_types, 2, "r7.sem_types.len")
assert_eq(r7.sem_types[1].key, "decision", "r7.sem_types[1].key")
assert_eq(r7.sem_types[1].value, "testing", "r7.sem_types[1].value")
assert_eq(r7.sem_types[2].key, "why", "r7.sem_types[2].key")
assert_eq(r7.sem_types[2].value, "goal defined last year", "r7.sem_types[2].value")
assert_list_eq(r7.tags, { "arch" }, "r7.tags")

-- 8. Invalid lines
assert_eq(parse("Plain text without separator"), nil, "invalid.plain")
assert_eq(parse("-> arrow without list space"), nil, "invalid.arrow_prefix")
assert_eq(parse("-foo > missing space after dash"), nil, "invalid.dash_no_space")
assert_eq(parse(">   "), nil, "invalid.empty_body")
assert_eq(parse(nil), nil, "invalid.nil")

print("Lua tests passed!")
