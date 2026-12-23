# Run: within the same dog, do listeners call the growl with narrower formant spacing the "larger dog", with dogs as units?

- Status: **inconclusive**, as forecast. Plan frozen in `2bd1030` before any choice column was
  read, harness committed in `dced49d`, then scored once with no change. Dog-level share of choosing
  the lower-dF growl 0.481 (0.442 to 0.519), sign-flip p = 0.30. The answer-level share, 0.483 (0.471
  to 0.495), reproduces the paper's reversal. Both positive controls passed. Self-checked by a second
  route: the same point values, intervals within 0.0017 (another seed). Reanalysis of one study, not
  a new sample. [Independently checked](https://github.com/lazarevtill/pets2human/pull/101#issuecomment-7988045027) at `afec5e0`: pass, every number
  replayed. Wording, limits, one exploratory table and a test guard were added after that check; see
  [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Species and scope: dog growls, judged by human listeners. One published online listening study
  (S180), reanalyzed. No sound is played, fetched or published. The outcome is a human size
  judgement of a growl. It says nothing about the dog's real size, intent or deception, and no
  meaning is translated.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. A
  separate checker agent replayed the PR at `afec5e0` ([pass](https://github.com/lazarevtill/pets2human/pull/101#issuecomment-7988045027)).
- Repository commit, runtime version, date, command: branch `loop-s180-formant-choice-within-dog`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1, the merged standard-library workbook
  reader in `experiments/growl_sex_label_audit.py`; the self-check also uses pandas 3.1.2;
  2026-12-23. Commands under
  [Reproduction](#reproduction).
- Dataset source, pinned version and permitted use: see [Source](#source). CC BY 4.0. Already S180
  in [SOURCES.md](../../SOURCES.md#source-ledger), whose row names "listener choices". No new source
  ID is needed. The IDs reserved for this test (S370 to S372) are not used.
- Creator, collection and annotation credits: Péter Pongrácz, Petra Dobos, Borbála Zsilák, Tamás
  Faragó and Bence Ferdinandy, ['Beware, I am large and dangerous'](https://doi.org/10.1007/s00265-024-03452-9),
  Behavioral Ecology and Sociobiology 78:37, 2024. Growls recorded by Bálint, Faragó, Miklósi and
  Pongrácz for their [2016 study](https://doi.org/10.1007/s10071-016-1019-9). Acoustic measures and
  listener answers by the 2024 authors. Changes: answers reduced to aggregate shares.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `data` of ESM 1: the 6,802 same-dog rows (`test` = `t`) for the primary and secondaries, the
  3,400 two-dog rows (`b`) for two positive controls. Sheet `acoust` for per-sound dF, pitch, length,
  test number and dog weight checks. ESM 2 for the published tables. Non-commercial research. Only
  original code and aggregate numbers go into Git. Never published: dog names (`name1`/`name2`, the
  `pairs` header), listener numbers, sound file names, per-listener rows, per-dog rows with keys.
- Documented basis: the article's Rights statement (CC BY 4.0: use, adaptation and sharing with
  credit, a licence link and a note of changes). The Data availability statement says all data are
  in the supplement. Gap: none for this use.
- Labels and meaning: *dF* (formant dispersion, Hz), *pitchm* (mean f0, Hz) and *cl* (call length,
  s) are the authors' measures of each growl. *Choice* is a listener's forced answer to "which dog is
  larger?" for two growls. Here both growls come from the same dog, one from each of its two 2016
  threatening-stranger tests. A choice is a human judgement, not dog size, dog intent or deception.

## Question

Between dogs, listeners in S180 chose the growl with the lower dF as the "larger dog" (ESM 2
Table S4: OR 1.336, 1.252 to 1.426; about 0.572 of 3,724 answers). Within the same dog, the paper
reports the reverse: "participants chose the growls with higher dF as the 'bigger dog'" (Table S9:
OR 0.888, 0.847 to 0.930, z = −5.027; about 0.470 of 7,442 answers). Both models have a listener
random intercept only. Each dog's growls were heard by about 120 listeners, so the answers are not
independent across dogs. [PR #99](https://github.com/lazarevtill/pets2human/pull/99) showed that a
similar answer-level effect (woman-directed growl, 0.534) loses its interval once dogs are units.

**When the 56 dogs, not the answers, are the units and listeners are crossed, is the growl with
the lower dF of the same dog chosen as the "larger dog" more than half the time, less than half,
or neither?**

The paper's "deception" reading needs a chain: dogs shift growl acoustics by recipient
([#97](https://github.com/lazarevtill/pets2human/pull/97), inconclusive for dF), listeners judge
those growls differently ([#99](https://github.com/lazarevtill/pets2human/pull/99), inconclusive at
dog level), and listeners' size judgements follow within-dog acoustic changes. This tests the third
link for dF, with pitch and length as secondaries.

## Source

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) `265_2024_3452_MOESM1_ESM.xlsx` | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |
| [ESM 2](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM2_ESM.docx) `265_2024_3452_MOESM2_ESM.docx` | 34,631 | `b5014ebf1b18535eec6325084f8cc2a229068788c2e54d1f5a9ca42210e73fc4` |

Both files are in the shared local cache, read-only, and stay outside Git. Both digests were
recomputed on 2026-12-23 and match. The harness checks the ESM 1 digest before reading.

## Data already inspected before this plan

By the cycle 8 scout, with design-only scripts: header rows of every sheet; `data` has 10,202 rows,
6,802 `t` (all same-dog, 56 dogs) and 3,400 `b` (507 dog pairs, 56 dogs); same-dog answers per dog
(median 125.5, minimum 79); the cue cells listed below; between-dog cells (the heavier dog has the
higher dF in 1,003 answers; dF and pitch both point to the lighter dog in 422); ESM 2 table captions.

By this owner, before writing the plan, with design-only scripts in a private scratch folder:

- ESM 2 in full, including the numbers of Tables S1 to S15, and the article's results text on
  within-dog acoustic effects (quoted above). So the published answer-level effects are known:
  lower pitch 1.407 (Table S7, 7,282 answers), longer growl 1.115 (S8, 7,442), lower dF 0.888 (S9,
  7,442), second-recorded growl 0.939 (S6), larger dog 1.496 (S1), lower dF between dogs 1.336 (S4).
  The paper also reports that larger dF gaps shifted choices toward the man-directed growl
  (OR 0.893, Fig. 7).
- In `data`, only these columns: `ID`, `test`, `name1`, `name2`, `sound1`, `sound2`, `dF_1`, `dF_2`,
  `pitchm_1`, `pitchm_2`, `cl_1`, `cl_2`, `trial1`, `trial2`, `start_side`, `s_gender1`,
  `s_gender2`, and on `b` rows `blt`. In `acoust`: `sound`, `pitchm`, `dF`, `cl`, `dog`, `t`, `w`.
- Never read, by the scout or by me: `chosen_side`, `first_chosen_side`, `correct`, `fail`, `t_ch`,
  `s_ch`, `g_ch`, `p_pref`, `f_pref`, and also `lpp`, `ldfp`, `clp`, `pitchm_d`, `dF_d`, `f0`, `df`
  (possibly choice-derived) and every timing, demographic and behaviour column. No share or count of
  choices was computed. #99's owner earlier read the code *sets* (not counts) of `p_pref` and
  `f_pref` (hi, lo).
- Known from other PRs: #99's woman-growl share 0.527 (0.463 to 0.589) and heavier-dog control 0.597
  (0.531 to 0.665); #97's man minus woman dF +57.3 Hz (−28.6 to +159.1) and its order effect (second
  test lower dF); #52's dF and pitch both track weight.

**Design facts from that inspection.**

- All 6,802 `t` rows have `name1` = `name2`, both sounds from the same `acoust` dog, and dF, pitch
  and length present and unequal between the two growls. 56 dogs, 283 listeners, 79 to 149 answers
  per dog, 206 unordered growl pairs.
- Every sound's `dF_1`/`dF_2`, `pitchm_1`/`pitchm_2`, `cl_1`/`cl_2` and `trial1`/`trial2` equals its
  `acoust` row (0 mismatches over 215 sounds).
- `sound1` is the growl played first, on `start_side`. On all 3,311 `b` rows whose two dogs differ in
  `acoust` weight, `blt` (the larger dog's side) equals `start_side` exactly when `sound1`'s dog is
  heavier (3,311 of 3,311). The rule "sound1 is on the left" fits 1,681. This repeats #99's check.
- Cue cells of the 6,802 answers. The lower-dF growl also has the lower pitch in 3,812 and the higher
  pitch in 2,990 (41 dogs). It is the shorter growl in 3,858 and the longer in 2,944. It was played
  first in 3,410. It came from test 1 in 2,177 and from test 2 in 4,625. Only 18 dogs have lower-dF
  growls from both tests. All 56 dogs have the lower-dF growl played both first and second.
- |dF gap| tertiles over answers: 33.4 and 177.3 Hz. Only 2 dogs have answers in both the bottom and
  the top tertile, so the gap is mostly a property of the dog.
- 23 dogs met a man and a woman (mixed), 33 met two strangers of the same sex. No dog is in both.
- `b` rows: 3,400, 56 dogs, 269 listeners, dF present and unequal on all, no same-dog pair.

## Eligibility

Primary set: `data` rows with `test` = `t`, `name1` = `name2`, and `dF_1` and `dF_2` present and
unequal. Expected 6,802 answers, 56 dogs, 283 listeners. Dog key: `name1`, in memory only, replaced by
an index. The harness stops if the digest fails, if any count above differs, or if any sound's dF,
pitch, length or test number differs from `acoust`.

**Outcome.** The chosen growl is `sound1` if `chosen_side` = `start_side`, else `sound2`. y = 1 if
the chosen growl has the lower dF of the pair. Before any share is computed, the harness requires
zero disagreements in each of these checks, counted only where the authors' cell is filled:
`f_pref` = `lo` exactly when y = 1 (all `t` and `b` rows); `p_pref` = `lo` exactly when the chosen
growl has the lower pitch (all rows); `t_ch` equals the chosen growl's `trial` (all `t` rows);
`correct` equals (`chosen_side` = `blt`) (`b` rows). Empty-cell counts are reported. If any check
fails, the harness stops without printing a share, and an amendment is committed before any share is
read.

## Rival explanations

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| H-cue: listeners use within-dog dF as a size cue, as between dogs | P > 0.5, interval above 0.5 | Primary |
| H-reverse: the published within-dog reversal holds across dogs | P < 0.5, interval below 0.5 | Primary |
| H-few: the answer-level reversal comes from a few dogs' growl pairs | answer share near 0.47, dog-level interval includes 0.5 | Primary, check 4 |
| Pitch drives choices and correlates with dF within dog | lower-dF share falls on cue-conflict answers and rises on cue-agreement answers | Secondary c1, c2 |
| Recording order: the first-recorded growl is preferred (Table S6) and lower-dF growls are mostly from test 2 | lower-dF share higher when the lower-dF growl is from test 1 | Secondary e1 |
| Playback order: the second-played growl is preferred (#99: 0.559) | lower-dF share depends on its playback position | Check 5, secondary e2 |
| A coding error flips the dF direction | between-dog lower-dF share also below 0.5 | Positive control B |
| The dogs-as-units estimator is too weak | heavier-dog control loses its interval | Positive control A |

## Metrics

Write p_d for dog d's share of its eligible answers with y = 1.

**Primary metric P**: the plain mean of p_d over the 56 dogs.

**Baselines.** Chance 0.5. The published answer-level effect, 0.888 / 1.888 = 0.470. The published
between-dog effect, 1.336 / 2.336 = 0.572.

**Test.** Monte Carlo sign-flip over dogs. T = mean of (p_d − 0.5). 100,000 draws of independent
random signs, numpy `default_rng(20261223)`. Two-sided p = (1 + number of draws with |T*| ≥ |T|) /
(1 + 100,000). Full enumeration (2^56 patterns) is not feasible.

**Interval.** Two-way bootstrap, 10,000 draws, numpy `default_rng(20261223)`, one new generator per
analysis. In each draw, the 283 listeners get multinomial weights (resampled with replacement), and
the 56 dogs get multinomial weights. p_d* uses the listener weights, P* the dog weights. A dog with no
answers left in a draw is dropped from that draw's mean. The 95% interval is the 2.5th to 97.5th
percentile of P*. Dogs-only and listeners-only intervals are also reported, to show which unit
widens it.

## Decision rule and falsifier

- **Supported** (H-cue): the interval's lower end > 0.5 and p < 0.05.
- **Contradicted**: the whole interval lies inside 0.466 to 0.534 (#99's margin, 0.5 ± 0.034), so no
  within-dog dF preference as large as the published woman-growl effect; or the upper end < 0.5 and
  p < 0.05, so listeners prefer the *higher*-dF growl across dogs (H-reverse, the paper's direction).
  The record will say which.
- **Inconclusive**: anything else.

Falsifier of H-cue: either contradicted outcome. Falsifier of the published reversal at dog level:
an interval that includes 0.5 (inconclusive) or supported.

**Forecast (owner, before scoring).** Answer-level share 0.46 to 0.48 (published 0.470). Dog-level P
0.45 to 0.49. Inconclusive about 50%, contradicted in the reverse direction about 40%, contradicted
by the narrow band about 5%, supported about 5%. The task text's forecast (P 0.53 to 0.58,
supported or inconclusive) was written from table captions without Table S9's number. It is
superseded here, before scoring, and both are recorded.

## Split

No model is fitted, tuned or trained. Nothing is learned from the data, so there is no train or test
split. All 56 dogs are the reserved groups and are scored once with this plan. Units for inference
are dogs and listeners, crossed.

## Planned controls and checks

1. **Positive control A, heavier dog (as #99).** All 3,400 `b` rows, outcome `chosen_side` = `blt`.
   Pooled share. Interval: multiway bootstrap, 10,000 draws, seed 20261223; each of the 56 dogs gets a
   multinomial weight, and a trial's weight is the product of its two dogs' weights times its
   listener's weight. Expected about 0.597 (0.531 to 0.665). Passes if the lower end > 0.5.
2. **Positive control B, lower dF between dogs.** Same rows and estimator, outcome: the chosen growl
   has the lower dF. Published about 0.572. Passes if the lower end > 0.5. It shows that the dF coding
   and the estimator recover the between-dog direction. If it fails, a reversed within-dog result may
   be a coding error, and the verdict is held.
3. **Answer level.** Pooled share over the 6,802 answers with an exact binomial interval that treats
   answers as independent, against the published 0.470.
4. **Leave-one-dog-out.** Range of P with each dog dropped in turn.
5. **Playback balance.** P_bal = mean over dogs of ½ × (p_d when the lower-dF growl was played first +
   p_d when it was played second), with the same bootstrap. All 56 dogs have both.

**Secondaries.** Each is a dog-level share or difference with the same bootstrap (except d), and a
p-value. The nine p-values are Holm-corrected as one family. They describe, and cannot change the
verdict.

- (a) Lower-pitch growl chosen: P over all eligible answers (published 0.585). Sign-flip p.
- (b) Longer growl chosen: P (published 0.527). The paper names length as a cue. Sign-flip p.
- (c1) Cue conflict: answers where the lower-dF growl has the higher pitch (2,990 answers, 41 dogs).
  P for the lower-dF growl. Pitch predicts below 0.5, H-cue above. Sign-flip p.
- (c2) Cue agreement: answers where the lower-dF growl also has the lower pitch (3,812 answers). P for
  the lower-dF growl. Both cues predict above 0.5. A share below 0.5 here would mean the reversal is
  not a pitch effect. Sign-flip p.
- (d) Dose, between dogs: Spearman rho over the 56 dogs between each dog's answer-weighted mean |dF
  gap| (Hz) and p_d. Monte Carlo permutation of p_d across dogs, 100,000 draws, seed 20261223,
  p = (1 + hits) / (1 + draws). Mean p_d in the bottom, middle and top thirds of dogs by mean gap is
  reported as description. **Change from the task specification**, made before scoring: it proposed
  the top versus bottom tertile of |dF gap| *within* dog, but only 2 dogs have answers in both.
- (e1) Recording order: for the 18 dogs with lower-dF growls from both tests, the mean over dogs of
  p_d (lower-dF growl from test 1) − p_d (from test 2). Sign-flip p. The dog-level P within each
  stratum, over the dogs that have it, is also reported.
- (e2) Playback order: the mean over the 56 dogs of p_d (lower-dF growl played second) − p_d (played
  first). Sign-flip p.
- (f1) P on the 23 mixed-stranger dogs; (f2) P on the 33 same-sex dogs. Sign-flip p each.

Anything else is labelled exploratory.

## Reproduction

Planned command, from the repository root, with `$S180` the folder holding ESM 1:

```
python -I experiments/s180_formant_choice.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-formant-choice-within-dog.json
```

Budget: under a minute of CPU. Stop condition: one scoring run. A bug fix after scoring is reported
with both results. A short self-check by a second route follows the scoring run.

Commands as run, from the repository root, with `$S180` the folder holding ESM 1 (download link
under [Source](#source)):

```
python -I experiments/s180_formant_choice.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-formant-choice-within-dog.json
python -I experiments/s180_formant_choice_check.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-formant-choice-within-dog-check.json
python -m unittest tests.test_s180_formant_choice
```

The first script takes about 6 seconds and 1.3 GB of memory; the second about 5 seconds. A second
run of each gave byte-identical JSON:

| Output | SHA-256 |
| --- | --- |
| [`2026-12-23-s180-formant-choice-within-dog.json`](2026-12-23-s180-formant-choice-within-dog.json) (planned analysis) | `6caf948145cddcf46e65f10f9ace176aec407f8b24e889f5672f1a033ce46dff` |
| [`2026-12-23-s180-formant-choice-within-dog-check.json`](2026-12-23-s180-formant-choice-within-dog-check.json) (self-check and two exploratory checks) | `b462630ef1f93b60048fa5401a9c39032d9a4ca853cc5d1adbeec3a2d2be756e` (was `f92e1d14e826c172d006754f0ea27c74ebf66055c3bceda3ed8be46cda939700` at `afec5e0`, before the pitch-by-length cells were added) |

Both files hold aggregates only: counts, shares, intervals, p-values and the sorted per-dog shares
without any dog key. The full suite (`python -m unittest discover -s tests`) passed: 496 tests, 1
skipped at `afec5e0`; 497 tests, 1 skipped after the changes below. The new test module passed under
`PYTHONHASHSEED` 0, 1, 2, 3 and 7. With a bare Python 3.13.13 (no numpy, scipy or pandas), discovery
skips the module and the full suite passes (465 tests, 263 skipped).

## Results (2026-12-23)

Scored once with `dced49d`. Every check passed with zero disagreements: counts as planned (6,802
answers, 56 dogs, 283 listeners; 3,400 two-dog answers), `acoust` matches, the side mapping, and the
authors' `f_pref`, `p_pref`, `t_ch` and `correct` columns (all filled, none disagreeing).

| Measure | Value | 95% interval |
| --- | --- | --- |
| **P, lower-dF growl chosen, mean of 56 dog shares (primary)** | **0.481** | **0.442 to 0.519** (dogs and listeners) |
| Monte Carlo sign-flip p, 100,000 draws | 0.30 | |
| Same P, dogs resampled only | | 0.446 to 0.515 |
| Same P, listeners resampled only | | 0.469 to 0.493 |
| Answer level, 3,282 of 6,802 (check 3) | 0.483 | 0.471 to 0.495, binomial p = 0.004 |
| Leave-one-dog-out (check 4) | 0.476 to 0.488 | |
| Playback-balanced P (check 5) | 0.482 | 0.443 to 0.519 |
| Per-dog shares | 0.11 to 0.76; 23 dogs above 0.5, 31 below, 2 at 0.5 | |

**Verdict: inconclusive.** Not supported: p = 0.30 and the interval's lower end, 0.442, is below
0.5. Not contradicted: the interval includes 0.5, so the reverse direction is not shown either, and
it is 0.077 wide, wider than the 0.466 to 0.534 band.

What this shows. The released answers reproduce the paper's within-dog reversal when answers or
listeners are the unit: 0.483 here, 0.470 published (Table S9). Both of those intervals exclude 0.5.
The dogs differ much more than answer noise allows: the per-dog shares have a standard deviation of
0.134, against 0.046 expected from answer noise alone. With dogs resampled, the interval is 3.2 times
as wide as the listener-only one and includes 0.5. No single dog carries the mean (leave-one-out
0.476 to 0.488). So the paper's z = −5.0 shows that listeners answered consistently about these
growl pairs. It does not show that listeners prefer the higher-dF growl of a dog in general. It also
gives no support to the size-cue direction (H-cue): the upper end, 0.519, allows at most a small
lower-dF preference.

Forecast check: the answer-level share (0.483) fell just above the forecast 0.46 to 0.48. P (0.481)
fell inside 0.45 to 0.49. The outcome, inconclusive, was the forecast's most likely one (about 50%).

### Planned controls and checks

1. **Positive control A, study-designated larger dog: passed.** 0.597 (0.530 to 0.663), 3,400 answers, 56 dogs,
   269 listeners. This reproduces #99's 0.597 (0.531 to 0.665) with new code. Published about 0.599.
   The key `blt` agrees with the heavier dog on all 3,311 answers with unequal weights.
   The frozen control includes the 89 answers with tied recorded weights, so it measures
   agreement with the study key over all 3,400 answers.
2. **Positive control B, lower dF between dogs: passed.** 0.574 (0.508 to 0.642). Published about
   0.572 (Table S4). So the dF coding and the estimator recover the between-dog direction. The
   within-dog answer-level reversal is not a coding error.
3. **Answer level:** 0.483 (0.471 to 0.495) against 0.470 published. The released sheet has 6,802 of
   the paper's 7,442 test answers (#99 found the same share missing in every subset).
4. **Leave-one-dog-out:** 0.476 to 0.488.
5. **Playback balance:** P averaged over the two playback positions is 0.482 (0.443 to 0.519). Playback
   order does not move the primary.

### Secondaries (Holm over nine p-values; they cannot change the verdict)

| Secondary | Answers | Dogs | Value | 95% interval | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- |
| (a) Lower-pitch growl chosen | 6,802 | 56 | 0.552 | 0.514 to 0.589 | 0.004 | **0.025** |
| (b) Longer growl chosen | 6,802 | 56 | 0.533 | 0.492 to 0.575 | 0.089 | 0.53 |
| (c1) Lower-dF growl chosen, cue conflict (it has the higher pitch) | 2,990 | 41 | 0.405 | 0.345 to 0.467 | 0.002 | **0.022** |
| (c2) Lower-dF growl chosen, cues agree (it has the lower pitch) | 3,812 | 47 | 0.530 | 0.480 to 0.579 | 0.18 | 0.78 |
| (d) Dose: Spearman rho, dog mean \|dF gap\| vs dog share | | 56 | 0.025 | | 0.85 | 1.0 |
| (e1) Recording order: lower-dF from test 1 minus from test 2 | 2,343 | 18 | +0.021 | −0.129 to +0.162 | 0.77 | 1.0 |
| (e2) Playback order: lower-dF played second minus first | 6,802 | 56 | +0.076 | +0.015 to +0.137 | 0.003 | **0.022** |
| (f1) Lower-dF growl chosen, 23 dogs facing a man and a woman | 2,787 | 23 | 0.454 | 0.389 to 0.517 | 0.16 | 0.78 |
| (f2) Lower-dF growl chosen, 33 dogs facing two strangers of the same sex | 4,015 | 33 | 0.500 | 0.455 to 0.546 | 0.995 | 1.0 |

- **Listeners chose the lower-pitch growl as larger, at dog level.** Listeners chose the lower-pitch growl of the same
  dog in 0.552 (0.514 to 0.589), Holm p = 0.025. That is smaller than the published answer-level
  0.585 (Table S7), but it holds with dogs as units. Length (0.533) does not reach that bar.
- **The cue split points to pitch, and length lines up with it.** When the lower-dF growl had the higher pitch, listeners chose it
  in 0.405 (0.345 to 0.467), Holm p = 0.022. When both cues pointed to the same growl, they chose it in
  0.530 (0.480 to 0.579), which is not below 0.5. So the planned reading is: the answer-level dF
  reversal is not shown once pitch agrees with dF. It fits listeners following pitch in pairs where
  pitch and dF disagree. An exploratory split added after the independent check (below) shows that
  length also lines up against dF, so "pitch and length" describes the split better than pitch
  alone.
- **No clear dose relation.** Dogs with larger dF gaps did not lean further either way (rho 0.025, p =
  0.85). By thirds of dogs (mean gaps 21, 88 and 341 Hz), the shares were 0.459, 0.490 and 0.496.
  These data give little evidence for a reversal that grows with the gap.
- **Recording order** shows little clear association in the subset with both orders (e1: +0.021, 18 dogs; strata 0.488 when the
  lower-dF growl came from test 1, 27 dogs; 0.466 from test 2, 47 dogs).
- **Playback order matters.** The lower-dF growl was chosen 0.076 more often when played second
  (0.520 against 0.444). This fits #99's preference for the second-played growl. It is balanced
  (3,410 first, 3,392 second) and balancing the two positions within each dog barely changes P.
- **Stranger pairings.** The share is 0.454 for a man and a woman and 0.500 for two men or two women. Neither interval excludes
  0.5. The paper links larger dF gaps in mixed pairs to the man-directed growl (Fig. 7); this test
  does not separate that from the dog spread.

### Self-check (second route, same data)

[`s180_formant_choice_check.py`](../../experiments/s180_formant_choice_check.py) takes the outcomes
from the authors' `f_pref`, `p_pref` and `correct` columns instead of the side mapping, groups with
pandas, resamples listener and dog indices in a separate bootstrap loop, and uses seed 20261224. It
gives P = 0.4813, per-dog SD 0.1341, 23 dogs above and 31 below 0.5, answer share 0.4825, sign-flip
p = 0.302, study size key 0.5974, between-dog lower-dF 0.5744, and the same values for (a), (c1), (c2),
(f1) and (f2). The point values are identical. Its intervals differ from the planned ones by at most
0.0017, as expected from another seed and resampler. This is a replay on the same data by the same agent, not an independent check
and not a replication.

### Exploratory (decided after scoring)

- **Pitch-balanced dF share.** After seeing (c1) and (c2), I averaged each dog's lower-dF share over
  the two pitch cells, on the 32 dogs with answers in both. Result 0.468, sign-flip p = 0.18. Within
  those dogs, the lower-dF growl was chosen 0.140 more often when it also had the lower pitch. So a
  small reversal beyond pitch is neither shown nor excluded. This was chosen after seeing the data
  and does not change the verdict. It is in the self-check JSON.
- **Pitch-by-length cells.** Added on 2026-12-23 after the independent check, which found this split
  in its own code. Lower-dF share by the pitch and length of the lower-dF growl, dog-level P with the
  self-check's two-way bootstrap (seed 20261224) and sign-flip p, not Holm-corrected:

  | The lower-dF growl is | Answers | Dogs | P | 95% interval | p |
  | --- | --- | --- | --- | --- | --- |
  | lower-pitch and longer | 1,924 | 32 | 0.565 | 0.502 to 0.628 | 0.022 |
  | lower-pitch and shorter | 1,888 | 35 | 0.516 | 0.447 to 0.584 | 0.62 |
  | higher-pitch and longer | 1,020 | 23 | 0.437 | 0.338 to 0.537 | 0.19 |
  | higher-pitch and shorter | 1,970 | 31 | 0.398 | 0.326 to 0.469 | 0.005 |

  The descriptive differences across cells are about +0.12 by pitch and +0.04 by length.
  The lower-dF growl was shorter in 3,858 of 6,802 answers. Different sets of dogs contribute
  to each cell, and the acoustic features co-vary. This split cannot isolate a dF effect. The checker's numbers match.
  Decided after scoring; it does not change the verdict.

## Conclusion

In the released S180 answers, listeners chose the lower-dF growl of the same dog as the "larger dog"
in 0.483 of answers, close to the paper's 0.470 reversal. With the 56 dogs as units the share is
0.481, and the 95% interval (0.442 to 0.519) includes 0.5. So neither the size-cue direction nor the
paper's reversal is shown to hold beyond these dogs' growl pairs. Within the same dog, the lower-pitch
growl was chosen as larger at dog level (0.552, Holm p = 0.025), and the lower-dF growl was chosen
in 0.405 of trials at dog level when it had the higher pitch and 0.530 when it had the lower pitch.
In the exploratory split its share was lowest when it was higher in pitch and shorter. For the paper's "deception" reading this means: the third
link, that within-dog dF changes move listeners' size judgements, is not shown in either direction
with dogs as units. Nothing here is about a dog's real size, intent or meaning; the outcome is a
human size judgement.

**Evidence strength:** moderate for the counting point. Dog-level uncertainty is 3.2 times the
listener-level one, both positive controls passed, a second route gives the same point values, and
an independent check replayed every number. Weak
about the effect itself: inconclusive. Moderate for the pitch secondary as a description of these
listeners and dogs (Holm-corrected, planned); it is not a replication.

## Limits

- One study and one released subset: 6,802 of 7,442 published test answers. The missing listeners
  are not identified.
- Natural growls: pitch, length and dF co-vary within dog. The cue split (c1, c2) is a
  stratification, not a manipulation. Only resynthesized growls with pitch and length fixed can
  separate them.
- The 56 dogs are not a random sample of dogs. The 16 strangers of 2016 were not used as a unit.
- The sign-flip test assumes the joint null distribution is unchanged by independent sign
  reversals by dog. Listeners judging several dogs could violate that assumption. The two-way
  bootstrap also leaves the primary result inconclusive.
- The outcome is the final click (`chosen_side`); `first_chosen_side` was not used.
- The dose test changed from within-dog tertiles to a between-dog rank correlation before scoring,
  because only 2 dogs had answers in both extreme tertiles. Between dogs, the gap is confounded with
  whatever else makes a dog's two tests differ.
- The pitch-balanced share and the pitch-by-length cells are post hoc.
- The narrow-band arm of "contradicted" (whole interval inside 0.466 to 0.534) was close to out of
  reach: with the observed per-dog SD of 0.134 over 56 dogs, the interval is about 0.077 wide, wider
  than the 0.068 band. The reverse arm and "supported" were reachable, so the test could still fail.

## One next discriminating test

Reanalyse existing, already published listener answers on growls of the same dog in which only
formant spacing differs and pitch and length are fixed (resynthesized pairs), with dogs as units and
the same estimator. If listeners then pick the lower-dF version above 0.5 at dog level, the S180
answer-level reversal is a pitch and length confound of natural growls. If they do not, within-dog dF
is not a size cue for these listeners. Missing input: a released table of such listener answers with
dog codes, under terms that permit this reuse. No such table is in the source ledger. This is an
existing-data requirement only: no new stimuli, playback, listening test or animal intervention. If
no such table exists, the test stays blocked.

## Changes after independent check (2026-12-23)

The plan, the harness and every planned number are unchanged. The primary JSON reran byte-identical
(`6caf9481…6dff`). Inputs: the [maintainer check](https://github.com/lazarevtill/pets2human/pull/101#issuecomment-7987951134) and the
[independent check](https://github.com/lazarevtill/pets2human/pull/101#issuecomment-7988045027) of `afec5e0`, which passed and listed four optional
points.

- Maintainer, blocking: the test module imported numpy and the scipy-dependent harness
  unconditionally, so collection failed on a bare Python. It now skips with "needs numpy and scipy",
  as in #99, and the new pandas test skips without pandas. Rerun with and without the dependencies
  (see [Reproduction](#reproduction)).
- Maintainer: the next test is now stated as an existing-data requirement only, with no new stimuli,
  playback or listening test.
- Checker 1: the heading "Pitch is a within-dog size cue at dog level" now reads "Listeners chose the
  lower-pitch growl as larger, at dog level". The text under it is unchanged.
- Checker 2: the status line said the self-check gave "identical numbers". It now says the point
  values are identical and the intervals differ by up to 0.0017.
- Checker 3: Limits now say the narrow-band arm of "contradicted" was close to out of reach.
- Checker 4: the self-check script gained an exploratory pitch-by-length split
  (`cue_cells`, with a synthetic test), reported under Exploratory. Its numbers match the checker's.
  The cue-split text and the conclusion now say "pitch and length". The check JSON only gained this
  key; its digest changed from `f92e1d14…9700` to `b462630e…756e`.
- Records that said the independent check was pending now cite it: this record, the LOG.md and
  DISCOVERY_REVIEWS.md rows, and the PR body. The SOURCES.md row is unchanged: the input subset is
  the same (`cl_1` and `cl_2` are acoustic columns it already names).

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-99 (listener size choice of
  growls, [PR #99](https://github.com/lazarevtill/pets2human/pull/99)). Method parent T-66
  ([PR #66](https://github.com/lazarevtill/pets2human/pull/66)). Same growls as
  [#97](https://github.com/lazarevtill/pets2human/pull/97) and
  [#52](https://github.com/lazarevtill/pets2human/pull/52). Plan commit `2bd1030`, harness `dced49d`.
  [PR #101](https://github.com/lazarevtill/pets2human/pull/101).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner,
  steward, analyst and first self-checker, in sequence. The roles overlap: one agent did all four. A
  separate checker agent replayed `afec5e0` and passed it.
- Output from each role and unresolved responsibility: steward, source terms, design facts and the
  `acoust` and side-mapping audits above; analyst, the planned run and its JSON; self-checker, the
  second route and its JSON; independent checker, the [check comment](https://github.com/lazarevtill/pets2human/pull/101#issuecomment-7988045027).
  Open: the missing 640 test answers (only the authors can supply them).
- Independent replay or self-check; separate fresh-data replication if any: self-check by a second
  route on the same data, identical point values. [Independent replay](https://github.com/lazarevtill/pets2human/pull/101#issuecomment-7988045027) at
  `afec5e0`: pass, both JSON files byte-identical, 56 dogs and every planned number reproduced with
  its own code. No fresh-data replication.
- Links: [LOG.md](../../LOG.md) row for PR #101, [SOURCES.md](../../SOURCES.md#use-log) use-log row
  for PR #101, [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) row for PR #101: no discovery
  changed.
- Independence: #97 measured dF within dog but read no listener answers. #99 tested a situation
  label (stranger sex, and stranger size) on 23 or 33 dogs and the heavier-dog control. It did not
  score choices against any acoustic cue. #52 predicts weight from dF without listeners. The paper's
  Table S9 is answer-level with a listener intercept only. No open, merged or closed PR or remote
  branch asks this question (checked 2026-12-23 with `gh pr list --state all --limit 300` and
  `git ls-remote --heads origin`, before this commit).
