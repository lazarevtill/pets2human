# Run: how many homes would settle whether a cat's meow beats its background?

- Status: **contradicted within scope**: 16 homes are too few for a repeat of C01 (plan frozen in `326d23f`,
  code in `d914661`, computed once)
- Species and scope: cats; a planning calculation for the next [C01](2026-12-21-c01-household-handle-control.md)
  test. It uses C01's published counts. It says nothing new about cats
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward, analyst and self-checker
- Date: 2026-12-21. Python 3.13, `experiments/c01_requirements.txt`
- [Output](2026-12-21-c01-homes-needed.json), SHA-256 `d94861d0cfcf0ab61413310cf5d0d4c174151b32da7d2e5a4b12ead56d6f3803`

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
29 to 171 as a range under that assumption, not as a calibrated planning interval.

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
  and 171 at its limits, 30% power at 16 homes and 57% at 34. Same data and same agent, so this checks the arithmetic only.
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

## Reproduce

```sh
python3.13 -m venv env && env/bin/pip install -r experiments/c01_requirements.txt
env/bin/python -m unittest tests.test_c01_homes_needed
env/bin/python -m experiments.c01_homes_needed | diff - research/runs/2026-12-21-c01-homes-needed.json
```

It takes seconds and downloads no recordings.

## Handoffs and track record

- **Track and PR:** C01, [PR #24](https://github.com/lazarevtill/pets2human/pull/24). Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1).
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill filled all four. There was no independent checker.
- **Open:** the spread between homes of the version with each cat's mean removed.
- **Records:** [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
