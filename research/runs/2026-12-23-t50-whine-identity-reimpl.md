# Run: T-50 · does new code, written from #50's frozen plan alone, reproduce the puppy whine identity match?

- Status: **reproduced** under the frozen agreement rule. #50's own rule gives **supported within scope**.
  Scored once on 2026-12-23: 139 rows, 35 puppies, 2,346 comparisons, pairwise 0.9676 (0.9416 to
  0.9865), p = 0.001; #50 published 0.9676 (0.9417 to 0.9871). Plan frozen in `e268105`; code
  committed in `c207a96` before scoring; output committed in `9928f73` before #50's code or JSON
  were opened. Results start at [Results](#results-2026-12-23-scored-once). An independent check of
  head `e2db96e` passed ([comment](https://github.com/lazarevtill/pets2human/pull/98#issuecomment-7986307035)); see
  [Changes after independent check](#changes-after-independent-check-2026-12-23)
- Species and scope: dogs; the S68 table of 35 eight-week-old Beagle puppies, one row per puppy per
  day on four consecutive days. An independent reimplementation of
  [PR #50](https://github.com/lazarevtill/pets2human/pull/50) on the same data, not new data.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-check, one agent in all
  four roles. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: base `9c9343b` (origin/main); Python 3.13.13,
  numpy 2.4.6, standard library only otherwise (`zipfile` and `xml.etree` read the XLSX; no
  openpyxl); 2026-12-23;
  `python -I experiments/t50_whine_identity_reimpl.py DATABASE_XLSX OUT.json` (committed after this plan)
- Outputs: [scored output](2026-12-23-t50-whine-identity-reimpl.json), SHA-256
  `c8679ee61281b72a605040fbb919bdaa7ee0900f340a4e9d2cb363473d24bdc4`;
  [exploratory comparison](2026-12-23-t50-whine-identity-reimpl-compare.json), SHA-256
  `0d5a3b42a12f1b525ab81838a3beae51d79907332e2319797e9d2df741c3473e`. Aggregates only
- Dataset source, pinned version and permitted use: Philippe, Massenet and Reby, Zenodo
  [10.5281/zenodo.19050512](https://doi.org/10.5281/zenodo.19050512), `database.xlsx`, 92,070 bytes,
  SHA-256 `2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f`, MD5
  `ed6ddecd8f5dd34a368ce127aea30293`. Both digests and the size checked on 2026-12-23 against
  #50's plan and the shared cache record. The harness checks the SHA-256 and stops otherwise.
  Terms: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), recorded as
  [S68](../../SOURCES.md#source-ledger) by PR #50. It allows analysis and adaptation with credit.
- Creator, collection and annotation credits, source and terms links, changes: Romane Philippe,
  Mathilde Massenet and David Reby (table); preprint by Philippe, Le-Bourdiec-Shaffii, Kaltsatos,
  Reby and Massenet, [bioRxiv 10.64898/2026.04.02.715714](https://doi.org/10.64898/2026.04.02.715714).
  The recordings, measures and labels are theirs. Changes: rows read locally, features centred,
  scaled, clipped and averaged per puppy, reduced to aggregate accuracies.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  all 140 rows of the one sheet are read; the columns used are `identity`, `mother_name`, `day`,
  `condition`, the three behaviour columns and the nine acoustic columns named below. Non-commercial
  research. No audio exists or is requested; no new recordings, contact or playback. Published:
  counts, accuracies, intervals and p-values overall, per fold and per numbered litter, and original
  code. Not published: mother names, puppy codes, file names, dates, per-row values or per-puppy output.
- Documented basis for each step and any unresolved gap: the S68 entry (CC BY 4.0) covers this use,
  the same use #50 made of the same file. No new source ID is needed; the reserved IDs S360, S361
  and S362 stay unused. No gap known.
- Labels and meaning: `condition` is the calming treatment of that day (a situation label), `day`
  is the test day, `identity` is the authors' puppy code and `mother_name` the litter. The
  behaviour columns count and time whines (vocal events). A match says which recording belongs to
  which puppy. It says nothing about what a whine means or how a puppy feels.

## How the plan was read (blinding)

The new code is written from one text only, #50's plan commit, saved in a private scratch folder:

```sh
git show 19b16fb:research/runs/2026-12-22-ext-puppy-whine-identity.md > "$S/plan50.md"   # whole file, no Results yet
shasum -a 256 "$S/plan50.md"
# cfbc07d475e9b486f6aae9f0f579933e5ce16133de8249411ce7d11b06d9a418  plan50.md
```

**Not opened before this run's output is committed:** `experiments/puppy_whine_identity*.py`, its
requirements file, `tests/test_puppy_whine_identity.py`, #50's JSON outputs
(`research/runs/2026-12-22-ext-puppy-whine-identity*.json`), the Results and later sections of
#50's record on main, and any code or record of [PR #82](https://github.com/lazarevtill/pets2human/pull/82).
The new code imports none of them.

**Not blind to the target.** The task text gave #50's headline: pairwise 0.9676, puppy-bootstrap
interval about 0.94 to 0.99, top-1 0.4604 (64 of 139), within-litter (S2) about 0.94, verdict
"supported within scope", and about 2,346 fold × pair comparisons. It also listed the keys E1 to
E5 of #50's exploratory JSON (E5 is body weight). While checking records this agent also saw
the T-50 rows of LOG.md and DISCOVERY_REVIEWS.md (0.968, 0.942 to 0.987, p = 0.001, within litters
0.937), the README discovery line (97%, 94% within litters), #50's SOURCES.md use-log row (140 rows
read, 139 scored) and the PR list titles of #50 and #82. The blinding is to code and detailed
results, not to the headline.

**Data already inspected for this plan.** Digests and size of `database.xlsx`. A schema check by
the new reader (sheet one): 140 data rows, 52 columns, and the header names. It confirmed the
columns `identity`, `puppy_identity`, `mother_name`, `day`, `condition`, `code_condition` and every
feature column named below. No cell value of any data row was printed or summarised.

## Question

[PR #50](https://github.com/lazarevtill/pets2human/pull/50) took one day out and matched each
puppy's whine summary on that day to its other three days. It found 0.968 pairwise accuracy
(chance 0.5) and called it "supported within scope". The README discovery "matching puppies across
days" rests on it, and [PR #82](https://github.com/lazarevtill/pets2human/pull/82) imports its
loader. Only its own agent has replayed it.

**Can new code, written only from #50's frozen plan text, reproduce #50's eligibility counts,
primary pairwise accuracy, interval and verdict, and its secondaries S1 to S3, C1 and R1?**

**Claim under test:** #50's result does not depend on choices its plan text leaves unstated.

## Eligibility (from #50's plan, with every unstated detail fixed here)

1. **File.** SHA-256 must match. The first sheet is read. A row is a data row if any cell is
   non-empty. Expected: 140 rows. Values are read as stored: numbers as floats, text as text.
2. **Puppy** = `identity`, **litter** = `mother_name`, **day** = `day` (must be 1 to 4),
   **condition** = `condition` (must be one of 4 values). Each puppy must have exactly one row per
   day; otherwise the run stops. Expected: 35 puppies, 7 litters, sizes 1, 1, 6, 6, 7, 7, 7.
3. **Present** = the cell holds a finite number, or text that parses as one. Anything else
   (empty, `NA`, other text) is missing.
4. **Eligible row:** `nbr_wh` > 0 and all 12 features below present. Expected: **139 rows**, all
   35 puppies with at least 3 eligible days.
5. **Numbering.** Litters are numbered by size, largest first; a tie is broken by the private
   mother name in sorted order. Puppies are numbered by litter, then by private code in sorted order.
   Only these numbers leave the private run.

## Features (as #50's plan)

- **Acoustic arm (primary), 8:** `average_dur_wh`, `mean_pitch_vr`, `std_deviation_vr`,
  `jitter_local`, `shimmer_local`, `mean_harmonics_to_noise`, `entropy_mean`, `prop_wh_nlp`.
- **Behaviour arm (C1), 3:** `nbr_wh`, `dur_wh`, `lat_first_wh`.
- **With intensity (R1), 9:** the acoustic arm plus `mean_intensity_dB`.
- `pitch_setting_min` and `pitch_setting_max` are never read.

## Normalization (primary reading)

Separately for each feature, on the 139 eligible rows: subtract the mean of the eligible rows in
the same day × condition cell; divide by the population SD (ddof 0) of all 139 centred values of
that feature; clip to [−3, 3]. No labels are used, so the normalized table is computed once and
reused by every null draw.

## Primary test (as #50's plan)

- **Folds:** held-out day d = 1 to 4.
- **Centroid** of puppy i = mean of its eligible normalized rows on the other three days (3 rows,
  or 2 if one of them is not eligible).
- **Test vector** = its eligible normalized row on day d; none if that row is not eligible.
- **Pairs:** every unordered pair i < j where both have a test vector and a centroid in that fold.
  Expected: 595 pairs in three folds and 561 in the fold with the ineligible row, **2,346 in all**.
- **Swap rule:** with D(a, b) the squared Euclidean distance, the pair scores 1 if
  `D(t_i, c_i) + D(t_j, c_j) < D(t_i, c_j) + D(t_j, c_i)`, 0.5 if the two sums are exactly equal in
  floating point, else 0.
- **Pairwise accuracy** = mean of the 2,346 outcomes, pooled over folds. Chance 0.5.
- **Null:** `numpy.random.default_rng(20261222)`. For each of 1,000 draws, for day 1, 2, 3, 4 in
  turn, `rng.permutation` reassigns the puppy labels among that day's eligible rows. The statistic
  is recomputed on the relabelled table. p = (1 + draws ≥ observed) / 1,001, one-sided. The same
  1,000 relabellings serve every arm and S1, S3, C1, C2, R1 and R2.
- **Interval:** `numpy.random.default_rng(20261223)`, 2,000 draws of 35 puppies with replacement
  (`rng.integers(0, 35, 35)`), multiplicity m. Statistic = Σ m_i m_j S_ij / Σ m_i m_j N_ij over
  pairs of distinct puppies, where S_ij is the sum of the pair's stored outcomes over folds and N_ij
  their number. This averages the stored outcomes over all pairs of draws that are distinct
  puppies, each fold × pair weighted once. Percentile 95% interval (`numpy.percentile`, linear).
  The same 2,000 draws serve every arm.

## Decision rule (#50's rule, applied to this run's numbers)

- Supported within scope: p < 0.05 and lower bound > 0.5.
- Otherwise contradicted if the upper bound is also below 0.6, else inconclusive.
- Wording limits: S2 with p ≥ 0.05 or lower bound ≤ 0.5 → "puppy or litter profile"; C2 with
  p ≥ 0.05 → "an arousal-linked profile is not excluded".

## Secondaries and controls (as #50's plan, details fixed here)

- **S1 Top-1:** each of the 139 eligible held-out rows goes to the nearest centroid among the
  puppies scored in that fold (those with a test vector and a centroid). A tie for nearest gives
  1/k credit when the true puppy is among the k tied. Top-1 = credit / 139. Chance = mean of
  1 / candidates (about 0.029). Same null draws.
- **S2 within litter:** the swap rule on pairs from the same litter (5 litters, 93 pairs per fold
  when complete). Own null: `numpy.random.default_rng(20261224)`, 1,000 draws; for each litter in
  numbered order and each day 1 to 4, `rng.permutation` reassigns labels among that litter's
  eligible rows on that day. Interval from the primary bootstrap draws, within-litter pairs only.
- **S3 between litters:** the swap rule on pairs from different litters. Primary null and
  bootstrap draws.
- **C1 behaviour arm:** the swap rule on the 3 behaviour features, normalized the same way.
  Also acoustic minus behaviour, with a paired interval from the same bootstrap draws.
- **C2 acoustic after behaviour:** each normalized acoustic feature is replaced by its residual
  from an ordinary least-squares fit (`numpy.linalg.lstsq`) on an intercept and the 3 normalized
  behaviour features, over the 139 eligible rows, no labels; then divided by the residual's
  population SD. No second clip. Primary null and bootstrap.
- **R1 with intensity:** the 9-feature arm. Primary null and bootstrap.
- **R2 additive removal:** for each acoustic feature, the raw values minus their least-squares fit
  on an intercept, three day indicators and three condition indicators (`numpy.linalg.lstsq`,
  139 rows, no labels); then divided by the population SD and clipped to [−3, 3] as in the primary.
  Primary null and bootstrap.

C2 and R2 are label-free linear residuals, not predictive models. If a local training guard blocks
them, they are reported as not run, and the guard is not bypassed.

## Edge readings, named before scoring

Each reading changes one detail of the primary reading. Each is reported on the primary statistic
(and V9 on top-1). None changes the verdict, which uses the primary reading only.

| ID | Detail the plan text leaves open | Primary reading | Alternative scored |
| --- | --- | --- | --- |
| V1 | SD per feature or pooled | per feature | one SD over all centred values of the arm |
| V2 | SD denominator | ddof 0 | ddof 1 |
| V3 | clipping | clip z at ±3 | no clip |
| V4 | scale after clipping | none | clip, then rescale each feature to unit SD |
| V5 | ties | exact equality counts 0.5 | sums within 1e-9 relative count 0.5 |
| V6 | centroid from 2 rows | used | puppy left out of that fold |
| V7 | averaging over folds | pooled over 2,346 outcomes | mean of the four fold accuracies |
| V8 | bootstrap weighting | each fold × pair once | each puppy pair once (its mean over folds) |
| V9 | top-1 candidates | puppies scored in the fold | every puppy with a centroid |
| V10 | cell means | eligible rows only | all rows with that feature present |

## Comparison with #50 and the falsifier

Reference values: #50's published numbers, read only after this run's output is committed.

**Reproduced** if all three hold:

1. Eligibility counts equal #50's: 139 eligible rows, 35 puppies, 2,346 fold × pair comparisons.
2. Primary pairwise accuracy within 0.005 of #50's 0.9676.
3. The same verdict under #50's rule: supported within scope.

**Falsifier:** any one fails. Then the result is *not reproduced*, and the code comparison names
the choice that differs.

Secondaries (S1 to S3, C1, R1, also C2 and R2): each counts as reproduced if it lies within 0.01
of #50's value and falls on the same side of p = 0.05 and of a lower bound of 0.5; S1 should equal
64 of 139 exactly. If the primary is reproduced but a secondary is not, the label is "reproduced
in the primary; secondary X differs". Interval bounds are expected within 0.01 of #50's. p-values
may differ by draw noise only.

**Forecast:** reproduced. Primary within 0.002 of 0.9676; top-1 64 of 139.

## After the output is committed (exploratory)

Read #50's code, test, JSON and results, and #82's loader use and records. Compare every number;
trace any difference to a code choice. Compare this loader's eligible-row counts with #82's
inputs. All of this is labelled exploratory.

## Resources and stop

Under a minute on two threads. One scoring run. If the code fails, it is fixed and rerun without
any change to this plan, and the fix is recorded.

## Results (2026-12-23, scored once)

One run of `c207a96` on the S68 table took 3 seconds. Its output was committed in `9928f73`. The #50
columns below were filled in only after that commit. Nothing in the plan above changed, except the
status line and a new outputs line at the top, and the handoffs section, which moved to the end.

**Eligibility.** 140 rows, 139 eligible, 35 puppies, 7 litters of 7, 7, 7, 6, 6, 1 and 1. The
dropped row has `nbr_wh` = 0. It is on day 1, so one puppy has 3 eligible days and 34 have 4.
Eligible rows per day × condition (BOTH, CONTROL, HARNESS, PHEROMONE): day 1 4, 11, 11, 8; day 2
8, 9, 10, 8; day 3 10, 5, 9, 11; day 4 12, 10, 5, 8. Comparisons: 561 on day 1 and 595 on each
other day, **2,346** in all. No pair was tied.

| Test | This run | 95% interval | p | #50 | #50 interval |
| --- | --- | --- | --- | --- | --- |
| **Primary: acoustic, all pairs** | **0.9676** | **0.9416 to 0.9865** | **0.001** | **0.9676** | **0.9417 to 0.9871** |
| S1 top-1 (64 of 139; chance 0.029) | 0.4604 | not planned | 0.001 | 0.4604 | |
| S2 within litter (367 comparisons) | 0.9373 | 0.8666 to 0.9845 | 0.001 (litter-day shuffle) | 0.9373 | 0.861 to 0.9845 |
| S3 between litters (1,979 comparisons) | 0.9732 | 0.9483 to 0.9902 | 0.001 | 0.9732 | 0.9493 to 0.9914 |
| C1 behaviour only | 0.7737 | 0.6960 to 0.8442 | 0.001 | 0.7737 | 0.6916 to 0.8456 |
| C1 acoustic minus behaviour | +0.1939 | +0.1233 to +0.2689 | | +0.1939 | +0.1213 to +0.2709 |
| C2 acoustic after behaviour | 0.9348 | 0.8958 to 0.9650 | 0.001 | 0.9348 | 0.8971 to 0.9671 |
| R1 with intensity | 0.9727 | 0.9467 to 0.9892 | 0.001 | 0.9727 | 0.9474 to 0.9898 |
| R2 additive removal | 0.9842 | 0.9693 to 0.9952 | 0.001 | 0.9842 | 0.9697 to 0.9956 |

- Per held-out day: 0.9376, 0.9798, 0.9815 and 0.9697, the same as #50.
- p = 0.001 is the floor for 1,000 draws. The primary null had mean 0.499 and maximum 0.637.
- Per numbered litter, within-litter accuracy was 0.85, 0.95, 0.96, 0.97 and 0.98 (sorted), the
  same values #50 reports in its exploratory E3.

**Verdict under the agreement rule: reproduced.** The counts are equal (139, 35, 2,346). The
primary accuracy differs by 0.0000, below the 0.005 limit. #50's rule gives the same verdict,
supported within scope. Every secondary also reproduced: each point estimate equals #50's to four
decimals; interval bounds differ by at most 0.0056 (the S2 lower bound); every p that both runs
report is 0.001. The wording limits come out the same: within-litter pairs pass, so the claim is an individual
profile, and C2 passes, so a linear arousal-level link does not explain it. The forecast was right.

### Edge readings (named before scoring)

| ID | Alternative | Primary statistic | Change |
| --- | --- | --- | --- |
| V1 | one pooled SD | 0.8734 | −0.0942 |
| V2 | SD with ddof 1 | 0.9676 | 0 |
| V3 | no clip | 0.9650 | −0.0026 |
| V4 | clip, then rescale | 0.9638 | −0.0038 |
| V5 | ties within 1e-9 | 0.9676 (0 ties) | 0 |
| V6 | drop 2-row centroids | 0.9661 (2,244 comparisons) | −0.0015 |
| V7 | mean of fold accuracies | 0.9672 | −0.0004 |
| V8 | pair-weighted bootstrap | interval 0.9423 to 0.9866 | bounds within 0.001 |
| V9 | top-1 among all 35 centroids | 64 of 139 (chance 0.0286) | 0 |
| V10 | cell means over all rows with a value | 0.9685 | +0.0009 |

Only V1 moves the score by more than 0.004. #50's plan says "for each feature", which is the
primary reading here. So the one choice that matters is one the plan text settles.

## Comparison with #50 and #82 (exploratory, after the output commit)

Everything in this section was decided and run after `9928f73`. It cannot change the verdict.

**Read after the output commit:** #50's code, check script, exploratory script, requirements, test,
both JSON files and its Results and later sections; #82's code and JSON (branch head `c3c2dd3`).

**Code choices.** #50's code makes the same choice as this run's primary reading on all ten edge
readings. Small differences that change no number here:

- Eligibility. #50 tests `is not None` and a truthy `nbr_wh`. This run requires a finite number and
  `nbr_wh` > 0. Both keep the same 139 rows.
- Litter order. #50 breaks ties between litters of equal size by their sorted puppy codes; this run
  uses the mother name. Only litter labels change, no statistic.
- Draws. #50 runs the day null, the litter null and the bootstrap from one generator in turn. This
  run uses three seeds. That is why interval bounds differ in the third decimal. #50 also counts null
  draws within 1e-12 of the observed value; no draw came close.
- Top-1 ties. #50 takes the first nearest centroid. No tie occurred, so both give 64 of 139.

**Loader check** (`experiments/t50_whine_identity_reimpl_compare.py`, run with #50's pinned
openpyxl 3.1.5 and numpy 2.4.6 in a private venv). The standard-library reader and openpyxl agree on
all 2,240 cells compared (140 rows × 16 columns used). Both rules keep the same 139 rows in the same
order with the same values. #50's normalization functions applied to #50's loaded arrays equal this
run's arrays: maximum difference 0 for the acoustic, behaviour, intensity and C2 arms, and 5e−15
for R2.

**Replay of #50's own code.** `python -m experiments.puppy_whine_identity` with #50's pinned packages
gave a byte-identical JSON (SHA-256 `effa6d2a…`, as #50 records) in 8 seconds.

**#82's inputs.** #82 imports #50's `load` and `by_cell`. This loader matches both exactly, so #82's
139 rows and normalized features are confirmed. Recounted from this loader, #82's comparisons per
condition pair (595, 595, 561, 595, 561 and 561) and its puppies by day gap for all six condition
pairs are equal to #82's JSON. This checks #82's inputs only, not its scoring or its question.

**A small correction to #50's data audit.** #50's plan says the row with `nbr_wh` = 0 has "no
acoustic values". Two of its acoustic cells are filled (`average_dur_wh` and `prop_wh_nlp`), as are
`nbr_wh` and `dur_wh`. With no whines, these are not measurements. The row is dropped by `nbr_wh` = 0
either way, so no planned number changes. Only V10 uses those cells (+0.0009).

**V1 in more detail.** With one pooled SD, mean f0 and f0 SD carry 81% and 18% of the pooled
variance, so the match becomes mostly a pitch match: 0.873 (0.824 to 0.916), p = 0.001, with the
same null and bootstrap seeds. The verdict would hold. The size of the match depends on scaling each
feature separately.

**Copies.** A local guard flagged the score as possibly too good, so copies were counted. No two
eligible rows share all eight acoustic values. Within a puppy across days, one single value repeats
(NLP share, once). Between puppies, 15 single values repeat, 9 of them jitter values, which are
stored with about three significant digits. This agrees with #50's E4. A copied row cannot explain
the match.

## Interpretation and limits

- **What this shows.** #50's numbers follow from its plan text. New code, written from the plan
  alone, made the same choices and got every planned number to four decimals. #50's committed JSON
  also replays byte for byte from its own code. The README finding "matching puppies across days"
  and #82's inputs rest on reproducible arithmetic.
- **What it does not show.** This is the same table, not new puppies. Anything in the table itself
  carries over: the authors measured each recording knowing the puppy, microphone placement per
  puppy is not recorded, and each row averages hundreds of whines. It is not a replication.
- **Arousal.** C2 removes only a linear link to the three measured behaviour columns. A nonlinear
  link, or arousal that these columns do not measure, is still possible and is not excluded here.
- **Blinding.** The analyst knew the headline numbers, the top-1 count and the within-litter value
  before writing code. It was blind to #50's code and detailed results only. Agent and analyst
  family are the same as #50's (Claude Code, Opus 5.5).
- **Plan text.** #50's plan was specific. Of ten open details named in advance, only the scaling
  choice changes the score by more than 0.004, and the text states it.
- **Meaning.** A match says which recording belongs to which puppy. It says nothing about what a
  whine means. It is not a translation.

**Evidence strength:** strong for the narrow claim of computational reproducibility from the plan
text: equal counts, every planned point estimate equal to four decimals, intervals within 0.006,
ten edge readings named before scoring, and a cell-level loader check. It adds no biological
evidence beyond #50: same data, an analyst who knew the headline, and the same agent family.

## One next discriminating test

Does the profile last across weeks of age, on other puppies? S22 (Massenet and coauthors) covers
Beagle puppies at several ages. A match near 0.5 across weeks, against a high match within an age,
would make this a short-term state, not a lasting voice. Missing input: a licence for S22's tables
(OSF `qfdup` states none; a maintainer decision or the authors' licence is needed). Until then,
T-50 has no new-data test in this loop.

## Reproduction

```sh
# database.xlsx from https://doi.org/10.5281/zenodo.19050512 (SHA-256 2efd361b…), kept outside Git
python -I experiments/t50_whine_identity_reimpl.py DATABASE_XLSX research/runs/2026-12-23-t50-whine-identity-reimpl.json
# Python 3.13.13, numpy 2.4.6; about 3 s; byte-identical on rerun (SHA-256 c8679ee6…)

# exploratory comparison, with #50's pinned packages
uv venv --python 3.13 venv && uv pip install --python venv/bin/python -r experiments/puppy_whine_identity_requirements.txt
venv/bin/python -I experiments/t50_whine_identity_reimpl_compare.py DATABASE_XLSX research/runs/2026-12-23-t50-whine-identity-reimpl-compare.json
venv/bin/python -m experiments.puppy_whine_identity DATABASE_XLSX   # #50's replay, SHA-256 effa6d2a…

python -m unittest tests.test_t50_whine_identity_reimpl
```

The reader refuses any file whose SHA-256 differs from the frozen one.

## Changes after independent check (2026-12-23)

A separate checker agent checked head `e2db96e` and passed it
([comment](https://github.com/lazarevtill/pets2human/pull/98#issuecomment-7986307035)). It reran both outputs byte for byte, replayed #50's
code byte for byte, ran 495 tests and wrote its own route (openpyxl reader, swap rule in dot-product
form), which gave the same numbers. Its own exploratory checks, with nothing fitted, found no unstated
choice the result depends on: no centring 0.9719; centring within day only 0.9727; without both pitch
features 0.9292; with only the three features not from the pitch tracker 0.9105.

It raised two small wording points. Both are fixed. A maintainer comment is also addressed.

- **PR body, edge readings.** It said "Eight stay within 0.004 of the primary". That was wrong.
  Besides V1, all nine other readings stay within 0.004: seven on the primary statistic (V2 to V7
  and V10), V8 on the interval and V9 on top-1. The PR body now says so. The edge-reading table and
  "Only V1 moves the score by more than 0.004" above were already right. The frozen plan line "Each
  is reported on the primary statistic (and V9 on top-1)" leaves out that V8, a bootstrap choice, is
  reported on the interval. The plan text is kept as frozen.
- **LOG.md and DISCOVERY_REVIEWS.md rows.** They said only the pooled SD "moved the score". V3 and
  V4 moved it by −0.0026 and −0.0038. Both rows now say "by more than 0.004", the form used here.
- **Arousal (maintainer comment).** C2 is a linear residual on measured behaviour. A new limit says
  that a nonlinear or unmeasured arousal effect is not excluded. The Results wording, "a linear
  arousal-level link does not explain it", is unchanged.
- **Pending check.** The status line, the handoffs below, the LOG.md and DISCOVERY_REVIEWS.md rows
  and the PR body now cite the check. The plan header's "replays the PR afterwards" is frozen plan
  text and stays.

**Rerun.** No code, number or verdict changed. The scoring command, rerun after these edits, gave
SHA-256 `c8679ee6…bdc4` again, and the comparison gave `0d5a3b42…3473e` again.
`python -m unittest discover -s tests`: 495 tests, OK, 1 unrelated skip. The SOURCES.md row was
checked and needed no change: there are no new inputs, and the checker found it accurate.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-50; parent
  [PR #50](https://github.com/lazarevtill/pets2human/pull/50) (plan `19b16fb`); plan `e268105`, code
  `c207a96`, output `9928f73`; [PR #98](https://github.com/lazarevtill/pets2human/pull/98)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill filled owner,
  data steward, analyst and first self-check. Role overlap: all four by one agent. A separate checker
  agent checked head `e2db96e` and passed it ([comment](https://github.com/lazarevtill/pets2human/pull/98#issuecomment-7986307035))
- Output from each role and unresolved responsibility: steward, digests, terms and the schema check;
  analyst, the scored output and the exploratory comparison; self-check, a byte-identical rerun of
  both outputs; checker, a byte-identical replay, its own code route and rival checks (pass).
  Open: maintainer review
- Independent replay or self-check: this PR is an independent reimplementation of #50 on the same data
  (new reader, new code, blind to #50's code). Its own result was self-checked, then independently
  checked (pass). No fresh-data replication
- Links: [LOG.md](../../LOG.md#contributions), [SOURCES.md](../../SOURCES.md#use-log) (S68),
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md); no discovery changed
