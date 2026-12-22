# Run: C01 · does a model trained on earlier sessions predict later sessions better than background?

- Status: **blocked before scoring** (plan frozen in `1a88800`, before any model was fitted on this split; see [Blocker](#blocker-2026-12-22))
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for
  food, isolation in an unfamiliar place)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker pending
- Date: 2026-12-22. Runtime: Python 3.13, [pinned packages](../../experiments/c01_requirements.txt)
- Command (to be added with the code): `python -m experiments.c01_time_forward WAV_DIR`

## Plan, frozen before any model was fitted on this split

**Question.** Within the same homes and cats, does a model fitted once on every home's
recording sessions 1 and 2 predict the situation of the later sessions 3 and 4 better from the
meow than from the non-vocal background of the same clips, once each cat's earlier-session mean
is removed?

**Why it matters for C01.** C01 asks whether a meow carries situation beyond background. On
households never heard, [C01](2026-12-21-c01-household-handle-control.md) was inconclusive.
A translator could instead be calibrated on a home and then used later in that home. This test
asks whether that use is any better than reading the room: the order is forward in time, and
nothing from a later session reaches the fit or the per-cat calibration.

**Claim under test.** In later sessions, the cat-mean-removed meow arm beats the label prior,
and beats the cat-mean-removed background arm.

**Competing explanations and predictions**

| Explanation | Meow (b) | Handles (b) | Meow (b) minus handles (b) |
| --- | --- | --- | --- |
| The meow carries situation information that persists across sessions | above the prior | near the prior | above 0 |
| The room, recorder and handling of each situation persist across sessions in a home | above the prior | above the prior | near or below 0 |
| Nothing persists from sessions 1–2 to 3–4 (session drift) | near the prior | near the prior | near 0 |

**Source.** CatMeows 1.0.2, [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297),
`dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`), checked by C01's `admit` digest of all
440 sorted file names and contents. The Zenodo record states CC BY-NC 4.0 for non-commercial
scientific research; this run is local, non-commercial model fitting with credit, and publishes
aggregate numbers only. No audio, file name, cat, owner or session code is published.

**Labels and meaning.** The label is the recorded situation (brushing, food, isolation), not a
vocal event, a need or an intent. The session digit is the first digit of the clip counter in
the file name. [A paper on the largest home's ten cats](https://doi.org/10.3390/ani10122390) says each situation was repeated three
times at about one-month intervals, so session digits are read as recording order. Sessions,
not dates, define order; no recording dates are available. Session digit 4 is undocumented
(5 clips) and is treated as the latest session.

**Eligibility.** C01's 439 admitted clips (one mis-coded duplicate dropped by C01's rule).

**Split (frozen).** One time-forward split, no folds.

- *Train:* every clip with session digit 1 or 2, from every home.
- *Test:* every clip with session digit 3 or 4.
- Counted before freezing, from file names only: train 300 clips, 21 cats, 11 homes; test 139
  clips, 16 cats, 8 homes. Every test home and every test cat also has training clips.
- Situation mix: train brushing / food / isolation 84 / 60 / 156 (28% / 20% / 52%); test
  43 / 32 / 64 (31% / 23% / 46%). By session digit: 1: 46 / 43 / 97; 2: 38 / 17 / 59;
  3: 43 / 32 / 59; 4: 0 / 0 / 5. Later sessions therefore differ in mix, and the prior is
  computed on the test labels from training proportions.
- Test clips per home, sorted: 78, 18, 16, 8, 7, 7, 4, 1. One home holds 56% of test clips.
- The split keeps every session block (cat × situation × session digit) whole, so repeated
  meows of one sequence never straddle it.

**Arms.** C01's features, unchanged (`experiments.c01_handle_control.read`).

- *Meow:* the vocal core from 0.5 s to 0.5 s before the end; 26 cepstral summary values plus
  log core duration.
- *Handles:* the first 0.4 s and last 0.4 s; 26 values.
- *(a) raw:* features as read.
- *(b) cat mean removed:* from every clip of a cat, train and test, subtract that cat's mean
  feature vector computed only from its own session 1–2 clips. Labels are not used for the mean.
  Test cats without session 1–2 clips would be dropped from the (b) arms and counted; there are
  none.
- *Classifier:* as C01: features standardized with the training clips' mean and SD; multinomial
  logistic regression, L2, C = 1, class weights `balanced`, tol 1e-8, max_iter 20,000. Fitted
  **once** per arm on the training clips, then applied once to the test clips. Nothing is tuned,
  so there is no validation set.

