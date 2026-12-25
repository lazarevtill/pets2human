# Bark or whine in repeated shelter recordings

**Eligible recordings of the same dog agreed more often.** In one Florida shelter, the predominant call (bark or whine) matched in 73.2% of same-dog pairs versus an expected 52.3% with a different dog. The comparison used 1,314 pairs of one-minute videos on different days under the same observer type, weighting each of the 126 eligible dogs equally. Chance-adjusted agreement was **0.44 (95% interval 0.31 to 0.56)**.

Repeated recordings can share a kennel, neighbours and coder as well as a dog. The estimate cannot separate those influences. It does not establish an individual habit, identify a dog or tell us what a change of call means.

- Plan `f8006c7`, amended before scoring at `f09cc32`, scored once at `f09cc32`. A second agent rebuilt the test from the amended plan ([independent check](#independent-check)).
- Species and scope: 289 dogs of one county shelter, 1,766 one-minute videos in their kennels, at most one per day. Tables of shares, no audio
- Track: [T-131](https://github.com/lazarevtill/pets2human/pull/131); same table as [T-129](https://github.com/lazarevtill/pets2human/pull/129), different question. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent independently rebuilt the result after scoring
- Source: S425, Alexandra Protopopova, Lindsay Renee Mehrkam, May Meredith Boggess and Clive David Lawrence Wynne (2014), [In-Kennel Behavior Predicts Length of Stay in Shelter Dogs](https://doi.org/10.1371/journal.pone.0114319), PLOS ONE 9(12):e114319, [data on Dryad](https://doi.org/10.5061/dryad.5n7p9), file `InKennelBxPredictsStay.xlsx` (MD5 `cfe4b999…`). #129 adds the ledger row
- Permission: the data are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) in the Dryad record and its Zenodo copy. Rows per dog are not published here
- Labels, coded from video by trained students: the share of twelve 5-second intervals with **barking** (very short, low call) or **whining** (cyclic call). Neither is a meaning or an emotion

**Interpretation updated 25 December 2026.** The original question, comparison, verdict rules and amendment below retain their wording. The plan’s “habit” and the output field `habit` label an agreement statistic. Zero means agreement at the different-dog baseline, and one means perfect agreement in eligible pairs. The statistic does not measure how much variation the dog or the day caused. Coding errors could shift the estimate in either direction.

## Question

A person stands in front of the kennel. Some dogs bark, some whine. If the choice is a fixed habit, then the kind of call mostly says **which dog** this is, and a translator must know the dog before it can read the call. If it changes from day to day in the same dog, the kind of call can carry something about the day.

The article fits each behaviour with looks, time in the shelter and attention. It does not say how far a dog repeats its own kind of call.

**Hypotheses:** (a) a dog repeats its kind of call more than chance; (b) less than half of the variation lies between dogs.
**Rivals for a habit:** (1) it is the breed group, not the dog; (2) it is a passing state that lasts some days; (3) a dog far back is heard less, so its whines are missed every time.

## Seen before this plan

- Each column on its own and the article's results.
- From #129: 58 dogs had both a mostly barking and a mostly whining minute under the same observer type. With 126 dogs that could have both, this already hints that dogs repeat themselves. **How much was not computed.**
- When the kinds are dealt out again among all videos, the number below varies by 0.065 around zero.

## Frozen comparison

- **Kind of a minute:** whining if more intervals had whining than barking, barking if the reverse. Ties and silent minutes are left out: 796 minutes stay.
- Two minutes of the same dog on different days with the same observer type (one passive person, or two with one speaking): **126 dogs, 1,314 pairs.**
- **Agreement:** the share of a dog's pairs with the same kind. **By chance:** the same if one of the two minutes came from another dog, each other dog counted once.
- **Primary number, "habit":** (agreement − chance) / (1 − chance), each averaged over dogs. 0: a dog's days agree no more than days of different dogs. 1: a dog never changes. In between it is the share of the variation that lies between dogs.
- 95% interval from 10,000 resamples of dogs. Seed 20261224. Nothing is trained.

| 95% interval | Verdict |
| --- | --- |
| Includes 0 or lies below | Not shown that the dog matters |
| Above 0, all below 0.5 | The dog matters, but less than the day |
| Above 0.5 | The dog matters more than the day |
| Above 0, includes 0.5 | The dog matters, share open |

Forecast: about 0.35; the dog matters, but less than the day.

## Secondary, reported whatever the primary says

1. **Rival 1:** chance agreement taken only from dogs of the same breed group (seven groups).
2. **Rival 2:** only days at least 14 apart (74 dogs); and days at most 7 apart minus days at least 14 apart in the same dogs.
3. **Rival 3:** only minutes with the dog in the front half of the kennel all the time (105 dogs).
4. The same number for calling at all against silence (213 dogs).

These cannot change the verdict.

## Known limits

- Errors in coding lower the number. The article's coders were trained to 90% agreement; no figure is given for bark and whine alone. So the true habit is probably larger than the number.
- A dog may stay in one kennel with the same neighbours. Its place could then look like a habit. The table has no kennel numbers.
- "The day" joins everything that changes: the person, noise, food, health, time in the shelter. This test does not say what changed.
- Dogs with one calling minute, or that never called, are not covered. One shelter, May to December 2012.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `e2da863`)

Nothing had been scored. The primary number and the verdict rule stay as they are.

- **Whom the number covers:** minutes with a call, in dogs with at least two such minutes under the same observer type. The output now also counts minutes without bark or whine, ties, and dogs that never called.
- **Each dog counts once,** however many pairs it has.
- **A habit is no proof of identity.** The same kennel, neighbours, coder or day of the week can make a dog's minutes alike.
- **A change is no proof that the day has a meaning.** It says only that the kind of call is not fixed.

## Command

`TABLE.xlsx` is the Dryad file; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_dog_call_type_habit
python -m experiments.dog_call_type_habit inspect TABLE.xlsx
python -m experiments.dog_call_type_habit score TABLE.xlsx
```

---

## Results

Scored once at `f09cc32`, exit 0. [Output](2026-12-24-dog-call-type-habit.json).

**Whom this covers:** 1,766 minutes of 289 dogs. 944 minutes had no bark or whine and 26 as much of both. 512 were mostly barking, 284 mostly whining. 211 dogs called at least once; 126 can be compared.

| Pairs of minutes of the same dog, same observer type | Dogs | Pairs | Same call | Same call, different dogs | Adjusted agreement (95% interval) |
| --- | ---: | ---: | ---: | ---: | --- |
| **Primary** | 126 | 1,314 | 73.2% | 52.3% | **0.44 (0.31 to 0.56)** |
| Chance from dogs of the same breed group | 126 | 1,314 | 73.2% | 52.5% | 0.44 (0.31 to 0.56) |
| Dog at the front all minute | 105 | 869 | 74.3% | 52.3% | 0.46 (0.32 to 0.59) |
| Days at least 14 apart | 74 | 567 | 75.4% | 52.2% | 0.48 (0.34 to 0.63) |
| Calling at all, against no bark or whine | 213 | 4,937 | 66.2% | 51.5% | 0.30 (0.22 to 0.38) |

- The interval lies above zero and includes 0.5. This triggered the frozen verdict “the dog matters, share open”. The forecast below 0.5 was inconclusive. The data support higher within-dog agreement under these conditions.
- Restricting the comparison to dogs of the same breed group barely changed the estimate.
- **Days at most 7 apart minus days at least 14 apart:** +0.9 points (−7 to +9), 58 dogs. No clear change; see the check below before reading this as "stable".

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score. Adjusted agreement was 0.43 (0.29 to 0.56), and 0.4393 as here when chance is taken from all dogs that called. The plan did not say which other dogs to use. Its further looks (about 70, exploratory, not corrected):

- **Agreement above the baseline.** Adjusted agreement stays above zero with every pair counted once, with chance taken from other dogs on the same day (0.39), and inside groups of size, age, weekday and time in the shelter. Puppies alone (19 dogs) are inconclusive.
- **Persistence is uncertain.** At gaps of at least 28 days, adjusted agreement was 0.01 (−0.27 to 0.30, 35 dogs). The exploratory decline with gap length (p = 0.03) was one of many comparisons. These data establish no time cutoff.
- **Observer comparison.** In the same 53 dogs, adjusted agreement was 0.34 with one passive person and 0.64 when a second person spoke to the dog (difference 0.11 to 0.50).
- **Distribution.** The dogs' shares of whining spread smoothly.
- **Same-day comparison.** Different dogs on one day agree only 0.06 above chance (−0.03 to 0.16).

### Rivals left

- **Label errors.** Under the illustrative error model, perfect underlying agreement could yield about 0.44 with 16% misclassified minutes. With 5% misclassified, the corrected estimate would be 0.55. The observed estimate in minutes with a clear majority was 0.62. The actual coding error rate is unknown.
- **A fixed kennel, the same neighbours or the same coder can raise it.** The table has none of these. The article reports that most dogs were housed alone, apart from litters of puppies and a few pairs. Even single housing can leave each dog associated with a particular location (housing comparison added 24 December 2026, [#139](https://github.com/lazarevtill/pets2human/pull/139)).
- "Front all minute" includes 137 minutes in which the dog was also noted at the back.

### The same number on other dogs (added 24 December 2026)

[#139](https://github.com/lazarevtill/pets2human/pull/139) found 0.61 (0.42 to 0.77) in 45 dogs of another shelter, within one week and with chance taken from dogs of the same kind of housing. Both studies leave the dog’s contribution entangled with its kennel, neighbours and coder. See also [#140](https://github.com/lazarevtill/pets2human/pull/140) for a separate comparison across weeks.

### What this can be used for

- Keep dogs apart in evaluation, as [T-129](https://github.com/lazarevtill/pets2human/pull/129) does. Compare recordings within dogs and report the time gaps. The Florida data leave persistence at 28 days or more uncertain.
- The article already reports that 100 of 131 dogs showed no significant change in any behaviour over their stay. New here is a number for the kind of call.

**One next test.** In existing authorized videos taken at least four weeks apart, compare agreement for dogs that changed kennels with agreement for dogs that stayed in one kennel. Use two coders unaware of dog identity and match observer type.

### Not checked

How well coders agree on bark and whine (not published for this study), sound, kennel places and coders.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Alexandra Protopopova, Lindsay Renee Mehrkam, May Meredith Boggess and Clive David Lawrence Wynne, [Dryad 10.5061/dryad.5n7p9](https://doi.org/10.5061/dryad.5n7p9), 2014, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
