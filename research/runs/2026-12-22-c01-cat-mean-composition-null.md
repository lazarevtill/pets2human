# Run: is the gain from removing each cat's mean a leak of each cat's situation mix?

- Status: **supported within scope** under the frozen rule: the centred meow score is not an artifact of each cat's
  situation mix (*p* = 0.001). But the background beats the same null too, so the signal is not shown to be in the meow.
  The gain from removing the mean (*p* = 0.12) and the meow's lead over the background (*p* = 0.16) stay unresolved.
  Plan frozen in `0d27536` before any code; code `ce31a52`; scored once
- Species and scope: cats; a check of a published, exploratory [C01](2026-12-21-c01-household-handle-control.md) result
  on spent clips. It cannot confirm anything about cats in new homes
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) is track owner,
  data steward and analyst. Checker: a second Claude agent (Opus 5.5) checked head `c6cf968` on 2026-12-22, not blind (it
  read the PR); its same-code replay matched; one major wording problem and three minor ones, all fixed (see Handoffs)
- Date: 2026-12-22. Python 3.13.13, numpy 2.3.5, scikit-learn 1.7.2, `experiments/c01_requirements.txt`.
  Command: `python -m experiments.c01_composition_null WAV_DIR` at `ce31a52`, 159 s with two processes
- [Output](2026-12-22-c01-cat-mean-composition-null.json), SHA-256 `b971b8821d245405d89195f7d20dc135ea641e06c8db03afdb63d0c1ac298d5a`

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

## Results · 2026-12-22 (code `ce31a52`, run once, 159 s, no crash)

**Under the frozen rule: supported within scope. With labels shuffled between whole blocks inside each cat, so that each cat
keeps its number of blocks per situation, the centred meow pipeline scores 0.329 on average, close to the 0.325 prior. The
observed 0.455 was higher than all 1,000 shuffles (*p* = 0.001, the smallest value 1,000 permutations can give). The score
with each cat's mean removed is not explained by each cat's situation mix.**

**But the background, with each cat's mean removed, also beats its shuffles (0.407 against 0.327, *p* = 0.016), and the meow's
lead over the background does not (*p* = 0.16).** Within each cat, something in the clips separates the situations. This test
cannot say that it is the meow rather than the sound of the session or room.

**What the verdict covers.** The title and the frozen decision table word the verdict as "the gain" from removing the mean. The
primary endpoint tested the centred score, not the gain. The gain was compared with its null only as a planned control, with no
verdict attached, and it does not beat that null (0.079 against 0.020, *p* = 0.117). So the verdict covers the centred meow score
only. Whether removing the mean adds the within-cat signal, and whether the meow carries more of it than the background, both stay
unresolved. The plan is left unchanged.

Step 1 passed first: 0.4554 and 0.4067 (published 0.455 and 0.407). The frozen pipeline also reproduced (0.3763 and 0.3942), so
check 3 ran.

| Pooled macro-F1, each of 11 homes held out in turn | Observed | Null mean (2.5th to 97.5th percentile) | Excess over null mean | *p* |
| --- | ---: | ---: | ---: | ---: |
| **Meow, each cat's mean removed (primary)** | 0.455 | 0.329 (0.255 to 0.403) | 0.126 | 0.001 |
| Background, each cat's mean removed | 0.407 | 0.327 (0.258 to 0.397) | 0.080 | 0.016 |
| Meow minus background, mean removed | 0.049 | 0.002 (−0.102 to 0.103) | 0.047 | 0.16 |
| *Control:* meow, frozen pipeline | 0.376 | 0.309 (0.216 to 0.413) | 0.067 | 0.10 |
| *Control:* background, frozen pipeline | 0.394 | 0.349 (0.257 to 0.443) | 0.045 | 0.18 |
| *Control:* meow gain from removing the mean | 0.079 | 0.020 (−0.076 to 0.122) | 0.059 | 0.12 |

- **Counts.** 439 clips, 21 cats, 11 homes, 101 blocks. Labels can move for 18 cats (407 clips). The 3 cats with one situation
  (32 clips) keep theirs. No shuffle left every label unchanged. A non-fitting check found that 31% to 72% of clips changed label
  (mean 52%).
