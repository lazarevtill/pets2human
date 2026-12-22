# Run: do food meows rise more than isolation meows within the same cat?

- Status: **inconclusive** under the frozen rule (plan frozen in `535d95b`, scored once at
  `54f8fb3`; [results](#results-2026-12-22))
- Species and scope: cats; CatMeows 1.0.2 only; pitch change within single meows, compared
  between the food and isolation situations of the same cat
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner's agent, data steward and analyst; checker not yet assigned (at the
  plan commit; the later check is in [Handoffs](#handoffs-and-track-record))
- Date: 2026-12-22. Runtime: Python 3.13, [NumPy and SciPy](../../experiments/cat_identity_one_household_requirements.txt)
- Command (after the code commit): `python -m experiments.c01_f0_slope WAV_DIR`

## Question

Within the same cat, does F0 rise more from the start to the end of a meow when the cat waits
for food than when it is alone in an unfamiliar room?

This is a test of a published contour pattern on other cats, not a test of meaning. A situation
label says where and when a cat was recorded; it is not what the cat intends.

## Claim under test and forecast

[Schötz, van de Weijer and Eklund 2024](https://doi.org/10.1016/j.applanim.2023.106146) (S04,
[open full text, CC BY 4.0](https://diva-portal.org/smash/get/diva2:1824144/FULLTEXT02.pdf);
969 meows, 50 adult cats, Praat F0 at 100 time points, semitones within each call) report that
"meows produced by cats in a cat carrier displayed a falling pattern", that food meows have
"a short fall followed by a long rise and another short fall", and that the "average slope of
meows produced in cat carrier and play contexts was negative, while that of meows produced in the
other contexts was positive". Carrier meows were also longer than food meows (Table 2: 820 ms
against 641 ms, adjusted p < 0.001 in Table 3).

S04 gives the slopes only as plotted points, not as numbers in the text or tables. Read by eye
from its Fig. 4, the mean predicted slope is about +0.6 semitones for food and about −2.3 for
cat carrier. Read from its Fig. 3 and converted to this run's measure (median of the last third
minus median of the first third), food is about +0.1 semitones and carrier about −1.8. These
readings are approximate and are a forecast only: about **+1.9 semitones (+0.16 octave)** for food
minus isolation, if CatMeows isolation behaves like S04's carrier.

**Smallest effect of interest (SESOI): 1 semitone = 1/12 octave = 0.0833 in log2 units.** S04
gives no usable number in text, so the editor's fallback applies. It is about half the forecast.

S03 isolation is not S04's carrier context. In CatMeows the owner carried the cat to an unfamiliar
room and left it alone there for at most 5 minutes; in S04 the cat was in a carrier with the owner
nearby. Both are presumed unpleasant, which is the link S04 itself proposes. A negative result can
therefore also mean the two situations differ, not that S04 is wrong.

## Data and terms

- CatMeows 1.0.2, Ludovico, Presti, Cannas, Battini and Mattiello,
  [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip` (MD5
  `b5fa911bcd6514e39dfef6876f747df4`). The runner refuses any input other than the pinned 440
  WAVs (`c01_handle_control.admit`, SHA-256 over names and contents).
- Terms: the Zenodo record states [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)
  and "open access for scientific research and non-commercial purposes". This is non-commercial
  research with credit. Only aggregate numbers are published: no audio, file name, cat, owner or
  session code, F0 track or per-clip value.
- S04 is cited only. No data, audio or figure from S04 is reused or republished.

## Eligibility, frozen before any F0 is computed

1. Admission: the 439 clips C01 kept (one mis-coded duplicate dropped), 21 cats, 11 homes.
2. Cats with at least one food (F) and one isolation (I) clip. File names give **12 cats in 8
   homes** (one home has 5 of them, the others 1 each), with 69 F and 182 I clips.
3. Core and handles as in C01 (`c01_handle_control.read`): the core is the clip without its
   documented 0.5 s handles at each end; the handle audio is the outer 0.4 s at each end, leaving
   0.1 s between. (The editor's brief says "clip minus 0.4 s handles"; this run uses C01's
   definitions so that the helpers are reused unchanged.)
4. A clip is kept only if **both**:
   - its core peaks at least **20 dB** above its handles (`c01_handle_control.peak_db`: loudest
     25 ms frame power), and
   - at least **50%** of its core frames are voiced under the
     `cat_identity_one_household.pitch` tracker: Boersma (1993) autocorrelation, 50 ms Hann
     frames every 10 ms, F0 search 100 to 1333 Hz, a frame voiced when its normalized
     autocorrelation peak is at least 0.6 and its energy is within 25 dB of the loudest core frame.
5. F0 change needs voiced frames at both ends: a kept clip with fewer than **3** voiced frames in
   its first or last third (frames assigned by their centre) is left out of the F0 measures and
   counted. It still counts for duration.
6. A cat stays only with at least one remaining F and one remaining I clip; a home stays if any of
   its cats stays. Counts at every step are reported.

## Measures

- **F0 change of a clip** = median log2 F0 over voiced frames in the last third of the core minus
  the median over voiced frames in the first third. Units: octaves (×12 for semitones).
- **Per cat**: mean F0 change over its F clips minus the mean over its I clips.
- **Per home**: mean over its eligible cats. **Primary statistic**: unweighted mean over homes.

## Primary test and uncertainty

- Exact one-sided sign-flip test over all 2^H sign patterns of the H home values (256 for 8
  homes): p = share of patterns whose mean is at least the observed mean. With 5 or fewer homes the
  smallest possible p is 1/32 or more, so fewer than 5 homes cannot meet p ≤ 0.05 by design.
- 95% interval: percentile home bootstrap, 10,000 draws of H homes with replacement, seed
  **20261221** (`numpy.random.default_rng`).

## Decision rule and falsifier

Applied in this order:

1. **Contradicted** if the interval's upper bound is below the SESOI (1/12 octave). This covers an
   interval at or below 0 (no rise or the reverse) and an interval that excludes every effect of
   1 semitone or more. If the interval is also above 0, the record says the direction holds but
   the size S04 implies does not.
2. **Supported within scope** if p ≤ 0.05 and the interval's lower bound is above 0, unless the
   noise control below vetoes it.
3. **Inconclusive** otherwise.

**Noise control (veto).** Pseudo-isolation clips are made from food cores: each eligible F clip of
a cat (in private name order) takes as donor that cat's eligible I clip at the same position
modulo the number of I clips. The donor's handle audio (both outer 0.4 s pieces, joined and
repeated to the core's length) is added to the F core, scaled so that its mean power relative to
the F core equals the donor's handle-to-core mean power ratio. The pseudo clips go through the
same voicing and thirds rules. Control statistic: per cat, mean F0 change of its F clips minus that
of its pseudo-isolation clips, then per home and over homes, with the same sign-flip p and
bootstrap. Isolation background alone predicts a positive control. If the control's interval lies
above 0 with p ≤ 0.05, a "supported" primary is downgraded to inconclusive. The control is
reported whatever the verdict.

## Also reported (frozen; none changes the verdict)

1. **Duration, I minus F**: natural log of core duration, on the clips kept in step 4, aggregated
   per cat, per home and over homes as above; one-sided sign-flip p (isolation longer) and
   bootstrap interval. S04 forecasts positive (carrier about 0.25 longer in log units).
2. **F0 change, B minus I**: brushing against isolation, same rules, on cats with both; one-sided
   p (brushing rises more) and interval. S04 has no brushing context; descriptive only.
3. **Voicing per situation**: for each of B, F and I among the eligible cats, clips admitted,
   clips passing the 20 dB rule, clips passing the voicing rule, clips with usable thirds, and the
   mean voiced-frame fraction.
4. Mean F0 change per situation, pooled over clips (description only) and as home means.
5. The primary statistic with each home left out in turn (range).

## Rival explanations

| Explanation | Primary F − I | Noise control | Duration I − F |
| --- | --- | --- | --- |
| S04's contour difference holds for CatMeows isolation | positive, about 1.9 semitones | near 0 | positive |
| Unfamiliar-room noise fools the tracker at quiet call ends | positive | positive | any |
| Room echo smears the call ends (not covered by the control) | any | near 0 | any |
| Isolation here is not like S04's carrier | near 0 or negative | near 0 | any |
| Clip cutting differs by situation (who cut them is undocumented) | any | near 0 | any |
| Tracker octave errors | noisy, either sign | either | none |

The control adds measured background but not reverberation, distance or the cat's posture.

## Seed, budget and stop rule

- Seed 20261221 for the bootstrap; the sign-flip test is exact.
- One scoring run on at most 2 processes, a few minutes. If the run fails before writing output, a
  bug may be fixed and the run repeated; thresholds, rules and the SESOI are not changed. Any
  analysis chosen after seeing results is labelled exploratory.

## Data already inspected before freezing

- File-name counts only: situation, cat and home per clip (the eligibility counts above, and 14
  cats in 8 homes with both B and I).
- Published results from earlier runs on the same clips: C01 (#1) class scores and that 406 of
  439 clips pass the 20 dB rule over all situations; T-9 (#9) pooled median F0 of 552 Hz for ten
  cats of one home and an identity test using F0 change (not by situation); T-8 (#8) pooled median
  duration 0.81 s and within-session duration trends.
- S04's text, tables and figures.
- **No F0, voicing fraction, level or duration has been computed by situation for this run.**

## What this decides for the translator

- **If supported:** the direction of pitch change is a candidate cue that separates waiting for
  food from being alone, within a cat, across homes. A model may use it; it still names a
  situation, not a request.
- **If contradicted:** S04's contour difference of 1 semitone or more does not carry over to
  CatMeows isolation, so a translator should not assume rising means food and falling means
  distress for these situations.
- **If inconclusive:** neither choice is justified by this run.

## Known limits (before scoring)

- 8 homes, one holding 5 of the 12 cats; the home is the unit, so power is low.
- Situation and place are tied: isolation was recorded elsewhere, so room effects remain.
- 8 kHz audio stored after A-law coding; the tracker is checked here only on synthetic tones.
- These recordings were used in C01, T-8 and T-9. This is a new question on spent clips.

## Results (2026-12-22)

Scored once from a clean export of `54f8fb3` (4 s on one process). [Aggregate output](2026-12-22-c01-food-isolation-f0-slope.json),
regenerated at `ef2e9ba` with the one descriptive field the harness had left out (see deviations).

**Verdict under the frozen rule: inconclusive.** Within cats, food meows did not rise more than
isolation meows: the home mean is −0.05 semitones. But the 95% home interval runs from −1.97 to
+1.96 semitones. It contains the 1-semitone SESOI and reaches S04's figure-read forecast of
+1.9, so neither "supported" nor "contradicted" applies.

| Primary, food minus isolation | Value |
| --- | --- |
| Cats / homes entering | 11 of 12 / 7 of 8 (one single-cat home kept no usable food clip) |
| Mean over homes, F0 change F − I | −0.0039 octave = **−0.05 semitones** |
| 95% home bootstrap (10,000 draws, seed 20261221) | −0.164 to +0.163 octave = **−1.97 to +1.96 semitones** |
| Exact one-sided sign-flip p (128 patterns) | **0.52** |
| Home values, semitones, sorted | −3.64, −3.47, −0.80, −0.73, +2.05, +2.81, +3.46 |
| Leaving out one home at a time | −0.63 to +0.55 semitones |

Rule check: the upper bound (+0.163 octave) is above the SESOI (0.083), so it is not contradicted;
p > 0.05 and the lower bound is below 0, so it is not supported. Homes disagree in sign (four below
zero, three above). The outer homes lie about 3 semitones either side of zero, more than the effect
S04 implies; two homes are within 1 semitone of zero.

**Noise control.** 49 pseudo-isolation clips (food cores plus the cat's isolation background at
the isolation handle-to-core power ratio): F minus pseudo-I = +0.004 semitones (−0.01 to +0.02),
p = 0.375, 7 homes; no home moved by more than 0.05 semitones. Additive isolation background at its
measured level does not move this measure, so it cannot explain a difference here. Isolation
handles were quiet, which makes this a weak test of background: it does not cover echo, distance or
the microphone.

**Frozen secondary measures (no verdict, no correction for two tests)**

| Measure | Cats / homes | Mean over homes | 95% interval | One-sided p |
| --- | --- | --- | --- | --- |
| Log core duration, I − F | 11 / 7 | +0.276 (isolation 32% longer) | +0.053 to +0.499 (5% to 65%) | 0.039 |
| F0 change, B − I | 14 / 8 | −0.19 semitones | −2.58 to +2.04 semitones | 0.55 |

The duration difference has the direction and size S04 reports for carrier against food
(+0.25 in log units, Table 2), in 6 of 7 homes; leaving out one home gives +0.20 to +0.36. Here
duration is the length of the core that the dataset authors cut, not a measured call length.

**Voicing and F0 change per situation** (the 12 cats with food and isolation clips; semitones)

| Situation | Clips | ≥ 20 dB over handles | and ≥ 50% voiced | Usable F0 change | Mean voiced fraction | Clip mean | Clip median | Mean over homes (homes) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brushing | 86 | 76 | 60 | 58 | 0.72 | −0.63 | −0.36 | +0.46 (7) |
| Food | 69 | 57 | 49 | 42 | 0.76 | +0.79 | +0.45 | −0.32 (7) |
| Isolation | 182 | 178 | 178 | 178 | 0.86 | −0.56 | −1.48 | +0.35 (8) |

Pooled over clips, isolation meows fall by a median of 1.5 semitones and food meows rise slightly,
which looks like S04. With each home counted once, the pattern disappears. Counting clips gives most
weight to the cats with many isolation clips. A clip-pooled analysis would have suggested a
replication that the within-cat comparison does not support. This is description, not a test.

The filters removed 39% of food clips (27 of 69) but 2% of isolation clips (4 of 182).

### Deviations and self-check

- Also-reported item 4 ("as home means") was missing from the harness at `54f8fb3`. It was added
  after the scoring run in `ef2e9ba`. A rerun from a clean export changed only those six added
  fields; every other number is identical.
- Fixed in code before scoring, not stated in the plan: the bootstrap resamples home values in
  ascending order, so the interval can be replayed from the JSON. Noise and core power are taken
  after removing each piece's mean.
- The T-9 tracker now exposes per-frame values through `track()`. `pitch()` gave identical output
  on three synthetic signals before and after, and the T-9 tests pass.
- **Self-check, not independent:** a separate enumeration of sign patterns and bootstrap from the
  published home values reproduces every p and interval (one bound differs by 0.00001 from
  rounding). Before the check below, no other agent had replayed the run.
- **Check by a second agent, not blind (2026-12-22):** a second Claude agent (Opus 5.5) read the PR
  and reran the reproduce command at `18a15b7` on the local CatMeows 1.0.2 copy; the output was
  byte-identical to the committed JSON. See [Handoffs](#handoffs-and-track-record).

### Limits

- Seven homes, with a spread of about 2.9 semitones (SD) between home values. The test cannot tell a
  1–2 semitone effect from none in either direction.
- S03 isolation (alone in an unfamiliar room) is not S04's carrier context (in a carrier with the
  owner nearby). A real carrier effect would not have to appear here.
- This run's measure is a thirds difference, not S04's regression slope over 100 manually
  corrected points. The tracker is validated only on synthetic tones. The audio is 8 kHz after
  A-law coding, and octave jumps are not corrected.
- Food clips failed the level and voicing filters far more often than isolation clips. The kept
  food clips may be a louder, cleaner subset.
- Situation and place stay tied. The control adds measured background only.
- These recordings were already used in C01, T-8 and T-9. This is a new question on spent clips,
  not fresh data.

### What this decides for the translator

Nothing yet. This run does not justify reading a rising contour as "food" or a falling one as
"alone" for these situations. It does not rule out that reading at S04's size either. The duration
difference is the stronger lead, but it is a secondary result and could come from where clips were cut.

**One next discriminating test.** Run this frozen harness, unchanged, on new homes that each have
food and alone recordings. At the observed spread between homes, about 33 homes would be needed for
an interval of ±1 semitone around zero (exploratory projection: 1.96 × 0.242 / √H < 1/12). That
assumes no true effect and the same spread. [T-18](2026-12-21-cat-source-audit.md) found no public
source of this kind. Meowsic access from the Lund group would be the candidate.

## Reproduce

Download `dataset.zip` from [Zenodo](https://doi.org/10.5281/zenodo.4008297) under its terms. Check
MD5 `b5fa911bcd6514e39dfef6876f747df4` and extract it outside the repository. From the repository
root at `ef2e9ba` or later:

```sh
pip install -r experiments/c01_requirements.txt
python -m unittest tests.test_c01_f0_slope tests.test_cat_identity_one_household
python -m experiments.c01_f0_slope WAV_DIR > out.json
diff out.json research/runs/2026-12-22-c01-food-isolation-f0-slope.json
```

The runner refuses any input but the 440 pinned clips. It uses one process and about 4 s, with no
model, no random tuning and nothing written to disk.

## Sources and permission

- **S03 CatMeows 1.0.2**, Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and
  Silvana Mattiello, [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297); cite
  [Ludovico et al. 2021](https://doi.org/10.1007/978-3-030-67835-7_20). The Zenodo record specifies
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and "scientific research and
  non-commercial purposes". The dataset paper says CC BY 4.0, and this run follows the stricter
  record. Subset: of the 439 admitted clips, 371 clips from the 16 cats (9 homes) with food and
  isolation or brushing and isolation were read locally. Actions: each clip was cut into core and
  handles, F0 was tracked, and the handle background was mixed into food cores in memory. Only the
  aggregate output was saved, privately and then here. Published: aggregate counts, means and intervals, and home-level values without
  labels. Not published: audio, file names, cat, owner or session codes, F0 tracks or per-clip
  values. Non-commercial research with credit is within the stated terms.
- **S04**, Susanne Schötz, Joost van de Weijer and Robert Eklund (2024),
  [10.1016/j.applanim.2023.106146](https://doi.org/10.1016/j.applanim.2023.106146), open access under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([DiVA full text](https://diva-portal.org/smash/get/diva2:1824144/FULLTEXT02.pdf)).
  The text and tables were read in full and figures 3–4 were viewed. Short quotations and table
  values are cited. Figure values are approximate readings by eye. The PDF was kept outside Git for
  reading only. No data, figure or recording from S04 is reused.
- Gaps: none known for this use. Publishing clips, features or models would be a separate decision.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1). Plan `535d95b`, harness `54f8fb3`
  (scored), descriptive field `ef2e9ba`; [PR #31](https://github.com/lazarevtill/pets2human/pull/31).
- Track owner / data steward / analyst / checker: @lazarevtill is accountable. Claude Code
  (Opus 5.5) acted as owner's agent, data steward and analyst, so one agent held three roles.
  Checker: a second Claude agent (Opus 5.5) checked head `18a15b7` on 2026-12-22. It was not blind
  (it read the PR) and passed the PR with minor issues.
- Output from each role and unresolved responsibility: the steward checked terms, counts and
  privacy (no identifiers in the JSON). The analyst produced the harness, tests, one scoring run
  and this record. The checker reran the reproduce command at `18a15b7` (byte-identical JSON),
  reran the scored commit `54f8fb3` from a clean export (only the six fields added at `ef2e9ba`
  differ), compared `pitch()` before and after the T-9 refactor on all 440 clips (maximum
  difference 0), recomputed every sign-flip p and the 33-home projection from the home values,
  matched every number in the record, PR, LOG, SOURCES and DISCOVERY_REVIEWS to the JSON, recounted
  the eligible cats and homes privately, confirmed no file-name codes in the diff, and confirmed the
  plan commit came first and its text is unchanged. Fixed in the cleanup after the check: the
  overstated sentence on how far homes spread, and relative links in the PR body. Unresolved: a
  blind replay from the plan alone, and new homes.
- Independent replay or self-check; separate fresh-data replication if any: a self-check of the
  statistics from the published home values, then the non-blind replay by the second agent above.
  No blind replay and no new cats.
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG.md](../../LOG.md), [SOURCES.md use log](../../SOURCES.md#use-log),
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). No discovery changed.
