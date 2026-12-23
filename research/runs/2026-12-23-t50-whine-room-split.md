# Run: does a puppy's whine profile match across the two recording rooms as well as within one room?

- Status: **supported within scope**: the match held across the two rooms (0.941) as well as within one room
  (0.927); delta −0.014 (−0.059 to +0.028). Plan frozen in `1f3d29f`, code in `5368732`, scored once.
  Room and pheromone stay confounded.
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

## Results (2026-12-23, scored once)

The plan text above is unchanged except the status line. One scoring run with the code in `5368732`;
about 30 seconds on a shared machine. 139 rows, 35 puppies, 7 litters. Output:
[JSON](2026-12-23-t50-whine-room-split.json), SHA-256
`5b8feba705fb2006c2f69d032a50b014cae41c19d7a5d0587a50c32853e5b8f8`.

### Primary

| Stratum | Pairwise accuracy | 95% interval (puppies) | p (cell shuffle) | Comparisons |
| --- | --- | --- | --- | --- |
| **A, room differs, harness the same** | **0.941** | **0.900 to 0.972** | **0.001** | 1,156 |
| B, room the same, harness differs | 0.927 | 0.875 to 0.972 | 0.001 | 1,156 |
| **delta = B − A** | **−0.014** | **−0.059 to +0.028** | | |

- Null mean for A: 0.499. p = 0.001 is the floor for 1,000 draws.
- **Verdict under the frozen rule: supported within scope.** The falsifier is not met: the delta interval's
  lower end (−0.059) is not above 0. acc(A) has p = 0.001 and a lower bound of 0.900, and the delta interval's
  upper end (+0.028) is below 0.05.
- The forecast (acc(A) about 0.95, delta about +0.01) was close for acc(A); delta came out slightly negative.

### Baseline and planned controls

| Check | Result |
| --- | --- |
| Behaviour arm (whine count, total time, latency) | A 0.708 (0.604 to 0.807), p = 0.001; B 0.699 (0.602 to 0.795); delta −0.009 (−0.095 to +0.074) |
| C1 gap-standardised delta | −0.013 (−0.058 to +0.030) |
| R1 litter bootstrap (7 litters) | acc(A) 0.888 to 0.971; delta −0.059 to +0.036. Same verdict |
| S2 both factors differ (D) | 0.946 (0.913 to 0.971), p = 0.001. B − D −0.018 (−0.060 to +0.019); A − D −0.004 (−0.039 to +0.025) |

