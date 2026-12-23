# Run: T-6 · does growl formant spacing predict an unheard dog's body weight?

- Status: **supported within scope** (a positive control; the answer was partly foreseeable).
  The plan was frozen in `f2f7919`. The analyst committed the harness locally in `4762a04`
  before scoring and pushed it with the result in `34c55c4`. The reserved dogs were scored
  once. A separate agent replayed the analysis and refitted the models. **Process gap.** The original fit ran
  without approval. See [Training guard](#training-guard) for the scope of the later self-check.
- Species and scope: dogs. One published table of 215 growls from 56 dogs, recorded in one lab
  setup (a threatening stranger approaches). Reanalysis of measured values; no audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first checker. A separate
  agent reviewed the PR after seeing the results.
- Repository commit, runtime version, date, command: branch `ext-growl-formant-weight` from
  `49cad9a`; Python 3.13, numpy 2.4.6, scipy 1.17.1; 2026-12-22.
  `python -m experiments.ext_growl_weight WORKBOOK --out RESULT.json`
- Dataset source, pinned version and permitted use: see [Source](#source). Local analysis of one
  sheet; only aggregate numbers and original code are published.
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  see [Source](#source).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `acoust` of ESM 1 only. Non-commercial research. Growls are averaged per dog and fitted
  locally. No row, dog code, file name or per-dog value is published.
- Documented basis for each step and any unresolved gap: the article's CC BY 4.0 statement. The
  supplement states no other terms. No new animal data: the growls come from the original
  study (Bálint et al. 2016), and only the published measurements are used.
- Labels and meaning: `w` is per-dog body weight (metadata). `dF`, `pitchm` and `cl` are the
  authors' measurements of each growl. No situation, intent or meaning is predicted.
- Hypothesis / competing explanation: see [Plan](#plan).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule).
- Split rule, unique group counts, duplicate and overlap audit: leave one dog out; 56 dogs and 215
  growls (47 dogs with 4 growls, 9 with 3). No acoustic triple is shared by two dogs. Breed is unknown.
- Baseline, comparison and primary metric: training-mean weight; held-out R² and Spearman rho.
- Seed, validation procedure, resource budget and stop condition: seed 20261222; no tuning;
  one scoring run of about a minute of CPU.
- Results: dF held-out R² 0.30 (0.04 to 0.54), rho 0.49 (0.14 to 0.67), p = 0.0005. Pitch alone
  does about as well. See [Results](#results).
- Control outcome and plausible remaining confounds: all five controls hold. Breed-mates in
  training are not ruled out. See [Control results](#control-results).
- Reproduction artifacts (public, payload-free): [result JSON](2026-12-22-ext-growl-formant-weight.json),
  [harness](../../experiments/ext_growl_weight.py), [tests](../../tests/test_ext_growl_weight.py).
- Conclusion, no stronger than the evidence: in these 56 dogs, growl formant spacing predicts an
  unseen dog's weight better than the training mean, in the classic direction. It explains about
  a third of the spread in log weight. Pitch explains about as much.
- One next discriminating test: hold out whole breeds. See [Next test](#next-test).

## Plan

**Question.** In a lab table of 56 dogs (22 breeds and mongrels, one threatening-stranger setup),
does growl formant dispersion (dF) predict a held-out dog's body weight better than the training
mean? Does it do better than pitch or growl length?

**Why it matters for T-6.** [T-6](2026-12-21-dogspeak-split-inflation.md#limits) found a breed
signal on unheard DogSpeak dogs, but body size could explain it. DogSpeak has breed and no measured
size. This table has measured weight and the authors' dF, pitch and length for every growl. It asks
whether a size cue exists in these acoustic measures on unseen dogs, and how strong it is. It does
not test breed recognition itself.

**Prior work.** This is partly foreseeable, so it is a positive control.

- [Riede and Fitch (1999)](https://doi.org/10.1242/jeb.202.20.2859): vocal tract length, body mass
  and formant dispersion correlate in dogs from 2.5 to 50 kg.
- [Taylor, Reby and McComb (2008)](https://doi.org/10.1121/1.2896962): growl formant dispersion is
  strongly predictive of weight; pitch only weakly.
- [Bálint, Faragó, Miklósi and Pongrácz (2016)](https://doi.org/10.1007/s10071-016-1019-9), the
  source of these growls: dogs growled with lower pitch and formants at some strangers. So dF also
  shifts within a dog with the situation.
- [Pongrácz and coauthors (2024)](https://doi.org/10.1007/s00265-024-03452-9) used these growls for
  a listening test. Their third model tested weight and height differences within growl pairs; they
  did not fit weight from dF on held-out dogs.

None of these reports a held-out-dog prediction score. Earlier work reports in-sample correlations.

**Competing explanations**

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| dF carries a size cue that transfers to new dogs | R² above 0, slope negative | Primary test |
| No usable cue on new dogs | R² at or below 0 | Falsifier |
| Pitch or growl length carries the same information | Rival R² as high as dF | Rival arms, paired differences |
| Test group (stranger sex mix) drives both weight and dF | Link vanishes when weights are shuffled only within group | Control 2 |
| Averaging growls hides that single growls are unreliable | Single-growl R² far below the dog-mean R² | Control 3 |
| The stranger encounter changes dF enough to hide size | R² differs between first and second test | Control 4 |
| One or two extreme dogs carry the result | R² swings when one dog is removed | Control 5 |
| Breed-mates in training share both size and vocal tract shape | Inflated R² | **Cannot be ruled out**: no breed column in the sheet |

## Source

Péter Pongrácz, Petra Dobos, Borbála Zsilák, Tamás Faragó and Bence Ferdinandy, ['Beware, I am large
and dangerous' – human listeners can be deceived by dynamic manipulation of the indexical content of
agonistic dog growls](https://doi.org/10.1007/s00265-024-03452-9), Behavioral Ecology and
Sociobiology 78:37, 2024. Growls recorded by Bálint, Faragó, Miklósi and Pongrácz (2016) at ELTE,
Budapest. Source ID **S180**, first proposed as S68, which PR #50 had already taken for another source.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1, data workbook](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |
| [ESM 2, supplementary tables](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM2_ESM.docx) | 34,631 | `b5014ebf1b18535eec6325084f8cc2a229068788c2e54d1f5a9ca42210e73fc4` |

**Terms.** The article is open access under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Its data statement says all data are in the supplement. Neither file states other terms. CC BY 4.0
allows analysis and adaptation with credit, a license link and a note of changes. **Changes:**
growl values averaged per dog, weight log-transformed, models fitted, results reduced to aggregate
scores. The workbook stays outside Git. Its other six sheets hold dog names and human listener data;
the harness never opens them.

**Column meanings.** The paper does not define the column codes. They were mapped from the methods
and from category counts only (see [Data already inspected](#data-already-inspected)):

| Column | Meaning | Evidence |
| --- | --- | --- |
| `dog` | dog | 56 codes, 3 or 4 growls each, as in the paper |
| `w` | body weight, kg | one value per dog; checked against the printed mean before scoring (below) |
| `dF` | formant dispersion, Hz | name; checked against the printed mean |
| `pitchm` | mean fundamental frequency, Hz | name; checked against the printed mean |
| `cl` | growl length, s | name; checked against the printed mean |
| `g` (first) | test group: two male (`m`), two female (`f`) or mixed (`g`) strangers | 15, 18 and 23 dogs, as in the paper |
| `t` | first or second test | 106 and 109 growls, as in the paper |
| `g` (second), `s` | stranger sex and size class | vary within dog as the design implies; not used |
| `id`, `sound` | pair and file codes | not used, never printed |

The sheet has no height column, so the planned height arm is dropped. Dog sex is not in this sheet.

## Eligibility and checks before scoring

- Rows with an empty `dog` cell are footer totals and are dropped. Expect 215 growls, 56 dogs.
- The harness **stops** (audit only, no score) if any of these fail:
  1. the workbook SHA-256 differs from the pinned digest;
  2. the `acoust` header differs from `sound, pitchm, dF, cl, dog, w, g, t, s, g, id`;
  3. not 215 growls and 56 dogs, a value is missing or not numeric, or `w` varies within a dog;
  4. the dog-level mean or SD of `w` is more than 0.1 kg from the printed 18.04 and 9.16 kg
     (SD with either n or n − 1);
  5. a growl-level mean or SD of `pitchm`, `dF` or `cl` is more than 1% (or 0.01, whichever is
     larger) from the printed 122.26 and 46.39 Hz, 1113.50 and 325.33 Hz, 1.45 and 1.23 s.
- Duplicate audit: count exact repeats of the (pitchm, dF, cl) triple across dogs. Report only.

## Method

**Unit.** The dog. Features are the mean of its growls. Outcome y = natural log of weight.

**Primary arm.** Leave one dog out. Fit ordinary least squares y = a + b·dF on the other 55 dogs.
Predict the held-out dog.

**Baseline.** For each held-out dog, the mean y of the other 55 dogs.

**Metrics.**

- Held-out R² = 1 − Σ(y − ŷ_model)² / Σ(y − ŷ_baseline)², over the 56 held-out predictions.
  R² ≤ 0 means no better than the training mean.
- Spearman rho between predicted and true weight.
- Also reported: the same R² on the kg scale (exp of the prediction against the training mean in kg).

**Rivals.** The same arm with `pitchm` alone and with `cl` alone.

**Secondary.** Ridge regression (alpha 1) on all three features, standardized with the training
dogs' means and SDs inside each fold; the intercept is not penalized. Nothing is tuned.

**Uncertainty.** Seed 20261222.

- 95% intervals: 2,000 bootstrap samples of the 56 dogs. Each sample reruns the whole leave-one-out
  fit. Copies of a dog are held out together, so a dog never helps predict itself. Percentile
  intervals for R², rho, the dF slope, and the paired R² differences dF − pitch and dF − length
  (all arms on the same samples).
- p-value: 2,000 permutations of weight across dogs; the whole leave-one-out reruns each time.
  One-sided p = (1 + count of permuted R² ≥ observed) / 2,001. Same for each rival.
- Slope: the dF slope fitted on all 56 dogs, with its bootstrap interval.

## Decision rule

Fixed before scoring. Applies to the dF arm.

- **Supported within scope:** R² > 0, permutation p ≤ 0.05, and the rho interval lies above 0.
- **Contradicted within scope (falsifier met):** R² ≤ 0, or the rho interval does not lie above 0.
  This reads "no usable size cue on unseen dogs in this sample"; the R² interval states how large a
  cue remains possible.
- **Inconclusive:** anything else (R² > 0 and rho above 0, but p > 0.05).
- **Direction:** a bootstrap slope interval entirely above 0 contradicts the classic cue (higher dF
  for heavier dogs). Entirely below 0 agrees with it. Otherwise unresolved.
- **Rivals:** dF beats a rival if the paired R² difference interval lies above 0; the rival beats
  dF if it lies below 0; otherwise they are not separated.

**Forecast.** Lower dF for heavier dogs; R² roughly 0.2 to 0.5; pitch weaker than dF; length near 0.
The forecast is not a threshold.

## Controls and robustness

Reported whatever they show; none can turn the verdict positive.

1. *Shuffled weights.* The permutation null above.
2. *Within-group shuffle.* Permute weight only within the test group (`m`, `f`, mixed), 2,000 times.
   If group drives both weight and dF, p rises well above the primary p.
3. *One growl.* Train on the other dogs' means as in the primary arm; predict each growl of the
   held-out dog separately. R² over growls, each dog weighted equally, against the same baseline.
4. *One test.* Rerun the primary arm with features from first-test growls only, then second-test
   growls only. All 56 dogs growled in both tests.
5. *Influence.* Drop each dog from the whole analysis in turn; report the lowest and highest R².

Anything decided after seeing the results is labelled exploratory.

## Data already inspected

- T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19)) read the record page and noted
  weight, height and 56 dogs.
- Proposal stage, 2026-12-22: sheet names, header rows and distinct-value counts per column.
- Planner, 2026-12-22: Crossref license, file sizes, a summary of the methods.
- This agent, 2026-12-22, before this commit: the article methods and data statement; the ESM 2
  text (model tables only, no column key); the workbook SHA-256. In sheet `acoust` only: header,
  row count, distinct and missing counts per column, the code sets of `g`, `t`, `s` and the second
  `g`, which codes stay constant within a dog, growls per dog and per test, and that each file name
  belongs to one dog. `w` has 31 distinct values and never varies within a dog.
- **Not inspected:** any value, mean or spread of `w`, `dF`, `pitchm` or `cl`, and any relation
  between them. The other six sheets were not opened; the reader streamed the shared-string table
  and kept only the entries `acoust` uses.

## Independence

T-6 ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)) used DogSpeak web barks with breed
and no measured size. This is a separate lab sample of growls with measured weight, from one
recording setup. No run or PR uses this source. Another test in this batch (Q03) may use the same
file for split inflation and sex, a separate question.

## Results

Scored once on 2026-12-22. All checks before scoring passed: the workbook digest, the header,
215 growls from 56 dogs, and the printed summaries. Weight: mean 18.04 kg, SD 9.20 (n − 1) or 9.12
(n), against the printed 9.16; within the frozen 0.1 kg. The acoustic means and SDs match the
printed values to the last digit (SD with n − 1).

**Primary and rival arms.** Leave one dog out, log weight, 56 held-out dogs. Intervals: 2,000 dog
bootstraps. p: 2,000 weight permutations, one-sided; 0.0005 is the smallest possible value.

| Arm | Held-out R² | 95% interval | Spearman rho | 95% interval | p | R² in kg (95% interval) |
| --- | --- | --- | --- | --- | --- | --- |
| **dF** | **0.299** | 0.038 to 0.538 | **0.489** | 0.140 to 0.673 | 0.0005 | 0.201 (−0.007 to 0.421) |
| Pitch | 0.288 | 0.056 to 0.487 | 0.427 | 0.052 to 0.612 | 0.0005 | 0.195 (0.009 to 0.380) |
| Length | −0.060 | −0.287 to 0.068 | −0.979 ¹ | −0.942 to 0.130 | 0.91 | −0.108 (−0.277 to 0.019) |
| Ridge, all three | 0.345 | 0.016 to 0.574 | 0.544 | 0.170 to 0.691 | 0.0005 | 0.275 (0.028 to 0.448) |

¹ Not a real negative link. When a feature carries nothing, each held-out prediction is close to
the mean of the other dogs, and that mean falls as the held-out dog's own weight rises. The ranks
then run backwards. The same pull makes every rho in this table slightly conservative.

**Paired differences in R²** (same bootstrap samples):

| Comparison | Difference | 95% interval | Reading |
| --- | --- | --- | --- |
| dF − pitch | +0.012 | −0.230 to +0.241 | not separated |
| dF − length | +0.359 | +0.070 to +0.697 | dF better |
| dF − ridge, all three | −0.046 | −0.218 to +0.153 | not separated |

**Direction.** Fitted on all 56 dogs, log weight falls by 0.103 per 100 Hz of dF (95% interval
0.066 to 0.145). A dog whose growls have 100 Hz lower formant spacing is about 11% heavier (7% to
16%). This agrees with the classic cue.

**Decision.** R² > 0, p ≤ 0.05 and the rho interval above 0: **supported within scope**. Direction:
agrees with the classic cue. Rivals: dF beats growl length; dF and pitch are not separated.

**Forecast check.** Lower dF for heavier dogs: met. R² 0.2 to 0.5: met (0.30). Length near 0: met.
Pitch weaker than dF: **not met**. Pitch did about as well.

## Control results

| Control | Result | Reading |
| --- | --- | --- |
| 1. Weights shuffled across dogs | p = 0.0005 | far above chance |
| 2. Weights shuffled only within test group | p = 0.0005 | the stranger-sex mix does not create the link |
| 3. One growl at a time | R² 0.250 (dog mean: 0.299) | a single growl keeps most of the cue |
| 4. First test only / second test only | R² 0.222 (rho 0.43) / 0.285 (rho 0.45); p = 0.0005 each | the cue survives either encounter |
| 5. Drop each dog from the analysis | R² 0.236 to 0.353 | no single dog carries it |

**Exploratory, chosen after scoring** (`--describe`; plain correlations across dog means, no model):
in-sample Spearman rho with weight is −0.56 for dF, −0.48 for pitch and −0.02 for length. dF and
pitch correlate at r = 0.56 across dogs. So the two features share much of their size information;
this fits the ridge model gaining little over dF alone.

## Training guard

This machine runs a local ml-pipeline guard. It blocks model training until the user approves
gates in a pipeline file. The guard did not flag this harness: it solves least squares directly in
numpy, with no library model object, and it ran before the agent knew the guard existed.
Afterwards the guard blocked a scikit-learn self-check of the same numbers. The agent left
the guard in place and reported only the additional correlations at that stage. [PR #43](https://github.com/lazarevtill/pets2human/pull/43) subsequently completed its own analysis.

**Scope of the later instruction.** On 2026-12-23 the owner directed agents to continue work
permitted by law and the applicable licence. The [analyst’s account of that instruction](https://github.com/lazarevtill/pets2human/blob/cbf607172ceca20543ce4fef3de84ef5b8bdf19f27214681c8aa2989c9d165ac/research/runs/2026-12-22-ext-growl-formant-weight.md#training-guard)
records the basis for the later local self-check of the published S180 measurements. The
[maintainer review](https://github.com/lazarevtill/pets2human/pull/52#issuecomment-7999064808)
asks for a separate decision on the original fit. That fit ran without the required approval on
2026-12-22. The later instruction does not authorize it retroactively. The owner has not reviewed
the figures or a data profile. Acceptance of this historical result remains open.

The later self-check used scikit-learn 1.7.2 to refit every model once per
held-out dog. It gave the same held-out R² and rho as the harness to four decimals for all four
models (dF 0.2992 and 0.4893; pitch 0.2876 and 0.4270; length −0.0599 and −0.9790; ridge 0.3454 and
0.5439).

## Evidence strength

Moderate for "a size cue exists in these growls and transfers to unseen dogs"; weak for its size.
One lab sample of 56 dogs, one setup, a wide interval (R² 0.04 to 0.54), scored once by a frozen
harness. The answer was foreseeable from earlier in-sample work, so this is a positive control, not
a discovery. A second Claude agent replayed the output byte for byte and matched the three
single-feature models with its own refit; that is the same data, not new dogs.

## Limits

- Breed is not in the sheet. Dogs of the same breed may sit on both sides of a split and share
  both size and vocal tract shape. That could inflate R².
- dF and pitch are the authors' measurements. This paper does not describe how dF was measured; the
  recording study (Bálint et al. 2016) does. Measurement error is unknown here.
- How weight was taken (scale or owner report) is not stated.
- One context (a threatening stranger), growls only, adult family dogs. Nothing here says the cue
  works for barks, such as T-6's DogSpeak clips.
- On the kg scale the dF interval touches 0 (−0.007 to 0.421): errors on heavy dogs are large.
- Pitch did as well as dF. This sample cannot say which cue is better.
- Weight is metadata about the caller. Nothing here concerns situation, intent or meaning.

**What it means for T-6.** In this sample, measured growl formant spacing and pitch each
predicted body weight for dogs left out of fitting. This analysis did not test what listeners
can hear. Whether size contributes to breed classification from barks remains open. A
size-matched breed comparison could test that possibility.

**What it means for the translator goal.** Growl pitch and formants shift with the caller's size.
A translator that reads situation from these features must first allow for size.

## Next test

Rerun the frozen dF arm with whole breeds held out instead of single dogs. The breed would have to
come from a new plan that reads only a breed column (if another sheet has one) or from the authors.
A positive held-out R² would support transfer to the tested breeds. A drop to zero could reflect
breed overlap in the original split, smaller training sets or a shift in the weight distribution.

## Reproduction

```sh
python -m pip install -r experiments/ext_growl_weight_requirements.txt
# WORKBOOK: ESM 1 of 10.1007/s00265-024-03452-9, SHA-256 6c270d82…585 (see Source)
python -m experiments.ext_growl_weight WORKBOOK --out result.json   # scored result, about a minute
python -m experiments.ext_growl_weight WORKBOOK --describe          # exploratory correlations
python -m unittest tests.test_ext_growl_weight                      # synthetic checks
```

The output should match the [result JSON](2026-12-22-ext-growl-formant-weight.json) exactly
(SHA-256 `2531d934a44fba717ac807999b4abf29abbefa031b00a3b660e6d6ab418464d9`).

## Handoffs and track record

- Track T-6; parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit `f2f7919`;
  harness `4762a04`; [PR #52](https://github.com/lazarevtill/pets2human/pull/52).
- Owner @lazarevtill. Claude Code (Opus 5.5) handled data stewardship, analysis and the first check.
- First check by the same agent: the synthetic tests show the vectorized leave-one-out equals
  explicit refits, with and without bootstrap copies, and that a planted cue is found and a null
  one is not. The workbook matched every printed summary.
- Independent check: a second Claude agent, not blind (it had this PR), checked head `34c55c4` on
  2026-12-22 ([comment](https://github.com/lazarevtill/pets2human/pull/52#issuecomment-7937223586)): pass. Byte-identical replay, and its own reader and refit matched.
- Library self-check with scikit-learn on 2026-12-23 by Claude Code (Opus 5.6), under the later
  instruction: all four models match.
- Open: no human check and no new dogs.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S180,
  [discovery review](../../DISCOVERY_REVIEWS.md).
