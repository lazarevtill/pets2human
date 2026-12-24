# Run: does the same shelter dog behave differently when it barks and when it whines?

**Short answer: yes, in one behaviour clearly.** In 45 shelter dogs filmed at the front of the kennel, a dog's mostly whining minutes had on average 2.5 fewer of twelve 5-second intervals with tail wagging than its mostly barking minutes (95% interval 1.6 to 3.5).
They also had 1.4 more with lying down (0.7 to 2.2), but this is not clear once the day is taken into account. Both may be one difference in general activity. Nothing here says what either call means.

- Status: **supported for tail wagging and lying down** by the frozen rule; tail wagging is firm, lying down is weak. Plan `557ad39`, amended before scoring at `a814bbd`, scored once at `a814bbd`. Rebuilt by a second agent from the plan alone, same numbers ([independent check](#independent-check))
- Species and scope: 289 dogs of one county shelter, 1,766 one-minute videos in their kennels, at most one per day. Tables of shares, no audio
- Track: [T-129](https://github.com/lazarevtill/pets2human/pull/129). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S425, Alexandra Protopopova, Lindsay Renee Mehrkam, May Meredith Boggess and Clive David Lawrence Wynne (2014), [In-Kennel Behavior Predicts Length of Stay in Shelter Dogs](https://doi.org/10.1371/journal.pone.0114319), PLOS ONE 9(12):e114319, [data on Dryad](https://doi.org/10.5061/dryad.5n7p9), file `InKennelBxPredictsStay.xlsx` (MD5 `cfe4b999…`)
- Permission: the data are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) in the Dryad record and its Zenodo copy; the article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rows per dog, with breed and dates, are not published here
- Labels, coded from video by trained students: the share of twelve 5-second intervals in which a behaviour was seen. **Barking:** very short, low call. **Whining:** cyclic call. The other behaviours are postures and movements. None is a meaning or an emotion

## Question

If bark and whine tell a listener different things, the same dog should at least **do** different things in a barking minute and in a whining minute. If it does not, the kind of call adds nothing about behaviour here beyond "this dog is calling".

The article relates each behaviour to looks, time in the shelter, attention and length of stay. It never compares the calls with the other behaviours.

**Hypothesis:** at least one of ten behaviours differs between a dog's mostly whining and mostly barking minutes.
**Rivals:** (1) whining dogs are other dogs than barking dogs; (2) on two days a week a second person crouched down and spoke to the dog, which raised both calls and many behaviours; (3) a whine is quiet and is missed when the dog is far back; (4) some days are noisy or hot for all dogs.

## Seen before this plan

- Each column on its own, counts of dogs, and the article's results: with the second person, barking, whining, pawing, jumping, gazing, standing and tail wagging were all more frequent.
- Notes in the authors' code on single dogs whose behaviours rose or fell over their stay. **No bark or whine was compared with a behaviour here.**
- Spread of each difference when the labels are shuffled within dog and observer type: 0.017 to 0.047. So a difference of about one to two of the twelve intervals (0.06 to 0.17, by behaviour) would usually be found.

## Frozen comparison

- **Whining minute:** more intervals with whining than with barking. **Barking minute:** the reverse. Ties and silent minutes are left out.
- Compared only **within the same dog and the same observer type** (one passive person, or two with one speaking). This removes rivals 1 and 2.
- Only videos in which the dog was in the front half of the kennel in all twelve intervals. This limits rival 3. **45 dogs, 227 videos, 92 of them whining minutes.**
- **Ten behaviours**, each seen in at least 60 of these videos: pawing at the door, jumping on the cage door, gazing at the observer, facing away, tail wagging, standing, sitting, lying down, sniffing, panting.
- **Number per behaviour:** share of intervals in whining minutes minus barking minutes, averaged over dogs with weights for the number of minutes compared. 95% interval from 10,000 resamples of dogs.
- **Test:** flip the sign of whole dogs 10,000 times and keep the largest of the ten t-values each time. This gives p-values adjusted for looking at ten behaviours. Seed 20261224. Nothing is trained.

| Adjusted p | Verdict |
| --- | --- |
| Below 0.05 for at least one behaviour | Supported, for the named behaviours and in the direction found |
| Otherwise | Not shown. Differences smaller than those above stay possible |

Forecast: supported, more likely than not, with jumping or standing on the barking side.

## Secondary, reported whatever the primary says

1. **Rival 4:** the same after taking off what the other dogs did on that day.
2. The same in all videos, wherever the dog stood (58 dogs, 316 videos).
3. Minutes with only whining against minutes with only barking (25 dogs).
4. Each call alone against silent minutes. This shows whether a difference comes from the bark or from the whine.
5. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- The table has shares per minute, so it cannot say whether a call and a behaviour came at the same moment or which came first.
- The same student may have coded calls and behaviours from one video.
- Bodies set limits: a panting or jumping dog may be less able to whine. A difference would be real but mechanical.
- In a row of kennels a neighbour's bark can be noted for the wrong dog.
- Dogs that were locked in the inner part, or filmed in heavy rain, are missing. One shelter, May to December 2012.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `5424921`)

Nothing had been scored. The test and the verdict rule stay as they are.

- **"Not shown" means no clear difference in these dogs.** It does not mean that the kind of call adds nothing. The sentence under "Question" that says so is withdrawn.
- **Joint intervals are added:** next to each 95% interval, one that is wide enough for all ten behaviours at once (from the largest standardised error over behaviours in the same 10,000 resamples). They show which sizes stay possible.
- **Who can be compared:** only 45 of 289 dogs both barked more in one minute and whined more in another, with the same observer type and at the front all the time. Dogs that always do the same, dogs with one video and dogs that stay back are not covered.
- **Observers:** the person in front of the kennel is part of the situation. Eleven women took turns, and the table does not say who.
- A link between a call and a behaviour is not a meaning.

## Command

`TABLE.xlsx` is the Dryad file; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_dog_bark_whine_behaviour
python -m experiments.dog_bark_whine_behaviour inspect TABLE.xlsx
python -m experiments.dog_bark_whine_behaviour score TABLE.xlsx
```

---

## Results

Scored once at `a814bbd`, exit 0. [Output](2026-12-24-dog-bark-whine-behaviour.json). Difference: share of the minute in whining minutes minus barking minutes of the same dog under the same observer type. Dogs with more compared minutes count more. 45 dogs, 227 videos, 92 whining.

| Behaviour | Whining minus barking | 95% interval | Interval for all ten at once | Adjusted p |
| --- | ---: | --- | --- | ---: |
| **Tail wagging** | −0.211 | −0.293 to −0.132 | −0.327 to −0.095 | 0.0004 |
| **Lying down** | +0.120 | +0.060 to +0.180 | +0.035 to +0.204 | 0.0024 |
| Sitting | +0.106 | +0.034 to +0.177 | +0.004 to +0.209 | 0.08 |
| Standing | −0.122 | −0.208 to −0.026 | −0.252 to +0.008 | 0.17 |
| Facing away | +0.031 | −0.010 to +0.076 | −0.031 to +0.094 | 0.83 |
| Gazing at the observer | −0.052 | −0.130 to +0.029 | −0.165 to +0.061 | 0.89 |
| Jumping on the door | −0.024 | −0.067 to +0.017 | −0.084 to +0.035 | 0.94 |
| Panting | −0.050 | −0.145 to +0.046 | −0.188 to +0.088 | 0.98 |
| Pawing at the door | +0.018 | −0.028 to +0.062 | −0.046 to +0.083 | 1.00 |
| Sniffing | +0.004 | −0.039 to +0.049 | −0.058 to +0.067 | 1.00 |

- **By the frozen rule: supported for tail wagging and lying down.** The forecast named jumping or standing. Jumping shows nothing; standing goes the expected way but is not clear. For sitting the joint interval just excludes zero while the adjusted p does not pass; the frozen rule uses p, so it is not claimed.
- For the other eight behaviours there is **no clear difference in these dogs**. The joint intervals still allow differences of one to three intervals for most of them.
- Leaving out one dog keeps tail wagging between −0.221 and −0.186, and lying down between +0.110 and +0.133.

**Planned checks: difference (95% interval), adjusted p**

| Check | Dogs | Tail wagging | Lying down |
| --- | ---: | --- | --- |
| Minus what the other dogs did that day (rival 4), corrected | 44 | −0.157 (−0.239 to −0.075), 0.0074 | +0.068 (−0.004 to +0.143), 0.56 |
| Wherever the dog stood | 58 | −0.210 (−0.292 to −0.132), 0.0002 | +0.083 (+0.033 to +0.133), 0.02 |
| Only whining against only barking | 25 | −0.212 (−0.318 to −0.094), 0.08 | +0.162 (+0.068 to +0.268), 0.0096 |
| Only whining against no bark or whine | 61 | +0.222 (+0.155 to +0.292), 0.0001 | −0.177 (−0.247 to −0.109), 0.0003 |
| Only barking against no bark or whine | 62 | +0.381 (+0.303 to +0.454), 0.0001 | −0.256 (−0.331 to −0.180), 0.0001 |

**The last two rows matter for reading the result.** Both calls go with *more* tail wagging and *less* lying down than minutes without them. Barking does so more strongly. So whining minutes stand between silent and barking minutes; whining does not go with lying down as such.

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. All ten differences are the same, adjusted p for tail wagging 0.0002 to 0.0007 and for lying down 0.004 to 0.005. Its further looks (50, exploratory, not corrected):

- **Tail wagging is firm.** It holds when the amount of calling is taken into account (−0.193), in pairs of minutes with nearly the same amount (−0.197, 21 dogs), for each observer type, in both sexes and both halves of the dogs, and without the five dogs that show it most (−0.139).
- **Lying down is not firm.** In the pairs with nearly the same amount of calling it is +0.021 (−0.04 to +0.11).
- **They may be one thing.** With posture taken into account, tail wagging shrinks to −0.115. With posture, calling and the day together it is −0.054 (−0.16 to +0.04).
- Barks of a neighbour noted for the wrong dog are no likely reason: dogs filmed on one day hardly share their barking (correlation 0.04).

### Corrections after scoring

- **A bug in the same-day check.** On days on which no other dog was filmed, nothing was subtracted. This touched 3 compared minutes. It is fixed with a test at `60cd7c5`. Tail wagging changed from −0.147 (adjusted p 0.013) to −0.157 (0.007), lying down from +0.076 (0.41) to +0.068 (0.56). No other number changed.
- **The t-value was not written out in the plan.** The code divides a dog sum by the root of its squared parts. With a centred version, only-whining against only-barking changes places: tail wagging p 0.024 instead of 0.08, lying down 0.063 instead of 0.01. The primary result does not depend on it.
- "Silent" minutes can hold a growl or a howl.

### How sensitive was the comparison? (24 December 2026)

The plan said a difference of 0.06 to 0.17 would usually be found. It gave a range across behaviours. **The individual sizes below are a reconstruction made after scoring.** The two lowest estimates are for pawing at the door and facing away. In this approximation, reaching 80% for pawing would take a difference of about 0.083, or one of twelve intervals.

To reproduce the check, use `front.shuffled_sd` from `inspect` (500 shuffles within dog and observer type, seed 20261224). For illustration, choose a size of 3.649 times each shuffled SD, rounded to 0.01. The multiplier adds the two-sided Bonferroni cutoff for ten tests (2.807) and the normal 80th percentile (0.842). Use each behaviour's individual 95% interval in the [results](2026-12-24-dog-bark-whine-behaviour.json) to estimate SE as width / 3.92.

| Behaviour | Shuffled SD | Assumed size | Estimated SE | Approximate chance of detection |
| --- | ---: | ---: | ---: | ---: |
| Pawing at the door | 0.01681 | 0.06 | 0.02281 | 43% |
| Jumping on the cage | 0.02461 | 0.09 | 0.02122 | 92% |
| Gazing | 0.03892 | 0.14 | 0.04061 | 74% |
| Facing away | 0.01911 | 0.07 | 0.02176 | 66% |
| Tail wagging | 0.03962 | 0.14 | 0.04099 | 73% |
| Standing | 0.04442 | 0.16 | 0.04661 | 73% |
| Sitting | 0.03567 | 0.13 | 0.03645 | 78% |
| Lying down | 0.03378 | 0.12 | 0.03074 | 86% |
| Sniffing | 0.02244 | 0.08 | 0.02237 | 78% |
| Panting | 0.04669 | 0.17 | 0.04880 | 75% |

For a size divided by its estimated SE, call the ratio r. The last column is Φ(r − 2.807) + Φ(−r − 2.807), where Φ is the standard normal cumulative distribution. This treats estimated uncertainty as fixed. The actual test flips whole dogs and uses the largest absolute t across correlated behaviours. Its detection probabilities remain unknown. The frozen verdict and intervals are unchanged.

### Rivals left

- **One difference in general activity or posture**, seen in several behaviours at once.
- **What the camera shows.** The tail of a lying dog is harder to see, and the same student may have coded calls and tail.
- What changed between the days: people, food, noise, time in the shelter.

### Repeat on other dogs (added 24 December 2026)

[#138](https://github.com/lazarevtill/pets2human/pull/138) asked the same of 61 dogs in another shelter. It is **undecided:** −0.109 (−0.295 to +0.080), 17 dogs. It fits the result here and no difference equally well.

### What this can be used for

- Inside one dog, the kind of call goes with a different amount of visible activity: least without calls, more with whining, most with barking. That is a hint that the kind of call is worth keeping apart, not a translation.
- It does not say that wagging and calling came at the same moment, and it covers only dogs that did both kinds: 45 of 289.

**One next test.** In other dogs filmed over several days: does tail wagging still differ between barking and whining minutes when posture and the amount of calling are the same? Coders of the tail should not hear the sound.

### Not checked

The videos, who coded what, the place of the kennels, the weather and the order inside a minute.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Alexandra Protopopova, Lindsay Renee Mehrkam, May Meredith Boggess and Clive David Lawrence Wynne, [Dryad 10.5061/dryad.5n7p9](https://doi.org/10.5061/dryad.5n7p9), 2014, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
