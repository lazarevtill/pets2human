# Run: does a kitten's voice at three weeks still pick it out from its littermates at six weeks?

- Status: **plan frozen, not scored**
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
