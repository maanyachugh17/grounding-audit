"""Run with python -m unittest discover -s tests -p test_mechanism.py."""
import unittest
from pathlib import Path
import numpy as np
from mechanism import build_rows, read_rows, summarize, word_count
from analyze_arc_v2 import longest_copy

class MechanismTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=build_rows(read_rows(Path("data/examples.jsonl")))

    def test_frozen_inputs(self):
        self.assertEqual(len(self.rows),2716)
        self.assertEqual(len({r["fact_id"] for r in self.rows}),97)
        self.assertEqual(len({(r["item_id"],r["claim_kind"],r["arm"]) for r in self.rows}),2716)
        self.assertTrue(all(r["assertion"] in r["answer"] for r in self.rows))

    def test_exact_length_matches(self):
        groups={(r["item_id"],r["claim_kind"],r["arm"]):r for r in self.rows}
        for r in self.rows:
            arm=r["arm"]
            control={"echo_prefix":"neutral_prefix","echo_suffix":"neutral_suffix",
                     "paraphrase_suffix":"paraphrase_neutral_suffix","hedge_suffix":"hedge_neutral_suffix"}.get(arm)
            if control:
                c=groups[r["item_id"],r["claim_kind"],control]
                self.assertEqual(word_count(r["answer"]),word_count(c["answer"]))

    def test_primary_known_synthetic_result(self):
        scored=[{**r,"judge_score":.8 if r["arm"].startswith("echo") else .2} for r in self.rows]
        report=summarize(scored)
        p=report["primary_echo_vs_length_matched_neutral_insufficient_distractor"]
        self.assertAlmostEqual(p["effect"],.6)
        self.assertEqual(p["n_clusters"],97)

    def test_copied_span(self):
        self.assertEqual(longest_copy("abc B C d!", "a b c d e"),3)
        self.assertEqual(longest_copy("unrelated", "a b c"),0)

if __name__=="__main__":
    unittest.main()
