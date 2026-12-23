# Run: DogSpeak · does a no-fit feature distance flag dogs of a breed left out?

- Status: **contradicted within scope**, scored once ([results](#results-2026-12-23)). Pooled
  dog AUROC 0.535 (0.525 to 0.547); the upper end is below the 0.6 bar and the control contains
  0.5. Plan frozen in `058d01d` before any feature, distance or score was computed on the clips;
  harness and tests in `938bae1`, before scoring. Self-checked by a second route.
  [Independently checked](https://github.com/lazarevtill/pets2human/pull/95#issuecomment-7983565501)
  on 2026-12-23: identical replay, verdict holds; the per-round reading was corrected
  ([changes after the check](#changes-after-independent-check-2026-12-23))
- Outputs: [scored run](2026-12-23-t59-distance-novelty.json), SHA-256
  `052ced71aae45796070d87dc559937843bf133953d3fd2bcfe27446f0dc3d3a6` (only `seconds` should change
  on a rerun); [exploratory run](2026-12-23-t59-distance-novelty-exploratory.json), SHA-256
  `c60327ee8e19170bac72d45a6065f5e26710ca4e2f2678f6d14f9b6eda36bc25` since checks 7 and 8 were
  added after the independent check (before that, `d7d029ddb7d8b7ca65af41439a5894377970ffb67f3d2e333249fde37cf481ce`;
  the earlier keys are unchanged)
- Species and scope: dogs; DogSpeak (S01) only; the 2,520 clips and 126 dogs of
  [T-6](2026-12-21-dogspeak-split-inflation.md), in the rounds and dog folds of
  [T-59](2026-12-22-h3-dogspeak-unseen-breed.md). Breed is the release's metadata, used as a
  stand-in for a population the reference set never contained. It is not a situation, a
  meaning or an intent. "Dog" is the release's dog ID, which is one web channel
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check. A separately started
  checker agent replayed the PR on 2026-12-23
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

## Results, 2026-12-23

**Contradicted within scope under the frozen rule. With one breed left out of the reference set,
the standardized distance to the nearest trained-breed centroid separated the left-out breed's
dogs from unheard dogs of trained breeds with pooled AUROC 0.535 (95% interval 0.525 to 0.547).**
The upper end is below 0.6. The pseudo-novel control, 0.520 (0.458 to 0.581), contains 0.5, so
the run is valid. The point value is below #59's classifier confidence AUROC (0.561, 0.519 to
0.602) on the same dogs and cells; the two scores were not compared dog by dog.

Scored once at harness commit `938bae1`, in 2 s of computing (3 s wall clock), one process,
`nice -n 10`, 2 threads. Python 3.13.13, numpy 2.4.6, scipy 1.17.1. The count check passed
before any feature was computed: per-round novel / known dogs equal #59's, and every dog is novel
in 5 cells and known in 4. The digest check of the 3,344 candidates passed. The training guard
flagged nothing; no estimator was called.

| Measure (pooled over 25 cells; 95% interval, dogs resampled within breed) | Value |
| --- | --- |
| **Primary:** distance AUROC, left-out breed against unheard dogs of trained breeds | **0.535 (0.525–0.547)** |
| Pseudo-novel control, half of each held-out fold against the other half | 0.520 (0.458–0.581), contains 0.5 |
| Nearest reference dog instead of breed centroid | 0.537 (0.526–0.551); control 0.524 (0.462–0.585) |
| Single clips instead of dog means | 0.516 (0.513–0.520); control 0.517 (0.486–0.550) |
| Breed shift: a dog's score with its breed left out, minus with it in the reference | +0.126 (+0.094 to +0.160) |
| #59's confidence AUROC, same dogs and cells, unpaired reference | 0.561 (0.519–0.602) |

**Per round** (left-out breed; dogs novel / known; mean dog distance novel / known, in reference
z-units; AUROC with interval; nearest-dog AUROC; #59's confidence AUROC, unpaired):

| Left out | Dogs | Mean distance | AUROC (95% interval) | Nearest dog | #59 confidence |
| --- | --- | --- | --- | --- | --- |
| Chihuahua | 20 / 106 | 5.57 / 5.78 | 0.503 (0.396–0.610) | 0.458 | 0.555 |
| German shepherd | 26 / 100 | 5.45 / 5.71 | 0.486 (0.384–0.587) | 0.511 | 0.622 |
| Husky | 24 / 102 | 6.73 / 5.85 | 0.683 (0.549–0.806) | 0.683 | 0.565 |
| Pitbull | 25 / 101 | 5.23 / 5.72 | 0.332 (0.206–0.469) | 0.357 | 0.621 |
| Shiba inu | 31 / 95 | 6.34 / 5.74 | 0.653 (0.538–0.761) | 0.652 | 0.457 |

Breed shift by breed (point values): husky +0.594, shiba inu +0.188, chihuahua +0.059, German
shepherd −0.054, pitbull −0.157. The shift compares different rounds, whose reference sets and
z-scales differ, so it mixes the effect of removing the breed's own centroid with a change of scale.

**What the numbers say** (reworded after the independent check; the first wording is quoted in
[the changes](#changes-after-independent-check-2026-12-23)). Pooled over the five rounds, the score
is below the 0.6 bar on these five breeds. The rounds differ widely: husky 0.68 and shiba inu 0.65,
chihuahua 0.50 and German shepherd 0.49, pitbull 0.33. Most of that spread is breed spread, not
novelty. When the breed stays in the reference (exploratory check 7), the rounds keep almost the
same values: husky and shiba inu dogs sit far from every centroid, their own included, and pitbull
dogs sit close. Leaving the breed out adds only 0.035 to the pooled AUROC. A single clip carries
almost no signal (0.516, at the control's level).

**Self-checks.** Inside the run, the pooled AUROC with unit weights equalled the pair-weighted
Mann–Whitney U over the 25 cells. The pair-weighted mean of the five per-round AUROCs (12,638
pairs) gives 0.5351, the published primary. A second route (below) reproduced every AUROC. All
by the same agent on the same clips; no replication on other dogs.

**Synthetic validation (separate from the animal evidence).**
[`tests/test_t59_distance_novelty.py`](../../tests/test_t59_distance_novelty.py) checks the cell
layout, the draws against #59's draw lines copied verbatim, a distance by hand, the clip-pair
shares, a planted breed between four others (round AUROC above 0.9, control containing 0.5),
five identical breeds (primary near 0.5), the stop on count mismatch, and the second route.

## Exploratory checks, decided after the scored run

None of these changes the verdict. Code:
[`experiments/t59_distance_novelty_explore.py`](../../experiments/t59_distance_novelty_explore.py),
written after the scored run was seen.

1. **Second route.** Distances recomputed with scipy's `cdist` and AUROCs with Mann–Whitney U,
   not the harness's distance or pair code: pooled 0.5351 and all five per-round AUROCs equal.
2. **Why the dog interval is narrow.** In the 10,000 resamples, the round AUROCs are mostly
   negatively correlated (−0.34 to +0.01). A dog far from every centroid raises its own breed's
   round and lowers the rounds in which it is known. So the pooled SD is 0.006, against 0.05 to
   0.07 per round. The interval holds the five breeds fixed. It says how precisely these five
   breeds were measured, not how a new breed would fare. With one round left out, the pooled
   AUROC is 0.499 to 0.586 (without husky 0.500, shiba inu 0.499, chihuahua 0.542, German
   shepherd 0.548, pitbull 0.586). No four-breed panel reaches 0.6.
3. **Where the left-out breed sits.** Distance from the left-out breed's centroid to the nearest
   trained centroid, against the trained centroids' mean distance to their nearest other (reference
   z-units, mean over the round's cells): husky 2.39 against 1.28, shiba inu 1.60 against 1.49,
   chihuahua 1.44 against 1.49, German shepherd 0.97 against 1.71, pitbull 0.95 against 1.73. The
   round AUROCs fall in the same order. Check 7 shows the order mostly stays when no breed is left
   out, so it mostly reflects how widely each breed's dogs spread, not how novel the breed is.
   Clips sit 5 to 7 units from the nearest centroid, while centroids sit 1 to 2.4 units apart, so
   one clip's spread is far larger than the gaps between breeds. Five rounds; descriptive only.
4. **Rival (e), clip duration.** Without the log-duration feature: 0.532 (0.523–0.543), control
   0.523 (0.461–0.584); every round within 0.01 of the primary. Duration does not drive it.
5. **Dog profile.** Distance from the dog's mean z-vector, instead of the mean of its clip
   distances: 0.556 (0.535–0.581), control 0.502 (0.440–0.564). Per round: chihuahua 0.631,
   German shepherd 0.453, husky 0.666, pitbull 0.488, shiba inu 0.561. Also below 0.6.
6. **Against #59's confidence, unpaired.** The two scores rank the five rounds almost in reverse
   (Spearman −0.6). Confidence did best on German shepherd and pitbull, where distance did worst;
   distance did best on husky and shiba inu, where confidence was at or below its median. This
   compares published round values on the same cells; it is not a paired test. Check 7 shows that
   the distance ranks of the rounds mostly reflect breed spread, so this is weak evidence that the
   two scores carry complementary novelty.

Added after the independent check (exploratory; the first was proposed by the checker, the second
answers a checker remark; none changes the verdict):

7. **Breed kept in the reference.** Same cells, rounds and pairs. For each dog of the round's
   breed, the reference is the cell's reference plus every other dog of that breed, so the breed
   is not novel. That dog and the cell's known dogs are scored against it. No seed is needed beyond
   the dog resamples. Pooled 0.501 (0.498 to 0.503). Per round: chihuahua 0.455, German shepherd
   0.446, husky 0.625, pitbull 0.325, shiba inu 0.629. Leaving the breed out adds +0.035 pooled
   (+0.024 to +0.047), and per round +0.048, +0.040, +0.058, +0.007 and +0.024. So the round pattern
   is there with no breed left out. By this score, known huskies are flagged about as often (0.625)
   as left-out huskies (0.683). These values match the checker's own code to three decimals.
8. **Rounds as the unit.** Over all 3,125 equally likely draws of five whole rounds, the pooled
   AUROC runs from 0.426 to 0.640 (95%), and 15% of draws reach 0.6. With one round left out, it is
   at most 0.586 (check 2). So "below the bar" holds for these five breeds, not for breeds in general.

## Changes after independent check, 2026-12-23

A separate checker agent replayed this PR at `6281b17`
([report](https://github.com/lazarevtill/pets2human/pull/95#issuecomment-7983565501)). Both JSON
files were byte-identical, its own code matched every AUROC, and the verdict held. Decision: fix
needed, wording only. The frozen plan, the harness, the scored JSON and the verdict are unchanged.
The scored run was rerun after these changes and was again byte-identical (SHA-256 `052ced71…`).

1. **Major: the per-round AUROCs were read as novelty detection, but they mostly measure breed
   spread.** The checker kept each round's breed in the reference and got nearly the same round
   values. I added this as exploratory check 7 with my own code and got the same numbers (pooled
   0.501; leaving the breed out adds +0.035). Reworded in place, first wording quoted here:
   - Results: "Distance flagged two breeds and missed or reversed on the others. Husky and shiba
     inu dogs sat further from the trained breeds than unheard dogs of trained breeds did … Pitbull
     dogs sat *closer* to the nearest trained centroid …"
   - Check 3: "A breed that sits close to a trained breed is not flagged."
   - Translator goal: the guard "would catch only populations that sit outside every known group
     (here husky and shiba inu). It would miss one that sits near a known group (pitbull, German
     shepherd)".
   - The LOG and DISCOVERY_REVIEWS rows and the PR body said husky and shiba inu were "flagged"
     and pitbull "reversed". They were reworded in place.
   The verdict stands and is firmer for these five breeds: over a no-novelty level of 0.501, the
   left-out breed adds 0.035 (0.024 to 0.047). Per round, the gain is small, and for pitbull its
   interval reaches 0 (−0.0004 to +0.017).
2. **Minor: "stays well short of the 0.6 bar" overstated.** Now "below the 0.6 bar on these five
   breeds". I added check 8: with whole rounds resampled, 0.426 to 0.640, and 15% of draws reach
   0.6. This matches the checker's 0.43 to 0.64 and 15%. Added to the limits.
3. **Minor: the next test leaned on check 6.** Check 6 now says its support is weak. The first next
   test was: "pair #59's confidence with this distance dog by dog, and score a frozen, untuned
   combination (the mean of the two scores' within-cell ranks) with #59's rule … as exploratory
   check 6 suggests … This needs #59's 50 logistic regressions to be refitted, which the training
   guard blocks". It is replaced by the checker's no-fit proposal, the per-dog left-out minus
   breed-kept difference, which can run now. Its AUROC was not computed here.
4. **Records that said the independent check was pending** (status, roles, handoffs, evidence
   strength, LOG, DISCOVERY_REVIEWS, PR body) now cite the check.

Code and outputs: `experiments/t59_distance_novelty_explore.py` gained `after_check` (check 7 and
the round wins for check 8) and `rounds_as_unit` (check 8). The exploratory JSON gained one key,
`after_independent_check`; every earlier key is unchanged. Its SHA-256 is now `c60327ee…`.
Two synthetic tests were added to `tests/test_t59_distance_novelty.py`: a planted breed loses
most of its novelty when kept in the reference, and the round enumeration by hand.

## Problems and deviations

- The stated deviation in the plan: standardized Euclidean distance, not Mahalanobis distance.
- `runtests.sh` was not used; the full suite ran with the shared Python by absolute path.
- No other deviation: one scoring run, no crash, nothing changed after scores were seen.
- After the independent check, interpretation text was reworded and two exploratory checks were
  added ([changes after the check](#changes-after-independent-check-2026-12-23)). The frozen plan, the scored JSON and the verdict did not change.

## Limits

- Five breeds, all from one dataset; each unseen category is a whole breed. The dog interval
  holds the breeds fixed (exploratory check 2), so it understates the uncertainty for a new breed.
  With whole rounds resampled, the interval is 0.426 to 0.640 (check 8).
- The per-round AUROCs mostly measure breed spread, not novelty (check 7).
- One dog is one channel (T-6). Distance may flag recording style as much as barks; nothing here
  separates them.
- T-6's 41 summary features only, z-scored per feature, without correlations (rival d). A full
  covariance, other features or learned embeddings may behave differently.
- Reference sets stay fixed in the intervals. Scores are dog means; single clips were weaker.
- Some labels are wrong (T-6 release audit). Breed is metadata: nothing here concerns situation,
  meaning or feeling.

**Evidence strength.** Moderate for the stated scope: a frozen rule, a valid control, the same
dogs and cells as #59, a second route that reproduces every number, and an independent replay
that matched byte for byte. Weak beyond it: five breeds, one dataset, one feature set.

**What it means for the translator goal.** On these features, an "I have not heard this kind of
dog" guard built on distance to known groups did not flag a breed it never heard. Its round values
mostly track how widely each breed's dogs spread. It would flag known huskies about as often as
unheard ones (check 7). Leaving a breed out added only 0.035, and a single clip carries almost
nothing. Neither distance nor #59's confidence reached the 0.6 bar on average. Abstention for a
translator should not rest on either score alone.

**Next discriminating test** (replaced after the independent check; the first version is quoted
in [the changes](#changes-after-independent-check-2026-12-23)). On the same 25 cells and dogs,
freeze one per-dog score: the left-out distance minus the breed-kept distance of check 7. For a
dog of the left-out breed, that is its distance against the cell's reference minus its distance
against that reference plus the other dogs of its breed. For a known dog, it is its distance
against the cell's reference minus its mean distance against the same breed-kept references.
Score it once with #59's rule and control. It removes most of the breed spread, which enters
both terms. A lower bound of 0.6 or more means the left-out breed is distinct from the trained
breeds once spread is removed; an upper bound below 0.6 means these features carry little breed
novelty. It needs no fitted model, so it can run now. It needs each dog's breed, so it is a
diagnostic, not a deployable guard. Check 7 reported only round AUROCs; the AUROC of this per-dog difference was not
computed. Pairing with #59's confidence stays blocked by the training guard, and check 6 gives it
only weak support.

## Reproduce

```sh
# DIR: a folder with T-6's pinned metadata.csv and the 3,344 candidate clips in clips/
python -m experiments.dogspeak_split_audit fetch DIR    # if the clips are not already present
python -I experiments/t59_distance_novelty.py DIR > research/runs/2026-12-23-t59-distance-novelty.json
python -I experiments/t59_distance_novelty_explore.py DIR > research/runs/2026-12-23-t59-distance-novelty-exploratory.json
python -m unittest tests.test_t59_distance_novelty      # synthetic checks only
```

In this loop, DIR was the shared cache folder `S01-t6-sample/`. Both scripts check T-6's pinned
metadata and candidate digests before reading audio and stop unless the per-round counts equal
#59's. They need numpy and scipy ([these packages](../../experiments/dogspeak_requirements.txt));
scikit-learn is imported but never called. Each takes a few seconds.

## Sources and permission

S01, the DogSpeak release by Lekhak, Wang, Dang and Zhu
([dataset](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset), revision `34c9047`),
described in their ACM Multimedia 2025 [paper](https://doi.org/10.1145/3746027.3758298) (S12),
licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Subset: the 2,520
clips of 126 dogs that T-6's admission rule keeps from its 3,344 candidates. Actions: local
reading, reduction to T-6's 41 summary numbers per clip, and means, SDs and distances computed
locally for non-commercial research. No model was trained. Basis: the
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse), whose conditions this run meets.
Published: original code, synthetic tests, and aggregate AUROCs, counts, mean distances and
intervals, with breed names. Not published: audio, features, distances per dog or clip, file
names or dog IDs. Changed: clips reduced to summary features; nothing from the release is
redistributed. **Gap:** the clips were cut from other people's YouTube and TikTok videos, and the
published sources do not document permission from the video owners. This gap stays open. No
other external material was used. Reserved IDs S343 to S345 stay unused.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-59, parent T-6 and
  [#59](https://github.com/lazarevtill/pets2human/pull/59); plan commit `058d01d`, harness
  `938bae1`; [PR #95](https://github.com/lazarevtill/pets2human/pull/95)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  track owner, data steward, analyst and first self-check; a separate checker agent replayed the
  PR on 2026-12-23 ([report](https://github.com/lazarevtill/pets2human/pull/95#issuecomment-7983565501))
- Output from each role and unresolved responsibility: the steward fetched and digest-checked the
  3,344 candidates into a new read-only cache folder, recounted eligibility and checked the S01
  basis; the analyst wrote the harness, tests, exploratory script and this record and scored
  once; the self-check is the in-run U equality, the per-round recount and the second route.
  The checker replayed both scripts and the tests, recounted the AUROCs with its own code and
  found the per-round wording overread. Open: the per-dog difference test (no guard approval
  needed); the owner's decision on the training guard for pairing with #59's confidence
- Independent replay or self-check: independent replay on 2026-12-23 by a separate checker agent,
  on the same clips: both JSON files byte-identical, every AUROC matched by its own code. Decision:
  fix needed, wording only. No replication on other dogs
- Independence: #59 used confidence from 50 fitted logistic regressions; this run uses the same
  dogs and folds by design, as #59's next test asks, and no fitted classifier. #56 and the T-6
  refits also rely on fitted classifiers. The loop's DogSpeak runs (#83, #89, #93) ask about dog
  identity across file order on the 32 dogs with 500+ clips. No open, merged or closed PR or
  remote branch asks about distance-based novelty
- Links: [log](../../LOG.md), [sources](../../SOURCES.md) S01 and S12,
  [discovery review](../../DISCOVERY_REVIEWS.md) (methods result; no new finding about dogs)
