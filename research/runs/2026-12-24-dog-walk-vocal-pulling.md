# Run: does the same shelter dog pull more on walks on which it vocalises?

**Short answer: with the same walker, a dog's vocal walks had more pulls than its quiet walks in about 63 of 100 pairs** (+0.127 above one half, 0.038 to 0.213; 47 dogs).
The likeliest reason is what the dog met on the way, such as another dog. So vocalising is linked here to the walk, not shown to be a sign of a state of the dog.

- Status: **supported**. Plan `c88f07f`, scored once at `4a1d721`. Rebuilt blind by a second agent, same numbers ([independent check](#independent-check))
- Species and scope: 120 dogs of one shelter, 707 leash walks, first 10 minutes each. Tables of counts, no audio
- Track: [T-128](https://github.com/lazarevtill/pets2human/pull/128). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S424, Betty McGuire, Bailey Guy, Miles Garland and Alexandra Jackson (2025), [Behaviors of Shelter Dogs During Harnessing and Leash Walks: Prevalence, Demographics, and Length of Stay](https://doi.org/10.3390/ani15060856), Animals 15(6):856, supplement Table S2 (MD5 `2c8c5a69…`)
- Permission: article and supplement are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows this analysis with credit. Changes: counts recombined into totals. The table holds dogs' names and shelter numbers; they are not published
- Labels, spoken into a phone by the person walking the dog: **vocal walk**, at least one bark, growl or whine in the 10 minutes (almost all were barks); **pulls**, the number of times the leash went tight and visibly pulled the walker. None is a meaning or an emotion

## Question

The article relates each behaviour to sex, age, size and walk number, one at a time. It does not ask whether vocalising and pulling come **on the same walks of the same dog**.

Barking could be a fixed habit: some dogs bark, some do not. Or it could go with what the dog is doing on that day. Only the second kind can tell a listener something about the moment.

**Hypothesis:** a dog's walks with vocalising have more pulls than its quiet walks.
**Rivals:** (1) lively dogs bark and pull on every walk; (2) walkers differ in what they note; (3) both change over a dog's stay.

## Seen before this plan

- The totals of each column (151 vocal walks of 707, 0 to 37 pulls), counts of dogs, and the article's results. **No vocal walk was compared with a quiet one.**
- Spread of the primary number when vocal walks are shuffled within dog and walker: 0.045. So a shift of about 0.13 would usually be found, for example a vocal walk beating a quiet one in 63 of 100 pairs.

## Frozen comparison

- Walks of the same dog **with the same walker**. This removes rivals 1 and 2. A dog counts if it has a vocal and a quiet walk with one walker and its pulls differ there: **47 dogs**.
- **Primary number per dog:** the chance that a vocal walk has more pulls than a quiet walk (ties count half), minus 0.5.
- Mean over dogs, 95% interval from 10,000 resamples of dogs, sign-flip p. Seed 20261224. Nothing is trained.

| 95% interval | Verdict |
| --- | --- |
| Above 0 | Supported: more pulling on vocal walks |
| Below 0 | Contradicted: less pulling on vocal walks |
| Otherwise | Inconclusive |

Forecast: supported, about +0.10.

## Secondary, reported whatever the primary says

1. **Rival 3:** each vocal walk against the nearest quiet walk before and after it with the same walker (25 dogs), in pulls.
2. Jumping on the walker during the walk instead of pulls (18 dogs).
3. **Something that comes first:** jumping on the walker while being harnessed, before the walk (20 dogs). Does it go with vocalising later on that walk?
4. The range when one dog is left out.

These cannot change the verdict. Secondaries 2 and 3 have few dogs and can only show large differences.

## Known limits

- One person walked the dog and noted both behaviours, so a "difficult walk" may have been noted more fully for both.
- A dog that sees another dog may bark and pull at the same moment. The link would then be about what it met, not about its state. The table has no times.
- One shelter; three of the four walkers gave few of the usable walks.
- Table S2 has 121 dog numbers for the article's 120 dogs. One number is probably mistyped; it is left as it is.

## Command

`TABLE.xlsx` is supplement Table S2; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_dog_walk_vocal_pulling
python -m experiments.dog_walk_vocal_pulling inspect TABLE.xlsx
python -m experiments.dog_walk_vocal_pulling score TABLE.xlsx
```

---

## Results

Scored once at `4a1d721`, exit 0. [Output](2026-12-24-dog-walk-vocal-pulling.json).

| Same dog, same walker: vocal against quiet walks | Dogs | Difference (95% interval) | Above / below 0 | p |
| --- | ---: | --- | --- | ---: |
| **Pulls (primary), chance of more minus 0.5** | 47 | **+0.127 (0.038 to 0.213)** | 28 / 12 | **0.010** |
| Pulls against the nearest quiet walks, number of pulls | 25 | +0.73 (−0.43 to 1.89) | 15 / 9 | 0.25 |
| Jumping on the walker during the walk | 18 | −0.043 (−0.174 to 0.089) | 8 / 10 | 0.53 |
| Jumping while being harnessed, before the walk | 20 | +0.013 (−0.087 to 0.116) | 11 / 9 | 0.81 |

Leaving out one dog keeps the primary number between +0.119 and +0.140.

- **By the frozen table: supported.** The forecast was about +0.10.
- **Rival 3, a change over the stay, is not ruled out.** The planned check against neighbouring walks points the same way but its interval includes zero.
- **Jumping gives no result either way.** Few dogs; only a large link could have been seen. The one thing that comes before the walk does not announce vocalising here.

### Independent check

A second agent rebuilt the test from the plan alone: +0.129 (0.040 to 0.214), p = 0.007. It found no bug. The small gap has one cause: the plan did not say what to do with a dog and walker whose values never differ. The scored code leaves such pairs out, the rebuild kept them; with the same rule the numbers are equal.

**What the dog met is the strongest rival.** Another table of the article (S1, first walks only) notes what the vocalising and the pulling were aimed at. All of this is exploratory, about 60 looks without correction:

- In all 16 dogs that vocalised at and pulled towards something visible, one kind of target (a dog with a person, a person, a vehicle, other) was shared. Random pairing gives 12.7 (p = 0.005).
- Dogs pulled towards another dog on 13 of the 17 first walks with vocalising at a dog, and on 15 of the 103 others.
- This compares dogs, not walks of one dog, and one incident may have been noted as both.

**Other checks:**

- The link holds with labels shuffled within dog and walker (p = 0.004), for the main walker alone (+0.128), without first walks (+0.132) and as a plain difference (+1.5 pulls on average, median 0.75). The other three walkers alone have 10 dogs: too few.
- **Change over the stay:** vocal walks beat earlier quiet walks (+0.23, 31 dogs) but hardly later ones (+0.04). The average of both still holds (+0.138). With each dog's own trend removed it is +0.076 (−0.014 to 0.161).
- **"The walker notes more of everything" is not supported:** jumping, leash grabbing or mouthing came on 17% of vocal and 21% of quiet walks.

### Corrections to the plan (after scoring)

- **Two of the 47 dog numbers are probably one dog:** same name, traits and walker, walks 1 to 3 and then 4 to 9. The plan noticed one number too many but not that it was in the sample. Merged, there are 46 dogs and +0.137 (0.048 to 0.223).

### What this can be used for

- A bark, growl or whine on a walk goes with more pulling on that same walk, beyond the habits of the dog and of the person walking it.
- It does not say that barking comes first or causes the pulling, that both happen at the same moment, or that either shows excitement or any other state. The table has no times.
- The label joins barks, growls and whines. Almost all were barks.

**One next test.** On walks with time stamps and noted encounters: within one dog, does vocalising go with pulling in minutes *without* anything met? No such open set is known here.

### Not checked

Dates (the table has none, so dogs walked on one day may share its conditions), targets after the first walk, and the article's own scripts.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Betty McGuire, Bailey Guy, Miles Garland and Alexandra Jackson, [Animals 2025, 15(6):856](https://doi.org/10.3390/ani15060856), supplement Tables S1 and S2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: counts recombined into totals.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
