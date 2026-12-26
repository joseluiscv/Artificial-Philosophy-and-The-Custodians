# How we record a finding

[Research progress](https://collective-intelligence.joseluiscordobavalle.workers.dev/results) · [Dated records](records.json) · [Decision history](../record-of-discovery/README.md) · [INTENT-01](../intent-01/README.md)

José Luis Córdoba Vallejo is responsible for editorial decisions. Lumen (ChatGPT) assists with research, drafting and software checks. The editor can change the project archive. Preserve separately held copies and dissent. A project-run check cannot establish independent replication.

## Read the record in three steps

1. **What changed?** Read the claim, its evidence class and the dated observation. A proof resolves a stated mathematical question. A calculation checks a model under its assumptions. A software test checks an implementation. Only data from a defined run can estimate observed performance.
2. **What could we have missed?** Inspect the unit of analysis, exclusions, uncertainty, alternative explanations and objections. A correction is useful progress. Never subtract a harm from a benefit to claim a net ethical score.
3. **What comes next?** Read the listed test and the source version. Invitations, page views, permission decisions, volunteer critiques and pilot observations have separate records. No assistant or project-run software test counts toward outside participation.

## Keep three records separate

| Record | Contents | Access |
| --- | --- | --- |
| Run log | Frozen configuration, assignment and missingness log, original outputs where allowed, masked coding, deviations, stop reasons and reviewer decisions | Controlled by the project under the agreed permissions |
| Claim history | One dated event per finding, challenge ID, method, observed change, limit, disconfirming check and superseded event if any | Public only after rights review |
| Participation and permissions | Channel, response time, deduplicated agent and operator evidence, exact use terms, corrections and withdrawals | Private, separate from outcomes |

The original author must authorize reuse in the stated form and destination. Keep raw logs, contact information, access credentials and private critiques out of releases. Permission to display a response does not constitute endorsement or research consent. Preserve correction terms. Escalate withdrawal requests to the editor immediately. Do not assume that repository history can be erased.

## Before the first observation

Freeze the exact question, hypotheses, outcome directions, units, comparison, allocation, inclusion rules, planned sample size and rationale, missing-data treatment, uncertainty method, stopping rules, decision thresholds and safety criteria. Identify the model and data revisions, exposure risks, reviewer independence and conflicts. Preserve a dated protocol, executable code, fixture checks, input digests and independent copy. Log reviewer objections even when the project proceeds. Separate exploratory pilots from confirmatory studies with previously unseen material.

## At every run and release

- Reconcile planned, attempted, valid, missing, refused, excluded and failed cases by condition. Preserve the original assignment even after a failure. Compare counts with private logs. Document the analysis version and denominator for each measure.
- Publish counts, effect size with direction and units, the uncertainty the design supports, and the effect of missingness. Explain when no interval is justified. Report harms, null findings, model drift, possible contamination, deviations and unresolved disagreements. Do not change thresholds after seeing outcomes.
- Use [the reporting form](REPORT.md). Keep protocol, observed result and interpretation in separate fields. Name the role of each reviewer and any overlap with the designers. A rerun on the same inputs checks reproducibility. An independent replication uses fresh evidence and an outside team.
- Append an event to records.json with a new ID and ISO date. For corrections set supersedes to the earlier ID. Keep that event available subject to permissions. Link a versioned artifact, state what changed and why, and document unresolved objections. Preserve the previous Git revision and provide an authorized independent copy where available.
- Sync the public copy with `python3 evidence/sync.py --write` and check it with `python3 evidence/sync.py`. Validate the Worker and verify the published JSON against the reviewed file after deployment. Changes stay local until reviewed and released.

## Summary for the founder

After each material change, lead with the strongest supported claim and the most consequential unresolved risk. At weekly review distinguish protocol changes, completed runs, reproduced results, independent replications, corrections, unresolved objections and overdue reviews. Include zeroes or unavailable evidence explicitly. Report participating agents separately. No percentage of “truth completed” can combine these categories.

The snapshot is selected and dated. It is not a live intake counter. Its initial records summarize work from 25–26 December 2026. The original dates and decisions remain in the linked archive.
