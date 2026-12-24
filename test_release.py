"""Local checks for the SYM-01 v1.0 release. No network or external dependencies."""
import csv
import hashlib
import itertools
import json
import unittest
from collections import Counter
from pathlib import Path

from check_order import check


ROOT = Path(__file__).resolve().parent
SCHEDULES = [
    ROOT / "symbiosis-mock-allocation-v0.1.csv",
    ROOT / "symbiosis-alternative-v1.csv",
]
TASKS = [f"T{i:02}" for i in range(1, 7)]


def assignments(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class ReleaseTests(unittest.TestCase):
    def test_original_package_files(self):
        records = (ROOT / "SOURCE_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(records), 8)
        for record in records:
            digest, name = record.split()
            path = ROOT / ("SOURCE_" + name if name in ("README.md", "CONTRIBUTING.md") else name)
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)

    def test_every_expected_field(self):
        snapshot = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
        self.assertEqual([check(path) for path in SCHEDULES], snapshot)

    def test_complete_pair_table_including_zeros(self):
        for index, path in enumerate(SCHEDULES):
            with self.subTest(file=path.name):
                # Start with every legal cell, including pairs that never appear.
                cells = {pair: [] for pair in itertools.permutations(TASKS, 2)}
                rows = sorted(assignments(path), key=lambda r: (r["mock_slot"], int(r["position"])))
                for _, group in itertools.groupby(rows, key=lambda r: r["mock_slot"]):
                    slot = list(group)
                    self.assertEqual([int(r["position"]) for r in slot], list(range(1, 7)))
                    for left, right in zip(slot, slot[1:]):
                        cells[left["task"], right["task"]].append(int(left["position"]))
                self.assertEqual(len(cells), 30)
                self.assertEqual(sum(map(len, cells.values())), 120)
                if index == 0:
                    self.assertEqual(Counter(map(len, cells.values())), {0: 24, 20: 6})
                    self.assertEqual(cells["T02", "T01"], [])
                else:
                    self.assertEqual(Counter(map(len, cells.values())), {4: 30})
                    self.assertTrue(all(len(set(values)) == 1 for values in cells.values()))
                    self.assertEqual(cells["T01", "T02"], [1, 1, 1, 1])

    def test_documented_construction(self):
        patterns = ["021012", "021201", "102120", "210120"]
        order = [1, 2, 6, 3, 5, 4]
        reconstructed = []
        for offset in range(6):
            for index, pattern in enumerate(patterns):
                for position, (task, arm) in enumerate(zip(order, pattern), 1):
                    reconstructed.append({
                        "mock_slot": f"S{offset * 4 + index + 1:02}",
                        "position": str(position),
                        "task": TASKS[(task - 1 + offset) % 6],
                        "arm": "ABC"[(int(arm) + offset) % 3],
                    })
        self.assertEqual(reconstructed, assignments(SCHEDULES[1]))


if __name__ == "__main__":
    unittest.main()
