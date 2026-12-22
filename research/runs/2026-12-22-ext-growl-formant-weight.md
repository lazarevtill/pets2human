# Run: T-6 · does growl formant spacing predict an unheard dog's body weight?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dogs. One published table of 215 growls from 56 dogs, recorded in one lab
  setup (a threatening stranger approaches). Reanalysis of measured values; no audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branch `ext-growl-formant-weight` from
  `49cad9a`; Python 3.13, numpy 2.4.6, scipy 1.17.1; 2026-12-22. Command (added with the code):
  `python -m experiments.ext_growl_weight WORKBOOK`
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
- Split rule, unique group counts, duplicate and overlap audit: leave one dog out; 56 dogs.
- Baseline, comparison and primary metric: training-mean weight; held-out R² and Spearman rho.
- Seed, validation procedure, resource budget and stop condition: seed 20261222; no tuning;
  one scoring run of a few seconds.
- Results: pending.
- Control outcome and plausible remaining confounds: pending.
- Reproduction artifacts (public, payload-free): pending.
- Conclusion, no stronger than the evidence: pending.
- One next discriminating test: pending.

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
Budapest. Proposed source ID **S68** (provisional; renumber if another PR takes S68 first).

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

Pending.

## Handoffs and track record

- Track T-6; parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit: this commit.
- Owner @lazarevtill. Data steward, analyst and first checker: Claude Code (Opus 5.5). An
  independent checker agent reviews afterwards.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S68,
  [discovery review](../../DISCOVERY_REVIEWS.md); added with the result.
