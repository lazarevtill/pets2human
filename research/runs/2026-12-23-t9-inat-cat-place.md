# Run: does quiet background match the cat recorder across dates recorded at distant places?

- Status: **supported within scope** (plan frozen in `eb4d070`; harness committed in `0309919` and scored once from
  it; exploratory checks added after scoring, labelled as such; independent check of `dff033c` passed, with text
  fixes, see [Changes after independent check](#changes-after-independent-check-2026-12-23))
- Species and scope: cats; iNaturalist sound recordings of domestic cats (S88) from observers who uploaded sounds on
  2 or more dates at known places
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track
  owner's agent, data steward, analyst and first self-check; a separate checker agent replayed head `dff033c`
- Repository commit, runtime version, date, command: plan written on `9c9343b` (origin/main), 2026-12-23. Python 3.13
  with the packages pinned in [the harness requirements](../../experiments/inat_background_recorder_requirements.txt).
  Command, from the repository root: `python -m experiments.inat_cat_place CACHE_DIR YAMNET_DIR OUT_DIR`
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
- Seed, validation procedure, resource budget and stop condition: seed 20261222 as in #77; no tuning; planned about
  20 minutes with 2 processes, took about 3; stop rule below (met exactly: 10 observers)
- Results: see [Results](#results)
- Control outcome and plausible remaining confounds: see [Results](#results) and [Conclusion](#conclusion)
- Reproduction artifacts: [`experiments/inat_cat_place.py`](../../experiments/inat_cat_place.py),
  [exploratory script](../../experiments/inat_cat_place_explore.py), [test](../../tests/test_inat_cat_place.py),
  [aggregate JSON](2026-12-23-t9-inat-cat-place.json)
- Conclusion: see [Conclusion](#conclusion)
- One next discriminating test: see [Next test](#next-test)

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

## Results

Everything above this heading is the frozen plan of `eb4d070`. Only the status line, the template fields that
point to the sections below and the handoff section at the end have changed. The harness was committed in `0309919`
before scoring and scored once from it. Nothing was rerun or changed after scoring until the independent check.
After it, the run was repeated with two reporting changes and no number changed; see
[Changes after independent check](#changes-after-independent-check-2026-12-23).

**Verdict under the frozen rule: supported within scope.** Quiet background matched the same observer across dates
even when the two dates were recorded more than 1 km apart: 0.807 (0.600 to 0.941), p = 0.0004. This uses reported
locations. Neither the room nor the recording device was verified. The forecast was far about 0.70 and near about 0.80; both came out higher.

### Who was scored

The unchanged harness reproduced #77's corrected run exactly: 419 files, 4 exact copies and 2 undecodable files
dropped, 16 near copies dropped, 110 recordings in 86 blocks of 20 observers; all pairs 0.7696 (0.6521 to 0.8816),
p = 0.0001.

| Stage | Count |
| --- | --- |
| Sounds from place-eligible observations, of the 415 distinct files (of the 413 decodable) | 271 (269) |
| Blocks of the 20 scored observers | 86 |
| Blocks with a place (every background recording placed, spread at most 0.2 km) | 57 |
| Date pairs of one observer: far (> 1 km), near (≤ 0.2 km), neither | 60, 85, 143 |
| Observers with a far pair, a near pair, both | 10, 8, 4 |

The stop rule needed 10 observers with a far pair; exactly 10 had one. Far date pairs lay further apart in time than
near ones: median 491 days (10% to 90%: 54 to 982) against 237 (17 to 609).

### Primary, secondary and named checks (checks uncorrected)

| Test | Observers, pairs | Far (> 1 km) | Near (≤ 0.2 km) | Near minus far |
| --- | --- | --- | --- | --- |
| **Primary and secondary**, chance 0.50 | far 10, 45; near 8, 28 | **0.807** (0.600 to 0.941), p 0.0004 | 0.881 (0.729 to 1.000), p 0.0002 | +0.074 (−0.155 to +0.324), 14 observers |
| 1. Both date pairs 30 to 730 days apart | far 8, 28; near 4, 6 | 0.726 (0.462 to 0.911), p 0.005 | 0.817 (0.500 to 1.000), p 0.002 | +0.091 (−0.246 to +0.457), 9 observers |
| 2. Same codec and rate in all four blocks | far 5, 4; near 6, 5 | not estimable (4 pairs; 0.85) | 0.933 (0.667 to 1.000), p 0.003 | not estimable (far arm 4 pairs; +0.083) |
| 3. Level of the quiet frames only | as primary | 0.770 (0.572 to 0.906), p 0.0002 | 0.697 (0.396 to 0.937), p 0.036 | −0.072 (−0.402 to +0.253) |

- **Check 1.** With both date gaps kept between 30 and 730 days, the far estimate fell from 0.807 to 0.726 and its
  interval reached below 0.5, on 8 observers. Near minus far barely moved (+0.091). So the longer gaps of the far
  pairs do not explain a near advantage, but part of the far match comes from pairs outside the band.
- **Check 2.** Too few far comparisons kept one format in all four blocks. This check cannot say whether a format
  change goes with a move.
- **Check 3.** The level of the quiet frames alone, which #77's 25 features leave out, matched the observer on far
  pairs at 0.770. It did no better on near pairs. A quiet-frame level that follows the account across places is
  consistent with the recording chain (phone gain, app processing), the person's habits (how they hold the phone,
  the kind of place they record in) or quiet cat sound below the YAMNet gate, such as purring. This check cannot
  separate them. A default location can still misclassify a pair from one room.

### Exploratory, chosen after seeing the result

[`experiments/inat_cat_place_explore.py`](../../experiments/inat_cat_place_explore.py), on this run's private
features. Written while the scored run was in progress; X3 was added after the result. These cannot change the verdict.

| Check | Observers, pairs | Estimate | 95% interval |
| --- | --- | --- | --- |
| X1. Far, only the 4 observers with both arms | 4, 6 | 0.688 | 0.482 to 0.879 |
| X1. Near, the same 4 observers | 4, 6 | 0.854 | 0.673 to 1.000 |
| X1. Near minus far, the same 4 observers | 4 | +0.166 | −0.122 to +0.519 |
| X2. Far, leaving one observer out (range over 10) | 9, 36 | 0.759 to 0.860 | |
| X2. Near, leaving one observer out (range over 8) | 7, 21 | 0.842 to 0.914 | |
| X3. Date pairs that keep one codec and rate in both blocks | | far 33 of 60, near 45 of 85 | |

On the same 4 observers, far pairs matched less well than near pairs (+0.17), with an interval that includes 0. No
single observer carries the far result (X2). About half of both far and near date pairs keep one file format (X3), so
moves do not go with format changes more often than staying does.

**Self-check.** The same script recounts far and near with plain loops, a separately written whitener, an
equirectangular distance in place of the haversine and its own place rules: far 0.8068 (10 observers, 45 pairs) and
near 0.8811 (8, 28), identical to the harness. The synthetic tests pass: a signature that follows the place gives
near well above far and far near 0.5; one that follows the observer gives both above 0.85; the stop rule fires. This
is a second implementation by the same agent, not an independent check.

## Conclusion

In open iNaturalist cat recordings, quiet background that YAMNet did not mark as cat or voice matched the same
observer account across dates also when the two dates were recorded more than 1 km apart: pairwise accuracy 0.807
(0.600 to 0.941; chance 0.50), 10 observers, p = 0.0004. The match persisted across reported locations. Phone, app and
upload chain, recording habits and quiet sound of the same cat could all contribute. This test cannot separate these. The plain level of the quiet frames alone matched far pairs at 0.770, which
is consistent with the recording chain, the person's habits or quiet cat sound.

Whether the place adds to the match is open. Near pairs matched at 0.881, and near minus far was +0.07 (−0.16 to
+0.32); on the 4 observers with both, +0.17 (−0.12 to +0.52). This is a finding about recordings and recorders,
not about cats. It says nothing about meaning, feelings or intent.

**Strongest surviving confounds.** (1) Quiet cat sound or its echo, from the same cat recorded at both places; #77's
checker found a stricter gate weakened the all-pairs match (0.602 on 10 observers). (2) Coordinates come from the
uploader; a wrong or default location could make a same-place pair look far. The independent checker's stricter far
arms (beyond 1 km plus both accuracies, or over 10 km) still matched. This reduces concern about imprecision. A wrong location
could still affect the result. (3) The far result rests on exactly 10
observers, and the date-gap band (check 1) left an interval that reaches below 0.5.

**Evidence strength: moderate for the frozen primary, weak for "place adds nothing".** One frozen primary test, with
its interval above 0.5 and p = 0.0004, no single observer carrying it, and an exact self-check recount. Against it:
exactly 10 observers, at the stop rule; check 1 falls to an interval that includes chance; check 2 is not estimable;
and near minus far is not determined.

**For the translator.** On uploads, a background control matched on place is not enough: recordings of one account
match across places. Background controls and held-out splits must be built by account (or device), with same-account
negatives, not only same-room negatives. Level normalization alone does not remove it: #77's features already leave
level out and still match, and the level alone matches too.

## Next test

Separate the recording chain from the cat. Score the far date pairs with the stricter gate of #77's checker (cat and
voice at most 0.05 in a frame's own YAMNet window and at most 0.1 in the windows 0.2 s before and after), beside the
harness gate thinned to the same frame count, as #87's named check 5 did for dogs. A fall to chance would motivate checks for leaked calls and for
other sound differences removed by the stricter gate. A surviving match would still need a listening check.

## Changes after independent check (2026-12-23)

A separate checker agent replayed head `dff033c` in its own worktree and venv. It read only the frozen plan and the
reproduction command first. Every value in the JSON matched its rerun, including the exploratory section. It
confirmed the plan commit came before the harness and the result. Decision: pass
([comment](https://github.com/lazarevtill/pets2human/pull/88#issuecomment-7979730558)). None of its findings touched
the reserved groups, the verdict or a number. This section lists what changed. The frozen plan above is unchanged.

1. **Denominator.** The table said "all 413 admitted files" and the SOURCES row "271 of 413 admitted sounds". The 271
   place-eligible sounds are out of the 415 distinct files and include the 2 undecodable ones: 269 of the 413
   decodable files are place-eligible. The table and the SOURCES row now say so. The code now also prints both
   denominators (`of_distinct_files` 415, `place_eligible_decodable` 269, `of_decodable` 413).
2. **Check 3 wording.** It said the far match of the quiet-frame level "points to the recording chain: phone gain,
   app processing or how the person holds the phone". That left out soft cat sound below the YAMNet gate, such as
   purring, and the kind of place the person records in. It now says the level is consistent with the recording
   chain, the person's habits or quiet cat sound. The Conclusion and the DISCOVERY_REVIEWS row changed the same way.
3. **Check 2 near minus far.** The table gave +0.083 (−0.333 to +0.600) as a number, but its far arm has only 4
   observer pairs and is not estimable. It is now marked not estimable. The cause was in the code: `difference` had
   no estimable flag. It now has one: false if either arm has fewer than 5 observer pairs, the same rule as the
   harness's swap test. It still draws the same bootstraps, so the random stream and every later number are
   unchanged. A new synthetic test covers it.
4. **Checker note (the checker's own exploratory script, not in this PR).** Positional accuracy up to 1 km is
   allowed and far starts at 1 km, so two "far" points could be one home with loose coordinates. Of the 60 far date
   pairs, 32 lie 1 to 3 km apart, 3 lie 3 to 10 km, 15 lie 10 to 100 km and 10 lie over 100 km. With the same
   shuffles, two stricter far arms still matched:
   - more than 1 km plus both blocks' accuracies, with accuracy present for every recording: 0.802 (0.591 to
     0.942), p = 0.0004, 10 observers, 47 far date pairs;
   - over 10 km apart: 0.855 (0.605 to 1.000), p = 0.001, 7 observers.

   Loose coordinates do not explain the far match. A wrong or default location still could. Quiet cat sound, the
   person, and the phone or app chain stay open. These arms were chosen after the result and cannot change the
   verdict.
5. **Records.** The status line, the role line, the Results note, the handoffs, LOG and DISCOVERY_REVIEWS rows and
   the PR body said the independent check was pending. They now cite it.

**Rerun.** From this revision, in the pinned harness venv, into a fresh private folder: the unchanged #77 harness
gave 0.7696 again, and every number of the place run and the exploratory script equals the `0309919` run. The only
JSON changes are the new denominator fields and the `estimable` flags on near minus far (false only for check 2).
`python -m unittest tests.test_inat_cat_place tests.test_inat_background_recorder` passes.

## Handoffs and track record

- Track ID: T-9 (README "Web recordings" finding; named next test of merged #77). Plan commit `eb4d070`; harness
  `0309919` (scored once). [PR #88](https://github.com/lazarevtill/pets2human/pull/88).
- Track owner's agent, data steward, analyst and first self-check: Claude Code (Opus 5.5), one agent in all four
  roles, for @lazarevtill. It froze the plan, checked the terms, digests and observation fields, wrote the harness
  and tests, scored once, ran the exploratory checks and the loop recount, and wrote the records.
- Independent checker: a separate checker agent, in its own worktree and venv, replayed head `dff033c` from the
  frozen plan and the reproduction command and got identical numbers. Decision: pass, with three text fixes and one
  suggested note ([comment](https://github.com/lazarevtill/pets2human/pull/88#issuecomment-7979730558)). All four
  were applied; see [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Unresolved: no human listened to the frames; the uploader's coordinates were not checked against anything.
- Reproduction, from the repository root of this branch, in a venv with
  [the harness requirements](../../experiments/inat_background_recorder_requirements.txt):
  `OMP_NUM_THREADS=2 python -m experiments.inat_cat_place CACHE_DIR YAMNET_DIR OUT_DIR` (about 3 minutes with 2
  processes), then `python -m experiments.inat_cat_place_explore CACHE_DIR OUT_DIR` and
  `python -m unittest tests.test_inat_cat_place tests.test_inat_background_recorder`. CACHE_DIR holds the private S88
  manifest, the 419 sounds and the two observation pages, checked against the pinned digests; YAMNET_DIR holds S65
  `yamnet.tflite`; OUT_DIR is a fresh private folder.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) (S88 use row), [discovery review](../../DISCOVERY_REVIEWS.md).
