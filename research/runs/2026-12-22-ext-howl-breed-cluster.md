# Run: T-53 · does the howl-reply link to wolf-likeness survive when breed, not dog, is the unit?

- Status: **inconclusive**. The reference gate failed, so the frozen breed test did not run; the
  breed analyses below are exploratory. Plan frozen in `326a051`; amendments `b5ef0fb` (before
  scoring) and `2ada366` (after the gate failed). Text fixes after an independent check are in
  [changes after the independent check](#changes-after-independent-check-2026-12-22).
- Species and scope: dogs as listeners to recorded wolf howls; one published lab playback study,
  reanalyzed from its public tables. This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first checker. An independent
  checker agent replayed it at `227a0ac`; its text fixes are listed in
  [changes after the independent check](#changes-after-independent-check-2026-12-22).
- Repository commit, runtime version, date, command: branch from `49cad9a`; Python 3.13.13,
  numpy 2.4.6, scipy 1.17.1, pandas 3.1.2 ([requirements](../../experiments/howl_breed_cluster_requirements.txt));
  2026-12-22; `python -I experiments/howl_breed_cluster.py MOESM3_CSV --out research/runs/2026-12-22-ext-howl-breed-cluster.json`

> **This is not a blind test of the dogs.** The paper prints the dog-level answer. Nobody has
> printed the breed-level one, and no outcome values were summarized before this commit
> (see *Data already inspected*).

## Plan

**Question.** [Lehoczki and coauthors (2023)](https://doi.org/10.1038/s42003-023-04450-9) played
wolf howls to 68 family dogs of 28 breeds. Their Reply scale (mostly howling, bark-howling, moaning
and yelping) depended on root distance times age: dogs of breeds genetically closer to the wolf
replied more, mainly when older (Table S1: estimate 0.042, 95% CI 0.015 to 0.069, t = 3.050;
LRT χ²(1) = 8.565, p = 0.003). Root distance is one number per breed. The model has a dog
intercept but no breed term, so it treats 68 dogs as 68 independent root-distance draws.
13 of the 28 breeds have one dog. When breeds, not dogs, are resampled, does the interaction keep
its sign and exclude zero?

**Why it matters for the goal.** A translator must know whether a vocal response follows a
property of the listener's breed or only the particular dogs tested. A breed-level claim resting
on a few breeds would mislead any model that uses breed as an input.

**Labels and meaning.** The Reply scale is a principal-component score of time percentages of
coded behaviours during playback: an observed vocal response of the listening dog (recipient
behaviour). It is not an intent, a message or a translation. The caller is a wolf recording.
Root distance is breed metadata from a published phylogeny (Parker and coauthors 2017), averaged
per breed, not measured on the dog. Age, sex and neuter status are owner-reported metadata.

**Competing explanations**

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Closeness to the wolf raises replies in older dogs, across breeds | breed-cluster CI above 0; no single breed reverses it | Primary test |
| The pattern rests on a few breeds whose dogs happen to be old and vocal | wide breed-cluster CI that includes 0, or a sign flip when one breed is left out | Primary test and leave-one-breed-out |
| Any assignment of root distances to these breeds would give a similar interaction | breed-level permutation p well above 0.05 | Control 1 |
| Breed identity, not root distance, carries the effect | interaction shrinks once breed has its own intercept | Secondary 2 |
| The effect lives only in reply duration, not in whether a dog replies at all | no log-loss gain for root distance in held-out breeds | Secondary 3 |
| Coding, setting or owner differences by breed | not testable | **Cannot be ruled out**: no tester, date or owner data |

**Source.** Supplementary files of
[10.1038/s42003-023-04450-9](https://doi.org/10.1038/s42003-023-04450-9), fetched to a local cache
on 2026-12-22, kept outside Git:

| File | Use | Bytes | SHA-256 |
| --- | --- | --- | --- |
| [Supplementary Data 1](https://static-content.springer.com/esm/art%3A10.1038%2Fs42003-023-04450-9/MediaObjects/42003_2023_4450_MOESM3_ESM.csv) (MOESM3, test-phase time percentages) | all analyses | 33,968 | `cb965a52ec3904a21fa98a0a899dc3db940b630872819ad9bc93817aef5ec99a` |
| [Supplementary Data 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs42003-023-04450-9/MediaObjects/42003_2023_4450_MOESM4_ESM.csv) (MOESM4, event counts) | not used | 10,937 | `c16db906a8ec739628322cd5b80c44787d28b78fd87cd81d71ff0d8785e26405` |
| [Supplementary Data 3](https://static-content.springer.com/esm/art%3A10.1038%2Fs42003-023-04450-9/MediaObjects/42003_2023_4450_MOESM5_ESM.csv) (MOESM5, habituation stress counts) | not used | 3,069 | `6c5a210acd5b4cfaa556650229076cc963449261b9a102f7692db6dd7e3670ca` |
| [R notebook](https://static-content.springer.com/esm/art%3A10.1038%2Fs42003-023-04450-9/MediaObjects/42003_2023_4450_MOESM8_ESM.txt) (MOESM8) | read as text, not run | 35,104 | `24c17f8052ac8304559fa411a0fa8ca6d6cbd080351cc2a5a4395be534088d4c` |
| [Supplementary Information](https://static-content.springer.com/esm/art%3A10.1038%2Fs42003-023-04450-9/MediaObjects/42003_2023_4450_MOESM1_ESM.pdf) (MOESM1, Tables S1 and S4) | reference values | 263,684 | `38830c5416bf2255b3a78f16514a85dd18614c8a0a1518dd6621856ffff88f2d` |

The wolf-howl sound and the videos are not fetched. **Terms:** the article's Rights statement gives
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (checked 2026-12-22), which allows
analysis and adaptation with credit and a note of changes. The `dog` column holds dogs' names: it
stays outside Git, and the code replaces it with row numbers in memory. Breed names and root
distances are printed in the paper's Table S4 and may appear in aggregate output. Public output:
original code, aggregate numbers and per-breed coefficients only.

**Eligibility.** Rows of MOESM3 with a root distance, as in the notebook's
`subset(howl, !is.na(root_dist))`. Table S4 implies 68 dogs × 3 playback parts = 204 rows and
28 breeds. The breed is the `breed` column, lower-cased with spaces trimmed and any text in
parentheses removed. Stop if breeds and root distances are not one-to-one, or if the counts
differ from 68 dogs, 204 rows and 28 breeds; report the mismatch.

### Step 1: reference gate

Rebuild the Reply score as the notebook does, then refit the published final model.

1. Take the columns from `Bark` to `Yelp`. Drop `Touch_speaker`, `Other`, `Urinate`, `Defecate`.
   Sum `Prox_speaker + Prox_door`, `Orient_speaker + Orient_door`, `Growl + Gorwl-howl` and
   `Whine + Whine-howl`, dropping the parts. Drop `Sit`, `Explore_speaker`, the whine sum, `Bark`
   and the proximity-to-sound sum. This leaves 18 variables.
2. Pearson correlations over all 204 rows; principal components; keep 6; oblimin rotation
   (gamma 0, oblique, gradient projection from the identity); order components by summed squared
   loadings; flip each so its loadings sum to a positive number. The Reply component is the one on
   which `Howl` loads most strongly.
3. Scores: z-scored variables (n − 1 standard deviation) times regression weights.
   Candidate A: weights = R⁻¹P (pattern loadings P; psych's default `oblique.scores = TRUE`).
   Candidate B: weights = R⁻¹PΦ (structure loadings). B is tried only if A fails the gate.
4. `reply_tr = (reply + 1)^-0.25`. Note the negative power: a positive coefficient means
   **less** replying. `rd_sc` and `age_sc` are z-scores over the 204 rows.
5. Fit by maximum likelihood: `reply_tr ~ rd_sc + age_sc + sex*neuter + rd_sc:age_sc`, a random
   intercept per dog and a separate residual variance per playback part (the notebook's
   `lme(..., weights = varIdent(~1|part), method = "ML")`). Own code, because statsmodels has no
   per-part residual variance. Wald t from the inverse information of the fixed effects.

**Gate.** Passes if the interaction estimate rounds to 0.042 and its t is within ±0.02 of 3.050.
Also reported, not gating: log-likelihood against 128.064 and the LRT against 8.565. If neither
candidate passes, the confirmatory test stops: the run reports the mismatch, and any breed
analysis on candidate A is labelled exploratory with verdict *inconclusive*.

### Step 2: primary test

- Unit and outcome: one value per dog, the mean of `reply_tr` over the three parts. With every
  predictor fixed within dog, the published estimator is ordinary least squares on a weighted
  mean of the parts, so this is close to it; the full-sample value is reported next to 0.042.
- Model: OLS of that mean on `rd_sc`, `age_sc`, `rd_sc:age_sc`, `sex`, `neuter`, `sex:neuter`
  (the published final terms). Scaling stays fixed at the full-sample values in every refit.
- Statistic: the `rd_sc:age_sc` coefficient. Published direction: positive.
- **Breed-cluster bootstrap** (primary): 5,000 draws. Each draw samples 28 breeds with replacement
  and keeps all dogs of each drawn breed, repeats included. 95% percentile interval (numpy
  default percentile). A draw whose design matrix has rank below 7 is discarded and redrawn; the
  number discarded is reported.
- **Baseline: dog bootstrap.** Same model, 5,000 draws of 68 dogs with replacement.
- **Leave-one-breed-out.** 28 refits, each without one breed. Report every coefficient.
- Seed: each resampling analysis starts its own `numpy.random.default_rng(20261222)`.

**Falsifier and decision rule (fixed now).** The published interaction *stands under breed
grouping* if the breed-cluster 95% interval lies entirely above 0 **and** all 28 leave-one-breed-out
coefficients are above 0. Otherwise it is *not robust to breed grouping*, recorded as
**contradicted within scope**. That verdict would mean the breed-level evidence does not exclude
zero (or does not survive one breed's removal); it would not show the effect is absent. An
interval entirely below 0 would be reported as a reversal.

**Forecast.** The breed interval is at least 1.2 times as wide as the dog interval and more likely
than not includes 0.

### Planned secondary analyses (reported, not decisive)

1. **Control 1, breed-level permutation.** Shuffle the 28 breed root distances among breeds; each
   breed keeps its dogs, and dogs keep age, sex and neuter status. 5,000 permutations, own
   generator with seed 20261222. One-sided p = (1 + count of permuted coefficients ≥ observed) /
   5,001; two-sided with absolute values.
2. **Breed intercept.** On the 204 rows, a linear mixed model with random intercepts for breed and
   for dog within breed (statsmodels `MixedLM`, maximum likelihood, one residual variance), same
   fixed terms with `reply_tr`. Report the interaction, its standard error and Wald 95% interval,
   next to the same model without the breed intercept.
3. **Any reply, held-out breeds.** Dog replied = 1 if `Howl`, `Bark-howl`, `Moan` or `Yelp` is
   above 0 in any part. Leave-one-breed-out logistic regression (scikit-learn, L2, C = 1, lbfgs,
   features standardized on the training breeds). Model A: age and sex. Model B: adds root
   distance and root distance × age (product of the z-scores). Metric: mean out-of-fold log-loss,
   B minus A (negative favours root distance). 95% interval from 5,000 breed-bootstrap draws of the
   per-dog out-of-fold loss differences, seed 20261222. Also reported: the label-prior log-loss
   (training-fold reply rate). If fewer than 5 dogs fall in either class, this is reported as not
   estimable.

Anything decided after seeing results will be labelled exploratory.

**Split, groups and leakage.** No model is tuned. The "held-out" unit is the breed: the cluster
bootstrap, the leave-one-breed-out refits and secondary 3 all keep a breed's dogs together. The
PCA score is computed once on all rows, as published, and held fixed; its uncertainty is not
propagated (a limit). Duplicate check: count repeated rows and dogs with fewer than 3 parts.

**Budget and stop condition.** Under 10 minutes on 2 threads. Each analysis runs once on the
eligible rows. No rerun after seeing a score, except to fix a crash, which will be logged.

**Data already inspected before this commit**

- T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19)) read the record and tables to
  mark its G4 need (the caller is a wolf).
- Proposal stage: header rows of MOESM3 to MOESM5 and the model formulas in MOESM8.
- This run, before freezing: the full MOESM8 notebook as text; the first 600 bytes of each CSV during
  a format check (MOESM3: one dog's row with its behaviour percentages; MOESM4: about eight dogs'
  first-part vocal counts with age, root distance and pedigree; MOESM5: about twelve dogs' stress
  counts); the article's Methods and Results on the reply model; Table S1, Table S4 (sex, neuter,
  age, breed, pedigree and root distance of all 68 dogs, no outcomes) and the pedigree-only result
  in MOESM1. No PCA was run, no model fitted and no outcome summarized.
- Planner: Crossref licence and file sizes.

**Independence.** No run or PR in this repository uses this source as data. T-6 asked whether
breed is audible in DogSpeak; this asks whether a published breed-level behaviour claim survives
breed clustering in a separate lab sample. No S01, S02, S03 or S30 data.

## Amendment 1, before any scoring (2026-12-22)

The first run stopped at the eligibility check, as planned, before any score was computed. It
found 30 breed strings, not 28, and they were not one-to-one with root distance. The only cause:
MOESM3 lists three dachshund coat varieties (long-haired 1 dog, short-haired 6, wire-haired 1)
separately, with one shared root distance. Table S4 lists them as one breed, Dachshund, 8 dogs.
Everything else matched: 204 rows, 68 dogs, every dog with 3 parts, no duplicate rows, 28 root
distances. Only breed names and root distances were looked at.

- **Change.** The breed key also drops text after the first comma (the coat variety). This gives
  Table S4's 28 breeds, one-to-one with root distance, 13 of them with one dog.
- **Added sensitivity, fixed before scoring.** The breed bootstrap and leave-one-out are repeated
  with the three dachshund varieties as separate clusters (30 clusters). Reported, not decisive.
- Nothing else changes.
- **Training guard.** When writing the code, the session's ML training guard (a local Claude Code
  hook) refused the held-out logistic prediction (secondary 3). It also refuses statsmodels model
  fitting (secondary 2) without a user-approved gate. Neither will run in this pass. Both are
  recorded as not run and are deviations from the plan. The reference gate, primary test and
  control 1 use closed-form least squares and the likelihood that step 1 already planned as own
  code. The guard does not flag them, and they do not train or evaluate a predictive model.

## Amendment 2, after the gate failed (2026-12-22, exploratory only)

**What happened.** The second run passed eligibility (204 rows, 68 dogs, 28 breeds, 13 with one
dog). The reference gate failed for both candidates. The rebuilt Reply component has the published
items (Howl 0.69, Bark-howl 0.81, Moan 0.65, Yelp 0.63 against 0.686, 0.799, 0.665, 0.668), but
2 of 204 rows score at or below −1 (minimum −1.33 for A, −1.08 for B). So `(reply + 1)^-0.25` is
undefined, and the published model cannot be refitted. Under the frozen rule the confirmatory test
stops and the verdict is *inconclusive*.

**A bug, and numbers we saw.** The script did not stop on the undefined values. pandas averaged
each affected dog over its remaining parts, and the script went on to print a breed-cluster and a
dog bootstrap, leave-one-breed-out values and the permutation p. Those numbers are void: they rest
on a corrupted outcome. They are kept in the attempt log below because we saw them. Everything after
this point is exploratory and not blind.

**Diagnosis, exploratory.** Same 18 variables as Table 1. Oblimin from 200 random starts reaches one
optimum, so the rotation is not the cause. Kaiser row normalization moves further from Table 1. The
largest loading difference from Table 1 is 0.49, and the variance share of six components is 0.644,
against 0.638 in Table 1. The public table therefore does not hold the exact data behind the
published components.

**Exploratory analyses, fixed before running them.** Same dog-level least squares, predictors,
seed, draws, breed and dog bootstraps, leave-one-breed-out, 30-cluster sensitivity and breed
permutation as the primary. Only the outcome changes, and it is reported for both outcomes whatever
the result:

- E1: the rebuilt Reply score (candidate A) without the transform, averaged over parts. The
  notebook fits this form too (`rep_fin`). The paper's direction is **negative** on this scale.
- E2: the summed time percentage of Howl, Bark-howl, Moan and Yelp, averaged over parts. It needs
  no PCA. Paper's direction: negative.

The script now stops if any outcome is missing. The verdict stays *inconclusive* whatever E1 and
E2 show: they are not the published outcome and were chosen after the gate failed.

## Results (2026-12-22)

**Verdict: inconclusive.** The public table cannot rebuild the published Reply score, so the
frozen breed test of the published model could not run. On the two outcomes that can be rebuilt,
the root distance × age interaction leans the published way, but no interval excludes zero, whether
breeds or dogs are resampled. Output: [aggregates](2026-12-22-ext-howl-breed-cluster.json)
(SHA-256 `4cd1030f6eecb890f59716ec627debade38a46608d6d12f2aa03fdb2593e6bdc`; only the gate
audit block changed after the independent check, see [changes](#changes-after-independent-check-2026-12-22)).

**Eligibility.** 204 rows, 68 dogs, 3 parts each, no duplicate rows, 28 breeds one-to-one with
root distance (after amendment 1), 13 breeds with one dog.

### Reference gate (step 1): failed

| | Candidate A (R⁻¹P) | Candidate B (R⁻¹PΦ) | Published |
| --- | --- | --- | --- |
| Reply loadings ≥ 0.3 | Howl 0.69, Bark-howl 0.81, Moan 0.65, Yelp 0.63 | same | 0.686, 0.799, 0.665, 0.668 |
| Lowest Reply score | −1.33 | −1.08 | above −1, since the transform was used |
| Rows at or below −1 | 2 of 204 | 2 of 204 | none |
| Refit of the interaction | not possible | not possible | 0.042, t = 3.050 |

**Why it fails (exploratory audit).** Table 1 lists the same 18 variables. Oblimin reaches one
optimum from 50 random starts in the script and from 200 in a scratch check. Its loadings
differ from Table 1 by up to 0.49 (Move on "Avoiding the exit"), and by up to 0.10 on the Reply
component. Most of that gap is a different rotation, not different data: a linear map of the
rebuilt components, close to an oblique rotation (column norms 0.97 to 1.02), comes within 0.061 of
every Table 1 loading. The check that does not depend on rotation is the span: any rotation of the
six rebuilt components stays in their span, and Table 1's columns lie outside it by up to 0.061.
Rounding to three decimals moves the rebuilt loadings out of their span by at most 0.0006. Table 1's
variance row (cumulative 0.638) is the sum of squared rotated loadings over 18 variables, which does
depend on the rotation. Computed the same way, the rebuilt figure is 0.641. (The eigenvalue share,
0.643, is a different quantity; an earlier version of this record compared it with 0.638.) The
notebook also reads a `training` column that Supplementary Data 1 does not have. Both the span gap
and the missing column point to the same conclusion: the public table is not the exact file behind
the published components.

### Exploratory breed analyses (amendment 2)

Dog-level least squares with the published terms. The published direction is **negative** on both
scales. 5,000 draws, seed 20261222; no draw was discarded.

| | E1: rebuilt Reply score, untransformed | E2: reply time, % |
| --- | --- | --- |
| Interaction, all 68 dogs | −0.160 | −0.99 |
| **Breed bootstrap, 95%** (28 breeds) | **−0.266 to +0.095** | **−2.13 to +2.52** |
| Dog bootstrap, 95% (68 dogs), the baseline | −0.453 to +0.010 | −3.97 to +0.98 |
| Width, breed ÷ dog | 0.78 | 0.94 |
| Leave one breed out | −0.188 to −0.059, no sign flip | −1.37 to +0.41, one flip |
| 30 clusters (dachshunds split), breed bootstrap | −0.266 to +0.100, no flip | −2.16 to +2.40, one flip |
| Control 1, breed permutation, one-sided p | 0.073 | 0.21 |
| Frozen decision rule, read on this outcome | not robust | not robust |

- Leaving out the 8 Siberian huskies moves both outcomes most: E1 shrinks from −0.160 to −0.059,
  and E2 changes sign (+0.41). Leaving out the 2 bull terriers moves them the other way (−0.188 and
  −1.37).
- 73.5% of dogs had no reply time (time percentages, averaged over parts). The three most vocal
  dogs hold 49.8% of all reply time.
- **Breed grouping did not widen the intervals here; it narrowed them.** Sandwich standard errors
  agree: with breeds as clusters they are 0.58 (E1) and 0.68 (E2) times the dog-level ones. On
  these two untransformed outcomes, breed resampling did not widen the interval, and with 28
  clusters it may be too narrow. No analysis here tested what causes the fragility. Whether breed
  grouping matters on the published scale is untested: on the void transformed outcome, breed
  resampling widened the interval 1.26 times (see below).
- **Forecast.** Not testable on the planned outcome. On E1 and E2 the breed interval included 0,
  as forecast, but it was narrower than the dog interval, not 1.2 times wider.

### Void attempt, kept because it was seen

Run 2 averaged each dog over its defined parts when 2 of its rows had an undefined transform (a
bug, now a stop with a test). On that corrupted transformed outcome it printed: dog-level estimate
+0.029, breed bootstrap −0.020 to +0.051, dog bootstrap +0.002 to +0.059 (width ratio 1.26), no
leave-one-out flip, permutation p 0.074. These numbers are not evidence. They hint that the
transform, not breed grouping alone, matters. Only the exact published score can test that.

### Not run

Secondary 2 (breed random intercept) and secondary 3 (held-out-breed prediction of any reply): the
session's training guard requires a user-approved gate, and no such approval exists for this
automated run. The maintainer can allow them or drop them.

### Self-check (second route, same data)

[`howl_breed_cluster_check.py`](../../experiments/howl_breed_cluster_check.py) refits by normal
equations, computes sandwich errors and runs its own breed bootstrap with another generator. It
matches the main run: E1 −0.1602, breed interval −0.266 to +0.101; E2 −0.9877, −2.13 to +2.54. It
shares the loading and score code, so it does not check the PCA rebuild. Unit tests check the
rotation against statsmodels, the likelihood against scipy and the grouped resampling on synthetic
data. An independent checker then replayed it at `227a0ac` ([comment](https://github.com/lazarevtill/pets2human/pull/53#issuecomment-7937828345)); see
[changes after the independent check](#changes-after-independent-check-2026-12-22).

### Evidence, limits and next test

- **Evidence strength: weak, exploratory.** E1 and E2 were chosen after the gate failed and after
  the void numbers were seen. Neither is the published outcome.
- **Limits.** The published Reply score could not be rebuilt. 28 clusters, 13 of them one dog:
  percentile and sandwich intervals can be too narrow. The score is computed once and held fixed.
  The dog-level fit ignores per-part variances. Root distance moves with breed traits that were not
  measured (size, work type, training). Reply is coded behaviour toward a recorded wolf, not
  meaning. One lab sample.
- **Conclusion.** This run neither confirms nor refutes the published interaction. It shows that
  the public supplement does not reproduce the published Reply scale, and that on the outcomes it
  can rebuild, the interval includes zero under both breed and dog resampling, with one breed
  (Siberian huskies) carrying much of the effect.
- **Next discriminating test.** The maintainer decides whether to ask the authors for the exact
  analysis table behind Table 1 (the notebook reads a file with a `training` column). With it, the
  frozen step 2 runs unchanged, and the gate shows whether it is the right table.

**Reproduction** (about 40 s on 2 threads; the cached files are passed as arguments, never run):

```
uv venv --python 3.13 venv
uv pip install --python venv/bin/python -r experiments/howl_breed_cluster_requirements.txt
venv/bin/python -I experiments/howl_breed_cluster.py MOESM3_CSV --out research/runs/2026-12-22-ext-howl-breed-cluster.json
venv/bin/python -I experiments/howl_breed_cluster_check.py MOESM3_CSV
venv/bin/python -m unittest tests.test_howl_breed_cluster
```

### Attempt log

1. Run 1: stopped at eligibility (30 breed strings). No score computed. Led to amendment 1.
2. Run 2: gate failed; the bug produced the void numbers above. Led to amendment 2.
3. Run 3: amended script, scored once; the numbers above. The self-check ran afterwards.
4. Run 4, after the independent check: same script with a corrected gate audit. All scored numbers
   are identical to run 3; only the `reference_audit_exploratory` block of the JSON changed.

## Changes after independent check (2026-12-22)

An independent checker replayed the PR at `227a0ac`
([comment](https://github.com/lazarevtill/pets2human/pull/53#issuecomment-7937828345)). The output
JSON was byte-identical, the self-check and void numbers matched, and the verdict, numbers and
reproduction stood. It found three text problems. The frozen plan, both amendments and the attempt
log above are unchanged. Nothing here was tuned, and no new outcome was scored.

1. **Wrong reason in the gate audit.** The record and PR compared 0.644, the six-component
   eigenvalue share, with Table 1's 0.638 and called it "a number the rotation cannot change".
   Table 1's variance row is the sum of squared rotated loadings over 18 variables; its six values
   (0.134, 0.126, 0.119, 0.092, 0.083, 0.083) follow from the printed loadings, and the number does
   depend on the rotation. Computed the same way, the rebuilt figure is 0.641. The JSON had put the
   two quantities side by side. Fix: the script now reports both, under names that say which is
   which, and adds a check that does not depend on rotation. Table 1's columns lie outside the span
   of the six rebuilt components by up to 0.061, while rounding allows 0.0006. A linear map of the
   rebuilt components, close to oblique, comes within 0.061 of Table 1, so the 0.49 loading gap is
   mostly a different rotation. The conclusion stands for a correct reason. The same wrong sentence
   remains in amendment 2 above, as history. A unit test now checks that a rotation never leaves
   the span.
2. **Untested cause stated as fact.** The record and PR said the fragility "comes from a skewed
   outcome and a few dogs, not from treating dogs of one breed as independent". Nothing tested that
   cause, and on the void transformed outcome breed resampling widened the interval 1.26 times.
   Fix: the claim is limited to the two untransformed outcomes, and the published scale is marked
   untested.
3. **Wording.** "73.5% of dogs never replied" counted time percentages. Now "had no reply time".
   The checker reports that MOESM4 event counts give 76.5% with no reply event; this record does
   not use MOESM4.

Run 4 used the same seed and data. All interaction estimates, intervals, leave-one-out values and
p-values are identical to run 3. Only the `reference_audit_exploratory` block of the JSON changed
(new SHA-256 `4cd1030f…`). The verdict stays *inconclusive* and the evidence stays weak and
exploratory.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-53, new track, no parent;
  plan `326a051`; [PR #53](https://github.com/lazarevtill/pets2human/pull/53).
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  in all four roles for this pass, the first check being a self-check. An independent checker
  agent then replayed the PR at `227a0ac` and asked for three text fixes, now made.
- Output from each role and unresolved responsibility: steward, source terms, digests, the
  eligibility stop and the dog-name scan (0 names in any committed file); analyst, the gate, audit,
  exploratory analyses and JSON; first checker, the second-route script; independent checker,
  a replay from a fresh worktree. Open: a maintainer decision on the two guard-blocked
  secondaries and on asking for the data.
- Independent replay or self-check: self-check (above) and an independent replay at `227a0ac`
  ([comment](https://github.com/lazarevtill/pets2human/pull/53#issuecomment-7937828345)): numbers
  reproduced, three text fixes made.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md S75](../../SOURCES.md#s75-howl-playback), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md):
  no discovery changed.
