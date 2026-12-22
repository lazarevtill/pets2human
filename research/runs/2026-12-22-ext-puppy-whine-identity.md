# Run: do Beagle puppies keep a recognizable whine profile across four days?

- Status: **proposed**: plan frozen before any acoustic or behaviour value was read
- Species and scope: dogs; 35 eight-week-old Beagle puppies from 7 litters, one 10-minute separation
  per day on four consecutive days, one calming condition per day. Per-recording summaries only
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward, analyst and first checker. A separately started agent checks the PR afterwards
- Date: 2026-12-22. Python 3.13; packages pinned in `experiments/puppy_whine_identity_requirements.txt`
- Command (to be added with the code): `python -m experiments.puppy_whine_identity DATABASE_XLSX`
- Track ID: NEW. It becomes T-<PR number> once GitHub assigns the number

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
- Paper: Le-Bourdiec-Shaffii, Kaltsatos, Reby and Massenet, bioRxiv
  [10.64898/2026.04.02.715714](https://doi.org/10.64898/2026.04.02.715714), CC BY 4.0. Used for the design
  (7 litters, four consecutive days, randomized condition order, 10-minute recordings, Praat and soundgen measures).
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: NEW; parent T-9; this commit; PR to follow
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill fills owner, steward,
  analyst and first checker. An independent checker agent reviews afterwards
- Output from each role and unresolved responsibility: plan only
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with the results
