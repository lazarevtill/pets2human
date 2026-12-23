# Run: within the same dog, do listeners call the growl with narrower formant spacing the "larger dog", with dogs as units?

- Status: **proposed**. Plan frozen in this commit, before any choice column was read.
- Species and scope: dog growls, judged by human listeners. One published online listening study
  (S180), reanalyzed. No sound is played, fetched or published. The outcome is a human size
  judgement of a growl. It says nothing about the dog's real size, intent or deception, and no
  meaning is translated.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An
  independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-s180-formant-choice-within-dog`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1, the merged standard-library workbook
  reader in `experiments/growl_sex_label_audit.py`; 2026-12-23. Planned command under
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-99 (listener size choice of
  growls, [PR #99](https://github.com/lazarevtill/pets2human/pull/99)). Method parent T-66
  ([PR #66](https://github.com/lazarevtill/pets2human/pull/66)). Same growls as
  [#97](https://github.com/lazarevtill/pets2human/pull/97) and
  [#52](https://github.com/lazarevtill/pets2human/pull/52). Plan commit: this commit. PR: to follow.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner,
  steward, analyst and first self-checker, in sequence. An independent checker agent replays later.
- Independence: #97 measured dF within dog but read no listener answers. #99 tested a situation
  label (stranger sex, and stranger size) on 23 or 33 dogs and the heavier-dog control. It did not
  score choices against any acoustic cue. #52 predicts weight from dF without listeners. The paper's
  Table S9 is answer-level with a listener intercept only. No open, merged or closed PR or remote
  branch asks this question (checked 2026-12-23 with `gh pr list --state all --limit 300` and
  `git ls-remote --heads origin`, before this commit).
