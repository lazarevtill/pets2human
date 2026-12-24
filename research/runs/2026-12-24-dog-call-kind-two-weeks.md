# Run: do dogs differ consistently in their kind of call, bark or whine, over up to two weeks? A third shelter

- Status: **plan frozen, amended before scoring, not scored**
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
