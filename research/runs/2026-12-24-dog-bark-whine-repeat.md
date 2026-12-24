# Run: does the same dog wag its tail less when it mostly whines than when it mostly barks? T-129 on other dogs

- Status: **plan frozen, not scored**
- Species and scope: 61 dogs of one shelter in Montana, 2017 and 2018, up to 28 one-minute videos each over seven days. Table of counts, no audio
- Track: [#138](https://github.com/lazarevtill/pets2human/pull/138), repeat of [T-129](https://github.com/lazarevtill/pets2human/pull/129) on other dogs, with every dog compared with itself as there. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: **S432**, Erica Feuerbacher (2023), [Cohousing_Behavior_Cortisol_LOS](https://doi.org/10.7294/21971306.v2), University Libraries, Virginia Tech, raw data file (MD5 `a62f38e4…`), for Grace Hecker, Katherine Martineau, Mariah Scheskie, Rhonda Hammerslough and Erica N. Feuerbacher (2024), [Effects of single- or pair-housing on the welfare of shelter dogs](https://doi.org/10.1371/journal.pone.0301137), PLOS ONE 19(6):e0301137
- Permission: the **data record itself** is [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (DataCite, `cc0-1.0`). The file names dogs in its sheet titles; no name, row or date is published. Its documentation lists no details of people. Only nine rows per dog are read; the code leaves the sheets on hormones, age and length of stay after their first cell
- Labels, coded from video by the authors with the behaviour list of T-129's source: number of twelve 5-second intervals with **barking** (very short, low call), **whining** (cyclic call) and **tail wagging**. None is a meaning or an emotion

## Question

T-129 found, inside 45 shelter dogs in Florida, 2.5 fewer of twelve intervals with tail wagging in mostly whining than in mostly barking minutes. The count of all tests ([#136](https://github.com/lazarevtill/pets2human/pull/136)) keeps it and asks for a repeat on other animals. **One question, one behaviour, the direction named in advance.**

**Hypothesis:** the difference is there in these dogs too, in the same direction.
**What this repeat shares with T-129:** the behaviour list, the length of the videos, shelter dogs. How the coders were trained is not known here. **What differs:** dogs, state, years, team, and three of four videos a day come from a webcam with nobody in front of the kennel.

## Seen before this plan

- The article's results: single-housed dogs whined more; whining changed over the days. It relates no call to another behaviour.
- Each row on its own: 1,662 videos with values, 160 mostly whining, 210 mostly barking. One whining value is impossible (17 of 12) and is left out. **No call was compared with tail wagging.**
- With the labels shuffled inside dog and way of filming, the number varies by 0.062. A difference as large as T-129's (−0.21) would be found about 9 times in 10, one half as large about 4 times in 10.

## Frozen comparison

- **Whining minute:** more intervals with whining than with barking; **barking minute:** the reverse. Ties and minutes without either are left out. As in T-129.
- Compared only inside the same dog **and the same way of filming** (first video of the day by a person at the kennel; the others by webcam). **17 dogs, 132 videos, 70 of them whining minutes.**
- **Primary number:** share of the minute with tail wagging in whining minutes minus barking minutes, averaged over dogs with T-129's weights. 95% interval from 10,000 resamples of dogs, two-sided p from flipping whole dogs. Seed 20261224. Nothing is trained.
- T-129 used only videos with the dog at the front of the kennel. Its number wherever the dog stood was the same (−0.21). Here all videos count, because the webcam does not depend on where the dog is.

| Result | Verdict |
| --- | --- |
| p below 0.05 and interval below 0 | **Repeated in other dogs** |
| Otherwise, interval starts above −0.105, half of T-129's difference | **Not repeated:** half of T-129's difference is excluded |
| Otherwise | **Inconclusive** |

Forecast: about −0.15, repeated or just short of it.

## Secondary, reported whatever the primary says

1. Videos filmed by a person (8 dogs; closest to T-129) and by webcam (15 dogs) apart.
2. Only dogs that were never near another dog in any video (14 dogs). In shared kennels a call can be credited to the wrong dog.
3. Minutes with only whining against minutes with only barking.
4. **T-129's main rival, one difference in general activity:** the same number in videos in which the dog stood all minute; and the differences in lying, sitting and standing. T-129's lying down was weak; it is not part of the verdict.
5. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- 17 dogs. A smaller true difference would often be missed.
- A repeat with the same behaviour list repeats its blind spots. The same coder may have scored calls and tail from one video.
- Shares per minute. It cannot be said that wagging and calling came at the same moment.
- A repeated difference would still not say why it is there or what a call means.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `4971a90`)

Nothing had been scored. The primary number, its test and the verdict rule stay as they are.

- **Too few dogs:** with fewer than five usable dogs the verdict is "insufficient".
- **Secondary 2 is renamed "dogs without recorded proximity"** and now needs a coded value for nearness and touch in every filmed video. Before, an unknown value would have counted as "never near". All 61 dogs have these values, so the count (14) is the same.
- **Added, same dog on the same day:** a day can change calling and activity together, and the comparison inside dog and way of filming does not remove that. Only **6 dogs** have both kinds of minute on one day with the same way of filming, so this view can show only a very large difference. The day stays an open rival.

## Command

`TABLE.xlsx` is the raw data file; needs numpy and openpyxl.

```sh
python -m unittest tests.test_dog_bark_whine_repeat
python -m experiments.dog_bark_whine_repeat inspect TABLE.xlsx
python -m experiments.dog_bark_whine_repeat score TABLE.xlsx
```
