"""Unit tests for the Semantic Journal parser."""

import unittest

from sem_journal import JournalEntry, parse_document, parse_entry


class TestSemJournalParser(unittest.TestCase):
    def test_minimal_note(self) -> None:
        entry = parse_entry("> Quick idea about cache invalidation")
        self.assertEqual(
            entry,
            JournalEntry(
                kind="note",
                status=None,
                priority=None,
                scope=None,
                content="Quick idea about cache invalidation",
            ),
        )

    def test_list_prefixed_notes(self) -> None:
        for prefix in ("- ", "* "):
            entry = parse_entry(f"{prefix}> List note")
            assert entry is not None
            self.assertEqual(entry.kind, "note")
            self.assertEqual(entry.content, "List note")

    def test_rich_note_with_priority_scope_tags_and_action(self) -> None:
        line = (
            "p2 @studies/architecture > Latency > 100ms at p99 "
            "#perf #infra/k8s -> Measure impact on gateway"
        )
        entry = parse_entry(line)
        self.assertEqual(
            entry,
            JournalEntry(
                kind="note",
                status=None,
                priority="p2",
                scope="studies/architecture",
                content="Latency > 100ms at p99",
                tags=["perf", "infra/k8s"],
                action="Measure impact on gateway",
            ),
        )

    def test_task_statuses(self) -> None:
        for st in (" ", "~", "!", "x", "-"):
            entry = parse_entry(f"- [{st}] @work/bope > Review PR")
            assert entry is not None
            self.assertEqual(entry.kind, "task")
            self.assertEqual(entry.status, st)
            self.assertEqual(entry.scope, "work/bope")

    def test_header_priority_range_for_tasks_and_notes(self) -> None:
        for level in ("p0", "p1", "p2", "p3", "p4"):
            task = parse_entry(f"- [ ] {level} @work/bope > Ship release")
            assert task is not None
            self.assertEqual(task.kind, "task")
            self.assertEqual(task.priority, level)
            self.assertEqual(task.scope, "work/bope")

            note = parse_entry(f"{level} @work/bope > Important note")
            assert note is not None
            self.assertEqual(note.kind, "note")
            self.assertEqual(note.priority, level)
            self.assertEqual(note.scope, "work/bope")

    def test_anti_collision_in_body(self) -> None:
        line = "> CPU +50ms, 100%, %insight, #123, p1, p4, @maria and a -> b => c -> Validate"
        entry = parse_entry(line)
        assert entry is not None
        self.assertEqual(
            entry.content,
            "CPU +50ms, 100%, %insight, #123, p1, p4, @maria and a -> b => c",
        )
        self.assertIsNone(entry.priority)
        self.assertEqual(entry.tags, [])
        self.assertEqual(entry.action, "Validate")

    def test_next_line_content_indented_meta_and_children(self) -> None:
        doc = parse_document(
            "\n".join(
                [
                    "[ ] @CasaDosPais/Natal >",
                    "  Chegamos tarde",
                    "",
                    "- [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family",
                    "  why: trânsito na estrada",
                    "  why: saída atrasada",
                    "  location: Monte Claro",
                    "  due: 2026-12-30",
                    "  https://maps.example.com/route",
                    "  14:30 chegada prevista",
                    "  - [ ] > Desfazer as malas -> Organizar quarto",
                    "  - [ ] p2 @work/docs > Update runbook",
                ]
            )
        )
        self.assertEqual(len(doc), 2)
        self.assertEqual(doc[0].scope, "CasaDosPais/Natal")
        self.assertEqual(doc[0].content, "Chegamos tarde")

        d2 = doc[1]
        self.assertEqual(d2.priority, "p4")
        self.assertEqual(d2.scope, "CasaDosPais/Natal")
        self.assertEqual(
            d2.content,
            "Chegamos tarde\nhttps://maps.example.com/route\n14:30 chegada prevista",
        )
        self.assertEqual(d2.tags, ["family"])
        self.assertEqual(
            d2.meta,
            {
                "why": ["trânsito na estrada", "saída atrasada"],
                "location": "Monte Claro",
                "due": "2026-12-30",
            },
        )
        self.assertEqual(len(d2.children), 2)
        self.assertEqual(d2.children[0].scope, "CasaDosPais/Natal")
        self.assertEqual(d2.children[0].content, "Desfazer as malas")
        self.assertEqual(d2.children[0].action, "Organizar quarto")
        self.assertEqual(d2.children[1].scope, "work/docs")
        self.assertEqual(d2.children[1].priority, "p2")

    def test_nested_grandchild_and_meta_ownership(self) -> None:
        doc = parse_document(
            "\n".join(
                [
                    "- [ ] p1 @work/bope > Refactor auth #architecture",
                    "  due: 2026-12-30",
                    "  - [ ] p2 > Update unit tests -> Open PR",
                    "    why: keep 100% parser parity",
                    "    - > Mock token clock edge case",
                ]
            )
        )
        self.assertEqual(len(doc), 1)
        root = doc[0]
        self.assertEqual(root.meta, {"due": "2026-12-30"})
        self.assertEqual(len(root.children), 1)
        child = root.children[0]
        self.assertEqual(child.scope, "work/bope")
        self.assertEqual(child.meta, {"why": "keep 100% parser parity"})
        self.assertEqual(len(child.children), 1)
        self.assertEqual(child.children[0].scope, "work/bope")
        self.assertEqual(child.children[0].content, "Mock token clock edge case")

    def test_list_prefixed_meta_and_fenced_code_blocks_ignored(self) -> None:
        doc = parse_document(
            "\n".join(
                [
                    "- [ ] @trip/Natal > Travel plan",
                    "  - from: Valória",
                    "  ```",
                    "  > ignored inside indented fence",
                    "  ```",
                    "  * where: Monte Claro",
                    "  due: 2026-01-01",
                    "```markdown",
                    "- [ ] p0 @fake > Inside backtick fence",
                    "```",
                    "~~~",
                    "> Inside tilde fence",
                    "~~~",
                    "> Real note after fences",
                ]
            )
        )
        self.assertEqual(len(doc), 2)
        self.assertEqual(
            doc[0].meta,
            {"from": "Valória", "where": "Monte Claro", "due": "2026-01-01"},
        )
        self.assertEqual(doc[1].content, "Real note after fences")

    def test_invalid_lines(self) -> None:
        for bad in (
            "",
            "   ",
            "Plain text without separator",
            "-> arrow without list space",
            "-foo > missing space after dash",
            "@meu.projeto > invalid dot in scope",
            "@a//b > empty scope segment",
            ">   ",
            None,
        ):
            self.assertIsNone(parse_entry(bad))


if __name__ == "__main__":
    unittest.main()
