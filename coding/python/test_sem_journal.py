"""Testes unitários para o parser Semantic Journal."""

import unittest

from sem_journal import JournalEntry, parse_entry


class TestSemJournalParser(unittest.TestCase):
    def test_minimal_note(self) -> None:
        entry = parse_entry("> Ideia rápida sobre invalidação de cache")
        self.assertEqual(
            entry,
            JournalEntry(
                kind="note",
                status=None,
                scope=None,
                content="Ideia rápida sobre invalidação de cache",
            ),
        )

    def test_list_prefixed_notes(self) -> None:
        for prefix in ("- ", "* "):
            entry = parse_entry(f"{prefix}> Nota em lista")
            self.assertIsNotNone(entry)
            assert entry is not None
            self.assertEqual(entry.kind, "note")
            self.assertEqual(entry.content, "Nota em lista")

    def test_rich_note_with_scope_and_collision(self) -> None:
        line = (
            "@estudos/arquitetura > Latency > 100ms em p99 "
            "%insight +reuniao #perf -> Medir impacto no gateway"
        )
        entry = parse_entry(line)
        self.assertEqual(
            entry,
            JournalEntry(
                kind="note",
                status=None,
                scope="estudos/arquitetura",
                content="Latency > 100ms em p99",
                sem_types=["insight"],
                location="reuniao",
                tags=["perf"],
                action="Medir impacto no gateway",
            ),
        )

    def test_task_statuses(self) -> None:
        for st in (" ", "~", "!", "x", "-"):
            entry = parse_entry(f"- [{st}] @trabalho/bope > Revisar PR")
            self.assertIsNotNone(entry)
            assert entry is not None
            self.assertEqual(entry.kind, "task")
            self.assertEqual(entry.status, st)
            self.assertEqual(entry.scope, "trabalho/bope")

    def test_free_metadata_order(self) -> None:
        a = parse_entry(
            "- [ ] @produto/api > Padronizar erros #backend p1 d:2026-12-31 +terminal %decisão -> Documentar"
        )
        b = parse_entry(
            "- [ ] @produto/api > Padronizar erros +terminal d:2026-12-31 %decisão p1 #backend -> Documentar"
        )
        self.assertEqual(a, b)
        assert a is not None
        self.assertEqual(a.priority, "p1")
        self.assertEqual(a.due, "2026-12-31")
        self.assertEqual(a.location, "terminal")
        self.assertEqual(a.sem_types, ["decisão"])
        self.assertEqual(a.tags, ["backend"])
        self.assertEqual(a.action, "Documentar")

    def test_anti_collision_in_body(self) -> None:
        line = "> CPU +50ms, 100% uso, %50, #123, p4, @maria e a -> b => c -> Validar"
        entry = parse_entry(line)
        assert entry is not None
        self.assertEqual(
            entry.content,
            "CPU +50ms, 100% uso, %50, #123, p4, @maria e a -> b => c",
        )
        self.assertIsNone(entry.priority)
        self.assertIsNone(entry.location)
        self.assertEqual(entry.sem_types, [])
        self.assertEqual(entry.tags, [])
        self.assertEqual(entry.action, "Validar")

    def test_subtags_and_multiple_tags(self) -> None:
        entry = parse_entry("> Ajustar HPA #infra/k8s #perf")
        assert entry is not None
        self.assertEqual(entry.tags, ["infra/k8s", "perf"])

    def test_invalid_lines(self) -> None:
        for bad in ("", "   ", "Texto sem separador", ">   ", None):
            self.assertIsNone(parse_entry(bad))


if __name__ == "__main__":
    unittest.main()
