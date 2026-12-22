# Run: do food meows rise more than isolation meows within the same cat?

- Status: **proposed** (frozen plan; nothing scored)
- Species and scope: cats; CatMeows 1.0.2 only; pitch change within single meows, compared
  between the food and isolation situations of the same cat
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner's agent, data steward and analyst; checker not yet assigned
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit and PR recorded after push.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code
  (Opus 5.5) as owner's agent, data steward and analyst; checker pending.
- Output from each role and unresolved responsibility: this frozen plan.
- Independent replay or self-check; separate fresh-data replication if any: none yet.
- Links to contribution log, source-use row and proposed discovery impact: added with results.
