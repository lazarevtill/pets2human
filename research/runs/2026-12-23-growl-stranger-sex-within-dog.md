# Run: within the same dog, does growl formant spacing differ between a threatening man and a threatening woman?

- Status: **proposed.** Plan frozen at this commit. Nothing scored.
- Species and scope: dogs. One published table of measured growls (S180). The 23 dogs that met a
  threatening man in one test and a threatening woman in the other. Reanalysis of the authors'
  measurements; no audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first self-check. An
  independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-growl-stranger-sex-within-dog`
  from `9c9343b`; Python 3.13 with numpy; 2026-12-23. Command fixed with the harness (below).
- Dataset source, pinned version and permitted use: S180 ESM 1, SHA-256 pinned below. CC BY 4.0.
  Local analysis of one sheet; only aggregate numbers and original code are published.
- Creator, collection and annotation credits, source and terms links, changes and applicable
  notices: see [Source](#source).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `acoust`, columns `pitchm`, `dF`, `cl`, `dog`, both `g`, `t`, `s`. Non-commercial
  research. Growls are averaged per dog and test. No row, dog code, file name or per-dog value is
  published. No model is trained or tuned.
- Documented basis for each step and any unresolved gap: the article's CC BY 4.0 statement and its
  data statement (all data in the supplement). No new animal data.
- Labels and meaning: stranger sex (second `g`) and stranger size class (`s`) are **situation
  labels about the recipient** of the growl. `t` is test order. `dF`, `pitchm` and `cl` are the
  authors' measurements of each growl. No intent, deception or meaning is inferred.
- Hypothesis / competing explanation: see [Question](#question) and [Rivals](#rivals).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule).
- Split rule, unique group counts, duplicate and overlap audit: no train/test split, because
  nothing is fitted. Dogs are the unit and the resampled group. 23 eligible dogs, 11 man-first and
  12 woman-first. See [Eligibility](#eligibility).
- Baseline, comparison and primary metric: baseline is zero shift (no addressee effect).
  Primary metric: order-balanced mean within-dog difference in dF, man minus woman, in Hz.
- Seed, validation procedure, resource budget and stop condition: seed 20261223. Scored once.
  Seconds of CPU.
- Results: not yet run.
- Control outcome and plausible remaining confounds: not yet run. See [Controls](#controls).
- Reproduction artifacts (public, payload-free): added with the result.
- Conclusion, no stronger than the evidence: not yet run.
- One next discriminating test: added with the result.

## Question

In the S180 growl table, 23 dogs growled at a threatening man in one test and at a threatening
woman in the other. Within each dog, is the mean formant dispersion (dF) of the growls toward the
man different from that toward the woman? Dogs are the units and test order is handled.

**Prior claims.**

- [Bálint, Faragó, Miklósi and Pongrácz (2016)](https://doi.org/10.1007/s10071-016-1019-9), the
  recording study, abstract: "Dogs with a female owner, or those dogs which came from a household
  where both genders were present, reacted with growls of lower values of the Pitch–Formant
  component (including deeper fundamental frequency and lower formant dispersion) to threatening
  men." That analysis covered 64 dogs and all three stranger pairings. Owner gender is not in this
  sheet.
- [Pongrácz and coauthors (2024)](https://doi.org/10.1007/s00265-024-03452-9) played 215 of these
  growls to people. Listeners judged a dog "larger" when it was threatened by a female
  experimenter and when it growled at a larger person. Length mattered most for female strangers;
  dF difference mattered most for male strangers. On this they build the claim of "functionally
  deceptive vocalizations".

The two prior directions differ: lower dF toward men (2016), "larger" toward women as judged by
listeners (2024). The test is two-sided. Its direction is reported against both.

**Why it matters.** A translator that reads caller size or identity from a growl assumes the cue
is stable within a dog. [PR #52](https://github.com/lazarevtill/pets2human/pull/52) found that dF
predicts an unseen dog's weight in this table. If dF shifts with the addressee, the size readout
needs that context. If a tight interval excludes a meaningful shift, the premise that dogs change
signalled size with the opponent is qualified at the dog level, for this subset. Either way the
test separates a recipient situation label from the caller's fixed traits.

## Source

Péter Pongrácz, Petra Dobos, Borbála Zsilák, Tamás Faragó and Bence Ferdinandy, ['Beware, I am large
and dangerous' – human listeners can be deceived by dynamic manipulation of the indexical content of
agonistic dog growls](https://doi.org/10.1007/s00265-024-03452-9), Behavioral Ecology and
Sociobiology 78:37, 2024. Growls recorded by Bálint, Faragó, Miklósi and Pongrácz for their
[2016 study](https://doi.org/10.1007/s10071-016-1019-9). Source ID **S180** (already in the ledger).

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1, data workbook](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |

**Terms.** The article is open access under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Its data statement puts all data in the supplement. The file states no other terms. CC BY 4.0
allows analysis and adaptation with credit, a license link and a note of changes. **Changes:**
growls averaged per dog and test, differenced within dog, reduced to aggregate estimates. The
workbook stays outside Git. Dog codes, dog names, file names and the listener sheets are never
published. Bálint and coauthors (2016) are cited for the recordings and the prior claim (abstract
read; no new source ID needed, the S180 row already credits them).

**Column meanings** (from [PR #52](https://github.com/lazarevtill/pets2human/pull/52),
[PR #55](https://github.com/lazarevtill/pets2human/pull/55) and the checks below):

| Column | Meaning |
| --- | --- |
| `dog` | dog code (never published) |
| `dF`, `pitchm`, `cl` | formant dispersion (Hz), mean f0 (Hz), growl length (s) |
| first `g` | stranger pairing: `m` two men, `f` two women, `g` one of each |
| second `g` | stranger sex in that test: 1 man, 2 woman (it equals `s_gender` in the playback sheet for all 215 growls, PR #55) |
| `t` | test 1 or 2 (at least 3 days apart) |
| `s` | stranger size class within sex: **1 large, 2 small** (checked below) |

## Eligibility

- Rows with an empty `dog` cell are footer totals and are dropped. Expect 215 growls, 56 dogs.
- Eligible: dogs with first `g` = `g` and at least one growl toward each stranger sex. Expected 23.
- The harness **stops** without scoring if: the workbook SHA-256 differs; the `acoust` header
  differs from `sound, pitchm, dF, cl, dog, w, g, t, s, g, id`; there are not 215 growls and 56
  dogs; a used value is missing or not numeric; stranger sex or `s` varies within one dog's test;
  a mixed dog has the same stranger sex in both tests; or a same-sex dog's two tests differ in
  stranger sex.

**Design counts, read before this commit (no dF, pitch or length value opened):**

| Group | Dogs | Order | Growls per test (dogs) |
| --- | --- | --- | --- |
| Mixed (`g`) | 23 | man first 11, woman first 12 | 2 and 2 (19); 1 and 2 (4) |
| Two men (`m`) | 15 | large first 9, small first 6 | 2 and 2 (14); 2 and 1 (1) |
| Two women (`f`) | 18 | large first 10, small first 8 | 2 and 2 (14); 2 and 1 (2); 1 and 2 (2) |

In the mixed group, the two strangers share a size class for 16 dogs (8 man-first, 8 woman-first).
The man is the large one and the woman the small one for 3 dogs; the reverse for 4.

## Method

**Unit.** The dog. For each eligible dog and test, take the mean of its growls. Let
e = test 2 mean − test 1 mean.

**Estimand.** θ = mean dF toward the man − mean dF toward the woman, within dog.

**Primary estimator (frozen).** Both order strata have at least 5 dogs (11 and 12), so the
estimator is the equal-weight mean of the two strata:

θ̂ = ½ × (mean of d over man-first dogs + mean of d over woman-first dogs), with d = man − woman.

Equivalently θ̂ = ½ × (mean e of woman-first dogs − mean e of man-first dogs). Any additive order
effect δ (test 2 − test 1) cancels: man-first dogs give d = θ − δ, woman-first dogs d = θ + δ.

**Test (frozen).** Exact two-sided permutation of the order labels across the 23 dogs, keeping 11
man-first and 12 woman-first: all 1,352,078 splits. p = share of splits with |θ̂| at least the
observed |θ̂| (to 1e-9 Hz). This is the classic test for a two-period crossover. It allows any
additive order effect. It assumes the order each dog received is unrelated to how its growls
change between tests.

The test specification proposed sign flips within order strata. That test also assumes there is
no order effect. It is reported once for comparison (100,000 draws, seed 20261223) and cannot
change the verdict.

**Interval.** 95% percentile interval from 10,000 dog bootstraps, resampling dogs with replacement
within each order stratum. Seed 20261223.

**Margin.** M = 0.2 × SD (n − 1) of the 56 dog means of dF, pooled over both tests and all groups.
It uses no stranger label. The same rule gives a margin for pitch and length (reported only).

**Secondary outcomes.** The same estimator, exact test and interval for `pitchm` and `cl`. Holm
correction over the three outcomes (dF, pitch, length) is reported. The verdict uses dF's
unadjusted p alone. Secondaries cannot change it. The 2024 paper says length drove listener
choices for female strangers.

## Decision rule

Fixed before scoring. Applies to dF.

- **Supported within scope:** exact p < 0.05 and the 95% interval excludes 0. Direction reported:
  θ̂ < 0 agrees with Bálint (2016), lower dF toward men.
- **Contradicted within scope (falsifier for a meaningful main shift):** the 95% interval lies
  inside ±M. This reads: no within-dog dF shift as large as M toward one stranger sex in these 23
  dogs.
- **Inconclusive:** anything else.

**Forecast:** inconclusive. The published effect depended on owner gender, which this sheet
lacks; 23 dogs; about 2 growls per test. The forecast is not a threshold.

## Rivals

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Dogs shift dF with the stranger's sex | θ̂ away from 0, both orders agree in sign | Primary test |
| Order (habituation or sensitisation over tests) | d has opposite signs by order; same-sex dogs show test 2 − test 1 shift | Order-balanced estimator; control 1 |
| Stranger stature, not sex | Same-sex dogs shift dF between large and small strangers | Control 2; robustness 5 |
| Averaging hides single growls | One growl per test gives a different answer | Control 4 |
| One dog carries the result | Estimate swings when one dog is removed | Control 3 |
| Owner gender moderates the effect (Bálint 2016) | Effect only in some households; diluted here | **Not testable:** no owner gender in `acoust` |

## Controls

Run once with the primary. Reported whatever they show. None can change the verdict.

1. **Order shift.** In the 33 same-sex dogs (stranger sex constant), the mean of e = test 2 −
   test 1 for dF, with a dog-bootstrap interval (10,000) and a sign-flip p (100,000 draws). Also
   the mixed group's own order estimate, ½ × (mean e man-first + mean e woman-first).
2. **Stranger stature.** In the 33 same-sex dogs, large minus small stranger, same crossover
   estimator: ½ × (mean e of small-first dogs − mean e of large-first dogs), sequence strata pooled
   over the two groups. p: order labels permuted within each group (`m`, `f`), 100,000 draws.
   Interval: bootstrap within group × order, 10,000. For dF, pitch and length.
3. **Leave one dog out.** Lowest and highest θ̂ over the 23 drops.
4. **One growl per test.** The first-listed growl per dog and test in sheet order instead of the
   mean. Same estimator, exact test and interval.
5. **Same size class.** The 16 mixed dogs whose two strangers share a size class (8 and 8). Same
   estimator, exact test (12,870 splits) and interval.

Anything decided after seeing results is labelled exploratory.

## Data already inspected

- By the project: PR #55 read the `acoust` header, code sets of both `g` columns, `t` and `s`,
  growls per dog and per test, the playback sheet's column names and that its `group` and
  `s_gender` match the two `g` columns. PR #52 (draft) used dF, pitch, length and weight as dog
  means for a weight regression, including first-test-only and second-test-only fits and a
  dF-pitch correlation across dogs (0.56). It never split growls by stranger sex or size.
- By this agent, before this commit: the article abstract and methods on recording; the Bálint
  (2016) abstract; the workbook digest. In `acoust`: only `dog`, both `g`, `t` and `s` per growl,
  to count the table above. In the playback sheet `data`: its column names, and for the 215
  `acoust` growls the columns `sound1`/`sound2`, `s_size1`/`s_size2`, `s_h1`/`s_h2` and
  `s_w1`/`s_w2`, to set the direction of `s`. `s` equals `s_size` for every matched trial. Within
  each stranger sex, the four code-1 strangers are taller and heavier on average than the four
  code-2 strangers, so 1 is large. Only that direction is used. No stranger measurement is
  published.
- **Not inspected:** any value of `dF`, `pitchm`, `cl` or `w` in this run, and any relation between
  them and a stranger label.

## Independence

No PR or branch tests a within-dog stranger effect on S180. PR #52 asks whether dF predicts body
weight between dogs. PR #55 asked about dog sex and stopped. PR #66 uses S166, a different study.
This run reuses #55's workbook reader. It shares the source and recordings with Bálint (2016) and
the 2024 paper, so it is a reanalysis, not a replication. It differs in unit (each dog once), in
subset (the 2024 selection of at most two growls per test) and in handling order by design.

## Handoffs and track record

- Track: new, `[NEW]` until GitHub assigns the PR number. Related to T-6's body-size rival through
  PR #52. Plan commit: this commit.
- Owner @lazarevtill. Data steward, analyst and first self-check: Claude Code (Opus 5.5), one agent
  in all three roles. An independent checker agent replays afterwards.
