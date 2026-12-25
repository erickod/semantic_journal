--- Reference implementation of the Semantic Journal parser (Space Lua / Lua 5.1+).
--- Based directly on Section 7 of specification.md.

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
  local sem_types, sem_values, tags = {}, {}, {}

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
        table.insert(sem_types, 1, st)
        if sv ~= nil then
          sem_values[st] = sv
        end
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
    sem_values = sem_values,
    location = location,
    due = due,
    tags = tags,
    action = action,
    has_sublines = has_sublines,
  }
end

local function parseDocument(text)
  if not text or type(text) ~= "string" then return {} end

  local roots = {}
  local stack = {}

  for line in (text .. "\n"):gmatch("(.-)\r?\n") do
    local entry = semJournal(line)
    if entry then
      entry.children = {}
      local indent = #(line:match("^(%s*)") or "")

      while #stack > 0 and (stack[#stack].indent >= indent or not stack[#stack].entry.has_sublines) do
        stack[#stack] = nil
      end

      if #stack > 0 then
        local parent = stack[#stack].entry
        if not entry.scope and parent.scope then
          entry.scope = parent.scope
        end
        parent.children[#parent.children + 1] = entry
      else
        roots[#roots + 1] = entry
      end

      stack[#stack + 1] = { indent = indent, entry = entry }
    else
      stack = {}
    end
  end

  return roots
end

return {
  parse = semJournal,
  parse_document = parseDocument,
}
