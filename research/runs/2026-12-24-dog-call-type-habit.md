# Run: is "bark or whine" a habit of the dog, or does it change from day to day?

- Status: **plan frozen, not scored**
- Species and scope: 289 dogs of one county shelter, 1,766 one-minute videos in their kennels, at most one per day. Tables of shares, no audio
- Track: [T-131](https://github.com/lazarevtill/pets2human/pull/131); same table as [T-129](https://github.com/lazarevtill/pets2human/pull/129), different question. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S425, Alexandra Protopopova, Lindsay Renee Mehrkam, May Meredith Boggess and Clive David Lawrence Wynne (2014), [In-Kennel Behavior Predicts Length of Stay in Shelter Dogs](https://doi.org/10.1371/journal.pone.0114319), PLOS ONE 9(12):e114319, [data on Dryad](https://doi.org/10.5061/dryad.5n7p9), file `InKennelBxPredictsStay.xlsx` (MD5 `cfe4b999…`). #129 adds the ledger row
- Permission: the data are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) in the Dryad record and its Zenodo copy. Rows per dog are not published here
- Labels, coded from video by trained students: the share of twelve 5-second intervals with **barking** (very short, low call) or **whining** (cyclic call). Neither is a meaning or an emotion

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
