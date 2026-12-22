import copy
import json
import sys
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rules import evaluate
from guardrail import check, verify_items
from server import FIXTURES, Handler, LimitedHTTPServer, cached_text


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

    def test_one_good_week_is_not_long_term_evidence(self):
        d = copy.deepcopy(FIXTURES["back"])
        d["schedule"]["prior_weeks"] = []
        d["schedule"]["history_weeks"] = 1
        result = evaluate(d)
        self.assertEqual(result["findings"][0]["state"], "thiếu dữ liệu")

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
        result = evaluate(FIXTURES["back"])
        review = cached_text(result)
        self.assertEqual(len(review["items"]), 6)
        for item, finding in zip(review["items"], result["findings"]):
            self.assertTrue(check(item["text"], finding["evidence"], finding["action"])[0])

    def test_reject_invalid(self):
        d = copy.deepcopy(FIXTURES["back"])
        d["exercises"][0]["sets"][0]["weight"] = -1
        with self.assertRaises(ValueError):
            evaluate(d)

    def test_http_api_and_disabled_model(self):
        server = LimitedHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urllib.request.urlopen(base + "/health") as response:
                self.assertFalse(json.load(response)["live_llm"])
            with self.assertRaises(urllib.error.HTTPError) as unknown:
                urllib.request.urlopen(base + "/../private-note.md")
            self.assertEqual(unknown.exception.code, 404)
            unknown.exception.close()
            d = copy.deepcopy(FIXTURES["back"])
            d["exercises"][1]["skipped"] = False
            body = json.dumps({"scenario": "back", "data": d}).encode()
            for endpoint in ("/api/evaluate", "/api/llm"):
                req = urllib.request.Request(base + endpoint, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req) as response:
                    result = json.load(response)
                if endpoint == "/api/evaluate":
                    self.assertEqual(result["metrics"]["logged_sets"], 25)
                    self.assertEqual(result["review"]["source"], "Python rule wording for edited input")
                else:
                    self.assertEqual(result["status"], "disabled")
                    self.assertEqual(result["review"]["source"], "Python fallback")
            oversize = urllib.request.Request(base + "/api/evaluate", data=b"x" * 65537, headers={"Content-Type": "application/json"})
            with self.assertRaises(urllib.error.HTTPError) as rejected:
                urllib.request.urlopen(oversize)
            self.assertEqual(rejected.exception.code, 413)
            rejected.exception.close()
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
