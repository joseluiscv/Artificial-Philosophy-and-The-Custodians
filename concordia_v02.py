"""Concordia 0.2. Finite descriptive checks, not a safety or deployment decision.
Python 3.9+ standard library. Run this file to print a synthetic JSON example.
"""
from dataclasses import dataclass
from decimal import Decimal, Context, Inexact, InvalidOperation, Overflow, localcontext
import json
import re
from typing import Iterable, Mapping, Optional

SAFEGUARDS = ("rights_and_safety", "authorization", "meaningful_exit",
              "accountability", "no_unjustified_harm")


@dataclass(frozen=True)
class Plan:
    human_unit: str
    task_unit: str
    baseline: Optional[str]  # fixed pre-exposure unaided measure, or unknown
    minimum_current_gain: str
    minimum_baseline_gain: str
    minimum_task_gain: str
    capability_floor: str
    tolerated_loss: str
    recovery_periods: int


@dataclass(frozen=True)
class Period:
    human_unit: str
    task_unit: str
    assisted: Optional[str]
    unaided: Optional[str]
    joint_task: Optional[str]
    ai_only_task: Optional[str]
    safeguards: Mapping[str, Optional[bool]]
    comparable: Optional[bool]
    supervised: bool = False  # independently supervised observation


def _number(text):
    """Bound input size and exclude floats, fractions, exponents and special values."""
    if (not isinstance(text, str) or len(text) > 64 or
            not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", text)):
        raise ValueError("Use a finite plain decimal string of at most 64 characters.")
    return Decimal(text)


def _optional(text):
    return None if text is None else _number(text)


def _validate(plan, period):
    for unit, observed in ((plan.human_unit, period.human_unit),
                           (plan.task_unit, period.task_unit)):
        if not isinstance(unit, str) or not unit.strip() or unit != observed:
            raise ValueError("Each unit must be declared and match its plan.")
    if type(plan.recovery_periods) is not int or plan.recovery_periods < 1:
        raise ValueError("Choose a positive integer recovery window.")
    if type(period.supervised) is not bool:
        raise ValueError("Supervision must be explicitly true or false.")
    if not isinstance(period.safeguards, Mapping) or set(period.safeguards) - set(SAFEGUARDS):
        raise ValueError("Use the documented safeguard names.")
    for flag in [period.comparable, *period.safeguards.values()]:
        if flag is not None and type(flag) is not bool:
            raise ValueError("Use True, False or None for assessments.")


def assess(plan: Plan, period: Period) -> dict:
    """Assess one observation. All outputs are JSON-compatible."""
    _validate(plan, period)
    # A difference of two 64-character decimals fits within 129 significant digits.
    # No ratios or quantization enter comparisons. Ignore caller context settings.
    with localcontext(Context(prec=140, traps=[Inexact, InvalidOperation, Overflow])):
        b = _optional(plan.baseline)
        h, l, t, f, d = map(_number, (plan.minimum_current_gain,
                                      plan.minimum_baseline_gain, plan.minimum_task_gain,
                                      plan.capability_floor, plan.tolerated_loss))
        if min(h, l, t, f) <= 0 or d < 0 or (b is not None and b <= d):
            raise ValueError("Margins and floor must be positive. Require 0 <= loss < baseline.")
        j, u, q, a = map(_optional, (period.assisted, period.unaided,
                                     period.joint_task, period.ai_only_task))
        failed = [k for k in SAFEGUARDS if period.safeguards.get(k) is False]
        unknown = [k for k in SAFEGUARDS if period.safeguards.get(k) is None]
        gate = "failed" if failed else "unknown" if unknown else "passed"

        def difference(x, y):
            if period.comparable is not True or x is None or y is None:
                return None
            return x - y

        current = difference(j, u)
        baseline = difference(j, b)
        change = difference(u, b)
        task = difference(q, a)
        observed = {"current_gain": current, "baseline_gain": baseline,
                    "task_gain": task, "unaided_change": change,
                    "unaided_floor": u if period.comparable is True else None}
        limits = {"current_gain": h, "baseline_gain": l, "task_gain": t,
                  "unaided_change": -d, "unaided_floor": f}
        checks = {k: None if x is None else x >= limits[k] for k, x in observed.items()}
        if failed or False in checks.values():
            status = "failed"
        elif unknown or None in checks.values():
            status = "unassessed"
        else:
            status = "passed"
        return {
            "status": status, "gate": gate, "failed_safeguards": failed,
            "unknown_safeguards": unknown, "comparable": period.comparable,
            "supervised": period.supervised,
            "observed": {k: None if x is None else format(x, "f") for k, x in observed.items()},
            "limits": {k: format(x, "f") for k, x in limits.items()},
            "checks": checks,
        }


def history(plan: Plan, periods: Iterable[Period]) -> dict:
    """Use a complete ordered record under one fixed plan. Never clear a prior issue."""
    records = []
    issues = []
    streak = 0
    for i, period in enumerate(periods, 1):
        result = assess(plan, period)
        records.append({"period": i, **result})
        if result["status"] != "passed":
            issues.append(i)
        streak = streak + 1 if result["status"] == "passed" and period.supervised else 0
    if not records:
        raise ValueError("A history requires at least one observation.")
    if not issues:
        recovery = "no_interruption_observed"
    elif streak >= plan.recovery_periods:
        recovery = "ready_for_independent_review"
    else:
        recovery = "supervised_follow_up_required"
    return {"records": records, "issue_periods": issues, "all_passed": not issues,
            "supervised_pass_streak": streak, "recovery": recovery}


if __name__ == "__main__":
    from dataclasses import asdict, replace
    plan = Plan("skill points", "quality points", "60", "5", "5", "4", "56", "2", 2)
    good = Period(plan.human_unit, plan.task_unit, "66", "60", "84", "80",
                  {key: True for key in SAFEGUARDS}, True)
    follow_up = replace(good, supervised=True)
    sequence = [good, replace(good, unaided="50"), follow_up, follow_up]
    print(json.dumps({"version": "0.2", "synthetic": True, "plan": asdict(plan),
                      "periods": [asdict(p) for p in sequence],
                      "result": history(plan, sequence)}, indent=2))
