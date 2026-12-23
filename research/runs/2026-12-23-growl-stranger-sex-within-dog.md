# Run: within the same dog, does growl formant spacing differ between a threatening man and a threatening woman?

- Status: **inconclusive** under the frozen rule, as forecast. Plan frozen in `8a1ca54`; harness
  committed in `ad176b7` before scoring; the 23 dogs scored once on 2026-12-23.
- Species and scope: dogs. One published table of measured growls (S180). The 23 dogs that met a
  threatening man in one test and a threatening woman in the other. Reanalysis of the authors'
  measurements; no audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first self-check. An
  independent checker agent replayed head `ebd0f46` on 2026-12-23 and passed it
  ([check](https://github.com/lazarevtill/pets2human/pull/97#issuecomment-7984815618)). See [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Repository commit, runtime version, date, command: branch `loop-growl-stranger-sex-within-dog`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6 (pandas 3.1.2 for the self-check); 2026-12-23.
  `python -I experiments/growl_stranger_sex.py WORKBOOK > RESULT.json` (see [Reproduce](#reproduce)).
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
- Results: dF toward the man minus toward the woman **+57.3 Hz (95% interval −28.6 to +159.1)**,
  exact p = 0.31, 23 dogs. Margin M = 60.6 Hz. Pitch and length also near 0. See [Results](#results-2026-12-23).
  A retrospective normal approximation suggests about 60 dogs would be needed for an interval
  centered at zero to fit inside the margin at the observed spread.
- Control outcome and plausible remaining confounds: no single dog, growl choice or size-class mix
  changes the reading. Dogs that met two strangers of the same sex dropped dF by 118 Hz from test 1
  to test 2. Dogs facing a man and a woman showed no clear drop (exploratory contrast). Owner gender and stranger stature remain
  confounds. See [Control results](#control-results).
- Reproduction artifacts (public, payload-free): [result JSON](2026-12-23-growl-stranger-sex-within-dog.json),
  [exploratory JSON](2026-12-23-growl-stranger-sex-within-dog-explore.json),
  [after-check JSON](2026-12-23-growl-stranger-sex-within-dog-after-check.json),
  [harness](../../experiments/growl_stranger_sex.py), [self-check](../../experiments/growl_stranger_sex_check.py),
  [tests](../../tests/test_growl_stranger_sex.py).
- Conclusion, no stronger than the evidence: in these 23 dogs, a within-dog shift in growl dF
  between a threatening man and a threatening woman is neither shown nor ruled out. The mean
  point estimate runs against the 2016 direction (higher, not lower, toward men). The median shift
  is small (+16.9 Hz) and 15 of 23 dogs are positive (sign test p = 0.21), so no direction is shown.
- One next discriminating test: rerun the frozen estimator within dogs from female-owner or
  mixed-gender households. See [Next test](#next-test).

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

## Results, 2026-12-23

Scored once by the harness committed in `ad176b7`. All stop checks passed: digest, header, 215
growls, 56 dogs, numeric values, one stranger per test, pairing codes consistent. The growl-level
means match the paper's printed values (dF 1113.50 Hz, pitch 122.26 Hz, length 1.45 s).

**Primary (dF).** Man minus woman, within dog, order-balanced. 23 dogs, 11 man-first and 12
woman-first.

| Outcome | Estimate | 95% interval | Exact p | Holm (3) | Margin M | Man-first mean | Woman-first mean | Dogs lower toward man |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **dF (Hz)** | **+57.3** | **−28.6 to +159.1** | **0.31** | 0.93 | 60.6 | +42.2 | +72.4 | 8 of 23 |
| Pitch (Hz) | +3.9 | −6.2 to +16.3 | 0.62 | 1.00 | 8.6 | −1.5 | +9.3 | 10 of 23 |
| Length (s) | +0.09 | −0.33 to +0.53 | 0.68 | 1.00 | 0.20 | +0.40 | −0.22 | 13 of 23 |

Exact p over all 1,352,078 order splits. Intervals: 10,000 dog bootstraps within order strata.
The sign-flip p from the test specification is 0.28 for dF (0.61 pitch, 0.70 length). With an
order effect, sign flips widen the null, so that test is conservative here, not misleading.

**Decision.** p = 0.31 and the interval includes 0: not supported. The interval (−28.6 to +159.1)
is wider than ±M (±60.6): the falsifier is not met. **Inconclusive**, as forecast.

**Direction.** Both order strata point the same way: higher dF toward the man. That is against
Bálint and coauthors' (2016) lower formants toward men, and in line with the 2024 listeners, who
judged dogs larger toward women. The interval still allows a small shift either way. Read from the
interval only (not a planned rule): a mean shift toward lower dF for men larger than 29 Hz (about
half of M) lies outside it. Added after the independent check: this direction comes from the mean;
the median shift is small. See [Changes after independent check](#changes-after-independent-check-2026-12-23).

## Control results

Planned. None can change the verdict.

| Control | dF (Hz) | Pitch (Hz) | Length (s) | Reading |
| --- | --- | --- | --- | --- |
| 1. Order, 33 dogs facing two strangers of the same sex: test 2 − test 1 | **−117.6 (−179.3 to −62.8), p = 0.0002** | −1.6 (−10.3 to +6.7), p = 0.73 | −0.32 (−0.60 to −0.03), p = 0.037 | a large second-test drop in dF |
| 1. Order, 23 dogs facing a man and a woman (balanced over stranger sex) | +15.1 (−71.2 to +114.2) | +5.4 (−4.9 to +17.8) | −0.31 (−0.76 to +0.11) | no clear dF drop |
| 2. Stature, dogs facing two strangers of the same sex: large − small stranger | −43.1 (−106.0 to +12.8), p = 0.16 | −3.6 (−11.9 to +5.0), p = 0.45 | −0.05 (−0.34 to +0.22), p = 0.73 | lower dF toward larger strangers, not shown |
| 3. Leave one dog out, range of the estimate | +21.4 to +73.8 | −1.0 to +6.8 | −0.02 to +0.18 | no single dog carries the dF sign |
| 4. One growl per test | +49.7 (−37.4 to +152.7), p = 0.39 | +4.7 (−9.7 to +21.3), p = 0.65 | −0.35 (−0.90 to +0.21), p = 0.25 | same reading as the means |
| 5. Same size class, 16 dogs | +45.4 (−63.3 to +185.1), p = 0.65 | −4.3 (−13.0 to +3.0), p = 0.41 | −0.01 (−0.47 to +0.47), p = 0.97 | same reading; wider |

Control 1 p values are sign flips (100,000 draws); control 2 permutes order within the two-men and
two-women groups (100,000 draws); intervals are 10,000 dog bootstraps. Control 1 for dogs facing two strangers of the same sex
is a plain mean; 19 of 33 met the large stranger first, so about 6 Hz of it is the stature
contrast.

**What control 1 shows.** In the dogs that met two strangers of the same sex, dF fell by about
118 Hz between tests a few days apart. That is about 0.39 of the between-dog SD of dF (303 Hz).
On the slope of [PR #52](https://github.com/lazarevtill/pets2human/pull/52), 118 Hz of dF
corresponds to about 13% in estimated body weight. So a dog's dF is not fixed across sessions in
this table, whatever the cause.

### Exploratory, chosen after seeing control 1

Order shift per pairing group, balanced over the other factor (stranger size class in the same-sex
groups, stranger sex in the mixed group). `--explore`, [JSON](2026-12-23-growl-stranger-sex-within-dog-explore.json).

| Group | Dogs | dF test 2 − test 1 (Hz) | 95% interval |
| --- | --- | --- | --- |
| Two men | 15 | −91.7 | −172.4 to −14.6 |
| Two women | 18 | −151.8 | −247.1 to −76.1 |
| Same-sex, pooled | 33 | −124.1 | −185.9 to −68.8 |
| Mixed | 23 | +15.1 | −71.2 to +114.2 |
| **Mixed minus same-sex** | | **+139.2** | **+35.9 to +257.1** |

Dogs that met the same stranger sex twice growled with lower formant spacing the second time. Dogs
that met one of each showed no clear change. This was chosen after seeing control 1, so it is a lead, not a
finding. Rival readings: a carry-over that depends on meeting the same stranger sex again; the
three groups recorded at different times or settings; the 2024 authors' growl selection; chance.
The primary analysis allows an additive order effect in the mixed group. A carry-over that
differs between orders could still bias it.

**Self-check.** A second script ([check](../../experiments/growl_stranger_sex_check.py)) rebuilt the
dog means with pandas group-bys, formed man − woman directly per dog, and enumerated the order splits
with its own loop. It matched the primary estimates for all three outcomes, the exact dF p, the
leave-one-out range and the control 1 and 2 dF estimates (prints MATCH). The same agent wrote both,
and both use #55's workbook reader, so this is a self-check. After scoring, the harness gained only
the `--explore` mode; the scored path is unchanged. Rerunning it reproduced both JSON files byte for
byte. An independent replay followed ([check](https://github.com/lazarevtill/pets2human/pull/97#issuecomment-7984815618)); see the next section.

## Changes after independent check, 2026-12-23

An independent checker agent, which did not write this PR, replayed head `ebd0f46` from a clean
worktree. It read only the frozen plan and the reproduction command before writing down its own
numbers. **Decision: pass.** Both JSON files reproduced byte for byte, the self-check printed MATCH,
and the tests passed. Its own second route shares no code with this PR (its own xlsx reader, its
own enumeration of the order splits, another bootstrap seed). It matched the counts, the dF
estimate (+57.3275 Hz), the exact p (0.3103 over 1,352,078 splits), the margin, the pitch and
length estimates and control 1. Its interval with another seed was −29.1 to +158.7 Hz. It found no
leakage, miscount or tuning, and no dog code or file name in Git.

It made three minor notes. They are addressed below. **Nothing in the frozen plan, the scored
path or the scored JSON changed. The verdict stays inconclusive.** All new numbers are
exploratory: they were computed after scoring and after the check, by a new `--after-check` mode
([after-check JSON](2026-12-23-growl-stranger-sex-within-dog-after-check.json)). `analyse()` and
`explore()` are unchanged. Both earlier JSON files still reproduce byte for byte.

**1. The two order groups are different dogs.** Dog means over both tests (the mean of the two
test means), dogs facing a man and a woman only:

| Outcome | Man-first (11) | Woman-first (12) | Welch p | Exact Mann–Whitney p |
| --- | --- | --- | --- | --- |
| dF (Hz) | 952.1 | 1,114.0 | 0.027 | 0.15 |
| Pitch (Hz) | 104.4 | 116.1 | 0.30 | 0.24 |
| Length (s) | 2.18 | 0.94 | 0.021 | 0.003 |

The checker also found no clear weight difference (22.3 vs 17.3 kg, p = 0.35). This run did not
read `w`. Under the additive model, dog-level differences cancel in the within-dog contrast, so
they do not bias the primary. But this is concrete evidence that order may not have been assigned
at random. In a 2×2 crossover, this comparison of dog totals is also the standard test for a
carry-over that differs by order. It cannot tell a carry-over from a difference between the dogs.
It is low for length by both tests and for dF by Welch only. So the length secondary deserves more
caution, and the dF primary rests on the additive model. Added to [Limits](#limits).

**2. Retrospective precision check.** The standard error of the dF estimate is
49.9 Hz. A normal approximation at zero shift gives a 95% interval of about ±97.8 Hz, wider
than ±M (±60.6 Hz). At the observed spread, an interval centered at zero would need about
2.6 times as many dogs (about 60) to fit inside the margin. The analogous factors are 1.9 for pitch
and 5.2 for length. These estimates do not bound the actual bootstrap intervals or guarantee power. The plan computed no power, and this needed the
within-dog spread, which was not inspected before scoring. The forecast was inconclusive. The
frozen rule is unchanged. Added to [Limits](#limits).

**3. The direction comes from the mean.** Robust summaries of man − woman dF:

| Summary | dF (Hz) |
| --- | --- |
| Primary, order-balanced mean | +57.3 |
| Order-balanced median (½ × the two stratum medians) | +16.9 |
| 10% trimmed mean of the 23 per-dog differences | +28.2 |
| Dogs positive, sign test | 15 of 23, p = 0.21 |

The trimmed mean and the sign count use the raw per-dog differences, which keep any order effect.
In the dogs facing a man and a woman that effect was small (+15.1 Hz, control 1). The median shift is small. "Against
the 2016 direction" describes the mean point estimate only. No direction is shown.

**4. Found while fixing: the test module broke the bare CI run.** `tests/test_growl_stranger_sex.py`
imported numpy without a guard. The CI runs the suite on a bare Python, where that import fails.
It now skips without numpy and scipy, as other tests in `tests/` do. A bare Python run now passes
with this module skipped. The new mode has one synthetic test.

**5. Records.** This record, the PR body and the LOG, SOURCES and DISCOVERY_REVIEWS rows now cite
the check instead of saying a replay is pending. The original text above is kept. `scipy==1.17.1`
was added to the pinned requirements for the new mode only.

## Evidence strength

Weak for the primary question: inconclusive, a wide interval, 23 dogs, one lab. The observed
interval could not rule a meaningful shift out. Moderate for the
planned control 1 observation that dF dropped between tests in the dogs facing two strangers of the same sex (p = 0.0002), but
its cause is unknown. Weak for the exploratory contrast with the dogs facing a man and a woman. The numbers were
reproduced exactly by an independent replay with its own second route. They were not replicated on
new data.

## Limits

- **Owner gender is not in the sheet.** Bálint and coauthors (2016) found the effect only in dogs
  with a female owner or a mixed-gender household. A real effect in part of the 23 dogs could be
  diluted. The playback sheet has a column `ownergender` without a 1 or 2 growl suffix, so it
  likely describes listeners; its values were not read.
- **Stranger sex comes with stature.** Size classes are split at each sex's median, and the men
  were taller and heavier on average than the women in each class. This test cannot separate the
  stranger's sex from absolute body size.
- Order was counterbalanced in counts (11 and 12), but the papers do not say it was random. The
  exact test assumes it is unrelated to how a dog's growls change.
- *Added after the independent check.* The order groups are different dogs: man-first dogs had
  lower dF (952 vs 1,114 Hz, Welch p = 0.027, exact Mann–Whitney p = 0.15) and longer growls
  (2.18 vs 0.94 s, p = 0.021 and 0.003) over both tests. This cancels in the within-dog contrast
  under the additive model. It is also the 2×2 carry-over signal, so read the length secondary with
  more caution.
- *Added after the independent check.* At the observed spread, a normal approximation centered
  at zero gives a 95% interval of about ±98 Hz, wider than ±M. The sample size estimate is
  retrospective and approximate.
- Each stranger met several dogs, but stranger identity is not in `acoust`. Resampling dogs only
  may make the intervals too narrow.
- This is the 2024 selection: at most two low-noise growls per test from 1,496 recorded. The
  measurements are the authors'; no audio was used.
- Same recordings as the 2016 claim: a reanalysis, not a replication.
- The margin (0.2 between-dog SD) is a convention, not a known biological threshold.
- Stranger sex is a situation label about the recipient. Nothing here concerns intent, deception
  or meaning.

## Next test

Rerun the frozen estimator unchanged within the mixed-group dogs from female-owner or mixed-gender
households, the subgroup where Bálint and coauthors (2016) report the effect. This needs owner
gender keyed to the `acoust` dog codes, which only the authors hold. If the subgroup interval
excludes 0 toward lower dF for men, the 2016 effect holds at the dog level there. If it stays
around +57 Hz or inside ±M, the conditional effect is not seen within dogs. Test dates for all 56
dogs, from the same request, would also show whether control 1's second-test drop is a recording
batch. The maintainer decides whether to ask. This run contacted no one.

## Reproduce

```sh
python -m pip install -r experiments/growl_stranger_sex_requirements.txt
# WORKBOOK: S180 ESM 1, SHA-256 6c270d82…914585 (see Source)
python -I experiments/growl_stranger_sex.py WORKBOOK > result.json              # about 7 CPU seconds
python -I experiments/growl_stranger_sex.py WORKBOOK --explore > explore.json   # exploratory
python -I experiments/growl_stranger_sex.py WORKBOOK --after-check > after.json # exploratory, after the independent check
python -I experiments/growl_stranger_sex_check.py WORKBOOK result.json          # self-check, prints MATCH
python -m unittest tests.test_growl_stranger_sex                                # synthetic checks
```

The outputs should match the committed files byte for byte: [result](2026-12-23-growl-stranger-sex-within-dog.json)
SHA-256 `38d1f2ba983f566d2777e2557b4ba9d5f4689baaef1f69637732a4d4ed2d13e0`,
[exploratory](2026-12-23-growl-stranger-sex-within-dog-explore.json)
SHA-256 `be4f69a3813e08e86bad52b7bfc82fad7a72164c19442a97e77a6f0a2811f5ad`,
[after-check](2026-12-23-growl-stranger-sex-within-dog-after-check.json)
SHA-256 `54a33d1d88d3ec193140c71ffbd24f6afe13493262a6a252f822fbdc99c03f63`.

## Handoffs and track record

- Track **T-97**, new; [PR #97](https://github.com/lazarevtill/pets2human/pull/97). Related to
  T-6's body-size rival through [PR #52](https://github.com/lazarevtill/pets2human/pull/52); reuses
  the reader of [PR #55](https://github.com/lazarevtill/pets2human/pull/55). Plan commit `8a1ca54`;
  harness `ad176b7`.
- Owner @lazarevtill. Data steward, analyst and first self-check: Claude Code (Opus 5.5), one agent
  in all three roles. An independent checker agent replayed head `ebd0f46` and passed it
  ([check](https://github.com/lazarevtill/pets2human/pull/97#issuecomment-7984815618)).
- Outputs: this record, the three JSON files, the harness, the self-check and the tests. Unresolved:
  owner gender and test dates per dog.
- Check so far: self-check by the same agent, then an independent replay with its own second route,
  which matched. No fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S180 use-log row,
  [discovery review](../../DISCOVERY_REVIEWS.md): no discovery changed.
