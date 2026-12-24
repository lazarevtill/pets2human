# Run: does a kitten's voice at three weeks still pick it out from its littermates at six weeks?

**Short answer: yes, but modestly.** In 34 kittens from 11 litters, a kitten's separation calls at about 20 and 41 days were closer to each other than to a littermate's in 63% of comparisons (chance 50%, 95% interval 52% to 72%, p = 0.007). The size depends on one large litter and on the distance used.
Inside one recording the same measures reach 92% to 98%. So a score from one recording per animal does not tell how well the animal can be picked out three weeks later.

- Status: **supported: the voice carries over**. Plan `c0c302b`, amended before scoring at `ec1f1fc`, scored once at `ec1f1fc`. Rebuilt by a second agent from the plan alone, same numbers ([independent check](#independent-check))
- Species and scope: 46 kittens of 13 mothers, separation calls recorded at about 20 and 41 days of age. Table of 4,922 measured calls, no audio
- Track: [T-133](https://github.com/lazarevtill/pets2human/pull/133); follows [T-9](../../LOG.md) on cat identity. Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S428, Péter Márk Szenczi (2025), [Database for the manuscript: Location over voice](https://doi.org/10.6084/m9.figshare.29386538), figshare, file `LoV_database.xlsx` (MD5 `93681d09…`), for Szenczi, Faragó, Urrutia, Hudson and Bánszegi (2026), [Animal Behaviour 238:123640](https://doi.org/10.1016/j.anbehav.2026.123640)
- Permission: the data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) in the DOI registry (DataCite); figshare's own interface leaves the field blank. The article is CC BY-NC-ND and is only cited. Changes: measures recombined into totals. The table holds mothers' names; they are not published
- The calls were recorded by the authors for their own study, two minutes per kitten and age. This run uses the finished table only

## Question

Earlier tests here found that recordings of one cat match each other, but a cat always came with its own home and recorder, so voice and place could not be told apart ([#33](https://github.com/lazarevtill/pets2human/pull/33)).
Here every kitten sat in the same foam-lined box, 0.5 m from the same microphone. The article shows that kittens can be told apart **inside one recording** per age. That can also come from the state of the kitten on that day. It does not compare the two ages.

**Hypothesis:** a kitten's calls at six weeks are more like its own calls at three weeks than like those of its littermates.
**Rivals:** (1) littermates share mother, room, date and handling: they are the comparison, so this drops out; (2) the likeness inside one recording belongs to the day, not to the kitten; (3) sex; (4) body size: a kitten that stays larger keeps a lower pitch.

## Seen before this plan

- The abstract and quoted passages of the article: 54% and 41% of calls assigned to the right kitten inside one age; littermates resemble each other.
- The number of calls per kitten and age, and the names of the columns. **No value of a call at three weeks was compared with one at six weeks.**
- With the late recordings dealt out again inside litters, the primary number varies by 0.056 around 0.50. So a true value of about 0.65 would usually be found.

## Frozen comparison

- Kittens with at least 5 calls at both ages: 35, of which **34 have a littermate, in 11 litters**. Median 64 calls at three weeks and 27 at six.
- **Six measures per call,** one per aspect: mean pitch, pitch range, place of the pitch peak inside the call, length, tonality (harmonics-to-noise), jitter. Pitch, range, length and jitter as logarithms. Loudness is left out, because it also depends on where the kitten sat.
- **One point per kitten and age:** the median of its calls, then put on one scale inside each age (mean 0, spread 1 over kittens). Growing up drops out.
- **Primary number:** for every kitten and littermate, is the kitten's own distance from three to six weeks smaller than the distance to the littermate's calls? Both directions, ties half, averaged per kitten, then over kittens. **0.50 is chance.**
- **p:** the late recordings are dealt out again among littermates 10,000 times (one-sided). **95% interval:** 10,000 resamples of whole litters. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05 and interval above 0.50 | Supported: the voice carries over |
| Otherwise, interval ends below 0.65 | Not shown, and at most weak |
| Otherwise | Inconclusive |

Forecast: 0.62, supported or just short of it.

## Secondary, reported whatever the primary says

1. **Rival 3:** only littermates of the same sex (26 kittens).
2. Against kittens of other litters.
3. Each measure alone, and all without pitch (rival 4: size acts mostly through pitch).
4. **Rival 2, for scale:** odd against even calls of one recording, same measures and littermates, at three and at six weeks. The gap to the primary number shows how much of the likeness belongs to the day.
5. Whether littermates are closer to each other than to strangers across ages.

These cannot change the verdict.

## Known limits

- One recording per kitten and age. A kitten that is upset on both days could look like a lasting voice.
- The kittens' names join mother and a colour. The test trusts that a colour stayed with the kitten for three weeks.
- Noisy calls were removed by the authors. The 11 kittens without enough calls at six weeks are missing.
- Separation calls only, one laboratory, 11 litters.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `39be13e` and a look at the call numbers)

Nothing had been scored. The primary number, its test inside litters, the interval over litters and the verdict rule stay as they are.

- **What kind of comparison this is.** Every measure is put on one scale with all 35 kittens of that age. That is a look back at a whole group. It is no tool that would recognise a kitten it has not seen.
- **Two recordings put together.** In 15 of the 82 recordings, 13 of them at three weeks, call numbers repeat (691 calls). Calls with the same number differ as much as any two calls of that kitten, so they are different calls. The plan's line "one recording per kitten and age" is wrong for these. **Added:** the primary number without these kittens.
- **Scaling.** **Added:** the primary number with one common spread for both ages, and with ranks instead of values.
- **Missing values.** Tonality is missing for some calls; medians use the calls that have it. `inspect` prints the count for every measure.
- A result here would be about **which kitten** calls. It says nothing about what a call means. The recordings are finished; no animal was recorded or tested for this run.

## Command

`TABLE.xlsx` is the figshare file; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_kitten_voice_across_ages
python -m experiments.kitten_voice_across_ages inspect TABLE.xlsx
python -m experiments.kitten_voice_across_ages score TABLE.xlsx
```

---

## Results

Scored once at `ec1f1fc`, exit 0. [Output](2026-12-24-kitten-voice-across-ages.json). Share: how often a kitten's own early and late calls are closer than its calls and a littermate's. 50% is chance.

| Comparison | Kittens | Litters | Share | 95% interval | p (one-sided) |
| --- | ---: | ---: | ---: | --- | ---: |
| **Primary: three against six weeks, littermates** | 34 | 11 | **63%** | 52 to 72% | 0.0073 |
| Only littermates of the same sex | 26 | 9 | 71% | 58 to 78% | 0.0004 |
| Against kittens of other litters | 35 | 12 | 73% | 66 to 79% | 0.0001 |
| Without pitch | 34 | 11 | 62% | 53 to 69% | 0.0097 |
| One common spread for both ages (added before scoring) | 34 | 11 | 63% | 54 to 71% | 0.0055 |
| Ranks instead of values (added before scoring) | 34 | 11 | 73% | 62 to 83% | 0.0001 |
| Without kittens with two recordings put together (added before scoring) | 21 | 6 | 70% | 63 to 75% | 0.0011 |
| | | | | | |
| Inside one recording, three weeks: odd against even calls | 34 | 11 | 98% | 94 to 100% | 0.0001 |
| Inside one recording, six weeks: odd against even calls | 34 | 11 | 92% | 79 to 100% | 0.0001 |

**One measure at a time, three against six weeks:** pitch 65%, place of the pitch peak 63%, pitch range 61%, length 58%, jitter 53%, tonality 52%.

- **By the frozen rule: supported.** The forecast was 62%.
- **Not only sex and not only mean pitch.** Among littermates of the same sex the share is higher, not lower. "Without pitch" removes the mean pitch only; range and peak stay in.
- **Littermates are not clearly closer to each other than to strangers across ages** (difference of distances −0.11, no interval planned; the checker's version includes zero).

### Independent check

A second agent rebuilt the test from the amended plan before opening the code or the score: 63.3%, p = 0.007, interval 52% to 72%. All other numbers agree. Its further looks (about 85, and 63 sets of measures; exploratory, not corrected):

- **The direction is stable.** All 63 combinations of the six measures give more than 50%. With another common distance (Manhattan) it is 71%.
- **The size and the p-value are fragile.** Without one litter of six kittens the share is 57% and p = 0.10. Without one single kitten it can fall to 59% and p = 0.06. In 5 of 11 cases the interval reaches 50% when a litter is left out. With ranks it holds in every case (p of 0.0025 or less).
- **It is not how much or how loudly a kitten calls:** the number of calls alone gives 49%, loudness alone 55%. With calls, loudness and calling time taken out together it is 61% (p = 0.05).
- **The gap to one recording is real.** With equal numbers of calls it is 95% to 97% inside a recording and 64% across ages. The first against the second half of a recording gives 91% and 94%.
- **Why there is a gap is not shown.** It can be the day, three weeks of growth, or both. In 11 kittens with two recordings at three weeks, one matches the other in 88% of comparisons; whether these are two days is not known.
- Kittens with two recordings put together carry over in 47% (8 kittens), the others in 68%.

### Rivals left

- **A lasting trait that is not a voice of its own:** body size, or a kitten that is similarly upset on both days. Neither is in the table.
- A colour given to the wrong kitten would lower the number, not raise it.

### Correction to the plan (after scoring)

- **The plan's first sentence under "Question" is wrong.** It says that in earlier tests here a cat always came with its own home and recorder. That holds for [#33](https://github.com/lazarevtill/pets2human/pull/33), not for T-9's first test: [#9](https://github.com/lazarevtill/pets2human/pull/9) compared **ten cats of one home** across sessions and found 0.87 (0.72 to 1.00), with 0.51 for the background. So voice and home had been separated here before, in one home. New here are littermates, a gap of three weeks, one box and microphone, and 34 animals in 11 litters.
- The two numbers cannot be compared directly: other measures, adults instead of growing kittens, and an unknown time between the sessions of #9.

### What was known before

[Urrutia and coauthors (2022)](https://doi.org/10.1016/j.applanim.2022.105771), from the same laboratory, already reported that number, length and pitch of calls in a pet carrier are stable differences between 74 kittens before weaning, and in some of them up to 18 months. So a lasting difference between cats is not new. New here are the comparison with littermates under one recording set-up, several measures together, and the same yardstick inside one recording. This article was found after the score.

### What this can be used for

- Together with [#9](https://github.com/lazarevtill/pets2human/pull/9) (ten adult cats of one home): a likeness between recordings of one cat remains when home and microphone are the same. Across three weeks of growth it is much weaker than inside one recording.
- **Tests of cat identity should use recordings from different times.** One recording per animal answers another question.
- **Why the score drops is not known.** Recording day and three weeks of growth cannot be separated here. For context only: [#50](https://github.com/lazarevtill/pets2human/pull/50) matched 35 Beagle puppies across four consecutive days at 0.94 within litters. Species, ages, time between recordings, measures and set-up differ, so it does not favour growth over day. (An earlier version of this note said that it does; withdrawn after the maintainer's comment.)
- The result is about which kitten calls. It is no classifier and says nothing about what a call means.

**One next test.** Kittens recorded on two days at each age: is the likeness across three weeks smaller than the likeness across two days?

### Not checked

Sound, body weight, the colour labels, the supplement of the article and the tables of the 2022 article.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Péter Márk Szenczi, [figshare 29386538](https://doi.org/10.6084/m9.figshare.29386538), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) in figshare's metadata feed (OAI-PMH) and in DataCite, both read on 24 December 2026; the `license` field of figshare's REST interface is empty. Changes: measures recombined into totals.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
