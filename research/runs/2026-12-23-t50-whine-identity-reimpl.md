# Run: T-50 · does new code, written from #50's frozen plan alone, reproduce the puppy whine identity match?

- Status: **proposed** (this commit freezes the plan; nothing has been scored)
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-50; parent
  [PR #50](https://github.com/lazarevtill/pets2human/pull/50) (plan commit `19b16fb`); this commit;
  draft PR to follow
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill fills
  owner, steward, analyst and first self-check. An independent checker agent replays afterwards
- Output from each role and unresolved responsibility: plan only
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with the results
