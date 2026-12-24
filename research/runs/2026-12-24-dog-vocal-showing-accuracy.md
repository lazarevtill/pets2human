# Run: when a dog shows where a toy is hidden, does vocalising mark the right box better than a silent look?

**Short answer: not shown.** In 20 dogs, comparing showings in the same phase and way of pointing and counting each dog once, 32.3% of the showings scored with vocalising and 33.2% of the others were at the right box (difference −0.9 points, 95% interval −7.3 to +4.9).
The answer depends on that weighting: dogs that vocalised often lean the other way. So a small advantage stays possible.

- **On hold since 24 December 2026:** whether the supplement may be used is open (see Permission). No further run on the workbook until the maintainer clears it. The result below was computed before that question came up.
- Status: **inconclusive**. Plan `d07345e`, amended before scoring at `2e00f35`, scored once at `2e00f35`. Rebuilt by a second agent from the plan alone, same numbers ([independent check](#independent-check))
- Species and scope: 30 pet dogs with their owners, 8 trials each. Only the dog knew which of four boxes held its toy. Tables of counts, no audio
- Track: [T-130](https://github.com/lazarevtill/pets2human/pull/130). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S426, Melanie Henschel, James Winters, Thomas F. Müller and Juliane Bräuer (2020), [Effect of shared information and owner behavior on showing in dogs](https://doi.org/10.1007/s10071-020-01409-9), Animal Cognition 23:1019–1034, Online Resource 2 (MD5 `f0d8fa31…`)
- Permission: the article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [publisher page](https://link.springer.com/article/10.1007/s10071-020-01409-9) lists Online Resource 2 with the article. No separate licence statement was identified for the file. [Springer Nature's licence form](https://cms-resources.apps.public.k8s.springernature.io/springer-cms/rest/v1/content/27848838/data/v1) (version 4.2.3, 2026) defines the article as "including any supplementary information". That form postdates the 2020 publication. The scope for this file remains under review. Hold further use of the workbook until that review is complete. Changes: counts recombined into totals. Rows per dog, with breed and age, are not published here
- Labels, coded from video by the authors: a **showing** is a pointing part (looking at a box, moving towards it, being next to it, standing up at it) together with, or within two seconds of, an attention part (looking at the owner, moving to the owner, or vocalising). **Vocalising** joins barks, howls and whimpers. None is a meaning or an emotion

## Question

A call can only help an owner find something if it comes at the right place. Here the right place is known, and the owner does not know it, so the owner cannot steer the dog towards it.

The authors list how often each kind of showing pointed at the right box, over all dogs together. For every way of pointing, the share with vocalising is higher: 0.31 against 0.25 to 0.29 next to a box, 0.47 against about 0.30 when moving towards it. They do not test this. It could come from the dogs: perhaps the dogs that vocalise are also the ones that show well.

**Hypothesis:** within the same dog, phase and way of pointing, showings with vocalising mark the right box more often than showings without.
**Rivals:** (1) dogs that vocalise show better in general; (2) they vocalise more in easy trials; (3) vocalising goes with a clearer way of pointing, such as standing up at the box.

## Seen before this plan

- The published averages above, so the direction is no surprise. The test is whether it survives inside dogs.
- Counts of showings per dog, with and without vocalising. 20 of the 30 dogs vocalised. **No showing was compared with the right box here.**
- With invented target boxes the primary number varies by 0.035. The real spread can be larger, because dogs differ. So a difference of about 0.10 to 0.15 could be found; one of 0.05 could not.

## Frozen comparison

- One **cell** is one dog, one phase of a trial (60 seconds or less) and one of the four ways of pointing. Used are cells with at least one vocal and one silent showing. This removes the three rivals. Opening a box is left out (4 vocal showings).
- **Primary number per dog:** share of vocal showings at the right box minus share of silent ones, averaged over the dog's cells with weights v·s/(v+s). **20 dogs**, each counted once.
- Mean over dogs, sign-flip p with 10,000 flips, 95% interval from 10,000 resamples of dogs. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05, above 0 | Supported: vocal showings mark the right box better |
| p below 0.05, below 0 | Contradicted: they mark it worse |
| Otherwise | Inconclusive |

Forecast: about +0.05, inconclusive.

## Secondary, reported whatever the primary says

1. Only phase 1, in which the owner sits still and cannot walk to a box.
2. Without trials in which the dog fetched the toy itself; without the authors' problem trials.
3. Each way of pointing alone.
4. The same number for the box the owner then picked instead of the right one.
5. **The owner's side:** does the owner pick the right box more often in phases with vocalising, within the same dog, condition and phase number?
6. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- Few dogs, and half of them vocalised rarely. One dog gives about a quarter of all vocal showings; counting each dog once limits its weight but makes rare callers noisy.
- One vocal bout can count in several cells at once, for example while the dog is next to a box and looks at it. Only the dog is an independent unit.
- Six dogs belong to three owners with two dogs each.
- Barks and whimpers are joined, so nothing can be said about a kind of call.
- A dog knows the place because it saw the toy being hidden. A better aim would not show that it vocalises in order to tell the owner.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `fdcb6f4`)

Nothing had been scored. The primary number and the verdict rule stay as they are.

- **Added sensitivity:** every cell counts the same inside a trial and every trial the same inside a dog. A trial with many repeated showings then weighs no more than one with few.
- **Added counts:** dogs, trials and matched cells behind the primary number.
- **What a positive result would mean:** where a dog shows in both ways, its vocal showings hit the right box more often. The vocalising is scored together with a pointing part, so this would not show that the sound itself names a box, nor that it makes the owner find the toy.

## Command

`TABLE.xlsx` is Online Resource 2; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_dog_vocal_showing_accuracy
python -m experiments.dog_vocal_showing_accuracy inspect TABLE.xlsx
python -m experiments.dog_vocal_showing_accuracy score TABLE.xlsx
```

---

## Results

Scored once at `2e00f35`, exit 0. [Output](2026-12-24-dog-vocal-showing-accuracy.json). Difference: share of showings at the right box, with vocalising minus the others, inside the same phase and way of pointing. Every dog counts once.

**Behind the primary number:** 20 dogs, 80 trials, 285 matched cells. Cells per dog: 47, 35, 31, 27, 19, 17, 16, 16, 13, 12, 8, 7, 7, 7, 6, 5, 4, 4, 2, 2.

| Comparison | Dogs | Difference (95% interval) | Above / below 0 | p |
| --- | ---: | --- | --- | ---: |
| **Primary** | 20 | **−0.009 (−0.073 to +0.049)** | 11 / 9 | 0.77 |
| Every trial counts once (added before scoring) | 20 | −0.003 (−0.069 to +0.057) | 12 / 8 | 0.93 |
| Phase 1, owner seated | 19 | −0.029 (−0.088 to +0.026) | 9 / 10 | 0.35 |
| Without trials the dog fetched, corrected | 19 | −0.016 (−0.081 to +0.043) | 10 / 9 | 0.63 |
| Without problem trials | 20 | −0.004 (−0.070 to +0.057) | 11 / 9 | 0.91 |
| Only looking at the box | 18 | +0.039 (−0.081 to +0.170) | 9 / 9 | 0.57 |
| Only moving towards it | 17 | −0.007 (−0.091 to +0.072) | 10 / 7 | 0.87 |
| Only being next to it | 20 | −0.024 (−0.107 to +0.050) | 10 / 10 | 0.58 |
| Only standing up at it | 10 | +0.032 (−0.016 to +0.087) | 3 / 2 | 0.31 |
| Towards the box the owner then picked | 20 | +0.041 (−0.050 to +0.136) | 13 / 7 | 0.42 |
| Owner picks the right box, phases with vocalising minus without | 20 | +0.039 (−0.119 to +0.200) | 8 / 7 | 0.65 |

- **By the frozen table: inconclusive**, as forecast. Leaving out one dog keeps the number between −0.021 and +0.007.
- With each dog counted once, an advantage above about 0.06 does not fit the interval; one of 0.05 does.
- **The owner's side gives no result either.** The interval of the last row runs from −0.12 to +0.20.

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. All estimates are the same; p for the primary 0.79. Its further looks (about 50 numbers, exploratory, not corrected):

- **The weighting is the main caveat.** Counting every showing the same, the difference is +0.056 (+0.008 to +0.083; sign-flip p 0.067). In the 14 dogs with at least ten vocal showings it is +0.064 (+0.027 to +0.102), in the six rarer callers −0.18. The limit of ten was chosen after seeing this. So frequent callers may do better, or six noisy dogs may hide something; these data cannot tell.
- **Why the published averages look better.** The article's Table 2 averages each kind of showing over all phases in which it occurs. In the same phases, and with each dog counted once, most of the gap is gone:

| Hit rate, with vocalising / with a look at the owner | All phases | Same phases | Same phases, each dog once |
| --- | ---: | ---: | ---: |
| Looking at the box | 0.52 / 0.38 | 0.52 / 0.42 | 0.45 / 0.40 |
| Moving towards it | 0.47 / 0.31 | 0.47 / 0.36 | 0.35 / 0.31 |
| Being next to it | 0.31 / 0.28 | 0.31 / 0.29 | 0.27 / 0.30 |
| Standing up at it | 0.68 / 0.52 | 0.72 / 0.69 | 0.75 / 0.72 |

- The number stays near zero for close and far boxes apart, for owners instead of dogs as units, and when target boxes are shuffled inside dogs (p = 0.80).

### A likely arithmetic error in the published table

The article gives 0.43 as the hit rate of looking plus vocalising. The authors' column `gv_correct` skips box 1 and counts box 2 twice; that formula reproduces all 480 rows. From the raw counts in the same file the value is **0.52**. Two separate scripts, the checker's and one written here, found this in the released table (MD5 `f0d8fa31…`). The script that made the authors' column is not among the released files, so how it came about is inferred. Until someone outside this run repeats it, it is a **claimed** correction. The present test uses the raw counts and is not affected. The authors have not been contacted; that is the maintainer's decision.

### Corrections after scoring

- **Fetched trials.** The plan leaves out whole trials the dog fetched; the code left out only the phase. Fixed with a test: −0.0164 became −0.016.
- **Weight of one dog.** The plan says one dog gives about a quarter of all vocal showings. It gives 35% (26% of the vocal bouts).
- **"Silent" is the wrong word.** The other showings are scored with a look at or a step to the owner. 47% of all showings share their second and box with another one, so the dog may have vocalised at the same moment. The same moment can then count on both sides, which pulls the difference towards zero. This is the strongest rival to a true zero.

### What this can be used for

- The published averages do not show that a vocal showing is the better pointer; most of their gap comes from which phases and which dogs are averaged.
- It is **not** shown that vocalising makes no difference, and nothing follows about why the dogs vocalise.

**One next test.** With the time table of all behaviours (not published): in frequent callers, is the box right more often in the two seconds after a vocal bout than in the two seconds before it?

### Not checked

The video coding, which box a dog visited first, what the owner looked at, and kinds of call (barks, howls and whimpers are joined).

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Melanie Henschel, James Winters, Thomas F. Müller and Juliane Bräuer, [Animal Cognition 23:1019–1034](https://doi.org/10.1007/s10071-020-01409-9), 2020, Online Resource 2. The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [source entry](../../SOURCES.md#source-ledger) records the separate review of the supplement. Counts were combined into totals.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
