# Semantic Journal — Exemplos Práticos

Este documento reúne exemplos de uso da DSL definidos na [especificação formal](./specification.md), cobrindo formas mínimas, metadados, casos anti-colisão e um modelo de página diária.

---

## 1. Notas (`kind = "note"`)

Quando `[status]` está ausente, a entrada é classificada como **nota**.

```markdown
> Ideia rápida sobre invalidação de cache
- > Nota em lista sem visual de blockquote
* > Nota em lista usando asterisco
@trabalho/bope > Cache TTL padrão é 5m
@estudos/arquitetura > Latency > 100ms em p99 %insight +reuniao #perf -> Medir impacto no gateway
```

---

## 2. Tarefas (`kind = "task"`)

Quando `[status]` está presente no cabeçalho, a entrada é classificada como **tarefa**.

### Estados disponíveis

```markdown
- [ ] @trabalho/lend/bope > Refatorar auth p1 +reuniao d:2026-12-30 #arquitetura -> Abrir PR
- [~] @trabalho/lend/bope > Investigar timeout no worker p0 #infra/k8s
- [!] @trabalho/lend/bope > Publicar release v2.1 d:2026-12-28 -> Aguardando aprovação de segurança
- [x] @pessoal/casa > Trocar lâmpada da sala +casa
- [-] @estudos/rust > Ler capítulo sobre macros -> Adiado para o próximo trimestre
```

### Modo ultra-rápido (sem prefixo de lista)

```markdown
[ ] @pessoal/casa > Comprar filtro de água p2 -> Instalar na cozinha
[~] > Revisar anotações da reunião
```

---

## 3. Metadados em Ordem Livre

Todos os tokens de metadados após o `<conteúdo>` podem aparecer em qualquer ordem:

```markdown
- [ ] @produto/api > Padronizar códigos de erro #backend p1 d:2026-12-31 +terminal %decisao -> Documentar no OpenAPI
- [ ] @produto/api > Padronizar códigos de erro +terminal d:2026-12-31 %decisao p1 #backend -> Documentar no OpenAPI
```

Ambas as linhas produzem exatamente os mesmos campos estruturados no parser:
- `priority`: `"p1"`
- `due`: `"2026-12-31"`
- `location`: `"terminal"`
- `sem_types`: `["decisao"]`
- `tags`: `["backend"]`
- `action`: `"Documentar no OpenAPI"`

---

## 4. Proteção Anti-Colisão (Casos de Borda)

O parser em 4 fases garante que símbolos semelhantes dentro do texto livre não sejam interpretados como delimitadores ou metadados.

```markdown
# ">" no meio do texto não divide o cabeçalho
@infra > Latência > 100ms e throughput > 5k req/s %risco

# "->" e "=>" no meio do texto são preservados; apenas o último " -> " separa a ação
> Fluxo A -> B e função x => x + 1 -> Validar diagrama final

# Valores numéricos após %, +, # ou prioridade >= p4 permanecem no conteúdo
> CPU subiu +50ms e atingiu 100% no shard #123 com perfil p4 %insight

# @menção no corpo não altera o escopo
- [ ] @trabalho/docs > Alinhar revisão com @maria e @joao d:2026-12-29
```

---

## 5. Exemplo de Página Diária (`2026-12-25.md`)

```markdown
# 2026-12-25

## Captura Rápida

- [~] @trabalho/bope > Finalizar migração do parser p0 +terminal d:2026-12-25 #parser -> Rodar suíte de testes
- > @time comentou que o endpoint antigo será desligado em janeiro %risco #api
- [ ] @trabalho/bope > Escrever guia de onboarding d:2026-12-27 #docs -> Revisar com o time
> Usar SQLite em WAL mode reduz contenção de escrita em 4x %aprendizado #db/sqlite
- [!] @pessoal/financas > Renovar seguro residencial p1 d:2026-12-28 -> Aguardando cotação da corretora
- [x] @pessoal/casa > Organizar mesa de trabalho +casa
```

---

## 6. Consultas Rápidas com `ripgrep`

```bash
# Todas as tarefas ativas ([ ], [~], [!])
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+(?:@\S+\s+)?>\s+' examples.md

# Todas as entradas do escopo @trabalho/bope
rg '^\s*(?:[-*]\s+)?(?:\[[ ~!x-]\]\s+)?@trabalho/bope\S*\s+>' examples.md

# Tarefas críticas/altas (p0 ou p1) com prazo
rg '^\s*(?:[-*]\s+)?\[[ ~!]\]\s+.*\bp[01]\b.*\bd:\d{4}-\d{2}-\d{2}\b' examples.md

# Notas com %risco ou %aprendizado
rg '^\s*(?:[-*]\s+)?(?:@\S+\s+)?>\s+.*%(?:risco|aprendizado)\b' examples.md
```
