# Run: do purrs and meows fall in different moments of contact?

- Status: **plan frozen, not scored**
- Species and scope: 82 pet and shelter cats with familiar and unfamiliar people, five filmed episodes of about three minutes each. Tables of counts and seconds, no audio
- Track: [T-125](https://github.com/lazarevtill/pets2human/pull/125). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S421, Isabelle Kappel, Bianca Materne and Udo Gansloßer (2025), [Impact of Living Environment on Attachment Behaviour in Domestic Cats from Private Homes and Shelters](https://doi.org/10.3390/ani15243521), Animals 15(24):3521, supplement S3 (MD5 `33ea5571…`)
- Permission: article and supplement are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows this analysis with credit. Changes: contact and call counts recombined into totals. The table holds cats' names; they are not published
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
