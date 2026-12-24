# Run: does the same shelter dog pull more on walks on which it vocalises?

- Status: **plan frozen, not scored**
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
