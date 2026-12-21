# Run: do ten cats in one home keep a recognizable meow from month to month?

- Status: **supported within scope**: ten cats, one home (plan frozen in `ae60694`, scored once)
- Species and scope: cats; the ten Maine Coon cats of CatMeows that share one owner and home
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; a separately started agent should check the result
- Date: 2026-12-21. Runtime: Python 3.13, [pinned packages](../../experiments/cat_identity_one_household_requirements.txt)
- Command: `python -m experiments.cat_identity_one_household WAV_DIR`

## Question

Take two of these cats and recordings of both from two sessions, about a month apart. Do their
meows show which recording belongs to which cat, better than chance **and** better than the
non-vocal audio around the same meows?

The cats share home, owner, breed and headset model, so none of these can tell them apart.

## What is known, and what is new

| Prior work | Result | What it leaves open |
| --- | --- | --- |
| [Russo, Schild and Knörnschild 2025](https://doi.org/10.1038/s41598-025-31536-7) | 14 cats, 276 meows: 63.2% named correctly, against 84.6% for purrs | Leave-one-clip-out. Cats came from 12 homes and 2 shelters. We found no session split or background control |
| [Sedova et al. 2023](https://doi.org/10.1163/1568539x-bja10239) | 11 cats: 79.2%, permutation chance 22.9% | Each cat called from its own enclosure; no session split stated |
| [Scheumann et al. 2012](https://doi.org/10.1186/1742-9994-9-36) | Kitten isolation calls differ between individuals | Kittens, one kind of call |
| [Schalz, Meekings and Dickins 2021](https://escholarship.org/uc/item/304034cn) | People tell six cats apart by meow: 70% correct, 62% with pitch equalized | Owner-made recordings; sessions not described |
| [Stowell et al. 2019](https://doi.org/10.1098/rsif.2018.0940) | Background alone can identify individual birds | No cats |
| [Preprint, October 2026](https://doi.org/10.64898/2026.10.08.757537) | 13 datasets, 9 species. In three species, random clip splits added 0.20 to 0.51 to accuracy | Eight birds and a bat, no cats |

CatMeows itself has been used to classify situation and breed. Our search found no test of
individual identity on it, and no cat study that both holds out sessions and scores the
background. The search was not exhaustive.

**What the search changed.** [A paper on the same ten cats](https://doi.org/10.3390/ani10122390)
says each situation was repeated three times "at a one-month interval", so the session number
is a meaningful gap and became the primary split. The two re-identification papers led to the
background arm and to check 4. The listening study led to the pitch check.

## Competing explanations

| Explanation | Meow, other session | Handles, other session | Meow minus handles | Pitch and duration only |
| --- | --- | --- | --- | --- |
| Cats have a stable individual meow | above 0.5 | near 0.5 | above 0 | above 0.5 |
| Session identity posing as cat identity | 0.5 | 0.5 | 0 | 0.5 |
| Cat-specific background (recorder noise, fur or collar sounds) | above 0.5 | above 0.5 | 0 or below | 0.5 |
| Cat-specific headset fit or unit that only colors loud sound | above 0.5 | near 0.5 | above 0 | 0.5 |
| Sex or body size only | above 0.5 | near 0.5 | above 0 | above 0.5, but 0.5 within a sex |

The primary test separates the first row from the next two. Checks 2 and 3 address the last two.

## Source and eligibility

CatMeows 1.0.2 by Ludovico, Ntalampiras, Presti, Cannas, Battini and Mattiello,
[10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip`, MD5
`b5fa911bcd6514e39dfef6876f747df4`. The Zenodo record says CC BY-NC 4.0 and the
[dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20) says CC BY 4.0; this run follows
the stricter record. No audio, file name, cat code or owner code is published.

- All 440 clips, minus one filename error: a cat's minority owner code is dropped, as in
  [C01](https://github.com/lazarevtill/pets2human/pull/1). 439 remain.
- *Test cats:* the home with the most cats. 10 cats (6 female, 4 male), 187 clips. They are
  numbered C01 to C10 by clip count: 40, 39, 24, 19, 15, 14, 14, 10, 7, 5.
- *Metric cats:* the other 10 homes, 11 cats, 252 clips. They set the feature scaling and are
  never scored.

## Grouping

A **block** is one cat, one situation and one session number: 49 blocks. A **cell** is one
situation and one session number. Blocks per cell for sessions 1, 2, 3: brushing 9, 6, 8;
food 3, 2, 5; isolation 7, 3, 6.

Every cat has blocks in at least two session numbers. The two sides of a comparison always have
different session numbers, whatever the situation, because sessions with the same number may
share a day and a headset fitting.

## Measurement

**Arms.** Same clips, same steps.

- *Vocal:* samples from 0.5 s to 0.5 s before the end. 26 features.
- *Handles:* the first 0.4 s and the last 0.4 s. 25 features.

**Features.** As in C01: subtract each segment's mean; 200-sample symmetric Hann frames every 80
samples; 256-point power spectrum of integer samples; 20 unnormalized triangular HTK-mel bands,
100–3800 Hz; natural log of (band + 1); orthonormal DCT-II, coefficients 0–12. Keep the mean over
frames of coefficients 1–12 and the population SD of coefficients 0–12. The mean of coefficient 0
is recording level and is left out, because gain could mimic identity. The vocal arm adds log
duration in seconds.

**Scaling, from the metric cats only, separately per arm.** Subtract each metric cat's mean;
S = summed cross-products / (252 − 11). With s the square roots of its diagonal and R its
correlation matrix, use W = diag(1/s) · (0.5 R + 0.5 I)^(−1/2), the symmetric root. This makes
ordinary within-cat variation about equal in all directions. A block vector is the mean over its
clips of x·W.

## Primary statistic

For two cats i, j and two cells u, v with different session numbers, where both cats have a
block in both cells, the match is correct if

`a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i`

with a the block vectors in u and b those in v. This asks whether the true pairing fits better
than swapping the two cats. A tie counts 0.5. Anything common to a situation or a session cancels.

There are 133 such matches from 38 pairs of cats, covering all ten cats. **Matching accuracy**
averages the matches within each pair of cats, then the 38 pairs equally. Chance is 0.5, and
cats with many clips get no extra weight. No setting is tuned and nothing is fitted to the test cats.

**Null.** Within each cell, shuffle the cats among whole blocks, independently between cells.
Clips never leave their block. 20,000 orders including the true one, seed 20261221, the same
orders for both arms. p is the share of orders scoring at least the true value.

**One primary p-value.** The claim needs both comparisons, so this is an intersection-union test:

- p1: vocal accuracy above chance
- p2: vocal minus handles (Δ) above zero
- **p = max(p1, p2)**, one-sided

One-sided is justified because accuracy below chance, or a background that beats the meow, would
not be evidence for a vocal signature in any form. p1 is exact if blocks in a cell are
exchangeable when no stable cue exists. p2 is not exact when both arms carry a cue; its error
rate was checked by simulation (below).

**Effect size.** Vocal accuracy and Δ, with 95% intervals from leaving out one cat at a time
(jackknife, t with 9 degrees of freedom). The cat is the unit.

## Decision rule

This is one of five primary tests in the program, with Holm correction across five primary tests at 0.05.

- *Supported within scope:* p survives Holm. p ≤ 0.01 always does; between 0.01 and 0.05 it
  depends on the other four.
- *Contradicted (falsifier):* p > 0.05 and either the Δ interval lies below 0, or the vocal
  interval lies below 0.75, halfway from chance to perfect.
- *Inconclusive:* anything else.
- *Limit on wording:* if the test is supported but check 3 has vocal p > 0.05, the finding is
  "cat plus headset", not "voice".

Handles with p ≤ 0.05 will be reported as background that identifies cats, whatever the verdict.

## Secondary checks

Reported whatever they show. They cannot change the verdict, and their p-values are uncorrected.

1. **Other session and other situation:** 61 matches, 23 pairs, 9 cats.
2. **Same-sex pairs only:** 50 matches, 17 pairs, 10 cats.
3. **Pitch and duration instead of the spectrum:** median, 10–90% spread, and last-third minus
   first-third change of log2 F0, plus log duration. A headset's fit can color a voice but cannot
   move its pitch. F0 comes from the autocorrelation method of Boersma (1993), 100–1333 Hz; exact
   settings are in `pitch()`.
4. **Ten-way naming, for comparison with published figures:** nearest centroid, balanced accuracy,
   chance 0.10, scored leaving out one clip and leaving out the whole session number, both arms.
   The gap shows how much the usual method gains from hearing the same session.

## Error rate and power

2,000 synthetic studies per row, using the real clip counts and synthetic features, no audio:
`python -m tests.test_cat_identity_one_household --simulate 2000`

| Synthetic truth | Vocal | Handles | p ≤ 0.05 | p ≤ 0.01 |
| --- | --- | --- | --- | --- |
| Session effects only | 0.50 | 0.50 | 1.4% | 0.2% |
| Same background signature in both arms, weak | 0.64 | 0.65 | 4.3% | 0.7% |
| Same, stronger | 0.79 | 0.79 | 3.1% | 0.5% |
| Same, half masked by the meow | 0.60 | 0.79 | 0.1% | 0% |
| Background signature in two cats only | 0.67 | 0.67 | 2.7% | 0.4% |
| Stable voice | 0.72 | 0.50 | 60% | 33% |
| Stable voice | 0.79 | 0.50 | 82% | 60% |
| Stable voice | 0.85 | 0.50 | 94% | 79% |
| Stable voice | 0.89 | 0.50 | 98% | 90% |
| Stable voice plus weak background signature | 0.89 | 0.65 | 78% | 47% |

False positives stay below 5% in these rows. Seven variants with other signature shapes and session
noise gave at most 4.7% at 0.05 and 1.1% at 0.01. **One rival does get through:** if the meow segment
picks up the same cat-specific background 1.5 times more strongly than the handles do, the test calls
it a voice in 26% of studies. Check 3 is there for that case.

The smallest effect found with 80% power is a true accuracy of
about 0.79 at p ≤ 0.05, or 0.85 at p ≤ 0.01. A weaker signature will probably end inconclusive.
The intervals covered the average Δ in 98% or more of the studies, so they are somewhat wide.

This test was chosen over a cosine version, which was more powerful but gave up to 8% false
positives, and over a jackknife p-value, which was less powerful. Only simulations informed that choice.

## Already inspected

- File-name counts by cat, sex, situation and session.
- These clips were scored for situation in C01, not for identity. Its harness, results and post
  hoc checks were read. Two of those bear on this question: subtracting each cat's average raised
  the vocal score from 0.376 to 0.455 macro-F1, and random clip splits seemed to reward
  recognizing the session. Both were found after the fact. They motivate this test and are not
  evidence for it.
- C01 found clip edges that repeat within a session. A new check took the loudest 0.25 s of each
  test-cat clip and searched every clip from another session number: no match above r = 0.90 in
  20,960 comparisons.
- Feature ranges on the metric cats only, pooled over clips: all finite, none constant, median F0
  552 Hz (5–95%: 376–790 Hz).
- No acoustic measure of the test cats has been computed by cat.

## Known limits

- Ten cats, one home, one breed. A positive result would say these cats differ, not how well it
  works for cats in general. Three cats have ten clips or fewer.
- The handles are near the recorder's codec floor (C01), so they are a weak detector of headset
  effects. The papers do not say whether all cats wore the same headset unit. Check 3 is the only
  guard against both.
- The meow segment also contains background.
- The one-month gap is reported for the situations; which sessions shared a day is not stated.
- Sex is a real vocal cue but not an individual one. The same-sex check has few pairs.
- The papers do not say whether the cats are related. Related cats may sound more alike.
- Features are averages over a whole meow. A stronger model could find a signature this one misses.
- Recognizable to this method does not mean recognized by cats or people.

## What this decides for the translator

- **If supported:** one model for all cats would mix who is calling with what is happening.
  Learning each animal's own baseline from a few sessions becomes a requirement, and every
  evaluation must keep calibration and test sessions apart.
- **If contradicted:** per-animal calibration is not a priority, and one shared model stays the
  default. If the handles identify the cats, calibration would mostly learn the recorder, so
  background-robust features come first.
- **If inconclusive:** neither choice is settled.

This test says nothing about meaning, feelings or intent.

## Results

Scored once from a clean export of `ae60694`. [Aggregate output](2026-12-21-cat-identity-one-household.json).
Everything above this heading is the frozen plan; only the status line has changed.

**Verdict under the frozen rule: supported within scope.** Meows matched the right cat across
sessions better than chance, and better than the background of the same clips.

| Matching accuracy, chance 0.50 | Estimate | 95% interval | p |
| --- | --- | --- | --- |
| **Meow** | 0.871 | 0.720 to 1.000 | 0.00005 |
| Handles (background) | 0.505 | 0.221 to 0.789 | 0.48 |
| **Meow minus handles** | 0.366 | 0.021 to 0.712 | 0.00025 |

The primary p is the larger of the two, 0.00025. It is below 0.01, so it survives Holm correction
across the five tests whatever the others show. Leaving out any one cat keeps the meow at 0.84–0.91.

| Secondary check | Meow | 95% interval | Handles |
| --- | --- | --- | --- |
| Other session **and** other situation, 9 cats | 0.746 | 0.477 to 1.000 | 0.404 |
| Same-sex pairs only | 0.942 | 0.808 to 1.000 | 0.452 |
| Pitch and duration instead of the spectrum | 0.854 | 0.667 to 1.000 | 0.505 |

| Ten-way naming, chance 0.10 | Same session allowed | Other session only |
| --- | --- | --- |
| Meow | 0.615 | **0.391** |
| Handles | 0.147 | 0.115 |

Read these two tables together. Telling *two* cats apart is the easier task; naming one cat out of ten across
sessions works about 39% of the time. The usual method, which lets the same session sit on both
sides, reports 62%.

The pitch check has p < 0.05, so the plan's limit to "cat plus headset" does not apply. That makes
a headset effect less likely; it does not rule one out.

**Input check added after scoring.** Following the [maintainer's review of PR #1](https://github.com/lazarevtill/pets2human/pull/1),
the runner now stops unless all 440 clips match the pinned release exactly. The scoring code and the decision rule are unchanged, and a rerun gives the same output.

### Independent replay

A separate Claude agent rebuilt the test from the plan and saved its numbers before opening the
harness or the result. Accuracies, intervals, counts and the verdict match. Its p was 0.0004;
swapping two cats with equal clip counts gives 0.00025 exactly, and 200,000 shuffles give 0.0005.
With another pitch method the pitch check gives 0.80. Its
[scripts](../../experiments/cat_identity_check) are kept as they ran, with fixed container paths.
This is a second implementation on the same recordings by another AI agent, not new cats.

It found no leakage and no bug that changes the outcome. The harness makes three choices the plan
does not state: it clips intervals at 0 and 1, averages block means for the ten-way centroids, and
breaks ties in cat order by counts per cell.

### Attacks on the result, all post hoc

| Rival | What would have broken the finding | What happened |
| --- | --- | --- |
| Fixed coloring by the headset | Chance once spectral tilt or averages are removed | Held: 0.84 without tilt, 0.74 from variation alone, 0.71 from pitch alone |
| Loudness | Chance at equal level | Held: 0.86 at equal level with added noise |
| Different headset units | Noise floor that marks the cat across sessions | Not seen: 0.52 |
| Sessions that are really one recording | Shared audio between sessions | None found |
| Background inside the meow | Chance after mixing in other cats' background | Held: 0.83 |
| One or two cats carry it | Collapse without them | Meow held at 0.79 or more in all 45 pairs of cats removed |
| Sex or pitch alone | Chance within a sex or without pitch | Held: 0.94 and 0.80 |

**Where it is weaker.** These concern the second half of the claim, that the meow beats the background:

- Removing two cats at a time pushes that p above 0.01 in 12 of 45 cases and above 0.05 in 2 (worst 0.068).
- Shuffling whole cat-days, a stricter unit than the plan's blocks, gives p between 0.003 and
  0.055 for it, depending on weighting. The meow against chance stays at p ≤ 0.0001 there.
- The plan's simulation did not include effects shared by a cat's whole day. With large ones, the
  primary test falsely passes 0.01 in 1.3–1.7% of studies instead of at most 1.1%.
- The handles are a limited control. Even within one recording they match cats only 77–79% of the time.
- Peak level (0.72) and one property of the digital samples (0.63) carry some identity.

**Corrections to the plan's sources.** The 12 homes and 2 shelters in Russo and coauthors cover all
27 of their cats, not only the 14 in the meow analysis. The ten cats here were 1 to 13 years old,
which the plan omits. [MeowSense](https://github.com/sbor3937/MeowSense) had already blamed
recognition of the cat for inflated random splits on these clips, and should have been listed.

## Conclusion

In one home, ten Maine Coons' meows carried cat-specific acoustic cues that matched across
sessions reported a month apart (pairwise accuracy 0.87, chance 0.50). Background at the edges of
the same clips did not show this (0.50), though that control is weak. We found no earlier test of
individual identity on these recordings.

This does not show that the cue is purely the voice, that it is separate from age or body size,
that it holds for other cats, or that cats or people use it.

**Strongest surviving confound:** a collar or headset fitted slightly differently for each cat, or
age and size, which the file names do not give.

**For the translator:** a model trained on several cats can mix up who is calling with what is
happening. Evaluation must keep a cat's sessions apart, and learning each cat's own baseline is
now a hypothesis to test on new households.

## Next test

Replicate on new cats. The [follow-up audit](2026-12-21-cat-identity-replication.md) of
[van Toor et al.](https://github.com/aster-droide/feline-age-prediction) counted 793 clips
under 112 cat codes for 111 reported cats. Although 23 codes have potentially usable repeat
recordings, unresolved reuse terms, missing dates and the lack of documented background
audio still block the test.

## Handoffs and track record

- Track ID: T-9. Parent: C01. Plan commit: `ae60694`.
  [PR #9](https://github.com/lazarevtill/pets2human/pull/9).
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles; a coordinating agent reviewed the plan and ran the score. Checker: a separate agent.
- Unresolved: no human has checked the audio or the code, and there is no replication on new cats.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md),
  [proposed finding](../../discoveries/README.md).
