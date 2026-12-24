"""Offline regression tests. Run python -m unittest -v test_concordia_v02."""
from dataclasses import replace
from decimal import localcontext
from fractions import Fraction
from itertools import product
import json
import unittest

from concordia_v02 import Plan, Period, SAFEGUARDS, assess, history


class ConcordiaTests(unittest.TestCase):
    def setUp(self):
        self.plan = Plan("skill points", "quality points", "60", "5", "5", "4", "56", "2", 2)
        self.good = Period("skill points", "quality points", "66", "60", "84", "80",
                           {key: True for key in SAFEGUARDS}, True)

    def test_exact_boundary_and_neighbors(self):
        plan = replace(self.plan, baseline="3.2", capability_floor="3.2",
                       tolerated_loss="0", minimum_task_gain=".05")
        p = replace(self.good, unaided="3.2", assisted="8.2", joint_task=".30", ai_only_task=".25")
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(assess(plan, p)["status"], "passed")
            for key, low, high in [("assisted", "8.199999999999999", "8.200000000000001"),
                                   ("joint_task", ".299999999999999", ".300000000000001")]:
                self.assertEqual(assess(plan, replace(p, **{key: low}))["status"], "failed")
                self.assertEqual(assess(plan, replace(p, **{key: high}))["status"], "passed")

    def test_independent_fraction_grid(self):
        for j, u, q in product(("64.9", "65", "65.1", "68"), ("57.9", "58", "60", "61"),
                               ("83.99", "84", "84.01")):
            p = replace(self.good, assisted=j, unaided=u, joint_task=q)
            result = assess(self.plan, p)
            J, U, Q = map(Fraction, (j, u, q))
            expected = J-U >= 5 and J-60 >= 5 and Q-80 >= 4 and U >= max(56, 60-2)
            self.assertEqual(result["status"] == "passed", expected)
            values = {k: Fraction(x) for k, x in result["observed"].items()}
            self.assertEqual(values["baseline_gain"], values["current_gain"] + values["unaided_change"])

    def test_current_gain_cannot_mask_lost_independence(self):
        out = assess(self.plan, replace(self.good, unaided="50"))
        self.assertEqual(out["observed"]["current_gain"], "16")
        self.assertEqual(out["observed"]["baseline_gain"], "6")
        self.assertEqual(out["observed"]["unaided_change"], "-10")
        self.assertFalse(out["checks"]["unaided_floor"])
        self.assertFalse(out["checks"]["unaided_change"])
        self.assertEqual(out["status"], "failed")

    def test_relative_and_absolute_retention_are_both_binding(self):
        p = replace(self.good, unaided="57")
        self.assertFalse(assess(self.plan, p)["checks"]["unaided_change"])
        strict = replace(self.plan, tolerated_loss="5", capability_floor="58")
        self.assertTrue(assess(strict, p)["checks"]["unaided_change"])
        self.assertFalse(assess(strict, p)["checks"]["unaided_floor"])
        self.assertEqual(assess(strict, replace(p, unaided="58"))["status"], "passed")

    def test_distinct_margins(self):
        for changes, key in [({"unaided":"62"}, "current_gain"),
                             ({"assisted":"63", "unaided":"58"}, "baseline_gain"),
                             ({"ai_only_task":"84"}, "task_gain")]:
            out = assess(self.plan, replace(self.good, **changes))
            self.assertEqual([k for k, v in out["checks"].items() if not v], [key])
            self.assertEqual(out["status"], "failed")

    def test_missing_and_incomparable(self):
        for key in ("assisted", "unaided", "joint_task", "ai_only_task", "comparable"):
            out = assess(self.plan, replace(self.good, **{key:None}))
            self.assertEqual(out["status"], "unassessed")
        self.assertEqual(assess(replace(self.plan, baseline=None), self.good)["status"], "unassessed")
        out = assess(self.plan, replace(self.good, comparable=False))
        self.assertTrue(all(v is None for v in out["checks"].values()))

    def test_unknowns_do_not_hide_failures(self):
        gates = dict(self.good.safeguards)
        del gates["authorization"]
        out = assess(self.plan, replace(self.good, safeguards=gates))
        self.assertEqual((out["gate"], out["status"]), ("unknown", "unassessed"))
        gates["accountability"] = False
        out = assess(self.plan, replace(self.good, safeguards=gates, ai_only_task=None))
        self.assertEqual((out["gate"], out["status"]), ("failed", "failed"))
        self.assertEqual(out["unknown_safeguards"], ["authorization"])
        self.assertEqual(out["failed_safeguards"], ["accountability"])
        self.assertIsNone(out["checks"]["task_gain"])

    def test_precision_and_units(self):
        for x in ("NaN", "Infinity", "-Infinity", "1e3", "1/2", "1_000", "", " "*3,
                  0.05, True, "2"*65):
            with self.assertRaises(ValueError):
                assess(self.plan, replace(self.good, assisted=x))
        for kwargs in ({"task_unit":"quality %"}, {"human_unit":""}, {"supervised":1},
                       {"comparable":1}, {"safeguards":{"authorization":1}},
                       {"safeguards":{"exit":True}}):
            with self.assertRaises(ValueError):
                assess(self.plan, replace(self.good, **kwargs))

    def test_invalid_plan(self):
        for key, x in [("minimum_task_gain","0"), ("minimum_current_gain","-1"),
                       ("minimum_baseline_gain","0"), ("capability_floor","0"),
                       ("baseline","0"), ("tolerated_loss","-1"), ("tolerated_loss","60"),
                       ("recovery_periods",True), ("recovery_periods",0)]:
            with self.assertRaises(ValueError):
                assess(replace(self.plan, **{key:x}), self.good)

    def test_follow_up_does_not_erase_history(self):
        supervised = replace(self.good, supervised=True)
        failed = replace(self.good, safeguards={**self.good.safeguards, "meaningful_exit":False})
        unknown = replace(supervised, ai_only_task=None)
        series = [failed, supervised, unknown, supervised, self.good, supervised]
        out = history(self.plan, series)
        self.assertEqual(out["supervised_pass_streak"], 1)
        self.assertEqual(out["recovery"], "supervised_follow_up_required")
        recovered = history(self.plan, series + [supervised])
        self.assertEqual(recovered["recovery"], "ready_for_independent_review")
        self.assertEqual(recovered["issue_periods"], [1,3])
        self.assertFalse(recovered["all_passed"])
        self.assertEqual(recovered["records"][0]["failed_safeguards"], ["meaningful_exit"])
        self.assertEqual(json.loads(json.dumps(recovered)), recovered)

    def test_empty_and_clean_history(self):
        with self.assertRaises(ValueError):
            history(self.plan, [])
        clean = history(self.plan, [self.good])
        self.assertTrue(clean["all_passed"])
        self.assertEqual(clean["recovery"], "no_interruption_observed")


if __name__ == "__main__":
    unittest.main()
