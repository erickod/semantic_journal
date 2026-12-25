package.path = "./?.lua;" .. package.path
local sem_journal = require("sem_journal")
local parse = sem_journal.parse

local function assert_eq(actual, expected, label)
  if actual ~= expected then
    error(string.format("[%s] esperado=%s, obtido=%s", label, tostring(expected), tostring(actual)))
  end
end

local function assert_list_eq(actual, expected, label)
  assert_eq(#actual, #expected, label .. ".len")
  for i = 1, #expected do
    assert_eq(actual[i], expected[i], string.format("%s[%d]", label, i))
  end
end

-- 1. Nota mínima
local r1 = parse("> Ideia rápida sobre invalidação de cache")
assert(r1 ~= nil, "r1 nil")
assert_eq(r1.kind, "note", "r1.kind")
assert_eq(r1.status, nil, "r1.status")
assert_eq(r1.scope, nil, "r1.scope")
assert_eq(r1.content, "Ideia rápida sobre invalidação de cache", "r1.content")

-- 2. Nota em lista
local r2 = parse("- > Ideia rápida sobre invalidação de cache")
assert(r2 ~= nil, "r2 nil")
assert_eq(r2.kind, "note", "r2.kind")
assert_eq(r2.content, "Ideia rápida sobre invalidação de cache", "r2.content")

-- 3. Nota rica com escopo e anti-colisão de ">" no corpo
local r3 = parse("@estudos/arquitetura > Latency > 100ms em p99 %insight +reuniao #perf -> Medir impacto no gateway")
assert(r3 ~= nil, "r3 nil")
assert_eq(r3.kind, "note", "r3.kind")
assert_eq(r3.scope, "estudos/arquitetura", "r3.scope")
assert_eq(r3.content, "Latency > 100ms em p99", "r3.content")
assert_list_eq(r3.sem_types, { "insight" }, "r3.sem_types")
assert_eq(r3.location, "reuniao", "r3.location")
assert_list_eq(r3.tags, { "perf" }, "r3.tags")
assert_eq(r3.action, "Medir impacto no gateway", "r3.action")

-- 4. Tarefa completa
local r4 = parse("- [ ] @trabalho/lend/bope > Refatorar auth p1 +reuniao d:2026-12-30 #arquitetura -> Abrir PR")
assert(r4 ~= nil, "r4 nil")
assert_eq(r4.kind, "task", "r4.kind")
assert_eq(r4.status, " ", "r4.status")
assert_eq(r4.scope, "trabalho/lend/bope", "r4.scope")
assert_eq(r4.content, "Refatorar auth", "r4.content")
assert_eq(r4.priority, "p1", "r4.priority")
assert_eq(r4.location, "reuniao", "r4.location")
assert_eq(r4.due, "2026-12-30", "r4.due")
assert_list_eq(r4.tags, { "arquitetura" }, "r4.tags")
assert_eq(r4.action, "Abrir PR", "r4.action")

-- 5. Anti-colisão de tokens no conteúdo
local r5 = parse("> CPU +50ms e 100% no shard #123 com p4 e a -> b -> Validar")
assert(r5 ~= nil, "r5 nil")
assert_eq(r5.content, "CPU +50ms e 100% no shard #123 com p4 e a -> b", "r5.content")
assert_eq(r5.priority, nil, "r5.priority")
assert_eq(r5.location, nil, "r5.location")
assert_list_eq(r5.tags, {}, "r5.tags")
assert_eq(r5.action, "Validar", "r5.action")

-- 6. Linhas inválidas
assert_eq(parse("Texto comum sem separador"), nil, "invalid.plain")
assert_eq(parse(">   "), nil, "invalid.empty_body")
assert_eq(parse(nil), nil, "invalid.nil")

print("Lua tests passed!")
