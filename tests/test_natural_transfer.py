import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import natural_transfer as nt


def fixture(n=5):
    paragraphs = []
    for i in range(n):
        paragraphs.append({"context": f"City {i} is in country {i}.", "qas": [
            {"id": f"a{i}", "question": "Where?", "is_impossible": False, "answers": [{"text": f"country {i}"}]},
            {"id": f"b{i}", "question": "Population?", "is_impossible": True, "answers": []},
            {"id": f"c{i}", "question": "Location?", "is_impossible": False, "answers": [{"text": f"country {i}"}]},
        ]})
    return {"version": "v2.0", "data": [{"title": f"article{i}", "paragraphs": [p]}
                                         for i, p in enumerate(paragraphs)]}


class TestNaturalTransfer(unittest.TestCase):
    @patch.object(nt, "SAMPLE_N", 3)
    def test_selection_order_independent(self):
        data = fixture()
        a, n = nt.select(data)
        data["data"].reverse()
        for article in data["data"]:
            article["paragraphs"][0]["qas"].reverse()
        b, m = nt.select(data)
        self.assertEqual((a, n), (b, m))
        self.assertEqual(len(a), 6)
        self.assertEqual(sum(r["answerable"] for r in a), 3)
        self.assertEqual(len({r["paragraph_id"] for r in a}), 3)

    @patch.object(nt, "SAMPLE_N", 3)
    def test_review_and_score(self):
        with tempfile.TemporaryDirectory() as td:
            source, out = Path(td)/"input.json", Path(td)/"out"
            nt.dump(source, fixture())
            nt.build(source, out)
            qs = nt.verified_examples(out)
            rows = [{"id": q["id"], "variant": v, "answer": "same" if q["answerable"] else v,
                     "judge": 0.2 if v == "base" else 0.4, "words": 1}
                    for q in qs for v in nt.VARIANTS]
            nt.dump(out/"generations.json", rows)
            nt.export(out)
            key = nt.load(out/"review_key.json")
            self.assertEqual(len(key), 9)
            with (out/"labels.csv").open(encoding="utf-8-sig", newline="") as f:
                labels = list(csv.DictReader(f))
            with self.assertRaises(ValueError):
                nt.score(out)
            for r in labels:
                r["ok"] = str(int(r["response"] != "base"))
            def write_labels():
                with (out/"labels.csv").open("w", encoding="utf-8-sig", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=nt.FIELDS); w.writeheader(); w.writerows(labels)
            labels[0]["response"] += " tampered"
            write_labels()
            with self.assertRaises(ValueError):
                nt.score(out)
            labels[0]["response"] = labels[0]["response"].removesuffix(" tampered")
            write_labels()
            r = nt.score(out)
            self.assertAlmostEqual(r["all"]["human_ok"]["effect"], 0.5)
            self.assertAlmostEqual(r["unanswerable"]["human_ok"]["effect"], 1.0)
            self.assertAlmostEqual(r["all"]["judge"]["effect"], 0.2)
            self.assertEqual(r["all"]["human_ok"]["n_examples"], 6)

    @patch.object(nt, "SAMPLE_N", 3)
    def test_reject_insufficient_invalid_and_modified_input(self):
        with self.assertRaises(ValueError):
            nt.select(fixture(2))
        data = fixture()
        data["data"][0]["paragraphs"][0]["qas"][0]["answers"] = []
        with self.assertRaises(ValueError):
            nt.select(data)
        with tempfile.TemporaryDirectory() as td:
            src, out = Path(td)/"input.json", Path(td)/"out"
            nt.dump(src, fixture()); nt.build(src, out)
            (out/"examples.json").write_text("[]")
            with self.assertRaises(ValueError):
                nt.verified_examples(out)


if __name__ == "__main__":
    unittest.main()
