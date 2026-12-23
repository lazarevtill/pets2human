# Run: DogSpeak · does a no-fit feature distance flag dogs of a breed left out?

- Status: **proposed**. Plan frozen in this commit, before any distance or score was computed
- Species and scope: dogs; DogSpeak (S01) only; the 2,520 clips and 126 dogs of
  [T-6](2026-12-21-dogspeak-split-inflation.md), in the rounds and dog folds of
  [T-59](2026-12-22-h3-dogspeak-unseen-breed.md). Breed is the release's metadata, used as a
  stand-in for a population the reference set never contained. It is not a situation, a
  meaning or an intent. "Dog" is the release's dog ID, which is one web channel
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check. A separately started
  checker agent replays the PR afterwards
- Date: 2026-12-23. Shared environment: Python 3.13.13, numpy 2.4.6, scipy 1.17.1
  (scikit-learn 1.10.0 is imported by the origin/main modules this run reuses and is never called)
- Command (written after this commit), from the repository root, with DIR the cache folder
  `S01-t6-sample/` (`metadata.csv` and `clips/`), outside Git:
  `python -I experiments/t59_distance_novelty.py DIR > research/runs/2026-12-23-t59-distance-novelty.json`
- Track: T-59 ([PR #59](https://github.com/lazarevtill/pets2human/pull/59), merged); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)). This is the next discriminating
  test that #59's record names and its [LOG](../../LOG.md) next step: "Compare with a
  feature-space distance score on the same folds"

## Question

A translator should say "not sure" when it hears a population it never heard. #59 left one
DogSpeak breed out of training and asked whether a classifier's confidence flags that breed's
dogs. It barely did: AUROC 0.561 (0.519 to 0.602), inconclusive. #59's record ends with the
rival: the features may carry novelty information that the classifier's confidence throws away.

**On the same 126 dogs, five left-out-breed rounds and dog folds as #59, does a distance score
with no fitted classifier separate the left-out breed's dogs from unheard dogs of trained
breeds with an AUROC lower bound of at least 0.6?** The score is the standardized distance from
each clip to the nearest trained-breed centroid, averaged over the dog's 20 clips. No model is
trained or tuned.

## Claim under test and competing explanations

| Explanation | Primary AUROC | Pseudo-novel control |
| --- | --- | --- |
| The features carry breed novelty that confidence discards: an unseen breed sits away from every trained breed | lower bound ≥ 0.6 | contains 0.5 |
| These features carry little breed novelty: an unheard dog of any breed is about as far from the trained breeds | upper bound < 0.6 | contains 0.5 |
| Channel style: each dog is one channel, so any unheard dog is far, and distance mostly flags channels | near 0.5 | contains 0.5, and both novel and known dogs are far (mean distances reported) |
| Confusable breeds: an unseen breed sits on top of a similar trained one (T-6: chihuahua and shiba inu) | low in that round only | contains 0.5 |

## Data, version and terms

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) by Lekhak, Wang, Dang and
Zhu, revision `34c9047dcff6744700ce772d6acb313884ba8b14`, described in the
[DogSpeak paper](https://doi.org/10.1145/3746027.3758298) (S12). License
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) per the pinned dataset card.

Basis: the owner's [S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) (PR #17) for local,
non-commercial analysis. It is the same use of the same 2,520 clips as #47, #48, #56, #58, #59
and #68. This run pins the revision, credits the authors and S12, publishes only aggregates and
original code, and trains nothing. **Open gap:** the clips were cut from other people's YouTube
and TikTok videos, and the published sources do not document permission from the video owners.
This gap stays open. Published: aggregate AUROCs, counts, mean distances and intervals, with breed
names. Not published: audio, features, distances per dog or clip, file names or dog IDs. No new
source ID is needed (S343 to S345, reserved for this test, stay unused). SOURCES.md gets a
use-log row for S01 and S12 only.

Inputs, in the shared local cache, outside Git:

- `S01-t6-sample/metadata.csv`, a byte copy of the cached `S01/metadata.csv`: 3,738,829 bytes,
  SHA-256 `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`, the pinned T-6 digest.
- `S01-t6-sample/clips/`: T-6's 3,344 candidate clips (`dogspeak_split_audit.sample` on that
  metadata), fetched for this run with `curl -fL` and retries from
  `https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset/resolve/34c9047…/dogspeak_released/<dog folder>/<file>`.
  The sorted (file, SHA-256) list must hash to T-6's pinned candidate digest
  `860cd77f6f842e2e0ede1deba76dc686275b5789a63a1b14fde9bd66c0602b11`
  (`dogspeak_split_audit.CANDIDATES_SHA256`); `admit` checks this before reading audio.
  Fetched on 2026-12-23 before this commit: 3,344 WAV files, 158,864,096 bytes, digest check
  passed. The cache's `SHA256SUMS` (one line per file) has SHA-256
  `f6185e25a625b9f69b4c2eddbe1824ba1ecd212305d806910cc6869a97107f49`. The folder is read-only.