- **Home bootstrap of the observed scores** (C01's code, 10,000 resamples of homes): meow 0.376 to 0.534, background 0.331 to
  0.502, difference −0.030 to 0.127. These differ from Amendment 1's published intervals in the third decimal. This script
  numbers homes in a different order, so the same seeded draws pick different homes. The point scores agree.
- **The permutation *p* is conditional** on these 11 homes and this pipeline. It is not an interval for cats in general.

**What the control adds** (planned check; this reading was written after seeing it and is exploratory)

- Removing the mean raises the meow null from 0.309 to 0.329 on average. If that is the part of the mix that leaks through the
  mean, it is about 0.02, a quarter of the 0.079 gain. For the background it lowers the null, from 0.349 to 0.327.
- The gain itself is not above its own null (*p* = 0.12), and the frozen meow does not beat its within-cat null (*p* = 0.10). So
  the centred version carries within-cat information beyond the mix, but this test does not show that removing the mean is what
  adds it.

**What this changes**

- **For C01 ([#1](https://github.com/lazarevtill/pets2human/pull/1)):** its post hoc lead for the centred meow survives a
  stricter null that keeps each cat's number of blocks per situation. That is still no meow advantage over the background,
  which is C01's question.
- **For Amendment 1 of [#24](https://github.com/lazarevtill/pets2human/pull/24):** no change. Its finding, no evidence that
  removing each cat's mean makes C01 easier to repeat, does not depend on this.
- **For [#26](https://github.com/lazarevtill/pets2human/pull/26):** the frozen rule requires no qualification. Exploratory: the
  background arm also gains within-cat information when each cat's mean is removed, so the secondary analysis there should be
  read only as meow against background, never as a meow-specific calibration.

**Limits**

- Spent clips. This checks one exploratory result after many analyses of the same 439 clips.
- Session and room. Within a cat, each situation has its own sessions, and isolation is away from home. The null breaks those
  links as well as the clip-to-situation link, so a low *p* does not locate the signal in the voice.
- Block counts, not clip counts. The null keeps each cat's number of blocks per situation, but blocks differ in size, so each
  cat's clip mix moves (as the plan disclosed under *Clip counts*). Clip-weighted total-variation distance from the true mix,
  over the 1,000 seeded shuffles: mean 0.169, 97.5th percentile 0.221, max 0.244 (file names only, no fitting; measured by the
  checker and recomputed by the owner).
- Coarse shuffles. Three cats never move, and one movable cat (14 clips) has one block per situation, so its shuffles only swap
  whole situations.
- Eleven homes, one with 187 of 439 clips and 10 of 21 cats.
- One replay of the fitted null, by a second Claude agent running the same code (see Handoffs). No second implementation of the
  fitting has been run.

**One next discriminating test.** Remove from each centred meow feature what the same clip's centred background predicts
(a linear fit on training homes only), then rerun this within-cat null on the residual meow. If the residual still beats its
shuffles, the within-cat signal is not only room or session sound. Otherwise, it cannot be told apart from that sound. On these
spent clips this is exploratory; a confirmatory test needs new homes where the situations share a room.

**Sources and permission.** Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello,
[CatMeows 1.0.2](https://doi.org/10.5281/zenodo.4008297), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/);
cite [Ludovico et al. 2021](https://doi.org/10.1007/978-3-030-67835-7_20). Used: `dataset.zip` (MD5
`b5fa911bcd6514e39dfef6876f747df4`), 439 of 440 clips, checked by C01's digest, for local, non-commercial analysis and model
fitting. Changes: clips reduced to C01's sound features, then to pooled scores and quantiles. Published: those aggregates and
original code. Not published: clips, file names, cat, owner or session codes, features, predictions, null scores per
permutation or models. Open gap, as before: the dataset paper names CC BY 4.0; the stricter archive terms are followed. No other
external input.

## Reproduce

```sh
set -eu
work=$(mktemp -d)
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/c01_requirements.txt
"$work/env/bin/python" -m unittest tests.test_c01_composition_null
curl -fL --retry 5 --retry-all-errors -o "$work/dataset.zip" https://zenodo.org/api/records/4008297/files/dataset.zip/content
"$work/env/bin/python" - "$work/dataset.zip" <<'PYTHON'
import hashlib
import sys
from pathlib import Path
if hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != "214000280e6ef33b10e39ef063ccc1f2f83d789ab57f2a5d111da63b06f659ae":
    raise SystemExit("unexpected CatMeows archive")
PYTHON
unzip -q "$work/dataset.zip" -d "$work/WAVS"
"$work/env/bin/python" -m experiments.c01_composition_null "$work/WAVS/dataset" | diff - research/runs/2026-12-22-c01-cat-mean-composition-null.json
```

It uses two processes and took 159 s on the run machine. The unit tests use synthetic numbers only.

## Handoffs and track record

- **Track and PR:** C01, [PR #28](https://github.com/lazarevtill/pets2human/pull/28). Plan `0d27536`, code `ce31a52`.
  Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1); checks the centred version used in Amendment 1 of
  [PR #24](https://github.com/lazarevtill/pets2human/pull/24) and in the secondary analysis of
  [PR #26](https://github.com/lazarevtill/pets2human/pull/26).
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill is owner, data steward and analyst. Checker: a second Claude agent,
  below.
- **Self-checks.** Five synthetic tests: whole blocks move only inside a cat, the *p* formula counts ties, the verdict table,
  a planted within-cat signal reaches *p* = 1/20 while noise does not, labels fixed by cat are never moved, and the run stops
  before any shuffle if a published score is off by more than 0.001. A second implementation of the shuffles, without fitting,
  produced the same 1,000 label vectors. A second fitting implementation was not run.
- **Check of head `c6cf968` by a second Claude agent (Opus 5.5), 2026-12-22.** Not blind: it read the PR, including the
  plan, code, results and verdict. Outcome at that head: not a pass, because of one major wording problem, plus three minor
  ones; the numbers, verdict rule and privacy checked out. What it reran: the same code, not an independent implementation,
  `experiments.c01_composition_null` on the local CatMeows 1.0.2 copy (C01's digest passed). The output was byte-identical to
  the committed JSON (820 s on a loaded machine). A separate parse of the file names, without fitting, confirmed the counts,
  that 31.0% to 72.2% of labels changed per shuffle (mean 51.5%), and that no shuffle left every label unchanged. Every number
  in this record, the PR body, LOG and DISCOVERY_REVIEWS matched the JSON after rounding, and the verdict follows the frozen
  rule. The plan commit `0d27536` holds only the plan and precedes the code and results. A privacy scan of the diff found no
  clip names, cat or owner codes, features, predictions or models. All 21 test modules pass. Its four problems, corrected in
  `721484a` without touching the plan or rescoring: (1, major) the PR title, the PR body and the LOG row said the *gain* from
  removing the mean is not a leak, although only the centred score was tested and the gain's control has *p* = 0.117 (the
  plan's own table uses the same wording; see *What the verdict covers*); (2, minor) "keeps each cat's mix" overstated the
  null, which keeps block counts while the clip mix moves (Limits); (3, minor) the PR was marked ready before any check of the
  fitted result, which ROLES.md requires; this replay is that check, and it is a same-code replay, not an independent one;
  (4, minor) a note about internal tooling was replaced with plain wording.
- **Cleanup, 2026-12-22.** Only these handoff notes, the header, and this PR's LOG and DISCOVERY_REVIEWS rows were reworded
  to record the check's date, model, outcome and fixes. Nothing was refitted or rescored. The frozen title, decision table and
  code docstring still say "the gain" and stay unchanged (see *What the verdict covers*). A deterministic check found every
  rounded number above equal to the JSON, the plan section byte-identical to `0d27536`, the code and tests unchanged since
  `ce31a52`, and no clip name or cat, owner or session code in the diff.
- **Open:** an independent implementation of the fitted null, and the residual-meow test above.
- **Records:** [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
