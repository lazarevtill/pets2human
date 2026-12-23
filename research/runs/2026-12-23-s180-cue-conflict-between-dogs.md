# Run: between two different dogs, do listeners pick the lower-dF growl as "larger" when pitch points the other way?

- Status: **inconclusive**, on the boundary. Plan frozen in `ad6b2af` before any choice column was
  read, harness committed in `586a09d`, then scored once with no change. When dF and pitch point to
  different growls of two dogs, listeners chose the lower-dF growl in 0.414 of dog pairs' answers
  (0.322 to 0.503, dogs and listeners crossed). The upper end misses the "pitch outweighs dF" bar
  by 0.003. The answer-level share, 0.412 (0.386 to 0.439), treats answers as independent. Both
  positive controls passed, control (b) only narrowly. No secondary survives Holm. Self-checked by a
  second route: the same point values. Reanalysis of one study, not a new sample. Independently
  checked on 2026-12-23 ([comment](https://github.com/lazarevtill/pets2human/pull/103#issuecomment-7989347311)): byte-identical outputs, its own route matched, wording
  fixed under [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Species and scope: dog growls, judged by human listeners. One published online listening study
  (S180), reanalyzed. No sound is played, fetched or published. The outcome is a human size
  judgement of a growl. It says nothing about the dog's real size, intent or deception, and no
  meaning is translated.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. A
  separate checker agent replayed the PR on 2026-12-23 ([comment](https://github.com/lazarevtill/pets2human/pull/103#issuecomment-7989347311)).
- Repository commit, runtime version, date, command: branch `loop-s180-cue-conflict-between-dogs`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1, the merged standard-library workbook
  reader in `experiments/growl_sex_label_audit.py`; the self-check also uses pandas 3.1.2;
  2026-12-23. Commands under [Reproduction](#reproduction).
- Dataset source, pinned version and permitted use: see [Source](#source). CC BY 4.0. Already S180
  in [SOURCES.md](../../SOURCES.md#source-ledger), whose row names "listener choices". No new source
  ID is needed. The IDs reserved for this test (S383 to S385) are not used.
- Creator, collection and annotation credits: Péter Pongrácz, Petra Dobos, Borbála Zsilák, Tamás
  Faragó and Bence Ferdinandy, ['Beware, I am large and dangerous'](https://doi.org/10.1007/s00265-024-03452-9),
  Behavioral Ecology and Sociobiology 78:37, 2024. Growls recorded by Bálint, Faragó, Miklósi and
  Pongrácz for their [2016 study](https://doi.org/10.1007/s10071-016-1019-9). Acoustic measures,
  dog weights and listener answers by the 2024 authors. Changes: answers reduced to aggregate shares.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `data` of ESM 1, only the 3,400 two-dog rows (`test` = `b`). Sheet `acoust` for per-sound
  dF, pitch, length and dog weight checks. ESM 2 for the published tables. Non-commercial research.
  Only original code and aggregate numbers go into Git. Never published: dog names (`name1`/`name2`),
  listener numbers, sound file names, per-listener rows, per-pair rows with keys.
- Documented basis: the article's Rights statement (CC BY 4.0: use, adaptation and sharing with
  credit, a licence link and a note of changes). The Data availability statement says all data are
  in the supplement. #99 and #101 use the same file under the same row. Gap: none for this use.
- Labels and meaning: *dF* (formant dispersion, Hz), *pitchm* (mean f0, Hz) and *cl* (call length,
  s) are the authors' measures of each growl. *w* is the dog's weight in `acoust`. *Choice* is a
  listener's forced answer to "which dog is larger?" for two growls of two different dogs (the
  paper's control pairs). A choice is a human judgement, not dog size, dog intent or deception.

## Question

S180's two-dog trials play one growl from each of two different dogs. Listeners chose the heavier
dog (ESM 2 Table S1: OR 1.496, about 0.599 of 3,724 answers), the lower-pitch growl (S3: OR 1.943,
about 0.660 of 3,672), the lower-dF growl (S4: OR 1.336, about 0.572 of 3,724) and the longer growl
(S5: OR 1.339, about 0.572). Each table is a separate intercept-only model with a listener random
intercept. None says what listeners do when the cues disagree, and none treats dogs as units.

Within the same dog, [PR #101](https://github.com/lazarevtill/pets2human/pull/101) found that the
lower-dF growl was chosen in 0.405 (0.345 to 0.467) of cue-conflict answers, at dog level. Within-dog
dF gaps are small. Between dogs they are larger.

**In two-dog trials where the lower-dF growl has the higher pitch, is the lower-dF growl chosen as
the "larger dog" more than half the time, less than half, or about half, with dog pairs as units,
dogs and listeners crossed?**

It tells whether the anatomically honest size cue (dF) can outweigh pitch, a cue dogs can modulate,
in natural growls of different dogs. Secondaries ask whether the heavier dog is still picked when
its growl has the higher pitch, and whether dF moves choices once pitch and weight are balanced.

**A note on what is new.** At answer level, the conflict share is fixed by an identity: with C
conflict answers among N, (lower-pitch share − lower-dF share) × N = C × (1 − 2 × conflict share).
So the published marginals already imply an answer-level conflict share near 0.39. What no record
has computed is the share with dog pairs as units and dogs crossed, the heavier-dog share under
misleading pitch, the length split and the cue-balanced dF share.

## Source

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) `265_2024_3452_MOESM1_ESM.xlsx` | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |
| [ESM 2](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM2_ESM.docx) `265_2024_3452_MOESM2_ESM.docx` | 34,631 | `b5014ebf1b18535eec6325084f8cc2a229068788c2e54d1f5a9ca42210e73fc4` |

Both files are in the shared local cache, read-only, and stay outside Git. Both digests were
recomputed on 2026-12-23 and match. The harness checks the ESM 1 digest before reading.

## Data already inspected before this plan

- By the cycle 8 scout, design only: the four weight × cue cells of the `b` rows (counts below).
  These counts are in #101's record.
- By #99 and #101: the pooled share choosing the heavier dog (0.597, 0.530 to 0.663) and the
  lower-dF growl (0.574, 0.508 to 0.642) over all 3,400 `b` answers. No share inside any cue cell.
- By this owner, before writing this plan, with design-only scripts in a private scratch folder:
  ESM 2 Tables S1 to S6 (numbers quoted above); the header row of `data`; and only these columns of
  `data`: `ID`, `test`, `name1`, `name2`, `sound1`, `sound2`, `size1`, `size2`, `start_side`, `blt`,
  `dF_1`, `dF_2`, `pitchm_1`, `pitchm_2`, `cl_1`, `cl_2`. In `acoust`: `sound`, `pitchm`, `dF`, `cl`,
  `dog`, `w`.
- Never read by me: `chosen_side`, `first_chosen_side`, `correct`, `fail`, `t_ch`, `s_ch`, `g_ch`,
  `p_pref`, `f_pref`, `lpp`, `ldfp`, `clp`, `pitchm_d`, `dF_d`, `f0`, `df`, and every timing,
  demographic and behaviour column. No choice share or count was computed in any cue cell.

**Design facts from that inspection (all `b` rows).**

- 3,400 answers, 507 unordered dog pairs, 56 dogs, 269 listeners. No row has both growls from one
  dog. dF, pitch and length are present and unequal on every row. Every value matches `acoust`
  (0 mismatches). `size1`/`size2` equal the `acoust` weight of each sound on all 6,800 sides.
- On all 3,311 rows whose two dogs differ in weight, `blt` (the larger dog's side) equals
  `start_side` exactly when `sound1`'s dog is heavier (3,311 of 3,311). 89 rows have tied weights;
  none is missing.
- Weight × cue cells (answers): dF and pitch both point to the heavier dog 1,593; both to the
  lighter dog 422; the heavier dog has the lower dF but the higher pitch 715 (cell A); the heavier
  dog has the lower pitch but the higher dF 581 (cell B); tied weight 89 (36 conflict, 53 agree).
- **Conflict set** (lower-dF growl ≠ lower-pitch growl): 1,332 answers, 343 dog pairs, 56 dogs, 253
  listeners. Cell A 715 answers in 193 pairs (53 dogs), cell B 581 in 167 pairs (56 dogs), tied
  weight 36 in 8 pairs. Answers per pair: 1 to 21, median 3, mean 3.88; 69 pairs have 1 answer.
  Pairs per dog: 1 to 22, median 12. 974 distinct growl pairs.
- In the conflict set the lower-dF growl is the shorter one in 877 answers (271 pairs) and the
  longer one in 455 (175 pairs); 103 pairs have both. It was played first in 725 answers (285 pairs)
  and second in 607 (269 pairs).
- s1 set (heavier dog has the higher pitch): 1,137 answers, 280 pairs, 55 dogs. s2 set (heavier dog
  has the higher dF): 1,003 answers, 231 pairs, 56 dogs.
- Ratio of relative gaps |ln(dF1/dF2)| / |ln(f01/f02)| over conflict answers: median 1.12,
  quartiles 0.37 and 2.80, range 0.001 to 1,089.

## Eligibility

All rows of `data` with `test` = `b`. Dog key: `name1`/`name2`, in memory only, replaced by an
index; each name must map to one `acoust` dog. Pair key: the unordered pair of the two dog indices.
The **primary set** is the conflict set: dF and pitch present and unequal, and the lower-dF growl is
not the lower-pitch growl. Rows with tied weight stay in the primary. The harness stops if the digest
fails, if any count above differs, or if any audit below fails.

**Outcome.** The chosen growl is `sound1` if `chosen_side` = `start_side`, else `sound2` (#101's
mapping). y = 1 if the chosen growl has the lower dF. Before any share is computed, the harness
requires zero disagreements, counted where the authors' cell is filled: `f_pref` = `lo` exactly when
y = 1; `p_pref` = `lo` exactly when the chosen growl has the lower pitch; `correct` equals
(`chosen_side` = `blt`). `chosen_side` must be `left` or `right`. Empty-cell counts are reported. If
any check fails, the harness stops without printing a share, and an amendment is committed first.

## Rival explanations

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| H-dF: dF outweighs pitch between dogs, where dF gaps are large | P > 0.5 | Primary |
| H-pitch: pitch outweighs dF, as within dog (#101) | P < 0.5 | Primary |
| Length, not pitch, carries the conflict choices (length lines up against dF, as in #101) | P lower when the lower-dF growl is also shorter | s3 |
| Other cues of the heavier dog (loudness, timbre) push choices | P in cell A above P in cell B | Weight-balanced check |
| A few dogs dominate | P moves when one dog is dropped | Leave-one-dog-out |
| Playback order (#99, #101: the second-played growl is preferred) | P depends on the lower-dF growl's position | Playback-balanced check |
| A coding error flips the dF or weight direction | control shares at or below 0.5 | Positive controls |

## Metrics

Write p_k for dog pair k's share of its eligible answers with y = 1.

**Primary metric P**: the plain mean of p_k over the 343 conflict pairs. Pairs are equally weighted.

**Baselines.** Chance 0.5. The within-dog conflict share of #101, 0.405. The answer-level conflict
share implied by the published marginals, about 0.39.

**Interval.** Multiway bootstrap ([pigeonhole](https://doi.org/10.1214/07-AOAS122), S167), 10,000
draws, numpy `default_rng(20261224)`. In each draw the 56 dogs get multinomial weights (resampled
with replacement) and the 269 `b` listeners get multinomial weights. A pair's weight is the product
of its two dogs' weights. Its share p_k* uses the listener weights. P* is the pair-weighted mean of
p_k* over pairs with answers left. The 95% interval is the 2.5th to 97.5th percentile of P*. All
estimates in this record use the same 10,000 draws. Dogs-only and listeners-only intervals are also
reported for the primary.

**p-values** (secondaries only): two-sided bootstrap p = min(1, 2 × min((1 + #{x* ≤ c}) / (1 + B),
(1 + #{x* ≥ c}) / (1 + B))), with c the null value and B the number of finite draws.

## Decision rule and falsifier

Applied in this order to the primary interval:

1. **dF outweighs pitch**: the lower end is above 0.5.
2. **Pitch outweighs dF**: the upper end is below 0.5.
3. **Neither outweighs the other**: the whole interval lies inside 0.45 to 0.55.
4. **Inconclusive**: anything else.

Falsifier of H-dF: outcome 2 or 3. Falsifier of H-pitch: outcome 1 or 3.

**Forecast (owner, before scoring).** P about 0.36 to 0.45, from the identity above and #101.
Pitch outweighs dF about 70%, inconclusive about 25%, neither about 3%, dF outweighs pitch about 2%.
The task text forecast 0.40 to 0.47. s1: the heavier dog chosen about 0.45 to 0.55 when its growl
has the higher pitch. s5: cue-balanced dF share about 0.50 to 0.56.

## Split

No model is fitted, tuned or trained. Nothing is learned from the data, so there is no train or test
split. All 343 conflict pairs and 56 dogs are the reserved groups and are scored once with this
plan. Units for inference are dogs (through pairs) and listeners, crossed.

## Planned controls and checks

They describe; only the positive controls can stop the run.

1. **Positive controls, new estimator.** (a) Heavier dog chosen: pair-equal P over the 3,311 rows
   with unequal weight (about 500 pairs). (b) Lower-dF growl chosen: pair-equal P over all 3,400
   rows. Each passes if its lower end is above 0.5. If either point is at or below 0.5, the harness
   stops before printing the primary (suspected coding error). If a point is above 0.5 but its
   interval includes 0.5, the control is reported as weak and the evidence grade drops one step.
   The pooled answer shares are also printed and must equal #99's 0.597 and #101's 0.574.
2. **Answer level.** Pooled conflict share with an exact binomial interval that treats answers as
   independent. Pooled lower-pitch, lower-dF, heavier and longer shares over all `b` rows, to show
   the identity.
3. **Leave-one-dog-out.** Range of P with each dog's pairs dropped in turn.
4. **Playback balance.** ½ × (P when the lower-dF growl was played first + P when played second),
   each over the pairs that have such answers, with the same draws.
5. **Weight balance.** ½ × (P in cell A + P in cell B), each over its own pairs, with the same
   draws. Both cell values are reported. Tied-weight rows are left out of this check.

**Secondaries.** Five p-values, Holm-corrected as one family. They cannot change the verdict.

- (s1) Heavier dog chosen when the heavier dog's growl has the higher pitch: 1,137 answers. Pair-
  equal P against 0.5. Asks whether size accuracy survives misleading pitch.
- (s2) Heavier dog chosen when the heavier dog's growl has the higher dF: 1,003 answers. Against 0.5.
- (s3) Length split of the primary: P when the lower-dF growl is longer minus P when it is shorter,
  each over its own pairs, against 0. Both strata are reported.
- (s4) Dose: Spearman rho across the 343 conflict pairs between p_k and the pair's mean of
  ln(|ln(dF1/dF2)| / |ln(f01/f02)|) over its conflict answers. Each draw computes rho on the pairs
  repeated by their integer weights, with listener-weighted shares. Against 0. H-dF predicts rho > 0.
  **Change from the task text**, made before scoring: it named |dF gap| / |pitch gap| in Hz. Relative
  gaps are used because a Hz gap means different things at 150 Hz and at 1,000 Hz.
- (s5) Cue-balanced dF share: the mean of the four weight × cue cell P values of y (both cues with
  weight, both against, cell A, cell B), on the 3,311 rows with unequal weight. In an additive
  logistic model with pitch, dF and weight terms, this mean is above 0.5 exactly when the dF term is
  positive, so a value above 0.5 means dF moves choices beyond pitch and weight. Length is not
  balanced. Against 0.5. Added before scoring: the primary alone cannot show a dF
  effect that is smaller than pitch's.

Anything else is labelled exploratory.

## Reproduction

Planned command, from the repository root, with `$S180` the folder holding ESM 1:

```
python -I experiments/s180_cue_conflict.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-cue-conflict-between-dogs.json
python -m unittest tests.test_s180_cue_conflict
```

Budget: under a minute of CPU. Stop condition: one scoring run. A bug fix after scoring is reported
with both results. A short self-check by a second route follows the scoring run.

Commands as run, from the repository root, with `$S180` the folder holding ESM 1 (download link
under [Source](#source)):

```
python -I experiments/s180_cue_conflict.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-cue-conflict-between-dogs.json
python -I experiments/s180_cue_conflict_check.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-cue-conflict-between-dogs-check.json
python -m unittest tests.test_s180_cue_conflict
```

The first script takes about 5 seconds and 1.2 GB of memory; the second about 6 seconds. A second
run of each gave byte-identical JSON:

| Output | SHA-256 |
| --- | --- |
| [`2026-12-23-s180-cue-conflict-between-dogs.json`](2026-12-23-s180-cue-conflict-between-dogs.json) (planned analysis) | `60d92601691af61d13c6eed87bfcaf37431731b7c90d6391ff14591996f81188` |
| [`2026-12-23-s180-cue-conflict-between-dogs-check.json`](2026-12-23-s180-cue-conflict-between-dogs-check.json) (self-check and one exploratory table) | `5808b5466a092315cccda044e5b530a286948f60faef435b8ac2a6e4372cf72e` |

Both files hold aggregates only: counts, shares, intervals and p-values, with no dog, pair or
listener key. The full suite (`python -m unittest discover -s tests`) passed: 494 tests, 1 skipped.
With a bare Python 3.13.13 (no numpy, scipy or pandas), discovery skips the new module.

## Results (2026-12-23)

Scored once with `586a09d`. Every audit passed with zero disagreements: counts as planned (3,400
answers, 507 pairs, 56 dogs, 269 listeners; 1,332 conflict answers in 343 pairs), `acoust` and
`size` matches, the name-to-dog map, the `blt` mapping, and the authors' `f_pref`, `p_pref` and
`correct` columns (all filled, none disagreeing).

| Measure | Value | 95% interval |
| --- | --- | --- |
| **P, lower-dF growl chosen in cue conflict, mean of 343 pair shares (primary)** | **0.414** | **0.322 to 0.503** (dogs and listeners) |
| Bootstrap p against 0.5 (not part of the rule) | 0.060 | |
| Same P, dogs resampled only | | 0.337 to 0.493 |
| Same P, listeners resampled only | | 0.383 to 0.440 |
| Answer level, 549 of 1,332 (check 2) | 0.412 | 0.386 to 0.439, binomial p = 1.6 × 10⁻¹⁰ |
| Leave-one-dog-out (check 3) | 0.402 to 0.425 | |
| Playback-balanced P (check 4) | 0.419 | 0.329 to 0.504 |
| Weight-balanced P (check 5) | 0.415 | 0.324 to 0.503 |
| Pair shares | 115 pairs above 0.5, 183 below, 45 at 0.5; 1 to 21 answers per pair | |

**Verdict: inconclusive.** The interval's upper end, 0.503, is above 0.5, so "pitch outweighs dF"
is not met. The lower end, 0.322, is far below 0.5, so "dF outweighs pitch" is not met, and the
interval is wider than 0.45 to 0.55. The result sits on the boundary: the upper end misses the bar
by 0.003, and the second route's seed gave 0.5026. The verdict follows the frozen seed. Over 30 other seeds
the upper end stayed above 0.5 (corrected after the
independent check; see [Changes](#changes-after-independent-check-2026-12-23)).

What this shows. When dF and pitch disagree between two dogs' growls, listeners chose the lower-dF
growl in about 41% of answers, close to the 0.39 that the published marginals imply. With answers
as units, that is far below 0.5. With dog pairs as units and dogs crossed, the interval is 3.2 times
as wide as with listeners only, and just reaches 0.5. Resampling dogs is what widens it. The pair
shares vary only a little more than answer noise allows (SD 0.357 against 0.320), because most
pairs have few answers (median 3). No single dog carries the mean (leave-one-out 0.402 to 0.425).
Balancing playback order or weight direction separately barely moves P (0.419 and 0.415).
The upper limit of 0.5033 allows a slight preference for lower dF as well as a tie.

Forecast check: P (0.414) fell inside the forecast 0.36 to 0.45. The outcome, inconclusive, was the
second most likely one in the forecast (about 25%); "pitch outweighs dF" (about 70%) was missed by
0.003.

### Planned controls and checks

1. **Positive controls: both passed.** (a) Heavier dog, pair-equal: 0.599 (0.534 to 0.666), 3,311
   answers, 495 pairs. (b) Lower-dF growl, pair-equal: 0.568 (0.502 to 0.635), 3,400 answers, 507
   pairs. Across all 3,400 answers the share choosing the study-designated larger dog
   reproduces #99 (0.597, including 89 tied weights). The pooled lower-dF share reproduces
   #101 (0.574). The controls recover the published directions. Control (b) passes only narrowly: its lower end
   is 0.5017 here and 0.5008 in the self-check. Over 30 other seeds it was at or below 0.5 in 6
   (checker). So under the plan's rule about one seed in five would have graded it weak. "Passed"
   stands, because the frozen seed governs. The pair estimator only just detects an effect of the
   published dF size. (Corrected after the independent check. The text said "and the pair estimator
   can detect an effect of that size".)
2. **Answer level.** Conflict share 0.412 (0.386 to 0.439). Over all `b` answers: lower pitch 0.643
   (published 0.660), lower dF 0.574 (0.572), longer 0.542 (0.572). Among the 3,311 answers
   with unequal recorded weights, 0.600 chose the heavier dog. The conflict-count identity
   holds before rounding. The difference in total lower-pitch and lower-dF choices is
   2,187 − 1,953 = 234 = 1,332 − 2 × 549.
3. **Leave-one-dog-out:** 0.402 to 0.425.
4. **Playback balance:** 0.419 (0.329 to 0.504). Lower-dF growl played first 0.389 (285 pairs),
   second 0.449 (269 pairs). The second-played growl is again favoured, as in #99 and #101.
5. **Weight balance:** 0.415 (0.324 to 0.503). Cell A, heavier dog has the lower dF: 0.439 (0.319
   to 0.553), 193 pairs. Cell B, heavier dog has the lower pitch: 0.390 (0.268 to 0.517), 167 pairs.
   The difference, 0.049, is the direction a weight-linked third cue would push, but it is small.

### Secondaries (Holm over five p-values; they cannot change the verdict)

| Secondary | Answers | Pairs | Value | 95% interval | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- |
| (s1) Heavier dog chosen when its growl has the higher pitch | 1,137 | 280 | 0.457 | 0.358 to 0.545 | 0.29 | 0.87 |
| (s2) Heavier dog chosen when its growl has the higher dF | 1,003 | 231 | 0.557 | 0.446 to 0.665 | 0.31 | 0.87 |
| (s3) Lower-dF share, lower-dF growl longer minus shorter | 455 / 877 | 175 / 271 | +0.116 (0.494 − 0.379) | −0.038 to +0.286 | 0.13 | 0.52 |
| (s4) Dose: Spearman rho, pair share vs ln(relative dF gap / relative pitch gap) | 1,332 | 343 | 0.242 | 0.004 to 0.431 | 0.048 | 0.24 |
| (s5) Cue-balanced lower-dF share (four weight × cue cells) | 3,311 | | 0.505 | 0.444 to 0.573 | 0.77 | 0.87 |

- **Size accuracy under misleading pitch is not shown.** When the heavier dog's growl had the
  higher pitch, listeners chose the heavier dog in 0.457 (0.358 to 0.545). When its growl had the
  higher dF, they chose it in 0.557 (0.446 to 0.665). Neither interval excludes 0.5. So the overall
  heavier-dog control (0.599) is not shown to hold when pitch points the other way.
- **A dF effect beyond pitch and weight is not shown.** The cue-balanced lower-dF share is 0.505
  (0.444 to 0.573). The four cells, as lower-dF shares: both cues with weight 0.663; both against
  0.527; cell A 0.439; cell B 0.390. The interval still includes the overall lower-dF share of
  0.568, so this is not evidence that dF has no effect. (Heading and last sentence corrected after
  the independent check; they read as evidence of absence.)
- **Length.** When the lower-dF growl was also the longer one, it was chosen in 0.494; when it was
  the shorter one, in 0.379. The gap fits length adding to pitch, as in #101, but its interval
  includes 0.
- **Dose.** Pairs whose relative dF gap is large compared with their pitch gap chose the lower-dF
  growl more often (rho 0.24, 0.004 to 0.431). Unadjusted p = 0.048; Holm p = 0.24. Not shown after
  correction.

### Self-check (second route, same data)

[`s180_cue_conflict_check.py`](../../experiments/s180_cue_conflict_check.py) takes the outcomes
from the authors' `f_pref`, `p_pref` and `correct` columns instead of the side mapping, weights from
`size1`/`size2` instead of `acoust`, groups with pandas, resamples dog and listener indices in a
separate loop, and uses seed 20261225. It gives P = 0.414 (0.323 to 0.503), the same point values for
both controls, s1, s2, the s3 parts, s4 (rho 0.2416), the four s5 cells and leave-one-dog-out. The
s5 mean prints 0.5049 against 0.5048 because the check averages rounded cell values. Its intervals
differ from the planned ones by at most 0.0042, as expected from another seed. This is a replay on
the same data by the same agent, not an independent check and not a replication.

### Exploratory (decided after scoring)

- **P by thirds of pairs on the s4 covariate.** After seeing s4, the self-check splits the 343 pairs
  into thirds by the pair mean of ln(relative dF gap / relative pitch gap), with its bootstrap.
  Pitch gap much larger (mean −2.00): 0.292 (0.163 to 0.442), 115 pairs. Similar gaps (mean −0.01):
  0.438 (0.301 to 0.568), 114 pairs. dF gap much larger (mean +1.67): 0.513 (0.363 to 0.659), 114
  pairs. Only the first third has an interval wholly below 0.5. The intervals overlap,
  and the split does not isolate the effect of either cue. Not Holm-corrected; it does not change the verdict.
- **Cue-balanced pitch and weight shares, by arithmetic on the four planned cell values.** The
  lower-pitch share averaged over the four cells is 0.590; the heavier-dog share is 0.546. No
  interval was computed. Against the cue-balanced lower-dF share of 0.505, this suggests pitch
  carries more weight than dF or the dogs' other weight-linked cues in these answers.

## Conclusion

In the released S180 two-dog answers, when the lower-dF growl had the higher pitch, listeners
picked it as the "larger dog" in 0.412 of answers, close to what the published marginals imply.
With the 343 dog pairs as units and dogs and listeners crossed, the share is 0.414 (0.322 to
0.503). Under the frozen rule this is inconclusive, by 0.003. The estimate points toward pitch, but
the planned interval crosses 0.5 and allows a small preference for lower dF. Changing the
weighting changes the conclusion at that threshold (see [Limits](#limits)).
Planned secondaries do not show a dF effect once pitch and weight are balanced (0.505, 0.444 to
0.573, which still includes 0.568), nor a heavier-dog advantage when the heavier dog's growl has
the higher pitch (0.457). None survives Holm. Together with #101 (0.405 within dog), listeners in
this study showed no clear preference for lower dF when it conflicted with lower pitch.
The recorded growls cannot isolate the effect of either cue.
Nothing here is about a dog's real size, intent or meaning; the outcome is a human size judgement.

**Evidence strength:** moderate for the counting point. Dog crossing makes the interval 3.2 times as
wide as listener resampling alone, both positive controls passed at the frozen seed, and a second
route and an independent check give the same point values. The grade is at its lower edge: control
(b) passed only narrowly and would have been graded weak at about one seed in five. Weak for the
direction of the primary given its sensitivity to weighting. Weak for the
secondaries: none survives Holm.

## Limits

- One study and one released subset: 3,400 of the paper's 3,724 control answers. The missing
  answers are not identified.
- Natural growls: pitch, dF, length and other cues co-vary between dogs. The cells are
  observational strata. The model argument in the frozen plan for s5 requires equal and
  opposite pitch and weight terms across matched cells. Averaging the four observed shares
  balances cue directions only. Gap sizes, length, dogs and listeners can differ across cells.
- Pair shares rest on few answers (median 3, 69 pairs with one). Pair-equal weighting, frozen in the
  plan, gives these pairs the same weight as pairs with 21 answers. This widens the interval. The
  verdict comes from this weighting: weighting answers instead, with dogs and listeners crossed,
  gives 0.412 (0.327 to 0.498) (checker, exploratory).
- The upper end, 0.503, is not within Monte Carlo error of 0.5. Over 30 other seeds of the planned
  bootstrap it ranged from 0.5007 to 0.5054 (SD 0.0013) and was never below 0.5; 100,000 draws give
  0.5028 (checker). So the inconclusive verdict is stable across seeds. Read it as "points toward
  pitch; not shown with dogs crossed", not as "no difference".
- Limited precision. Control (b), the overall lower-dF share of the published size (0.568), only just
  clears 0.5 with this pair-equal, dog-crossed estimator (lower end 0.5017; at or below 0.5 in 6 of
  30 other seeds). This is not a power calculation for the 343 conflict pairs.
- Bootstrap p-values are approximate. The s4 covariate uses relative gaps, changed from the task
  text before scoring. Its pair means are fixed when listeners are resampled, so its interval
  does not propagate variation in which growl pairs contribute to those means.
- The 56 dogs are not a random sample of dogs. The 16 strangers of 2016 were not used as a unit.
- The outcome is the final click (`chosen_side`); `first_chosen_side` was not used.
- The ratio thirds and the cue-balanced pitch and weight shares are post hoc.

## Changes after independent check (2026-12-23)

An [independent check](https://github.com/lazarevtill/pets2human/pull/103#issuecomment-7989347311)
of `045e328` reran the planned run and the self-check and got byte-identical JSON. Its own route
(its own workbook reader, estimator and bootstrap) matched every count and point value. It found no
problem with the order of plan, harness and scoring, and no tuning. It asked for four wording fixes.
None changes a number or the verdict. The frozen plan sections are unchanged. The harness, the
self-check script and both JSON files are unchanged.

1. **Monte Carlo error.** The Limits line said the upper end, 0.503, "is within Monte Carlo error of
   0.5", and the verdict paragraph said "Another seed could move it by a few thousandths either
   way". Both were wrong. Over 30 other seeds of the planned bootstrap, the checker found the upper
   end from 0.5007 to 0.5054 (mean 0.5027, SD 0.0013), never below 0.5. Its 100,000-draw bootstrap
   gives 0.5028. So the inconclusive verdict is stable across seeds. The Limits line also said
   "pitch very likely outweighs dF in these answers". That leaned toward the forecast outcome the
   run did not meet. It now says "points toward pitch; not shown with dogs crossed". The PR body is
   fixed the same way.
2. **Control (b) is a narrow pass.** Its lower end is 0.5017 at the frozen seed and 0.5008 in the
   self-check. Over the checker's 30 other seeds it was at or below 0.5 in 6 (0.4993 to 0.5021). The
   frozen seed governs, so "passed" stands. The record now says the pass is marginal, that about one
   seed in five would have graded it weak, and that the primary has little power (Limits and
   evidence strength).
3. **Evidence of absence.** The s5 heading "No dF effect beyond pitch and weight" and the
   Conclusion's "show no dF effect once pitch and weight are balanced" now say the effect is not
   shown. The s5 interval, 0.444 to 0.573, still includes the overall lower-dF share of 0.568.
4. **Records and weighting.** The record, LOG and DISCOVERY_REVIEWS rows no longer say "independent
   check pending"; they cite the check. The DISCOVERY_REVIEWS row now ends with a full stop. One
   Limits line now says the verdict comes from the frozen pair-equal weighting: the checker's
   exploratory answer weighting, with dogs and listeners crossed, gives 0.412 (0.327 to 0.498).

The checker also tested two other rivals, exploratory and not part of this record's evidence:
balancing length (the mean of the two s3 strata) gives 0.436 (0.346 to 0.522); conflict answers
where the relative dF gap is at least the relative pitch gap give 0.480 (0.368 to 0.588), 219
pairs. Both fit s3, s4 and the exploratory thirds.

**Rerun.** On 2026-12-23 the owner reran both commands under [Reproduction](#reproduction) on the
same ESM 1 (digest matched). Both JSON files are byte-identical to the hashes above. The new
module's 6 tests and the full suite (494 tests, 1 skipped) pass. The owner also repeated the seed
sweep in a private scratch script that calls the harness functions (not in Git), on seeds 1 to 30:
the primary upper end ranged from 0.5007 to 0.5054 and was never below 0.5; control (b)'s lower end
was at or below 0.5 in 5 of 30. This agrees with the checker.

## One next discriminating test

Rerun this harness, with only the expected counts changed, on a second already released listener
table of natural two-dog growl pairs that gives dog codes, dF, pitch, dog weight and each answer,
under terms that permit reuse. If the pair-level conflict share's upper end falls below 0.5 there,
pitch outweighs dF between dogs beyond this study. If it covers 0.5 again, the S180 answer-level
pitch dominance is specific to these dogs. Missing input: such a table. None is in the source
ledger. This is an existing-data requirement only: no new stimuli, playback, listening test or
animal intervention. If no such table exists, the test stays blocked.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-99 (listener size choice of
  growls, [PR #99](https://github.com/lazarevtill/pets2human/pull/99), with
  [PR #101](https://github.com/lazarevtill/pets2human/pull/101)). Method parent T-66
  ([PR #66](https://github.com/lazarevtill/pets2human/pull/66)). Same growls as
  [#97](https://github.com/lazarevtill/pets2human/pull/97) and
  [#52](https://github.com/lazarevtill/pets2human/pull/52). Plan commit `ad6b2af`, harness
  `586a09d`. [PR #103](https://github.com/lazarevtill/pets2human/pull/103).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner,
  steward, analyst and first self-checker, in sequence. The roles overlap: one agent did all four.
  A separate checker agent replayed the PR on 2026-12-23 ([comment](https://github.com/lazarevtill/pets2human/pull/103#issuecomment-7989347311)).
- Output from each role and unresolved responsibility: steward, source terms, design facts and the
  `acoust`, `size`, name and side-mapping audits; analyst, the planned run and its JSON;
  self-checker, the second route and its JSON; checker, the independent replay and the wording
  fixes listed under Changes. Open: the 324 missing control answers (only the authors can supply
  them).
- Independent replay or self-check; separate fresh-data replication if any: self-check by a second
  route on the same data, identical point values. Independent replay on 2026-12-23 by a separate
  checker agent: byte-identical outputs and matching numbers from its own reader and bootstrap. No
  fresh-data replication.
- Links: [LOG.md](../../LOG.md) row for PR #103, [SOURCES.md](../../SOURCES.md#use-log) use-log row
  for PR #103, [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) row for PR #103: no discovery
  changed.
- Independence: #99 tested within-dog woman versus man growls and #101 within-dog dF choice. Both
  used `b` rows only as two overall positive controls. #52 predicts weight from dF without
  listeners. This test scores `b` answers inside cue-conflict cells, with dog pairs as units. It is
  not #99's next test (the length-difference correlation over 23 dogs) and not #101's blocked next
  test (resynthesized growls). No open, merged or closed PR or remote branch asks this question
  (checked 2026-12-23 with `gh pr list --state all --limit 300` and `git ls-remote --heads origin`,
  before this commit).
