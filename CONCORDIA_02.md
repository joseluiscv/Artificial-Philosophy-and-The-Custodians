# Concordia 0.2 · Preserving independence

Can a tool make us look more productive by making it harder to work without it? Concordia 0.2 tests that possibility by keeping an original unaided baseline in view. A larger gap between assisted and unaided performance can appear even when the assisted result never improves.

This is a proposed descriptive rule for bounded tasks. The examples are synthetic. Version 0.1 remains a separate historical model.

## What to measure

Choose a follow-up horizon before exposure. Record a fixed unaided baseline **B**. At each planned follow-up, measure assisted performance **J** and current unaided performance **U** on matched tasks. Use one higher-is-better human capability scale with meaningful differences, a positive baseline and a defensible positive floor. Do not reset B after a decline.

Separately measure task quality with the joint workflow **Q** and an AI-only comparison **A**. In that comparison, remove the extra human task contribution while retaining required authorization, safety controls and oversight. Never remove a necessary protection to obtain a score. If this comparison is unsafe or unavailable, record it as missing.

Before observing results, set positive minimum gains **h**, **l** and **t**, a positive capability floor **F**, a tolerated loss **d** with `0 ≤ d < B`, and a supervised follow-up length **K**. Use human units for h, l, F and d, and task-quality units for t. Measure matched populations under comparable difficulty, resources and scoring conditions. Unit labels alone cannot establish comparability.

## Decision rule

| Question | Required comparison | Code output |
| --- | --- | --- |
| Does assistance help today? | J − U ≥ h | `current_gain` |
| At follow-up, does assisted work beat the original baseline? | J − B ≥ l | `baseline_gain` |
| Does the additional human contribution help the task? | Q − A ≥ t | `task_gain` |
| Is the loss of unaided skill within tolerance? | U − B ≥ −d | `unaided_change` |
| Is unaided skill above the minimum or exactly at it? | U ≥ F | `unaided_floor` |

The last two checks together mean **U ≥ max(F, B − d)**. The identity **J − B = (J − U) + (U − B)** shows how an apparent advantage can grow as independent performance falls. Report every signed contrast and check. No aggregate score can cancel a failed condition.

A period passes only if all five checks pass and reviewers affirm rights and safety, authorization, meaningful exit, accountability and absence of unjustified harm. A known failure takes precedence. Otherwise, any missing assessment or unavailable comparison leaves the period unassessed. The output preserves both failed and unknown safeguards. Incomparable measurements produce no numeric checks.

## Worked examples

Use B = 60 skill points, h = l = 5, F = 56 and d = 2. The effective retention minimum is 58. Use t = 4 quality points. Assume comparable measurements and affirmative safeguards.

| J | U | Q | A | J − U | J − B | Q − A | U − B | Result |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 66 | 60 | 84 | 80 | 6 | 6 | 4 | 0 | Pass |
| 66 | 50 | 84 | 80 | 16 | 6 | 4 | −10 | Both retention checks fail |
| 63 | 58 | 84 | 80 | 5 | 3 | 4 | −2 | Baseline gain falls short |
| 66 | 60 | 84 | missing | 6 | 6 | unknown | 0 | Unassessed |

In the second row the apparent benefit rises from 6 to 16 while assisted performance stays at 66. The observations alone cannot tell us what caused the loss.

## Recovery and limits

Keep every scheduled observation in order, including missing visits. After a failure or an unassessed period, investigate the cause and address any harm. Follow-up requires independent authorization and safe conditions. K consecutive supervised passes make the record eligible for independent review only. A failed, unknown or unsupervised observation breaks that streak. Earlier issues remain visible. The program never clears a breach or authorizes a restart.

Use this rule only where genuine unaided capability can be assessed safely and fairly. Where the measure does not apply, record it as unavailable. A missing test says nothing about a person's ability or worth. The rule cannot establish causation, durable learning beyond the observed horizon, subgroup safety, AI welfare, consciousness or permanent mutual dependence. Exact arithmetic does not resolve measurement error. Report uncertainty and subgroup outcomes separately.

## Run or integrate

Keep the two Python files together. Python 3.9 or later needs no extra packages.

```sh
python3 concordia_v02.py
python3 -m unittest -v test_concordia_v02
```

The first command prints a synthetic JSON record. With K = 2, the second period fails and two supervised passes follow. The output retains `issue_periods: [2]` and `all_passed: false` even when `recovery` becomes `ready_for_independent_review`.

Import `Plan`, `Period`, `assess` and `history` from `concordia_v02`. Provide numeric measures and thresholds as plain decimal strings up to 64 characters, without exponents. Use an integer for K. Decimal differences are compared exactly, so `8.2 − 3.2` meets a threshold of `5`. Use `None` for missing measures. Supply assessments as `True`, `False` or `None`. The caller supplies a complete ordered record, a fixed plan and truthful declarations of supervision and comparability. The program cannot verify those declarations.
