import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from qnt_eval import check, evaluate, main

ROOT = Path(__file__).parent


class ReplyTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(check(dict(id="a", reply="CAFÉ   ठीक", require=["cafe\u0301 ठीक"])), [])

    def test_empty(self):
        self.assertEqual(check(dict(id="x", reply="  ")), ["empty"])

    def test_limit(self):
        self.assertEqual(check(dict(id="x", reply="abc", max_chars=2)), ["max_chars"])

    def test_invalid(self):
        for option in [dict(require="x"), dict(forbid=[" "]), dict(max_chars=True), dict(typo=1)]:
            with self.subTest(option=option), self.assertRaises(ValueError):
                check(dict(id="x", reply="abc", **option))

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "line 2: duplicate"):
            evaluate(['{"id":"a","reply":"ok"}'] * 2)

    def test_input(self):
        for lines in [[], [" "], ["{"], ["null"]]:
            with self.assertRaises(ValueError):
                evaluate(lines)

    def test_comparison(self):
        before, after = str(ROOT / "examples.jsonl"), str(ROOT / "changed.jsonl")
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main([after, "--baseline", before]), 1)
        report = json.loads(out.getvalue())
        self.assertEqual(report["regressions"], ["delivery", "refund"])
        self.assertEqual(report["failed"]["delivery"], ["require[0]", "forbid[0]"])
        self.assertNotIn("Guaranteed refund", out.getvalue())
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main([before, "--baseline", after]), 0)
        self.assertEqual(json.loads(out.getvalue())["fixed"], ["delivery", "refund"])
