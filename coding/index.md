# Semantic Journal — Implementações e Arquitetura de Parsing

Este diretório reúne as implementações de referência do parser determinístico em 4 fases definido em [`specification.md`](../specification.md), além das respectivas suítes de teste.

---

## Implementações Disponíveis

| Linguagem / Alvo | Arquivo | Testes | Comando de Verificação |
| :--- | :--- | :--- | :--- |
| **Lua / Space Lua** (SilverBullet) | [`lua/sem_journal.lua`](./lua/sem_journal.lua) | [`lua/test_sem_journal.lua`](./lua/test_sem_journal.lua) | `luajit test_sem_journal.lua` |
| **Python 3** | [`python/sem_journal.py`](./python/sem_journal.py) | [`python/test_sem_journal.py`](./python/test_sem_journal.py) | `python3 -m unittest test_sem_journal.py` |

---

## Pipeline de Parsing (4 Fases)

1. **Cabeçalho ancorado (`^`)**: extrai opcionalmente o prefixo de lista (`- ` / `* `), `[status]` e `@escopo`, exigindo o primeiro `> ` como separador para isolar `body`.
2. **Split no último ` -> `**: separa a ação derivada final sem quebrar setas (`->`, `=>`) presentes no conteúdo.
3. **Consumo da direita para a esquerda**: consome `p0..p3`, `d:YYYY-MM-DD`, `%tipo`, `+local` e `#tag` em qualquer ordem, interrompendo imediatamente ao encontrar a primeira palavra comum do conteúdo.
4. **Classificação**: define `kind = "task"` quando `status` está presente e `kind = "note"` caso contrário.

---

## Esquema de Saída

Todas as implementações produzem a mesma estrutura lógica:

```text
{
  kind:      "task" | "note",
  status:    " " | "~" | "!" | "x" | "-" | null,
  scope:     string | null,
  content:   string,
  priority:  "p0" | "p1" | "p2" | "p3" | null,
  sem_types: string[],
  location:  string | null,
  due:       "YYYY-MM-DD" | null,
  tags:      string[],
  action:    string | null
}
```
