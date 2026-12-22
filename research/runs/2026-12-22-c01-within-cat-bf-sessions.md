# Run: within one cat, do brushing and food meows match their own situation across sessions?

- Status: **inconclusive** (plan frozen in `7c8f27f`, code and power in `cfa335f`, scored once).
  The plan and the pre-score power section below are as committed before scoring. The result
  commit edited the Commands line after scoring; that edit was undone and is now
  [post-score note 1](#notes-added-after-scoring).
- Species and scope: cats; CatMeows 1.0.2, brushing (B) and waiting-for-food (F) clips of the
  cats that have both situations in one session number and another B or F block in a different one
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst for this test; a second Claude agent
  (Opus 5.5) checked it, not blind (see [Handoffs](#handoffs-and-track-record))
- Track: C01. Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1). Borrows the
  whitener and the block design of [T-9, PR #9](https://github.com/lazarevtill/pets2human/pull/9)
- Date: 2026-12-22. Runtime: Python 3.13, numpy 2.3.5, scipy 1.16.3
- Commands (added with the code commit, before scoring; run from the repository root):
  `python -I -m experiments.c01_within_cat_bf WAV_DIR --power` (file names only) and
  `python -I -m experiments.c01_within_cat_bf WAV_DIR` (the single scored run).
  Tests: `python -m unittest tests.test_c01_within_cat_bf`

## Question

Within one cat, does a block of brushing or food meows from one session match the **same
situation** in a different session better than the **other situation**, and better than the
0.4 s non-vocal handles of the same clips do?

**Claim under test.** A cat's brushing meows differ from its food meows in a way that recurs
from one session to another and is not carried by the edge background. This is about recorded
situation labels only. It says nothing about meaning, intent or what a listener should infer.

**Why this test.** [C01](2026-12-21-c01-household-handle-control.md) asked the same question
across homes and was inconclusive; a repeat would need [about 57 homes](2026-12-21-c01-homes-needed.md).
[T-9](2026-12-21-cat-identity-one-household.md) found that cats in one home are recognizable
by their meows, so an across-home test mixes cat identity with situation. Comparing a cat only
with itself removes identity, home, owner, breed, sex and headset model. The two target blocks
always share one session number, so anything common to that session cancels between them; the
anchor always comes from a different session number.

## Source and terms

CatMeows 1.0.2 by Ludovico, Presti, Cannas, Battini and Mattiello,
[10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip`, MD5
`b5fa911bcd6514e39dfef6876f747df4` (checked on the local copy). The Zenodo record states
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for scientific research and
non-commercial purposes; the [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20)
says CC BY 4.0. This run follows the stricter record, see [S03](../../SOURCES.md#s03-catmeows).
Use: local, non-commercial reading and feature extraction; only aggregate numbers are published.

Admission reuses `c01_handle_control.admit`: 440 files with a fixed content hash, the one
mis-coded duplicate dropped, 439 clips, 21 cats, 11 homes.

## Units and eligibility

- **Block:** one cat, one situation (B or F), one session number (the first digit of the clip
  number). Isolation (I) clips are never scored; they only enter the whitener from other homes.
- **Pair:** a cat and session number with both a B block and an F block.
- **Triplet (primary):** an anchor block (situation s, session u) of a cat, plus that cat's pair
  at a session v ≠ u. Every such triplet is scored.
- **Square (secondary):** a cat with pairs at two session numbers u ≠ v.

File-name recount, the only data inspected for this question: 68 B or F blocks in 20 cats.
**65 triplets from 11 cats in 7 homes** (one home has 5 of these cats, each other home 1);
triplets per cat 12, 12, 12, 6, 6, 6, 6, 2, 1, 1, 1; 176 clips; 22 pairs.
**13 squares from 7 cats in 5 homes.**

**Stop rule.** The script recounts from file names before reading any audio. If fewer than 4
homes contain a triplet, it stops and reports the test as underpowered, unscored.

## Measurement (nothing tuned)

- **Features:** `c01_handle_control.read`, unchanged. *Meow arm:* C01 cepstral summary of the
  core (from 0.5 s after the start to 0.5 s before the end): mean and population SD over 25 ms
  frames of 13 cepstral coefficients, plus log core duration, 27 features. Unlike T-9, the mean of
  coefficient 0 (level) stays in, as in C01. *Handles arm:* the same summary over the first and
  last 0.4 s, 26 features.
- **Whitening, leave one home out:** for each scored home and arm, `cat_identity_one_household.whitener`
  is estimated on all clips (B, F and I) of the other 10 homes, centred on each cat. Nothing is
  estimated from the scored home.
- **Block vector:** the mean over the block's clips of x·W. Each cat's block vectors are then
  centred on that cat's unweighted average over its own B and F blocks. This uses no labels and
  does not change under the null shuffles. No model is fitted.
- **Similarity:** dot product of block vectors.

## Primary statistic

A triplet is correct if sim(anchor, same-situation block at v) > sim(anchor, other block at v);
a tie (|difference| < 1e-9) counts 0.5. **Triplet accuracy** averages triplets within a cat, then
cats within a home, then the homes with equal weight. Chance is 0.5. Three arms: meow, handles,
and their difference (meow minus handles, same weights).

**Null.** Within each pair, swap the B and F labels with probability 1/2, independently between
pairs; a block without a partner in its session keeps its label. 22 pairs give 2^22 patterns,
more than 20,000, so the score uses the true labels plus 20,000 random patterns from
`numpy.random.default_rng(20261221)`, the same patterns for both arms. p is the share of the
20,001 scoring at least the observed value. (With 20,000 or fewer patterns the script enumerates
them all.) p_meow tests meow accuracy above 0.5; p_diff tests the difference above 0; both
one-sided. **Primary p = max(p_meow, p_diff)**, an intersection-union test. p_meow is exact if B
and F blocks of a cat and session are exchangeable when no situation cue exists. p_diff is not
exact when both arms carry a cue; the power simulation includes that case.

**Interval.** Delete-one-home jackknife, t with 6 degrees of freedom, clipped to [0, 1] for
accuracies and [−1, 1] for the difference. The range of estimates dropping one home is also reported.

## Decision rule and falsifier

- **Supported within scope:** p_meow ≤ 0.05 and p_diff ≤ 0.05.
- **Contradicted (falsifier):** primary p > 0.05 and either the meow interval's upper bound is
  below 0.75, or the difference interval's upper bound is below 0.
- **Inconclusive:** anything else.

This is one primary test. A supported result would say "within these cats, brushing and food
meows differ recurrently beyond the edge background", not that the meow means anything.

## Power, method frozen here

Synthetic block means at the real counts (11 cats, 7 homes, real clips per block), already in
whitened units: clip noise SD 1 per feature, a random offset per cat, and a cat's B and F means
apart by d along a random unit direction of its own. d is 0, 0.5 and 1 clip-level within-cat SD
in the meow arm and 0 in the handles arm; 27 and 26 features. Each of the three rows is run
without session noise and with an extra offset per block of SD 0.5 per feature. One rival row
puts the same 1 SD cue in both arms. 1,000 synthetic studies per row, 2,000 null patterns each
(not 20,000), seed 20261221. Reported: mean meow accuracy, share with p_meow ≤ 0.05, and the share
supported, contradicted and inconclusive under the rule above. The table is added to this record
before scoring and cannot change the rule.

### Power, computed before scoring

Computed at the code commit from file-name counts only, before any audio was read for this test
(`--power`, about 25 s). 1,000 synthetic studies per row, 2,000 null patterns each.

| Synthetic truth | Mean meow accuracy | p_meow ≤ 0.05 | Supported | Contradicted | Inconclusive |
| --- | --- | --- | --- | --- | --- |
| No cue | 0.560 | 7.5% | 2.2% | 15.1% | 82.7% |
| Meow cue 0.5 SD | 0.571 | 9.7% | 2.7% | 11.6% | 85.7% |
| Meow cue 1 SD | 0.615 | 20.8% | 8.0% | 4.4% | 87.6% |
| No cue, session noise 0.5 | 0.536 | 5.6% | 1.8% | 25.2% | 73.0% |
| Meow cue 0.5 SD, session noise 0.5 | 0.545 | 6.9% | 1.9% | 22.8% | 75.3% |
| Meow cue 1 SD, session noise 0.5 | 0.575 | 14.0% | 4.7% | 15.7% | 79.6% |
| Same 1 SD cue in both arms | 0.615 | 21.4% | 3.5% | 4.3% | 92.2% |
| *Added:* meow cue 2 SD | 0.744 | 64.1% | 42.7% | 0.2% | 57.1% |
| *Added:* meow cue 3 SD | 0.868 | 97.0% | 80.3% | 0% | 19.7% |

**What this means before scoring.**

- **The test is badly underpowered for the planned effect sizes.** A 1 SD cue is called
  supported in 8% of studies, 0.5 SD in 3%. About 80% power needs a 3 SD cue, a true meow
  accuracy near 0.87. The most likely outcome is inconclusive whatever the truth.
- **Correction to the plan.** The sentence "unequal block sizes ... are handled by the label-swap
  null" is wrong for the meow arm alone. Block means with fewer clips are noisier, swapping labels
  does not move clips, and the real clip counts are not balanced between B and F. With no cue,
  the meow accuracy averages 0.56 (0.54 with session noise) instead of 0.50, and p_meow ≤ 0.05
  in 7.5% of studies. With every block set to 3 clips the same simulation gives 0.497 and 4.3%.
  Both arms use the same blocks, so the bias cancels in the difference: the full rule was called
  supported in at most 2.2% of no-cue studies and 3.5% of studies with the same cue in both arms.
  **The rule is unchanged.** Read the meow estimate against 0.54 to 0.56, not 0.50, and treat
  p_meow alone as slightly liberal.
- The two 2 SD and 3 SD rows were added after the first seven were seen and before any audio was
  read, to locate the power curve. They cannot change the rule.

## Also reported, cannot change the verdict

1. Handles arm on its own: accuracy, interval and p. A small p means the edge background tells
   the two situations apart within a cat.
2. **Squares:** correct if (a_B − a_F)·(b_B − b_F) > 0, with a the session-u blocks and b the
   session-v blocks; same weights, null patterns and jackknife (5 homes, t with 4 degrees of freedom).
3. Counts of clips, blocks, pairs, triplets, cats and homes, and the number of null patterns.

## Rival explanations

| Explanation | Meow | Handles | Difference |
| --- | --- | --- | --- |
| A recurring within-cat difference between brushing and food meows | above 0.5 | near 0.5 | above 0 |
| Room or activity background (brush sounds, bowl, kitchen) | above 0.5 | above 0.5 | near 0 |
| Brush or handling noise that overlaps the meow more than the edges | above 0.5 | near 0.5 | above 0 |
| Level or gain set per situation | above 0.5 | above 0.5 | near 0 |
| Session or day artefacts | 0.5 | 0.5 | 0 |

The design cannot separate the first and third rows: a pass would be worded as a vocal-segment
difference that includes any noise overlapping the meow. Unequal block sizes and noise levels are
handled by the label-swap null, which keeps every block's clips together.

## Already inspected

- File-name counts above. No audio was opened for this question.
- These clips were scored for situation across homes in C01 (vocal 0.376, handles 0.394 macro-F1)
  and, post hoc there and again in the [PR #24 amendment](2026-12-21-c01-homes-needed.md), with each
  cat's mean removed (vocal 0.455, handles 0.407). Those numbers motivated this test and are not
  evidence for it. T-9's identity results on ten of these cats were read.
- No acoustic measure has been computed by cat and situation for this question.

## Outputs and privacy

The JSON record holds counts, accuracies, intervals, p-values and the power table only. No file
names, cat or owner codes, per-cat values, features, predictions, models or audio are published.

## Results, scored once on 2026-12-22

Scored at `cfa335f` with seed 20261221 and 20,001 label patterns (the true labels plus 20,000
draws). About 3 s on one process. Counts matched the plan: 439 clips admitted, 68 B or F blocks,
22 pairs; **65 triplets from 11 cats in 7 homes**, 176 clips; 13 squares from 7 cats in 5 homes.
Aggregates: [JSON](2026-12-22-c01-within-cat-bf-sessions.json).

**Verdict: inconclusive under the frozen rule.** Primary p = max(0.057, 0.346) = 0.346, so not
supported; the meow interval reaches 0.963 and the difference interval reaches 0.598, so not
contradicted.

| Triplets (primary) | Accuracy | 95% interval, home jackknife, t 6 df | Dropping one home | One-sided p |
| --- | --- | --- | --- | --- |
| Meow | 0.660 | 0.356 to 0.963 | 0.603 to 0.769 | 0.057 |
| Handles | 0.557 | 0.335 to 0.779 | 0.483 to 0.594 | 0.309 |
| Meow minus handles | 0.102 | −0.393 to 0.598 | 0.036 to 0.286 | 0.346 |

Chance is 0.50, but the pre-score simulation puts the no-cue meow average at 0.54 to 0.56 for these
block sizes, so the meow estimate is 0.10 to 0.12 above what the structure alone gives. The intervals
are wide because 6 of the 7 homes hold one cat each, so each of those cats weighs as much as the
five cats of the largest home, and 4 cats contribute only one or two triplets. The power table predicted this: a 1 SD cue would have been called supported 8% of
the time.

**Secondary, squares (cannot change the verdict; p uncorrected).**

| Squares | Accuracy | 95% interval, home jackknife, t 4 df | Dropping one home | One-sided p |
| --- | --- | --- | --- | --- |
| Meow | 1.000 | 1.000 to 1.000 (degenerate) | 1.000 to 1.000 | 0.001 |
| Handles | 0.533 | 0.061 to 1.000 | 0.417 to 0.667 | 0.447 |
| Meow minus handles | 0.467 | −0.005 to 0.939 | 0.333 to 0.583 | 0.014 |

All 13 squares point the right way: in each of the 7 cats with both situations in two session
numbers, the brushing-minus-food difference of the meow in one session points the same way as in
the other. The handles do so about half the time. Post hoc reading, not part of the rule:

- The 13 squares hold only 10 independent comparisons (a cat with three paired sessions gives
  three squares, two of them independent). All 10 agreeing has chance 2^−10 ≈ 0.001 under the
  label-swap null, which matches the permutation p.
- Unlike the triplets, a square does not depend on the centring or on block size: each session's
  B − F difference changes sign when its labels swap, so its p for the meow arm is exact under that
  null. The jackknife interval is degenerate because every home scored 1; it says nothing about
  uncertainty.
- This is the strongest pattern in the run, found in a secondary analysis on 7 cats. It is a
  reason to make the square test primary next time, not a finding.

**Controls.** The edges did not detectably separate brushing from food within a cat across
sessions (handles p = 0.31 for triplets, 0.45 for squares). The handles arm has low power
(intervals 0.335 to 0.779 and 0.061 to 1.000), so this does not rule out a room or activity
background that also fills the edges. Only the secondary square difference (p = 0.014,
uncorrected) argues against such background explaining the meow squares. Background that
overlaps only the meow, such as brush sounds during the call, is not excluded.

**Self-check, after scoring.** A loop implementation written from the plan's wording in
`tests/test_c01_within_cat_bf.py` (`python -m tests.test_c01_within_cat_bf --replay WAV_DIR`)
reproduced the triplet accuracies (0.65952 meow, 0.55714 handles) and square accuracies (1.0,
0.53333) from the same block vectors. It reuses the module's features and whitening, so it checks
design, scoring and weighting, not feature extraction. The unit tests check the swap shortcut
against relabelled loops for all 16 patterns of a toy design. The same agent wrote both: this is a
self-check, not an independent replay.

**Second-agent check, after scoring.** A second Claude agent (Opus 5.5) checked head `342b1e8` on
2026-12-22. It was not blind: it read the PR. It reran the scored run, `--power` and `--replay`
from the local clips and matched the committed JSON exactly. Its own reimplementation reused only
C01's `admit` and `read`. Whitening, block means, centring, triplets, squares, weights and the
jackknife were rewritten, and they matched every estimate, interval and range to 5 decimals.
Its own label-swap null (seed 777, 3,000 draws) gave p_meow 0.058 and p_diff 0.339. Result: pass
with minor issues, which were fixed in the notes below.

## Notes added after scoring

Dated 2026-12-22 and written after scoring. None changes the rule, a scored number or the verdict.

1. **Commands (amendment).** The frozen commands use `python -I -m`. With `-I`, Python leaves the
   current directory off `sys.path`, so `experiments` cannot be imported from the repository
   root and that form fails. The runs here used `python -I` with the repository root put on
   `sys.path` through `runpy`, which runs the same module code. To reproduce, run
   `python -m experiments.c01_within_cat_bf WAV_DIR --power` and
   `python -m experiments.c01_within_cat_bf WAV_DIR` from the repository root. The result commit
   first made this change by editing the Commands line. The cleanup restored that line and moved
   the change here.
2. **Equal-block figure not reproduced.** The pre-score sentence "With every block set to 3 clips
   the same simulation gives 0.497 and 4.3%" came from a call that was not committed, and its
   seed is not known. The committed `simulate()` with every block at 3 clips, on the no-cue row
   and that row's seed 0, gives a mean meow accuracy of 0.501. It gives p_meow ≤ 0.05 in 6.1% of
   1,000 studies. The checker's seeds 0 to 3 gave 0.499 to 0.502 and 4.4% to 6.1%. Equal blocks
   do remove the shift in mean accuracy, from 0.56 to 0.50. With 1,000 studies (standard error
   about 0.8 points), how much of the real-size 7.5% comes from block sizes is not resolved.
   Reproduce (file names only, about 20 s):
   `python -c "import sys, numpy as np; from experiments import c01_within_cat_bf as s; r, _ = s.admit(sys.argv[1]); b, p, t, _ = s.design(r); print(s.simulate(b, np.full(len(b), 3), t, len(p), s.POWER_ROWS[0], 1000, 2000, 0))" WAV_DIR`
3. **Session number is an assumption.** The plan's "Why this test" says that whatever two
   same-number B and F blocks share cancels between them. That needs them to come from one
   session or day. CatMeows does not document this.
   [T-9](2026-12-21-cat-identity-one-household.md) says only that same-number sessions "may share
   a day and a headset fitting". If they were recorded apart, day artefacts would not cancel
   and could act like a situation cue. The inconclusive verdict does not depend on this.
4. **Wording.** The Controls paragraph above used to say the edge background "is not what lifts
   the meow numbers". That reading ignored the handles arm's low power, and the paragraph was
   reworded. The checker field and the replay status in this record, the PR, [LOG](../../LOG.md)
   and [DISCOVERY_REVIEWS](../../DISCOVERY_REVIEWS.md) were updated.

## Limits

- 11 cats in 7 homes, one home holding 5 of them; the primary test could only detect a large
  effect (80% power near a 3 SD cue, meow accuracy about 0.87).
- The same clips were used by C01, T-8, T-9 and the PR #24 amendment; C01's cat-mean-removed
  result motivated this test. This is a reanalysis of one dataset, not a replication.
- The meow arm keeps level and duration, so a difference in loudness or length counts as a meow
  difference. Brush or handling sounds under the call, posture and arousal are not separated.
- The whitener includes situation differences between other cats, which may shrink some of the
  directions that carry situation.
- Situation labels only. Nothing here says what a meow means or what the cat wants.

## Next discriminating test

Make the square test primary (meow and handles arms, label-swap null with exact p) and freeze it
before recording or obtaining new cats with brushing and waiting-for-food sessions on at least two
separate days each. If their B − F differences again agree across sessions while the handles do
not, the pattern is a recurrent within-cat difference; if they agree at chance, these 7 cats were
a fluctuation. CatMeows has no further B and F squares. Brushing-versus-isolation squares in the
same cats are possible now, but they are weaker because isolation was recorded in another place.

## Sources and permission

CatMeows 1.0.2 by Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana
Mattiello, [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297),
`dataset.zip` MD5 `b5fa911bcd6514e39dfef6876f747df4`. Terms: the Zenodo record's
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for scientific research and
non-commercial purposes, stricter than the paper's CC BY 4.0; cited as Ludovico et al.,
[CatMeows: A Publicly-Available Dataset of Cat Vocalizations](https://doi.org/10.1007/978-3-030-67835-7_20),
2021, per [S03](../../SOURCES.md#s03-catmeows). Subset: all 439 admitted clips were read locally;
the 176 B and F clips of the 11 triplet cats were scored, and all 439 informed the
leave-one-home-out whitening. Actions: cutting, cepstral summaries, averaging and comparisons, non-commercial, on
this machine. Published: original code, counts, accuracies, intervals, p-values and a synthetic
power table. Not published: audio, file names, cat or owner codes, per-cat or per-home values,
features or block vectors. No new recordings, interventions or playback. Prior results of C01,
PR #24 and T-9 are this project's own. No other external inputs. No gap found for this use.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit and verified PR: C01; parent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan `7c8f27fa42cf11fce6ac4d4e8be50933d3261b9988958cf9fbc642426f763d44`;
  code and power `cfa335fbd6f9819668e4884c450efbe1735f3aec3f41329b0a9bc326cc7ca7ee`;
  [PR #30](https://github.com/lazarevtill/pets2human/pull/30)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst (one agent, three roles). Checker: a second Claude agent
  (Opus 5.5) checked head `342b1e8` on 2026-12-22. It was not blind (it read the PR), and its
  result was pass with minor issues
- Output from each role and unresolved responsibility: steward checked version, hash, terms and
  file-name counts; analyst froze the plan, computed power from counts, scored once and wrote this
  record. The checker checked the commit order and that the frozen rule was unchanged. It also
  ran the test suite and the link checker, and the scored, `--power` and `--replay` runs, all of
  which matched the JSON exactly. Its reimplementation of the scoring matched to 5 decimals, and
  it checked the published files for private data. Fixed in the cleanup:
  the restored Commands line, the unreproduced equal-block figure, the Controls wording, the
  session-number assumption and this checker field. Unresolved: a blind replay by an agent given
  only the plan; new cats
- Independent replay or self-check: self-check (loop implementation) and a non-blind second-agent
  reimplementation that reused C01's feature code; no new cats
- Links to contribution log, source-use row and proposed discovery impact: [LOG](../../LOG.md),
  [use log](../../SOURCES.md#use-log), [discovery reviews](../../DISCOVERY_REVIEWS.md): no discovery
  changed
