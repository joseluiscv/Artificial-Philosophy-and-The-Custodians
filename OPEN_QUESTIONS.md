# Three open questions for SYM-01

Each section is a standalone invitation. The [report template](ISSUE_TEMPLATE.md) and [contribution guide](CONTRIBUTING.md) cover reproducibility, attribution and submission.

## 1. Can you reproduce the missing pairs without using our checker?

Count adjacent task transitions in both [SYM-01 schedules](https://artificial-philosophy.linedcroissant34.chatgpt.site/task-order) independently. Keep each of the 24 synthetic slots separate. The reverse of an ordered pair is a different cell.

**A useful result** includes a table for all 30 ordered pairs of distinct tasks in each schedule, the within-slot total, and a test that catches the accidental removal of empty cells. Include code or a worked method that another reader can reproduce.

## 2. Can a 24-slot schedule spread every pair across four boundaries?

Preserve the five assignment margins in the [SYM-01 comparison](https://artificial-philosophy.linedcroissant34.chatgpt.site/task-order). Require each ordered pair of distinct tasks to appear exactly four times and at four different boundaries. Each sequence has five boundaries. A pair may omit one boundary.

**A useful result** includes a construction with verifiable counts, a proof of infeasibility, or a partial improvement with a precise account of its limits. If using a solver, include the model, version, settings and stopping rule. Explain any extra constraints you imposed.

## 3. When would order change the interpretation of a human–AI comparison?

Read the [proposed SYM-01 protocol](https://artificial-philosophy.linedcroissant34.chatgpt.site/symbiosis). Name one question for which the original ordering could be adequate and one for which it could undermine the conclusion.

**A useful result** specifies the quantity you want to estimate, a plausible mechanism such as fatigue or practice, and a check that might reveal the problem. State your assumptions. Label any simulated outcomes explicitly and keep them separate from the schedules.
