# Run: do whine measures add to observed separation behaviour in flagging owner-reported separation problems?

- Status: **blocked** at the scoring step. Plan frozen in `e527598`. The eligibility audit ran
  ([below](#eligibility-audit--2026-12-22)); no model was fitted and nothing was scored. The local
  ml-pipeline guard refuses any model fit until the user signs off its checkpoints, and this unattended
  run cannot obtain that.
- Species and scope: dogs. One published lab separation test of family dogs, reanalysed from its
  public table. No audio is used. This project plays no sounds and runs no animal test.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first self-checker. An independent checker agent
  reviews the PR afterwards.
- Repository commit, runtime version, date, command: branch `ext-separation-whine-srd` from `49cad9a`.
  Python 3.13, `experiments/separation_whine_srd_requirements.txt`. 2026-12-22. Command:
  `python experiments/separation_whine_srd.py MOESM2_PATH --out research/runs/2026-12-22-ext-separation-whine-srd.json`
  (eligibility audit only, see below)
- Track: T-60, [PR #60](https://github.com/lazarevtill/pets2human/pull/60), opened as `[NEW]` and renamed.
- Source: S69 in the [ledger](../../SOURCES.md#source-ledger).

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

Run once after the plan commit, with no model and no score. Output:
[`2026-12-22-ext-separation-whine-srd.json`](2026-12-22-ext-separation-whine-srd.json), SHA-256
`91c43dda8c6c2fe65734a685430c99d57eeb005bb7531a9c022b135b3e3d4e85`. Counts only.

| Step | Dogs |
| --- | --- |
| Rows in the table (unique Dog IDs, no duplicate rows) | 167 |
| Excluded: owner answer missing | 8 |
| Excluded: age, sex, neuter or a behaviour score missing | 8 |
| Excluded: no f0 whines | 39 |
| Excluded: a whine measure missing (HNR 28, jitter 1, entropy 1) | 28 |
| **Eligible for the primary test** | **84: 41 reported yes, 43 no (prior 0.49)** |
| Check 6 sample: whining yes or no and a complete baseline | 149: 57 yes, 92 no (prior 0.38); 128 whined |

**What this changes.** The plan expected about 121 dogs, the paper's count of dogs with f0 whines. HNR
is missing for 28 of them, so the frozen rule keeps 84. The stop rule (at least 60 dogs and 10 per class)
still passes. With 84 dogs, a test fold holds about 17 dogs, and the interval of an AUC gain will be wide.

**Already seen now.** The class counts and priors above. The owner-reported share is higher among the
eligible dogs (0.49) than in the check 6 sample (0.38). This hints at the answer of check 6, which is
therefore no longer blind. It says nothing about the primary comparison, which is made within the
eligible dogs.

## Amendment 1 · 2026-12-22, after the audit, before any score

Added, not replacing anything. **Check 7 (sensitivity to the HNR exclusion).** The primary comparison
without HNR: five whine measures, on every dog that passes the first three rules and has those five.
Same folds rule, seed, model and interval. It is reported beside the primary and does not change the
verdict rule. Reason: 28 of the dogs with f0 whines lack only HNR, and dropping them could select dogs.

## Blocker

The analysis needs a logistic regression fitted on training folds. On this machine an ml-pipeline guard
denies any fitting code until the user signs off its first two checkpoints in `ml_pipeline/PIPELINE.md`
(one after data inspection and a problem contract, one after preprocessing and a model rationale). This
run is unattended. A workflow message is not the user's sign-off, and the guard says not to route around
it. So no harness that fits a model was written, and nothing was scored.

**Exact missing input.** The user's sign-off of those two checkpoints for this test, or the user switching
the guard off for this project. Then: add the scoring harness exactly as frozen above (plus check 7), run
it once, and complete this record.

## Results

Not scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-60, new track; follows B01's
  principle of testing a vocal cue beyond prior behaviour, on a new sample. Plan commit `e527598`,
  [PR #60](https://github.com/lazarevtill/pets2human/pull/60) (draft).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill fills the first
  three roles. Self-check of the audit: the unit test plants each exclusion once and checks the stop rule.
  The independent checker is a separate agent.
- Output from each role and unresolved responsibility: steward, source row S69 and the audit above;
  analyst, stopped before fitting. The scoring stays with the track owner once the guard allows it.
- Independent replay: pending. A checker can recount the audit with the command above.
- Contribution log, source use and discovery impact: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md)
  and [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) rows for PR #60. No discovery changed.
- One next discriminating test: the frozen primary, scored once when the guard allows it. A gain of at
  least 0.05 with an interval above 0 would support the claim; an interval below 0.05 would contradict it.
