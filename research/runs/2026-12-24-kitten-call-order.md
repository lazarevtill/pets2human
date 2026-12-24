# Run: do a kitten's separation calls get longer as they add up in one recording?

**Short answer: yes, overall.** In 67 recordings of 43 kittens of 13 mothers (3,229 calls), later calls tended to be longer: tau +0.124 (95% interval 0.036 to 0.234, p = 0.0098).
Two exploratory patterns, neither of them established: the lengthening was seen in the recordings at six weeks (+0.31, 0.23 to 0.41) and not at three (+0.02, −0.13 to 0.18), and none was seen after the 20th call (−0.04, −0.13 to 0.06). They suggest where to look next; they are no proof of a cut-off or of a change with age.

- Status: **supported: calls get longer, interval inside T-8's margin**. Plan `f4afddc`, amended before scoring at `760c446`, scored once at `760c446`. Rebuilt by a second agent from the plan alone, same numbers ([independent check](#independent-check))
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

---

## Results

Scored once at `760c446`, exit 0. [Output](2026-12-24-kitten-call-order.json). Tau: share of pairs of calls with the later one higher minus the share with it lower. Units are the kittens of one mother ("litters").

| Later calls in one recording | Litters | Tau (95% interval) | p |
| --- | ---: | --- | ---: |
| **Length (primary)** | 13 | **+0.12 (+0.04 to +0.23)** | 0.0098 |
| Length at three weeks | 10 | +0.02 (−0.13 to +0.18) | 0.7363 |
| Length at six weeks | 12 | +0.31 (+0.23 to +0.41) | 0.0005 |
| Length, first 20 calls only | 13 | +0.25 (+0.18 to +0.34) | 0.0002 |
| Length at equal loudness | 13 | +0.08 (+0.00 to +0.18) | 0.0403 |
| Loudness | 13 | +0.27 (+0.20 to +0.34) | 0.0002 |
| Pitch | 13 | −0.16 (−0.25 to −0.07) | 0.0029 |
| Pitch range | 13 | +0.15 (+0.08 to +0.21) | 0.0020 |
| Jitter | 13 | +0.08 (−0.01 to +0.16) | 0.0703 |
| Tonality | 13 | −0.06 (−0.15 to +0.04) | 0.2861 |

- **By the frozen table: supported.** The forecast was about +0.15. The change from the first to the last call is about +20% in length, as description.
- **Longer, louder, lower and with a wider range:** the same directions as the laboratory's 2023 article.
- **Rival 1, only louder:** at equal loudness the change is smaller and its interval just leaves out zero.
- **Own course:** in 24 kittens with both ages, the change at three weeks says nothing about the change at six (correlation 0.00, p = 1.00). With 24 kittens only a very strong link could have been seen, see below.

### Independent check

A second agent rebuilt the test from the plan and T-8's rules before opening the code or the score. All numbers are the same except tonality (−0.062 instead of −0.064): T-8's code leaves out recordings with fewer than three values, which the plan did not say. Its further looks (about 100, exploratory, not corrected):

- **Firm:** without any one mother's kittens the number stays between 0.107 and 0.149, without any one kitten between 0.109 and 0.158; p stays below 0.05.
- **Suggestive: the change lies early in the recording.** Without the first 20 calls tau is −0.04 (−0.13 to 0.06). In the same recordings, calls 1 to 20 give 0.17 and calls 21 to 40 give 0.00 (p = 0.02 for the difference). It is not only the first three calls: without them six weeks still gives 0.27.
- **Suggestive: the two ages differ,** by 0.30 (0.07 to 0.51) in the nine mothers with both. This was not planned as a test of an age effect. The recordings left out do not cause it (0.24 with all 82, equal numbers as ties). Recordings are longer at three weeks (median 61 calls against 27), which may be part of it: over the first 10 calls the difference is 0.12 (−0.05 to 0.31).
- **Loudness does not explain the six-week change** (0.20 to 0.28 after every adjustment). At three weeks calls get louder but not longer, which speaks against an effect of the automatic labelling.
- **"Inside the margin" is fragile:** with every litter weighted the same, tau is 0.167 (0.053 to 0.282), across T-8's margin of 0.25.
- **Own course:** a true link would have to be about 0.8 to be found four times out of five; one of 0.5 is found one time in three.

### Rivals left

- **Settling in at the start of the recording,** for example getting louder and longer until a level is reached, instead of an effect of the number of calls.
- **Noisy calls were removed** by the authors, and most gaps in the numbers lie early. The time between calls is not known.
- The litter column does not exist in the table; kittens of one mother are taken as one litter.

### What this adds to T-8

| | Units | Tau of length against call number |
| --- | ---: | --- |
| Adult cats at home, [#8](https://github.com/lazarevtill/pets2human/pull/8) | 10 homes | −0.04 (−0.16 to 0.13) |
| Adult cats, [#51](https://github.com/lazarevtill/pets2human/pull/51) | 12 cats | +0.12 (−0.02 to 0.30) |
| Kittens at three weeks, here | 10 litters | +0.02 (−0.13 to 0.18) |
| **Kittens at six weeks, here** | 12 litters | **+0.31 (0.23 to 0.41)** |

- Overall, a call's length goes with its place in the series in these kittens. A clip from the start of a separation is not the same as one from later on. There are no time stamps, so place in the series and time since the start cannot be told apart.
- The comparison with adults is by eye. Situations, ages and ways of counting differ.
- The sample is not the one of the 2023 article (43 kittens of seven mothers there, 46 of 13 here), but some kittens may be in both. The direction was known; the size on T-8's scale is new here. The age pattern and the early pattern are new too, and exploratory. Both studies come from one laboratory.
- In the count of all tests ([#136](https://github.com/lazarevtill/pets2human/pull/136)) this result passes the usual correction and not the two stricter ones.

**One next test.** Kittens at six weeks with a time stamp for every call: does length follow the seconds since the start or the number of calls?

### Not checked

Sound, times, exact ages, and the full text of the 2023 article.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Péter Márk Szenczi, [figshare 29386538](https://doi.org/10.6084/m9.figshare.29386538), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) in figshare's metadata feed and in DataCite. Changes: measures recombined into totals.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
