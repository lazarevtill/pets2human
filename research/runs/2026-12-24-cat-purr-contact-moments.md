# Run: do purrs fall in the same moments as body contact with the owner?

**Short answer: in these recordings purrs share 5-second samples with contact more than chance allows, but one cat carries most of it.** 27 of 73 purr samples fell in contact, 0.15 more than expected (p = 0.0005). Without that one cat the result is borderline (p = 0.049, or 0.07 to 0.08 with another reasonable choice).
Six cats purred. This says nothing about cats in general.

- Status: **supported in these cats by the frozen rule, leaning on one cat**. Plan `b46928e`, scored once at `9d300c4`. Rebuilt blind by a second agent, same numbers ([independent check](#independent-check))
- Species and scope: 14 single-housed pet cats at home, filmed by fixed cameras, every 5 seconds, in the 5 minutes before the owner leaves and the 5 minutes after the return, on two days. Tables, no audio
- Track: [T-126](https://github.com/lazarevtill/pets2human/pull/126). Follows [T-125](https://github.com/lazarevtill/pets2human/pull/125). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S422, Therese Rehn (2017), [raw data](https://doi.org/10.6084/m9.figshare.5419210) (figshare file 9348292, MD5 `e7c207ae…`) of Matilda Eriksson, Linda J. Keeling and Therese Rehn, [Cats and owners interact more with each other after a longer duration of separation](https://doi.org/10.1371/journal.pone.0185599), PLOS ONE 12(10):e0185599
- Permission: the DOI registry entry and the figshare page state [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/); the figshare API returns no licence value. The article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: samples recombined into totals. Cat codes are not published
- Labels, coded from video by the authors: **purr** and **meow**, yes or no in each 5 s, also when the cat is out of view; **contact**, body contact started by the cat or by the owner in the same 5 s, not coded when the cat cannot be seen. None is a meaning or an emotion

## Question

T-125 found that a cat's purrs were noted in three-minute episodes with more body contact than usual. Two rivals stayed open: the counts cannot place a purr inside contact, and a quiet purr may only be heard when the filming person is close to the cat.

These data are other cats, sampled every 5 seconds by cameras that do not follow the cat.

**Hypothesis:** purrs fall in the same 5-second samples as contact more often than the same purrs shifted in time.
**Rivals:** (1) both crowd into the greeting after the return, without sharing moments; (2) no link at this scale.

## Seen before this plan

- Totals and counts per cat of purrs, meows and contact, each on its own. **No purr was compared with contact in the same sample.** With the owner present there are 77 purr samples, 73 of them with the cat in view, in 6 cats: 24, 23, 20, 3, 2 and 1.
- 119 of all 196 purr samples lie in the time without the owner. So contact with the owner is not needed for a coded purr.
- The article reports more purring after the longer absence, and no correlation between purring and the owner's talking. It does not test purring against contact.
- Spread of the primary number under random shifts: 0.045 for purrs, 0.037 for meows.

## Frozen comparison

- Samples: phases 1 and 5 (owner present), 56 blocks of about 60 samples: 14 cats, 2 days, 2 phases.
- **Primary number:** over all purr samples with the cat in view, the mean of contact (1 or 0) minus the block's own share of contact, minus the same quantity averaged over the other 13 cats at the same time in the same phase. The last step removes rival 1.
- **Test:** 10,000 random circular shifts of the purrs within every block; two-sided p. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05, more contact than under shifts | Supported in these cats |
| p below 0.05, less contact than under shifts | Contradicted in these cats |
| Otherwise | Inconclusive |

**What it can and cannot show.** Three cats give 67 of 73 purr samples. The test speaks about *these cats' moments*. It cannot say how many cats behave this way; no interval over cats is given for that reason.

Forecast: supported, with a large difference.

## Secondary, reported whatever the primary says

1. Leaving out each purring cat in turn. **If the result holds only with one cat in, the record says "one cat", not "these cats".**
2. The two phases separately.
3. Meows, the same test (77 samples, 9 cats).

## Known limits

- One trained observer coded purrs and contact from the same video, so an expectation could enter both. No agreement figure is given.
- Three cameras stood in the home, one at the entrance. They do not move, but the distance to the cat varies. A purr during contact may still be easier to hear, for example when the owner holds the cat near the camera.
- Samples in a row are not independent; the shift test keeps the runs of purrs whole except where a run is cut at the block's edge.

## Command

`TABLE.xlsx` is figshare file 9348292; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_cat_purr_contact_moments
python -m experiments.cat_purr_contact_moments inspect TABLE.xlsx
python -m experiments.cat_purr_contact_moments score TABLE.xlsx
```

---

## Results

Scored once at `9d300c4`, exit 0. [Output](2026-12-24-cat-purr-contact-moments.json). Excess: share of contact in the call samples, minus the cat's own share and the course shared with the other cats.

| Samples with the owner present, cat in view | Cats | Call samples | In contact | Excess | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Purrs (primary)** | 6 | 73 | 27 | **+0.147** | **0.0005** |
| Purrs, before the owner leaves | 3 | 24 | 1 | +0.001 | 0.96 |
| Purrs, after the return | 6 | 49 | 26 | +0.219 | 0.0005 |
| Meows | 9 | 77 | 15 | +0.068 | 0.067 |

**Leaving out one purring cat at a time:** the excess stays between +0.112 and +0.200. Five of the six p-values are below 0.01. Without the cat that gives 23 purr samples, p is **0.049**.

- **By the frozen table: supported in these cats.** The plan also asks whether the result holds only with one cat in. It holds without that cat by a hair, and not under every reasonable choice (below). So the honest reading is: mostly one cat.
- **All of the link lies after the owner's return.** Before leaving, about 1 purr sample in contact was expected and 1 was seen. That is too few to test.
- **Meows:** no result.

### Independent check

A second agent rebuilt the test from the plan with its own seed: the same excess values, p = 0.0006 for the primary. It found no bug that changes a result.

- **The plan was silent on one point that matters.** When a cat is left out, does it also leave the course of the others? The scored code drops it from both (p = 0.049 to 0.050 with 3 million shifts). If it stays in the course, p is 0.07 to 0.08.
- **One by one:** only that cat (p = 0.0008) and a cat with 3 purr samples (p = 0.003) show the link alone. The two other frequent purrers, with 24 and 20 samples, do not (p = 0.75 and 0.46).

Its further tests, all exploratory, with dozens of comparisons and no correction:

- The primary holds with shifts of at least 30 to 60 seconds, with whole purr bouts as units (p = 0.001; 0.007 without the main cat), and without removing the shared course.
- Contact started by the owner: p = 0.005. Started by the cat: p = 0.14.
- Contact is not raised in the sample before a purr, only in the same and the next one.
- **13 of 51 purr bouts start in the same sample as a contact bout, against 2.9 expected.** All six cats contribute, and it holds without any one of them. This is the clearest pattern, found after the score, so it needs new data.

### Samples in which the cat could not be seen

The plan did not spell this out. The code fixed it before scoring; it is stated here after a maintainer's comment that came in after the score.

- 848 of the 3,374 samples with the owner present have no contact code. They never count. A sample is "in view" when at least one of the two contact columns (started by the cat, by the owner) is coded. Every code is 0 or 1.
- Under a shift the unseen samples stay where they are and the purrs move. So a purr can move out of view, and one of the four purr samples out of view can move in.
- **Stricter versions, run after the score, give the same answer:**

| Purrs, 200,000 shifts | Excess | p | p without the main cat |
| --- | ---: | ---: | ---: |
| As scored | +0.147 | 0.0004 | 0.049 |
| Shifts only among samples in view | +0.147 | 0.0004 | 0.043 |
| In view only when both columns are coded | +0.143 | 0.0006 | not run |

Three cats give 67 of the 73 purr samples. So the numbers per cat and without one cat are sensitivities, not tests of their own.

### Rivals left

- **The owner's attention as a whole.** Purrs go with the owner's *speech* more strongly than with contact (0.215, mostly in the main cat). When the owner is silent the contact link is 0.045 (p = 0.33).
- **Hearing and coding.** With the owner home, a purr was coded in 3.1% of the samples with the cat in view and 0.7% of those without. One observer coded everything. Cameras that stand still remove the moving microphone of T-125; they do not show that a purr is heard equally well with and without contact.

### Corrections to the plan (after scoring)

- "Contact with the owner is not needed for a coded purr" rests on one cat: it gives 114 of the 119 purr samples without the owner.
- "Contact" in the authors' list means the cat rubbing on the owner, or the owner petting or lifting the cat. It is not every touch.

### What this adds to T-125

[T-125](https://github.com/lazarevtill/pets2human/pull/125) found purrs in three-minute episodes with more contact, in 56 cats, and could not rule out that the filming person was simply closer. Here the cameras stood still and the pattern goes the same way. With six purring cats, and one of them carrying most of it, this is a hint and not a confirmation.

**One next test.** Do purr bouts start together with contact bouts, scored exactly as above, in new cats sampled by the second, with the owner's speech coded? No such open set is known here.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Therese Rehn, [figshare 5419210](https://doi.org/10.6084/m9.figshare.5419210), 2017, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), raw data of Matilda Eriksson, Linda J. Keeling and Therese Rehn, [PLOS ONE 12(10):e0185599](https://doi.org/10.1371/journal.pone.0185599).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
