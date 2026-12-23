# Run: between two different dogs, do listeners pick the lower-dF growl as "larger" when pitch points the other way?

- Status: **proposed**. Plan frozen before any choice column was read.
- Species and scope: dog growls, judged by human listeners. One published online listening study
  (S180), reanalyzed. No sound is played, fetched or published. The outcome is a human size
  judgement of a growl. It says nothing about the dog's real size, intent or deception, and no
  meaning is translated.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. A
  separate checker agent will replay the PR.
- Repository commit, runtime version, date, command: branch `loop-s180-cue-conflict-between-dogs`
  from `9c9343b`; Python 3.13, numpy and scipy from the shared environment; the merged
  standard-library workbook reader in `experiments/growl_sex_label_audit.py`; 2026-12-23. Planned
  command under [Reproduction](#reproduction).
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-99 (listener size choice of
  growls, [PR #99](https://github.com/lazarevtill/pets2human/pull/99), with
  [PR #101](https://github.com/lazarevtill/pets2human/pull/101)). Method parent T-66
  ([PR #66](https://github.com/lazarevtill/pets2human/pull/66)). Plan commit: this file's first
  commit. PR: to be opened as a draft right after it.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner,
  steward, analyst and first self-checker, in sequence. The roles overlap: one agent does all four.
  An independent checker agent will replay the PR.
- Independence: #99 tested within-dog woman versus man growls and #101 within-dog dF choice. Both
  used `b` rows only as two overall positive controls. #52 predicts weight from dF without
  listeners. This test scores `b` answers inside cue-conflict cells, with dog pairs as units. It is
  not #99's next test (the length-difference correlation over 23 dogs) and not #101's blocked next
  test (resynthesized growls). No open, merged or closed PR or remote branch asks this question
  (checked 2026-12-23 with `gh pr list --state all --limit 300` and `git ls-remote --heads origin`,
  before this commit).
