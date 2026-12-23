# Run: do whine measures add to observed separation behaviour in flagging owner-reported separation problems?

- Status: **Inconclusive** under the frozen rule. On 84 dogs, each scored by models not trained on it, adding
  six whine measures changed the AUC by +0.043 (95% interval -0.060 to 0.142).
  Shuffled answers gave a gain this large in 52 of
  200 runs (p = 0.26). Neither model was shown to rank the owners' answers better than chance: baseline 0.51,
  with whines 0.55. The sample could only have found a large gain, about 0.15 to 0.20; a
  true gain of 0.05 would come out as "Supported" about 1 time in 5
  ([pre-score calculation](#added-calculation-before-the-score-how-small-a-gain-could-84-dogs-show)). So this
  does not show that whines add nothing. Plan frozen in `e527598`, harness in `fdf928f`, scored once
  ([results](#results--2026-12-23)). An independent agent recomputed the score and got the same verdict
  ([check](#independent-check-of-the-score--2026-12-23)).
- Species and scope: dogs. One published lab separation test of family dogs, reanalysed from its
  public table. No audio is used. This project plays no sounds and runs no animal test.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) wrote
  the plan and the audit as track owner, data steward and analyst. Claude Code (Opus 5.6) wrote the harness,
  scored it and ran the self-check. One independent agent checked the audit and another the
  score.
- Repository commit, runtime version, date, command: branch `ext-separation-whine-srd` from `49cad9a`.
  Python 3.13, `experiments/separation_whine_srd_requirements.txt`. 2026-12-22. Command:
  `python experiments/separation_whine_srd.py MOESM2_PATH --out research/runs/2026-12-22-ext-separation-whine-srd.json`
  (eligibility audit). The scoring commands of 2026-12-23 are under [Reproduction](#reproduction).
- Track: T-60, [PR #60](https://github.com/lazarevtill/pets2human/pull/60), opened as `[NEW]` and renamed.
- Source: S160 in the [ledger](../../SOURCES.md#source-ledger) (first entered as S69, which another open PR
  had already taken).

## Plan

**Question.** [Marx and coauthors (2021)](https://doi.org/10.1038/s41598-021-83614-1) filmed 167 family
dogs left alone for 3 minutes in a lab room. They coded behaviour, summarised it as five principal
components, and measured the dogs' whines. Owners answered one yes/no question: does the dog struggle
with separation-related problems? On dogs the model has not seen, do the whine measures improve the
ranking of owner-reported separation problems beyond age, sex, neuter status and the five behaviour
scores from the same test?

**Why it matters.** A translator that uses a dog's whines must show that the whines carry something
beyond what an observer of the dog's movements already has. The paper reports an in-sample link: dogs
with owner-reported problems had whines with non-linear phenomena more often (odds ratio 3.2,
p = 0.005). It did not test prediction on held-out dogs, and it did not ask whether the link survives
the behaviour scores.

**What the label is.** `SRD` is the owner's yes/no answer. It is a report, not a diagnosis, and not
the dog's feeling. The behaviour scores and whines come from one 3-minute separation in a lab. Nothing
here says what a whine means.

**Data.** Supplementary file 2 (`41598_2021_83614_MOESM2_ESM.xlsx`, 43,249 bytes, SHA-256
`f8e9fc16afda883f11975e49fef26c5eaf162b324369ca671975abaead57188a`), sheet `Dataset`: one row per dog.
Behaviour definitions and loadings from supplementary files 3 to 5 (SHA-256 `433c9bc5…`, `88ca2fb1…`,
`5883df2b…`). Article and supplements: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), per the
article's Rights statement, read on 2026-12-22. The use is analysis with credit. Only aggregate numbers
and original code are published. Dog IDs, breeds and per-dog rows stay outside Git.

**Eligible dogs, fixed now.** Rows with `SRD` Yes or No; known sex, neuter status and age; all five
behaviour scores; `f0 whines` = 1; and all six whine measures present. The paper says 121 dogs produced
f0 whines. No imputation. The script reports every exclusion by reason. Stop as inconclusive, with no
model fitted, if fewer than 60 dogs are eligible or either class has fewer than 10 dogs.

**Inputs.**

| Model | Inputs |
| --- | --- |
| Baseline | age, sex (male = 1), neutered (yes = 1), PC1 chair/move, PC2 escape, PC3 chair proximity, PC4 tail-wagging/other vocalisations, PC5 sitting |
| Full | baseline + log(1 + number of f0 whines), NLP occurrence (0/1), NLP ratio, mean HNR, jitter, Wiener entropy |

**Model.** L2 logistic regression, C = 1, `lbfgs`, up to 5,000 iterations, after a standard scaler.
The scaler and model are fitted on training dogs only. No tuning.

**Split.** One row per dog, so every test fold holds out whole dogs. Stratified 5-fold cross-validation
by `SRD`, repeated 20 times, seed 20261222. Both models see the same folds. The script checks that Dog
IDs are unique and counts exact duplicate rows.

**Primary metric.** In each repeat, pool the out-of-fold probabilities of all eligible dogs and compute
ROC AUC for each model. Primary: Δ = mean over the 20 repeats of (AUC full − AUC baseline). 95% interval:
2,000 dog-bootstrap draws (seed 20261222), resampling dogs with replacement within each `SRD` class and
keeping the predictions fixed. Percentile interval. Also reported: label prior, class counts, each
model's AUC with the same interval, and the smallest and largest Δ over the repeats.

**Verdict, fixed now.** Claim under test: *whine measures add useful held-out discrimination beyond
the behaviour scores.*

| Result | Verdict |
| --- | --- |
| Δ ≥ 0.05 and interval lower end > 0 | **Supported** |
| Interval upper end < 0.05 | **Contradicted**: any gain is below a useful size |
| Otherwise | **Inconclusive** (the claim is not supported, but a useful gain is not ruled out) |

**Falsifier.** An interval that includes 0, or Δ below 0.05, means the whines showed no useful
held-out information beyond observed behaviour in this sample.

**Forecast.** Δ below 0.05. Reason: about 120 dogs, six added inputs, and behaviour scores that
already include barking and escape attempts.

**Controls and checks, all reported whatever they show.**

1. *Label shuffle (control).* Shuffle `SRD` across eligible dogs 200 times (seed 20261222) and run the
   whole primary pipeline each time. One-sided p = (1 + shuffles with Δ ≥ observed) / 201. Tests
   whether the pipeline makes a gain out of nothing.
2. *Refit uncertainty (robustness).* The fixed-prediction bootstrap ignores how the models would change
   on other dogs. Out-of-bag refit: 500 stratified bootstrap samples of dogs (seed 20261222); fit both
   models on each sample and score the dogs left out. Report mean Δ and its 2.5 and 97.5 percentiles. If
   this interval disagrees with the primary one about including 0, the verdict stays with the primary
   rule, and the disagreement is stated as a limit.
3. *Regularisation (robustness).* Δ at C = 0.1 and C = 10, same folds. Not used to pick anything.
4. *The paper's link, held out (secondary).* Baseline + NLP occurrence only, same folds and interval.
5. *Whines alone (secondary).* The six whine measures without the baseline: AUC and interval.
6. *Whining at all (secondary, larger sample).* All dogs with `whining` yes or no (not `wav missing`) and
   a complete baseline: baseline versus baseline + whining (yes = 1). Same folds rule, seed and interval.
   This asks whether the mere presence of whining adds, on dogs that did not whine too.

**Rival explanations.**

| Explanation | What it predicts | Handled by |
| --- | --- | --- |
| Whines repeat what the behaviour scores already show (escape, barking) | Δ near 0 | Primary |
| The pipeline creates a gain from extra inputs | gain also under shuffled labels | Check 1 |
| Owners call it a problem because they hear the dog whine at home | Δ above 0, but from the owner's hearing, not the dog's state | **Cannot be separated here**; a positive result would be stated this way |
| Only whining dogs are eligible, so the sample is selected | primary and check 6 disagree | Check 6, in part |
| The fixed-prediction interval is too narrow | refit interval wider | Check 2 |

**Known leak.** The authors fitted the five behaviour scores on all 167 dogs, test dogs included. The
fit did not use `SRD`, and it affects only the baseline inputs shared by both models. It is noted, not
corrected.

**Data already inspected before this plan.** The T-19 audit ([PR #19](https://github.com/lazarevtill/pets2human/pull/19))
listed the source. On 2026-12-22, before this commit: the header row and size of the `Dataset` sheet (167
dogs, 22 columns); the level names of `sex`, `neut`, `SRD`, `mixed`, `trauma`, `whining`, `f0 whines` and
`g0 whines`, and the value set of `NLP occurrence` (0/1), with no counts; supplementary files 1, 3, 4 and 5
in full (file list, behaviour definitions, PCA loadings, and the published model tables, which include
the in-sample NLP link to owner-reported problems); and the paper's methods and its main results as
summarised above. No class counts, no label prior and no association were computed by this project.

**Budget and stop.** Under 10 minutes on 2 threads. One scoring run, then a second route as a
self-check. No audio, no contact with anyone, no new animal work.

## Eligibility audit · 2026-12-22

Run once after the plan commit, with no model and no score (output SHA-256 `91c43dda…3e4e85`). Rerun
after the independent check, with the same counts and two added label-free fields. Output:
[`2026-12-22-ext-separation-whine-srd.json`](2026-12-22-ext-separation-whine-srd.json), SHA-256
`577229168339e1ce4c1ac3c97e471cf5dfdc2503f2e76468f2bb4ccde4f49b0f`. Counts only.

| Step | Dogs |
| --- | --- |
| Rows in the table (unique Dog IDs, no duplicate rows) | 167 |
| Excluded: owner answer missing | 8 |
| Excluded: age, sex, neuter or a behaviour score missing | 8 |
| Excluded: `f0 whines` not 1 (37 zero, 2 blank cells) | 39 |
| Excluded: a whine measure missing (HNR 28, jitter 1, entropy 1) | 28 |
| **Eligible for the primary test** | **84: 41 reported yes, 43 no (prior 0.49)** |
| Check 6 sample: whining yes or no and a complete baseline | 149: 57 yes, 92 no (prior 0.38); 128 whined |

**What this changes.** The plan expected about 121 dogs, the paper's count of dogs with f0 whines. Of
those 121, 9 fail the owner-answer or baseline rules, which leaves 112. Then 28 lack a whine measure (27
lack only HNR; 1 lacks HNR, jitter and entropy), which leaves 84. Across all 121, HNR is missing for 30.
The stop rule (at least 60 dogs and 10 per class) still passes. With 84 dogs, a test fold holds about 17
dogs, and the interval of an AUC gain will be wide. (Corrected after the independent check; the first
version said "HNR is missing for 28 of them, so the frozen rule keeps 84", which skipped the 9.)

**Already seen now.** The class counts and priors above. The owner-reported share is higher among the
eligible dogs (0.49) than in the check 6 sample (0.38). This hints at the answer of check 6, which is
therefore no longer blind. It says nothing about the primary comparison, which is made within the
eligible dogs.

## Amendment 1 · 2026-12-22, after the audit, before any score

Added, not replacing anything. **Check 7 (sensitivity to the HNR exclusion).** The primary comparison
without HNR: five whine measures, on every dog that passes the first three rules and has those five.
Same folds rule, seed, model and interval. It is reported beside the primary and does not change the
verdict rule. Reason: 28 of the dogs with f0 whines lack only HNR, and dropping them could select dogs.

*Correction after the independent check:* 27 of the 112 dogs that pass the first three rules lack only
HNR; one more lacks HNR, jitter and entropy and stays out of check 7. Check 7 therefore has **111 dogs**.
Its class counts were not computed and stay unseen until scoring.

## Blocker

*Closed on 2026-12-23; see Amendment 3. Kept as written.*

The frozen harness is not yet written or run. It needs a logistic regression fitted on training folds,
and this unattended run was not allowed to fit models. The restriction is a setting of the agent's local
environment, not part of this repository: it denies model-fitting code until the maintainer approves it.
A workflow message is not that approval, so the run did not route around it. Nothing in this repository
or the data blocks the test.

**Exact missing input.** One scoring run of the frozen plan, with Amendments 1 and 2, by a runner allowed
to fit models: the maintainer, a contributor, or this agent once the maintainer approves it. That runner
adds the harness exactly as frozen, runs it once, and completes this record.

## Changes after independent check · 2026-12-22

An independent agent checked head `60b054b` and asked for fixes
([comment](https://github.com/lazarevtill/pets2human/pull/60#issuecomment-7937261331)). It reproduced the
audit byte for byte, recounted it with other code, and found no scoring code in either commit. Nothing
was scored before or after these changes. The plan above is unchanged.

1. **Source ID.** PR #50 added its own S69 seven minutes before this PR did. This source is now S160 in
   SOURCES.md, LOG.md, this record and the PR body. S160 is not used on any open branch as of this
   revision.
2. **Count path.** The text in "What this changes" skipped 9 dogs; it is corrected above. Amendment 1 now
   states that check 7 has 111 dogs, not 112. The "no f0 whines" row is relabelled: 37 dogs have 0 and 2
   have a blank cell. The script now reports the blank cells, and a unit test covers them.
3. **The HNR rule selects dogs that whine a lot.** Label-free counts, now in the JSON (`SRD` used only
   through its missingness). Of the 112 dogs that pass the first three rules, the 28 without HNR made a
   median of 2.5 f0 whines, against 32.5 for the 84 with HNR. They had non-linear phenomena less often: 12
   of 28, against 71 of 84. See the limits below.
4. **Ledger title.** The S160 row now gives the exact title: *Occurrences of non-linear phenomena and vocal
   harshness in dog whines as indicators of stress and ageing*.
5. **Bootstrap over repeats, settled before scoring.** See Amendment 2.
6. **Blocker wording.** The blocker and the LOG next action no longer point to files outside this
   repository. They say what is missing: one scoring run by a runner allowed to fit models.

### Amendment 2 · 2026-12-22, after the independent check, before any score

A clarification of the frozen interval, made with no fitting code written and no score seen. In each of
the 2,000 draws, dogs are resampled once with replacement within each `SRD` class. The same resampled
dogs are used in all 20 repeats. In each repeat, each model's AUC is computed on the resampled dogs from
that repeat's fixed out-of-fold probabilities. The draw's Δ is the mean over the 20 repeats of (AUC full −
AUC baseline). The interval is the 2.5th and 97.5th percentiles of the 2,000 draw values. Each model's
own AUC interval uses the same draws and the mean over repeats. The point estimate stays the frozen Δ on
the original dogs. Checks 3 to 7 use the same rule on their own folds. Check 1 needs no bootstrap: each
shuffle runs the 20 repeats and keeps their mean Δ.

### Limits added before scoring

- The primary covers mostly dogs that whined a lot. The HNR rule drops 28 dogs that whined little and had
  non-linear phenomena less often. A primary result must not be read as covering all whining dogs. Check
  7 (111 dogs) is the closest comparison that keeps them.
- Within the 84 eligible dogs, only 13 have no non-linear phenomena. Check 4 (NLP occurrence alone) can
  therefore show little, whatever the true link.
- Whether HNR missingness relates to the owner's answer was not computed and stays unseen until scoring.

## Amendment 3 · 2026-12-23, with the harness, before any score

The missing input was the maintainer's permission to fit a model. On 2026-12-23 the maintainer told the agents
to go ahead with all permitted, clearly licensed work. This run relies on that general instruction, which is
recorded outside this repository. The maintainer has not reviewed the data profile below. The runner is Claude
Code (Opus 5.6), as analyst and data steward. The plan above is unchanged.

*Note added by the independent checker on 2026-12-23, after the score. The paragraph above is kept as written.*
The owner's words, as relayed to the checker by the main session, were "do all needed investigation and research in
automode", then "All what allowed and clear licence - allowed - dont wait for me on anything". By that account they
were said on 2026-12-23, before the fit, in a private session, so there is no link. The instruction was general. It
named no plan, no pull request and no model. Taking it as permission to fit this model is the agents' reading. The
owner can confirm or overrule that reading in the PR.

**This test is less blind than planned.** After the plan was frozen, [PR #91](2026-12-23-t60-nlp-whine-count.md)
looked at the same table with the owner's answer, in-sample. The runner read that record before writing the
harness. What in it could have foretold the answer:

- Dogs reported as having problems made more f0 whines (median 25 against 15, AUC 0.61, 117 dogs). Whine count
  is an input here, so this hints at some gain.
- That link sits mostly below 5 whines: 7 of 26 such dogs were reported yes, against 47 of 91 above. The frozen
  HNR rule drops mostly dogs that whined little. So little of the link should be left among the 84 dogs. This
  hints at a small gain in the primary and more room for one in check 7.
- Within groups of similar whine count, non-linear phenomena did not go with the answer (odds ratio 1.02), and
  above 4 whines nearly every dog had them. The NLP ratio gave AUC 0.52. This hints at nothing from check 4 and
  from two of the six whine measures.
- 54 of 55 yes-dogs made an f0 whine, against 63 of 78 no-dogs. This bears on check 6, which was already not
  blind.

It did not look at HNR, jitter, entropy or the behaviour scores next to the answer, and it predicted nothing on
held-out dogs. The forecast (Δ below 0.05) was written before it and stays.

**Choices the plan left open, settled now.**

1. *Folds.* scikit-learn 1.7.2, `RepeatedStratifiedKFold(5, 20, random_state=20261222)`, dogs in table order.
2. *Check 1.* The folds are redrawn for each shuffled set of answers, so they stay stratified.
3. *Check 2.* Each sample draws as many yes-dogs and no-dogs as there are, with replacement. The scaler is
   refitted too.
4. *Random streams.* Every interval starts a fresh generator from the seed. The same dog draws therefore serve
   both models and their difference. Percentiles use numpy's default rule.
5. *Check 3* also gets the interval, as Amendment 2 says.
6. *Verdict.* The table is read from the top. The falsifier line under it is wider than the row "Contradicted":
   an interval that includes 0 meets the falsifier but can still be "Inconclusive". The table gives the
   verdict. The falsifier is reported beside it.
7. *Second route.* `experiments/separation_whine_srd_recheck.py`, written before the score, shares no code with
   the harness: its own table reading and eligibility, its own Newton solver, rank-based AUC and its own
   bootstrap draws. It uses the same folds, so point estimates can be compared, and then 20 other splits. It
   cannot change the verdict.

**Inspection before fitting.** 84 dogs, 14 inputs, no missing values, no duplicate rows, 41 yes and 43 no. No
input is a near-copy of the answer (an automatic screen at correlation 0.95; no smaller value was printed). The
100 test folds hold 16 or 17 dogs, 8 or 9 of them yes, with no dog in both training and test part. The largest
correlation between two inputs is 0.50. The baseline inputs explain 7% to 31% of each whine measure, so the
whine measures are not copies of the behaviour scores. Input correlations with the answer were not looked at.

### Added calculation, before the score: how small a gain could 84 dogs show?

This is not part of the frozen plan and does not change the verdict rule. It keeps the real inputs of the 84
dogs and the class sizes, and replaces the owners' answers with simulated ones. The answers come from a
logistic model with a random mix of the baseline inputs and a random mix of the whine measures, scaled so that
the best possible whine model has a chosen true gain in AUC. Each simulated set then goes through the frozen
folds, model, interval and verdict table, 100 times per row. A faster solver for the same model is used here
only; a test checks it against the frozen one. Output:
[`2026-12-22-ext-separation-whine-srd-power.json`](2026-12-22-ext-separation-whine-srd-power.json).

| Baseline AUC | True gain | Supported | Contradicted | Inconclusive | Mean measured gain | Median interval width |
| --- | --- | --- | --- | --- | --- | --- |
| 0.60 | 0.00 | 4% | 35% | 61% | +0.004 | 0.16 |
| 0.60 | 0.05 | 19% | 14% | 67% | +0.047 | 0.18 |
| 0.60 | 0.10 | 39% | 7% | 54% | +0.091 | 0.20 |
| 0.60 | 0.15 | 67% | 0% | 33% | +0.142 | 0.21 |
| 0.60 | 0.20 | 96% | 0% | 4% | +0.196 | 0.22 |
| 0.75 | 0.00 | 0% | 77% | 23% | -0.031 | 0.11 |
| 0.75 | 0.05 | 19% | 17% | 64% | +0.045 | 0.16 |
| 0.75 | 0.10 | 59% | 4% | 37% | +0.106 | 0.19 |
| 0.75 | 0.15 | 85% | 0% | 15% | +0.161 | 0.21 |
| 0.75 | 0.20 | 100% | 0% | 0% | +0.231 | 0.22 |

Each share has a sampling error of up to 5 points. A first attempt with 200 sets per row was stopped for time
after its first row (no gain: 2.5% supported, 39% contradicted). The number of sets was then halved. Nothing
else changed.

**Reading, fixed before the score.** This sample finds large gains only. A true gain of 0.15 is called
"Supported" in 67% to 85% of the sets, and 0.20 in nearly all. A true gain of 0.05, the smallest the plan
calls useful, is called "Supported" in about 1 set in 5 and mostly ends "Inconclusive". With no true gain, the
rule wrongly says "Supported" in 0% to 4% of sets. So "Inconclusive" would not mean the whines add nothing,
and "Contradicted" is possible with a true gain of 0.05 (14% to 17%). The simulated answers follow the model's
own form, which is kind to the test. Real answers may not.

## Results · 2026-12-23

Scored once with the code of `fdf928f`, which was pushed before the score. Output:
[`2026-12-22-ext-separation-whine-srd-score.json`](2026-12-22-ext-separation-whine-srd-score.json), SHA-256
`f5a852b003cc58877b581851e2de484013b106216fbbe350a1b5b7327cde06bc`. Aggregates only. The eligibility audit gave
the committed bytes again.

**Primary (frozen): 84 dogs, 41 reported yes, 43 no, prior 0.49.** An AUC of 0.50 is chance.

| Model | AUC (95% interval) |
| --- | --- |
| Baseline: age, sex, neuter status, five behaviour scores | 0.510 (0.399 to 0.625) |
| Full: baseline and six whine measures | 0.553 (0.438 to 0.661) |
| **Δ, full minus baseline** | **+0.043 (-0.060 to 0.142)** |

Over the 20 repeats, Δ ran from +0.001 to +0.095.

**Verdict by the frozen table: Inconclusive.** Δ is below 0.05, so the claim is not supported. The interval
reaches 0.142, so a useful gain is not ruled out. The falsifier line is met (the interval includes 0 and Δ is
below 0.05): the whines showed no useful held-out information beyond observed behaviour in this sample. That is
the plan's wording for a gain that was not shown. It is not evidence that whines add nothing. The forecast (Δ below
0.05) held, narrowly.

**Checks, all planned before the score. None changes the verdict.**

| Check | Dogs | Result |
| --- | --- | --- |
| 1. Shuffled answers | 84 | 52 of 200 shuffles reached the observed Δ, p = 0.26. Shuffled Δ: mean +0.005, 95% between -0.080 and 0.126 |
| 2. Refit on bootstrap samples, scored on the dogs left out | 84 | Mean Δ +0.027 (-0.118 to 0.175). Agrees with the primary that 0 is inside; wider, as expected |
| 3. Regularisation | 84 | C = 0.1: +0.031 (-0.066 to 0.126). C = 10: +0.045 (-0.059 to 0.145) |
| 4. NLP occurrence only | 84 | Δ -0.009 (-0.048 to 0.025) |
| 5. Whines alone | 84 | AUC 0.533 (0.415 to 0.639) |
| 6. Whining at all | 149: 57 yes, 92 no | Baseline 0.543, Δ -0.012 (-0.029 to 0.004) |
| 7. Without HNR | 111: 51 yes, 60 no | Baseline 0.492, full 0.499, Δ +0.007 (-0.066 to 0.077) |

**What was seen, then what it suggests.**

- The baseline was not shown to rank the held-out dogs better than chance. So "beyond the behaviour scores" was a low bar
  here. The full model's own interval also includes 0.50, and so does the one for whines alone.
- The gain is the size that shuffled answers often give. So it is not
  evidence that whines carry the owner's answer.
- Check 7 keeps 27 more dogs, mostly dogs that whined little, and its gain is near 0. The small gain in the
  primary does not carry over to the wider group. That can be chance, the loss of HNR, or the other dogs; this
  run cannot tell which.
- Checks 4 and 6 have intervals below 0.05. In this table, neither the flag for non-linear phenomena nor the
  mere presence of whining of any kind, whistle whines included, added a useful amount. Two cautions:
  only 13 of the 84 dogs lack the flag and only
  21 of the 149 dogs did not whine, and these intervals keep the predictions fixed, so they are too narrow.
- The 27 dogs that check 7 adds were reported yes in 10 cases and no in 17 (37%, against 49% among the 84). So
  the HNR rule does shift the mix of answers a little.

**Against what PR #91 hinted.** [PR #91](2026-12-23-t60-nlp-whine-count.md) had looked at this table in-sample
after the plan was frozen, so this test was not fully blind ([Amendment 3](#amendment-3--2026-12-23-with-the-harness-before-any-score)).
Its hints of a small primary gain and of nothing from check 4 fit these results. Its hint of more room in
check 7 does not. This run does not repeat its analysis and does not change its result.

### Self-check by a second route

`experiments/separation_whine_srd_recheck.py` was pushed before the score and shares no code with the harness
([Amendment 3](#amendment-3--2026-12-23-with-the-harness-before-any-score), item 7). Output:
[`2026-12-22-ext-separation-whine-srd-recheck.json`](2026-12-22-ext-separation-whine-srd-recheck.json), SHA-256
`7b723be4b81cf467717827fcfedd4e6bfc1af4a560f513c0690e646e1c8ffa97`.

| Quantity | Harness | Second route |
| --- | --- | --- |
| Primary: baseline, full, Δ | 0.5095, 0.5526, +0.0431 | 0.5094, 0.5527, +0.0433 |
| Primary interval (own bootstrap draws) | -0.060 to 0.142 | -0.055 to 0.138 |
| Primary Δ on 20 other splits | not run | +0.032 |
| Check 4 Δ | -0.0092 | -0.0090 |
| Check 5 AUC | 0.5330 | 0.5330 |
| Check 6 Δ | -0.0115 | -0.0115 |
| Check 7 Δ | +0.0067 | +0.0068 |

Dog counts and class counts agree. The verdict is the same on either route. Checks 1, 2 and 3 were not repeated.
This is a self-check by the same agent on the same dogs.

## Conclusion

In this table, six whine measures did not measurably improve the ranking of owner-reported separation problems
on held-out dogs. The test cannot say whether they add a modest amount. It was too small for that: by the
pre-score calculation, a true gain of 0.05 would have come out as "Supported" only about 1 time in 5. The
paper's in-sample link is a different question, and this result does not refute it. The label is the owner's
yes/no answer. It is not a diagnosis and not a feeling, and nothing here says what a whine means.

## Evidence strength

Weak and inconclusive. One published table, 84 dogs, one 3-minute lab separation each, one yes/no question to the
owner. The plan and harness were public before the score, but the table had been looked at in-sample. The second
route is a self-check by the same agent, not a replication.

## Limits

These add to the [limits written before scoring](#limits-added-before-scoring).

- The primary interval keeps the predictions fixed. The refit interval (check 2) is about 1.4 times as wide.
- The baseline AUCs in the pre-score calculation (0.60 and 0.75) are true values, not held-out ones. In the
  independent check, a true 0.60 gave a held-out AUC of 0.515 on average, close to the 0.51 seen here. So the 0.60
  rows are the closer guide.
- The authors contacted owners who had reported that their dog whines in separation, and recruited dogs with and
  without reported problems. Dogs in the "no" group may therefore whine more than usual, which could hide a link.
- Non-linear phenomena were marked by ear and eye. The paper does not say whether the coders knew the owner's answer.
- If owners' answers are a noisy record of how a dog behaves at home, no input from the lab test can rank them
  well. The chance-level baseline fits that reading, but does not show it.
- The five behaviour scores were fitted by the authors on all 167 dogs, without using the owners' answers.
- Seven checks were run without correction for multiple tests. No gain reached the plan's bar.

## One next discriminating test

Run the same frozen comparison, unchanged, on new dogs. This table is used up for this question. A rough scaling
of the interval seen here (its width shrinks with the square root of the number of dogs) gives the size needed,
four times in five: about 170 dogs to find a true gain of 0.10, and about 700 to rule out 0.05 if there is no
gain. These are lower bounds, because that interval keeps the predictions fixed. With the width of check 2, about
twice as many dogs are needed.
If a new sample of that size gives Δ of at least 0.05 with an interval above 0, the claim is supported. If
the interval ends below 0.05, it is contradicted. No public table of that size is known to this project. The
in-sample refit of the paper's model proposed in PR #91 is a separate question and stays open there.

## Reproduction

`MOESM2_PATH` is supplementary file 2 from
`https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-021-83614-1/MediaObjects/41598_2021_83614_MOESM2_ESM.xlsx`
(SHA-256 `f8e9fc16…7188a`; the scripts refuse any other file).

```
uv venv --python 3.13 /tmp/t60v
uv pip install --python /tmp/t60v/bin/python -r experiments/separation_whine_srd_requirements.txt
R=research/runs/2026-12-22-ext-separation-whine-srd
/tmp/t60v/bin/python -I experiments/separation_whine_srd.py MOESM2_PATH --out $R.json
/tmp/t60v/bin/python -I experiments/separation_whine_srd.py MOESM2_PATH --mode power --out $R-power.json
/tmp/t60v/bin/python -I experiments/separation_whine_srd.py MOESM2_PATH --mode score --out $R-score.json
/tmp/t60v/bin/python -I experiments/separation_whine_srd_recheck.py MOESM2_PATH --out $R-recheck.json
/tmp/t60v/bin/python -m unittest tests.test_separation_whine_srd
```

The score and power modes use two worker processes. Set `OMP_NUM_THREADS=1` to keep each to one thread. Most of
the scoring time is the 200 shuffles.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-60; follows B01's principle of testing a
  vocal cue beyond prior behaviour, on a new sample. Plan commit `e527598`, harness commit `fdf928f`,
  [PR #60](https://github.com/lazarevtill/pets2human/pull/60) (draft). Related on the same table:
  [PR #91](https://github.com/lazarevtill/pets2human/pull/91).
- Track owner / data steward / analyst / checker: Claude Code for @lazarevtill filled the first three roles,
  Opus 5.5 for the plan and audit and Opus 5.6 for the harness, score and self-check. The roles overlap.
- Output from each role and unresolved responsibility: steward, source row S160 and the audit; analyst, the
  pre-score calculation, the single score and checks 1 to 7; self-check, the second route; independent checker,
  the section below. Unresolved: the owner's view of the approval reading in Amendment 3.
- Independent replay: an independent agent reproduced the audit byte for byte and recounted it with its own
  code ([comment](https://github.com/lazarevtill/pets2human/pull/60#issuecomment-7937261331)). Its fixes are
  listed above. A second independent agent recomputed the score ([below](#independent-check-of-the-score--2026-12-23)).
  Same data, no replication.
- Contribution log, source use and discovery impact: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md)
  and [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) rows for PR #60. No discovery changed.

### Independent check of the score · 2026-12-23

A separate Claude Code agent (Opus 5.6) that did not write this PR checked head `5f26499`. Same table, so this is a
recalculation, not a replication. It wrote its own scorer from the plan and amendments at `fdf928f`, before opening
the harness, the result files or the results section. It was not blind: a local note had already shown it the
published gain, interval and verdict.

| Quantity | Published | Independent check |
| --- | --- | --- |
| Dogs after each rule | 167, 159, 151, 112, 84 | the same |
| Reported yes / no | 41 / 43 | 41 / 43 |
| Baseline AUC | 0.5095 | 0.5094 |
| Full AUC | 0.5526 | 0.5527 |
| **Δ** | **+0.0431 (-0.0602 to 0.1419)** | **+0.0433 (-0.0551 to 0.1416)** |
| Verdict | Inconclusive | Inconclusive |
| Check 1, same 200 shuffles, faster solver | 52 of 200, p = 0.2637 | 52 of 200, p = 0.2637 |
| Check 2 | +0.0265 (-0.1176 to 0.1746) | +0.0264 (-0.1176 to 0.1746) |
| Check 3, C = 0.1 and 10 | +0.0311, +0.0452 | +0.0311, +0.0450 |
| Check 4, 5 (AUC), 6, 7 | -0.0092, 0.5330, -0.0115, +0.0067 | -0.0090, 0.5330, -0.0115, +0.0068 |

The small differences come from the solver's stopping point and from other bootstrap draws. Checks 1 to 7 were
recomputed after reading the harness; checks 1 and 2 reuse its random draws.

**Are the two sides different sources?** Yes, by the paper's methods. The owner answered an online questionnaire, sent
when dogs were recruited for the test. The behaviour scores come from coded video and exclude whining. The whine measures
come from the test recording. No input is computed from the owner's answer.

**Exploratory. All chosen after the score was known, about 60 numbers with no correction. The main ones are
shown. None changes the verdict.**

| Question | Result |
| --- | --- |
| Twenty other seeds for the folds, 84 dogs | Δ from +0.025 to +0.046, mean +0.034. Intervals for five of them all include 0 |
| Almost no regularisation (C = 1,000,000) | Δ +0.046 |
| Whines given the baseline, in-sample likelihood-ratio test | p = 0.10, six degrees of freedom |
| Any single input against the answer, in-sample | None of 14 below p = 0.05. Whine count is the strongest: AUC 0.61, p = 0.07 |
| Mixed breed added to both models | Δ +0.049 |
| Trauma history added to both models, 77 dogs | Δ +0.035, against +0.062 on the same dogs without it |
| Baseline of behaviour scores only | Δ -0.008 (-0.102 to 0.091) |
| Baseline of age, sex and neuter status only | Δ +0.066 (-0.047 to 0.182) |
| Whine count as the only added input, 84 dogs | Δ +0.074 (-0.011 to 0.162). The other five, one at a time: -0.020 to +0.027 |
| Dogs dropped by the f0-whine rule (2 of the 39 are blank cells) | 7 yes and 32 no, against 51 and 61 kept (p = 0.002) |
| Dogs dropped for a missing whine measure | 10 yes and 18 no, against 41 and 43 kept (p = 0.28) |
| Any f0 whine, yes or no, 149 dogs of check 6 | Δ +0.032 (-0.010 to 0.076) |
| f0 whine count, 0 for none, the same 149 dogs | Δ +0.064 (0.002 to 0.126) |

**Strongest rival explanation for the small gain: the eligibility rules.** The rule "made f0 whines" is related to the
owner's answer. With the rule on missing measures it drops 67 dogs, most of which whined little or not at all. The
primary compares dogs that mostly whined a lot, so it cannot see that part. With those dogs back in and only the
whine count added, the gain was larger. That comparison was picked afterwards, on a table already searched in PR #91, and its interval only just
clears 0. It is a question for new dogs, not a finding. It is one more reason not to read "Inconclusive" as "whines
add nothing".

**Order and text.** GitHub's push log shows plan, amendments and harness pushed before the results: `fdf928f` at
16:31 UTC, `5f26499` at 17:47 UTC. The plan section is byte-identical from `e527598` on, and the harness and second
route from `fdf928f` on. That the score was run only once cannot be checked from outside.

**Changed by the check.** Wording in the status, results, limits and next test; the note on the approval in
Amendment 3; the import guard of the unit test, which now skips only when a named package is missing. No published
number, no scoring code and no verdict changed.

**Not checked.** The full simulation table: one row (baseline 0.60, true gain 0.05) was repeated for 46 of its 100
sets with the harness's own answer generator, and gave 15% "Supported" and 17% "Contradicted" against the published
19% and 14%. The authors' coding of the videos and whines. The private session behind the approval.
