"""Unit tests for the Semantic Journal linter."""

import unittest

from lint_sem_journal import lint_document


class TestSemJournalLinter(unittest.TestCase):
    def test_clean_document_has_no_warnings(self) -> None:
        doc = "\n".join(
            [
                "- [ ] p4 @CasaDosPais/Natal > Chegamos tarde #family -> Descansar",
                "  - why: trânsito na estrada",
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
                "- [ ] @work/bope > Check deadline",
                "  due:2026-01-01",
                "  Due: 2026-01-02",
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
                (8, "meta-missing-space"),
                (9, "meta-key-casing"),
            ],
        )

    def test_ignores_fenced_code_blocks(self) -> None:
        doc = "\n".join(
            [
                "```markdown",
                "- [ ] p5 @fake > Ignored inside fence",
                "```",
            ]
        )
        self.assertEqual(lint_document(doc), [])


if __name__ == "__main__":
    unittest.main()
