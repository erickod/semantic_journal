--- Implementação de referência do parser Semantic Journal (Space Lua / Lua 5.1+).
--- Baseada diretamente na Seção 7 de specification.md.

local function semJournal(line)
  if not line or type(line) ~= "string" then return nil end

  -- Fase 1: Cabeçalho ancorado (list_prefix?, [status]?, @scope?, > obrigatório)
  local rest = line:match("^%s*[-*]?%s*(.+)$")
  if not rest then return nil end

  local status = rest:match("^%[([ ~!x-])%]%s+")
  if status then
    rest = rest:gsub("^%[[ ~!x-]%]%s+", "", 1)
  end

  local scope = rest:match("^@([^%s>]+)%s+>%s+")
  local body = scope and rest:match("^@[^%s>]+%s+>%s+(.+)$") or rest:match("^>%s+(.+)$")
  if not body then return nil end
  body = body:gsub("%s+$", "")

  -- Fase 2: Split no último " -> "
  local main, action = body:match("^(.+)%s+%->%s+(.+)$")
  main = main or body

  -- Fase 3: Consumo da direita para a esquerda (ordem livre, anti-colisão)
  local tokens = {}
  for tok in main:gmatch("%S+") do
    tokens[#tokens + 1] = tok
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
      local st = t:match("^%%([A-Za-z\192-\255][A-Za-z0-9_%-\128-\255]*)$")
      if st then
        table.insert(sem_types, 1, st)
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

  -- Fase 4: Classificação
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
  }
end

return {
  parse = semJournal,
}
