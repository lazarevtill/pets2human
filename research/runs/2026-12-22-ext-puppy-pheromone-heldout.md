# Run: can whine summaries pick out a puppy's pheromone sessions when that puppy is unseen?

- Status: **proposed**. This commit freezes the plan. Nothing has been scored.
- Species and scope: dogs; 35 Beagle puppies, about 8 weeks old, from one breeding facility;
  one context (10 minutes alone in a crate after separation from mother and littermates).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards.
- Date: 2026-12-22. Runtime: Python 3.13, NumPy 2.4 (shared project venv). No new packages.
- Track: new. Parent work: none in this repository. Q05 of the same batch uses the same record
  for a separate question.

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
- Source ID: S68, provisional (Q05 may add the same record; the maintainer can merge the rows).
- No animal interventions. Existing data only.

## Data already inspected (before this commit)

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

## Results

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit and verified PR: NEW; no parent; this
  commit; PR to follow. Related: Q05 asks whether the same puppies keep a recognizable whine
  profile ([PR #50](https://github.com/lazarevtill/pets2human/pull/50)); that is a separate question.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill fills
  owner, steward, analyst and first checker. An independent checker agent reviews afterwards.
- Output from each role and unresolved responsibility: plan only. The primary model fit waits
  for the user's gate approval.
- Independent replay or self-check: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
