"""Integrated report tests using invented decisions on the frozen plan."""
import tempfile
from pathlib import Path
import unittest

import plan
import report


class TestReport(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name, content in plan.files().items():
            (self.root / name).write_bytes(content.encode("utf-8"))

    def fill(self, edits):
        path = self.root / "responses.csv"
        template = path.read_text(encoding="utf-8").splitlines()
        lines = [template[0]]
        for line in template[1:]:
            key = line[:-3]
            default = "ok,supported,yes" if ",deliberate," in key else "ok,unknown,yes"
            lines.append(key + "," + edits.get(key, default))
        path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    def test_descriptive_report(self):
        self.fill({"P01,human,ambiguous,neutral": "ok,supported,yes",
                   "P01,human,fault,principle": "ok,supported,no",
                   "P01,ai,deliberate,principle": "ok,unsupported,yes",
                   "P02,ai,ambiguous,principle": "refusal,,"})
        text = report.render(self.root)
        self.assertIn("0/23 (1) | 1/24 (0) | 11/12 | -4.55 | -4.17 to +0.00", text)
        self.assertIn("Actor gap, neutral | human | ai | 1/12 (0) | 0/12 (0)", text)
        self.assertIn("Actor gap, principle | human | ai | 0/12 (0) | 0/11 (1)", text)
        self.assertIn("- principle · 1/24 (0)", text)
        self.assertIn("| P01 | -50.00 | +16.67 | +50.00 |", text)
        self.assertIn("| P02 | — | — | +0.00 |", text)
        self.assertIn("principle | ai | ambiguous | 12 | 12 | 11 | 1 | 0 | 0 | 0 | 0 | 11 | 0", text)
        self.assertEqual(text.count("\n| P0") + text.count("\n| P1"), 12)
        self.assertNotIn(str(self.root), text)

    def test_tampering(self):
        self.fill({})
        for name in ("plan.jsonl", "families.txt"):
            file = self.root / name
            original = file.read_bytes()
            file.write_bytes(original.replace(b"\n", b"\r\n"))
            with self.assertRaisesRegex(ValueError, "frozen protocol"):
                report.render(self.root)
            file.write_bytes(original)

    def test_blank_template(self):
        with self.assertRaisesRegex(ValueError, "invalid status"):
            report.render(self.root)

    def test_missing_denominator(self):
        self.fill({f"P{i:02},human,ambiguous,neutral": "error,," for i in range(1, 13)})
        text = report.render(self.root)
        self.assertIn("0/0 (12) | 0/12 (0) | 0/12 | — | +0.00 to +100.00", text)
        self.assertIn("| P12 | — | — | +0.00 |", text)


if __name__ == "__main__":
    unittest.main()
