# Run: do Beagle puppies keep a recognizable whine profile across four days?

- Status: **supported within scope**: 35 puppies, 7 litters, four consecutive days (plan frozen in `19b16fb`,
  code in `6067b55`, scored once)
- Species and scope: dogs; 35 eight-week-old Beagle puppies from 7 litters, one 10-minute separation
  per day on four consecutive days, one calming condition per day. Per-recording summaries only
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward, analyst and first checker. A separately started agent checks the PR afterwards
- Date: 2026-12-22. Python 3.13; packages pinned in `experiments/puppy_whine_identity_requirements.txt`
- Command: `python -m experiments.puppy_whine_identity DATABASE_XLSX`
- Track ID: T-50 ([PR #50](https://github.com/lazarevtill/pets2human/pull/50)); opened as NEW
- [Output](2026-12-22-ext-puppy-whine-identity.json), SHA-256 `effa6d2a61c7801420b1181667dd53a71f18605639d41a5f3e828361ed120bd9`;
  [exploratory output](2026-12-22-ext-puppy-whine-identity-exploratory.json), SHA-256 `0ef3678b9af9c5c05840ae1b594c5ece06ba8645086791bf9f5142b566e50222`

## Question

Each puppy was recorded on four days, under a different condition each day. Take one day out.
Can a puppy's whine summary on that day be matched to the same puppy's other three days better
than chance, after day and condition effects are removed?

This asks whether a stable, puppy-level whine profile exists in a published per-recording table.
It does not ask what a whine means. It does not test the calming treatments.

## What is known, and what is new

| Prior work | Result | What it leaves open |
| --- | --- | --- |
| [Massenet et al. 2024, PNAS](https://doi.org/10.1073/pnas.2316818121) | Three-week-old Beagles, 189 puppies, 35 litters. Whines from a first session named the puppy in a second session 3.2% of the time; chance 0.5%, within-litter permutation chance 1.8% | Two sessions, one age, per-whine features; litter signature strong |
| [T-9 (PR #9)](https://github.com/lazarevtill/pets2human/pull/9) | Ten cats in one home matched across sessions a month apart: 0.87 pairwise, chance 0.5 | One home, one breed of cat; not repeated on new animals |
| [Preprint on this table](https://doi.org/10.64898/2026.04.02.715714) | Harness and pheromone effects on whine acoustics | Does not test identity |

New here: dogs, older puppies, four separate days with a changing condition, and per-recording
summaries rather than single whines. The test design is T-9's pairwise match. No run or open PR
in this repository uses this table for identity. Q06 in this batch uses the same file for a
different question (treatment detection).

## Source and terms

- Philippe, Massenet and Reby, *Vocal Signatures of Stress Relief: Effects of Appeasing Harness and
  Synthetic Pheromone on Puppy Whine Acoustics in Separation Context (Canis familiaris)*, Zenodo,
  2026-03-16, [10.5281/zenodo.19050512](https://doi.org/10.5281/zenodo.19050512).
- `database.xlsx`: 92,070 bytes, MD5 `ed6ddecd8f5dd34a368ce127aea30293`,
  SHA-256 `2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f`.
- `R code Bioacoustics.R`: 2,667 bytes, MD5 `8a4394f818c04bb5a0cd83fdd3a91ba2`. Read only, not run.
- Terms: the Zenodo record states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (API, checked
  2026-12-22). This allows analysis and adaptation with credit and a note of changes.
- Paper: Philippe, Le-Bourdiec-Shaffii, Kaltsatos, Reby and Massenet, bioRxiv
  [10.64898/2026.04.02.715714](https://doi.org/10.64898/2026.04.02.715714), CC BY 4.0. Used for the design
  (7 litters, four consecutive days, randomized condition order, 10-minute recordings, Praat and soundgen measures).
  Funded by CEVA Santé Animale, which sells the tested products; two authors work there. This matters for the
  treatment question, less for identity.
- Audio is not public and is not requested. No new animal recordings, playback or contact.
- Public outputs: original code and aggregate numbers only. The table holds mother names, file names,
  dates and puppy codes. None of them goes into Git, the JSON output or the PR. Litters are numbered by size.
- The source needs a new ID in SOURCES.md; it is added with the results.

## Data already inspected before this plan

- Zenodo metadata, file sizes and checksums; the R script text.
- The preprint's methods, through a page summary (design facts listed above).
- The PNAS abstract and identity results quoted above.
- A schema-only audit of `database.xlsx`, by script, without printing any acoustic or behaviour value:
  - one sheet, 140 data rows, 52 columns;
  - `identity`: 35 puppies, one row per puppy per `day` (1 to 4);
  - each puppy has each of the four `condition` values once;
  - rows per day and condition: day 1 BOTH 5, CONTROL 11, HARNESS 11, PHEROMONE 8; day 2 8, 9, 10, 8;
    day 3 10, 5, 9, 11; day 4 12, 10, 5, 8;
  - 7 mother names (litter sizes 1, 1, 6, 6, 7, 7, 7); each litter-day has one calendar date;
  - `day_order` (test order within a day) changes across days for every puppy;
  - one row has `nbr_wh` = 0 and no acoustic values; `weight` is missing on 8 rows.

No score of any kind has been computed.

## Eligibility and units

- Unit: one row = one puppy, one day, one 10-minute recording.
- A row is eligible if `nbr_wh` > 0 and every feature of every arm below is present. From the audit this
  leaves 139 rows. All arms use the same eligible rows.
- Litter = the mother name. It is used only to form within-litter pairs, and only as a number.

## Features

- **Acoustic arm (primary)**, the preprint's acoustic parameters without intensity, 8 features:
  `average_dur_wh`, `mean_pitch_vr`, `std_deviation_vr`, `jitter_local`, `shimmer_local`,
  `mean_harmonics_to_noise`, `entropy_mean`, `prop_wh_nlp`.
  Intensity is left out of the primary arm because recording level depends on distance to the microphone.
  Pitch floor and ceiling settings (`pitch_setting_min`, `pitch_setting_max`) are analyst choices and are never used.
- **Behaviour arm (control C1)**: `nbr_wh`, `dur_wh`, `lat_first_wh`. How much and how soon a puppy whines.
  This is the rival "a stable arousal or distress level".

## Normalization (fixed, label-free)

For each feature: subtract the mean of its day × condition cell (5 to 12 rows), divide by the standard
deviation of all centred values, and clip to ±3. This uses all eligible rows of all four days but never
the puppy labels, so it cannot create identity structure. Day and condition main effects and their
interaction are removed this way.

## Primary test

Leave one day out, four folds. For each fold:

- Centroid of puppy *i* = mean of its normalized rows on the other days (3, or 2 if one is not eligible).
- Test vector of puppy *i* = its normalized row on the held-out day, if eligible.
- For every pair of puppies *i*, *j* with both a test vector and a centroid, the match is correct if

  `|t_i − c_i|² + |t_j − c_j|² < |t_i − c_j|² + |t_j − c_i|²`

  Equal sides count 0.5. This is T-9's rule: true pairing against swapped pairing. Anything shared by
  both puppies on the held-out day cancels.

**Pairwise accuracy** = mean over all fold × pair comparisons (about 4 × 595). Chance is 0.5.
Nearest centroid only. Nothing is fitted or tuned.

**Null.** Within each day, shuffle the puppy labels among that day's eligible rows, independently per
day. 1,000 draws, seed `20261222`. p = (1 + draws ≥ observed) / 1,001, one-sided. The same draws serve
every arm.

**Interval.** Puppy-cluster bootstrap, 2,000 draws: resample the 35 puppies with replacement and average
the stored pair outcomes over all pairs of distinct draws. Percentile 95% interval.

## Decision rule (one primary test)

- **Supported within scope:** p < 0.05 and the lower 95% bound > 0.5.
- **Falsifier:** p ≥ 0.05 or lower bound ≤ 0.5. Then there is no recognizable profile at this resolution.
  Call it *contradicted* if the upper bound is also below 0.6, otherwise *inconclusive*.
- Forecast, written before scoring: above chance, about 0.65 to 0.75.

Limits on wording. These cannot change the verdict:

- If within-litter pairs (S2) give p ≥ 0.05 or a lower bound ≤ 0.5, say "puppy or litter profile", not
  "individual profile".
- If C2 gives p ≥ 0.05, say "an arousal-linked profile is not excluded".

## Secondary checks and controls (planned, reported whatever they show)

- **S1 Top-1:** each held-out row is given to the nearest centroid among all puppies scored in that fold.
  Chance about 1/35 = 0.029. Same null.
- **S2 Within-litter pairs:** the primary rule on pairs from the same litter only (5 litters, 93 pairs).
  Littermates were recorded on the same dates, so session effects cancel. Null: labels shuffled within
  litter and day, 1,000 draws. This separates an individual profile from a litter profile.
- **S3 Between-litter pairs:** the same, reported for comparison.
- **C1 Behaviour arm:** the primary rule on the three behaviour features. Also acoustic minus behaviour,
  with a bootstrap interval.
- **C2 Acoustic after behaviour:** each normalized acoustic feature is replaced by its residual after a
  least-squares fit on the three normalized behaviour features and an intercept (all eligible rows,
  no labels), then rescaled to unit SD. If the match survives, a linear arousal-level link does not explain it.
- **R1 With intensity:** the acoustic arm plus `mean_intensity_dB` (all 9 preprint parameters).
- **R2 Additive removal:** day and condition effects removed additively (least squares) instead of by cell.

Exploratory checks, if any, will be labelled as such and decided after seeing the results.

## Rivals

| Explanation | Primary | Within litter (S2) | Behaviour arm (C1) | After behaviour (C2) |
| --- | --- | --- | --- | --- |
| Stable individual whine profile | above 0.5 | above 0.5 | any | above 0.5 |
| Litter signature only | above 0.5 | 0.5 | any | above 0.5 |
| Stable arousal level only | above 0.5 | any | above 0.5 | 0.5 |
| Nothing stable | 0.5 | 0.5 | 0.5 | 0.5 |

Body size cannot be separated from voice here. A size-linked profile still counts as a puppy-level profile.

## Resources and stop

Under a minute on two threads. One scoring run. If the code fails, it is fixed and rerun without any
change to this plan; the fix is recorded.

## Results (2026-12-22, scored once)

Two edits to the plan text above were made after scoring: the preprint's author list was corrected from
Crossref, and the funding note was added. Nothing about the test changed. The frozen text is in `19b16fb`.

139 of 140 rows were eligible: the row with no whines was dropped, as planned. 35 puppies, 2,346 fold × pair
comparisons. The run took about 3 minutes on a shared machine.

| Test | Pairwise accuracy | 95% interval | p | Chance |
| --- | --- | --- | --- | --- |
| **Primary: acoustic, all pairs** | **0.968** | **0.942 to 0.987** | **0.001** | 0.5 |
| S2 within litter (93 pairs, 367 comparisons) | 0.937 | 0.861 to 0.985 | 0.001 (litter-day shuffle) | 0.5 |
| S3 between litters (1,979 comparisons) | 0.973 | 0.949 to 0.991 | not planned | 0.5 |
| C1 behaviour only (number, total time and latency of whines) | 0.774 | 0.692 to 0.846 | 0.001 | 0.5 |
| C2 acoustic after removing the behaviour link | 0.935 | 0.897 to 0.967 | 0.001 | 0.5 |
| R1 acoustic with intensity | 0.973 | 0.947 to 0.990 | 0.001 | 0.5 |
| R2 additive day and condition removal | 0.984 | 0.970 to 0.996 | 0.001 | 0.5 |

- p = 0.001 is the smallest value 1,000 draws can give. The null means were 0.500 to 0.501.
- Acoustic minus behaviour: +0.194 (0.121 to 0.271).
- **S1 top-1:** the nearest centroid was the right puppy for 64 of 139 held-out rows, 0.460 (chance 0.029,
  p = 0.001). Behaviour only: 0.166. After removing behaviour: 0.331.
- Per held-out day: 0.938, 0.980, 0.982 and 0.970.
- The forecast (0.65 to 0.75) was too low.

**Verdict under the frozen rule: supported within scope.** p < 0.05 and the lower bound 0.942 > 0.5.
The wording limits do not apply: within-litter pairs and the acoustic arm after removing behaviour both
passed. So the claim is an individual profile, not only a litter profile, and not only the linear part of
how much a puppy whined.

### Self-check

`python -m experiments.puppy_whine_identity_check DATABASE_XLSX` recounts the primary result in plain Python.
It shares no code with the analysis and uses the equivalent rule (t_i − t_j)·(c_i − c_j) > 0. It gave the same
139 rows, 2,346 comparisons, pairwise accuracy 0.9676 and top-1 0.4604 (64 of 139). This is a replay on the same
data by the same agent, not an independent check.

The loader later gained an option to return extra columns for the exploratory checks. A rerun of the primary
with that final code gave a byte-identical output (same SHA-256).

### Exploratory checks (chosen after the result; they cannot change the verdict)

The result was far above the forecast, so five rivals were checked.
`python -m experiments.puppy_whine_identity_exploratory DATABASE_XLSX`, seed `[20261222, 2]`, 1,000 day shuffles.

- **E1 Each feature alone** matches above 0.5: mean whine duration 0.82, entropy 0.79, f0 SD 0.78, mean f0 0.78,
  NLP share 0.74, shimmer 0.71, HNR 0.70, jitter 0.70. No single feature carries the result.
- **E2 Analyst pitch settings.** The pitch floor and ceiling were set per recording. No puppy kept one setting pair
  on all its days (94 distinct pairs in 139 rows). The settings alone match 0.76, so they follow each puppy's pitch.
  After their linear part is removed from the acoustic features, the match is 0.950 (p = 0.001).
- **E3 Litters as the unit.** Resampling the 7 litters instead of puppies gives 0.926 to 0.981. Within-litter
  accuracy per litter: 0.85, 0.95, 0.96, 0.97 and 0.98.
- **E4 Copies.** No two rows have identical acoustic values. Within a puppy, only one value repeats (NLP share,
  once).
- **E5 Body weight.** On the 132 rows with a weight, the match is 0.964 before and 0.967 after removing the
  linear weight link (both p = 0.001). Weight measured on the day does not explain it.

## Interpretation and limits

- **What is shown.** In this table, a puppy's 10-minute whine summary is recognizable on another day, across a
  change of calming condition, and against its littermates. The match uses the authors' per-recording means over
  a median of 517 whines per recording (5 to 927; 69,851 in all, counted from `nbr_wh` after scoring). Averages
  over so many whines are stable, which helps explain the high accuracy.
- **What is not shown.** Nothing about single whines or short bouts. Nothing about weeks or months: the four days
  were consecutive. One breed, one age (7 to 8 weeks), one facility, one separation context. It says nothing
  about what a whine means, and the identity is not a translation.
- **Unblinded measurement.** The authors measured each recording knowing the puppy. Pitch settings were
  checked (E2). Other choices, such as which segments were cut, cannot be checked without the audio.
- **Recording setup.** Microphone distance or box position per puppy is not in the table. Intensity was left
  out of the primary arm, and pitch and duration alone also match (E1), which a channel effect would not easily
  give. A stable puppy-specific placement is not fully excluded.
- **Arousal.** How much a puppy whines is itself stable (C1 0.77). C2 removed only the linear part of three
  behaviour counts; a non-linear or unmeasured arousal trait could still contribute.
- **Uncertainty.** p is at its floor of 0.001. The puppy bootstrap treats puppies as independent; the litter
  bootstrap (E3, exploratory) is a little wider.
- **For the translator goal.** A context or state model on whines must hold out whole puppies. Each puppy's own
  stable profile is large enough to look like a signal if the same puppy is in training and test.

**Evidence strength:** strong for the bounded claim on this table: one planned test, p at its floor, all
planned controls and five post hoc rivals pass, and a separate recount agrees. It is one dataset from one
research group and one age; it is not a replication.

## One next discriminating test

Does the profile last across weeks of age? The [whine supplement](https://doi.org/10.6084/m9.figshare.c.7729344)
of S22 (Massenet et al. 2025, CC BY 4.0 on figshare) covers 32 Beagle puppies at 1, 3, 6 and 9 weeks.
If its rows carry puppy identity, match a puppy's whines at one age to its other ages with age effects removed. A match near 0.5 across weeks, against a high
match within an age, would make this a short-term state, not a lasting voice.

## Reproduction

```sh
uv venv --python 3.13 venv && uv pip install --python venv/bin/python -r experiments/puppy_whine_identity_requirements.txt
# database.xlsx from https://doi.org/10.5281/zenodo.19050512 (MD5 ed6ddecd8f5dd34a368ce127aea30293), kept outside Git
venv/bin/python -m experiments.puppy_whine_identity database.xlsx              # primary, about 3 min
venv/bin/python -m experiments.puppy_whine_identity_check database.xlsx        # self-check recount
venv/bin/python -m experiments.puppy_whine_identity_exploratory database.xlsx  # exploratory
venv/bin/python -m unittest tests.test_puppy_whine_identity
```

The loader refuses any file whose SHA-256 differs from the frozen one.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-50; parent T-9; plan `19b16fb`;
  code `6067b55`; [PR #50](https://github.com/lazarevtill/pets2human/pull/50)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill filled owner, data
  steward, analyst and first checker. Role overlap: all four by one agent. An independent checker agent reviews
  the PR afterwards
- Output from each role and unresolved responsibility: steward, source terms and the schema audit above;
  analyst, the scored output and exploratory checks; first checker, the plain-Python recount. Open: independent
  replay by another agent; maintainer review
- Independent replay or self-check: self-check only (same agent, separate code, same data). No fresh-data replication
- Links: [LOG.md](../../LOG.md#contributions), [SOURCES.md](../../SOURCES.md#use-log) (S68, S69),
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md); proposed discovery: puppy whine identity across days
