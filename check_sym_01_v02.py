#!/usr/bin/env python3
"""Audit only the synthetic SYM-01 v0.2 design. Python 3.9+, standard library."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import unittest

FIXTURE = Path(__file__).with_name("sym_01_v02.csv")
COLUMNS = "mock_slot pair group pre_form day7_form first_test position task benchmark_id".split()
TASKS = [f"T{i:02d}" for i in range(1, 7)]
POSITIONS = list("123456")
SLOTS = [f"S{i:02d}" for i in range(1, 25)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_fixture(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == COLUMNS, "Unexpected schema")
        return list(reader)


def audit(rows):
    require(len(rows) == 144, "Expected 144 practice rows")
    by_slot = defaultdict(dict)
    meta = {}
    for row in rows:
        require(set(row) == set(COLUMNS) and all(row.values()), "Missing or extra fields")
        slot, pair, group, pre, post, first, pos, task, ref = (row[k] for k in COLUMNS)
        require(slot in SLOTS and pos in POSITIONS and task in TASKS, "Invalid slot, position or task")
        require(group in ("U", "J") and first in ("R", "T"), "Invalid group or test order")
        require((pre, post) in (("X", "Y"), ("Y", "X")), "Forms must switch")
        require(ref == "A-" + task, "Benchmark reference must match practice task")
        require(pos not in by_slot[slot], "Repeated position")
        by_slot[slot][pos] = task
        info = (pair, group, pre, post, first)
        require(meta.setdefault(slot, info) == info, "Within-slot metadata changed")

    pairs = defaultdict(list)
    coverage = defaultdict(Counter)
    pos_tasks = Counter()
    visits = Counter()
    for i, slot in enumerate(SLOTS):
        require(set(by_slot[slot]) == set(POSITIONS), "Incomplete slot")
        pair, group, pre, post, first = meta[slot]
        seq = [by_slot[slot][p] for p in POSITIONS]
        # v1 alternative uses six cyclic label offsets, four slots per offset.
        expected = [TASKS[(x - 1 + i // 4) % 6] for x in (1, 2, 6, 3, 5, 4)]
        require(seq == expected, "Order differs from v1 alternative")
        require(pair == f"P{i // 2 + 1:02d}", "Unexpected pair membership")
        pairs[pair].append((group, pre, post, first))
        visits[group, pre, first] += 1
        for pos, task in enumerate(seq, 1):
            pos_tasks[group, pos, task] += 1
        for boundary, transition in enumerate(zip(seq, seq[1:]), 1):
            coverage[transition][boundary] += 1

    for assignments in pairs.values():
        require(sorted(a[0] for a in assignments) == ["J", "U"], "Need one U and one J per pair")
        require(len({a[1:] for a in assignments}) == 1, "Unmatched assessment forms or order")
    for group, form, first in product("UJ", "XY", "RT"):
        require(visits[group, form, first] == 3, "Unbalanced forms or test order")
    for group, pos, task in product("UJ", range(1, 7), TASKS):
        require(pos_tasks[group, pos, task] == 2, "Unbalanced task position within group")
    for transition in permutations(TASKS, 2):
        counts = coverage[transition]
        require(sum(counts.values()) == 4 and len(counts) == 1, "Unexpected transition pattern")
    return {
        "scope": "synthetic practice design only",
        "slots_per_group": dict(Counter(a[1] for a in meta.values())),
        "matched_pairs": len(pairs),
        "practice_rows": len(rows),
        "distinct_benchmark_references": len({r["benchmark_id"] for r in rows}),
        "within_slot_transitions": sum(sum(c.values()) for c in coverage.values()),
        "ordered_pairs": len(coverage),
        "occurrences_per_ordered_pair": sorted({sum(c.values()) for c in coverage.values()}),
        "boundaries_per_ordered_pair": sorted({len(c) for c in coverage.values()}),
    }


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.rows = read_fixture(FIXTURE)

    def test_design_and_row_order(self):
        report = audit(self.rows[::-1])
        self.assertEqual(report["matched_pairs"], 12)
        self.assertEqual(report["within_slot_transitions"], 120)
        self.assertEqual(report["slots_per_group"], {"U": 12, "J": 12})
        self.assertEqual(report["ordered_pairs"], 30)
        self.assertEqual(report["distinct_benchmark_references"], 6)

    def test_reject_crossover(self):
        self.rows[0]["group"] = "J"
        with self.assertRaisesRegex(ValueError, "Within-slot"):
            audit(self.rows)

    def test_reject_unmatched_arms(self):
        for row in self.rows[:6]:
            row["group"] = "J"
        with self.assertRaisesRegex(ValueError, "one U and one J"):
            audit(self.rows)

    def test_reject_reused_form(self):
        self.rows[0]["day7_form"] = self.rows[0]["pre_form"]
        with self.assertRaisesRegex(ValueError, "Forms must switch"):
            audit(self.rows)

    def test_reject_wrong_reference(self):
        self.rows[0]["benchmark_id"] = "A-T06"
        with self.assertRaisesRegex(ValueError, "Benchmark"):
            audit(self.rows)

    def test_reject_duplicate_position(self):
        self.rows[0]["position"] = self.rows[1]["position"]
        with self.assertRaisesRegex(ValueError, "Repeated position"):
            audit(self.rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="Run bundled tests")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=[__file__], verbosity=2)
    else:
        print(json.dumps(audit(read_fixture(FIXTURE)), indent=2))
