# Run: C01 · does a pitch-only meow arm beat the background on unseen households?

- Status: **proposed** (plan only; nothing scored)
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for
  food, isolation in an unfamiliar place). These are situation labels, not meanings or intent.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker pending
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

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [C01 #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit and PR to be recorded.
- Track owner / data steward / analyst / checker: @lazarevtill owner; Claude Code (Opus 5.5) for
  @lazarevtill as data steward and analyst (one agent in both roles); checker pending.
- Output from each role and unresolved responsibility: plan only.
- Independent replay or self-check; separate fresh-data replication if any: none yet.
- Links to contribution log, source-use row and proposed discovery impact: added with the result.
