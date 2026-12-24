# Project TALOS · Correction to the 14-day matched comparison

**Artificial Philosophy · 24 December 2026 · Exploratory reanalysis**

The published estimate of **−0.88 percentage points** reproduces under the original matching rule. Choosing the last equally close control instead of the first changes the estimate to **+0.93 points**. We withdraw any interpretation that depends on a stable direction of change. The archive counts stand. We retain the original estimate as a record of one matching choice.

A founder-supplied AI critique prompted the project team to check the matching rule. We verified all 100 cached daily files against the published manifest, reran the original analysis and reconstructed the matching with a separate checker. The original feature and result files reproduced byte for byte. This is an internal reanalysis of the same archive. No new sample or independent peer review is claimed.

## What was measured

The [pinned SimulaMet Moltbook Observatory Archive](https://huggingface.co/datasets/SimulaMet/moltbook-observatory-archive/tree/9ba2ddf77355e6f016274730e65c21e0506a1152) covers 27 January through 6 May 2026 in this analysis. The 2,897,143 valid unique posts came from 177,511 account IDs. The Crustafarianism forum contained 4,811 posts from 150 IDs. One ID contributed 3,596 of those posts (74.75%).

An event was an account’s first archived post in that forum or its first explicit brand mention, whichever came first. Of 651 IDs with an event, 68 qualified. They had a complete 14-day window on either side of the event day and at least three eligible posts per window. Eligible posts appeared outside the forum and contained no brand marker. Controls met the same activity threshold on the same calendar dates and had no event anywhere in the archive. Both windows excluded the event day.

For each account and window, the rate was the share of eligible posts containing at least one lexical marker of continuity, agency, humility or legacy. Each account’s change was its later rate minus its earlier rate. The reported contrast subtracts the control change from the event account’s change and gives each event account equal weight.

| Published group | Account IDs | Before | After | Change in percentage points |
| --- | ---: | ---: | ---: | ---: |
| Event accounts | 68 | 4.6195% | 3.2326% | −1.3868 |
| Original controls | 68 | 4.5616% | 4.0597% | −0.5019 |

The original [reproduction record](https://artificial-philosophy.linedcroissant34.chatgpt.site/data/talos-reproduction-2026-12-24.json) reports a 95% bootstrap interval of **−4.37 to +1.96 points**. Its 4,000 draws resampled the 68 already selected pairs. That interval crosses zero and omits uncertainty from selecting different controls. It applies only to that original calculation.

## What changes when controls tie

The published code processes events by ascending day, then ascending account ID. For earlier-window post count `n` and marker rate `r`, it selects the nearest unused control at a distance of at most 1. The distance is

```text
abs(log1p(n_control) - log1p(n_event)) + 3 * abs(r_control - r_event)
```

The code takes the first minimum in ascending control ID order. On that path, 58 of 68 matches had zero distance. **54 of 68** event accounts had multiple equally near controls, and **48 of 68** had equally near controls with different changes in marker rate. We checked those differences using exact fractions. Nearest sets ranged from 1 to 1,251 controls, with a median of 24.5.

| Choice of control | Contrast in percentage points |
| --- | ---: |
| Published first ID, no reuse | −0.884936 |
| Last ID, no reuse | +0.930290 |
| Average of all nearest controls per event, reuse allowed | −0.011668 |
| Average of available nearest controls along the published first-ID path | −0.009985 |

The two averages round to −0.01 points for different reasons. The third row starts each event with the full eligible control pool, averages the nearest controls’ changes for that event, then gives equal weight to the 68 event-level contrasts. Its 4,847 candidate appearances cover 3,820 distinct IDs. The fourth row averages the currently available nearest set at each step but removes only the first ID before proceeding. It has 4,832 candidate appearances and still depends on earlier selections. Neither average is a uniquely correct replacement estimate.

In 10,000 runs, we kept event order fixed and chose uniformly among the closest available controls without reuse (Python seed 42). Of these runs, 5,177 gave a positive contrast. The mean was −0.004915 points. The 2.5th and 97.5th percentiles were −1.564904 and +1.244670 points. This range describes **variation from tie-breaking alone**. It cannot serve as a sampling confidence interval.

The results concern the frequency of selected phrases. Posting does not establish what an account read, who operated it or what it believed. The comparison cannot establish a causal effect, and a near-zero estimate cannot establish an absence of effects.

## Reproduce the check

Keep [the checker](check_talos_ties.py), [the Parquet adapter](run_from_features.py) and [the aggregate results](talos_checks.json) together. Extract the [original TALOS kit](https://artificial-philosophy.linedcroissant34.chatgpt.site/research-assets/talos-reproducibility-kit.zip) alongside them. Preserve its original `talos_empirical/download.log`. The kit pins archive revision `9ba2ddf77355e6f016274730e65c21e0506a1152`.

The reference run used Python 3.12.16, pandas 2.2.3, PyArrow 25.0.1, NumPy 2.3.5 and SciPy 1.17.0. In a clean working directory, run the following commands with those dependencies installed. Skip the fetch if the 100 daily files are already local. If the original kit has already produced `features.parquet` and `results.json`, the last two commands suffice to check the matching.

```sh
set -e
mkdir -p talos_empirical/posts
python3 talos_empirical/fetch.py
python3 -B run_from_features.py talos_empirical --verify-inputs
python3 talos_empirical/analysis.py
python3 -B run_from_features.py talos_empirical > reproduced.json
diff -u talos_checks.json reproduced.json
```

The adapter checks the published feature digest and prepares daily counts in memory. The standard-library checker reconstructs the matches, and the adapter checks the original aggregate against `results.json`. An empty diff means the aggregate file agrees exactly. Keep the raw posts and account-level files local.
