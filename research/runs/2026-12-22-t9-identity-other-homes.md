# Run: do the CatMeows cats outside the ten-cat home keep a recognizable meow across sessions?

- Status: **supported within scope**: 8 cats in 8 homes of the same dataset (plan frozen in `7a4a5d7`,
  code in `fe8cfc5`, scored once)
- Species and scope: cats; the CatMeows cats that live outside [T-9](2026-12-21-cat-identity-one-household.md)'s
  ten-cat home and were recorded under at least two session numbers
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  acts as track owner, data steward and analyst; a second Claude agent (Opus 5.5) checked the head,
  not blind (see handoffs)
- Date: 2026-12-22. Runtime: Python 3.13, [T-9's pinned packages](../../experiments/cat_identity_one_household_requirements.txt)
- Command: `python -m experiments.cat_identity_other_homes WAV_DIR`. [Output](2026-12-22-t9-identity-other-homes.json),
  SHA-256 `382da74f9b81fd1da45bb2aec74e04dafa06d822749c2d56641a424ac4c78d51`

## Question

T-9 found that ten Maine Coons in one home could be told apart by their meows across sessions,
better than by the background of the same clips. Does the same test, with the cohorts swapped, find
the same for the other CatMeows cats, which each live in a different home?

**Claim under test.** For two of these cats and recordings of both from two different session
numbers, the meow shows which recording belongs to which cat better than chance **and** better than
the non-vocal audio at the edges of the same clips.

**What is new, and what is not.** Same dataset, same harness, same features and statistic as T-9;
only the cohorts change roles. It is a second cohort of cats in the same release, **not an
independent replication**: same recording project, recorder type and authors. It differs from T-9 in
one way that matters: every pair of test cats is also a pair of homes. In T-9 home, owner, breed and
headset model were constant; here each cat's home, room and owner travel with the cat, so the
background control carries more weight.

## Competing explanations

| Explanation | Meow, other session | Handles, other session | Meow minus handles | Pitch and duration only |
| --- | --- | --- | --- | --- |
| Cats have a stable individual meow | above 0.5 | near 0.5 | above 0 | above 0.5 |
| Session identity posing as cat identity | 0.5 | 0.5 | 0 | 0.5 |
| Home background (room, noise, recorder) that stays with the cat | above 0.5 | above 0.5 | 0 or below | 0.5 |
| Home-specific headset fit or gain that only colors loud sound | above 0.5 | near 0.5 | above 0 | 0.5 |
| Sex only | above 0.5 in mixed pairs | near 0.5 | above 0 | above 0.5 |

The primary test separates the first row from the next two. The pitch check addresses the fourth.
Sex can explain only the pairs that include the one male.

## Source and eligibility

CatMeows 1.0.2 by Ludovico, Presti, Cannas, Battini and Mattiello,
[10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip`, MD5
`b5fa911bcd6514e39dfef6876f747df4`. The Zenodo record says CC BY-NC 4.0 and the
[dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20) says CC BY 4.0; this run follows the
stricter record: local, non-commercial research with credit. No audio, file name, cat code, owner
code, feature, prediction or model is published; only counts and scores.

Admission as in T-9 (the harness refuses anything but the 440 pinned clips): one filename error is
dropped (a cat's minority owner code), 439 clips remain, 21 cats in 11 homes.

- *Metric cats:* T-9's home with the most cats. 10 cats, 187 clips. They set the feature scaling
  and are never scored. Their T-9 identity results are known (see "Already inspected").
- *Test cats:* every cat outside that home with blocks in at least two session numbers. Recount from
  file names: **8 cats in 8 homes**, 213 clips, all European Shorthair, 7 female and 1 male. Clips per
  cat: 54, 48, 27, 27, 26, 21, 5, 5. Session numbers per cat: 2, 2, 3, 3, 3, 3, 3, 4.
- *Not used:* 3 cats (5, 14 and 20 clips) recorded under one session number only. They cannot enter
  any match.
- **Stop rule:** fewer than 5 test cats would stop the run as underpowered. Eight qualify.

## Grouping

A **block** is one cat, one situation and one session number: 47 blocks. A **cell** is one situation
and one session number. Blocks per cell for sessions 1, 2, 3 (and 4): brushing 6, 6, 6; food 5, 5, 4;
isolation 4, 7, 3, 1. All ten cells are T-9's cells.

The two sides of a comparison always have different session numbers, whatever the situation.

## Measurement

Unchanged from T-9 and taken from its code (`experiments/cat_identity_one_household.py`, imported,
not edited):

- *Vocal arm:* samples from 0.5 s to 0.5 s before the end. Mean of mel-cepstral coefficients 1–12,
  SD of 0–12, plus log duration: 26 features.
- *Handles arm:* the first 0.4 s and the last 0.4 s. Same cepstra without duration: 25 features.
- *Pitch arm (secondary):* median, 10–90% spread and last-third minus first-third change of log2 F0,
  plus log duration.

**Scaling, from the metric cats only, separately per arm.** Subtract each metric cat's mean;
S = summed cross-products / (187 − 10). W = diag(1/s) · (0.5 R + 0.5 I)^(−1/2), as in T-9. A block
vector is the mean over its clips of x·W. Nothing is fitted on the test cats, and no setting is tuned.
The metric cats are Maine Coons and the test cats European Shorthairs; a mismatched W can cost power,
but it cannot create a false signal, because it does not depend on the test cats' labels.

## Primary statistic

For two cats i, j and two cells u, v with different session numbers, where both cats have a block in
both cells, the match is correct if `a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i` (a: block vectors in u,
b: in v); a tie counts 0.5. Recount from file names: **128 matches from 24 pairs of cats, covering all
8 cats.** **Matching accuracy** averages the matches within each pair, then the 24 pairs equally.
Chance is 0.5.

**Null.** Within each cell, shuffle the cats among whole blocks, independently between cells.
20,000 orders including the true one, seed 20261221, the same orders for every arm. p is the share of
orders scoring at least the true value, one-sided.

**One primary p-value** (intersection-union, as in T-9): p1 vocal accuracy above chance, p2 vocal
minus handles (Δ) above zero, **p = max(p1, p2)**.

**Effect size.** Vocal accuracy and Δ, with 95% intervals from leaving out one cat at a time
(jackknife, t with 7 degrees of freedom), clipped to the possible range as T-9's code does. The cat is
the unit.

## Decision rule and falsifier

This test sits outside the program's family of five primary tests; it uses T-9's Holm-safe threshold.

- *Supported within scope:* p ≤ 0.01 **and** the Δ interval lies above 0.
- *Contradicted (falsifier):* p > 0.05 **and** either the vocal interval's upper end is below 0.75
  or the Δ interval's upper end is below 0.
- *Inconclusive:* anything else.
- *Limit on wording:* if vocal p ≤ 0.01 while the Δ interval reaches 0 or below, the finding is
  "cat plus home", not "voice". If the test is supported but the pitch arm has vocal p > 0.05, the
  finding is "cat plus headset or home", not "voice".
- Handles with p ≤ 0.05 are reported as background that identifies cat and home together, whatever
  the verdict.

## Also reported, whatever they show

They cannot change the verdict; their p-values are uncorrected.

1. **Other session and other situation:** 74 matches, 22 pairs, 8 cats.
2. **Pitch and duration instead of the spectrum** as the vocal arm, against the same handles, on the
   primary matches.
3. Per-cat vocal and handles accuracy for numbered cats, and the range when one cat is left out.

## Pre-score audit

Before scoring, the harness repeats T-9's check for audio shared between sessions: the loudest 0.25 s
of each test clip is searched in every test clip from another session number. If any match exceeds
r = 0.90, the run stops before scoring and reports the count; the question is then blocked by data,
not answered.

## Rival explanations this design cannot remove

- **Home.** Each test cat is its own home. The handles are T-9's control for background, but they sit
  near the recorder's codec floor (C01), so a home's room acoustics inside the meow could pass the
  primary test. The wording rule above applies; a support verdict would still mean "cat or its home".
- **Session meaning.** A one-month interval is documented for the ten Maine Coons; for these cats the
  interval between session numbers is not verified here. Session numbers are treated as different
  recording occasions.
- **Size.** 8 cats and 24 pairs, two cats with 5 clips. T-9 needed a true accuracy of about 0.85 for
  80% power at 0.01 with ten cats; this cohort is smaller and an inconclusive result is likely unless
  the effect is as large as in T-9.

## Already inspected

- File-name counts by cat, home, sex, breed, situation and session (above), and the release check.
- T-9's published results on the ten-cat cohort, its post hoc attacks and its blind replay.
- In T-9 these 252 clips set the scaling, and pooled feature ranges were looked at (all finite, median
  F0 552 Hz). C01 and its follow-ups scored all 439 clips for **situation**, not identity. To our
  knowledge no identity score has been computed on these cats; none has been computed in this run.

## Error rate and power (added 2026-12-22 after the plan commit, before scoring)

Synthetic features only, no audio: T-9's simulation with the cohorts swapped, on this cohort's real
clip counts per cell, 1,000 studies per row, 1,000 shuffles each. It informs how to read the result
and changes nothing above. `python -m tests.test_cat_identity_other_homes --simulate 1000`

| Synthetic truth | Meow | Handles | p ≤ 0.05 | p ≤ 0.01 | Supported | Contradicted |
| --- | --- | --- | --- | --- | --- | --- |
| Nothing stable | 0.50 | 0.50 | 1.0% | 0.1% | 0% | 57% |
| Same background in both arms, weak | 0.65 | 0.65 | 5.6% | 0.7% | 0% | 7% |
| Same, stronger | 0.79 | 0.79 | 4.6% | 0.8% | 0% | 1% |
| Same, half masked by the meow | 0.61 | 0.79 | 0% | 0% | 0% | 31% |
| Background in two cats only | 0.67 | 0.68 | 2.7% | 0.5% | 0% | 1% |
| Stable voice | 0.64 | 0.50 | 34% | 15% | 7% | 8% |
| Stable voice | 0.72 | 0.50 | 64% | 38% | 21% | 1% |
| Stable voice | 0.79 | 0.50 | 86% | 65% | 40% | 0.1% |
| Stable voice | 0.85 | 0.50 | 94% | 84% | 62% | 0.1% |
| Stable voice | 0.89 | 0.50 | 98% | 92% | 77% | 0% |
| Stable voice plus weak background | 0.90 | 0.65 | 80% | 55% | 36% | 0% |

No background-only row was called supported. The requirement that the Δ interval lies above 0 costs
much of the power: a voice as strong as T-9's (0.87) is called supported in roughly 70% of studies,
and a weaker one usually ends inconclusive. Synthetic sessions are exchangeable and the background is
the same shape in both arms, so these rates do not cover a home effect that the meow picks up more
strongly than the handles do (T-9's rival that got through).

## What this decides for the translator

- **If supported:** cat-specific meow cues are not limited to one Maine Coon household, and per-cat
  calibration stays a requirement worth testing on new homes, with the home caveat above.
- **If contradicted:** T-9's result may be specific to that home or breed; per-cat calibration loses
  priority until new cats are tested.
- **If inconclusive:** T-9 stays a single-household finding.

This test says nothing about meaning, feelings or intent.

## Results

Scored once at `fe8cfc5`, in about 20 s on one process. [Aggregate output](2026-12-22-t9-identity-other-homes.json).
Everything above this heading is the frozen plan; the status and command lines, the plan commit
reference and the power section (marked) were added later, and the checker note in the role line and
the date in the power heading in the 2026-12-22 cleanup.

**Pre-score audit.** No audio shared between sessions: 0 matches above r = 0.90 in 30,206 directed
comparisons. Counts matched the plan: 213 test clips, 8 cats, 8 homes, 47 blocks, 128 matches from
24 pairs; 187 clips from 10 cats set the scaling; 3 single-session cats (39 clips) unused.

**Verdict under the frozen rule: supported within scope.** p = 0.00025 ≤ 0.01 and the Δ interval
lies above 0. Neither wording limit applies: the pitch arm alone has p = 0.00005.

| Matching accuracy, chance 0.50 | Estimate | 95% interval (8 cats, jackknife) | p | Leaving out one cat |
| --- | --- | --- | --- | --- |
| **Meow** | 0.788 | 0.492 to 1.000 | 0.00005 | 0.708 to 0.864 |
| Handles (background) | 0.443 | 0.121 to 0.766 | 0.78 | 0.342 to 0.534 |
| **Meow minus handles** | 0.344 | **0.012** to 0.677 | 0.00025 | 0.261 to 0.413 |

| Also reported (uncorrected) | Meow | 95% interval | Handles | Meow minus handles |
| --- | --- | --- | --- | --- |
| Other session **and** other situation: 74 matches, 22 pairs, 8 cats | 0.846 | 0.629 to 1.000 | 0.360 | 0.486 (0.087 to 0.885), p = 0.0001 |
| Pitch and duration instead of the spectrum: 128 matches, 24 pairs | 0.838 | 0.502 to 1.000 | 0.443 | 0.395 (−0.045 to 0.835), p = 0.00035 |

*Exploratory, read after scoring:* per numbered cat (in the JSON), the meow scored 0.50 to 1.00 and the handles 0.10 to 0.95. One cat
was matched almost perfectly by its handles (0.95) as well as by its meow (1.00): its home's
background alone identifies it. Read that cat as cat plus home. The handles did not identify the
cohort as a whole (p = 0.78), so the handles rule above does not apply.

**Next to T-9 (exploratory reading).** T-9's ten cats in one home: meow 0.871, handles 0.505, Δ 0.366. Here, with eight
cats in eight homes: 0.788, 0.443 and 0.344. The direction and the size of Δ are similar. The meow is
lower although these pairs also differ in home, which argues against a simple home effect. It does not
rule one out.

**Self-check (same agent, not independent).** A separate loop-based script recounted the cohort from
file names and recomputed the pairwise accuracies from T-9's features and scaling. It gave the same
values (0.78785, 0.44345 and 0.8384 for pitch; 24 pairs, 128 matches). It checks the pairing and
averaging, not the features, the shuffles or the intervals. It was a throwaway script, not committed,
so this self-check is not reproducible. The second agent's byte-identical rerun of the committed
harness (see handoffs) stands in for it; that rerun repeats the same code and is not an independent
reimplementation.

**Controls and remaining confounds.** The shuffle null holds situation and session fixed, and the
handles control a background that is the same in both arms. Not removed:

- **Home, room or recorder placement that colors the meow more than the handles.** Every pair here is
  two homes. The handles are 0.4 s near the codec floor, so they measure a home's room poorly. T-9's
  simulation found that this rival gets through when the meow picks up the background 1.5 times more
  strongly. The pitch arm resists colouring, which argues against it, but pitch cannot separate a
  cat from its home either.
- **Size and sex.** 7 of 8 cats are female; sex can explain only the few pairs with the one male. Age
  and body size are not in the file names.
- **A margin of 0.012.** The Δ interval only just clears zero, and it does so with 8 cats and 7
  degrees of freedom. The pitch-minus-handles interval does not clear zero. The p-values are far
  stronger than the intervals.

## Limits

- Same release, project, recorder type and protocol as T-9: a second cohort, **not an independent
  replication**. Nothing here is new data.
- 8 European Shorthair cats, 7 female; two cats have 5 clips each. The meow interval reaches below
  chance (0.49), so the size of the effect is poorly bounded.
- Session numbers were treated as separate occasions; their dates and spacing for these cats were not
  verified.
- Recognizable to this method does not mean recognized by cats or by people, and says nothing about
  meaning, feelings or intent.

## Conclusion

In eight CatMeows cats from eight homes, meows matched the right cat across session numbers better
than chance (0.79, chance 0.50) and better than the background at the edges of the same clips (0.44).
The cue is not confined to T-9's one Maine Coon household. Because each cat here is also its own home,
and the background control is weak, the claim is "cat-specific, or cat-and-home-specific, meow cues";
the evidence does not isolate the voice.

**For the translator:** pooled models can mix up who is calling with what is happening in more than one
home. Evaluations should keep each cat's sessions apart. Per-cat calibration remains a hypothesis
to test on new homes.

## Next test

Replace the 0.4 s handles with a stronger background arm: non-vocal stretches of at least 1 s
from the uncut session recordings in CatMeows `extras.zip` (already used by [T-8](2026-12-21-cat-call-order.md)),
on the same eight cats and the same matches. A meow that still beats a background that measures
each home's room would separate cat from home. A background that matches the meow would make this
result "cat plus home".

## Reproduce

```sh
python -m experiments.cat_identity_other_homes WAV_DIR > out.json   # needs the 440 pinned clips; about 20 s
python -m unittest tests.test_cat_identity_other_homes              # layout and synthetic checks
python -m tests.test_cat_identity_other_homes --simulate 1000       # power table; about 2 min on 2 processes
```

Python 3.13 with numpy 2.3.5 and scipy 1.16.3 ([requirements](../../experiments/cat_identity_one_household_requirements.txt)).
The scoring run used `python -I` with the repository on `sys.path` because it reads downloaded files.

## Sources and permission

**Credit correction after scoring.** The [Zenodo metadata](https://zenodo.org/api/records/4008297)
lists five creators. The original plan additionally named Stavros Ntalampiras,
a coauthor of the associated [classification paper](https://doi.org/10.3390/ani9080543).
The source credits now distinguish the deposit from that paper. The test and results are unchanged.

CatMeows 1.0.2 ([S03](../../SOURCES.md#s03-catmeows)) by Luca Andrea Ludovico,
Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello,
[10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip` (MD5
`b5fa911bcd6514e39dfef6876f747df4`). The Zenodo record's [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)
allows this non-commercial research use with credit; the [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20)
mentions CC BY 4.0 and the stricter term was followed. Subset: all 439 admitted clips were read
locally, 213 scored and 187 used only for scaling. Actions: cut, reduced to features and aggregate
scores, all on the local machine. Published: counts, scores and intervals for numbered cats, and
code. Not published: audio, file names, cat or owner codes, features, predictions or models. No new
recordings, interventions or playback. No other external inputs; T-9's prior-work citations (S40–S44)
were not reused here. Gap: none found for this use.

## Handoffs and track record

- Track ID: T-9 (second cohort). Parent: [T-9, PR #9](https://github.com/lazarevtill/pets2human/pull/9).
  Plan commit `7a4a5d7`, code commit `fe8cfc5`, [PR #29](https://github.com/lazarevtill/pets2human/pull/29).
- Track owner: @lazarevtill. Owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill,
  one agent in all three roles.
- Checker: a second Claude agent (Opus 5.5) checked head `32a0f71` on 2026-12-22, not blind (it read
  the PR). Verdict: pass with minor issues. It reran the scoring command on the local CatMeows 1.0.2
  clips (output byte-identical to the committed JSON, same SHA-256), reran the power simulation (all
  11 rows match after rounding), ran all test modules and the link checker (pass, 0 broken links),
  confirmed that the frozen plan text is unchanged since `7a4a5d7` apart from the status, command and
  plan-commit lines, that the verdict follows the frozen rule, that every number in the records
  matches the JSON, and that no file name or cat or owner code is in the diff. Not checked: that
  scoring ran only once, or per-cat clip counts against the real cat codes beyond the totals.
- Cleanup on 2026-12-22 (no rescoring; no change to the frozen question, design or rule): the
  discoveries index now says "cat- or home-specific" cues as the conclusion does; the power section
  heading carries its date; the SOURCES row names the creators and links the S03 ledger entry and
  Zenodo record; the self-check paragraph says it is not reproducible and points to the checker's
  rerun; the checker status is updated here, in the log, the discovery review and the PR.
- Output: plan, harness, tests, synthetic power table, one scored run, aggregate JSON, self-check.
- Unresolved: no independent reimplementation (the check reran the same code), no human check of
  audio or code, no new cats.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md),
  [proposed finding](../../discoveries/README.md).