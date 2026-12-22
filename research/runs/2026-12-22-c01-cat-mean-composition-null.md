# Run: is the gain from removing each cat's mean a leak of each cat's situation mix?

- Status: **proposed**. Plan frozen before any code was written or any null score computed
- Species and scope: cats; a check of a published, exploratory [C01](2026-12-21-c01-household-handle-control.md) result
  on spent clips. It cannot confirm anything about cats in new homes
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) is track owner,
  data steward and analyst. Checker pending
- Date: 2026-12-22. Python 3.13, `experiments/c01_requirements.txt`

## Plan, frozen before any code

**Question.** With each cat's mean removed from the sound features, C01's leave-one-home-out pipeline reaches pooled macro-F1
0.455 for the meow and 0.407 for its background (0.376 and 0.394 without). Removing a cat's mean uses all of that cat's clips,
including those of the held-out home, without their labels. The mean then depends on the cat's mix of situations. Does the
centred score reflect which clip belongs to which situation within a cat, or only each cat's situation mix?

**Claim under test.** *With each cat's mean removed, the meow arm labels situations better than the same pipeline does when
situation labels are shuffled inside each cat, so that each cat keeps its mix of situations.*

**Why it matters.** The centred version is C01's only lead ([PR #1](https://github.com/lazarevtill/pets2human/pull/1)), the
basis of Amendment 1 in [PR #24](https://github.com/lazarevtill/pets2human/pull/24), and the secondary analysis of the frozen-model
plan in [PR #26](https://github.com/lazarevtill/pets2human/pull/26). C01's own check (*p* = 0.002) shuffled labels between cats of
the same home, which changes each cat's mix. It therefore did not rule out this leak. A translator that needs a short calibration on
each cat is only worth pursuing if the calibration does more than encode which situations that cat was recorded in.

**Data and terms.** CatMeows 1.0.2 ([S03](../../SOURCES.md#s03-catmeows)), `dataset.zip`, CC BY-NC 4.0, used locally for
non-commercial analysis and model fitting. The 439 clips C01 admitted (one mis-coded duplicate dropped), checked by C01's digest:
21 cats, 11 homes, 101 cat × situation × session blocks. Labels: B brushing by the owner, F waiting for food, I isolation in an
unfamiliar place. These are recorded situations, not intents or meanings.

**Method, fixed now.**

1. **Reproduce first.** C01's features, classifier (logistic regression, C = 1, balanced class weights), scaling on training homes
   only, and 11 folds that each hold out one home, all unchanged (`experiments/c01_handle_control.py`). In both arms, subtract
   each cat's mean over all its clips (`experiments/c01_cat_mean_removed.py`, unchanged). The pooled macro-F1 must match the
   published 0.455 (meow) and 0.407 (background) within 0.001, or the run stops. The frozen pipeline without removal must match
   C01's published 0.376 and 0.394 within 0.001, or the control in check 3 is dropped.
2. **Null.** For each cat, permute the situation labels among that cat's blocks, moving whole blocks. Each cat keeps its number of
   blocks per situation, and each block keeps its size. The mean removal uses no labels, so the centred features are the same in
   every permutation; recomputing them would change nothing. Refit the full leave-one-home-out pipeline on the permuted labels and
   score it against them. 1,000 permutations, seed 20261221 (one `SeedSequence` child per permutation), the same permutation for
   both arms. At most two processes.
3. **Primary metric.** Pooled macro-F1 of the meow arm with each cat's mean removed.
   *p* = (1 + number of null scores ≥ observed) / 1,001. Also the null mean and its 2.5th and 97.5th percentiles, against C01's
   label-prior reference 0.325.

**Decision rule, on the meow arm.**

| Result | Verdict |
| --- | --- |
| *p* > 0.05 | **Not supported**: the gain from removing each cat's mean cannot be told apart from a leak of each cat's situation mix. The record qualifies Amendment 1 of #24 and the secondary analysis of #26 |
| *p* ≤ 0.05 and null mean within 0.05 of 0.325 (0.275 to 0.375) | **Supported within scope**: the gain is not an artifact of each cat's situation mix |
| *p* ≤ 0.05 and null mean above 0.375 | **Partly a leak**: report the excess of the observed score over the null mean as the part not explained by the mix |
| *p* ≤ 0.05 and null mean below 0.275 | **Supported within scope**, as row 2; the mix does not lift the null to the prior. Report the excess over the null mean |

**Falsifier.** The claim fails if the observed meow score is not above the 95th percentile of the null, that is *p* > 0.05.

**Also reported, whatever it shows**

1. The background arm with each cat's mean removed: null mean, percentiles, *p*, and excess over the null mean.
2. Meow minus background: the paired null difference from the same permutations, its mean and percentiles, and
   *p* = (1 + number of null differences ≥ observed 0.049) / 1,001.
3. *Control.* The same permutations on C01's frozen features, without mean removal, for both arms: null mean and percentiles. If
   removing the mean lets the mix leak, the centred null should sit above this one. The paired gain from removal in the meow arm
   (centred minus frozen, observed 0.079) is compared with its null in the same way. No verdict depends on this check.
4. Counts: cats and clips whose labels can move, blocks, and how many permutations left every label unchanged.
5. The home-bootstrap intervals of the observed scores, from C01's code.

**Rival explanations.**

- *Session or room.* Within a cat, each situation was recorded in its own sessions, and isolation away from home. Sound of the
  session or room can separate situations within a cat. This null breaks that link too, so a low *p* shows signal within cats
  beyond the mix, not that the meow carries it. The background arm and check 2 address this only in part.
- *Few cats can move.* Three cats (32 clips) have one situation; their labels never change. Cats with one block per situation can
  only swap whole situations, so the null is coarse for them.
- *Clip counts.* Blocks differ in size, so a cat's clip count per situation can change under the null; its block count cannot.
- *Few homes.* Eleven homes, one with 187 of 439 clips and 10 of 21 cats.

**Already seen.** The published pooled scores and home-bootstrap intervals of both versions, their per-home counts
([Amendment 1 output](2026-12-21-c01-cat-mean-removed.json)), C01's label prior 0.325 and its null means for the frozen pipeline
(0.318 meow, 0.341 background), and C01's check of the centred meow against labels shuffled between cats of the same home
(*p* = 0.002). From file names only: 101 blocks; 8 cats with two situations, 10 with three, 3 with one (32 clips); 1 to 8 blocks
per cat. **Not seen:** any score with labels shuffled inside a cat. The synthetic timing check used random numbers, not clips.

**Stop.** One scoring run, under about 15 minutes. A mismatch in step 1 stops it. A crash may be fixed and rerun once, with the
fix recorded. Output is aggregate only: counts, scores and quantiles. No file names, cat or owner codes, features, predictions or
models.

## Handoffs and track record

- **Track and PR:** C01, draft PR (number added after it opens). Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1);
  checks Amendment 1 of [PR #24](https://github.com/lazarevtill/pets2human/pull/24) and qualifies, if needed,
  [PR #26](https://github.com/lazarevtill/pets2human/pull/26).
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill is owner, data steward and analyst. Checker pending.
- **Open:** code, the single scoring run, and an independent check.
