# Semantic Journal DSL — Especificação Formal

---
title: Semantic Journal
mininal: Sem Journal
version: 1.0.0
date: "2026-12-25"
author: Erick Duarte
email: erickod@gmail.com
license: CC BY 4.0
---

O **Semantic Journal** é uma alternativa prática ao **Bullet Journal**: uma DSL (linguagem de domínio específico) em linha única para captura rápida em texto plano (`.md`), legível por humanos e determinística para parsers. Seu objetivo principal é preservar a agilidade da **escrita manual** com transição imediata para **dumps em Markdown** ou integração com **softwares e scripts**, mantendo zero *lock-in*.

---

## 1. Princípios de Design

1. **Formato único homogêneo**: Tarefas e Notas compartilham a mesma gramática e o mesmo separador (`>`).
2. **Núcleo mínimo + resto opcional**: Basta `> <conteúdo>` para uma entrada válida; estado, escopo, metadados e ação são todos opcionais.
3. **Um sigilo por papel**:
   - `@` exclusivo para escopo/projeto no cabeçalho.
   - `>` exclusivo como separador do cabeçalho.
   - `p0..p3` para prioridade (sem Shift, sem dead keys).
   - `%tipo` para semântica (`%insight`, `%decisao`, `%risco`, `%duvida`, `%aprendizado`).
   - `+local` para lugar (`+reuniao`, `+casa`, `+terminal`).
   - `d:YYYY-MM-DD` para data/prazo.
   - `#tag` para tags transversais.
   - `->` para próximo passo / resultado esperado / ação derivada.
4. **Ordem livre no bloco de metadados**: Os tokens opcionais após `<conteúdo>` podem aparecer em qualquer ordem.
5. **Compatibilidade nativa com Markdown**: Aceita `- ` ou `* ` como prefixo de lista para renderização nativa de checkboxes (`- [ ]`) e listas (`- >`) no Obsidian e no SilverBullet.

---

## 2. Formato Unificado

```text
[list_prefix]? [status]? @escopo[/projeto]? > <conteúdo> [metadados...] [-> <ação>]?
```

### Formas Canônicas

- **Nota mínima (citação Markdown):**
  ```markdown
  > Ideia rápida sobre invalidação de cache
  ```
- **Nota mínima em lista (sem visual de blockquote):**
  ```markdown
  - > Ideia rápida sobre invalidação de cache
  ```
- **Nota rica com escopo e semântica:**
  ```markdown
  @estudos/arquitetura > Latency > 100ms em p99 %insight +reuniao #perf -> Medir impacto no gateway
  ```
- **Tarefa clicável (Obsidian / SilverBullet):**
  ```markdown
  - [ ] @trabalho/lend/bope > Refatorar auth p1 +reuniao d:2026-12-30 #arquitetura -> Abrir PR
  ```
- **Tarefa ultra-rápida (mobile, sem `- `):**
  ```markdown
  [ ] @pessoal/casa > Comprar filtro de água p2 -> Instalar na cozinha
  ```

---

## 3. Tabela de Tokens e Regras Anti-Colisão

| Token | Papel | Obrigatório | Estados / Formato | Proteção Anti-Colisão |
| :--- | :--- | :---: | :--- | :--- |
| `- ` / `* ` | Prefixo de lista Markdown | Não | `- ` ou `* ` | Apenas no início da linha (`^\s*[-*]\s+`) |
| `[status]` | Estado da tarefa (ausente = **Nota**) | Não | `[ ]` aberta, `[~]` fazendo, `[!]` bloqueada, `[x]` feita, `[-]` cancelada | Apenas no cabeçalho, antes de `@escopo` / `>` |
| `@escopo` | Hierarquia de contexto e projeto | Não | `@ctx1/ctx2/Projeto` | Apenas no cabeçalho; `@menção` no texto é ignorado |
| `>` | Separador único de entrada | **Sim** | `>` seguido de espaço | Ancorado ao cabeçalho; `> 100ms` no texto não divide |
| `p[0-3]` | Prioridade | Não | `p0` (crítica) até `p3` (baixa) | Somente `0..3` no bloco final (`p4+` fica no texto) |
| `%tipo` | Qualificador semântico | Não | `%insight`, `%decisão`, `%risco`, `%dúvida` | Ancorado em letra (`100%` e `%50` ficam no texto) |
| `+local` | Local de contexto | Não | `+reuniao`, `+casa`, `+terminal` | Ancorado em letra (`+50ms` fica no texto) |
| `d:data` | Data ou prazo | Não | `d:YYYY-MM-DD` | Padrão ISO explícito |
| `#tag` | Tag transversal (aceita subtags) | Não | `#perf`, `#infra/k8s` | Ancorado em letra (`#123` fica no texto) |
| `-> ação` | Próximo passo / resultado esperado | Não | ` -> <texto até o fim da linha>` | Split apenas no **último** ` -> ` com espaços |

