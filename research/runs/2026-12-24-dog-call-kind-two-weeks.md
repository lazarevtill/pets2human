# Run: do dogs differ consistently in their kind of call, bark or whine, over up to two weeks? A third shelter

**Short answer: dogs differ consistently here too, but the score added little that was not known before.** In 27 dogs of a Texas shelter, two filmed minutes of the same dog had the same main call, bark or whine, in 84% of pairs, against 49% with another dog: **0.69 (0.46 to 0.89)** on a scale where 0 is chance and 1 is no change.
Only 7 of the 27 dogs had both kinds, which was known before scoring and nearly fixes the number. Dog, place and coder cannot be separated.

- Status: **dogs differ consistently over the sessions (dog, kennel or coder)**. Plan `e3c7a17`, amended before scoring at `701360d`, scored once at `701360d`. Rebuilt blind from the plan by a second agent: same primary number, 0.69 ([independent check](#independent-check))
- Species and scope: 84 newly arrived dogs of the city shelter in Lubbock, Texas, 2016, filmed for one minute in their kennels on up to seven days within two weeks. Table of shares, no audio
- Track: [T-131](https://github.com/lazarevtill/pets2human/pull/131)'s number on a third group of dogs, after [#139](https://github.com/lazarevtill/pets2human/pull/139). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: **S433**, Alexandra Protopopova, Nathaniel J. Hall, Kelsea M. Brown, Allison S. Andrukonis and Jessica P. Hekman (2019), [Behavioral predictors of subsequent respiratory illness signs in dogs admitted to an animal shelter](https://doi.org/10.1371/journal.pone.0224252), PLOS ONE 14(10):e0224252, supporting file S1, `finalData.csv` (MD5 `bb080200…`)
- Permission: the **file itself** is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). PLOS deposited it on figshare ([record 10030847](https://figshare.com/articles/dataset/_/10030847)), whose licence field and metadata feed both say CC BY 4.0; the archive has the same checksum there as the one used here (MD5 `474ed01c…`). Changes: shares recombined into totals. Dogs have numbers; no row is published. Only the dog's number and the bark and whine columns are used
- Labels, coded from video by the authors: share of 5-second intervals with **barking** (very short, low call) and **whining** (cyclic call). Neither is a meaning or an emotion

## Question

T-131 (Florida, 0.44) and #139 (Montana, 0.61 within one week) found that dogs differ consistently in whether they mostly bark or mostly whine. In #139 a dog stayed in one kennel with the same neighbours all week, so the dog could not be told apart from its kennel.

In this shelter dogs were **housed in groups, "with continuous rotation of animals"** (the article's words). So a dog's company changed more than in #139. **Is the difference between dogs still there, over up to two weeks?**

**Hypothesis:** yes.
**Rivals:** (1) the dog kept its kennel, and its place makes its sessions alike; the table has no kennel numbers; (2) in a group, calls of a kennel mate are noted for the wrong dog; this lowers or raises the number; (3) wrong labels lower it.

## Seen before this plan

- The article uses the behaviour of the first two sessions to predict illness. It does not report how far a dog repeats its own call.
- Counts: 50 sessions mostly whining, 49 mostly barking. 27 dogs called in two or more sessions.
- **Only 7 of these 27 had both kinds. So the direction is largely known before the score.** What is open is the size compared with chance, its interval, and whether it falls with time.
- **This is an estimate more than a test.** It cannot count as a surprise.

**How exact can it be?** Dogs differed in T-131 with a standard deviation of about 0.71 on this scale (0.063 times the root of 126). With 27 dogs the interval should reach about 0.27 to each side. This is taken from the spread between dogs, not from shuffled labels; [#138](https://github.com/lazarevtill/pets2human/pull/138) shows why.

## Frozen comparison

- Sessions 2 to 7. Session 1 has no bark column in the file.
- **Kind of a session:** whining if more intervals had whining than barking, barking if the reverse. Ties and silent sessions are left out. As in T-131.
- **Primary number:** T-131's: (agreement − chance) / (1 − chance) over pairs of sessions of the same dog. Chance: one of the two sessions comes from another dog that called. Every dog counts once. **27 dogs, 100 pairs.**
- 95% interval from 10,000 resamples of dogs, the other dogs taken from the same resample. Seed 20261224. Nothing is trained.

| 95% interval | Verdict |
| --- | --- |
| Above 0 | **Dogs differ consistently over the sessions** (dog, kennel or coder) |
| Otherwise, all below 0.22, half of T-131's number | **Not found:** half of T-131's number is excluded |
| Otherwise | **Inconclusive** |

Forecast: about 0.5, above 0.

## Secondary, reported whatever the primary says

1. **Time:** sessions next to each other (26 dogs), two or more apart (16 dogs), three or more apart, that is a week or longer (9 dogs).
2. The range when one dog is left out.

These cannot change the verdict. Nine dogs can show very little.

## Known limits

- 27 dogs, and the direction is no news.
- Dogs left the study: 84 were filmed in session 2, 17 in session 7. Dogs that stay longer may differ from others.
- The same behaviour list and partly the same authors as T-131.
- No kennel, neighbour or coder is in the table. A positive result is not shown to belong to the dog itself, and the word "habit" is not used.
- Only 7 dogs have both kinds of session, too few to repeat [T-129](https://github.com/lazarevtill/pets2human/pull/129) (tail wagging) here. That is not attempted.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `e3c7a17` and an independent review)

Nothing had been scored. The primary number and its verdict rule stay as they are.

- **Changing company is a policy of the shelter, not a fact about each dog.** The article describes "continuous rotation of animals" in general. The table does not say which dog had new kennel mates, or when, or whether a dog changed its kennel. So this test cannot check rival 1 or the effect of neighbours for any dog. **A positive result would be only weak evidence that unchanging company is not the reason.** The sentence "a dog's company changed more than in #139" is likely but not verified.
- **Added, the most important secondary: other dogs from the same sessions.** Many dogs left early. If calling changes over the days for all dogs, and dogs are filmed at different times, the primary number can show consistency where there is none. In made-up data of that kind it was above 0.4, and 0 once sessions were matched. So the same number is also computed with the other dog's call taken from the same session as the call it replaces.
- **How the two are read together, fixed now:** if the primary is above 0 but the interval of the matched number is not, the result is reported as "not shown once sessions are matched".
- **Checks:** a needed column that is missing or occurs twice, a line without a dog's number, and values that are no shares stop the run. The kind of a session is taken from the sign of the difference, not from rounding to twelfths, because some videos have 11 intervals; a difference smaller than half an interval stops the run. If more than 1 in 100 resamples has no value, the verdict is "insufficient".

## Command

`finalData.csv` is in the supporting file S1; needs numpy.

```sh
python -m unittest tests.test_dog_call_kind_two_weeks
python -m experiments.dog_call_kind_two_weeks inspect finalData.csv
python -m experiments.dog_call_kind_two_weeks score finalData.csv
```

---

## Results

Scored once at `701360d`, exit 0. [Output](2026-12-24-dog-call-kind-two-weeks.json).

| Pairs of sessions of the same dog | Dogs | Same call | Same call, other dogs | Number (95% interval) |
| --- | ---: | ---: | ---: | --- |
| **Primary: other dogs from all sessions** | 27 | 84% | 49% | **0.69 (0.46 to 0.89)** |
| Other dogs from the same sessions | 27 | 84% | 47% | 0.70 (0.48 to 0.89) |
| Sessions next to each other | 26 | 85% | 49% | 0.70 (0.45 to 0.90) |
| Two or more sessions apart | 16 | 79% | 49% | 0.58 (0.19 to 0.89) |
| Three or more sessions apart, a week or longer | 9 | 81% | 48% | 0.64 (0.25 to 1.00) |

- **By the frozen table: dogs differ consistently over the sessions.** Leaving out one dog keeps the number between 0.68 and 0.76.
- **Matching sessions gave a similar estimate** (0.70 versus 0.69). This comparison accounts for when the dogs were filmed. Dogs that stayed longer may still differ from those that left early.
- **Whether it falls with time stays open here.** Nine dogs have sessions a week apart; the interval runs from 0.25 to 1. Florida's longer gaps point to fading, [see below](#three-shelters-side-by-side).

### Reporting check after scoring (24 December 2026)

The original code reported the primary verdict alone. In a synthetic example with different filming schedules, the primary interval was above zero and the session-matched interval was below zero. The report now applies the amended rule for reading the two together. Both intervals in the pinned data are above zero. The estimates, saved output and conclusion are unchanged.

### What the score added

Very little. The count before the plan showed 7 dogs with both kinds. By chance it would have been about 18 (computed by the checker). Together with the number of sessions per dog this fixes the primary number between 0.65 and 0.69 whatever else is in the data. **This run gives the size and its uncertainty. It was no test that could have failed.**

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. **From the plan alone:** primary 0.692 (0.46 to 0.89), the same. The number with matched sessions was first 0.700, because of an error of the checker, and 0.704 after it. The plan did not say who the other dogs are; the code uses all 45 dogs that called, and with only the 27 the number is 0.696. Its further looks (about 50, exploratory, not corrected):

- **Interval:** another method gives 0.42 to 0.87. In simulations the interval covers the truth in 93% of cases instead of 95%, with a lower end that is a little too high.
- **Weak labels:** 16 of the 99 sessions rest on a margin of one interval. With two or more it is 0.81 (0.61 to 0.97), 22 dogs.
- **12 dogs have only one pair** of sessions (0.84), 15 have more (0.58, 0.27 to 0.85). Whether they differ is unclear.

### Rivals left

- **Place.** The article says that rows of kennels were split by sex and that dogs that fought were housed alone. It also says that kennels held different groups of dogs at different times. The table does not say this for any dog.
- A state that lasts some days, or one coder for all sessions of a dog.
- **Calls of a kennel mate** noted for the wrong dog. The file has no kennel, so this cannot be checked.
- The article reports 99% raw agreement between coders over all behaviours, and no figure for bark or whine.

### Three shelters side by side

| Shelter | Dogs | Time between videos | Number (95% interval) |
| --- | ---: | --- | --- |
| Florida, [T-131](https://github.com/lazarevtill/pets2human/pull/131) | 126 | days to weeks | 0.44 (0.31 to 0.56) |
| Montana, [#139](https://github.com/lazarevtill/pets2human/pull/139) | 45 | up to 6 days, same housing | 0.61 (0.42 to 0.77) |
| Texas, here | 27 | up to two weeks | 0.69 (0.46 to 0.89) |

- **It may not last.** In Florida, the only one of the three with longer gaps, pairs of videos at least 14 days apart gave 0.48 (0.34 to 0.63; 74 dogs), but pairs at least 28 days apart gave **0.01 (−0.27 to 0.30; 35 dogs)**, and agreement fell with the gap (exploratory). Montana covers 6 days and Texas two weeks, so neither can offset this. **Consistency over a month or longer is not shown,** and a state that lasts some weeks fits all three shelters.
- **The same direction in three shelters.** No difference between them is shown (Texas minus Florida 0.25, −0.01 to 0.49).
- **These are not three independent confirmations.** All use the same definitions of bark and whine, Florida and Texas share an author, and the direction was largely known before the scores in Montana and Texas. The numbers are not pooled.

### What this can be used for

- For a listener or a model: which dog (in which place) is calling says a lot about whether it barks or whines. So a call should be compared with other calls of the same dog **from the same days or weeks.** Older recordings of a dog are not shown to serve.
- It does **not** show a habit, a personality or a mark of identity, and it does not rule out the kennel or the neighbours.

**One next test.** Dogs whose moves between kennels are recorded: does the kind of call move with the dog?

### Not checked

The videos, sex, kennels and coders.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Alexandra Protopopova, Nathaniel J. Hall, Kelsea M. Brown, Allison S. Andrukonis and Jessica P. Hekman, [PLOS ONE 14(10):e0224252](https://doi.org/10.1371/journal.pone.0224252), 2019, file S1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the file on [figshare](https://figshare.com/articles/dataset/_/10030847). Changes: shares recombined into totals.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
