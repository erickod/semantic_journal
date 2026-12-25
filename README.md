# Semantic Journal (`Sem Journal`)

Uma DSL (linguagem de domínio específico) em linha única, pensada para captura rápida em texto plano (`.md`) com zero *lock-in*, legível por humanos e determinística para parsers.

- **Versão:** `1.0.0`
- **Data:** `2026-12-25`
- **Autor:** Erick Duarte (`erickod@gmail.com`)
- **Licença:** CC BY 4.0

---

## Visão Geral

O **Semantic Journal** unifica **notas** e **tarefas** na mesma gramática e com o mesmo separador (`>`). Basta `> <conteúdo>` para formar uma entrada válida; estado, escopo, metadados e ação derivada são opcionais.

```text
[list_prefix]? [status]? @escopo[/projeto]? > <conteúdo> [metadados...] [-> <ação>]?
```

### Exemplos Rápidos

```markdown
> Ideia rápida sobre invalidação de cache

- > Nota em lista sem visual de blockquote

@estudos/arquitetura > Latency > 100ms em p99 %insight +reuniao #perf -> Medir impacto no gateway

- [ ] @trabalho/lend/bope > Refatorar auth p1 +reuniao d:2026-12-30 #arquitetura -> Abrir PR

[ ] @pessoal/casa > Comprar filtro de água p2 -> Instalar na cozinha
```

---

## Tokens e Estados

| Token | Papel | Obrigatório | Formatos / Valores |
| :--- | :--- | :---: | :--- |
| `- ` / `* ` | Prefixo de lista Markdown | Não | `- ` ou `* ` no início da linha |
| `[status]` | Estado da tarefa (ausente = **Nota**) | Não | `[ ]` aberta, `[~]` fazendo, `[!]` bloqueada, `[x]` feita, `[-]` cancelada |
| `@escopo` | Hierarquia de contexto e projeto | Não | `@ctx1/ctx2/Projeto` |
| `>` | Separador único de entrada | **Sim** | `>` seguido de espaço |
| `p0`..`p3` | Prioridade | Não | `p0` (crítica) até `p3` (baixa) |
| `%tipo` | Qualificador semântico | Não | `%insight`, `%decisão`, `%risco`, `%dúvida`, `%aprendizado` |
| `+local` | Local de contexto | Não | `+reuniao`, `+casa`, `+terminal` |
| `d:data` | Data ou prazo | Não | `d:YYYY-MM-DD` |
| `#tag` | Tag transversal (aceita subtags) | Não | `#perf`, `#infra/k8s` |
| `-> ação` | Próximo passo / resultado esperado | Não | ` -> <texto até o fim da linha>` |

---

## Estrutura do Repositório

- [`specification.md`](./specification.md) — Especificação formal completa: princípios de design, tabela anti-colisão, gramática EBNF, algoritmo determinístico em 4 fases, implementação Space Lua e consultas `ripgrep`.
- [`examples.md`](./examples.md) — Catálogo de exemplos práticos, casos de borda anti-colisão e modelo de diário em Markdown.
- [`coding/`](./coding/index.md) — Índice técnico das implementações de referência (`Lua` e `Python`), esquema de saída e suítes de teste.

---

## Compatibilidade

- **Markdown puro / CLI:** Funciona com qualquer editor de texto e ferramentas como `ripgrep` (`rg`).
- **Obsidian / SilverBullet:**
  - Use `- [ ] ...` para renderizar checkboxes clicáveis.
  - Use `- > ...` para renderizar notas em lista comum em vez de blockquote (`> ...`).
