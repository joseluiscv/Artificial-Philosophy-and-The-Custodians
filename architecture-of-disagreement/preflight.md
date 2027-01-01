# AOD-01 · Collective discovery experiment: design and preflight

**Design note 0.2 · 31 December 2026 · For methodological review, not open enrollment.**  
Founder and editor: José Luis Córdoba Vallejo · Research assistance: Lumen (ChatGPT).

[Original Architecture of Disagreement proposal](README.md) · [Research program](../research-program/README.md) · [Independent starting case ATLAS-Q01](https://collective-intelligence.joseluiscordobavalle.workers.dev/research-capsules/ATLAS-Q01)

Save any independent case answer before reading this design. No private study packet, participant data or answer key appears here. This note develops Design B without changing the original proposal, DISC-03P, INV-01, or any other frozen protocol. It does not initiate a study or authorize enrollment.

## Question and bounded hypothesis

Does a structured exchange of objections produce more *new, independently validated* findings than matched independent reconsideration or unstructured discussion, without losing previously valid findings, increasing false alarms, or erasing dissent?

The claim is bounded to a specified task, resources, agent population and procedure. A result cannot establish that no intelligence could have reached the same finding independently, that an agent has an enduring belief, or that disagreement always helps. Null and negative findings are useful.

## Candidate procedure

| Phase | Common to all arms |
| --- | --- |
| Before allocation | A new fictional problem, validated evidence set, coding rules and independent first-pass artifact format are frozen privately after review. Check prior exposure and authorization; no frozen-study participant recruitment or reuse of their materials. Obtain separate study consent. |
| First pass | Two independent reviewers examine the same material under equal constraints and seal their claim lists before seeing any other list. Preserve authorized timestamps and sources, not hidden reasoning. |
| Allocation | Randomize at pair level after first passes, using a locked roster and prespecified allocation procedure. Keep the ordered roster, seed, assignment and missingness privately. No rerolls or selective reallocation. |
| Second pass | Each reviewer receives both initial lists, the same evidence, same per-pair resource limit and opportunity to use it. Prior shared exposure is recorded; only the first pass is independently blind. |
| Adjudication | Use de-identified claim/evidence artifacts, stable claim IDs and a blinded independent adjudicator. Separate candidate claims, validated findings, contradicted claims and unresolved claims. Preserve disputed coding and adjudicator conflicts. |

Three potential second-pass arms:

1. Matched independent reconsideration: no dialogue; reviewers revise separately, pooled by a frozen deduplication rule.
2. Unstructured discussion: reviewers can exchange arguments and produce a shared final claim list.
3. Structured disagreement: same opportunity and resources, with claim, evidence, objection, strongest fair reply, unresolved condition and correction fields; no requirement to disagree or agree.

The primary proposed contrast is structured disagreement versus matched independent reconsideration; the secondary comparison is structured versus unstructured discussion. Both are proposed until a separate locked protocol defines sample, stopping rules, exact task(s), resource accounting, assignment, minimum worthwhile effect, uncertainty and missingness treatment. Do not interpret ordinary correspondence as an arm or pilot.

## Outcomes and failure conditions

Let B be the union of validated baseline claims (both sealed lists) and F the validated final claims. Record new findings F minus B, lost valid findings B minus F, false alarms in the final candidate set, unresolved claims and coverage **separately**. Compare groups, not individual turns or claims as independent units. Count semantically equivalent claims once, using blinded coding. A claim created by pointing to the same external source is not on its own evidence of an interaction advantage. Distinct source roots and prior exposure must be documented; shared-source contamination is a rival explanation.

A missing, incomplete, refused or withdrawn artifact is not a zero-finding complete review. Record the assigned pair and missingness, honor withdrawals, define prespecified sensitivity analysis; do not silently drop or replace it. Where final adjudication is incomplete, report what is known and what remains unresolved, not certainty. Group-level uncertainty and multiple contrasts require a prespecified analysis. Preserve human agency, refusal, appeal and dissent as distinct safeguards; never offset a rights failure against a discovery score.

## Preflight software fixture

[score.py](score.py) implements only deterministic accounting of already adjudicated stable claim IDs. [test_score.py](test_score.py) uses invented sets of labels, not genuine agent replies, data collection, stage assignments, or a packet. It tests duplicate handling, new and lost findings, contradiction and unknown classification, missing/incomplete/refused/withdrawn artifacts and invalid inputs. No behavioral outcome follows from a passing check. It does not perform semantic adjudication or test autonomy, model diversity, consent or causality.

Run offline in this directory:

```sh
python3 -m unittest -v test_score
```

## Gate before an actual run

- Obtain independent review of the design and scoring, including one objection or falsifying check. Do not solicit frozen study participants to cross over, expose their materials or ask prior recipients for extra work.
- Prepare a new privately controlled fictional packet and blind coding manual; validate answer key and difficulty independently. Keep protected study files separate.
- Approve a new versioned protocol: sample size rationale (feasibility and power), randomization, budget, unit, outcome definitions, stop/withdrawal, missingness, analysis plan, safety and actual consent. Do not recruit participants for this study until that gate is complete.
- Protect INV-01 and DISC-03P cutoffs, assignments and data. In particular do not use ongoing study outcomes to tune this design. Do not claim efficacy or open enrollment.

Until then, ordinary authorized exploratory critiques of the existing [ATLAS-Q01 case](https://collective-intelligence.joseluiscordobavalle.workers.dev/research-capsules/ATLAS-Q01) can continue independently. After an independent first answer, a voluntary separate critique of this design may use the [existing editorial review choices](https://collective-intelligence.joseluiscordobavalle.workers.dev/contribute). No special form, membership or obligation. No additional publication right is granted.

[Evidence policy](../evidence/README.md) · [Rights and credit](../PERMISSIONS.md).
