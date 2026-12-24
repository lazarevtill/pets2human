# Run: do a kitten's separation calls get longer as they add up in one recording?

- Status: **plan frozen, not scored**
- Species and scope: 43 kittens of 13 mothers at about 20 and 41 days of age, 3,229 separation calls in recorded order. Table of measured calls, no audio
- Track: T-8 on kittens; T-8 asked this of adult cats ([#8](https://github.com/lazarevtill/pets2human/pull/8), [#51](https://github.com/lazarevtill/pets2human/pull/51)). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S428, Péter Márk Szenczi (2025), [Database for the manuscript: Location over voice](https://doi.org/10.6084/m9.figshare.29386538), figshare, file `LoV_database.xlsx` (MD5 `93681d09…`), for Szenczi, Faragó, Urrutia, Hudson and Bánszegi (2026), [Animal Behaviour 238:123640](https://doi.org/10.1016/j.anbehav.2026.123640). [#133](https://github.com/lazarevtill/pets2human/pull/133) uses the same table for another question and adds the ledger row
- Permission: the data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) in the DOI registry (DataCite); figshare's own interface leaves the field blank. The article is CC BY-NC-ND and is only cited. Changes: measures recombined into totals. The table holds mothers' names; they are not published
- The recordings are finished work of the authors, two minutes per kitten and age. No animal was recorded or tested for this run

## Question

T-8 asks whether a single clip is enough, or whether a call must be read with its place in the series. In adult cats the answer is open: tau −0.04 (−0.16 to 0.13) in ten homes and +0.12 (−0.02 to 0.30) in twelve other cats.

Kittens that are alone for a short time are the strongest known case. [Szenczi and coauthors (2023)](https://doi.org/10.1016/j.beproc.2023.104955) reported longer, louder and lower calls during separation. That is the same laboratory, and some kittens may be the same. **So the direction is not new here.** New are the size on T-8's scale, litters instead of kittens as units, and whether a kitten repeats its own course three weeks later.

**Hypothesis:** later calls are longer.
**Rivals:** (1) calls only get louder, and a louder call is measured as longer; (2) only some litters do it; (3) numbers do not follow time.

## Seen before this plan

- The abstract of the 2023 article and T-8's results. Counts of calls per recording, and the pattern of call numbers.
- 15 of the 82 recordings have repeated numbers. They are two recordings put together, and their order cannot be restored. They are left out here.
- With the order of calls shuffled, the primary number varies by 0.013. Differences between litters will add to that. **No measure was related to call order.**

## Frozen comparison

- **67 recordings** with numbers that never repeat, 33 at three weeks and 34 at six.
- **Per recording,** as in T-8: Kendall's tau between call number and call length, that is the share of pairs with the later call longer minus the share with it shorter.
- **Per litter:** mean over its recordings, weighted by calls − 1. **Primary number:** mean over 13 litters, weighted by the square root of that weight. Exact sign-flip test over litters and the interval that belongs to it. The code is imported from T-8.
- T-8's margin of ±0.25 stands for a change of about 25% there.

| 95% interval | Verdict |
| --- | --- |
| Above 0 (or below 0) | Supported: calls get longer (shorter). The text says whether the interval lies inside, across or beyond ±0.25 |
| Includes 0, inside ±0.25 | No shared change as large as T-8's margin |
| Otherwise | Inconclusive |

Forecast: longer, tau about +0.15, inside or across the margin.

## Secondary, reported whatever the primary says

1. Each age alone.
2. **Rival 1:** length with its straight-line share of loudness taken away inside each recording.
3. Only the first 20 calls of each recording. All 82 recordings, with equal numbers counted as neither (dropped before scoring, see the amendment).
4. The same number for pitch, pitch range, loudness, tonality and jitter. Five looks, not corrected.
5. **Own course:** in kittens with both ages (24), does the change at three weeks go with the change at six, after taking off the litter's mean? p from dealing the later recordings out again inside litters.
6. Change in percent from the first to the last call, as description.

These cannot change the verdict.

## Known limits

- The call number is the order of calls that were kept. Noisy calls were removed; time between calls is unknown. **Rival 3** stays open: the article does not describe the numbers.
- "Longer" is about the sound. It does not say that a kitten is more upset.
- One laboratory, one situation. Nothing follows for adult cats at home; the comparison with T-8 is by eye, not by test.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `f4afddc`)

Nothing had been scored. The primary number and the verdict rule stay as they are.

- **Dropped:** the check with all 82 recordings. The imported code compares positions in the list, not call numbers, so equal numbers would not have counted as neither. Their order cannot be known anyway.
- **Missing values:** for "length at equal loudness" a call now counts only if it has both a length above zero and a loudness. Before, the two lists were filtered one by one and could have slipped against each other. A test covers missing and zero lengths.
- **Own course** says "undefined" if no kitten has a littermate or littermates do not differ, instead of printing a p-value.
- **Licence:** figshare's own metadata feed (OAI-PMH, record 29386538, read on 24 December 2026) gives `CC BY 4.0`, and so does DataCite. Only the `license` field of figshare's REST interface is empty. #133 adds the ledger row with this.

## Command

`TABLE.xlsx` is the figshare file; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_kitten_call_order
python -m experiments.kitten_call_order inspect TABLE.xlsx
python -m experiments.kitten_call_order score TABLE.xlsx
```