## Eligibility, rounds and folds (unchanged from T-6 and #59)

- Admission: `dogspeak_split_audit.admit`, unchanged: the first 20 usable clips of each dog with
  at least 20 (long enough, not silent, PCM unique in the sample). **Recounted on 2026-12-23
  before this plan** with T-6's counts-only `audit` step: 126 dogs, 2,520 clips; dogs (female /
  male): chihuahua 9 / 11, German shepherd 9 / 17, husky 16 / 8, pitbull 13 / 12, shiba inu
  14 / 17; drops: 164 too short, 12 repeated PCM, 4 dogs left short; durations 0.21 / 1.02 /
  20.99 s (min / median / max). This matches T-6 and #59 exactly.
- Features: `dogspeak_split_audit.features`, unchanged: mean and SD of 20 mel cepstra plus log
  duration, 41 numbers per clip.
- Rounds: five, one per breed in sorted order (chihuahua, German shepherd, husky, pitbull, shiba
  inu). Round *r* (0 to 4) leaves breed *r* out of the reference set entirely.
- Draws, exactly as #59's code (`h3_unseen_breed.run`), with one
  `numpy.random.default_rng(20261221 + r)` per round, in this order: (1) the trained-breed dogs
  into five dog folds balanced over breed × sex cells (`dogspeak_split_audit.dog_folds`); (2) for
  folds 0 to 4, #59's threshold-validation dogs, drawn only to keep the generator in step and
  then not used; (3) for folds 0 to 4, the pseudo-novel halves: within each trained breed of the
  held-out fold, a random permutation, first half rounded down.
- **Check before any distance is computed** (the run stops otherwise): per round, novel / known
  dog counts equal #59's published 20 / 106, 26 / 100, 24 / 102, 25 / 101, 31 / 95; every dog is
  novel in 5 models and known in 4. A synthetic test also checks the draws against #59's draw
  lines, copied verbatim.
- For fold *k* of round *r* (25 cells): **reference** = all clips of the trained-breed dogs in the
  other four folds; **known** = the dogs of held-out fold *k* (unheard dogs of trained breeds);
  **novel** = every dog of breed *r*. No reference set contains a dog it scores.

## Score (fixed now; no fitted model)

For each of the 25 cells, in numpy only:

1. Each of the 41 features is z-scored with the mean and SD (population SD, ddof 0) of the
   reference clips.
2. Breed centroid = the mean, over the reference dogs of that breed, of each dog's mean z-vector
   (equal to the clip mean, since every dog has 20 clips). Four centroids.
3. Clip score = Euclidean distance from the clip's z-vector to the nearest of the four centroids.
4. Dog score = mean of its 20 clip scores. Higher means further from every trained breed.

**Stated deviation from #59's next-test text.** #59 suggested Mahalanobis distance with the
training covariance. Inverting a full covariance is close to fitting a Gaussian classifier, so
it is left out under the training guard. Standardized Euclidean distance is its diagonal case,
and the same kind of centroid profile as the T-9 and T-65 swap tests. No estimator is called and
nothing is tuned. If the guard flags anything, the run stops and this record says so.

## Metric, uncertainty, control and decision (as #59)

**Primary metric.** Pooled dog-level AUROC, novel against known, with #59's pairing: for each
cell, every (novel dog, known dog) pair counts 1 if the novel dog's score is higher, 0.5 if tied,
0 otherwise; AUROC = the sum over the 25 cells divided by the number of pairs. Only dogs scored
against the same reference set are compared. Code: #59's `pairs` and `pooled_auc`.

**Baseline.** Chance, 0.5, and #59's frozen 0.6 bar. #59's confidence AUROC of 0.561 (0.519 to
0.602) is an unpaired reference only: refitting #59's models to pair the two scores per dog is
blocked by the training guard, and #59 published no per-dog scores.

**Uncertainty.** 95% percentile interval from 10,000 resamples of the 126 dogs within breed
(#59's `dog_weights`: multinomial counts, `numpy.random.default_rng(20261221)`, breeds in sorted
order). A dog drawn *m* times gets weight *m* as novel or known, and a pair counts *w_i × w_j*.
Reference sets stay fixed; only scored dogs are resampled.

**Pseudo-novel control.** Within each cell, the pseudo-novel half of the known dogs against the
other half, same scores, same pairing and same resamples. Every dog in it is an unheard dog of a
trained breed, so it should be near 0.5.

