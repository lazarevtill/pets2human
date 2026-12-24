# Run: while the owner is away, do a dog's whines fall in the same episodes as its time at the door?

**Short answer: barely, and not enough to rely on.** In 40 pet dogs, over the three episodes without the owner, the episode of a randomly picked whine held on average 38.6% of the dog's own door-sniffing time, against 33.2% of other dogs' (difference 5.3 points, 95% interval 0.4 to 10.7, p = 0.046).
The result depends on single dogs, comes only from the episode in which the dog was alone, and does not survive the count of all tests of this project.

- Status: **supported by the frozen rule, borderline; not kept after correction for all tests** ([#136](https://github.com/lazarevtill/pets2human/pull/136)). Plan `e02e52e`, amended before scoring at `785af5c`, scored once at `785af5c`. Rebuilt by a second agent from the plan alone, same numbers ([independent check](#independent-check))
- Species and scope: 64 pet dogs in the Strange Situation Procedure, seven short episodes each. Table of counts and seconds, no audio
- Track: [T-135](https://github.com/lazarevtill/pets2human/pull/135). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S429, Giacomo Riggio (2025), [Dog stress behaviours and physiology during the SSP](https://doi.org/10.5281/zenodo.17416858), Zenodo, file `Database.CSV` (MD5 `05169901…`), for Riggio, Borrelli, Atilgan, Russo, Diverio and Mariti (2026), [Veterinary Quarterly](https://doi.org/10.1080/01652176.2026.2682284)
- Permission: the data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) on the Zenodo record, which allows this analysis with credit. Changes: counts and seconds recombined into totals. The table holds dog numbers, breed and age; rows are not published
- Labels, coded from video by the authors: **whines**, number of times the dog whined or yelped in an episode; **time at the door**, the authors' "door sniffing", in seconds. Neither is a meaning or an emotion
- The recordings are finished work of the authors. No dog was tested or left alone for this run

## Question

[T-129](https://github.com/lazarevtill/pets2human/pull/129) found that a shelter dog's whining minutes differ from its barking minutes, mostly in tail wagging. Here pet dogs are left by their owner for a few minutes. If whining goes with a certain activity, such as staying at the door, a listener could check the one against the other.

The article shows that whining is most frequent in the episodes without the owner and differs by attachment style. It relates single behaviours to hormones and temperature. It does not relate whining to the door.

**Hypothesis:** while the owner is away, a dog's whines fall in the episodes in which it spends more of its door time.
**Rivals:** (1) all dogs do both more when they are alone (episode 5); (2) dogs that take the separation hard do more of everything whenever the owner is away; (3) restless dogs do both.

## Seen before this plan

- The number of dogs showing each behaviour in each episode, one behaviour at a time, and the article's results named above.
- When a dog's whines are put on the door course of another dog, the primary number varies by 0.023. The real spread is probably larger. A difference of about 0.08 would usually be found. **No dog's whines were compared with its own door time.**

## Frozen comparison

- **Only the three episodes without the owner:** 3 (with a stranger), 5 (alone), 6 (with a stranger). Rival 2 cannot act through "owner there or not".
- Dogs with at least one whine and some time at the door in these episodes: **40 of 64.**
- **Number per dog:** pick one of the dog's whines at random. What share of the dog's door time lies in the same episode? Minus the same share for the other dogs' door time. This takes off rival 1. Each dog counts once, however much it whines.
- Mean over dogs, 95% interval from 10,000 resamples of dogs, two-sided p from giving every dog the door course of a random dog 10,000 times. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05 and interval above 0 | Supported: whines fall with time at the door |
| p below 0.05 and interval below 0 | Contradicted: whines fall away from the door |
| Otherwise | Inconclusive |

Forecast: about +0.05, inconclusive or just supported.

## Secondary, reported whatever the primary says

1. Number of door visits instead of seconds.
2. All seven episodes. Rival 2 can act here; a larger number than in the primary would show it.
3. **Rival 3:** whines against time spent moving (44 dogs).
4. Whines against escape attempts (13 dogs), barks against the door (19) and against moving (18). Few dogs; only large links could be seen.
5. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- Counts per episode. It cannot be said whether a dog whined while it was at the door, or which came first.
- Three episodes per dog. 11 dogs whined in only one of them.
- Episode 5 differs from 3 and 6 by the missing stranger. A dog that minds this more than others would show both behaviours there.
- The same people coded both behaviours. The article gives no agreement figure for whining.
- A dog at the door may be closer to the microphone, or farther from it. The article does not say.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `3ae1dce`)

Nothing had been scored. The number per dog, the p-value and the verdict rule stay as they are.

- **Interval and leave-one-out.** They used differences that were worked out once against all other dogs. Now the other dogs are taken from the same resample, and from the dogs that are left. A dog drawn twice is not its own "other dog".
- **Blank fields.** The six columns used have 448 fields each; none is blank, negative or not a number, so a zero is a recorded zero. The code now stops at such a field instead of reading it as zero.
- **Too few dogs.** With fewer than two usable dogs the output is "insufficient".
- **Episodes, not moments.** The test can say that whines and door time fall in the same episodes. It cannot say that a dog whined at the door.

## Command

`Database.CSV` is the Zenodo file; needs numpy.

```sh
python -m unittest tests.test_dog_whines_at_the_door
python -m experiments.dog_whines_at_the_door inspect Database.CSV
python -m experiments.dog_whines_at_the_door score Database.CSV
```

---

## Results

Scored once at `785af5c`, exit 0. [Output](2026-12-24-dog-whines-at-the-door.json). Number: share of the dog's own door time in the episode of a random whine, minus the same for the other dogs' door time.

| Over the three episodes without the owner | Dogs | Difference (95% interval) | Above / below 0 | p |
| --- | ---: | --- | --- | ---: |
| **Whines and door time (primary)** | 40 | **+0.053 (+0.004 to +0.107)** | 24 / 16 | 0.046 |
| Whines and number of door visits | 40 | +0.040 (−0.005 to +0.092) | 22 / 18 | 0.103 |
| Whines and moving | 44 | +0.013 (−0.038 to +0.063) | 26 / 18 | 0.587 |
| Whines and escape attempts | 13 | +0.068 (−0.089 to +0.213) | 9 / 4 | 0.303 |
| Barks and door time | 19 | −0.070 (−0.168 to +0.005) | 9 / 10 | 0.073 |
| Barks and moving | 18 | +0.000 (−0.048 to +0.053) | 9 / 9 | 0.991 |
| Whines and door time, all seven episodes | 43 | +0.049 (+0.007 to +0.095) | 25 / 18 | 0.019 |

- **By the frozen table: supported.** p is 0.046 and the interval starts at 0.004. The forecast was "+0.05, inconclusive or just supported".
- **All seven episodes give no larger number,** so rival 2, dogs that do more of everything when the owner is away, does not show up here.
- Counting visits instead of seconds, the interval includes zero.

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. All estimates are the same; p = 0.045 with its own seed. Its further looks (about 70, exploratory, not corrected):

- **The whole link is episode 5, alone, against 3 and 6, with a stranger** (+0.055, p = 0.009). Between episodes 3 and 6 there is nothing (−0.002, p = 0.92).
- **It hangs on single dogs.** Leaving out any one of 18 dogs ends the "supported". Without the strongest dog it is +0.038 (p = 0.14).
- **Other usual tests miss the line:** a t-test gives p = 0.067, sign flips 0.062, dogs weighted by their whines 0.10.
- **The door is not shown to be special.** Door time minus moving is +0.022 (−0.045 to +0.086).
- **Whines and barks differ:** in 17 dogs with both, whines go with door time more than barks do, by 0.116 (0.007 to 0.263; p = 0.014). A lead for new data, no more.

### Rivals left

- **Dogs differ in how much being alone changes them.** A dog that reacts more to it whines more and sniffs at the door more in that one episode. These data cannot tell this from a link between whining and the door. It is the simplest reading.
- One person coded the videos, both behaviours.

### Corrections to the plan (after scoring)

- **"Time at the door" says too much.** The article's code is "sniffing the door": the dog stands or lies next to it and sniffs, mostly at the gap at the bottom.
- **Attachment style.** The plan says that whining differs by style. The article finds no main effect of style for any behaviour.
- "11 dogs whined in only one episode" counts all 46 dogs that whined; among the 40 used here it is 9.
- One whine longer than three seconds counts as more than one.

### What this can be used for

- Not as a finding. It names a pattern to test in new dogs.
- It does **not** show that dogs whine at the door, because of the door, or in order to get out.

**One next test.** Dogs left alone twice, with the start and end of every whine and every visit to the door: does a dog whine more in the seconds at the door than in its other seconds alone?

### Not checked

The videos, agreement between coders on whining, and the supplement of the article.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Giacomo Riggio, [Zenodo 17416858](https://doi.org/10.5281/zenodo.17416858), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: counts and seconds recombined into totals.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
