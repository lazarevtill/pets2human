# Run: does a puppy's whine profile match across the two recording rooms as well as within one room?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dogs; 35 eight-week-old Beagle puppies from 7 litters in one published table (S68).
  One 10-minute separation recording per puppy per day, four consecutive days, one condition per day.
  Per-recording summaries only. No audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first self-checker. A separately started checker agent
  replays the PR afterwards.
- Repository commit, runtime version, date, command: branched from `9c9343b` (origin/main); Python 3.13 with
  the pins in `experiments/puppy_whine_identity_requirements.txt` (numpy 2.4.6, openpyxl 3.1.5,
  et-xmlfile 2.0.0); 2026-12-23; command: `python -m experiments.puppy_whine_room_split DATABASE_XLSX`
  (written after this commit).
- Track ID: T-50 (parent [PR #50](https://github.com/lazarevtill/pets2human/pull/50)). Loop cycle 1, test c01-T1.

## Question

In S68 the PHEROMONE and BOTH sessions were recorded in one room, and the CONTROL and HARNESS sessions in
another. T-50 matched a puppy's whine summary across days and conditions, but never split the match by
room. Does the match hold as well between two rows from different rooms (harness the same) as between two
rows from the same room (harness different)?

Room and pheromone are fully confounded by design. Every room contrast here is a room-or-pheromone contrast.
This is a confound check of the README finding "Matching puppies across days". It does not ask what a
whine means. It does not test the calming treatments.

## Why it matters

A translator must know whether a recognisable vocal profile belongs to the animal or to the place where it
was recorded. If the match holds across rooms, the identity claim gets stronger. If it drops, the README
wording must name room-or-pheromone as part of the signal.

## What is known, and what is new

| Prior work | Result | What it leaves open |
| --- | --- | --- |
| [T-50, PR #50](https://github.com/lazarevtill/pets2human/pull/50) | Held-out day against a centroid of the puppy's other days: 0.968 (0.942 to 0.987); within litter 0.937; behaviour only 0.774 | The three other days were pooled; rooms were never separated |
| [PR #54](https://github.com/lazarevtill/pets2human/pull/54) (draft, blocked) | Shimmer about 1.56 points lower with pheromone-or-room; a harness f0 drop on average | Tests treatment effects on means, not identity |

New here: the same match, split by which factor changes between the two rows. No PR or branch splits the
puppy identity match by room or by condition pair (checked with `gh pr list --state all --limit 300` and
`git ls-remote --heads origin` on 2026-12-23). The other agent in this loop works on D01 collar microphones
([#81](https://github.com/lazarevtill/pets2human/pull/81)), on different data.

## Source and terms (data steward)

- S68: Romane Philippe, Mathilde Massenet and David Reby, *Vocal Signatures of Stress Relief*, Zenodo
  2026-03-16, [10.5281/zenodo.19050512](https://doi.org/10.5281/zenodo.19050512), `database.xlsx`,
  92,070 bytes, SHA-256 `2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f` (checked on the
  shared read-only cache copy on 2026-12-23). The loader refuses any other file.
- Terms: the Zenodo record states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S68 is already
  in the SOURCES.md ledger, used by T-50 and #54. This use is local, non-commercial analysis of the
  per-recording table, with credit. No new source ID is needed.
- Room assignment: the S68 preprint (Philippe, Le-Bourdiec-Shaffii, Kaltsatos, Reby and Massenet, bioRxiv
  [10.64898/2026.04.02.715714](https://doi.org/10.64898/2026.04.02.715714), CC BY 4.0) says two separate
  rooms were used to limit pheromone contamination: one for *pheromone* and *both*, one for *control* and
  *harness*, each "identically configured". Whines were recorded in a crate with a directional microphone
  about 20 cm from the puppy's mouth. Checked on 2026-12-23 through a page summary of the full text.
- Funding: CEVA Santé Animale, which sells the tested products, funded the study; two authors work there.
- Public outputs: original code and aggregate accuracies and intervals only. No puppy codes, mother names,
  file names, dates or per-row values in Git, JSON or the PR. Litters are numbered by size, as in T-50.

## Data already inspected before this plan

- By the loop scout: the T-50 record, its JSON and its exploratory JSON (numbers quoted above, per-held-out-day
  0.938 to 0.982, column names, rows per day × condition), and #54's draft record (shimmer and f0 results,
  the room confound statement). The scout did not open `database.xlsx`.
- By me: the same T-50 record and code, the #54 room lines, the preprint room paragraph, the cache SHA-256.
- A structure-only audit of `database.xlsx` through T-50's loader (private script, counts only; no acoustic or
  behaviour value was printed or summarised):
  - 139 eligible rows, 35 puppies; one BOTH row (day 1) has no whines and is dropped, as in T-50.
  - Rows per day × condition (day 1 to 4): BOTH 4, 8, 10, 12; CONTROL 11, 9, 5, 10; HARNESS 11, 10, 9, 5;
    PHEROMONE 8, 8, 11, 8.
  - Puppies with both rows, and per-puppy |day difference| 1 / 2 / 3, per condition pair:

    | Condition pair | Stratum | Puppies | Puppy pairs | Gap 1 / 2 / 3 |
    | --- | --- | --- | --- | --- |
    | CONTROL, PHEROMONE | A | 35 | 595 | 19 / 10 / 6 |
    | HARNESS, BOTH | A | 34 | 561 | 20 / 10 / 4 |
    | CONTROL, HARNESS | B | 35 | 595 | 18 / 11 / 6 |
    | PHEROMONE, BOTH | B | 34 | 561 | 20 / 10 / 4 |
    | CONTROL, BOTH | D | 34 | 561 | 12 / 14 / 8 |
    | HARNESS, PHEROMONE | D | 35 | 595 | 15 / 14 / 6 |

  - Mean per-puppy gap: A 1.58, B 1.59, D 1.81. Litter sizes 7, 7, 7, 6, 6, 1, 1.
- No score of any kind has been computed on any split by room or condition pair.

## Eligibility and units

- Rows: T-50's 139 eligible rows (`nbr_wh` > 0 and all acoustic, behaviour and intensity values present).
- Unit of analysis: the puppy. Puppy pairs are the comparisons; puppies (and, as a check, litters) are
  resampled for intervals.
- Labels used: `identity` (puppy), `day`, `condition`, `mother_name` (litter, as a number only).
  Room is derived from condition: PHEROMONE and BOTH in room P; CONTROL and HARNESS in room N.
  Condition is a situation label set by the experimenters, not a vocal event or an inferred state.

## Features and normalisation (unchanged from T-50)

- Acoustic arm (primary), T-50's 8 features: `average_dur_wh`, `mean_pitch_vr`, `std_deviation_vr`,
  `jitter_local`, `shimmer_local`, `mean_harmonics_to_noise`, `entropy_mean`, `prop_wh_nlp`.
- Behaviour arm (baseline): `nbr_wh`, `dur_wh`, `lat_first_wh`.
- Each feature: subtract its day × condition cell mean, divide by the SD of all centred values, clip to ±3
  (T-50's `by_cell`, on all 139 rows). This uses no puppy labels. It removes the mean room-or-pheromone and
  harness shifts, so only each puppy's deviation from its cell is compared.

## Comparison

For a condition pair (X, Y), take every puppy with an eligible row under both. Call its X row *a* and its Y
row *b*. For every pair of such puppies *i*, *j*, the match is correct if

`|a_i − b_i|² + |a_j − b_j|² < |a_i − b_j|² + |a_j − b_i|²`

Equal sides count 0.5. This is T-9's and T-50's swap rule, here with single rows and no centroid. Nothing is
fitted or tuned.

Strata (pooled over their two condition pairs; accuracy = sum of outcomes / number of comparisons):

- **A, room differs, harness the same:** (CONTROL, PHEROMONE) and (HARNESS, BOTH). 1,156 comparisons.
- **B, room the same, harness differs:** (CONTROL, HARNESS) and (PHEROMONE, BOTH). 1,156 comparisons.
- **D, both differ:** (CONTROL, BOTH) and (HARNESS, PHEROMONE). Reported only.

There is no pair where neither factor differs, because each puppy has one row per condition. So B is the
reference, not a no-change baseline: delta compares the cost of a room-or-pheromone change with the cost of a
harness change.

## Primary test and metrics

- **acc(A)** against chance 0.5.
- **delta = acc(B) − acc(A)**. Positive means the match is weaker across rooms than within a room.
- **Null for acc(A):** puppy labels shuffled within each day × condition cell, 1,000 draws. One-sided
  p = (1 + draws ≥ observed) / 1,001. This is a stricter form of the outline's "within day" shuffle: it keeps
  one row per puppy per condition and each puppy's day gaps, which the condition-pair comparison needs.
  A plain within-day shuffle would give some labels two rows of one condition and none of another.
- **Intervals:** puppy-cluster bootstrap, 2,000 draws, percentile 95%. Each draw resamples the 35 puppies;
  every pair of distinct draws counts once per copy (T-50's `bootstrap`). acc(A), acc(B) and delta use the
  same draws.
- **Seed:** `20261223`, one generator, used in this order: null draws, puppy bootstrap, litter bootstrap.

## Decision rule (frozen; checked in this order)

1. **Falsifier met** if the delta interval's lower end is above 0. Then room-or-pheromone carries part of
   T-50's match, beyond what a harness change does, and the README puppy finding must be qualified. The size
   of delta is reported with it.
2. **Supported ("the match carries across rooms")** if acc(A) has p < 0.05 and a lower 95% bound above 0.5,
   and the delta interval's upper end is below 0.05. A drop of under 5 points would not change the README
   wording.
3. **Inconclusive** otherwise.

**Forecast (written before scoring):** acc(A) about 0.95; delta about +0.01 (−0.02 to +0.04).

## Baseline, controls and checks (planned; reported whatever they show; none changes the verdict)

- **Baseline: chance 0.5**, and the **behaviour arm** on the same strata: acc(A), acc(B), delta, with the
  same null and bootstrap.
- **C1 day-gap control.** The condition order was randomised, so the day gap between a puppy's two rows
  varies. Per stratum: the per-puppy gap table (above), and accuracy by pair gap class, where a pair's class
  is the mean of the two puppies' gaps (1, 1.5, 2, 2.5, 3). A gap-standardised delta: the sum over classes of
  (acc_B − acc_A) weighted by the class's total comparisons in A and B, over classes present in both, with a
  puppy-bootstrap interval.
- **R1 litter-cluster bootstrap** (7 litters, 2,000 draws) for acc(A) and delta. The record states whether the
  verdict would be the same with these intervals.
- **S1 each condition pair alone**, all six, with puppy-bootstrap intervals.
- **S2 the both-differ stratum D:** acc(D), and the contrasts acc(B) − acc(D) (adding a room-or-pheromone
  change to a harness change) and acc(A) − acc(D) (adding a harness change to a room-or-pheromone change),
  with puppy-bootstrap intervals. D has longer day gaps (mean 1.81 against 1.58 and 1.59), so these contrasts
  are partly day-gap contrasts.
- **Self-check:** a separate plain-Python recount of acc(A), acc(B) and delta, using the equivalent rule
  (a_i − a_j)·(b_i − b_j) > 0.

Exploratory checks, if any, are chosen after the result and labelled as such.

## Rivals

| Explanation | acc(A) | delta | Behaviour arm delta |
| --- | --- | --- | --- |
| Puppy profile that ignores room and pheromone | high | near 0 | any |
| Room-or-pheromone shapes part of each puppy's profile (puppy × room interaction) | lower | above 0 | any |
| Harness reshapes each puppy's profile more than the room does | high | below 0 | any |
| Day drift (closer days match better) | depends on gap | follows the gap difference, about 0 here | any |

## Resources and stop

Seconds on two threads. One scoring run on the reserved data. If the code fails, it is fixed and rerun with
no change to this plan; the fix is recorded.
