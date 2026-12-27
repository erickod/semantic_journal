"""Unit tests for the Semantic Journal linter."""

import unittest

from lint_sem_journal import lint_document


class TestSemJournalLinter(unittest.TestCase):
    def test_clean_document_has_no_warnings(self) -> None:
        doc = "\n".join(
            [
                "- [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family -> Descansar",
                "  - why: trânsito na estrada",
                "  ```",
                "  example snippet",
                "  ```",
                "  where: Monte Claro",
                "  due: 2026-12-30",
                "  https://maps.example.com/route",
                "  14:30 chegada prevista",
                "  - [ ] > Desfazer as malas -> Organizar quarto",
            ]
        )
        self.assertEqual(lint_document(doc), [])

    def test_detects_all_silent_loss_cases(self) -> None:
        doc = "\n".join(
            [
                "- [ ] p1 @work/bope > Refactor auth",
                "",
                "  due: 2026-12-30",
                "- [ ] @work/bope > Fix bug -> Open PR #ops",
                "- [ ] p5 @work/bope > Invalid priority range",
                "- [ ] @work/bope p1 > Priority after scope",
                "- [ ] @work/bope p9 > Out of range priority after scope",
                "- [ ] @work/bope > Check deadline",
                "  due:2026-01-01",
                "  Due: 2026-01-02",
                "  due: amanha",
                "  due: 2026-13-45",
            ]
        )
        codes = [(w.line, w.code) for w in lint_document(doc)]
        self.assertEqual(
            codes,
            [
                (3, "blank-before-meta"),
                (4, "tag-in-action"),
                (5, "invalid-header-priority"),
                (6, "invalid-header-priority"),
                (7, "invalid-header-priority"),
                (9, "meta-missing-space"),
                (10, "meta-key-casing"),
                (11, "invalid-due-date"),
                (12, "invalid-due-date"),
            ],
        )

    def test_detects_malformed_headers(self) -> None:
        doc = "\n".join(
            [
                "@meu projeto > Space in scope",
                "[X] @work/bope > Uppercase status",
                "@a> Missing space before gt",
                "@meu.projeto > Dot in scope",
            ]
        )
        codes = [(w.line, w.code) for w in lint_document(doc)]
        self.assertEqual(
            codes,
            [
                (1, "malformed-header"),
                (2, "malformed-header"),
                (3, "malformed-header"),
                (4, "malformed-header"),
            ],
        )

    def test_detects_unclosed_fence_and_ignores_closed_fence(self) -> None:
        closed = "\n".join(
            [
                "```markdown",
                "- [ ] p5 @fake > Ignored inside fence",
                "```",
            ]
        )
        self.assertEqual(lint_document(closed), [])

        unclosed = "\n".join(
            [
                "> Real entry",
                "```",
                "> Swallowed entry",
            ]
        )
        self.assertEqual(
            [(w.line, w.code) for w in lint_document(unclosed)],
            [(2, "unclosed-fence")],
        )


if __name__ == "__main__":
    unittest.main()
