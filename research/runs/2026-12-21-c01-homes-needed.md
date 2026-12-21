# Run: how many homes would settle whether a cat's meow beats its background?

- Status: **contradicted within scope**: 16 homes are too few for a repeat of C01 (plan frozen in `326d23f`,
  code in `d914661`, computed once). [Amendment 1](#amendment-1--2026-12-21-plan-written-before-any-score-per-home-was-computed)
  (plan `f8b688e`, code `2fc1330`): **inconclusive** for 34 homes with each cat's mean removed
- Species and scope: cats; a planning calculation for the next [C01](2026-12-21-c01-household-handle-control.md)
  test. It uses C01's published counts. It says nothing new about cats
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward, analyst and self-checker
- Date: 2026-12-21. Python 3.13, `experiments/c01_requirements.txt`
- [Output](2026-12-21-c01-homes-needed.json), SHA-256 `d94861d0cfcf0ab61413310cf5d0d4c174151b32da7d2e5a4b12ead56d6f3803`;
  [Amendment 1 output](2026-12-21-c01-cat-mean-removed.json), SHA-256 `8e265eec62dbdca157c1b9cb012c47d1ddf410609dd2183addf14231d9b4df86`

## Plan

**Question.** C01 compared the meow with the background of the same clips in 11 homes and was inconclusive. A
repeat needs new homes. The open [cat source audit](https://github.com/lazarevtill/pets2human/pull/18) asks for at
least 11 or 16 homes and calls them "floors, not power claims". Its best candidate, not released, has 34 homes.
Are such numbers enough?

**Claim under test.** *Sixteen new homes give at least an 80% chance of detecting a meow that beats its
background by 10 accuracy points.* Ten points means one more clip in ten labelled correctly than from background alone.

**Why it matters.** Asking people for private recordings, or making a translator test wait for them, is only
worth it if the answer could then be read. If 16 homes are too few, a "no difference" result would again mean nothing.

**Input.** Only [C01's aggregate output](2026-12-21-c01-household-handle-control.json) in this repository: for each
of the 11 homes, the number of clips and how many the vocal and background arms labelled correctly. It was computed
from CatMeows ([S03](../../SOURCES.md#source-ledger), CC BY-NC 4.0). No recording is opened and no model is fitted.

**Measure.** For each home, *d* = vocal accuracy − background accuracy. Homes count equally, because the target is a
new home, not a new clip. The spread of *d* between homes (standard deviation, *n* − 1) already includes the
noise from having few clips per home.

**Primary calculation, once.** Homes needed for 80% power in a two-sided one-sample *t* test at 0.05 (noncentral
*t*), when the true advantage is 0.10 and the spread is the one seen in C01. The 95% interval comes from the
chi-square interval of a standard deviation with 10 degrees of freedom.

| Interval for the homes needed | Verdict on "16 homes are enough" |
| --- | --- |
| Lower end above 16 | **Contradicted** |
| Upper end at or below 16 | **Supported** |
| Otherwise | Inconclusive: 11 homes cannot say how many are needed |

**Also reported, whatever it shows**

1. Homes needed for advantages of 0.05, 0.15 and 0.20, and the smallest advantage 11, 16 and 34 homes would detect.
2. *More clips instead of more homes?* The part of the spread that remains if every home had unlimited clips: the
   variance of *d* minus the mean of *(v(1−v) + b(1−b))/clips*. That subtraction treats the two arms and all clips as
   independent. Clips of one session are not, so the split is rough.
3. *Does the bell-curve assumption matter?* Power at 16 and 34 homes when new homes are drawn from the 11 observed
   ones, shifted to an advantage of 0.10 (20,000 draws, seed 20261221).
4. *Do tiny homes drive it?* The primary calculation again without homes that have fewer than 10 clips.
5. *The project's own measure.* C01 used pooled macro-F1. Its published intervals give a standard error (width ÷ 3.92),
   scaled by the square root of the number of homes. This is done for the frozen pipeline and for the version with each
   cat's mean removed, which C01 proposes to test next.

**Rival explanations.** One odd home could create the spread (checks 3 and 4). A better model could need fewer homes:
the spread belongs to this pipeline and these recordings, so the result is a planning figure for *a repeat of C01*, not a
law about cats. CatMeows homes differ greatly in size, and a new set with even numbers of clips could be steadier (check 2).

**Already seen before freezing.** C01's record, its pooled scores and intervals, and the counts of two of the 11 homes.
From the published intervals I worked out check 5 by hand: about 50 homes for the frozen pipeline and about 14 for the
version with each cat's mean removed, at an advantage of 0.10. **So check 5 is not a blind result**, and it already suggests
that the answer depends on the pipeline. The spread of *d* over homes has not been computed.

**Stop.** One run, then a second route as a self-check. No recording, no training, no contact with anyone.

## Results · 2026-12-21

**A repeat of C01 needs about 57 homes (95% interval 29 to 171) to detect a meow that beats its background by 10
points. Sixteen homes would find it 29% of the time, so the claim is contradicted.** In C01 the difference between
the two arms varied widely from home to home: the standard deviation was 0.26 (0.18 to 0.46).

**All these figures treat the 11 home scores as independent, and they are not.** Each score came from a model trained on the
other ten homes, so any two of those models share nine training homes. Neither the *t* test nor the resampling below models how
the scores would move if the models were trained on other homes. Read 57 as an estimate that takes C01's models as given, and
29 to 171 as a range under that assumption, not as a calibrated planning interval. Amendment 1 gives a rough,
probably too high estimate of what the overlap could add: 167 homes instead of 57 at C01's size.

| New homes | Chance of finding a 10-point advantage | Smallest advantage found 80% of the time |
| ---: | ---: | ---: |
| 11 (C01; the audit's floor for its repeat) | 21% | 25 points |
| 16 (the claim) | 29% | 20 points |
| 34 (the audit's best candidate) | 57% | 13 points |
| 57 | 80% | 10 points |

**This is the size needed *if* a 10-point advantage exists. It is not a sign that one is likely.** In the average C01 home the
background beat the meow by 15 points (95% interval −33 to +2, *p* = 0.08; exploratory, computed after the result). Homes count
equally there. Counting clips equally, as C01 did, the arms are close: −3 points in accuracy and −0.018 in macro-F1. Two of the
homes have only 5 clips; without them the average is −10 points (−30 to +10).

An advantage of 5 points would need 222 homes, 15 points 27, and 20 points 16.

**More clips per home do not replace homes.** With unlimited clips in every home the spread would still be about 0.21, and
36 homes would still be needed. This split is rough, as the plan says.

**A different pipeline may change the answer more than extra clips.** On C01's own pooled macro-F1, the frozen pipeline needs about 52
homes for 0.10, in line with the result above. The version with each cat's mean removed needs about 14. But that version led
the background by only 0.049 in C01, and an advantage of 0.05 needs about 55 homes. These figures were largely known before the
plan was frozen, and that version was chosen after C01's result, so its small spread may be partly luck.

### Checks

- **Shape.** Drawing new homes from the 11 observed ones gives 28% at 16 homes and 61% at 34, close to the *t*-test figures.
- **Tiny homes.** Without the two homes that have fewer than 10 clips: 57 homes again (27 to 201).
- **Self-check, second route.** A separate script with no shared code simulated the *t* test: 57 homes at the observed spread, 29
  and 171 at its limits, 30% power at 16 homes and 57% at 34. Same data and same agent, so this checks the arithmetic only. The
  [independent check](#results-of-amendment-1--2026-12-21-code-2fc1330-run-once-7-seconds) later rebuilt these figures from the clips.
- Six tests cover textbook sample sizes, the interval's coverage and the verdict.

### Limits

- **A planning figure from 11 homes.** The interval is wide, and even its lower end assumes a bell-shaped spread.
- **Overlapping training homes.** The 11 scores are treated as independent although their models share training data. Retraining
  variability is not in any figure above, so the true uncertainty could be larger.
- **It belongs to C01's pipeline and recordings.** A steadier model or more even recordings could need fewer homes.
- **The plan joined two tests.** The audit asks for 16 homes for the *abstention* test, which compares something else, and only 11
  for the repeat of C01. The conclusion for the repeat is therefore stronger than the claim: 11 homes have a 21% chance. Nothing
  here says how many homes the abstention test needs.
- The count of 34 homes comes from the audit in [PR #18](https://github.com/lazarevtill/pets2human/pull/18) and was not checked again here.
- Nothing here shows that meows beat background, and the per-home average points the other way. C01 stays inconclusive.

### What this changes

- **For new recordings:** a null result from C01's frozen pipeline could not rule out a 10-point advantage. With 11, 16 and 34 homes
  it would miss one 79%, 71% and 43% of the time.
- **For asking others for data:** with 34 homes, this pipeline finds 13 points or more reliably. A smaller advantage needs a pipeline
  that varies less between homes, fixed in advance.
- **For the translator:** the meow's advantage must be shown across dozens of homes, not dozens of clips.

**One next discriminating test.** Refit C01's harness with each cat's mean removed, publish its per-home counts, and run this
calculation on them unchanged, with the same interval rule: 34 homes are enough only if the whole interval for the homes needed is
at or below 34. With 11 homes in the pilot that takes an observed spread of about 0.11 or less. A spread near 0.26 would mean that version is no
easier to test per home. This reuses spent recordings, so it can only plan a study.

## Amendment 1 · 2026-12-21, plan written before any score per home was computed

**Why.** The next test above needs C01's model refitted, which the first plan ruled out. The owner has now approved that
refit. The first plan and its result stand unchanged.

**Question.** Is C01 easier to repeat when each cat's mean is removed from the sound features?

**Claim under test.** *With each cat's mean removed, 34 new homes give at least an 80% chance of detecting a 10-point advantage.*
Thirty-four is the size of the audit's best candidate collection.

**Input.** The 439 CatMeows 1.0.2 clips C01 admitted ([S03](../../SOURCES.md#source-ledger), CC BY-NC 4.0), checked by C01's own
digest. All are spent: C01 scored them many times. Nothing here can confirm anything about cats.

**Method.** C01's features, model, scaling and one-home-out folds, unchanged. The only change is the one its checker used: in both
arms, subtract from every feature that cat's average over all its clips. This uses the held-out cats' own clips without their labels.
Then the primary calculation above, unchanged, on the new counts per home. Nothing is tuned.

**Must hold first.** The pooled scores must match C01's published ones for this version (0.455 vocal, 0.407 background) and for the
frozen one (its JSON). Otherwise stop.

| Interval for the homes needed | Verdict on "34 homes are enough" |
| --- | --- |
| Lower end above 34 (a spread of about 0.29 or more) | **Contradicted** |
| Upper end at or below 34 (about 0.115 or less) | **Supported** |
| Otherwise | Inconclusive |

**This published rule can hardly return "supported".** Clip-count noise alone would give a spread near 0.18 in homes this unequal,
if the arms were independent (two homes have 5 clips each). I noticed that only now. The rule stays, because changing it
after publishing it would be worse, but an inconclusive verdict must not be read as "34 might do".

**Also reported, whatever it shows**

1. *Do the two versions differ in spread?* Both are scored on the same 11 homes, so their spreads are compared as a pair
   (Pitman–Morgan test, two-sided 0.05). With 11 homes only a large difference would show.
2. *Shared training homes* (raised in review). Leave out one home entirely, refit everything on the other ten, and take the mean
   advantage; do this for each home. The jackknife spread of those means includes retraining. With no retraining effect it equals the
   plain spread. Reported for both versions, with the homes needed at that spread. No verdict depends on it.
3. The first plan's checks 1 to 4 for the new counts, and the average advantage per home with its interval.

**Rival explanations.** A smaller spread may mean only that the centred model guesses more evenly, not that it hears more, so
accuracy per arm is shown too. Three of the 21 cats (32 clips) were recorded in one situation only; removing their mean also
removes what that situation did to the sound.

**Already seen.** The pooled scores and interval of this version, from which check 5 above gave about 14 homes on macro-F1; the clips
per home and situation. **Not seen:** any score per home for this version, or any jackknife figure.

**Stop.** One run of the published script, then a second route with C01's independent checker code. Output is aggregate only.

### Results of Amendment 1 · 2026-12-21 (code `2fc1330`, run once, 7 seconds)

**There is no evidence that removing each cat's mean makes C01 easier to repeat: 55 homes (28 to 163) against 57. The verdict on
34 homes is inconclusive, as the plan expected.** Both of C01's published scores reproduced first.

| | Frozen pipeline | Each cat's mean removed |
| --- | ---: | ---: |
| Average home: meow / background labelled correctly | 36% / 51% | 48% / 46% |
| Average advantage per home, points (95% interval) | −15 (−33 to +2) | +2 (−15 to +20) |
| Spread between homes | 0.264 | 0.258 |
| Homes needed for 10 points (95% interval) | 57 (29 to 171) | 55 (28 to 163) |
| Chance of finding 10 points with 34 homes | 57% | 59% |
| Spread when refitting is counted | 0.46 | 0.41 |
| Homes needed at that spread | 167 | 132 |

- **Eleven homes cannot tell the two spreads apart.** Their ratio is 0.98 (*p* = 0.94), but its 95% interval runs from 0.50 to 1.89.
  With the frozen spread as it is, that means anything from 16 to 199 homes for the adjusted version. The interval comes from turning
  the planned paired test around and was added after the result (correlation between the two versions' home advantages: 0.33).
- **No support for "about 14 homes".** Check 5 gave that figure for this version from macro-F1 pooled over clips. With homes counted
  equally the estimate is 55.
- **Shared training homes may matter.** Leaving out one home and refitting moves the average more than the plain spread implies.
  Taken at face value, 10 points would need 167 homes instead of 57. That is a rough figure and no forecast: this jackknife tends to
  overestimate, it is noisy with 11 homes, no interval compares 0.46 with 0.26, and retraining should matter less as training homes
  are added. Few homes drive it: the 187-clip home supplies 31% of the frozen version's jackknife variance, and one 27-clip home
  supplies 60% of the adjusted version's.
- **The adjusted version's lead is sensitive to that 27-clip home.** There its meow got 17 right and the background 4. Without that
  home the average advantage falls from +2 to −2 points, or to −8 when the model is refitted. I picked this home after seeing the result.
- **Tiny homes.** Without the two 5-clip homes this version needs 36 homes (18 to 126). With unlimited clips per home, 33. Neither
  settles 34.

**Independent check · 2026-12-22.** A second agent got only the frozen plan text and the clips, without any code or result from
this run, and wrote [its own code](../../experiments/c01_homes_check/blind_check.py). It found the same counts in all 11 homes for
both versions, including the frozen ones it had never seen. It also got the same spreads, homes needed with their intervals,
refitted spreads, *p* value and checks. It noted two points, both after the result:

- Clip-count noise from its plug-in estimate gives a spread of about 0.165, a little below the plan's rough 0.18.
- Some homes hold nearly one situation (in two homes, 45 of 48 and 20 of 20 clips are isolation). There *d* mostly shows which label
  each arm favours, which adds spread unrelated to the meow.

My own [second route](../../experiments/c01_homes_check/second_route.py), with the C01 checker's features and solver, agrees too.
Five tests cover the mean removal, the jackknife, the paired comparison, the verdict and stopping on a mismatch.

**What this changes**

- **For asking others for recordings:** at the spreads seen here, 34 homes would find a 10-point advantage 57% to 59% of the time and
  an advantage of about 13 points 80% of the time, if shared training is no issue. This test alone is a weak reason to ask.
- **For the design:** train the model once on CatMeows, freeze it, and score every new home once. The new homes' scores then share
  one fixed model. This removes variation from refitting across folds. The homes still need independent sampling.
- **For C01:** still inconclusive. The adjusted version's lead over the background is unconfirmed and sensitive to one home.

**One next discriminating test.** On new homes only: a model trained on CatMeows and frozen in advance, scored once, homes counted
equally. It needs recordings with at least two situations per cat, 10 or more clips per home and a clear non-commercial licence.
None is known; the [source audit](https://github.com/lazarevtill/pets2human/pull/18) lists the candidates.

**Sources and permission.** Ludovico, Presti, Cannas, Battini and Mattiello, [CatMeows 1.0.2](https://doi.org/10.5281/zenodo.4008297),
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); cite [Ludovico et al. 2021](https://doi.org/10.1007/978-3-030-67835-7_20).
Used: `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`), 439 of 440 clips, for local, non-commercial analysis and model fitting.
Changes: clips reduced to sound features, then to counts per numbered home. Published: those counts and original code. Not published:
clips, file names, cat or owner codes, features, predictions or models. Open gap: the dataset paper names CC BY 4.0; the stricter
archive terms are followed.

## Reproduce

```sh
set -eu
work=$(mktemp -d)
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/c01_requirements.txt
"$work/env/bin/python" -m unittest tests.test_c01_homes_needed
"$work/env/bin/python" -m experiments.c01_homes_needed | diff - research/runs/2026-12-21-c01-homes-needed.json
```

It takes seconds and downloads no recordings. Amendment 1 needs the CatMeows clips, unpacked outside the repository under their terms:

```sh
curl -fL --retry 5 --retry-all-errors -o "$work/dataset.zip" https://zenodo.org/api/records/4008297/files/dataset.zip/content
"$work/env/bin/python" - "$work/dataset.zip" <<'PYTHON'
import hashlib
import sys
from pathlib import Path
if hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != "214000280e6ef33b10e39ef063ccc1f2f83d789ab57f2a5d111da63b06f659ae":
    raise SystemExit("unexpected CatMeows archive")
PYTHON
unzip -q "$work/dataset.zip" -d "$work/WAVS"
"$work/env/bin/python" -m unittest tests.test_c01_cat_mean_removed
"$work/env/bin/python" -m experiments.c01_cat_mean_removed "$work/WAVS/dataset" | diff - research/runs/2026-12-21-c01-cat-mean-removed.json
repo=$(pwd)
(
  cd "$work"
  "$work/env/bin/python" -I "$repo/experiments/c01_homes_check/blind_check.py" "$work/WAVS/dataset"
  "$work/env/bin/python" -I "$repo/experiments/c01_homes_check/second_route.py" "$work/WAVS/dataset"
)
```

The independent checker writes its aggregate report to `$work/out.json`.

### Maintainer review · 22 December 2026

The first script checked the two published comparisons only after computing the follow-up statistics.
The revised script checks both before refitting on reduced cohorts. A mismatch in either comparison
now stops the run. Synthetic tests cover both failures. Codex reran the revised script with the
pinned archive for this noncommercial review. The aggregate output matched the original JSON
byte for byte. The replay used the same recordings. A separate calculation from the published
counts confirmed the estimates of 57 and 55 homes and the inconclusive verdict for 34 homes.
The proposed [new-home study](https://github.com/lazarevtill/pets2human/pull/26) still lacks eligible data.

## Handoffs and track record

- **Track and PR:** C01, [PR #24](https://github.com/lazarevtill/pets2human/pull/24). Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1).
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill was owner, data steward and analyst. A second Claude agent that saw only the
  plan text and the clips rebuilt both parts on 2026-12-22.
- **Open:** recordings from new homes, for the frozen-model test above.
- **Records:** [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
