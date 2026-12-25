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
                scope=None,
                content="Quick idea about cache invalidation",
            ),
        )

    def test_list_prefixed_notes(self) -> None:
        for prefix in ("- ", "* "):
            entry = parse_entry(f"{prefix}> List note")
            self.assertIsNotNone(entry)
            assert entry is not None
            self.assertEqual(entry.kind, "note")
            self.assertEqual(entry.content, "List note")

    def test_rich_note_with_scope_and_collision(self) -> None:
        line = (
            "@studies/architecture > Latency > 100ms at p99 "
            "%insight +meeting #perf -> Measure impact on gateway"
        )
        entry = parse_entry(line)
        self.assertEqual(
            entry,
            JournalEntry(
                kind="note",
                status=None,
                scope="studies/architecture",
                content="Latency > 100ms at p99",
                sem_types=[{"key": "insight", "value": None}],
                location="meeting",
                tags=["perf"],
                action="Measure impact on gateway",
            ),
        )

    def test_task_statuses(self) -> None:
        for st in (" ", "~", "!", "x", "-"):
            entry = parse_entry(f"- [{st}] @work/bope > Review PR")
            self.assertIsNotNone(entry)
            assert entry is not None
            self.assertEqual(entry.kind, "task")
            self.assertEqual(entry.status, st)
            self.assertEqual(entry.scope, "work/bope")

    def test_free_metadata_order(self) -> None:
        a = parse_entry(
            "- [ ] @product/api > Standardize errors #backend p1 d:2026-12-31 +terminal %decision -> Document"
        )
        b = parse_entry(
            "- [ ] @product/api > Standardize errors +terminal d:2026-12-31 %decision p1 #backend -> Document"
        )
        self.assertEqual(a, b)
        assert a is not None
        self.assertEqual(a.priority, "p1")
        self.assertEqual(a.due, "2026-12-31")
        self.assertEqual(a.location, "terminal")
        self.assertEqual(a.sem_types, [{"key": "decision", "value": None}])
        self.assertEqual(a.tags, ["backend"])
        self.assertEqual(a.action, "Document")

    def test_anti_collision_in_body(self) -> None:
        line = "> CPU +50ms, 100% usage, %50, #123, p4, @maria and a -> b => c -> Validate"
        entry = parse_entry(line)
        assert entry is not None
        self.assertEqual(
            entry.content,
            "CPU +50ms, 100% usage, %50, #123, p4, @maria and a -> b => c",
        )
        self.assertIsNone(entry.priority)
        self.assertIsNone(entry.location)
        self.assertEqual(entry.sem_types, [])
        self.assertEqual(entry.tags, [])
        self.assertEqual(entry.action, "Validate")

    def test_subtags_and_multiple_tags(self) -> None:
        entry = parse_entry("> Tune HPA #infra/k8s #perf")
        assert entry is not None
        self.assertEqual(entry.tags, ["infra/k8s", "perf"])

    def test_subline_opener_and_document_tree(self) -> None:
        entry = parse_entry("- [ ] @work/bope > Refactor auth p1 #arch :")
        assert entry is not None
        self.assertTrue(entry.has_sublines)
        self.assertEqual(entry.tags, ["arch"])

        doc = parse_document(
            "\n".join(
                [
                    "- [ ] @work/bope > Refactor auth p1 #arch :",
                    "  - > Use short-lived JWT %decision",
                    "  - [ ] > Update unit tests p2 :",
                    "    - > Mock token clock %insight",
                    "  - [ ] @work/docs > Update runbook p3",
                ]
            )
        )
        self.assertEqual(len(doc), 1)
        root = doc[0]
        self.assertEqual(len(root.children), 3)
        self.assertEqual(root.children[0].scope, "work/bope")
        self.assertTrue(root.children[1].has_sublines)
        self.assertEqual(len(root.children[1].children), 1)
        self.assertEqual(root.children[1].children[0].scope, "work/bope")
        self.assertEqual(root.children[2].scope, "work/docs")

        doc_no_colon = parse_document(
            "\n".join(
                [
                    "- [ ] @work/bope > Parent without colon",
                    "  - > Not attached because parent has no trailing colon",
                ]
            )
        )
        self.assertEqual(len(doc_no_colon), 2)
        self.assertEqual(len(doc_no_colon[0].children), 0)

    def test_colon_in_url_or_time_not_subline(self) -> None:
        entry = parse_entry("> Check https://example.com at 14:30 d:2026-12-25")
        assert entry is not None
        self.assertFalse(entry.has_sublines)

    def test_semantic_key_with_parenthesized_value(self) -> None:
        entry = parse_entry(
            "- [ ] @work/bope > Refactor auth %decision(testing) %why(goal defined last year) p1 #arch"
        )
        assert entry is not None
        self.assertEqual(entry.content, "Refactor auth")
        self.assertEqual(entry.priority, "p1")
        self.assertEqual(
            entry.sem_types,
            [
                {"key": "decision", "value": "testing"},
                {"key": "why", "value": "goal defined last year"},
            ],
        )
        self.assertEqual(entry.tags, ["arch"])

    def test_invalid_lines(self) -> None:
        for bad in (
            "",
            "   ",
            "Plain text without separator",
            "-> arrow without list space",
            "-foo > missing space after dash",
            ">   ",
            None,
        ):
            self.assertIsNone(parse_entry(bad))


if __name__ == "__main__":
    unittest.main()
