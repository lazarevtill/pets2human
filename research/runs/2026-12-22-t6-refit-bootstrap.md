# Run: DogSpeak · do fixed-prediction dog-bootstrap intervals understate uncertainty?

- Status: **proposed**. Plan frozen before any model was fitted for this run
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

## Handoffs and track record

- Track [T-6](2026-12-21-dogspeak-split-inflation.md), parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6);
  frozen plan commit: this commit; PR pending
- Owner @lazarevtill. Track owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill.
  Checker: pending