**Baseline.** Guessing in proportion to the training labels (mean macro-F1 of 2,000 draws on the
test labels) and always guessing the most frequent training label. As in C01's `priors`, the
prior reference is the larger of the two. Computed on the same test clips as each arm.

**Primary metric.** Macro-F1 pooled over all test clips. Primary contrast: Δ(b) = meow (b) −
handles (b). Uncertainty: 95% percentile interval from 10,000 bootstrap draws of the test homes
(with replacement, all 8), recomputing pooled macro-F1 from per-home confusion tables with
predictions fixed. Seed 20261221. The intervals do not include refitting variance.

**Decision rule** (on the (b) arms)

- *Supported within scope:* the meow (b) interval lies entirely above the prior reference **and**
  the Δ(b) interval lies entirely above 0.
- *Contradicted (falsifier):* the Δ(b) interval's upper bound is below 0.
- *Inconclusive:* anything else. That is not evidence for a vocal signal.

**Also reported, cannot change the verdict**

1. Secondary: the raw (a) arms, with the same intervals and Δ(a).
2. The same scores without the largest test home (removed from scoring only; the fitted models
   and predictions are unchanged; bootstrap over the other 7 homes).
3. Per-class F1, accuracy and confusion tables for each arm; test clips correct per numbered
   test home (numbered by test clip count).
4. Situation mix of train and test, as above, recounted by the harness before fitting.
5. An overlap audit: test clips whose whole waveform, or either 0.4 s handle, is sample-identical
   to a training clip's.
6. For orientation only, C01's published household-held-out scores (not recomputed).

**Budget and stop.** One scoring run with at most 2 processes and under 15 minutes. No
retuning, no second split. If a bug is found after scoring, the fix and both results are
reported, and the first result is not replaced.

**Already inspected before freezing**

- Everything C01, T-8, T-9 and #24 published on these clips, including C01's post hoc
  challenges: with random session blocks as folds, vocal 0.460 and handles 0.442; with
  households held out and each cat's mean removed (from all of that cat's clips), vocal 0.455
  and handles 0.407. The open [PR #28](https://github.com/lazarevtill/pets2human/pull/28) reports
  that the second background score also beats shuffled session blocks. These make the background
  explanation a live prediction here.
- For this plan: the counts above (clips, cats and homes per split, situation by session digit,
  test clips per home), from file names via C01's `admit`. No features were computed and no model
  was fitted on this split.

**Known limits before scoring.** Eight test homes, one with 56% of test clips, give rough
intervals. Situation and place are tied in CatMeows (isolation in an unfamiliar place), so a
background arm that recognizes the room in a later session is expected, not a surprise. The
vocal core also contains background. Session digits order sessions within a situation; whether
session 3 of brushing came after session 2 of food is not documented. A time-forward win would
show calibration within the same homes, not transfer to new homes.

## Blocker (2026-12-22)

Nothing was scored. No harness was committed, no feature was computed and no model was fitted
on this split. Only the plan above, the data check and the counts in it exist.

- *What happened:* writing `experiments/c01_time_forward.py`, the frozen pipeline with C01's
  logistic fit, was denied by the local ml-pipeline training guard. The git-ignored pipeline file
  in this worktree holds the three gate lines the run's orchestrator supplied, word for word.
  The guard's negation filter matches the word "waiting" in them ("without waiting"), so it reads
  every gate as not approved. Same cause as [#33](https://github.com/lazarevtill/pets2human/pull/33)
  and [#34](https://github.com/lazarevtill/pets2human/pull/34). Per the run's instructions the
  guard was neither switched off nor worked around.
- *Exact missing input:* a training-gate entry for this worktree that the guard accepts (Gates A,
  B and C, or the matching overrides), recorded by the user. Alternatively, the user runs the scoring step.
- *Already satisfied:* CatMeows 1.0.2 passes C01's digest (440 files, 439 admitted, 21 cats,
  11 homes). The split recount matches the plan (300 / 139 clips, 16 test cats, 8 test homes,
  no test cat without session 1–2 clips). The CC BY-NC 4.0 record allows this local,
  non-commercial use with credit.
- *Next owner:* @lazarevtill (gate entry), then the analyst implements and scores once under this
  unchanged plan.

## Handoffs and track record

- Track C01; parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit
  `1a88800`; [PR #37](https://github.com/lazarevtill/pets2human/pull/37) (draft).
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles. Checker: pending.
- Steward output: source and terms check, digest, split recount. Analyst output: none yet.
- LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md rows will be added with the result.
