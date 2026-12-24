# Run: does the same dog wag its tail less when it mostly whines than when it mostly barks? T-129 on other dogs

**Short answer: undecided.** In 17 other shelter dogs, mostly whining minutes had 1.3 fewer of twelve intervals with tail wagging than mostly barking minutes (95% interval 3.5 fewer to 1.0 more; p = 0.39). This fits T-129's difference and no difference equally well.
The test was probably weaker than its plan said: estimated after scoring, it would have found a difference as large as T-129's roughly half of the time.

- Status: **inconclusive**. Plan `9a57536`, amended before scoring at `4971a90` and `6b1090f`, scored once at `6b1090f`. Rebuilt by a second agent from the plan alone, same numbers ([independent check](#independent-check))
- Species and scope: 61 dogs of one shelter in Montana, 2017 and 2018, up to 28 one-minute videos each over seven days. Table of counts, no audio
- Track: [#138](https://github.com/lazarevtill/pets2human/pull/138), repeat of [T-129](https://github.com/lazarevtill/pets2human/pull/129) on other dogs, with every dog compared with itself as there. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: **S432**, Erica Feuerbacher (2023), [Cohousing_Behavior_Cortisol_LOS](https://doi.org/10.7294/21971306.v2), University Libraries, Virginia Tech, raw data file (MD5 `a62f38e4…`), for Grace Hecker, Katherine Martineau, Mariah Scheskie, Rhonda Hammerslough and Erica N. Feuerbacher (2024), [Effects of single- or pair-housing on the welfare of shelter dogs](https://doi.org/10.1371/journal.pone.0301137), PLOS ONE 19(6):e0301137
- Permission: the **data record itself** is [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (DataCite, `cc0-1.0`). The file names dogs in its sheet titles; no name, row or date is published. Its documentation lists no details of people. The analysis uses nine behaviour rows per dog. It checks the first cell to select sheets. While finding those cells, openpyxl can also parse unrelated rows and other cells on skipped sheets. Those values do not enter the analysis.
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

---

## Results

Scored once at `6b1090f`, exit 0. [Output](2026-12-24-dog-bark-whine-repeat.json). Difference: share of the minute with tail wagging in whining minutes minus barking minutes of the same dog, filmed the same way.

| Videos | Dogs | Whining minus barking (95% interval) | p |
| --- | ---: | --- | ---: |
| **All (primary)** | 17 | **−0.109 (−0.295 to +0.080)** | 0.39 |
| Filmed by a person at the kennel | 8 | −0.028 (−0.124 to +0.105) | 0.56 |
| Filmed by webcam | 15 | −0.148 (−0.414 to +0.125) | 0.43 |
| Dogs without recorded proximity to another dog | 14 | −0.134 (−0.330 to +0.066) | 0.31 |
| Only whining against only barking | 13 | −0.153 (−0.471 to +0.170) | 0.54 |
| Same dog on the same day | 6 | −0.067 (−0.529 to +0.409) | 0.87 |
| Dog stood all minute | 5 | −0.187 (−0.417 to +0.199) | not given |
| *T-129, for comparison* | *45* | *−0.211 (−0.293 to −0.132)* | *0.0004* |

- **By the frozen table: inconclusive.** Leaving out one dog keeps the number between −0.142 and −0.020.
- **What the data exclude:** only a drop of more than 0.295 and a rise of more than 0.08.
- Lying (+0.065), sitting (−0.000) and standing (+0.024) show no clear difference either.
- With five dogs a p-value cannot fall below 0.06, so none is given in that row.

### The plan probably overstated what this test could find

The plan used the spread from shuffling labels within dogs (0.062). It predicted detection about 9 times in 10 for a difference of 0.21 and 4 times in 10 for half that size. Shuffling can miss variation between dogs. The [observed 95% interval](2026-12-24-dog-bark-whine-repeat.json) gives an estimated standard error of (0.0801 + 0.2949) / 3.92 ≈ 0.0957.

**Retrospective check, 24 December 2026.** The earlier estimates were roughly 5 in 10 and 1 in 10. The record gives no simulation settings to reproduce the latter. For a check using 17 independent dogs, take a noncentral t distribution with 16 degrees of freedom and noncentrality equal to the assumed difference divided by the unrounded standard error. The probability outside ±2.120 (two-sided 5% cutoff) is **54% for 0.21 and 18% for 0.105**. The normal approximation in [#136](https://github.com/lazarevtill/pets2human/pull/136) gives 59% and 20%.

Both approximations take the estimated spread as given. Neither reproduces the weighted sign flips and interval criterion together, so the actual power remains unknown. The result stays inconclusive. As in [T-124](https://github.com/lazarevtill/pets2human/pull/124), future planning should allow for variation between animals.

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. All differences are the same; exact p for the primary 0.393. Its further looks (about 45, exploratory, chosen after the score):

- **This test and T-129 cannot be told apart:** their difference is +0.10 (−0.10 to +0.31).
- **Few dogs decide it.** The largest dog has 16% of the weight, the top five 52%. Eight dogs lie below zero, two at zero, seven above. Without the most negative dog the number is −0.020.
- **Weak labels may blur it.** 26 of the 132 labels rest on a single interval. With a margin of two or more it is −0.30 (−0.46 to −0.06; p = 0.057; 11 dogs), with six calling intervals or fewer it is +0.01. A neighbour's call noted for the wrong dog would do this. The cuts were chosen after the score, so this is a lead and no result.
- A number pooled with T-129 is not reported. It was not planned, and 85% of it would be T-129 itself.

### Rivals left

- Wrong or weak labels hide a difference; or T-129's difference is smaller than it looked, or special to its shelter. These data cannot choose.
- In 28 of the 132 videos the posture codes add up to less than the full minute, so the dog, and its tail, may have been out of view.

### What this can be used for

- **T-129 is neither confirmed nor refuted.** Its place in the count of all tests does not change.
- The words "repeated", "not repeated" or "same direction, so it supports T-129" would all be wrong.

**One next test.** About 40 dogs with both kinds of minute, with only labels that rest on two or more intervals, fixed in advance.

### Not checked

The videos, who coded them, how well coders agreed, and whether the tail could be seen.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Erica Feuerbacher, [Virginia Tech 10.7294/21971306](https://doi.org/10.7294/21971306.v2), 2023, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
