import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rules import evaluate
from guardrail import check, verify_items
from server import FIXTURES, cached_text


class DemoTests(unittest.TestCase):
    def test_back_facts_and_skip(self):
        r = evaluate(FIXTURES["back"])
        self.assertEqual((r["metrics"]["logged_sets"], r["metrics"]["feedback_sets"], r["metrics"]["volume_kg_reps"]), (21, 20, 6210))
        self.assertEqual(r["metrics"]["skipped_exercises"], ["Close-Grip Lat Pulldown"])
        self.assertEqual(len(r["findings"]), 6)

    def test_toggle_skip_changes_volume_and_selection(self):
        d = copy.deepcopy(FIXTURES["back"])
        d["exercises"][1]["skipped"] = False
        r = evaluate(d)
        self.assertEqual(r["metrics"]["logged_sets"], 25)
        self.assertGreater(r["metrics"]["volume_kg_reps"], 6210)
        self.assertEqual(r["findings"][5]["state"], "có bằng chứng")

    def test_week_and_missing(self):
        week = evaluate(FIXTURES["missed-week"])
        missing = evaluate(FIXTURES["missing"])
        self.assertEqual(week["findings"][0]["state"], "cần theo dõi")
        self.assertEqual(missing["findings"][0]["state"], "thiếu dữ liệu")
        self.assertEqual(missing["metrics"]["complete_sets"], 1)

    def test_progression_edit(self):
        d = copy.deepcopy(FIXTURES["back"])
        d["previous"]["Wide-Grip Lat Pulldown"][2]["reps"] = 18
        r = evaluate(d)
        match = next(x for x in r["metrics"]["set_comparisons"] if x["exercise"] == "Wide-Grip Lat Pulldown" and x["set"] == 3)
        self.assertEqual(match["delta"], -3)

    def test_guardrail(self):
        self.assertFalse(check("12 reps achieved", "10 reps", "keep load")[0])
        self.assertFalse(check("No pain; form good", "10 reps", "keep load")[0])
        self.assertFalse(check("avoiding very-tired sets", "no very-tired selection", "keep recording")[0])
        review = cached_text(evaluate(FIXTURES["back"]))
        self.assertEqual(review["guardrail"], "FALLBACK")
        self.assertEqual(sum(not x["pass"] for x in review["items"]), 1)

    def test_reject_invalid(self):
        d = copy.deepcopy(FIXTURES["back"])
        d["exercises"][0]["sets"][0]["weight"] = -1
        with self.assertRaises(ValueError):
            evaluate(d)


if __name__ == "__main__":
    unittest.main()
