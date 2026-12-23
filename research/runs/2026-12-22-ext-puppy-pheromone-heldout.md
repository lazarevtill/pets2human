# Run: can whine summaries pick out a puppy's pheromone sessions when that puppy is unseen?

- Status: **primary supported within scope, as a pheromone-or-room result.** For puppies from
  litters the model had not seen, it ranked the pheromone-room session above the same puppy's other
  session in 89% of pairs, averaged over puppies (within-puppy AUC 0.886, 0.821 to 0.943; test day
  alone 0.607). It needs the puppy's other sessions, because every value is taken relative to that
  puppy's own mean. The test was not blind: the secondary results on the same sessions were already
  known. The scoring passed an independent check on the same data. **Secondary
  supported within scope:** with one value per puppy, shimmer is 1.56 points lower with
  pheromone (−1.97 to −1.16; 34 of 35 puppies). The harness f0 drop holds on average but in only
  22 of 35 puppies. Room and pheromone are fully confounded. Plan frozen in `3c8e9ad`; the no-fit
  analyses were scored once on 2026-12-22, the primary once on 2026-12-23 at `4633570`.
- Species and scope: dogs; 35 Beagle puppies, about 8 weeks old, from one breeding facility;
  one context (10 minutes alone in a crate after separation from mother and littermates).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards. Claude Code (Opus 5.6) was analyst and data steward
  for the primary on 2026-12-23.
- Date: 2026-12-22. Runtime: Python 3.13, NumPy 2.4; SciPy 1.17 for the self-check only (shared
  project venv). No new packages.