**C1 accuracy by pair day-gap class** (mean of the two puppies' |day difference|):

| Gap class | 1 | 1.5 | 2 | 2.5 | 3 |
| --- | --- | --- | --- | --- | --- |
| A, room differs | 0.978 (361) | 0.964 (390) | 0.891 (284) | 0.900 (100) | 0.762 (21) |
| B, harness differs | 0.948 (343) | 0.952 (398) | 0.885 (288) | 0.906 (106) | 0.810 (21) |

Comparisons in brackets. The per-puppy gap counts are those in the plan audit.

**S1 each condition pair alone:**

| Condition pair | Stratum | Accuracy | 95% interval |
| --- | --- | --- | --- |
| CONTROL, PHEROMONE | A | 0.935 | 0.865 to 0.979 |
| HARNESS, BOTH | A | 0.948 | 0.888 to 0.989 |
| CONTROL, HARNESS | B | 0.919 | 0.833 to 0.984 |
| PHEROMONE, BOTH | B | 0.936 | 0.874 to 0.983 |
| CONTROL, BOTH | D | 0.941 | 0.896 to 0.977 |
| HARNESS, PHEROMONE | D | 0.950 | 0.903 to 0.984 |

What the controls show:

- The two strata had almost the same day gaps, and standardising on gap left delta at −0.013. Day-gap adjustment
  changed the estimated difference by less than a percentage point.
- The match does fall with day gap in both strata, from about 0.96 for pairs one day apart to about 0.79 for
  pairs three days apart (42 comparisons). Gap 3 always means days 1 and 4, so this may be a first-day or
  last-day effect rather than drift. It is descriptive only; no test was planned for it.
- Rows that differ in both room-or-pheromone and harness matched best (0.946), although their day gaps were
  longer. Adding a room-or-pheromone change to a harness change cost nothing visible (B − D −0.018).
- Behavioural summaries gave lower scores. Their delta interval spans losses and gains above five points.
- With litters resampled, the verdict is the same.

### Self-check

`python -m experiments.puppy_whine_room_split_check DATABASE_XLSX` recounts acc(A), acc(B) and delta in plain
Python. It shares no code with the analysis (its own reader, normalisation and the dot-product rule
(a_i − a_j)·(b_i − b_j) > 0). It gave the same 139 rows, 1,156 comparisons per stratum, acc(A) 0.9412,
acc(B) 0.9273 and delta −0.0138. This is a replay on the same data by the same agent, not an independent check.

### Exploratory checks (chosen after the result; they cannot change the verdict)

`python -m experiments.puppy_whine_room_split_exploratory DATABASE_XLSX`, seed `[20261223, 2]`.
[JSON](2026-12-23-t50-whine-room-split-exploratory.json), SHA-256
`296fdb598fd2f50ec29c9a01a8548d9d72c6aa646b952e5891dc99c6260fbf3d`.

- **E1 Each feature alone**, plus mean intensity (not in the primary arm). Delta = B − A, puppy bootstrap:

  | Feature | A | B | delta (95% interval) |
  | --- | --- | --- | --- |
  | mean whine duration | 0.793 | 0.773 | −0.020 (−0.078 to +0.034) |
  | mean f0 | 0.716 | 0.723 | +0.007 (−0.039 to +0.049) |
  | f0 SD | 0.759 | 0.699 | −0.060 (−0.127 to +0.006) |
  | jitter | 0.651 | 0.645 | −0.006 (−0.069 to +0.053) |
  | shimmer | 0.645 | 0.673 | +0.028 (−0.044 to +0.098) |
  | HNR | 0.620 | 0.671 | +0.051 (−0.007 to +0.113) |
  | entropy | 0.761 | 0.739 | −0.023 (−0.092 to +0.039) |
  | NLP share | 0.683 | 0.687 | +0.004 (−0.068 to +0.082) |
  | mean intensity | 0.725 | 0.780 | +0.055 (−0.012 to +0.142) |

  No interval excludes 0, and nine features were looked at without correction. HNR and intensity, the two
  measures most open to room noise and level, lean toward a loss across rooms; f0 SD leans the other way.
  This is a hint for a planned test, not a finding.
- **E2 Leave one litter out.** Delta ranged from −0.031 to −0.007 and acc(A) from 0.925 to 0.955 over the
  seven omissions. No single litter carries the result.

## Interpretation and limits

- **What is shown.** In this table, a puppy's 10-minute whine summary matched the same puppy as well between
  the two recording rooms as between two sessions in one room. The interval excludes an additional loss across rooms
  greater than 2.8 percentage points relative to changing harness,
  and the match across rooms could be up to 5.9 points better. Rows that differed in both factors matched no
  worse than rows that differed in harness only (B − D −0.018, upper end +0.019), although their day gaps were
  longer. The result does not require keeping each puppy in the same room.
- **What is not shown.** There is no pair with neither factor changed, so the cost of one change against no
  change cannot be measured. Room and pheromone cannot be separated. The rooms were "identically configured", so a
  null delta is what a well-matched pair of rooms would give; a different pair of rooms might not. The
  microphone sat about 20 cm from the puppy in a crate in both rooms, so a puppy-specific placement or crate
  habit is not tested. Nothing about single whines, weeks or other ages. Nothing about meaning; identity is not
  translation.
- **Same data as T-50.** This is a new split of the table T-50 scored, by the same agent role, not a replication.
- **Unblinded measurement.** The authors measured each recording knowing the puppy and condition; that
  limit from T-50 still applies.
- **Day gap.** The match falls with day gap. Gap adjustment barely moved delta. The largest gap also
  compares the first and last days, so drift and endpoint effects remain confounded. That was not planned as a test here.
- **Uncertainty.** p is at its floor of 0.001. The puppy bootstrap treats puppies as independent; the litter
  bootstrap is a little wider and gives the same verdict.

**Evidence strength:** moderate for the bounded claim (lowered from "moderate to strong" after the independent check). One planned decision on one table, all planned
controls agree, and a separate recount matches. The equivalence margin (0.05) is wide relative to some
per-feature hints (E1), and room is confounded with pheromone. It is not a replication.

## One next discriminating test

Does the match fall with time between recordings? The descriptive day-gap trend here (about 0.96 at one day,
0.79 at three) points there. The S22 whine supplement (Massenet et al. 2025, CC BY 4.0 on figshare; 32 Beagle
puppies at 1, 3, 6 and 9 weeks) could test it with a plan frozen before scoring, if its rows carry puppy
identity: match each puppy across ages with age effects removed, and test whether accuracy falls with the age
gap. A steep fall would make the profile a short-lived state; a flat high match would make it a lasting voice.
Separating room from pheromone in S68 itself needs the authors' session recordings, which are not public.

## Reproduction

```sh
uv venv --python 3.13 venv && uv pip install --python venv/bin/python -r experiments/puppy_whine_identity_requirements.txt
# database.xlsx from https://doi.org/10.5281/zenodo.19050512 (SHA-256 2efd361b…e52fe011d5f), kept outside Git
venv/bin/python -m experiments.puppy_whine_room_split database.xlsx              # primary, about 30 s
venv/bin/python -m experiments.puppy_whine_room_split_check database.xlsx        # self-check recount
venv/bin/python -m experiments.puppy_whine_room_split_exploratory database.xlsx  # exploratory
venv/bin/python -m unittest tests.test_puppy_whine_room_split
```

In this loop the file was read from the shared read-only cache, and Python ran isolated:
`venv/bin/python -I -c "import runpy, sys; sys.path.insert(0, '.'); sys.argv = ['x', sys.argv[1]]; runpy.run_module('experiments.puppy_whine_room_split', run_name='__main__')" /path/to/cache/zenodo-19050512/database.xlsx`,
from the repository root. The loader refuses any file whose SHA-256 differs.

`python -m unittest discover -s tests` passed on 2026-12-23: 468 tests (266 skipped) with a bare Python 3,
492 tests (1 skipped) with the loop's shared venv (numpy, scipy, scikit-learn, pandas, soundfile).

## Changes after independent check (2026-12-23)

The [independent check](https://github.com/lazarevtill/pets2human/pull/82#issuecomment-7975988395) of `396c30c` passed. It was a same-data replay by a separate agent: byte-identical
outputs and its own recount of A, B and D, not a new sample. Its own exploratory test found no puppy-specific
room shift above noise (room contrast 0.92 of the room × harness reference, 0.69 to 1.22), and injected shifts
showed the 0.05 margin catches a per-puppy room shift of SD 0.5 but not 0.25. Following its two minor notes,
the README now says the within-room comparison changed the harness, and the evidence strength is lowered to
moderate. The plan, code, numbers and verdict are unchanged.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-50; parent T-50 ([PR #50](https://github.com/lazarevtill/pets2human/pull/50));
  plan `1f3d29f`; code `5368732`; [PR #82](https://github.com/lazarevtill/pets2human/pull/82)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill acted as track owner,
  data steward, analyst and first self-checker. Role overlap: all four by one agent. An independent checker
  agent replays the PR afterwards
- Output from each role and unresolved responsibility: steward, terms, digest, the preprint's room statement and
  the structure-only audit; analyst, the scored output and exploratory checks; self-checker, the plain-Python
  recount; a separate checker agent, the [independent check](https://github.com/lazarevtill/pets2human/pull/82#issuecomment-7975988395) (pass). Open: maintainer review
- Independent replay or self-check: self-check (same agent, separate code, same data) and an [independent check](https://github.com/lazarevtill/pets2human/pull/82#issuecomment-7975988395)
  by a separate agent: a same-data replay with its own recount, not a new sample. No fresh-data replication
- Links: [LOG.md](../../LOG.md#contributions), [SOURCES.md](../../SOURCES.md#use-log) (S68),
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md); proposed discovery impact: adds a room control to
  "Matching puppies across days"
