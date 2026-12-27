--- Reference implementation of the Semantic Journal parser (Space Lua / Lua 5.1+).
--- Based directly on specification.md (v1.0.0-draft).

local function isValidScope(scope)
  if not scope or scope == "" then return false end
  if scope:sub(1, 1) == "/" or scope:sub(-1) == "/" or scope:find("//", 1, true) then
    return false
  end
  for seg in scope:gmatch("[^/]+") do
    if not seg:match("^[A-Za-z0-9_%-\128-\255]+$") then
      return false
    end
  end
  return true
end

local function semJournal(line, allow_empty_content)
  if not line or type(line) ~= "string" then return nil end

  -- Phase 1: Anchored header (list_prefix?, [status]?, p0..p4?, @scope?, required >)
  local rest = line:match("^%s*[-*]%s+(.+)$") or line:match("^%s*(.+)$")
  if not rest then return nil end

  local status = rest:match("^%[([ ~!x-])%]%s+")
  if status then
    rest = rest:gsub("^%[[ ~!x-]%]%s+", "", 1)
  end

  local priority = rest:match("^(p[0-4])%s+")
  if priority then
    rest = rest:gsub("^p[0-4]%s+", "", 1)
  end

  local scope = rest:match("^@([^%s>]+)%s+>")
  if scope then
    if not isValidScope(scope) then return nil end
    rest = rest:gsub("^@[^%s>]+%s+", "", 1)
  end

  local body = rest:match("^>%s+(.+)$")
  if not body then
    if allow_empty_content and rest:match("^>%s*$") then
      body = ""
    else
      return nil
    end
  end
  body = body:gsub("%s+$", "")

  -- Phase 2: Split on the last " -> "
  local main, action = body:match("^(.+)%s+%->%s+(.+)$")
  main = main or body

  -- Phase 3: Right-to-left #tag consumption
  local tokens = {}
  for tok in main:gmatch("%S+") do
    tokens[#tokens + 1] = tok
  end

  local tags = {}
  while #tokens > 0 do
    local tg = tokens[#tokens]:match("^#([A-Za-z\192-\255][A-Za-z0-9_/%-\128-\255]*)$")
    if tg then
      table.insert(tags, 1, tg)
      tokens[#tokens] = nil
    else
      break
    end
  end

  local content = table.concat(tokens, " ")
  if content == "" and not allow_empty_content then return nil end

  -- Phase 4: Classification
  return {
    kind = status and "task" or "note",
    status = status,
    priority = priority,
    scope = scope,
    content = content,
    tags = tags,
    action = action,
    meta = {},
    children = {},
  }
end

local function addMeta(meta, key, value)
  local existing = meta[key]
  if existing == nil then
    meta[key] = value
  elseif type(existing) == "table" then
    existing[#existing + 1] = value
  else
    meta[key] = { existing, value }
  end
end

local function hasAnyMeta(meta)
  return next(meta) ~= nil
end

local function pruneEmpty(entries)
  local out = {}
  for i = 1, #entries do
    local e = entries[i]
    e.children = pruneEmpty(e.children)
    if e.content ~= "" or hasAnyMeta(e.meta) or #e.children > 0 then
      out[#out + 1] = e
    end
  end
  return out
end

local function matchFence(trimmed)
  local fence = trimmed:match("^(```+)") or trimmed:match("^(~~~+)")
  if fence then
    return fence:sub(1, 1), #fence
  end
  return nil, 0
end

local function parseDocument(text)
  if not text or type(text) ~= "string" then return {} end

  local roots = {}
  local stack = {}
  local fence_char, fence_len = nil, 0

  for line in (text .. "\n"):gmatch("(.-)\r?\n") do
    local trimmed = line:match("^%s*(.-)%s*$")

    local fc, fl = matchFence(trimmed)
    if fence_char then
      if fc == fence_char and fl >= fence_len and trimmed:match("^" .. fence_char .. "+$") then
        fence_char, fence_len = nil, 0
      end
    elseif fc then
      local indent = #(line:match("^(%s*)") or "")
      while #stack > 0 and stack[#stack].indent >= indent do
        stack[#stack] = nil
      end
      fence_char, fence_len = fc, fl
    elseif trimmed == "" then
      stack = {}
    else
      local indent = #(line:match("^(%s*)") or "")
      local entry = semJournal(line, true)

      if entry then
        while #stack > 0 and stack[#stack].indent >= indent do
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
        while #stack > 0 and stack[#stack].indent >= indent do
          stack[#stack] = nil
        end

        if #stack > 0 then
          local owner = stack[#stack].entry
          local meta_src = trimmed:gsub("^[-*]%s+", "", 1)
          local k, v = meta_src:match("^([A-Za-z\192-\255][A-Za-z0-9_%-\128-\255]*):%s+(.+)$")
          if k then
            addMeta(owner.meta, k, v)
          else
            if owner.content == "" then
              owner.content = trimmed
            else
              owner.content = owner.content .. "\n" .. trimmed
            end
          end
        else
          stack = {}
        end
      end
    end
  end

  return pruneEmpty(roots)
end

return {
  parse = semJournal,
  parse_document = parseDocument,
}
