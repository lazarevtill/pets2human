# Run: do dogs differ consistently in their kind of call, bark or whine, from day to day? T-131's number on other dogs

- Status: **plan frozen, primary amended before scoring (housing), not scored**
- Species and scope: 61 dogs of one shelter in Montana, 2017 and 2018, up to 28 one-minute videos each over seven days. Table of counts, no audio
- Track: [#139](https://github.com/lazarevtill/pets2human/pull/139), repeat of [T-131](https://github.com/lazarevtill/pets2human/pull/131) on other dogs. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: **S432**, Erica Feuerbacher (2023), [Cohousing_Behavior_Cortisol_LOS](https://doi.org/10.7294/21971306.v2), University Libraries, Virginia Tech, raw data file (MD5 `a62f38e4…`), for Hecker, Martineau, Scheskie, Hammerslough and Feuerbacher (2024), [PLOS ONE 19(6):e0301137](https://doi.org/10.1371/journal.pone.0301137). [#138](https://github.com/lazarevtill/pets2human/pull/138) uses the same file for another question and adds the ledger row
- Permission: the **data record itself** is [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (DataCite, `cc0-1.0`). Sheet titles are dogs' names; no name, row or date is published. Only four rows per dog are read; sheets on hormones, age and length of stay are left after their first cell
- Labels, coded from video by the authors: number of twelve 5-second intervals with **barking** (very short, low call) and **whining** (cyclic call). Neither is a meaning or an emotion

## Question

T-131 found in 126 shelter dogs in Florida that the choice of bark or whine is partly a habit of the dog: 0.44 (0.31 to 0.56) on a scale from 0 (none) to 1 (a dog never changes). Whether it lasts was open: at least 14 days apart it was 0.48, at least 28 days apart 0.01 with a wide interval. The count of all tests ([#136](https://github.com/lazarevtill/pets2human/pull/136)) keeps the result and asks for a repeat on other animals.

**Hypothesis:** the habit is there in these dogs too.
**Rivals, as in T-131:** (1) the same kennel, neighbours or coder make a dog's videos alike; (2) wrong labels lower the number; (3) a state that lasts some days. Seven days cannot rule out (3).

## Seen before this plan

- The article's results: single-housed dogs whined more; whining changed over the days. No habit of single dogs is reported.
- 160 videos mostly whining, 210 mostly barking.
- **From the count for #138:** 46 dogs had two or more calling videos filmed the same way, and only 17 of them had both kinds. **This already hints that a habit exists.** Its size was not computed. So the direction is no surprise; the size and the comparison with chance are open.
- When the kinds are dealt out again among all videos, the number varies by 0.071.

## Frozen comparison

- **Kind of a video:** whining if more intervals had whining than barking, barking if the reverse. Ties, videos without either and one impossible value are left out. As in T-131.
- Two videos of the same dog **on different days** and filmed the same way (by a person at the kennel, or by webcam). T-131's dogs had one video a day; these have four, so videos of one day are never paired. **45 dogs, 921 pairs.**
- **Primary number, "habit":** (agreement − chance) / (1 − chance), as in T-131. Chance: one of the two videos comes from another dog, every other dog counted once. Every dog counts once.
- 95% interval from 10,000 resamples of dogs. Seed 20261224. Nothing is trained.

| 95% interval | Verdict |
| --- | --- |
| Above 0 | **Repeated in other dogs:** a dog tends to its own kind of call |
| Otherwise, all below 0.22, half of T-131's number | **Not repeated:** half of T-131's habit is excluded |
| Otherwise | **Inconclusive** |

Forecast: about 0.45, repeated.

## Secondary, reported whatever the primary says

1. Videos filmed by a person (33 dogs) and by webcam (37 dogs) apart. T-131's check found a stronger habit when a person spoke to the dog.
2. Dogs that were never near another dog in any video (26 dogs). In shared kennels a call can be credited to the wrong dog.
3. **Fading:** days 1 or 2 apart (40 dogs) and days 4 to 6 apart (34 dogs).
4. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- One kennel per dog for the week, so rival 1 is stronger here than in T-131.
- The same behaviour list as T-131's source. A repeat shares its blind spots.
- Dogs that never call, or call in one video only, are not covered.
- A habit is no proof of identity. What changes is no proof that the day has a meaning.

## Amendment before scoring (2026-12-24, after an independent review of the plan)

Nothing had been scored. **The first version of this plan could not tell a dog's own tendency from its housing.** It even names the reason: single-housed dogs whine more, and a dog keeps its housing for the whole week. Chance came from all other dogs, of both kinds of housing. Then housing alone makes a dog's days agree more than days of different dogs. In made-up data without any tendency of single dogs, housing alone gave a "habit" above 0.2. The plan did not name this rival.

**What changes**

- **New rival, named first: housing.**
- **New primary number:** the same formula, but chance comes **only from dogs of the same housing group.** The groups are a stand-in, made from the videos: dogs that were near or touched another dog in at least one video (19 of the 45 dogs), and dogs that never were (26). A pair-housed dog that kept away from its partner in all videos would land in the wrong group.
- **New name for a positive result:** "dogs differ consistently within the week, beyond their housing group (dog, kennel, neighbours or coder)". The word "habit" is not used for it. The table above is replaced:

| 95% interval of the new primary number | Verdict |
| --- | --- |
| Above 0 | **Dogs differ consistently within the week, beyond their housing group** (dog, kennel, neighbours or coder) |
| Otherwise, all below 0.22 | **Not repeated:** half of T-131's number is excluded |
| Otherwise | **Inconclusive** |

- **T-131's own version,** with chance from all dogs, is reported next to it and cannot change the verdict. The gap between the two shows how much housing does.
- Added: dogs that were near another dog, apart.

**How much a positive result would say.** The direction is largely known already: only 17 of 46 dogs had both kinds of video. So the informative part is the **size** of the matched number, not that it is above 0. It would still not show that the tendency belongs to the dog and not to its kennel, its neighbours or the coder, nor that it lasts longer than a week.

## Second amendment before scoring (2026-12-24, after the maintainer's comment on `867cf40`)

Nothing had been scored. The primary number of the first amendment and its verdict rule stay as they are.

- **Interval and leave-one-out:** the comparison dogs are now taken from the same resample, and from the dogs that are left. Copies of a dog are never its own comparison. Before, they were fixed.
- **Undefined results** say so: fewer than five usable dogs, or labels that are all the same, give "insufficient". Resamples without a value are counted.
- **Housing groups** need a coded value for nearness and touch in every filmed video; a dog without them would be "unknown" and left out. No dog is.
- **The same dogs as [#138](https://github.com/lazarevtill/pets2human/pull/138).** The two repeats use one file and one group of dogs. They must not be counted as two independent confirmations.
- With the kinds dealt out again inside housing group and way of filming, the primary number varies by 0.077 around zero.

## Command

`TABLE.xlsx` is the raw data file; needs numpy and openpyxl.

```sh
python -m unittest tests.test_dog_call_habit_repeat
python -m experiments.dog_call_habit_repeat inspect TABLE.xlsx
python -m experiments.dog_call_habit_repeat score TABLE.xlsx
```
