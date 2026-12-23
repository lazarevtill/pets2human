# Run: does the link between non-linear phenomena in whines and owner-reported separation problems survive holding the number of whines fixed?

- Status: **proposed**. Plan frozen in this commit, before any association was computed.
- Species and scope: dogs. One published lab separation test of 167 family dogs, reanalysed from its
  public per-dog table. No audio. No model is fitted. This project plays no sounds and runs no animal test.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first self-checker. A separate checker agent replays
  the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t60-nlp-whine-count` from `9c9343b`.
  Python 3.13; packages to be pinned in `experiments/t60_nlp_whine_count_requirements.txt`. 2026-12-23.
  Command, fixed now: `python -I experiments/t60_nlp_whine_count.py MOESM2_PATH --out research/runs/2026-12-23-t60-nlp-whine-count.json`
- Track: T-60. Parent: [PR #60](https://github.com/lazarevtill/pets2human/pull/60) (blocked draft), which asks
  a different, model-based question on the same table.

## Question

[Marx and coauthors (2021)](https://doi.org/10.1038/s41598-021-83614-1) report that dogs whose owners
report separation problems more often had non-linear phenomena (NLP: frequency jumps, subharmonics,
chaos) in their whines. Text: odds ratio 3.237, β 1.175 ± 0.419, z 2.802, p = 0.005. Table S4, demographic
NLP model after backward selection: SRP 1.17 (SE 0.42, z 2.80, p 0.01) with neutered −0.86.

`NLP occurrence` is a per-dog flag: 1 if any of the dog's f0 whines had NLP. A dog that whines more has
more chances to show one. So the flag should rise with the number of whines.

**Among dogs with f0 whines, is NLP occurrence still associated with the owner's yes/no report when dogs
are compared only within strata of equal whine count?**

**What the labels are.** `SRD` is the owner's yes/no answer to "does your dog struggle with separation
problems?". It is a report, not a diagnosis and not the dog's feeling. `NLP occurrence` and
`number of f0 whines` are the authors' codes of one 3-minute separation in a lab. Nothing here says what a
whine means, and no meaning is translated.

**Why it matters.** If an acoustic "quality" flag only tracks how much a dog whines, it adds nothing that a
whine counter does not give. That bears on whether whine quality can carry state information for a
translator. The same risk applies to every per-animal "occurrence" feature in this project.

## Independence from existing work

[PR #60](https://github.com/lazarevtill/pets2human/pull/60) asks whether whine measures add held-out
discrimination beyond behaviour scores, with fitted logistic models. It is blocked before scoring. This
test fits no model. It asks whether the published in-sample link is a whine-quantity effect. It drops #60's
HNR and behaviour-score requirements, which kept mostly dogs that whined a lot. No other PR, branch or
earlier cycle uses this table (checked with `gh pr list --state all --limit 300` and `git ls-remote --heads
origin` on 2026-12-23).

## Data and licence

- Source: S333 in the [ledger](../../SOURCES.md#source-ledger). The same article is S160 on #60's branch,
  which is not on `main`; the maintainer can merge the two rows.
- Supplementary file 2, `41598_2021_83614_MOESM2_ESM.xlsx`, 43,249 bytes, SHA-256
  `f8e9fc16afda883f11975e49fef26c5eaf162b324369ca671975abaead57188a`, sheet `Dataset`, 167 rows.
  Columns used: `Dog ID` (uniqueness check only), `SRD`, `neut`, `f0 whines`, `number of f0 whines`,
  `NLP occurrence`, `NLP ratio`.
- Supplementary file 5, `41598_2021_83614_MOESM5_ESM.xlsx`, SHA-256
  `5883df2bcf566b5dded14ec802452a4ee686f281a2a9da759cb0304c4f6f9dbd` (Table S4), the reference claim.
- Licence: the article's Rights statement, re-read on 2026-12-23, licenses the article under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and names no exception for the supplementary
  files. The Data availability statement says all data are in the article and its Supplementary Information.
  Crossref lists CC BY 4.0 for the version of record. The use is analysis with credit. Only aggregate
  numbers and original code are published. No dog IDs, breeds, per-dog rows or audio.

## Eligibility, fixed now

A dog is eligible if all hold, checked in this order, with each exclusion counted under its first failing
reason:

1. `SRD` is `Yes` or `No`.
2. `f0 whines` is 1.
3. `number of f0 whines` is a number ≥ 1.
4. `NLP occurrence` is 0 or 1.

No age, sex, neuter, behaviour-score or HNR rule. One row per dog: the script stops if a `Dog ID` repeats,
and counts exact duplicate rows. Label-free consistency check, reported only: among eligible dogs, how
often `NLP occurrence` = 1 agrees with `NLP ratio` > 0.

**Stop rule.** If fewer than 60 dogs are eligible, or either `SRD` class has fewer than 10 dogs, or fewer
than 10 eligible dogs have `NLP occurrence` = 0, report counts only and stop as inconclusive.

## Unit, split and reserved groups

The unit is one dog. Nothing is trained or tuned, so there is no training split. All eligible dogs are the
reserved set and are scored once. Strata are built from `number of f0 whines` alone, without `SRD` or
`NLP occurrence`.

**Strata.** Quintile edges are `numpy.quantile(counts, [0.2, 0.4, 0.6, 0.8])` (default linear method) over
the eligible dogs. Duplicate edges are merged. A dog's stratum is the number of edges strictly below its
count, so bins are right-closed and tied counts always share a stratum. Edges and stratum sizes are
reported.

## Statistics

Per stratum, a 2×2 table: a = yes and NLP, b = yes and no NLP, c = no and NLP, d = no and no NLP.

- **Estimator.** Mantel-Haenszel common odds ratio, Σ(ad/n) / Σ(bc/n). A stratum where one `SRD` level or
  one NLP level is absent carries no information and is left out. In an informative stratum with a zero
  cell, 0.5 is added to all four cells. The estimate is undefined if no stratum is informative. The
  unstratified odds ratio uses the same estimator with one stratum.
- **Primary test.** `SRD` shuffled within strata, 10,000 draws. Statistic T = Σ a (yes-reported dogs with
  NLP). One-sided, in the paper's direction: p = (1 + #{T* ≥ T}) / 10,001.
- **Interval.** 2,000 bootstrap draws. In each draw, dogs are resampled with replacement within each
  stratum, keeping stratum sizes and the observed edges. The MH OR is recomputed with the same estimator.
  Percentile 95% interval. Undefined draws are counted and left out; if more than 50 are undefined, the
  interval is flagged and decision rules 2 and 3 cannot apply.
- **Baseline.** On the same dogs, the unstratified odds ratio and Fisher's exact test, one-sided in the
  paper's direction (`scipy.stats.fisher_exact`, `alternative="greater"`). The two-sided p and a 2,000-draw
  dog-bootstrap interval of the unstratified OR are reported too.
- **Seed.** Each resampling step creates a fresh `numpy.random.default_rng(20261223)`, so results do not
  depend on the order of steps.

## Decision rule, fixed now

Applied in this order:

| Result | Verdict |
| --- | --- |
| Unstratified one-sided Fisher p > 0.05 | **Not reproduced here** |
| Stratified p ≤ 0.05 and MH OR interval lower end > 1 | **Link survives the count** |
| Stratified interval includes 1 and log MH OR ≤ half the unstratified log OR | **Count explains the link** |
| Anything else, or fewer than 2 informative strata, or a flagged interval | **Inconclusive** |

**Falsifier for the paper's reading.** "Count explains the link": the published direction appears without
stratification (Fisher p ≤ 0.05), but within count strata the interval includes 1 and at least half of the
log odds ratio is gone.

**Forecast.** The stratified OR shrinks toward 1, giving "count explains the link" or inconclusive. Reason:
in #60's label-free audit, NLP occurrence tracked whine count. If owners who report problems also have dogs
that whine more, the crude OR is inflated. The stratified interval will be wide: most dogs without NLP
are in the low-count strata, so the high strata carry little information.

## Secondary and robustness checks, reported whatever they show, not verdict-changing

1. **Tertile strata** (robustness). Same estimator, test, interval and seed with edges at 1/3 and 2/3.
2. **Decile strata** (robustness, closer matching of counts). Same, with edges at 0.1 to 0.9.
3. **Count × neuter strata** (the paper's covariate). Quintile stratum × `neut` (`Yes`/`No`), up to 10
   strata. Dogs with `neut` missing are left out of this check only; the unstratified OR on that subset is
   reported beside it.
4. **Whine count by `SRD`.** AUC = P(a yes-dog has more f0 whines than a no-dog), ties counted 0.5, with
   medians per class. Two-sided permutation p over 10,000 shuffles of `SRD`: p = (1 + #{|AUC* − 0.5| ≥
   |AUC − 0.5|}) / 10,001. This is the path by which count could inflate the crude OR.
5. **NLP ratio by `SRD`**, among eligible dogs with ≥ 10 f0 whines. NLP ratio does not grow with the
   number of chances the way the flag does. Same AUC, one-sided permutation p in the paper's direction
   (yes higher).
6. **Label-free.** Share of dogs with NLP in each quintile stratum.
7. **Second route for the primary p (self-check).** The exact conditional one-sided p, by convolving the
   hypergeometric distribution of a in each informative stratum. It must match the permutation p within
   Monte Carlo error.

Anything decided after seeing results will be labelled exploratory.

## Rival explanations

| Explanation | What it predicts | Handled by |
| --- | --- | --- |
| NLP occurrence is a whine-quantity effect | stratified OR near 1, crude OR above 1; check 4 shows yes-dogs whine more | Primary, check 4 |
| Owners hear NLP whines at home and so report problems (the authors' own suggestion) | link survives the count | Primary; cannot be told apart from a stress link here |
| Quintiles are too coarse to hold count fixed | decile OR lower than quintile OR | Check 2 |
| Neuter status confounds (it entered the paper's model) | count × neuter OR differs from the primary | Check 3 |
| The per-whine rate, not the flag, carries the link | check 5 positive while the flag is not | Check 5 |

## Data already inspected before this plan

- From #60's frozen plan and audit (public): 167 dogs and 22 columns; level names; supplementary files 1, 3,
  4 and 5 read in full, including Table S4. 84 dogs eligible under #60's HNR rule (41 yes, 43 no). Among the
  112 dogs passing #60's first three rules, the 28 lacking HNR made a median of 2.5 f0 whines against 32.5,
  and showed NLP 12 of 28 against 71 of 84. These are label-free and show that NLP occurrence tracks whine
  count.
- The paper's text: 139 dogs whined, 121 had f0 whines (4,086 whines, mean 29.14, SD 36.89), 90 had at
  least one NLP.
- By this run, on 2026-12-23: the article's Rights, Supplementary Information and Data availability
  sections; Crossref metadata; Table S4 printed in full; the `Dataset` header row (167 × 22); the value sets
  of `SRD` and `neut` (`Yes`, `No`), `f0 whines` and `NLP occurrence` (0, 1); that `number of f0 whines` is
  numeric and integer-valued and `NLP ratio` numeric. No counts by any label, no eligibility count, no
  stratum edge and no association between `SRD` and NLP or whine count were computed by anyone in this
  project.

## Budget and stop

Seconds of compute on 2 threads. One scoring run. The exact conditional p is the self-check. No audio, no
contact with anyone, no new animal work.

## Results

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-60, parent #60. Plan commit: this
  commit. PR: to be opened as a draft right after the push.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill fills track owner,
  data steward, analyst and first self-check. The independent checker is a separate agent.
- Output from each role and unresolved responsibility: to be completed.
- Independent replay or self-check: to be completed.
- Links to contribution log, source-use row and proposed discovery impact: to be completed.
