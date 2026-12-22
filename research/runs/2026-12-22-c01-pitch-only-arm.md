# Run: C01 · does a pitch-only meow arm beat the background on unseen households?

- Status: **inconclusive** (plan frozen in `f0a01e4`, harness committed in `1e55899`, scored once)
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for
  food, isolation in an unfamiliar place). These are situation labels, not meanings or intent.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; a second Claude agent (Opus 5.5) checked the head
  on 2026-12-22, not blind (see Handoffs)
- Repository commit, runtime version, date, command: plan written on `49cad9a` (main), 2026-12-22,
  Python 3.13 with [C01's pinned packages](../../experiments/c01_requirements.txt). Command, once
  the harness exists: `python -m experiments.c01_pitch_arm WAV_DIR`
- Dataset source, pinned version and permitted use: S03 CatMeows 1.0.2,
  [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip`. The Zenodo
  record states CC BY-NC 4.0 for scientific research and non-commercial purposes; this run is
  non-commercial research and follows the stricter record, as C01 did.
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello
  ([S03](../../SOURCES.md#s03-catmeows)); terms [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
  Changes: clips are cut, reduced to pitch and duration numbers and then to aggregate scores.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  the 439 clips C01 admitted (440 minus one mis-coded duplicate), checked by C01's digest of all
  file names and contents. Local, non-commercial model fitting. Published: code, counts, scores
  and intervals only. Not published: audio, file names, cat, owner or session codes, features,
  per-clip predictions or fitted models. No new recordings, interventions or playback.
- Documented basis for each step and any unresolved gap: the S03 archive license covers this
  non-commercial analysis with credit; the same use was recorded for PRs #1, #9 and #24. No gap.
- Labels and meaning: the situation in the file name (B brushing, F waiting for food, I isolation),
  as recorded by the dataset authors. Household = majority owner code of each cat (C01 rule).

## Plan, frozen before any pitch was computed on real audio

**Question.** On households the model has never heard, does an arm made only of the meow's
pitch contour and length predict the recorded situation better than (a) the label prior and
(b) the 0.4 s non-vocal handles of the same clips?

**Why this is a new test.** C01 ([PR #1](https://github.com/lazarevtill/pets2human/pull/1)) used
cepstral summaries for the meow. Those describe the spectrum, which room, distance and recorder
also shape, so its vocal arm partly measures background. Pitch is a property of the voice that
a room cannot easily fake, and T-9 ([PR #9](https://github.com/lazarevtill/pets2human/pull/9))
found that pitch and duration alone already recognize cats across sessions in one home. This run
asks whether that same narrow description carries situation to unseen homes.

**Claim under test.** Pitch and duration of the meow carry situation information that transfers
to unseen households, beyond what the background of the same clips carries.

**Competing explanations and predictions**

| Explanation | Pitch arm | Pitch minus handles |
| --- | --- | --- |
| Pitch contour and length of the meow carry situation | above the prior | above 0 |
| Room, handling or recorder sound explains C01's scores, and pitch is free of it | near the prior | near or below 0 |
| Cut length, chosen by the dataset authors, carries the signal | above the prior; the no-duration set falls to the prior; duration alone holds up | any |
| Cat identity: pitch is individual (T-9), and homes differ in situation mix | near the prior, rises when each cat's mean is removed | any |

**Eligibility.** Exactly C01's: all 440 clips minus the one clip whose owner code differs from every
other clip of the same cat (a verified duplicate). Expected and verified on 2026-12-22 by the runner's
input check (counts only): 439 clips, 21 cats, **11 households**; 127 brushing, 92 food, 220 isolation.
No clip is excluded for pitch, level or voicing.

**Segments.** C01's cut. Core: from 0.5 s after the start to 0.5 s before the end (the documented
handles are 0.5 s). Handles: the outer 0.4 s at each end; the 0.1 s next to the core is unused. The
editor's note said "clip minus 0.4 s handles"; this run keeps C01's segments so that the handles arm
and the duration feature are C01's. Every core is at least 684 samples (checked from lengths only),
longer than one 400-sample pitch frame.

**Pitch arm (primary, 5 columns).** The F0 tracker is T-9's `pitch()` code, split into a per-frame
`track()` with unchanged `pitch()` output (the same refactor as open
[PR #31](https://github.com/lazarevtill/pets2human/pull/31)): mean removed; 50 ms Hann frames every
10 ms; normalized autocorrelation (Boersma 1993); periods of 6 to 80 samples, so 100–1333 Hz; the
shortest period within 90% of the best peak. A frame is **voiced** if its autocorrelation peak is at
least 0.6 and its energy is within 25 dB of the loudest frame of the same core. Over the voiced frames,
in time order:

1. median log2 F0;
2. interquartile range of log2 F0 (75th minus 25th percentile, numpy's default linear interpolation);
   T-9's `pitch()` uses the 10–90% spread instead, and this plan follows the editor's IQR;
3. F0 change: mean log2 F0 of the last third of voiced frames minus that of the first third,
   a third being `max(n // 3, 1)` frames, as in `pitch()`;
4. log of core duration in seconds (C01's duration feature);
5. an unvoiced flag: 1 if the core has fewer than 3 voiced frames, else 0.

For a flagged clip, features 1–3 are missing. Each missing value is replaced, fold by fold, by the
median of that feature over the voiced clips of the training households. To keep C01's folds,
scaling and classifier in one place, this is a single line added to C01's `held_out`; it does nothing
when no value is missing, so C01's own results are unchanged.

**Handles arm.** C01's handles features (26 cepstral summaries of the outer 0.4 s), recomputed with
C01's code. The runner refuses to report unless the recomputed handles score and interval equal C01's
published 0.3942 (0.3159 to 0.5079), and the prior reference equals 0.3247.

**Split and classifier.** C01's exactly: leave one household out, 11 folds; features standardized on
the training households; multinomial logistic regression, L2, C = 1, class weights n / (3 × class
count). Nothing is tuned, so there is no validation set. Each clip is scored once per arm.

**Baselines.** C01's `priors()`: most frequent training label and prior-proportional guessing (mean
of 2,000 draws), both from training households; the reference is the larger, expected 0.325.

**Primary metric and uncertainty.** Pooled macro-F1 of the pitch arm over all held-out clips, and the
paired difference Δ = pitch − handles. 95% percentile intervals from 10,000 bootstrap resamples of
the 11 households with predictions fixed, both arms on the same draws (C01's `compare()`), seed
20261221.

**Decision rule and falsifier** (C01's `verdict()`)

- *Supported within scope:* the pitch interval lies above the prior reference **and** the Δ interval
  lies above 0.
- *Contradicted (falsifier):* the Δ interval's upper bound is below 0, **or** the pitch interval's
  upper bound is below the prior reference.
- *Inconclusive:* anything else. That is not evidence for a vocal signal (protocol H1).

**Forecast, before scoring.** Inconclusive is the most likely outcome: C01's spectral arm was
inconclusive on the same 11 homes, and [PR #24](https://github.com/lazarevtill/pets2human/pull/24)
estimates that about 57 homes are needed to see a 10-point advantage.

**Also reported, whatever they show; they cannot change the verdict**

1. Block permutation, C01's `shuffled_blocks`: 1,000 shuffles of labels between whole
   cat–situation–session blocks inside each household, refitted; p for the pitch arm. Seeds from
   `SeedSequence(20261221).spawn(1000)`, as in C01. The handles' p is C01's published 0.163.
2. Each cat's mean removed from both arms, as in [Amendment 1 of PR #24](2026-12-21-c01-homes-needed.md):
   columns 1–3 use the mean over that cat's voiced clips, so missing values stay missing and are
   filled per fold as above; duration, flag and handles use the plain mean over the cat's clips. The
   handles score must equal the published 0.4067.
3. Voicing by situation: clips with fewer than 3 voiced frames, and the mean share of voiced frames
   per clip, for brushing, food and isolation.
4. Pitch without duration (columns 1–3 and 5) against the handles.
5. Duration alone (column 4) against the handles.
6. Accuracy, per-class F1, confusion and per-household correct counts for each arm, as in C01.

**Seed, budget and stop.** Seed 20261221 everywhere. One scoring run with at most 2 processes and
about 15 minutes. If the run stops on a software error before writing output, only that error is
fixed, the fix is recorded, and the run is repeated; features, thresholds and the classifier stay as
frozen. No retuning after any score is seen. Stop after the checks above.

**Data already inspected before freezing**

- File-name counts (situations, cats, homes) and clip lengths, to check eligibility and that every
  core is long enough for one pitch frame. No pitch, voicing or feature was computed on real clips.
- Published results on the same clips: C01's scores (spectral meow 0.376, handles 0.394, Δ −0.018,
  −0.192 to 0.110; meow without duration 0.416; block-permutation p 0.15 and 0.16; per-household counts
  and confusion); with each cat's mean removed 0.455 and 0.407 (#24); the composition null of open
  [PR #28](https://github.com/lazarevtill/pets2human/pull/28) (background also beats shuffles within
  cats); T-9's pitch-and-duration identity score in one home (0.854); and open
  [PR #31](https://github.com/lazarevtill/pets2human/pull/31): food minus isolation F0 change within cats
  −0.05 semitones (−1.97 to +1.96), isolation cores 32% longer than food cores, and pooled isolation
  meows falling by a median 1.5 semitones. The last two make the duration and F0-change columns
  plausible carriers, so this test is not blind to their direction.

**Known limits before scoring.** Eleven households, one with 43% of clips. Situation and place are
tied in this dataset. The tracker has been checked only on synthetic tones; octave errors are not
corrected. These clips have been used by several earlier tests, so this is a reanalysis, not fresh data.

## Results

Scored once on 2026-12-22 from a clean checkout of `1e55899`: 2 worker processes, 20 s wall time.
[Aggregate output](2026-12-22-c01-pitch-only-arm.json), SHA-256
`79950e1a64ebd4b90b380350aa8a389985b88d79451ef339a6e347560d3c0cc7`. The input check passed, and the
recomputed handles score, interval, prior and per-cat-mean handles score equal C01's published values.
No deviation from the plan.

**Verdict under the frozen rule: inconclusive.** The pitch arm's interval contains the label prior,
and the pitch-minus-handles interval contains 0. Neither falsifier is met: the Δ upper bound (0.030)
is above 0 and the pitch upper bound (0.399) is above the prior (0.325). This is not evidence that
pitch carries situation to unseen homes, and not evidence that it carries none.

| Held-out households, 439 clips | Macro-F1 | 95% interval | Accuracy | F1 brushing / food / isolation |
| --- | --- | --- | --- | --- |
| Most frequent label | 0.223 | – | 0.501 | 0 / 0 / 0.668 |
| Guessing by label prior (reference) | 0.325 | – | – | – |
| **Pitch arm: F0 median, IQR, change, duration, flag (primary)** | **0.352** | **0.267 to 0.399** | 0.405 | 0.081 / 0.443 / 0.532 |
| Handles only (C01, reproduced) | 0.394 | 0.316 to 0.508 | 0.415 | 0.468 / 0.241 / 0.474 |
| **Pitch minus handles** | **−0.042** | **−0.176 to 0.030** | | |

- Pitch confusion, actual rows and predicted columns in the order brushing, food, isolation:
  `[[8,49,70],[8,54,30],[55,49,116]]`. Support 127 / 92 / 220. The pitch arm almost never gets
  brushing right (8 of 127) and calls 55 isolation clips brushing.
- The pitch arm got more clips right than the handles in 4 of 11 households (H01 69 against 58,
  H06 13 against 6, H08 17 against 14, H09 7 against 5) and fewer in the other 7.

**Also reported (planned; none can change the verdict)**

| Check | Pitch side | 95% interval | Handles | Δ (95% interval) |
| --- | --- | --- | --- | --- |
| 1. Block permutation, 1,000 shuffles | p = 0.248 (null mean 0.315) | | C01: p = 0.163 | |
| 2. Each cat's mean removed | 0.350 | 0.317 to 0.415 | 0.407 | −0.056 (−0.124 to 0.037) |
| 4. Pitch without duration | 0.313 | 0.192 to 0.368 | 0.394 | −0.082 (−0.296 to 0.039) |
| 5. Duration alone | 0.414 | 0.342 to 0.534 | 0.394 | 0.020 (−0.045 to 0.077) |

3. Voicing by situation: 1 of 439 cores had fewer than 3 voiced frames (a brushing clip), so
   imputation touched one clip. Mean share of voiced frames per core: brushing 0.72, food 0.79,
   isolation 0.85.

Reading of the checks (exploratory, made after seeing the scores):

- **The pitch values add nothing measurable here.** Without duration the arm's point estimate is
  0.313, below the 0.325 prior, but its interval (0.192 to 0.368) contains the prior. Duration alone
  scores 0.414, more than the full arm (0.352): adding the three F0 columns to duration lowers the
  point estimate; no interval was computed for that difference. Whatever the primary arm carries
  appears to come from core length.
- **Duration alone is the only pitch-side arm whose interval lies above the prior** (0.342 to 0.534),
  but it does not beat the background either (Δ −0.045 to 0.077). The background with each cat's mean
  removed also clears the prior (0.407, 0.335 to 0.503), which fits the reading that the length signal
  belongs to the cut or the background rather than the call. Core length is the dataset authors' cut
  minus 1 s, not a measured call length; [PR #31](https://github.com/lazarevtill/pets2human/pull/31)
  found isolation cores 32% longer than food cores. This one interval is one of five checks and
  carries no correction for multiple comparisons.
- **Removing each cat's mean does not help pitch** (0.350 against 0.352), unlike the spectral meow
  arm, which rose from 0.376 to 0.455 that way (#24). The cat-specific offset that helped the spectral
  arm does not show up in these pitch summaries.
- The voiced share rises from brushing to isolation. Whether that reflects the meows or the
  background level of each place is not tested here.

### Self-check (same agent, same features)

`experiments/c01_pitch_arm_check.py` refits the three pitch-side arms with scikit-learn's own median
imputer, scaler and `LeaveOneGroupOut` instead of C01's fold loop. It gives 0.3518, 0.3127 and 0.4140,
identical to the harness. This checks the folds, imputation and classifier, not the F0 tracker or the
features, and it is not an independent replay.

## Conclusion

With C01's classifier on 11 CatMeows households, a meow arm restricted to pitch summaries and core
length neither beat the matched background nor was shown to fall short of it. The three F0 summaries
without duration had a point estimate below the label prior (0.313, interval 0.192 to 0.368, which
contains the prior); the arm's score appears to come from core length, which reflects the dataset
authors' cut as much as the call. Within this scope, the narrow "pitch the room cannot fake"
description does not recover the situation signal that C01's spectral meow arm also failed to show.

**Remaining confounds and limits**

- Eleven households, one with 43% of clips; intervals from 11 households are rough and hold the fitted
  models fixed. The test was expected to be underpowered (about 57 homes, #24).
- These clips have been analyzed by C01, T-8, T-9, #24, #28 and #31; this is a reanalysis of the same
  recordings, not new evidence on new cats.
- Three summary numbers per meow and a linear model. Contour shape, harmonics or a nonlinear model
  could carry information these miss. The tracker has been checked only on synthetic tones, with no
  octave correction, at 8 kHz after the source's coding.
- Situation and place are tied in this dataset. Background noise can still shift the tracker's voicing
  decision and octave choice, so "pitch" is not fully free of the room.
- Situation labels are what the dataset authors recorded, not needs, feelings or meanings.

**What this means for the translator.** In this dataset (11 CatMeows homes, three recorded
situations, a linear model on three F0 summaries), median, range and rise of pitch did not tell the
situations apart in a home the model had never heard. That is an inconclusive result, not proof that
pitch carries nothing elsewhere. The length of a call may matter, but here it cannot be separated from
how the clips were cut.

**One next discriminating test.** Replace the cut length by the call's own voiced span (first to
last voiced frame of the tracker, frozen before scoring) in the duration-only arm, with the same folds
and handles. If the situation information is in the call's length, the voiced span keeps the 0.414
duration score; if it comes from how much silence the cut kept, it falls toward the 0.325 prior. Same
11 homes, so a reanalysis; new homes with situations that share a room would be needed to go further.

## Reproduce

Download `dataset.zip` from [Zenodo](https://doi.org/10.5281/zenodo.4008297) under its terms, check
the MD5 `b5fa911bcd6514e39dfef6876f747df4`, and extract the WAV files outside the repository. From the
repository root, with Python 3.13:

```sh
pip install -r experiments/c01_requirements.txt
python -m unittest tests.test_c01_pitch_arm tests.test_c01_handle_control tests.test_cat_identity_one_household
python -m experiments.c01_pitch_arm WAV_DIR > out.json
diff out.json research/runs/2026-12-22-c01-pitch-only-arm.json
python -m experiments.c01_pitch_arm_check WAV_DIR
```

The scoring run used `python -I` with the repository root added to `sys.path` and
`runpy.run_module("experiments.c01_pitch_arm", run_name="__main__")`, which is equivalent. Output is
deterministic: every random step uses seed 20261221.

## Sources and permission

S03, CatMeows 1.0.2 by Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and
Silvana Mattiello ([Zenodo record](https://doi.org/10.5281/zenodo.4008297); [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20)).
The Zenodo record states [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for scientific
research and non-commercial purposes; the paper says CC BY 4.0, and this run follows the stricter
record. Subset: the 439 clips of `dataset.zip` that C01 admitted; `extras.zip` was not used. Actions:
local reading, cutting, pitch tracking and fitting of logistic regression models, for non-commercial
research. Published: code, aggregate counts, scores and intervals. Not published: audio, file names,
cat, owner or session codes, per-clip features, predictions or models; the households are numbered as
in C01. The F0 tracker is this repository's T-9 code (Boersma 1993, cited there); C01's code supplies
everything else. No gap in permission for this use.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [C01 #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit `f0a01e4`, harness `1e55899`;
  [PR #38](https://github.com/lazarevtill/pets2human/pull/38).
- Track owner / data steward / analyst / checker: @lazarevtill owner; Claude Code (Opus 5.5) for
  @lazarevtill as data steward and analyst (one agent in both roles); checker: a second Claude agent
  (Opus 5.5) checked head `2a4cd44` on 2026-12-22, not blind (it read the PR), and passed it with
  minor issues. It replayed the scoring run with `python -I` on CatMeows 1.0.2 and got output
  byte-identical to the committed JSON (same SHA-256), with the built-in check of C01's published
  values passing; reran the self-check (0.3518 / 0.3127 / 0.414); checked that the refactored
  `pitch()` matches main on 200 random signals; ran all test modules and the link checker; and
  compared every number in the records with the JSON. Fixed in a cleanup commit after that check:
  pitch accuracy 0.406 corrected to 0.405 (178 of 439); "the only arm whose interval lies above the
  prior" narrowed to the pitch-side arms, noting that the per-cat-mean background also clears it; the
  no-duration score now states that its interval contains the prior; the F0-columns comparison is
  marked as point estimates; and the translator paragraph is limited to this dataset.
- Output from each role and unresolved responsibility: steward: source terms, input digest and
  eligibility counts; analyst: harness, synthetic tests, one scoring run, aggregate JSON, self-check.
  Unresolved: no blind replay and no human check of the audio or the code. That pitch was not
  computed on real clips before the freeze, and that scoring happened once, are self-reported; the
  commit order (plan, then harness, then results) cannot show either.
- Independent replay or self-check; separate fresh-data replication if any: the self-check above and
  the second agent's non-blind byte-identical replay; no fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: [log](../../LOG.md),
  [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery
  impact: none.
