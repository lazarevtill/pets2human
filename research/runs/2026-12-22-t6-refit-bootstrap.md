# Run: DogSpeak · do fixed-prediction dog-bootstrap intervals understate uncertainty?

- Status: **understates, under the frozen rule, for the gap** (gap ratio 1.60 to 1.66 in all three seeds against
  the pre-registered fold draw, 1.66 to 2.08 against matching fold draws; held-out ratios 1.34 to 1.42 fall between
  the thresholds). The factor is not a bound in either direction: duplicated dogs may inflate it, and the fixed width
  it divides by depends on the fold draw. Plan frozen in `fb52a7b` before any model was fitted for this run; code in
  `1ac7ce2`; scored once. [Results](#results-2026-12-22)
- Species and scope: dogs; DogSpeak only; the T-6 sample, features and classifier. A methods check of
  how the project computes intervals. Breed is dataset metadata, not situation, meaning or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  acts as track owner, data steward and analyst
- Date: 2026-12-22. Python 3.13, [pinned packages](../../experiments/dogspeak_requirements.txt)
- Command (after the code commit): `python -m experiments.t6_refit_bootstrap DIR`, DIR = the local S01 folder
  used by T-6, outside Git

## Plan, frozen before any model was fitted

**Question.** T-6, C01, T-9 and D01 report 95% intervals by resampling animals, homes or dates while the
held-out predictions stay fixed. Those intervals leave out the variation that comes from training on a
different set of animals. T-6 names this as a limit. How much wider does a T-6 interval get when every
resample is refitted?

**Claim under test.** *On T-6's data, fixed-prediction dog-bootstrap intervals understate the uncertainty of
held-out macro-F1 and of the random-minus-held-out gap by at least half (width ratio at least 1.5).*

**Why it matters.** Every supported or contradicted verdict in the project leans on one of these intervals.
If they are too narrow, verdicts near a decision threshold may be wrong. If they are about right, the T-6 and
C01 caveat can be narrowed and future runs can keep the cheaper method.

**Data, version and terms.** [S01 DogSpeak](../../SOURCES.md#source-ledger), revision
`34c9047dcff6744700ce772d6acb313884ba8b14`, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/),
used under the owner's [S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse): local, non-commercial
analysis and training, aggregates and original code only. The published sources do not document permission
from the owners of the YouTube and TikTok videos the clips were cut from; that gap stays open.

**Eligibility.** Exactly T-6's sample, from T-6's unchanged `sample`, `admit` and `features`: 126 dogs with
20 usable clips each, 2,520 clips. The reader checks the pinned metadata and the SHA-256 of every candidate clip
before decoding. Counts confirmed on 2026-12-22 before this plan (counts only, no model): 126 dogs, 2,520 clips;
dogs by breed (female / male): chihuahua 9 / 11, German shepherd 9 / 17, husky 16 / 8, pitbull 13 / 12, shiba
inu 14 / 17. Features: T-6's 41 values per clip.

**Classifier.** T-6's: standardize on the training folds, multinomial logistic regression, L2, C = 1,
balanced class weights, `max_iter` 5000. Nothing is tuned.

**Fixed arm (the project standard).** One fold draw, seed 20261221, through T-6's unchanged `arms`: five dog
folds balanced over breed × sex for the held-out arm, and each dog's clips dealt four per fold for the
random arm. This is the first of T-6's 20 draws. Pool counts over the 2,520 clips. Then 2,000 resamples of
dogs within breed (multinomial, seed 20261221), reweighting the stored per-dog confusion counts. Report the
95% percentile interval of held-out macro-F1 and of the gap (random − held out) with the same resampled dogs.

**Refit arm.** For each of seeds 20261221, 20261222 and 20261223, 500 resamples. Resample *b* uses child *b*
of `numpy.random.SeedSequence(seed).spawn(500)`, so the result does not depend on the number of workers.

1. Draw dogs with replacement within each breed, as many as the breed has.
2. Each drawn copy is a separate pseudo-dog, but copies of one original dog always go to the same fold.
   Held-out arm: T-6's `dog_folds` deals the distinct drawn dogs into five folds balanced over breed × sex,
   and every copy takes its original's fold. Random arm: each distinct drawn dog's 20 clips are dealt four per
   fold once, and every copy reuses that dealing, so an identical clip is never in training and test at once.
3. Fit five models per arm on the resampled clips, predict the held-out fold, pool confusion counts over all
   resampled clips, and compute macro-F1 for each arm and the gap.

The refit interval is the 95% percentile interval of the 500 values.

**Primary metric.** Width ratio = refit interval width ÷ fixed interval width, for held-out macro-F1 and for
the gap, for each of the three refit seeds (six ratios). The fixed width is the seed 20261221 width in all
three.

**Decision rule**

- *Standard adequate (claim falsified):* all six ratios ≤ 1.25. The T-6 and C01 limit "intervals leave out
  the variation from training" can then be narrowed to "by at most a quarter, on T-6's data".
- *Understates (claim supported within scope):* for at least one quantity, the ratio is ≥ 1.5 in at least two
  of the three seeds. The record then flags the fixed-prediction intervals in C01, T-6, T-9 and D01 as too narrow
  by about that factor, measured on T-6 only.
- *Inconclusive:* anything else.

**Also reported, whatever they show; none changes the verdict**

1. Point estimates of the fixed draw (held-out and random macro-F1, gap), and the mean and median of each
   refit distribution. A refit centre below the fixed score shows how much the duplicates cost.
2. The ratio of standard deviations, refit over fixed, for both quantities and seeds; less noisy than percentile widths.
3. Fixed-arm widths for fold draws 20261222 and 20261223 (bootstrap seed 20261221), and the six ratios against
   the fixed width of the matching seed. This shows how much the denominator depends on the fold draw.
4. Monte Carlo spread: the three seeds' ratios side by side. Resample counts were set before any score.
5. Wall-clock time and worker count.

**Rival explanations**

- *Fewer distinct training dogs, not training variation.* A bootstrap resample holds about 63% distinct dogs,
  so a refit model learns from fewer dogs than the original. That can lower and spread the refit scores even if
  training on a fresh sample of 126 dogs would not. Check 1 shows the size of the shift; the ratio is then an
  upper bound on what refitting adds.
- *Fold-draw variation.* The refit arm redraws the folds; the fixed arm keeps one. T-6's 20 draws moved
  held-out macro-F1 only between 0.421 and 0.440, so this alone should add little.
- *Monte Carlo noise* in 500-resample percentile widths, a few percent; check 4 and three seeds show it.
- *Scope.* The ratio is measured on T-6's 126 dogs and model. C01 has 11 homes, T-9 one home and D01 a few dates;
  their ratios may differ. A flag for them is a warning, not a measurement.

**Data already inspected (honest list)**

- T-6's published results: held-out macro-F1 0.431 (0.395–0.466), random 0.499 (0.461–0.536), gap 0.068
  (0.056–0.082), held-out fold-draw range 0.421–0.440. Those intervals were averaged over 20 fold draws; this run's
  fixed arm uses one draw, whose separate score has not been seen.
- The counts audit above (no model, no score).
- C01's [homes-needed record](2026-12-21-c01-homes-needed.md): leaving out one home and refitting gave a spread
  of 0.46 against 0.26 without refitting. That hints the answer here may be "understates", on a different design.
- Timing of the classifier on random synthetic numbers of the same shape (about 0.02 s per fit). No real data.

**Budget and stop.** About 15,000 logistic fits plus 20 for the fixed arms, at most two worker processes,
target under 10 minutes of wall time. One scoring run. If it crashes for a technical reason, fix the code,
record the failure and rerun the same plan; resample counts, seeds and rules do not change after any score is
seen. Output: aggregate counts, scores and intervals only, in
[2026-12-22-t6-refit-bootstrap.json](2026-12-22-t6-refit-bootstrap.json). No file names, dog IDs, features,
predictions or models.

## Results, 2026-12-22

**Refitting every resample widened the interval of the random-minus-held-out gap by a factor of 1.60 to 1.66,
and the interval of held-out macro-F1 by 1.34 to 1.42, against the pre-registered fold draw. Under the frozen rule the
standard understates, through the gap. These factors are not bounds. The refit resamples scored a larger gap (0.103
against 0.069), which suggests that training on fewer distinct dogs, about 63% per resample, adds to the widening. The
fixed width in the denominator also moves with the fold draw. Against the matching fold draw the gap ratios are 1.66 to
2.08, so the pre-registered 1.6 is the lowest reading.**

Scored once at code commit `1ac7ce2`, Python 3.13, numpy 2.3.5, scikit-learn 1.7.2, two worker processes.
Wall time 23 min 35 s for scoring (23 min 48 s for the process), 8 min 26 s of user CPU, on a laptop shared with other runs (load average about 300 on
8 cores), so the 10-minute target was missed through load, not work. [Output](2026-12-22-t6-refit-bootstrap.json),
SHA-256 `8c89f038f15cbe32cf5c2cb8d038ba4af18a10c103d5dc577c1278e059b86762`. 126 dogs, 2,520 clips; breeds as in the plan.

**Fixed arm (seed 20261221, one fold draw, 2,000 dog resamples within breed)**

| Quantity | Score | 95% interval | Width |
| --- | --- | --- | --- |
| Held-out macro-F1 | 0.4275 | 0.391 to 0.464 | 0.0734 |
| Random-split macro-F1 | 0.4965 | | |
| Gap, random − held out | 0.0690 | 0.0495 to 0.0895 | 0.0400 |

**Refit arm (500 resamples per seed) and the primary width ratios**

| Seed | Held-out mean (95% interval) | Width ratio | Gap mean (95% interval) | Width ratio |
| --- | --- | --- | --- | --- |
| 20261221 | 0.399 (0.345 to 0.449) | **1.42** | 0.103 (0.073 to 0.139) | **1.66** |
| 20261222 | 0.399 (0.349 to 0.447) | **1.34** | 0.103 (0.072 to 0.136) | **1.60** |
| 20261223 | 0.399 (0.349 to 0.449) | **1.37** | 0.104 (0.074 to 0.140) | **1.65** |

Verdict: the gap ratio is at least 1.5 in all three seeds, so **understates**. The held-out ratio alone lies between
the two thresholds in every seed.

**Checks named in the plan**

1. *Centres.* The refit distributions sit 0.029 below the fixed held-out score and 0.034 above the fixed gap. The random
   arm barely moved (about 0.50 in both), so the shift comes from the held-out arm, which learns from fewer distinct dogs.
   This is the plan's first rival explanation. The ratios include it, so on this count they may overstate the variation
   that training on a fresh sample of 126 dogs would add. The plan called the ratio an upper bound on this count alone;
   check 3 pulls the other way, so it is not one.
2. *Standard-deviation ratios* agree with the width ratios: 1.40 to 1.41 for held-out macro-F1, 1.60 to 1.70 for the gap.
3. *Denominator.* Fixed widths for fold draws 20261222 and 20261223 were 0.0749 and 0.0721 (held out) and 0.0367 and
   0.0318 (gap), with gaps of 0.070 and 0.055. Against the fixed arm of the matching seed the ratios are 1.31 to 1.42
   (held out) and 1.66 to 2.08 (gap). The fixed gap width depends on the fold draw more than the held-out width does.
   The pre-registered draw, seed 20261221, has the widest fixed gap interval of the three (0.0400). The mean refit width
   over the mean fixed width is about 1.81 for the gap and 1.38 for held out.
4. *Monte Carlo spread.* The three seeds' ratios differ by at most 0.09 (held out) and 0.06 (gap).
5. *Time* as above.

**Exploratory, after seeing the results.** None of this changes the verdict.

- *T-6's verdict survives.* Stretching T-6's published intervals around its point estimates by these factors gives
  roughly 0.38 to 0.48 for held-out macro-F1 and 0.048 to 0.091 for the gap. The held-out interval stays far above the
  shuffled-label 0.200, and the gap interval stays above 0. The stretched gap interval (width about 0.043) is still about a
  third narrower than every refit gap interval (widths 0.064 to 0.067), so the stretch understates the refit spread. The
  refit intervals themselves lead to the same answer: held out 0.345 to 0.449 (seed 20261221, the widest), and gap intervals
  whose envelope across the three seeds is 0.072 to 0.140 (the widest single interval is 0.073 to 0.139, seed 20261221).
  T-6 averaged 20 fold draws, which this run did not repeat. Its published gap interval (0.056 to 0.082, width 0.026) is
  narrower than this run's single-draw fixed interval, and the refit gap intervals are about 2.5 times as wide as it. That
  crude comparison mixes methods and centres. The factor for T-6's published intervals is unmeasured and may be larger than
  1.6.
- *Part of the gap ratio is the fold draw.* Each refit resample draws new folds. T-6's 20 fold draws spread the gap over
  0.055 to 0.085, and the three fixed draws here gave 0.069, 0.070 and 0.055. From that range alone, a fresh fold draw
  may add roughly a quarter to the fixed gap width (a width ratio of about 1.25). It does not account for the full 1.6.
  Arithmetic, written out in the cleanup: a range of 0.030 over 20 draws is about 3.7 to 4 standard deviations, so a
  fold-draw SD of 0.0075 to 0.008. Added in quadrature to the fixed gap SD (0.0103) it gives a width ratio of 1.24 to
  1.27. This assumes the two sources are independent and roughly normal.
- *Where the flag applies.* The rule asks this record to flag the fixed-prediction intervals of C01, T-6, T-9 and D01.
  C01 and T-6 resample fitted predictions, so the flag fits them. T-9 states that nothing is fitted to the test cats and
  uses leave-one-cat-out intervals. D01's detectors have no fitted parameters. For those two this run measures nothing
  directly. C01 is inconclusive, and a wider interval keeps it so.

**Flag for later readers, as the frozen rule requires.** Fixed-prediction intervals in C01, T-6, T-9 and D01 may be too
narrow. On T-6's data, against the pre-registered fold draw, the factor is about 1.4 for a held-out score and about 1.6 for
a random-minus-held-out gap. Against the matching fold draw it is 1.31 to 1.42 for held out and 1.66 to 2.08 for the gap.
Duplicated dogs in the refit resamples may inflate these factors. The factor for T-6's published intervals, which averaged
20 fold draws, is unmeasured and may be larger. This was measured on one dataset and model, and for T-9 and D01 it is a
warning rather than a measurement.

## Limits

- One dataset, one classifier, one feature set, 126 dogs. Ratios for 11 homes (C01) or a few dates (D01) may differ.
- The refit bootstrap mixes three things: training on other dogs, fewer distinct training dogs, and a new fold draw.
  This run cannot separate them. The second and third may inflate the factors, while the fixed width they divide by
  depends on the fold draw, which moves them either way (gap 1.60 to 2.08 across the denominators measured here), so 1.4 and 1.6 are not bounds for the first.
- Percentile widths from 500 resamples carry Monte Carlo error. Three seeds agree to within 0.09.
- The fixed arm used one fold draw; T-6's published intervals averaged 20 and are narrower, so the factor for them is
  unmeasured.
- Breed is metadata. Nothing here concerns situation, meaning or feeling.

**What it means for the translator goal.** For DogSpeak, an interval that holds the model fixed and resamples dogs
looks narrower than one that also retrains. Verdicts near a threshold should either refit or state the factor.
T-6's own verdict holds either way.

**One next discriminating test.** Remove the duplicates: refit on half-samples of dogs drawn within breed without
replacement (delete-half jackknife), with fold draws held fixed per dog. If the gap ratio stays at 1.5 or more, refitting
itself widens the interval. If it falls to 1.25 or less, the excess here came from duplicated dogs and fresh fold draws.

## Reproduce

From the repository root, with [the pinned packages](../../experiments/dogspeak_requirements.txt) and T-6's local
S01 folder (fetched with `python -m experiments.dogspeak_split_audit fetch DIR`):

    python -m experiments.t6_refit_bootstrap DIR > research/runs/2026-12-22-t6-refit-bootstrap.json
    python -m unittest tests.test_t6_refit_bootstrap

The run here used the same call through `python -I` with the repository added to the path. The output is
deterministic for a given numpy and scikit-learn version, because each resample has its own seed.

## Sources and permission

[S01 DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset), by Lekhak, Wang, Dang and Zhu, with the
paper [S12](https://doi.org/10.1145/3746027.3758298) (ACM Multimedia 2025), revision
`34c9047dcff6744700ce772d6acb313884ba8b14`, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Subset: T-6's 2,520 clips from 126 dogs, already on this machine and checked against T-6's pinned SHA-256 digests
before decoding. Actions: local, non-commercial feature extraction and model fitting, under the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse). Changes: clips reduced to T-6's 41 features, then to
aggregate scores and intervals. Published: aggregate counts, scores, intervals and original code. Not published: audio,
file names, dog IDs, features, predictions or models. **Open gap:** the clips were cut from YouTube and TikTok videos,
and the published sources do not document permission from the video owners. The authors were not asked.

## Handoffs and track record

- Track [T-6](2026-12-21-dogspeak-split-inflation.md), parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6);
  frozen plan commit `fb52a7b`; code commit `1ac7ce2`; [PR #47](https://github.com/lazarevtill/pets2human/pull/47)
- Owner @lazarevtill. Track owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill.
  Checker: a second Claude Code (Opus 5.5) agent, which read the PR, this record and the verdict, so not blind
- Outputs: plan, harness, five synthetic tests (one reproduces T-6's stored arms exactly when no dog is duplicated),
  one scoring run and this record. Unresolved: no second implementation; the next test above
- Check of head `ad20e20`, 2026-12-22, by the second agent. It reran the full scoring with the same code on the local S01
  clips, with six workers instead of two. The output matched the committed JSON exactly, apart from the worker count and
  the seconds. All 21 test modules passed, and the link checker found no broken links. Commit order, privacy, design
  against the plan, every number against the JSON, and the three records were also checked. It found that "upper bound" and
  "up to about 1.6" were not supported, because the fixed gap width moves with the fold draw and the pre-registered draw
  is the widest. It also found three wording slips: a fold-draw share stated differently in the PR body, a cross-seed
  envelope of gap intervals labelled as one interval, and a PR claim line that implied held out also reached 1.5. Its
  outcome for `ad20e20` was therefore not a clean pass: one major issue (the unsupported bound) and three minor ones.
  Those passages were corrected in `86dcb1f`, with no rescoring. The verdict under the frozen rule did not change
- Cleanup of head `86dcb1f`, 2026-12-22, no rescoring and no new fit: the arithmetic behind the exploratory "roughly a
  quarter" fold-draw figure is written out, and the check's outcome is recorded here, in the PR, the log and the
  discovery review. The frozen plan text is unchanged since `fb52a7b` apart from the status line
- This is a replay on the same data with the same code, a self-check by the project's agents rather than an independent
  person. No second implementation and no replication on other dogs
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S01 and S12,
  [discovery review](../../DISCOVERY_REVIEWS.md) (a methods result; no finding about dogs changed)
