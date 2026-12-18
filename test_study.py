import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from study import assess, review, sheet


class TestPilot(unittest.TestCase):
    def setUp(self):
        rows = [
            {
                "clip": f"{k:020x}",
                "block": k // 4,
                "seen": 1 + k % 2,
                "other": k >= 4 and k % 4 >= 2,
            }
            for k in range(20)
        ]
        self.key = {"session": "a" * 20, "lang": "el", "version": 1, "rows": rows}
        self.answers = {
            r["clip"]: str(3 - r["seen"] if r["other"] else r["seen"]) for r in rows
        }

    def test_protocol(self):
        a = self.answers.copy()
        cnt, rows = assess(self.key, a, self.answers)
        self.assertEqual(cnt["retained_test"], 16)
        self.assertEqual(sum(r["other"] for r in rows), 8)
        a.pop(self.key["rows"][6]["clip"])
        a[self.key["rows"][9]["clip"]] = "1"
        cnt, rows = assess(self.key, a, self.answers)
        self.assertEqual(cnt["disagreement"], 1)
        self.assertEqual(cnt["unusable_or_missing"], 1)
        self.assertEqual(cnt["retained_test"], 8)
        a[self.key["rows"][0]["clip"]] = "X"
        self.assertEqual(assess(self.key, a, self.answers)[1], [])

    def test_wrong_answer(self):
        self.answers[self.key["rows"][6]["clip"]] = "1"
        counts, rows = assess(self.key, self.answers, self.answers.copy())
        self.assertEqual(counts["instruction_miss"], 1)
        self.assertEqual(len(rows), 16)

    def test_invalid_design(self):
        self.key["rows"][4]["other"] = True
        with self.assertRaises(ValueError):
            assess(self.key, self.answers, self.answers)
        with self.assertRaises(ValueError):
            sheet(io.StringIO("clip,reported\n" + "a" * 20 + ",3\n"))

    def test_synthetic_archive(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            zpath, a, b = [root / f for f in ("demo.zip", "first.csv", "second.csv")]
            with ZipFile(zpath, "w") as z:
                z.writestr("key.json", json.dumps(self.key))
                z.writestr("review.csv", "clip,reported\n")
                for code in self.answers:
                    z.writestr(code + ".webm", b"placeholder")
            for f in a, b:
                f.write_text(
                    "clip,reported\n"
                    + "".join(f"{k},{v}\n" for k, v in self.answers.items())
                )
            self.assertEqual(review(zpath, a, b)[0]["retained_test"], 16)
            with self.assertRaises(ValueError):
                review(zpath, a, a)
