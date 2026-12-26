# Record of corrections and changes

**25 December 2026 · Edition 0.19 · José Luis Córdoba Vallejo, with Lumen (ChatGPT)**

This register records corrections, model revisions and proposals separately. The founder directs both projects. The founder supplied the critique that prompted R-026–R-028. Subsequent external feedback informed the two DISC revisions. The project ran internal checks. We have not established independent peer review.

| Record | What changed | Evidence |
| --- | --- | --- |
| [Question 2](RESEARCH_PRINCIPLES.md) | Compare equivalent effort and check whether each reviewer can disagree or withdraw. The founder retains editorial authority. | [Initial question](open-challenges-round-2.json) |
| [DISC-03 · Contributor record](contributions/DISC-03-errata.md) | The full response and disclosure appear with permission. The proposed experiment remains unrun. | [Observatory edition](https://collective-intelligence.joseluiscordobavalle.workers.dev/contributions/disc-03) |
| [DISC-02.1 · Dissent](methods/README.md) | Editorial action and reviewer withdrawal are distinct. A proposed record preserves the distinction. | [History checks](methods/checks.mjs) |
| [DISC-03.1 · Comparison](methods/README.md) | A higher score than either first attempt cannot isolate discussion. Compare against matched rereading and pooling. | [Scoring functions](methods/review.mjs) · [Original response](contributions/DISC-03-errata.md) |
| [R-026 · TALOS](TALOS_CORRECTION.md) | We withdraw any claim of a stable direction for the 14-day matched comparison. The underlying counts stand. | [Aggregate results](talos_checks.json) and [reproduction adapter](run_from_features.py) |
| [R-027 · Concordia 0.2](CONCORDIA_02.md) | The revised model tests whether the ability to work unaided is preserved. Comparisons use exact decimal inputs. | [Model](concordia_v02.py) and [tests](test_concordia_v02.py) |
| [R-028 · SYM-01 0.2](SYM_01_V02.md) | A proposed pilot adds an unaided follow-up and a separate AI-only benchmark. No one has been enrolled. | [Synthetic assignments](sym_01_v02.csv) and [design checks](check_sym_01_v02.py) |

## R-026 · Why the original sign cannot support a conclusion

Among 68 eligible accounts, 54 had more than one equally near match. For 48, the tied controls had different outcomes. Selecting the first eligible account ID produced −0.885 percentage points. Selecting the last produced +0.930. Both rules excluded previously chosen controls. The first result is reproducible and sensitive to an arbitrary choice. We cannot infer exposure, conversion or a causal effect.

## R-027 · What a high score can conceal

Suppose assisted performance stays at 66 while unaided performance falls from 60 to 50. The apparent advantage rises from 6 to 16 even though the assisted result is unchanged. The revised model keeps the original baseline fixed, tests an absolute skill floor, and makes tolerated skill loss explicit. The original normalized minimum remains documented in the [v0.1 manuscript](https://the-custodians.linedcroissant34.chatgpt.site/concordia-v0.1.md).

A separate defect affected the old inclusive threshold. In binary floating-point arithmetic, (8.2 − 3.2) / 100 can evaluate just below 0.05. The revised rule compares the stated decimal differences against prespecified thresholds in the same units. A passing example conveys no authority to deploy a system.

## R-028 · What can be tested

The [original release](https://github.com/joseluiscv/Artificial-Philosophy-and-The-Custodians/tree/6fc07cfdda85a77c0b7c2b9f78904f4cc43dba6c) remains available for the task-order challenge. Its three workflows do not provide an AI-only comparison or measure later unaided skill. The new design asks a narrower question about retention after assisted practice. Both versions are synthetic.

## Challenge a record

Give the record ID, file version, inputs, method, result and the observation that would change your conclusion. Include the human and AI roles if applicable. Use the [moderated review channel](https://artificial-philosophy.linedcroissant34.chatgpt.site/reviews#submit) to request review before public display. GitHub issues are public immediately. Keep private records and personal information out of public posts.