> **Dica de renderização no Obsidian / SilverBullet:**
> - Use `- [ ] ...` quando quiser checkbox clicável na interface.
> - Use `- > ...` quando quiser nota em lista normal em vez de blockquote (`> ...`).

---

## 4. Gramática Formal (EBNF — estilo ISO/IEC 14977)

```ebnf
entry           = [ list_prefix ] , [ status , wsp ] , [ scope , wsp ] ,
                  ">" , wsp , content , { wsp , meta_token } ,
                  [ wsp , "->" , wsp , action ] ;

list_prefix     = { " " | "\t" } , ( "-" | "*" ) , wsp ;
status          = "[" , ( " " | "~" | "!" | "x" | "-" ) , "]" ;
scope           = "@" , ident , { "/" , ident } ;

meta_token      = priority | sem_type | location | due_date | tag ;
priority        = "p" , ( "0" | "1" | "2" | "3" ) ;
sem_type        = "%" , ident_alpha ;
location        = "+" , ident_alpha ;
due_date        = "d:" , digit , digit , digit , digit , "-" , digit , digit , "-" , digit , digit ;
tag             = "#" , ident_alpha , { "/" , ident_alpha } ;

ident           = ident_char , { ident_char } ;
ident_alpha     = letter , { ident_char } ;   (* evita colisão com +50ms, #123, %50 *)
ident_char      = letter | digit | "_" | "-" ;
letter          = "A".."Z" | "a".."z" | "À".."Ö" | "Ø".."ö" | "ø".."ÿ" ;
digit           = "0".."9" ;
wsp             = ( " " | "\t" ) , { " " | "\t" } ;

content         = ? texto não vazio (exclui meta_tokens finais e " -> action" final) ? ;
action          = ? texto não vazio até o fim da linha ? ;
```

---

## 5. Algoritmo de Parsing Determinístico (4 Fases)

Para garantir zero ambiguidade mesmo com texto livre contendo `>`, `->`, `=>`, URLs (`https://...`), `#123` ou `+50ms`, o parser executa 4 fases em ordem estrita:

1. **Fase 1 — Cabeçalho ancorado (`^`)**:
   Extrai opcionalmente `list_prefix`, `[status]` e `@scope`, exigindo o primeiro `>` seguido de espaço. Tudo após esse `>` forma `body`.
   ```regex
   ^\s*(?:[-*]\s+)?(?:\[(?P<status>[ ~!x-])\]\s+)?(?:@(?P<scope>[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+(?:/[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+)*)\s+)?\>\s+(?P<body>.+?)\s*$
   ```
2. **Fase 2 — Split no último ` -> `**:
   Usa match guloso à esquerda para isolar apenas a seta final ` -> <action>`, preservando expressões como `a -> b` ou `x => x + 1` dentro de `content`.
   ```regex
   ^(?P<main>.+)\s+->\s+(?P<action>.+)$
   ```
3. **Fase 3 — Consumo de metadados da direita para a esquerda**:
   Divide `main` por espaços em tokens e remove da direita para a esquerda enquanto o último token casar com `priority`, `due_date`, `sem_type`, `location` ou `tag`. Para imediatamente ao encontrar a primeira palavra comum do conteúdo.
4. **Fase 4 — Classificação**:
   - `status != nil` → `kind = "task"`
   - `status == nil` → `kind = "note"`

---

## 6. Unificação: Tarefa vs. Nota

| Aspecto | Tarefa (`[status]` presente) | Nota / Log (`[status]` ausente) |
| :--- | :--- | :--- |
| **Forma mínima** | `- [ ] > Revisar cache` | `> Cache TTL é 5m` (ou `- > Cache TTL é 5m`) |
| **Com escopo** | `- [ ] @trabalho/bope > Revisar cache` | `@trabalho/bope > Cache TTL é 5m` |
| **Separador** | `>` | `>` |
| **Metadados** | `p0..p3`, `%tipo`, `+local`, `d:YYYY-MM-DD`, `#tag` | `p0..p3`, `%tipo`, `+local`, `d:YYYY-MM-DD`, `#tag` |
| **Desdobramento** | `-> <critério de pronto / próximo passo>` | `-> <ação derivada>` |
| **Saída do parser** | `kind = "task"`, `status ∈ {" ","~","!","x","-"}` | `kind = "note"`, `status = nil` |

---

## 7. Implementação de Referência (Space Lua — SilverBullet)

```lua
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
```

---

## 8. Consultas Rápidas (`ripgrep` & Obsidian)

```bash
# Todas as tarefas ativas ([ ], [~], [!])
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+(?:@\S+\s+)?>\s+'

# Todas as entradas de um escopo hierárquico (@trabalho/lend...)
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?@trabalho/lend\S*\s+>'

# Tarefas críticas/altas (p0 ou p1) com prazo
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+.*\bp[01]\b.*\bd:\d{4}-\d{2}-\d{2}\b'

# Notas com %decisão ou %insight
rg '^\s*(?:[-*]\s+)?(?:@\S+\s+)?>\s+.*%(?:decisão|decisao|insight)\b'
```
