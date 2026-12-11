# =============================================================================
# EH3D-DOCS - tools/test_matrix_check.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The check of the capability matrix against the manifests, on written tables and on the repositories next to this one."""
from __future__ import annotations

import unittest

import matrix_check as mc

HEAD = "| Capability | Repository | Tested | Run on a machine | Notes |\n|---|---|---|---|---|\n"
KNOWN = {"EH3D-ONE": {"evidence": "simulator"}, "EH3D-BENCH": {"evidence": "bench"}, "EH3D-EMPTY": {"evidence": "none"}}


def matrix(*rows: str) -> str:
    covering = "| Everything | EH3D-ONE, EH3D-BENCH, EH3D-EMPTY | Partly | No | - |"
    return HEAD + "\n".join((*rows, covering)) + "\n"


class MatrixTests(unittest.TestCase):
    def test_a_true_table_has_no_problem(self) -> None:
        table = matrix("| Reads `a|b` | EH3D-ONE (`eh3d-x`) | Yes | No | - |", "| Moves | EH3D-BENCH | Yes | Yes | - |")
        self.assertEqual(mc.problems(table, "", KNOWN), [])

    def test_a_claim_of_a_machine_needs_the_evidence_of_a_machine(self) -> None:
        found = mc.problems(matrix("| Moves | EH3D-ONE | Yes | Yes | - |"), "", KNOWN)
        self.assertEqual(len(found), 1)
        self.assertIn("bench or field", found[0])

    def test_a_claim_of_tests_needs_some_evidence(self) -> None:
        self.assertIn("no evidence", mc.problems(matrix("| Links | EH3D-EMPTY | Yes | No | - |"), "", KNOWN)[0])

    def test_an_unknown_repository_a_wrong_answer_and_a_short_row_are_found(self) -> None:
        found = " | ".join(mc.problems(matrix("| A | EH3D-GHOST | Yes | No | - |", "| B | EH3D-ONE | Maybe | No | - |", "| C | EH3D-ONE | Yes |"), "", KNOWN))
        self.assertIn("EH3D-GHOST is not a repository", found)
        self.assertIn("'Maybe'", found)
        self.assertIn("3 cells", found)

    def test_a_repository_of_the_map_that_is_not_next_to_this_one_is_not_judged(self) -> None:
        self.assertEqual(mc.problems(matrix("| A | EH3D-ELSEWHERE | Yes | Yes | - |"), "see EH3D-ELSEWHERE", KNOWN), [])

    def test_a_repository_that_no_row_names_is_found(self) -> None:
        found = mc.problems(matrix(), "", {**KNOWN, "EH3D-FORGOTTEN": {"evidence": "none"}})
        self.assertEqual(found, ["EH3D-FORGOTTEN is in the workspace and no row of the matrix names it"])

    def test_an_empty_table_fails(self) -> None:
        self.assertEqual(mc.problems("no table here", "", KNOWN), ["the matrix has no rows"])

    def test_a_wrong_use_ends_with_64(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            mc.main(["--workspace", "a folder that does not exist"])
        self.assertEqual(raised.exception.code, 64)

    @unittest.skipUnless((mc.ROOT.parent / "EH3D-COMMON" / mc.MANIFEST).is_file(), "the repositories of the suite are not next to this one")
    def test_the_capability_matrix_follows_the_manifests(self) -> None:
        text = (mc.ROOT / "docs" / "CAPABILITY_MATRIX.md").read_text(encoding="utf-8")
        suite_map = (mc.ROOT / "docs" / "SUITE_MAP.md").read_text(encoding="utf-8")
        self.assertEqual(mc.problems(text, suite_map, mc.manifests(mc.ROOT.parent)), [])


if __name__ == "__main__":
    unittest.main()
