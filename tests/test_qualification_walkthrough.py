import json
from pathlib import Path
import unittest

from benchmarks.qualification_walkthrough import CURRENT, matrix, run


class WalkthroughTests(unittest.TestCase):
    def test_outcomes_and_call_accounting(self):
        for variant, passes, promoted in (("broad", 8, False), ("priority", 7, False), ("guarded", 7, True)):
            with self.subTest(variant=variant):
                result = run(variant)
                self.assertEqual(sum(r["incumbent_passed"] for r in result["pairs"]), 5)
                self.assertEqual(sum(r["challenger_passed"] for r in result["pairs"]), passes)
                self.assertEqual(result["search_calls"], 9)
                self.assertEqual(result["holdout_calls"], 18)
                self.assertEqual(result["promoted"], promoted)
                self.assertEqual(result["chosen"] == CURRENT, not promoted)

    def test_minimum_and_search_budget(self):
        self.assertTrue(run("guarded", minimum_gain=2)["promoted"])
        self.assertFalse(run("guarded", minimum_gain=3)["promoted"])
        low = run("guarded", budget=4)
        self.assertEqual((low["search_calls"], low["holdout_calls"], low["chosen"]), (4, 0, CURRENT))

    def test_offline_snapshot_matches_all_cycles(self):
        page = Path(__file__).resolve().parents[1] / "docs" / "launch" / "index.html"
        block = page.read_text(encoding="utf-8").split('<script type="application/json" id="replay">', 1)[1]
        self.assertEqual(json.loads(block.split("</script>", 1)[0]), matrix())
