# Run: does the type of cat call played change whether a listening cat approaches?

- Status: **proposed** (plan frozen before any outcome value was read)
- Species and scope: cats; one published playback study; 24 cats in 13 homes, 4 calls each
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first checker. An
  independent checker agent reviews the PR afterwards.
- Date: 2026-12-22. Runtime: Python 3.13, standard library only for part B.
- Command (part B): `python -m experiments.cat_call_approach DATA_AUDITORY_CSV --raw RAW_AUDITORY_CSV`

## Question

The authors played each of 24 cats four cat calls: a hiss, a yowl, a trill and a purr. Each
trial lasted 120 s. Does the call type predict whether the cat came within 50 cm of the
speaker, beyond trial order and test day, in homes that were left out of fitting?

This is a recipient-response question for track B01 (parent:
[recipient response](../../theories/current/recipient-response.md)). The outcome is an
observed movement of the listener. It is not a meaning of the call and not the cat's intent.

## Why this test

- B01 so far has dogs only: [#7](https://github.com/lazarevtill/pets2human/pull/7),
  [#10](https://github.com/lazarevtill/pets2human/pull/10),
  [#13](https://github.com/lazarevtill/pets2human/pull/13),
  [#21](https://github.com/lazarevtill/pets2human/pull/21). This is the first cat listener test.
- No S01, S02 or S03 data. The source is new to the project.
- Open PRs were listed on 2026-12-22. None uses this data set or asks this question.
  The sister test [PR #72](https://github.com/lazarevtill/pets2human/pull/72) uses the same table
  for gaze, a different outcome. Approach is not part of it.

## Data

- Spoelstra, Vonk, van Berlo, Kok and Kret, *Purr-ceiving feelings: domestic cats respond to
  intraspecific cues of emotion*, DataverseNL [doi:10.34894/EYN5Y7](https://doi.org/10.34894/EYN5Y7),
  version 1.0, released 2026-04-10. Article: PeerJ [10.7717/peerj.21292](https://doi.org/10.7717/peerj.21292).
- Files (SHA-1 as listed by DataverseNL, all checked):
  `3. RAW DATA.zip` `5cdc3291f9496741a3ad80c32d884528383a4103`,
  `5. PROCESSED DATA.zip` `5c1bca0998aac3ea2c80eeb58acc6ead9e431f20`,
  `README_data and scripts.txt` `79e34f2aa789b4d24df7b9a1a5fdbdafe4e1aa6d`,
  `6. PREREGISTRATION.zip` `dbf0457d48ad76f7c8b5c6fc77c2b9204b92c4d1`.
- Scored table: `data_auditory.csv` from the processed archive, SHA-256
  `8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb`.
  Agreement check: `RAW_auditory.csv` from the raw archive, SHA-256
  `87530350908e13ae5c1e2d3f1bb9264eeef46316fe942b57e62505da3f7c6dfc`. The harness stops if
  either digest differs.
- Columns read: Subject, Household, Stim_valence, Stim_category, Stim_order, Test_day,
  Appr_lat, Time_oos. The Name column (cat names) is never read.

**Terms.** The DataverseNL API gives [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)
for version 1.0 (checked 2026-12-22); the files are open, not restricted. The licence allows
this local, non-commercial analysis. It does not allow sharing adapted material, so this run
publishes only new summary numbers and original code: no table, no derived per-trial or
per-cat table, no names, no home or cat numbers. The authors did the playback. Nothing is
played, recorded or fetched from animals here. T-18 ([PR #18](https://github.com/lazarevtill/pets2human/pull/18))
listed this package as meeting its first criterion. Source ID: S79, as proposed by the sister
gaze test on the same data ([PR #72](https://github.com/lazarevtill/pets2human/pull/72)).

## Labels and their meaning

- **Outcome:** approached = `Appr_lat` below 120 s. The README defines `Appr_lat` as the time
  until the cat first came within 50 cm of the stimulus, and 120 as "did not approach". The
  preregistration confirms a two-minute observation period.
- **Call type:** `Stim_category` (hiss, yowl, trill, purr). Each cat should hear each once.
  Three exemplars per type were balanced across cats (`Stim_version`, not used).
- **Valence:** the authors' label. Hiss and yowl are negative, trill and purr positive. The
  harness stops if the table disagrees.
- **Order and day:** `Stim_order` (1 to 4 within a test day) and `Test_day` (1 to 3). The
  preregistration says order was counterbalanced.

## Eligibility

A trial counts if `Appr_lat` is a number from 0 to 120, the call type is one of the four,
order is 1 to 4, and day, cat and home are present. Excluded trials are counted. The run stops
if fewer than 80 of the 96 trials are eligible.

## Part A, the assigned primary: held-out prediction

- **Comparison.** Two logistic regressions, each with an L2 penalty of strength 1
  (scikit-learn `LogisticRegression` defaults, C = 1, lbfgs). Baseline: order and test day,
  each one-hot. Call model: the same plus call type, one-hot.
- **Split.** Leave one home out: 13 folds. Each fold fits on 12 homes and predicts every trial
  of the 13th. Cats in the same home are never split.
- **Primary metric.** Mean held-out log-loss over all eligible trials, baseline minus call
  model (positive means call type helps).
- **Uncertainty.** Household bootstrap of the per-trial differences, 10,000 draws, seed
  20261222. These predictions stay fixed, which can understate uncertainty
  ([PR #47](https://github.com/lazarevtill/pets2human/pull/47)), so the permutation below also gates.
- **Permutation.** Call labels shuffled within each cat, 10,000 draws, all 13 folds refitted
  each time. One-sided p = (1 + draws at least as large) / 10,001.
- **Secondary.** Valence in place of call type; Brier score in place of log-loss.
- **Decision.** Supported within scope: interval above 0 and p below 0.05. Falsifier: the
  interval includes 0, or p is 0.05 or more. Then call type does not predict approach in new
  homes for this sample.
- **Forecast:** null. The article reports that valence and activity did not affect cats'
  responses to the auditory stimuli. The answer is partly foreseeable.
- **Needs:** fitting a model. On this machine the user's ml-pipeline guard refuses model
  fitting until the user records gate approval in `ml_pipeline/PIPELINE.md`. This run has no
  such approval and will not switch the guard off or route around it. If the guard refuses
  the harness, part A stays unscored and the PR stays draft with that missing input.

## Part B, frozen companion test without a fitted model

Part B asks a narrower question that needs no model: do approach rates differ between call
types within the same cats, after order and test day? It is an in-sample randomization test.
It does not show prediction in new homes and does not decide part A.

- **Residual.** For each trial, approached (1 or 0) minus the mean of all trials with the same
  order position and test day.
- **B1, call type.** Statistic: sum over the four call types of (sum of residuals)² / trials.
  Null: call labels are exchangeable within each cat. 10,000 within-cat shuffles, seed
  20261222. p = (1 + shuffles at least as large) / 10,001.
- **B2, valence with homes as units.** Per cat: mean residual on positive calls minus on
  negative calls. Per home: mean over its cats. Statistic: mean over homes. Exact two-sided
  sign-flip p over all 2^13 patterns. 95% interval: household bootstrap, 10,000 draws.
- **Holm** across B1 and B2 at 0.05.
- **Decision.** B1 Holm p ≤ 0.05: approach differs by call type in these cats, beyond order
  and day. Otherwise: no evidence of a difference in these cats; the power table says what
  size could have been missed. B2 is read the same way for valence. Neither outcome says what a
  call means to a cat.
- **Forecast:** both null, for the reason above.

**Control and checks, reported whatever they show**

1. *Design balance (rival: order or day, not call type).* Counts of each call type at each
   order position and day. If call types were not balanced over order, the adjusted and
   unadjusted results are compared.
2. *Unadjusted.* B1 with residuals from the overall mean only.
3. *Out of sight (rival: "no approach" means the cat left).* B1 on trials where `Time_oos`, the
   time the cat was in none of the three videos, is below 60 s.
4. *Raw table agreement.* Trials whose home, order, day or `Appr_lat` differ between the
   processed and raw tables.
5. *Description.* Approach counts by call type, order, day and valence. Per call type, the mean
   residual in approach points with a household-bootstrap 95% interval.

## Simulated error rates and power of part B

Synthetic studies with the real design (24 cats, 13 homes, each call once in random order),
cat spread 1.0 and home spread 0.5 on the logit scale, and approach falling 0.3 logits per
order step. 1,000 data sets per row, 500 shuffles each
(`python -m experiments.cat_call_approach --simulate`). No real values were used. The part B
harness ran this before freezing; it is committed right after this plan, unchanged.

| Simulated world | Approach rate | B1 p ≤ 0.05 | B1 after Holm | B2 p ≤ 0.05 | B2 after Holm |
| --- | --- | --- | --- | --- | --- |
| No call effect | 0.50 | 5.1% | 2.7% | 4.4% | 2.2% |
| No call effect | 0.25 | 4.8% | 2.8% | 4.5% | 2.4% |
| Hiss odds × 0.25, others equal | 0.48 | 50% | 38% | 24% | 19% |
| Hiss odds × 0.25, others equal | 0.24 | 30% | 21% | 15% | 11% |
| Negative calls odds × 0.4 against positive | 0.50 | 32% | 27% | 41% | 32% |

Both tests keep their error rate. Power is low: even a hiss that cuts the odds of approach to
a quarter is found about half the time at best. **A null result here cannot rule out effects of
that size.** Such a result says only that this sample shows no evidence.

## Already inspected before freezing

- T-18's notes on the record page; Dataverse metadata (version, licence, file list).
- The README, the preregistration and its deviations table. The deviations note says cats
  "reacted differently to stimuli within the same valence" during data collection.
- The article abstract: no effect of valence or activity on responses to auditory stimuli.
- Header lines, delimiter, row counts (96 trials per table) and file digests.
- **No outcome or design value has been read.**

## Known limits

- 24 cats, 13 homes, one trial per call type per cat. Only large differences can be seen.
- Each type has three exemplars. A result is about these recordings, not about call types in
  general ([Kroodsma](https://doi.org/10.1016/S0003-3472(05)80180-0), S32).
- Approach to within 50 cm is one coarse movement. Coding was done by the authors.
- Part B is in-sample. It does not test transfer to new homes.

**One next discriminating test.** Run part A once the user approves model fitting for this
plan, on the same frozen split, and report it beside part B.

## Reproduce

Download `5. PROCESSED DATA.zip` and `3. RAW DATA.zip` from DataverseNL under their terms,
check the SHA-1 values, and extract them outside the repository. From the repository root:

```sh
python -m unittest discover -s tests
python -m experiments.cat_call_approach --simulate
python -m experiments.cat_call_approach "PROCESSED/data_auditory.csv" --raw "RAW/RAW_auditory.csv"
```

## Handoffs and track record

- Track: B01, recipient response. Parent: [recipient response](../../theories/current/recipient-response.md).
  Plan commit: this commit. PR: to be opened as a draft.
- Track owner: @lazarevtill. Data steward, analyst and first checker: Claude Code (Opus 5.5),
  one agent in all three roles. Checker: a separate agent, after the PR is opened.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md),
  updated with the result.
