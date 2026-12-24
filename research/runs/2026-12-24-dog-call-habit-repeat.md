# Run: do dogs differ consistently in their kind of call, bark or whine, from day to day? T-131's number on other dogs

**Short answer: dogs differ consistently within the week, but it is not shown that this belongs to the dog itself.** In 45 shelter dogs, videos of the same dog on different days agreed in mostly barking or mostly whining more than videos of different dogs with the same kind of housing: 0.61 (95% interval 0.42 to 0.77) on a scale where 0 is chance and 1 is no change.
Dog, kennel, neighbours and coder cannot be separated here, and the videos cover one week.

- Status: **dogs differ consistently within the week, beyond their housing group (dog, kennel, neighbours or coder)**. Plan `867cf40`, primary amended before scoring at `b70a242`, amended again at `3e8886b`, scored once at `3e8886b`. Rebuilt blind from the plan by a second agent: same verdict, 0.59; 0.61 once the comparison dogs, which the plan left open, were matched to the code ([independent check](#independent-check))
- Species and scope: 61 dogs of one shelter in Montana, 2017 and 2018, up to 28 one-minute videos each over seven days. Table of counts, no audio
- Track: [#139](https://github.com/lazarevtill/pets2human/pull/139), repeat of [T-131](https://github.com/lazarevtill/pets2human/pull/131) on other dogs. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: **S432**, Erica Feuerbacher (2023), [Cohousing_Behavior_Cortisol_LOS](https://doi.org/10.7294/21971306.v2), University Libraries, Virginia Tech, raw data file (MD5 `a62f38e4…`), for Hecker, Martineau, Scheskie, Hammerslough and Feuerbacher (2024), [PLOS ONE 19(6):e0301137](https://doi.org/10.1371/journal.pone.0301137). [#138](https://github.com/lazarevtill/pets2human/pull/138) uses the same file for another question and adds the ledger row
- Permission: the **data record itself** is [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (DataCite, `cc0-1.0`). Sheet titles are dogs' names; no name, row or date is published. The analysis uses four behaviour rows per dog. It checks the first cell to select sheets. While finding those cells, openpyxl can also parse unrelated rows and other cells on skipped sheets. Those values do not enter the analysis.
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

---

## Results

Scored once at `3e8886b`, exit 0. [Output](2026-12-24-dog-call-habit-repeat.json).

| Pairs of videos of the same dog on different days, filmed the same way | Dogs | Pairs | Same call | Same call, other dogs of the same housing | Number (95% interval) |
| --- | ---: | ---: | ---: | ---: | --- |
| **Primary: chance from the same housing group** | 45 | 921 | 82% | 53% | **0.61 (0.42 to 0.77)** |
| Filmed by a person at the kennel (closest to T-131) | 33 | 272 | 87% | 51% | 0.74 (0.57 to 0.89) |
| Filmed by webcam | 37 | 649 | 76% | 56% | 0.45 (0.18 to 0.69) |
| Dogs without recorded proximity to another dog | 26 | 737 | 75% | 53% | 0.48 (0.23 to 0.71) |
| Dogs near another dog | 19 | 184 | 90% | 53% | 0.78 (0.51 to 1.00) |
| Days 1 or 2 apart | 40 | 469 | 83% | 54% | 0.63 (0.45 to 0.80) |
| Days 4 to 6 apart | 34 | 292 | 84% | 52% | 0.68 (0.47 to 0.85) |
| T-131's version: chance from all dogs | 45 | 921 | 82% | 51% | 0.63 (0.45 to 0.79) |
| *T-131, for comparison* | *126* | *1,314* | *73%* | *52%* | *0.44 (0.31 to 0.56)* |

- **By the amended table: dogs differ consistently within the week, beyond their housing group.** Leaving out one dog keeps the number between 0.59 and 0.65. The forecast was about 0.45.
- **Housing does little here:** with chance from all dogs, as first planned, it is 0.63. This was not known before the score, and the first plan could not have shown it.
- **No fading within the week:** days 4 to 6 apart are no lower than days 1 or 2 apart. The week is short.
- **The direction was largely known** from the count of dogs with both kinds of video. New is the size with housing held equal.

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. With the same comparison dogs: 0.609 (0.43 to 0.78). **The plan did not say who the other dogs are:** the code uses all dogs of the housing group that called at least once, as T-131 did (54); the checker first used only the 45 with pairs and got 0.59 (0.39 to 0.76). Its further looks (about 65, exploratory, not corrected):

- **The stand-in for housing fits:** it gives 31 and 30 dogs, exactly the article's numbers of dogs housed in pairs and alone.
- **It holds with chance from dogs filmed in the same week** and the same housing: 0.65 (0.43 to 0.84), 40 dogs.
- **25 of the 45 dogs never changed.** Only four of these had just two or three calling videos.
- **No sign that a neighbour's barking is noted for the wrong dog** at the same hour, but the rooms are unknown, so the test is weak. In shared kennels it is more likely: a dog calls in 39% of the videos in which its partner calls, and in 14% overall.
- **Not shown to be larger than T-131:** the difference is 0.17 (−0.05 to 0.38).
- Not shown either: that it is stronger with a person at the kennel (in the same 25 dogs +0.16, −0.08 to 0.46) or in shared kennels (+0.30, −0.04 to 0.64).

### Correction to the code after the check (24 December 2026)

The second amendment says that a dog without a coded value for nearness and touch in every filmed video has unknown housing. The code put a dog with one positive value into the "near another dog" group even if other values were missing. **It now follows the rule,** with a test that failed first. All 61 dogs have complete values, so no dog changes its group and no number changes.

### Rivals left

- **The kennel, with its neighbours and one main coder, stays the same all week.** This is the strongest. Partners from one kennel, compared on different days, give 0.28 (−0.28 to 0.77; 9 pairs), which settles nothing.
- A state that lasts a week or longer.
- Calls credited to the wrong dog in shared kennels.

### What this can be used for

- **T-131's number was found again in other dogs, in a week's time and with housing held equal.** Together they say: the kind of call depends on which dog (or which kennel) is filmed. Tests of bark against whine must compare dogs with themselves.
- **It is not shown to be a habit of the dog.** The word is not used for this result.
- **The dogs are the same as in [#138](https://github.com/lazarevtill/pets2human/pull/138).** The two are not independent.
- This repeat was planned after the count of all tests ([#136](https://github.com/lazarevtill/pets2human/pull/136)) and is not part of it.

**One next test.** Dogs that change their kennel: does the kind of call move with the dog or stay with the kennel?

### Check after scoring (24 December 2026)

The amendment requires both proximity and touch scores for every filmed video. In a synthetic check, the code assigned a dog to the group with recorded contact if one video showed proximity and another lacked both scores. The amendment would leave that dog out. All 61 dogs in the pinned file have both scores in every video with barking coded, so this difference affects none of the reported comparisons. Check completeness before using this code on other data.

### Not checked

The videos, rooms and kennels, agreement between coders, and anything beyond a week.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check. An independent review of the plan named the housing rival before the score.
- Data: Erica Feuerbacher, [Virginia Tech 10.7294/21971306](https://doi.org/10.7294/21971306.v2), 2023, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
