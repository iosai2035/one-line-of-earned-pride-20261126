"""Tests for the One Line of Earned Pride entry writer.

Run with:  python3 -m unittest discover -s tests -v
(or simply: python3 tests/test_main.py)
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main as entry


class TestCandidates(unittest.TestCase):
    def test_pool_has_at_least_seven_distinct_lines(self):
        self.assertGreaterEqual(len(entry.CANDIDATES), 7)
        texts = [c.text for c in entry.CANDIDATES]
        self.assertEqual(len(texts), len(set(texts)))

    def test_every_candidate_passes_the_gate(self):
        for candidate in entry.CANDIDATES:
            with self.subTest(subject=candidate.subject):
                self.assertTrue(entry.validate_gate(candidate.text))
                self.assertLessEqual(len(candidate.text), 240)
                self.assertGreaterEqual(len(candidate.text.strip()), 1)
                self.assertNotIn("\n", candidate.text)

    def test_every_candidate_has_a_rationale(self):
        for candidate in entry.CANDIDATES:
            with self.subTest(subject=candidate.subject):
                self.assertTrue(candidate.rationale.strip())
                self.assertGreater(len(candidate.rationale), 20)

    def test_winner_line_is_short_and_single_line(self):
        winner = entry.pick_winner(entry.CANDIDATES)
        self.assertLessEqual(len(winner.text), 240)
        self.assertEqual(winner.text, winner.text.strip())


class TestScoring(unittest.TestCase):
    def test_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(entry.WEIGHTS.values()), 1.0)

    def test_totals_are_correct(self):
        for candidate in entry.CANDIDATES:
            expected = round(
                sum(candidate.scores[k] * entry.WEIGHTS[k]
                    for k in entry.WEIGHTS), 2)
            self.assertEqual(candidate.total(), expected)

    def test_scores_in_range(self):
        for candidate in entry.CANDIDATES:
            for key, value in candidate.scores.items():
                self.assertIn(key, entry.WEIGHTS)
                self.assertGreaterEqual(value, 0)
                self.assertLessEqual(value, 10)

    def test_winner_is_the_highest_total(self):
        winner = entry.pick_winner(entry.CANDIDATES)
        best = max(c.total() for c in entry.CANDIDATES)
        self.assertEqual(winner.total(), best)
        self.assertEqual(winner.subject, "The dovetail")


class TestDeterminismAndOutput(unittest.TestCase):
    def test_two_runs_produce_identical_bytes(self):
        tmp = Path(__file__).resolve().parent
        first = tmp / "run1.txt"
        second = tmp / "run2.txt"
        try:
            self.assertEqual(entry.main([str(first)]), 0)
            self.assertEqual(entry.main([str(second)]), 0)
            self.assertEqual(first.read_bytes(), second.read_bytes())
        finally:
            first.unlink(missing_ok=True)
            second.unlink(missing_ok=True)

    def test_file_holds_exactly_winner_plus_newline(self):
        tmp = Path(__file__).resolve().parent / "run3.txt"
        try:
            entry.main([str(tmp)])
            winner = entry.pick_winner(entry.CANDIDATES)
            self.assertEqual(
                tmp.read_text(encoding="utf-8"), winner.text + "\n")
            self.assertEqual(tmp.read_bytes()[-1:], b"\n")
        finally:
            tmp.unlink(missing_ok=True)

    def test_gate_rejects_blank_and_overlong(self):
        self.assertFalse(entry.validate_gate("   "))
        self.assertFalse(entry.validate_gate(""))
        self.assertFalse(entry.validate_gate("x" * 241))
        self.assertFalse(entry.validate_gate("one\ntwo"))


if __name__ == "__main__":
    unittest.main()
