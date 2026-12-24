# Run: do purrs and meows fall in different moments of contact?

**Purrs were noted in episodes with more recorded contact.** The difference within 56 cats was +0.064 of the episode (0.041 to 0.090), about 12 seconds in three minutes. For 45 of the 82 cats, the calculation treated uncoded contact with the second person as zero in episodes 2 and 4. A nearby cat may be easier to hear. The counts cannot place purrs during contact.
For meows this test gives no result.

- Status: **supported for purrs only**. Plan `c10a1aa`, scored once at `5f69c18`. A second agent reproduced the numbers with prior knowledge of the purr result ([independent check](#independent-check))
- Species and scope: 82 pet and shelter cats with familiar and unfamiliar people, five filmed episodes of about three minutes each. Tables of counts and seconds, no audio
- Track: [T-125](https://github.com/lazarevtill/pets2human/pull/125). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent worked from the plan without seeing the code and already knew the purr result
- Source: S421, Isabelle Kappel, Bianca Materne and Udo Gansloßer (2025), [Impact of Living Environment on Attachment Behaviour in Domestic Cats from Private Homes and Shelters](https://doi.org/10.3390/ani15243521), Animals 15(24):3521, supplement S3 (MD5 `33ea5571…`)
- Permission: the article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows this analysis with credit. The supplement has no licence entry of its own; [MDPI's open access policy](https://www.mdpi.com/openaccess) covers articles "including their data, graphics, and supplementary material" (read on 24 December 2026). Changes: contact and call counts recombined into totals. The table holds cats' names; they are not published
- Labels, coded from video by the authors: **purr** and **meow**, counted per episode (a long purr counts once); **physical contact**, seconds of body contact or sniffing a person at very close range. None is a meaning or an emotion

## Question

The article compares episodes and home types, each behaviour on its own. It does not ask whether, **within one cat**, purrs and meows fall in different moments. If they do, the call type carries information about what the cat is doing beyond which cat it is and which episode it is in. That is a condition any call reader must meet.

**Hypotheses:** a cat's purrs fall in the episodes in which it has more body contact than usual; its meows fall in those with less.
**Rivals:** (1) all cats share a course over the five episodes; (2) talkative or cuddly cats differ from others, which says nothing about moments; (3) a purr is quiet and is heard only when the cat is near the camera.

## Seen before this plan

- Columns, missing values, totals per episode of each variable separately (516 purrs, 838 meows; mean contact 33 to 51 s), and the article's results per episode. **No call count was compared with contact.**
- Spread when each cat gets another cat's calls: standard error 0.015 for purrs, 0.019 for meows, as shares of episode time. So links of about 0.05 (9 seconds of a 3-minute episode) would usually be found.

## Frozen comparison

- Cats: the 82 of the final protocol, not the 19 pilot cats. A cat counts for a call type if it made that call at least once and its contact differs between episodes: **56 cats for purrs, 39 for meows**, 29 for both.
- Contact in an episode: seconds with either person divided by video length, at most 1.
- Raw score per cat: mean contact over its calls of that type (each call counts in its episode), minus its mean contact over the five episodes.
- **Co-primary scores, episode-matched:** the raw score minus the mean score of the *same calls* on the contact of each of the other 81 cats. This removes rival 1; working within a cat removes rival 2.
- Mean over cats, 95% interval from 10,000 resamples of cats, sign-flip p. Holm over the two call types at 0.05. Seed 20261224. Nothing is trained.

| Result after Holm | Verdict |
| --- | --- |
| Purrs above 0 **and** meows below 0 | Supported for both |
| One of the two | Supported for that call type only |
| Either significant with the opposite sign | Contradicted for that call type |
| Neither | Inconclusive |

Forecast: purrs above zero; meows below zero but perhaps not significant.

## Secondary, reported whatever the primary says

1. The raw scores, and the range when one cat is left out.
2. Purrs minus meows in the 29 cats that made both.
3. **Rival 3, the camera.** In episodes 1, 3 and 5 the person in contact also holds the camera; in 2 and 4 the other person films. If purrs follow contact only because they are heard near the camera, the link should be weak in episodes 2 and 4 (39 cats for purrs, 25 for meows).

These cannot change the verdict.

## Known limits

- Counts per episode do not say whether a call came during contact, before it or after it.
- Contact is a joint act of cat and person. A link would not show that contact causes purring, or what a purr says.
- The authors call purring their least reliable category. Coders were trained to agree; no agreement figure is given per category.
- In 2 and 4 the camera is farther away, but its distance is not recorded, so secondary 3 weakens rival 3 at best.

## Command

`TABLE.xlsx` is supplement S3; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_cat_calls_and_contact
python -m experiments.cat_calls_and_contact inspect TABLE.xlsx
python -m experiments.cat_calls_and_contact score TABLE.xlsx
```

---

## Results

Scored once at `5f69c18`, exit 0. [Output](2026-12-24-cat-calls-and-contact.json). The score compares recorded contact in episodes with calls against the cat's own mean, as a share of the episode.

The calculation counted blank second-person contact fields as zero for 45 of 82 cats. Using only the interacting person's contact gave +0.062 for purrs in an exploratory check. See the [missing-data replay](#maintainer-replay-and-missing-contact-observations-2026-12-24) below.

| Comparison | Cats | Episode-matched | Raw |
| --- | ---: | ---: | ---: |
| **Purrs (co-primary)** | 56 | **+0.064 (0.041 to 0.090), p = 0.0001** | +0.072 (0.047 to 0.100) |
| **Meows (co-primary)** | 39 | **−0.018 (−0.051 to 0.013), p = 0.29** | −0.008 (−0.038 to 0.023) |
| Purrs minus meows, same cats | 29 | +0.072 (0.029 to 0.118), p = 0.003 | +0.068 (0.023 to 0.117) |
| Purrs, the partner films (episodes 1, 3, 5) | 55 | +0.072 (0.043 to 0.104), p = 0.0001 | +0.082 (0.050 to 0.117) |
| Purrs, the other person films (episodes 2, 4) | 39 | +0.047 (0.016 to 0.080), p = 0.006 | +0.057 (0.025 to 0.090) |
| Meows, the partner films | 33 | −0.013 (−0.057 to 0.036) | +0.001 (−0.044 to 0.051) |
| Meows, the other person films | 25 | −0.014 (−0.055 to 0.027) | −0.006 (−0.043 to 0.032) |

- **Verdict by the frozen table: supported for purrs only.** 42 of 56 cats score above zero, 5 at zero and 9 below; leaving out any one cat gives 0.059 to 0.067.
- **Meows: no result.** The interval allows a fall of 0.05 as well as a small rise. It does not show that meows ignore contact.
- **The two call types differ within the same 29 cats:** in episodes with more contact, the calls noted are more often purrs and less often meows.
- **The camera remains a rival.** The authors write that purring "was often poorly captured by the camera, especially in video sequences 2 and 4", when the person filming does not interact with the cat. The link is also seen in those two episodes, but not clearly once episodes without any contact are dropped (below).

Counting note: the first output counted some cats that score exactly zero as above or below it, because of rounding (44 above and 12 below instead of 42 and 9). Fixed after scoring, with a test. No mean, interval, p-value or verdict changed.

### Independent check

A second agent rebuilt the test from the plan. All means, intervals and p-values agree. Its brief had told it the purr result, so it was blind to the code and the other numbers only. It confirmed the columns from the authors' R code, found the counting error above, and noted that contact with the second person was left blank for 45 cats: not coded, rather than zero.

**Its further tests, all exploratory:**

| Purrs | Cats | Episode-matched |
| --- | ---: | ---: |
| Contact with the interacting person only | 56 | +0.062 |
| Purring yes or no, instead of the count | | +0.055 |
| Leaving out any one coder | | +0.059 to +0.068 |
| Homes only; shelters only (11 cats) | | +0.061; +0.075, p = 0.07 |
| Cats with contact in all five episodes | 34 | +0.059 (0.032 to 0.091) |
| Only episodes with some contact | | +0.042 (0.020 to 0.066) |
| Only episodes with some contact, the other person films | | **+0.022 (−0.006 to 0.048)** |

- Purrs do not follow exploring (+0.006) and lean away from passive time (−0.034) and play (−0.032). They also follow approaches to the person, so the link is not special to contact.
- Meows: a count model gives a negative link that fades without the three most vocal cats. No result stands.

### Maintainer replay and missing contact observations (2026-12-24)

The maintainer reproduced the reported estimates, intervals and verdict from the [S3 workbook](https://www.mdpi.com/article/10.3390/ani15243521/s1). A separate calculation of the episode contrasts gave the same two primary estimates. This uses the same 82 cats.

For 45 cats, the second person's contact duration was blank in episodes 2 and 4. The published calculation fills these cells with zero before adding the two durations. The totals therefore describe recorded contact. A blank cannot establish that no contact occurred.

**Exploratory check after scoring.** Among the 37 cats with all contact fields recorded, the episode-matched estimate was +0.0636 for purrs (24 eligible cats) and −0.0214 for meows (18). Restricting the comparison changes both the sample and the reference group. These point estimates cannot resolve hearing distance or tell when a call occurred within an episode. The planned result stands.

To reproduce this check, keep the workbook rows with `Pilot == 1` in file order. Require nonmissing values in `Con_t_1`, `Con_t_f_2`, `Con_t_b_2`, `Con_t_3`, `Con_t_f_4`, `Con_t_b_4` and `Con_t_5`. Apply that row mask to all three arrays from `load` in [the analysis](../../experiments/cat_calls_and_contact.py). Run `one_type` for each call type on these arrays and read `matched` → `cats` and `mean`. Each eligible cat is compared with the other 36.

### Limits

- **Hearing.** A purr is quiet. A cat that is far off gives neither contact nor an audible purr. The best test needs a microphone that stays the same distance from the cat.
- **Coding.** The same coders probably noted calls and contact, so their expectations may have entered both.
- **Timing.** Counts per episode cannot show that a purr came during contact, or that contact causes it.
- Shelter cats alone are too few for a result of their own.

**One next test.** The same question at the scale of seconds, on other cats filmed by a fixed camera.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Isabelle Kappel, Bianca Materne and Udo Gansloßer, *Impact of Living Environment on Attachment Behaviour in Domestic Cats from Private Homes and Shelters*, [Animals 15(24):3521](https://doi.org/10.3390/ani15243521), 2025, supplement S3, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