**Decision rule** (#59's `verdict`, unchanged):

- *Invalid:* the control interval excludes 0.5. No verdict; the record says why.
- *Supported within scope* (the features carry breed novelty that confidence discards): the
  primary interval's lower end is ≥ 0.6 and the control interval contains 0.5.
- *Contradicted (falsifier;* these features carry little breed novelty for a distance score*):*
  the primary interval's upper end is < 0.6 and the control interval contains 0.5.
- *Inconclusive:* anything else.

**Forecast** (not a test): AUROC 0.54 to 0.62, most likely inconclusive or contradicted.

**Also reported, whatever they show; none changes the verdict**

1. **Per round:** AUROC pooled over that round's five cells, with interval; novel and known dog
   counts; mean dog score of novel and of known dogs.
2. **Nearest reference dog:** step 2 to 3 with the 4 breed centroids replaced by every reference
   dog's mean z-vector (about 80 to 85 per cell). Primary AUROC, control and per-round AUROC, with
   intervals.
3. **Breed shift:** for each dog, its mean score in the round that leaves its breed out (5 cells)
   minus its mean score in the 4 rounds where it is known. Mean over dogs with the dog interval,
   and the mean per breed. A centroid score must rise when the dog's own breed centroid is
   removed; this shows by how much.
4. **Single clips:** the primary AUROC computed on clips instead of dog means. Within each cell,
   every (novel clip, known clip) pair counts; since every dog has 20 clips, this is #59's pooling
   with each dog pair's share of clip pairs won. Same dog resamples. A translator meets single clips.
5. **Self-check inside the run:** with unit weights, the pooled AUROC equals the pair-weighted mean
   of `scipy.stats.mannwhitneyu` U / (n_novel × n_known) over the 25 cells.

## Rival explanations kept open

(a) Channel style: an unseen breed is also a set of unseen channels; distance may flag recording
habits, not barks. (b) Body size: chihuahua sits at the size edge, so separation may hold in that
round only; per-round AUROC shows this. (c) Confusable breeds: shiba inu and chihuahua (T-6
confusion matrix). (d) Standardization weights every feature equally; correlated cepstra count
more than once, which Mahalanobis distance would correct. (e) Log duration is one of the 41
features; clip length may differ by breed. (f) Some labels are wrong (T-6 release audit). (g) The
intervals hold the reference sets fixed.

## Data already inspected before freezing

#59's run record and JSON: primary 0.561, entropy 0.568, control 0.517, the per-round novel and
known counts and AUROCs, and the breed-difficulty values. The T-6 records (#6, #47, #48, #49) and
#56. The pinned `metadata.csv` is in the shared cache; #83 and #93 used it for other dogs. In this
run, before this commit: the list of T-6's 3,344 candidate file names (from `sample`), the
download of those files, their digest check against T-6's pinned candidate digest, and T-6's
counts-only `audit` step (dogs by breed and sex, drops, duration range), reported above. The
harness and its synthetic tests were drafted before this commit and run on random numbers only;
they are committed after it. No feature, distance, centroid or score has been computed on the
clips by this run. No clip from T-6's sample was
read by any earlier agent of this loop.

## Known limits before scoring

One dataset, five breeds, dogs with at least 20 clips, so only five unseen categories, each a
whole breed. Distance in T-6's 41 summary features only; other feature sets were not tried. The
diagonal distance ignores feature correlations. Reference sets are fixed in the intervals. Scores
are dog means; single clips are reported but do not decide.

## Budget and stop

Download about 15 to 25 minutes with 4 parallel curls. One scoring run, under 5 minutes, with
`nice -n 10` and 2 threads. Stop if any digest or count check fails, or if the guard flags
anything. A crash before any score is printed may be fixed and rerun, and the fix recorded.
Nothing is changed after scores are seen; anything decided later is labelled exploratory.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-59, parent T-6 and
  [#59](https://github.com/lazarevtill/pets2human/pull/59); plan commit: this commit; PR: to be
  opened as a draft right after this commit is pushed
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  track owner, data steward, analyst and first self-check; an independent checker agent replays
  the PR afterwards
- Independence: #59 used confidence from 50 fitted logistic regressions; this run uses the same
  dogs and folds by design, as #59's next test asks, and no fitted classifier. #56 and the T-6
  refits also rely on fitted classifiers. The loop's DogSpeak runs (#83, #89, #93) ask about dog
  identity across file order on the 32 dogs with 500+ clips. No open, merged or closed PR or
  remote branch asks about distance-based novelty
- Links: [log](../../LOG.md), [sources](../../SOURCES.md) S01 and S12,
  [discovery review](../../DISCOVERY_REVIEWS.md)
