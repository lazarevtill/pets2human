# Run: while the owner is away, do a dog's whines fall in the same episodes as its time at the door?

- Status: **plan frozen, not scored**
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
