# Run: does quiet background match the cat recorder across dates recorded at distant places?

- Status: **proposed** (plan frozen in this commit, before any audio of this run was decoded or scored)
- Species and scope: cats; iNaturalist sound recordings of domestic cats (S88) from observers who uploaded sounds on
  2 or more dates at known places
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track
  owner's agent, data steward, analyst and first self-check; an independent checker agent replays the PR afterwards
- Repository commit, runtime version, date, command: plan written on `9c9343b` (origin/main), 2026-12-23. Python 3.13
  with the packages pinned in [the harness requirements](../../experiments/inat_background_recorder_requirements.txt).
  Planned command, from the repository root: `python -m experiments.inat_cat_place CACHE_DIR YAMNET_DIR OUT_DIR`
- Dataset source, pinned version and permitted use: S88, the frozen iNaturalist query of
  [PR #77](https://github.com/lazarevtill/pets2human/pull/77), with its two private observation pages. S65 YAMNet for
  frame gating. No new source. Details below
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: each sound's
  creator, credited through the query link and a private credit list (sound ID, licence, attribution string).
  [iNaturalist Terms of Use](https://www.inaturalist.org/pages/terms) (dated 2023-07-11) and
  [API recommended practices](https://www.inaturalist.org/pages/api+recommended+practices). No new download
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: see Source and
  eligibility. Local non-commercial analysis; only aggregate counts and accuracies are published
- Documented basis for each step and any unresolved gap: see Source and eligibility
- Labels and meaning: observer account, observation date and observation coordinates are upload metadata. They are
  not cat identity, situation or intent. "Place" means the coordinates the uploader gave for the observation
- Hypothesis / competing explanation: see Question and Competing explanations
- Predictions and falsifier fixed before testing: see Decision rule
- Split rule, unique group counts, duplicate and overlap audit: see Grouping and Already inspected
- Baseline, comparison and primary metric: pairwise matching accuracy on far date pairs, chance 0.5; near date pairs
  as the comparison. See Primary statistic
- Seed, validation procedure, resource budget and stop condition: seed 20261222 as in #77; no tuning; about 20 minutes
  with 2 processes; stop rule below
- Results: not yet scored
- Control outcome and plausible remaining confounds: not yet scored
- Reproduction artifacts: to come, `experiments/inat_cat_place.py`, a test under `tests/` and an aggregate JSON
- Conclusion: not yet scored
- One next discriminating test: not yet scored

## Question

In iNaturalist cat recordings, does the non-vocal background match the same observer account across dates when the
two dates were recorded more than 1 km apart? And how does that compare with date pairs recorded within 0.2 km?

## Why this matters

[#77](2026-12-22-ext-inat-background-recorder.md) found that quiet background matched the same iNaturalist observer
across dates: pairwise accuracy 0.770 (0.652 to 0.882), 20 observers. This is the README
"Web recordings" finding. It is the main confound for any identity or context test on web recordings. #77 and the
dog version (open PR #87) both left phone against place unresolved. One observer usually records with the same phone
in the same home.

If the match holds across places more than 1 km apart, the room is not needed for it: the phone, the app and upload
chain, or the cat carries it. If it falls to chance there while date pairs at one place still match, the room carries
it. For a translator trained on uploads, this decides how background controls must be built: same-room negatives or
same-device negatives.

## Independence

#77 (cats) and open #87 (dogs) scored all date pairs and never split them by place. #87's next test is a format change
pooled across species, a different rival. No PR or branch uses coordinates. This run reuses #77's harness code on
origin/main unchanged and the same recordings. It asks a new question with a new restriction on which date pairs
enter. It is a new analysis of the same data, not a replication on new recordings.

## Competing explanations

| Explanation | Far pairs (> 1 km) | Near pairs (≤ 0.2 km) | Near minus far | Level only, far |
| --- | --- | --- | --- | --- |
| No recorder signature (against #77) | 0.5 | 0.5 | about 0 | 0.5 |
| The room or place carries it (echo, household noise) | 0.5 | above 0.5 | positive | 0.5 or above |
| The phone, app or upload chain carries it | above 0.5 | above 0.5 | about 0 | above 0.5 |
| Both chain and room | above 0.5 | higher still | positive | above 0.5 |
| Quiet sound of the same cat, recorded at both places | above 0.5 | above 0.5 | about 0 | either |
| Far pairs lie further apart in time, and the chain drifts | lower | higher | positive, shrinking in check 1 | lower |
| A file format change goes with a move | lower | higher | positive, shrinking in check 2 | lower |

The chain and the cat cannot be separated by this test. Check 3 (level only) shows whether the plain recording level
of the quiet frames already carries the match, as the checker of #87 found for dogs (0.785).

## Source and eligibility

**Source S88, unchanged.** The cached frozen query of #77:
`https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&created_d2=2026-12-22`.
419 sounds from 343 observations by 205 observers. Private manifest `sounds_manifest.tsv`, SHA-256
`01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e`; every sound file's SHA-256 is listed there and
checked by the harness. Private observation pages: `observations/page_001.json`, SHA-256
`7e98b724901b6d87278e111136aea1e256dd89fed1060482d42903eb3eec7a69` (13,612,512 bytes), and `page_002.json`, SHA-256
`da9cbe4ca02f7949f2c00a50973ee1b1023e336f8ee74efd4520fe5f1af22472` (8,833,768 bytes). The code stops if a digest
differs. S65 `yamnet.tflite`, SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`.

**Basis.** Each sound keeps its creator's CC0, CC BY, CC BY-NC, CC BY-SA or CC BY-NC-SA licence, as recorded for S88
and #77. All five allow non-commercial analysis with credit. The iNaturalist Terms bar using iNaturalist data to train
AI or machine-learning systems for commercial purposes; this use is non-commercial and trains nothing. The
coordinates are public fields of non-obscured observations. As a conservative screen, a coordinate is used only if the
observation itself also carries one of the same five CC licences, as #76 and #78 required before they used
observation content. Coordinates are read privately, only to sort date pairs into near and far. No coordinate,
distance, place name, login, observation or sound ID, date or file name goes into Git; only aggregate counts and
accuracies. No new source ID is needed; SOURCES.md gets a use-log row.

**Recordings and blocks: #77's rules, unchanged.** Exact copies dropped (lowest sound ID kept); undecodable files
reported; scored observers are those with recordings on 2 or more `observed_on` dates; all other recordings
(metric recordings) set the scaling only; near copies within an observer dropped by #77's fixed rule; a recording
enters the background arm with at least 2.0 s of background frames; a block is one observer on one date; an
observer is scored with 2 or more blocks.

**Place of an observation (frozen here).** An observation is place-eligible if all hold:

- `location` is present;
- `obscured` is false;
- `geoprivacy` is empty or `open`, and `taxon_geoprivacy` is empty or `open`;
- `positional_accuracy` is at most 1,000 m, or missing;
- the observation licence is CC0, CC BY, CC BY-NC, CC BY-SA or CC BY-NC-SA.

**Place of a block.** A block has a place only if every recording in it that entered the background arm comes from a
place-eligible observation, and no two of those recordings lie more than 0.2 km apart. Its place is then the
coordinate-wise median of their coordinates. Distances are great-circle (haversine, radius 6,371.0088 km). A block
without a place stays in the block set, the centring and the shuffles, as in #77, but no date pair that uses it
enters the place arms.

**Date pairs.** Two blocks of one observer form a date pair (earlier date first, as in #77). A date pair is
**far** if both blocks have a place and the places are more than 1 km apart, and **near** if they are at most 0.2 km
apart. Pairs between 0.2 and 1 km enter neither arm.

**Stop rule.** If fewer than 10 observers have a far date pair in the background arm (after all audio rules), report
counts only and call the result inconclusive. Near pairs alone cannot replace the primary.

## Measurement

#77's harness, [`experiments/inat_background_recorder.py`](../../experiments/inat_background_recorder.py) on
origin/main, runs unchanged: digest checks, PyAV decoding, YAMNet gating (cat set and voice set at 0.1), T-9's frames,
background frames below the recording's 30th energy percentile, the 25 cepstral features, the whitener from the metric
recordings, block vectors (mean of x·W), the near-copy rule, the swap rule and the shuffles. Its own all-pairs result
is reported beside this run; it must reproduce #77's corrected primary (0.770) or the run stops as a discrepancy.

**Level (check 3 only).** For each recording with a background feature vector, the mean over the same background
frames of cepstral coefficient 0, computed exactly as in T-9's `summary` (which leaves this mean out as recording
level). One number per recording. Scaled with the harness whitener on the metric recordings, so it is divided by
their SD. Same blocks, rows and shuffles as the primary. It needs a second YAMNet pass with the same gate.

## Grouping

The observer is the unit of uncertainty, as in #77. Both sides of every comparison are on different dates. Same-date
recordings of one observer form one block and are never compared with each other.

## Primary statistic

#77's swap test, restricted by place. For observers i ≠ j, take a date pair of i and a date pair of j. Let a_i, b_i
be i's blocks and a_j, b_j be j's blocks. The match is correct if

`a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i`

after centring the block vectors on their mean over all scored blocks. A tie counts 0.5.

- **Primary: far accuracy.** Only comparisons where both date pairs are far. Matching accuracy averages within each
  pair of observers, then all pairs of observers equally. Chance 0.5.
- **Secondary: near accuracy**, the same with both date pairs near, and **near minus far**.

Nothing is fitted to scored observers and nothing is tuned.

**Uncertainty.** 10,000 observer bootstrap draws as in #77: observers are resampled with replacement and each pair of
distinct observers gets weight m_i·m_j. Percentile 95% interval. For near minus far, the same multiplicities are
drawn once over the observers that appear in either arm and applied to both arms.

**Null.** #77's 10,000 orders including the true one: each shuffles all block vectors among all scored blocks.
p is the share of orders scoring at least the true value. One-sided.

**Seed.** 20261222 (`numpy.random.default_rng`). The shuffles are drawn first, so they equal #77's. The bootstraps then
follow in this order: far, near, near minus far, then the checks in the order listed.

## Decision rule

One primary test, on far pairs.

- **Supported within scope (place is not needed for the match; the phone, the app chain or the cat carries it):**
  the far interval's lower end is above 0.5 and p ≤ 0.05.
- **Contradicted (falsifier met for the chain reading; the room carries the match):** the far interval includes 0.5
  with its upper end at most 0.60, while the near interval's lower end is above 0.5.
- **Inconclusive:** anything else, including the stop rule.

**Forecast:** far about 0.70, near about 0.80.

## Named checks

Reported whatever they show. They cannot change the verdict. p-values are uncorrected. A check with fewer than 5
observer pairs is reported as not estimable.

1. **Date-gap band.** Far and near, and near minus far, using only comparisons where both date pairs are 30 to 730 days
   apart (about #77's 10th to 90th percentile of date gaps, 27 and 828 days). If far pairs are simply further apart in
   time, the gap between the arms shrinks here.
2. **Same format.** Far and near, using only comparisons where every recording in the four blocks has the same codec
   and sample rate (#77's rule). If a move goes with a format change, far rises here.
3. **Level only.** Far and near on the one-number level of the quiet frames. If level alone matches on far pairs, the
   gain and noise floor of the recording chain persist across places.

Also reported: observers, blocks and date pairs in each arm; observers with both arms; date gaps of far and near date
pairs (10th, 50th and 90th percentiles); #77's all-pairs result from the unchanged harness.

## Synthetic validation

Before scoring, a test under `tests/` checks the place code on synthetic data without audio: the great-circle
distance, the eligibility and spread rules of a block, the near and far masks, the level against T-9's `summary`, and
the scoring on planted signatures (a signature that follows the place should give near above far; one that follows
the observer should give both above 0.5). These are checks of the code, not evidence about cats.

## Already inspected

- #77 scored all date pairs of these recordings: 0.770 (0.652 to 0.882), 20 observers, with its checks. Its private
  features are in another agent's folder and are not used; this run recomputes them.
- The cycle-3 scout read only coordinates and dates, privately, and printed aggregates: with non-obscured locations and
  accuracy at most 1 km, 28 observers have 2 or more dated recordings; 17 have a date pair more than 1 km apart,
  15 a pair within 0.2 km, 6 both. No audio was read.
- This agent, before writing this plan, read the observation pages privately for field names and counts only. Of 343
  observations: `geoprivacy` empty 268, obscured 66, private 9; `taxon_geoprivacy` empty 338, open 5; `obscured` true
  74; no location 13; accuracy missing 10, above 1 km 25; observation licence CC 321, none 22. Under the block rule
  above, before any audio rule: 27 observers have 2 or more placed blocks; 16 have a far date pair, 15 a near pair,
  6 both; date pairs: 157 far, 158 near, 17 between. The counts are the same with or without the observation-licence
  screen. Only class counts of distances were printed, no distance.
- No audio sample of this run has been decoded, and no YAMNet score, feature or accuracy computed. The counts above
  are before the audio rules, which removed about half of #77's observers, so the stop rule may bind.
- #77's run record, harness and explore script, and #87's harness wrapper and records, were read.

## Known limits

- Observer accounts stand in for a recorder. One account may use several phones, and a household may share an
  account. Dates and coordinates come from the uploader. An uploader may give a default or approximate location;
  positional accuracy is missing for some observations.
- More than 1 km apart means another building, not another phone. Far pairs may still use the same phone, so a far
  match cannot separate the phone from the app chain, or from the same cat recorded at both places.
- Within 0.2 km may still be two rooms or a garden and a house.
- The frame rule depends on YAMNet. Quiet cat sound or room echo of the calls can leak into the background; #77's
  checker found a stricter gate gave 0.602 on 10 observers.
- Few observers: the far arm may stop at the stop rule, and near minus far rests on few observers with both.
- Matching two observers is easier than naming one of many.

## What this decides for the translator

- **If supported:** the background match does not need the room. Background controls for upload-trained models need
  same-device or same-account negatives; same-room negatives are not enough.
- **If contradicted:** the room carries the match. Same-room negatives are needed, and a model may learn the place.
- **If inconclusive:** neither is settled; both kinds of negatives stay needed.

This test says nothing about meaning, feelings or intent.

## Handoffs and track record

- Track ID: T-9 (README "Web recordings" finding; named next test of merged #77). Plan commit: this commit.
- Track owner's agent, data steward, analyst and first self-check: Claude Code (Opus 5.5), one agent in all four
  roles, for @lazarevtill. An independent checker agent replays the PR afterwards.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) (S88 use row), [discovery review](../../DISCOVERY_REVIEWS.md).
