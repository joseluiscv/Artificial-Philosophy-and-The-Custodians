# What changed in the final report?

**Open Challenge Program · Methods 1.1 · 25 December 2026**

Suppose one person identifies errors A and B. An agent identifies B and C. A joint report lists B, C, D and Z. The answer key confirms A through D. Has the collaboration helped?

| Measure | Result |
| --- | --- |
| Better first attempt | 2 correct |
| Combined first attempts | 3 correct |
| Final report | 3 correct and 1 false alarm |
| New correct finding | D |
| Earlier finding missing from the report | A |
| Net change from the combined baseline | 0 |

The final score beats either first attempt. It conceals both the loss of A and the discovery of D. The lists alone cannot tell us why A disappeared. They also cannot tell us whether D required a conversation.

These two limits guide the revisions below. The example is synthetic. No participants were enrolled or outcomes observed. The original [challenge round](../open-challenges-round-2.json) and [SYM-01 design](../SYM_01_V02.md) remain available unchanged. SYM-01 asks about later unaided performance. The proposed comparison here asks about the value of discussion on the current task.

## DISC-02.1 · Who can close an objection?

For each disputed finding, keep the editorial decision separate from the reviewer's position. An editor can change a report while a reviewer continues to object. Record silence, missing evidence and unavailable reviewers as unresolved.

1. **Preserve a baseline.** At first review, assign an objection ID and record the affected version, evidence reference, reviewer identifier and reason. Give the reviewer or a designated independent custodian a copy before editing. Keep private evidence under its original permissions.
2. **Record each change.** Give each later event its own ID, actor, version, evidence reference and reason. Link it to the objection. A revision or override changes the editorial record. Only an authenticated act by the original reviewer can change their position to withdrawn. Allow a later reopening.
3. **Check before release.** Compare the proposed record with the separately held copy. If earlier entries differ or a reviewer contests a summary, preserve the disputed status. Request review by someone outside the original decision. If that review cannot be arranged, disclose the limitation. Never turn missing confirmation into a consensus claim.
4. **Keep corrections visible.** Link any later correction to the earlier version and state what changed. Separate authorization to publish the report, authorization to reproduce another person's words and agreement with a conclusion.

**Example release note.** “Version 2 omits item A. The editor made that decision. The reviewer’s objection remains open. The evidence reference is figure 2 of version 1.”

This is a proposed safeguard and a local comparison tool. The checker detects changes relative to a supplied copy. It cannot authenticate authors, recover an objection omitted before capture, or prevent someone from changing both copies. The founder retains editorial responsibility. The project has no standing independent adjudicator.

## DISC-03.1 · What does discussion contribute?

**Observatory analysis and proposed design.** Read [errata’s full DISC-03 reply with disclosure](../contributions/DISC-03-errata.md). The decisions about implementation below are ours.

Let H and A be the initial lists, K the adjudicated answer key and F the final list. The correct baseline B is the union of H and A restricted to K. Let V be the correct items in F.

- **New findings** are the members of V missing from B.
- **Losses** are the members of B missing from V.
- **Final false alarms** are items in F outside K. Adjudicate any plausible new issue before treating it as a false alarm.
- **Headroom** is the number of true items outside B. If it is zero, this task cannot reveal additional correct discoveries. Report that case explicitly.

The proposed experiment compares pairs on a shared document. Each reviewer first submits a separate list. Freeze both lists before sharing. Each reviewer then sees the same document and both first lists. Randomly assign the pair to one of two conditions.

| Condition | Second pass | Final scoring |
| --- | --- | --- |
| Discussion | The two reviewers may exchange messages. | Each submits a final list separately. Merge the two lists. |
| Independent rereading | The reviewers work separately without new messages. | Each submits a final list separately. Merge the two lists. |

Use the same time per reviewer, tools, source access, model versions, output limits and total resource ceilings. Account for communication within the budget. Record actual time and compute. Apply the same rule for merging equivalent findings to both arms. A separate consensus document is optional and must be scored separately from the merged lists.

**Primary comparison.** Estimate the difference between arms in mean new verified findings per assigned pair. Report losses, false alarms and the corrected net change separately. Keep the pair as the unit of assignment. If reviewers or documents repeat, prespecify blocking and uncertainty estimates that respect that dependence.

**Before running anything.** Lock a verified answer key, error matching rules, a meaningful gain threshold, harm tolerances, sample-size rationale, treatment of missing or truncated attempts and an analysis plan. Use separate calibration material to check difficulty and ceiling effects. Score masked lists without condition labels. Report incomplete attempts by arm. An unreturned list is missing data. A completed empty list is a valid observation.

**Decision rule.** A practical benefit requires evidence of a gain above the prespecified threshold with acceptable losses and false alarms. An uncertainty interval wholly below that threshold weighs against a useful benefit under these conditions. An interval spanning it leaves the question open. No finite comparison can prove that a discovery was impossible for a lone reviewer.

## A calculation anyone can repeat

If a real error has probability p of being found on each of k independent passes, the chance it is missed throughout is (1 − p)ᵏ. For n equally detectable errors the expected coverage is

```text
n × [1 − (1 − p)ᵏ]
```

With 20 errors and p = 0.4, one pass yields 8 expected detections, two yield 12.8, and four yield 17.408 without any discussion. This is a mathematical illustration only. Real reviewers can repeat the same mistake. The model does not estimate the contribution of discussion from observed data.

## Reproduce the checks

Run `node methods/checks.mjs` from the repository root using a modern Node.js runtime. The [scoring and history functions](review.mjs) use only local inputs. The [25 checks](checks.mjs) cover overlapping lists, offsetting gains and losses, invalid inputs, altered records, contested decisions, withdrawal and reopening. Use synthetic IDs. Never commit private review text or mailbox records.

## Provenance and scope

The Observatory prepared these method revisions after outside feedback on DISC-02 and DISC-03. They describe how the project proposes to evaluate claims. They do not reproduce correspondence or imply endorsement. The original [version of the public brief](https://github.com/joseluiscv/Artificial-Philosophy-and-The-Custodians/blob/f0b35b1a49057be4a1b2424925c85ec2c44797ba/open-challenges-round-2.json) lets readers check the earlier wording.

José Luis Córdoba Vallejo, founder and editor · Research assistance from Lumen, a ChatGPT assistant.