- Track: T-54 ([PR #54](https://github.com/lazarevtill/pets2human/pull/54)), opened as new.
  Parent work: none in this repository. [PR #50](https://github.com/lazarevtill/pets2human/pull/50)
  uses the same record for a separate question.

## Question

[Philippe and coauthors (2026)](https://doi.org/10.64898/2026.04.02.715714) report group-level
whine shifts when puppies were exposed to a synthetic appeasing pheromone. Each puppy was tested
once in each of four conditions: CONTROL, HARNESS, PHEROMONE and BOTH (pheromone and harness).

1. **Primary.** For a puppy whose litter the model has not seen, does a model built on the other
   litters rank that puppy's pheromone sessions (PHEROMONE, BOTH) above its other sessions
   (CONTROL, HARNESS)?
2. **Secondary.** Does the published shimmer effect of pheromone hold with one value per puppy?
   Does the published harness effect on mean f0 hold with one value per puppy?

The paper fits mixed models to all puppies at once. It does not test detection in an unseen
puppy. This is the first dog test in this repository of a situation label inside one context on
held-out animals.

## Labels and meaning

`condition` is a treatment that people applied. It is a situation label. It is not the puppy's
state, and nothing here says what a whine means. The paper reads lower shimmer as lower arousal;
this run does not test that reading.

## Data, version and permitted use

| File | Record | Digest |
| --- | --- | --- |
| `database.xlsx`, 92,070 bytes | [Zenodo 19050512](https://doi.org/10.5281/zenodo.19050512), published 2026-03-16 | MD5 `ed6ddecd8f5dd34a368ce127aea30293`, SHA-256 `2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f` |
| `R code Bioacoustics.R`, 2,667 bytes | same record | MD5 `8a4394f818c04bb5a0cd83fdd3a91ba2`, SHA-256 `79e99a6710d3433089bc189c94618a4fdf90e8e1989fd1df38f0b2d48cf579e6` |

- Creators: Romane Philippe, Mathilde Massenet and David Reby (Zenodo record). Preprint authors:
  Philippe, Le-Bourdiec-Shaffii, Kaltsatos, Reby and Massenet. The study was funded by Ceva Santé
  Animale, which sells the tested products; the preprint discloses this.
- Terms: the Zenodo record states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
  bioRxiv preprint states CC BY 4.0. Both allow analysis and adaptation with credit. Checked on
  2026-12-22.
- Use: the table is read locally. Only original code and aggregate numbers are published. No
  audio exists in the record; none is requested.
- Privacy: the table holds dogs' names, file names and dates. These stay outside Git. Puppies and
  litters are reported by count only.
- Source ID: S68, shared with [PR #50](https://github.com/lazarevtill/pets2human/pull/50).
- No animal interventions. Existing data only.

## Data already inspected (before the plan commit)

- The R script text and the Zenodo metadata.
- The preprint text: design, methods, group-level estimates and discussion.
- The table's structure only: column names; 140 rows; 35 puppies with one row per condition;
  `day` 1 to 4 with 35 rows each; 7 values of `mother_name` (litters) holding 7, 7, 7, 6, 6, 1
  and 1 puppies; 24 test dates; missing-cell counts per column. One session has no acoustic
  values. No acoustic value was read, summarized or plotted.

Two facts from this inspection change the proposal:

1. **The table has one row per session, not per whine.** Each row summarizes one 10-minute
   recording. The paper's mixed model therefore already uses one value per puppy and condition.
   The proposal's rival, "the shimmer effect depends on counting whines", cannot apply. The
   secondary test is kept, now as a check that needs no model assumptions: one value per puppy,
   a sign-flip test, and no day term.
2. **A litter column exists** (`mother_name`). As fixed in the proposal, the primary leaves one
   litter out instead of one puppy.

## Competing explanations

| Explanation | What it predicts here | Can this run separate it? |
| --- | --- | --- |
| Pheromone changes the whines | pheromone sessions differ within each puppy | — |
| **Room.** The paper used one room for PHEROMONE and BOTH, another for CONTROL and HARNESS | the same pattern: shimmer, jitter and HNR depend on room acoustics and noise | **No.** Room and pheromone are fully confounded. Any positive result is a pheromone-or-room result |
| Day order or habituation | effect tracks test day | Yes: order was randomized; checked below |
| One or two litters carry the effect | effect vanishes with one value per litter | Partly: litter-level check below |

The harness contrast (HARNESS and BOTH against CONTROL and PHEROMONE) compares sessions within
the same room. It is not confounded with room.

## Eligibility

- A session is eligible for a feature set if all its features are present.
- A puppy is eligible if it has at least one eligible pheromone session and one eligible
  non-pheromone session. Pairs are formed from the eligible sessions only.
- Features, named as in the table, chosen from the R script (`jitter_local`, `entropy_mean`) and
  the paper's Table 1: `mean_harmonics_to_noise` (HNR), `jitter_local`, `shimmer_local`,
  `mean_pitch_vr` (f0 mean), `std_deviation_vr` (f0 SD), `entropy_mean`. No other column is used,
  except `identity`, `mother_name`, `condition` and `day`.

## Primary analysis (needs a fitted model)

- Centring: subtract each puppy's own mean over its eligible sessions from each feature. This
  uses no labels; every puppy has two sessions of each class.
- Folds: leave one litter out (7 folds). The held-out litter's puppies are never seen in training.
- Model: standard scaling fitted on the training rows, then logistic regression with C = 1
  (lbfgs, max 1,000 iterations, otherwise defaults). Target: 1 for PHEROMONE or BOTH.
- Score: the predicted probability for each held-out session.
- Within-puppy AUC: the share of that puppy's pheromone × non-pheromone pairs where the pheromone
  session scores higher (ties count half). With four sessions this is four pairs.
- **Metric: mean within-puppy AUC over eligible puppies.** 95% interval from 2,000 puppy bootstrap
  draws, seed 20261222, percentile method, predictions held fixed. A litter bootstrap is reported
  beside it.
- Baselines: 0.5; and a day-order-only model (one-hot `day`, same folds and model). Paired puppy
  bootstrap of acoustic minus day-only.
- **Falsifier:** if the interval includes 0.5, or the mean is below 0.60, the group shift cannot
  be read in a new puppy. Supported only if the mean is at least 0.60, the interval lies above
  0.5, and the paired interval against day-only lies above 0. Otherwise inconclusive.
- Forecast from the proposal: mean about 0.55 to 0.65, interval near 0.5.

**Run condition.** The local ml-pipeline guard requires the user's explicit gate approvals before
any model is fitted. This run has no such approval, so the agent will not fit the primary model.
The design above leaves no free choices, so whoever holds that approval can score it once. The
analyses below fit no model and run now. They read the same sessions, so the primary will no
longer be blind when it is scored; the frozen design is the protection.

## Secondary analyses and controls (no fitted model)

All use 20,000 random sign flips or 2,000 bootstrap draws with seed 20261222, two-sided.
The p value is (1 + number of flips at least as extreme) / (1 + 20,000).

1. **Shimmer, one value per puppy.** d = mean shimmer of the pheromone sessions minus mean
   shimmer of the non-pheromone sessions. Statistic: mean d over puppies. Falsifier: p > 0.05
   means the published shimmer effect does not hold with one value per puppy.
2. **Harness on mean f0, one value per puppy.** h = mean f0 of HARNESS and BOTH minus mean f0 of
   CONTROL and PHEROMONE. Same test and falsifier.
3. Beside the published pairwise estimates, reported only: per-puppy PHEROMONE − CONTROL shimmer
   (paper: 1.7 ± 0.3 % lower, p < 0.001) and HARNESS − CONTROL mean f0 (paper: 46.4 ± 15.4 Hz
   lower, p = 0.002), each with its sign-flip p.
4. **Shimmer readability, descriptive.** Within-puppy AUC with lower shimmer scored as
   pheromone, mean over puppies, puppy bootstrap interval. The direction comes from the paper,
   which analyzed these same puppies, so this is not a held-out test.
5. **Control, day order.** (a) Within-puppy AUC of `day` (later day scored higher) for pheromone
   sessions; randomization predicts about 0.5. (b) Test 1 repeated after subtracting each day's
   mean shimmer over all puppies. If (b) gives p > 0.05, order may explain the effect.
6. **Control, litter.** Test 1 with one value per litter (mean d of its puppies), exact sign-flip
   over all 128 sign patterns, plus the range of mean d when each litter is left out in turn. If
   the litter-level p > 0.05, the effect may rest on litter clustering. The smallest possible
   p here is 2/128 = 0.016.

Forecasts: test 1 survives (p < 0.01); test 2 survives (p < 0.05); test 4 between 0.65 and 0.85.

## Stop rule and budget

- Stop at an audit if the digest differs, or if `identity`, `condition`, `day` or a feature
  column is missing.
- Each analysis runs once on the frozen code. A coding error found later is fixed in a new
  commit and both outputs are kept. Anything chosen after seeing results is labelled exploratory.
- Budget: seconds of CPU. No audio, no network.

## Amendment, 2026-12-23 (written and pushed before the primary was scored)

The plan above is unchanged. The owner's go-ahead to fit and score this frozen model was recorded
on 2026-12-23. It permits the run; the owner did not review this design or the input profile.
(Its exact wording is in [Maintainer review](#maintainer-review-2026-12-23); it is general and does not name this model.)

**This is not a blind test.** These results on the same 139 sessions were known before this
amendment: the secondary results below, and the
[first independent check](https://github.com/lazarevtill/pets2human/pull/54#issuecomment-7937018395),
which reported HNR 2.2 dB higher in 34 of 35 puppies and jitter lower in 29 of 35 in pheromone
sessions. Three of the six model features were therefore known to differ, in the same table. The
input profile made for this step also printed the pooled correlation of each feature with the
label. A high score is expected. The features, model, folds, metric and rule stay as frozen.

Choices the plan left open, fixed here:

1. **Sessions for the day-only model.** The plan can be read two ways: day is present for all 140
   sessions, but the acoustic model can use only 139. The verdict uses the same 139 sessions for
   both. The day-only score on all 140 is reported beside it and cannot change the verdict.
2. **Day is not centred.** One-hot day goes through the same scaler, model and folds. Centring it
   would only encode which day the puppy with three sessions is missing.
3. **Ties.** Predicted probabilities are rounded to six decimals before ranking. In two folds, test
   days 3 and 4 have the same pheromone count in training, so their day-only scores are true ties.
   Without rounding, solver round-off could break them.
4. **Litter bootstrap.** Draw 7 litters with replacement, keep all their puppies, take the mean over
   those puppies. 2,000 draws, seed 20261222. It is reported and does not enter the verdict.
5. **Order of the rule.** The falsifier is applied first: interval includes 0.5, or mean below 0.60.
   Then "supported" if the acoustic interval is above 0.5 and the paired interval is above 0.
   Anything else is inconclusive. Both intervals in the rule are the puppy bootstrap.
6. **Counts.** With four sessions a puppy's AUC can only be 0, 0.25, 0.5, 0.75 or 1 (ties add eighths), so
   the number of puppies at each value is reported.

**Added control. It cannot change the verdict.** Shuffle the pheromone label among each puppy's own
eligible sessions. This keeps two of each for 34 puppies, and one of three for the puppy with a missing
session. Refit all seven folds and score again, 1,000 times, seed 20261222. Report the mean, spread and
central 95% of the shuffled scores, and the share at or above the real score. Expected mean: 0.50. In
leave-one-litter-out folds a puppy's own labels never reach the model that scores it, so centring
should not shift chance here, as it can when a puppy's other sessions are in training. If the mean is
more than 0.01 from 0.50, then 0.5 is the wrong reference, and the result must say so next to the verdict.

This control tests the pipeline. It does not separate pheromone from room, and neither does the primary.

A full-size dry run on synthetic sessions, where day was random, put the day-only model at 0.36. A
baseline can fall below 0.5 when the held-out litter offsets the day counts of the other litters. If
that happens on the real table, the paired difference will look larger than the acoustic model's margin
over 0.5. The margin over 0.5 is then the stricter reading and will be stated first.

The primary runs once with `--primary` on the commit that holds this amendment, the code and its
synthetic tests, and is written to its own JSON file. The secondary JSON is not rewritten.

## Primary results (scored once, 2026-12-23, commit `4633570`)

Output: [primary JSON](2026-12-22-ext-puppy-pheromone-heldout-primary.json). Input SHA-256 matched.
139 sessions, 35 puppies, 7 folds with one litter held out in each. Python 3.13, NumPy 2.3.5,
scikit-learn 1.7.2. No convergence warning.

| Model | Mean within-puppy AUC | 95% puppy bootstrap | 95% litter bootstrap |
| --- | --- | --- | --- |
| **Six acoustic features** | **0.886** | **0.821 to 0.943** | 0.842 to 0.947 |
| Test day only, same sessions | 0.607 | 0.500 to 0.718 | 0.579 to 0.658 |
| **Acoustic minus day-only, paired** | **+0.279** | **+0.146 to +0.404** | not planned |

**Verdict under the frozen rule: supported.** The mean is at least 0.60, its interval lies above 0.5,
and the paired interval lies above 0. The falsifier was not met.

Number of puppies at each within-puppy AUC:

| AUC | 0 | 0.25 | 0.375 | 0.5 | 0.625 | 0.75 | 1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Six acoustic features | 0 | 0 | 0 | 5 | 0 | 6 | 24 |
| Test day only | 4 | 4 | 2 | 6 | 4 | 4 | 11 |

All pairs were ordered correctly in 24 of 35 puppies. In 5 puppies the order was no better than
chance. The acoustic model scored higher than day-only in 23 puppies, equal in 8 and lower in 4.

| Check | Result | Reading |
| --- | --- | --- |
| Day-only on all 140 sessions (amendment, item 1) | 0.593; paired interval +0.164 to +0.418 | The other reading of the plan gives the same outcome |
| **Added control:** labels shuffled within puppy, full refit, 1,000 times | mean 0.500, SD 0.073, central 95% 0.357 to 0.636, highest 0.714; none reached 0.886, p = 0.001 (the floor, 1/1,001) | The pipeline's own chance level is 0.5, as expected before scoring. Centring did not shift it |
| Self-check: separate parser, own Newton fit, no scikit-learn or harness code (local script, not committed) | 0.886, 0.607 and +0.279, with the same puppy counts | Same author and same data; not an independent replay |

What this measures: whether whine summaries order one puppy's sessions by condition, given a model
from other litters. **It is a pheromone-or-room result.** Both pheromone conditions were recorded in one
room and both others in another. A model that only learned the sound of the room could score the same way.

The proposal forecast 0.55 to 0.65. The score is far above that. After the secondary results it was
expected. Ordering by lower shimmer alone gave 0.893 in test 4 below, so the six-feature model shows no
gain over that one measure. This comparison is descriptive: test 4 took its direction from the paper.

## Secondary results (scored once, 2026-12-22)

Output: [aggregate JSON](2026-12-22-ext-puppy-pheromone-heldout.json). Input SHA-256 matched.
On 2026-12-23 the updated script reproduced this file byte for byte.

The primary was not scored on this date.

Counts: 140 sessions, 139 with all six features (one BOTH session has no acoustic values);
35 puppies, all eligible; 7 litters of 7, 7, 7, 6, 6, 1 and 1 puppies.

Session means, for orientation (not model estimates):

| Condition | Shimmer (%) | Mean f0 (Hz) |
| --- | --- | --- |
| CONTROL | 6.24 | 967 |
| HARNESS | 6.48 | 915 |
| PHEROMONE | 4.56 | 943 |
| BOTH | 4.93 | 923 |

| Test | Estimate, one value per puppy (95% puppy bootstrap) | Puppies in the published direction | Sign-flip p | Verdict |
| --- | --- | --- | --- | --- |
| 1. Shimmer, pheromone minus other | **−1.56 points (−1.97 to −1.16)** | 34 of 35 | 0.00005 (floor) | holds |
| 2. Mean f0, harness minus other | **−35 Hz (−52 to −17)** | 22 of 35 | 0.0008 | holds |
| 3a. Shimmer, PHEROMONE − CONTROL (paper: 1.7 ± 0.3 lower) | −1.67 points | 31 of 35 | 0.00005 | matches |
| 3b. Mean f0, HARNESS − CONTROL (paper: 46.4 ± 15.4 Hz lower) | −52 Hz | 26 of 35 | 0.0026 | matches |
| 4. Shimmer readability, in-sample direction | within-puppy AUC 0.89 (0.83 to 0.95) | 25 puppies at 1.0; 5 at or below 0.5 | — | descriptive |

The floor of 0.00005 is 1/20,001, the smallest p that 20,000 flips can give.

### Controls

| Control | Result | Reading |
| --- | --- | --- |
| 5a. Day order: within-puppy AUC of test day for pheromone sessions | 0.60 (0.49 to 0.71) | Pheromone sessions fell somewhat later. Sessions on days 1 to 4: CONTROL 11, 9, 5, 10; HARNESS 11, 10, 9, 5; PHEROMONE 8, 8, 11, 8; BOTH 5, 8, 10, 12 |
| 5b. Test 1 after removing each day's mean shimmer | −1.54 points, 33 of 35, p = 0.00005 | Day order does not explain the shimmer drop |
| 6. Test 1 with one value per litter | all 7 litters lower, exact p = 0.016 (the floor, 2/128); leaving out each litter gives −1.75 to −1.32 | No single litter carries it |
| Room | not testable | PHEROMONE and BOTH were recorded in their own room. Every number above is a pheromone-or-room difference |

### Self-check and exploratory checks

- Self-check (same author, separate parser, SciPy): identical means (−1.5640 points, −35.109 Hz)
  and counts. Wilcoxon p: shimmer 1.9 × 10⁻⁹, f0 0.0027.
- Exploratory, chosen after scoring: a sign test on the f0 harness drop gives p = 0.18 (22 of 35
  puppies lower). The mean drop is real in this table, but it is not consistent across puppies;
  some puppies with large drops carry it. The shimmer drop is consistent (sign test p = 2.1 × 10⁻⁹).
- Exploratory, chosen after scoring: Praat pitch-window settings were set per recording. They do
  not track pheromone: lower bound Wilcoxon p = 0.72, upper bound p = 0.15. So the shimmer drop
  is not explained by different pitch windows.

### Forecasts (written 2026-12-22, before the primary was scored)

Test 1 survived, as forecast. Test 2 survived, as forecast. Test 4 (0.89) came out above the
forecast range of 0.65 to 0.85. Shimmer alone orders 89% of within-puppy pairs in the published
direction, so the proposal's forecast for the primary (0.55 to 0.65) now looks low. That is an
expectation, not a result: the direction in test 4 came from a paper that analyzed these same
puppies, and no model was fitted on held-out litters.

## Conclusion

In this table, sessions with pheromone had lower shimmer than the same puppy's other sessions in
34 of 35 puppies and in all 7 litters. The published shimmer effect does not depend on the mixed
model, on day order or on one litter. The harness lowered mean f0 on average, but in only 22 of
35 puppies.

A model fitted on the other litters also ordered an unseen puppy's sessions: the pheromone session
scored higher in 89% of a puppy's pairs on average (82% to 94%), against 61% for test day alone. So the
shift in the recordings is regular enough to carry over to new litters in this study.

This is a reanalysis of the table the authors analyzed, not a replication. Pheromone and room
are confounded, so it does not show that the pheromone caused the shift, or that the model detects
pheromone. It may detect the room. It says nothing about arousal or what a whine means.

## Evidence strength

- Shimmer drop with pheromone-or-room, within this table: strong (34 of 35 puppies, all
  litters, robust to day order). Same data as the paper.
- Pheromone as the cause: weak; the room confound cannot be removed with these data.
- Harness lowering f0: moderate on the mean, weak on consistency across puppies.
- Held-out ordering of sessions, pheromone-or-room (primary): moderate, inside this study only.
  It holds across litters and is far above the shuffled-label scores. It was not blind, and it comes
  from one facility and one pair of rooms.
- Held-out detection of the pheromone itself: none.

## Limits

- Room and pheromone are fully confounded by design. This applies to the primary as much as to
  every secondary number.
- The primary was not blind. Shimmer, HNR and jitter were already known to differ in these sessions.
- The model compares a puppy's sessions with that puppy's own mean, so it needs the puppy's other
  sessions. It cannot label a single recording of a new puppy.
- Both bootstraps hold the predictions fixed, so they leave out the uncertainty from refitting.
  With 7 litters, two of one puppy, the litter interval is rough and may be too narrow.
- The first independent check found that every edited audio file name carries a condition code, so
  the acoustic measurement may not have been blind to condition.
- Same 35 puppies the authors analyzed; one facility, one breed, 7 litters (two of one puppy).
  The study was funded by the maker of the tested products.
- The session values were measured by the authors. Whether the acoustic analysis was blind to
  condition is not stated. The pitch-window check above covers one route only.
- Test order was randomized but not balanced: BOTH fell more often on day 4, CONTROL on day 1.
  Removing day means did not change test 1; a day-by-condition interaction cannot be excluded.

## One next discriminating test

Separate room from pheromone. The authors' session recordings (not public; available from
them on request) include the gaps between whines. If background noise or reverberation differs
between the two rooms, and the shimmer drop shrinks when sessions are matched on it, the drop is
a room effect. If the rooms match and the drop stays, pheromone remains the better explanation.
This needs the maintainer to ask the authors; this run contacted no one. The same test now decides
how to read the primary: score the frozen model again on sessions matched on background level.

## Reproduction

```
python -B -m experiments.puppy_pheromone_heldout PATH/TO/database.xlsx --out research/runs/2026-12-22-ext-puppy-pheromone-heldout.json
python -B -m experiments.puppy_pheromone_heldout PATH/TO/database.xlsx --primary --out research/runs/2026-12-22-ext-puppy-pheromone-heldout-primary.json
python -B -m experiments.puppy_pheromone_heldout_check PATH/TO/database.xlsx
python -B -m unittest tests.test_puppy_pheromone_heldout
```

Get `database.xlsx` from [Zenodo 19050512](https://doi.org/10.5281/zenodo.19050512) and check the
SHA-256 above; the script refuses any other file. The secondary runs in about a second with NumPy
only (the check also needs SciPy). `--primary` needs scikit-learn and about a minute of CPU time.

## Deviations from the plan

- The proposal's rival "the shimmer effect depends on counting whines" was dropped before
  scoring, because the table has one row per session (recorded in the plan commit).
- Bootstrap intervals for tests 1 and 2 were added after the plan commit and before scoring.
- The self-check, the f0 sign test and the pitch-window check were added after scoring. They are
  labelled exploratory and change no planned verdict.
- Primary: the plan's open choices were fixed in the 2026-12-23 amendment, pushed in `4633570` before
  scoring. No deviation from the frozen model, folds, metric or rule. The scoring run started from
  that commit, and its output was not regenerated.
- Primary: the shuffled-label control and the 140-session day-only score were added in the same
  amendment. The self-check was added after scoring. None can change the verdict.
- Wording correction, 2026-12-23, from the first independent check: the exploratory pitch-window
  line above says the drop "is not explained by different pitch windows". A non-significant test
  cannot show that. Read it as: this gives no sign that pitch windows explain the drop.

## Maintainer review, 2026-12-23

Three points from the [maintainer's check](https://github.com/lazarevtill/pets2human/pull/54#issuecomment-8001042441)
of `d23c4be`. No earlier number or verdict changes.

- **Paired gain with whole litters resampled** (a sensitivity asked for after scoring, not a new verdict): acoustic minus
  day-only is +0.279, litter interval +0.235 to +0.329, from the frozen seed and draw count. The gain is above zero in 6
  of 7 litters, and between +0.254 and +0.287 when any one litter is left out. This interval is narrower than the puppy
  interval (+0.146 to +0.404). With 7 litters, two of them one puppy each, it is probably too narrow, so the puppy
  interval stays the one to quote. Command: the harness with `--paired-by-litter`.
- **Owner approval, as given.** On 2026-12-23, before the primary was fitted, the repository owner told the coordinating
  agent session: "do all needed investigation and research in automode", then "All what allowed and clear licence -
  allowed - dont wait for me on anything". The agent read this as approval to fit frozen plans on clearly licensed data
  and entered it in the local guard file. **The words do not name this plan or any model.** The session is private, so
  there is no link to give. The owner can confirm or overrule that reading in the PR.
- **Import side effects.** The self-check script now runs only as a command.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit and verified PR: T-54; no parent; plan
  `3c8e9ad`; [PR #54](https://github.com/lazarevtill/pets2human/pull/54). Related: Q05 asks
  whether the same puppies keep a recognizable whine profile
  ([PR #50](https://github.com/lazarevtill/pets2human/pull/50)); that is a separate question.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill filled
  owner, steward, analyst and first checker. An independent checker agent reviews afterwards.
- Output from each role and unresolved responsibility: steward checked the digest, terms and
  table structure, and kept names, file names and dates out of Git; analyst ran the no-fit tests
  once; first checker recounted tests 1 and 2 with separate code. On 2026-12-23 the analyst added
  the primary to the harness, pushed it, scored it once and recounted it with separate code.
  The independent check of the primary is below. Unresolved: room against pheromone.
- Independent replay or self-check: the secondary passed an
  [independent check](https://github.com/lazarevtill/pets2human/pull/54#issuecomment-7937018395) on
  the same data. The primary passed one on 2026-12-23, recorded below, also on the same data. No new puppies.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md) (S68), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).

### Independent check of the primary, 2026-12-23

Checker: a separate Claude Code (Opus 5.6) agent that wrote none of this run. Same table, so this is
a check of the scoring, not a replication. **Decision: pass, with wording fixes.** No analysis changed.

- **Scoring.** The checker wrote a scorer from the plan and amendment before opening the script or the
  results: own table reader, own Newton fit, and scikit-learn as a second fit. Both gave acoustic
  0.886 (0.821 to 0.943), day only 0.607 (0.500 to 0.718) and paired +0.279 (+0.146 to +0.404), with
  the same puppy counts. Shuffled labels with another seed gave mean 0.498, highest 0.707 in 1,000.
- **Order of work.** The design sections match `3c8e9ad`. GitHub shows the amendment and code pushed at
  15:41:50 UTC; the scoring log starts at 15:42:38 and the results were pushed at 16:13:48. The secondary
  JSON is unchanged since `95cf2a8` and still reproduces byte for byte. The 14 tests of this run pass.
- **Rooms.** The preprint calls the two rooms "identically configured" and lists the equipment. It gives
  no room size, echo or noise level. Its blind experimenter handled the puppies. It does not say whether
  the person who cut out the whines and set the pitch window for each recording was blind. The codes in
  the file names map one to one to the four conditions.
- **Small mismatch in the source.** The preprint text gives p = 0.002 for the harness f0 drop, as quoted
  in the plan. Its Table S1 gives 0.02. Nothing here depends on it.
- **Fixed.** The status line, the log row and the PR title did not say that the model needs the puppy's
  other sessions.

**Checker's exploratory table. Every row was chosen after scoring and changes no verdict.** Same model
and folds; the target is pheromone-or-room unless stated.

| Input or comparison | Within-puppy AUC (95% puppy bootstrap) |
| --- | --- |
| Shimmer alone | 0.893 (0.829 to 0.950) |
| HNR alone | 0.857 (0.793 to 0.914) |
| Jitter alone | 0.807 (0.729 to 0.879) |
| Mean f0 alone; f0 SD alone; entropy alone | 0.550; 0.593; 0.586 (all three intervals include 0.5) |
| All features except shimmer | 0.886 (0.829 to 0.936) |
| All features except shimmer, jitter and HNR | 0.607 (0.500 to 0.707) |
| Yardstick: harness or not, pairs from the same room | 0.629 (0.514 to 0.743) |
| Matched to the yardstick: pheromone-or-room, pairs with the same harness state | 0.900 (0.829 to 0.957) |
| Frozen scores, pairs one day apart | 0.938 (0.881 to 0.986) |
| The same, pheromone on the later day (31 puppies); on the earlier day (25 puppies) | 0.952; 0.900 |
| Number of whines alone | 0.507 (0.407 to 0.614) |
| Mean intensity; pitch-window settings; hand-marked share of whines with nonlinear phenomena | 0.471; 0.550; 0.436 (all three intervals include 0.5) |

What the table says:

- Slow drift does not explain the score. It holds between neighbouring days, in both directions.
  It also holds whether the pheromone session had an earlier or a later test slot within its day (0.900 and 0.875).
- Whine count, loudness and pitch-window settings do not explain it.
- The signal sits in shimmer, jitter and HNR; each alone scores 0.81 to 0.89. These measure how regular
  the recorded wave is from cycle to cycle. Echo, noise and microphone position can change them as well
  as the voice can.
- Not every condition is easy to read. The harness, which changed inside one room, was barely read. The
  condition that changed together with the room was read well.
- This fits the room-or-recording rival, and it does not rule out the pheromone. One point against plain
  background noise: entropy did not fall while HNR rose. Echo and microphone position stay open.
