# Run: how many homes would settle whether a cat's meow beats its background?

- Status: **proposed** (plan only, nothing computed on the per-home counts yet)
- Species and scope: cats; a planning calculation for the next [C01](2026-12-21-c01-household-handle-control.md)
  test. It uses C01's published counts. It says nothing new about cats
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward, analyst and self-checker
- Date: 2026-12-21. Python 3.13, `experiments/c01_requirements.txt`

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
