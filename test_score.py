"""Regression tests for the evaluation contract. No network calls."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from score import ROOT, load, score, unseen_ids


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.reference = load(ROOT / "baseline-result.json")
        self.p = self.reference["predictions"].copy()
        self.tickets = load(ROOT / "tickets.json")
        self.fixes = load(ROOT / "fixes.json")
        self.keys = load(ROOT / "answer-key.json")

    def test_baseline_replays(self):
        raw = subprocess.check_output([sys.executable, str(ROOT / "baseline.py")])
        self.assertEqual(json.loads(raw), self.reference)
        self.assertEqual(score(self.p), self.reference["score"])

    def test_all_correct(self):
        self.assertEqual(score({i: self.keys[i] for i in self.p}),
                         dict(repeats=24, repeats_correct=24, escalations=6,
                              escalations_correct=6, wrong_fix=0))

    def test_defer_everything(self):
        self.assertEqual(score(dict.fromkeys(self.p, "ESCALATE")),
                         dict(repeats=24, repeats_correct=0, escalations=6,
                              escalations_correct=6, wrong_fix=0))

    def test_wrong_everywhere(self):
        bad = {i: next(k for k in self.fixes if k != self.keys[i]) for i in self.p}
        self.assertEqual(score(bad)["wrong_fix"], 30)

    def test_invalid_decisions(self):
        for malformed in ("NOT_A_FIX", {}, [], None, 2, True, "escalate"):
            self.p["T07"] = malformed
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                score(self.p)

    def test_unexpected_or_missing(self):
        for p in ([], None, {**self.p,"T01":"OFFSET"}, {**self.p,"T99":"TRACK"},
                  {i:v for i,v in self.p.items() if i != "T10"}):
            with self.assertRaises(ValueError):
                score(p)

    def test_duplicate_key_rejected_at_cli(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "entries.json"
            for inserted in ('"T07":"OFFSET",', '"T07":"DRIFT",', r'"\u005407":"DRIFT",'):
                path.write_text("{" + inserted + json.dumps(self.p)[1:], encoding="utf-8")
                run = subprocess.run([sys.executable, str(ROOT / "score.py"), str(path)],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 2)
                self.assertIn("Duplicate JSON key 'T07'", run.stderr)
                self.assertNotIn("Traceback", run.stderr)
                self.assertEqual(run.stdout, "")

    def test_utf8_bom(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "entries.json"
            path.write_text(json.dumps(self.p), encoding="utf-8-sig")
            self.assertEqual(score(load(path)), self.reference["score"])

    def test_invalid_fixture_ids(self):
        with self.assertRaises(ValueError):
            unseen_ids(self.tickets + [self.tickets[-1]], self.fixes, self.keys)
        for keys in ({}, {**self.keys, "T07":"x"}, {**self.keys,"T99":"TRACK"}):
            with self.assertRaises(ValueError):
                unseen_ids(self.tickets, self.fixes, keys)

    def test_specialist_mismatch(self):
        self.tickets[0]["specialist_resolution"]["instruction"] = "Other advice"
        with self.assertRaises(ValueError):
            unseen_ids(self.tickets, self.fixes, self.keys)


if __name__ == "__main__":
    unittest.main()
