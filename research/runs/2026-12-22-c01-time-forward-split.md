# Run: C01 · does a model trained on earlier sessions predict later sessions better than background?

- Status: **supported within scope** under the frozen rule, scored once on 2026-12-22 (plan frozen
  in `1a88800`, harness committed in `36b693a` before scoring; see [Results](#results-scored-once-2026-12-22)).
  Earlier status: blocked before scoring ([Blocker](#blocker-2026-12-22))
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for
  food, isolation in an unfamiliar place)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker: a second Claude agent (Opus 5.5) checked head `d5fe0209c371c961045b3ceaa0d44b897c5e55e455b402c616083feb851be79c` on 2026-12-22, not blind (see
  [Handoffs](#handoffs-and-track-record))
- Date: 2026-12-22. Runtime: Python 3.13, [pinned packages](../../experiments/c01_requirements.txt)
- Command: `python -m experiments.c01_time_forward WAV_DIR` (exact invocation under
  [Reproduce](#reproduce))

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

## Resumed and scored (2026-12-22)

Scoring was delayed because the local training guard refused the orchestrator's first override
wording, as described above. The plan text above is unchanged since `1a88800`. A second runner
agent (Claude Code, Opus 5.5) resumed this PR on 2026-12-22. It used gate lines that the guard
accepts. They record the user's instruction of that day to run this batch of tests fully
automatically. The guard was not switched off.

1. Confirmed that nothing had been scored: the branch held only the plan and the blocker note,
   with no harness, result file or score.
2. Checked the data again (metadata only): CatMeows 1.0.2 passes C01's digest, with 439 clips
   admitted and 1 dropped. The split counts match the plan exactly.
3. Committed the harness and synthetic tests in `36b693a`, before reading any feature.
4. Scored once. The first command, `python -I -m experiments.c01_time_forward`, failed on import
   because `-I` leaves the repository off the import path. It read no clip. The command under
   [Reproduce](#reproduce) then ran once, in one process, in about 16 s.

Nothing in the analysis departs from the plan.

## Results (scored once, 2026-12-22)

Aggregate output: [2026-12-22-c01-time-forward-split.json](2026-12-22-c01-time-forward-split.json).

**Verdict under the frozen rule: supported within scope.** The meow (b) interval lies above the
prior reference (0.332), and the Δ(b) interval lies above 0.

| 139 test clips (sessions 3–4), 8 test homes | Macro-F1 | 95% interval over test homes |
| --- | --- | --- |
| Meow (b), each cat's session 1–2 mean removed | 0.556 | 0.497 to 0.707 |
| Handles (b), each cat's session 1–2 mean removed | 0.437 | 0.296 to 0.512 |
| **Δ(b), meow − handles (primary)** | **0.119** | **0.045 to 0.268** |
| Meow (a), raw (secondary) | 0.612 | 0.544 to 0.694 |
| Handles (a), raw (secondary) | 0.416 | 0.268 to 0.535 |
| Δ(a) (secondary) | 0.196 | 0.119 to 0.326 |
| Prior reference: proportional guessing (majority 0.210) | 0.332 | not resampled |

**Without the largest test home** (61 clips, 7 homes; same models and predictions; prior 0.330):
meow (b) 0.624 (0.462 to 0.726), handles (b) 0.402 (0.262 to 0.532), Δ(b) 0.222 (0.129 to
0.287); Δ(a) 0.257 (0.108 to 0.350).

**Per class** (brushing / food / isolation F1, then accuracy): meow (b) 0.627 / 0.410 / 0.633,
0.568; handles (b) 0.432 / 0.234 / 0.646, 0.475; meow (a) 0.590 / 0.393 / 0.853, 0.662;
handles (a) 0.477 / 0.270 / 0.500, 0.432. Confusion tables are in the JSON.

**Test clips correct per numbered test home**

| Home | Test clips (B / F / I) | Meow (b) | Handles (b) | Meow (a) | Handles (a) |
| --- | --- | --- | --- | --- | --- |
| T01 | 78 (22 / 20 / 36) | 39 | 38 | 50 | 33 |
| T02 | 18 (11 / 0 / 7) | 9 | 4 | 11 | 3 |
| T03 | 16 (0 / 0 / 16) | 13 | 12 | 14 | 12 |
| T04 | 8 (5 / 3 / 0) | 6 | 4 | 5 | 4 |
| T05 | 7 (2 / 5 / 0) | 5 | 2 | 4 | 3 |
| T06 | 7 (1 / 1 / 5) | 5 | 4 | 5 | 3 |
| T07 | 4 (1 / 3 / 0) | 2 | 2 | 3 | 2 |
| T08 | 1 (1 / 0 / 0) | 0 | 0 | 0 | 0 |

**Controls and audits.** The harness recounted the split before fitting. Every count matches the
plan: train 300 clips (84 / 60 / 156), 21 cats, 11 homes; test 139 clips (43 / 32 / 64), 16 cats,
8 homes. No test cat lacks session 1–2 clips, so no clip left the (b) arms. Overlap audit: no
test clip is sample-identical to a training clip, and no test clip has a 0.4 s handle identical
to a training handle. For orientation only, not recomputed: on held-out households, C01 scored
vocal 0.376, background 0.394 and prior 0.325. Its post hoc version with each cat's mean removed
(using all of that cat's clips) scored 0.455 and 0.407.

**Synthetic validation, not animal evidence.** `tests/test_c01_time_forward.py` hides a tone
either in the core or in the handles of synthetic noise clips. The planted arm scores 1.0 and the
other arm under 0.6. The frozen rule then returns "supported" or "contradicted". The test also
checks that the overlap audit counts one deliberately copied later clip and that the output
contains no source identifiers (no owner or cat codes from the synthetic file names).

**Exploratory reading, after the scores (cannot change the verdict)**

- T01 is the ten-cat home whose monthly session order is documented ([S43](https://doi.org/10.3390/ani10122390)). It has 9 test cats. There the cat-mean-removed arms nearly tie (39 vs 38
  correct), while the raw meow leads (50 vs 33). Most of the (b) advantage comes from the other
  seven homes (meow 40 vs handles 28 correct, of 61). Each has one test cat. Six are one-cat
  homes, where removing the cat's mean also removes the home's mean; T07 (4 test clips) has a
  second cat with no test clips, so there the two means differ. Reading their session digits as recording
  order is an assumption, not documented (the checker raised this before scoring).
- So the primary result rests mostly on small homes whose session order is unverified. In the one
  home with documented order, the adjusted meow did not beat its background.

**Limits**

- Same homes and cats. This tests calibration over sessions within known homes, not transfer to
  new homes. C01's household-held-out question stays inconclusive.
- Eight test homes, one with 56% of the test clips and one with a single clip. A percentile
  bootstrap over so few groups can be too narrow, and the intervals leave out refitting variance.
  One split, no repeat.
- Session digits are not dates. Their order is documented for one home only.
- The core is longer than the two 0.4 s handles together and also contains background. The meow
  arm also includes log duration. A better estimate of the room from more seconds of background,
  or meow length alone, could explain part of the advantage.
- Situation is tied to place (isolation in an unfamiliar place). Labels are recorded situations,
  not vocal event types, needs or intent. Nothing here translates a meow.

**Conclusion, no stronger than the evidence.** In CatMeows, a classifier fitted on each home's
sessions 1–2 predicted the recorded situation in sessions 3–4 better from the meow than from the
clip's 0.4 s edges, under the frozen rule. This holds within the same 8 homes, with each cat's
earlier mean removed. It does not show transfer to new homes or meaning. In the one home with
documented session order, the two adjusted arms nearly tied.

**One next discriminating test.** Run an equal-length control on this split, frozen first. Cut the
meow arm to its central 0.8 s, the same length as the two handles together, and drop the duration
feature. Then compare it once with the same handles. If Δ(b) stays above 0, extra background
seconds and meow length do not explain the result. If Δ(b) falls to 0, they may. These clips are
already scored, so this control can weaken the result but cannot replicate it. Replication needs
new homes with dated sessions.

## Reproduce

From the repository root, with Python 3.13 and `experiments/c01_requirements.txt` installed.
`WAV_DIR` is the unpacked CatMeows 1.0.2 `dataset.zip`, kept outside Git:

```sh
python -m pip install -r experiments/c01_requirements.txt
python -m unittest tests.test_c01_time_forward
python -I -c "import runpy, sys; sys.path.insert(0, '.'); sys.argv = ['c01_time_forward', sys.argv[1]]; runpy.run_module('experiments.c01_time_forward', run_name='__main__')" WAV_DIR > research/runs/2026-12-22-c01-time-forward-split.json
```

`python -m experiments.c01_time_forward WAV_DIR` gives the same output without `-I`. The script
refuses any other release through C01's digest. All randomness is seeded (20261221), so a replay
should reproduce the JSON exactly. Resources: one process, about 5 s of CPU and 16 s wall time.
The committed JSON comes from the single scoring run. It was not rerun.

## Sources and permission

CatMeows 1.0.2 by Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana
Mattiello ([10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297)), `dataset.zip`
MD5 `b5fa911bcd6514e39dfef6876f747df4`. The Zenodo record specifies
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for non-commercial scientific
research. The dataset paper ([Ludovico et al. 2021](https://doi.org/10.1007/978-3-030-67835-7_20))
mentions CC BY 4.0. The narrower archive terms are applied ([S03](../../SOURCES.md#s03-catmeows)).
Subset: 439 of the 440 clips (C01's rule drops one mis-coded duplicate); `extras.zip` was not
used. Actions:
- read locally;
- cut into a core and two 0.4 s edges;
- reduced to cepstral summaries;
- hashed for the overlap audit;
- used to fit four logistic regressions locally, for non-commercial research.

Published: aggregate counts, scores and intervals per numbered test home, plus original code. Not
published: audio, file names, cat, owner or session codes, features, hashes, predictions and
models. [S43](https://doi.org/10.3390/ani10122390) (Prato-Previde and coauthors, cited only)
documents session timing for one home. [S08](https://doi.org/10.3390/ani9080543) is the
archive's second requested citation. No rights gap for this use. The undocumented session order
outside one home is a scientific gap, not a rights gap.

## Handoffs and track record

- Track C01; parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit
  `1a88800`; harness commit `36b693a`; [PR #37](https://github.com/lazarevtill/pets2human/pull/37).
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill.
  A first runner agent wrote the plan, the data check and the blocker note. A second runner agent
  re-checked the data, wrote the harness, scored once and wrote these results. The same model
  filled both roles in both runs. Checker: a second Claude agent (Opus 5.5) checked head `d5fe0209c371c961045b3ceaa0d44b897c5e55e455b402c616083feb851be79c` on 2026-12-22, not blind. It reran
  `runtests.sh` (21 modules OK), the link checker (0 broken) and the exact Reproduce command on
  the local S03 copy with the guard's gate lines in place (output byte-identical to the committed
  JSON). It also checked commit order and the unchanged frozen plan, matched every published
  number to the JSON, and matched all 974 CatMeows file names and name tokens against the added
  lines (no identifiers). It found only wording issues, fixed in place: T07 is not a one-cat home,
  the synthetic test checks for source identifiers rather than source code, and the LOG track
  row lacked #37. It could not verify that the harness predates any feature read.
- Steward output: source and terms check, digest and split recount. Analyst output: harness,
  synthetic tests, one scoring run, aggregate JSON and this record. Unresolved: an independent human or blind check.
- Independent replay or self-check: the synthetic tests pass, and the harness recount matches
  the frozen counts. A second agent of the same model replayed the scoring byte-identically, not
  blind. No independent human replay and no fresh-data replication yet.
- Links: [contribution log](../../LOG.md#contributions), [source-use row](../../SOURCES.md#use-log)
  and [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: qualifies C01
  within the same homes; no translation claim.
