# Run: does the link between non-linear phenomena in whines and owner-reported separation problems survive holding the number of whines fixed?

- Status: **inconclusive: the published link was not reproduced here**, so the frozen "count explains"
  falsifier could not apply. Crude OR 2.05 (0.87 to 5.36), one-sided Fisher p = 0.077, 117 dogs. Within
  whine-count quintiles, MH OR 1.02 (0.34 to 3.13), p = 0.62. Plan frozen in `fa22b70`, code in `cbcb540`,
  scored once ([results](#results--2026-12-23)).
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

## Results · 2026-12-23

Scored once with the code of `cbcb540`. Output:
[`2026-12-23-t60-nlp-whine-count.json`](2026-12-23-t60-nlp-whine-count.json), SHA-256
`51744c397072b12f1f8c37b75e74a769ab301a41053026c7c3d587641b5035dc`. Aggregates only. A second run gave the
same bytes.

**Eligibility.** 167 rows, unique Dog IDs, no duplicate rows. Excluded: 8 without an owner answer, 42 without
f0 whines (`f0 whines` 0 or blank). No dog failed rules 3 or 4. **117 dogs eligible: 54 reported yes, 63 no.
87 had NLP, 30 did not.** The NLP flag agreed with `NLP ratio` > 0 for all 117. The table has the paper's 121 dogs
with f0 whines and 90 with NLP; the 4 left out lack an owner answer (label-free recount). The stop rule passed.

**Primary and baseline (frozen).**

| Comparison | Dogs | Odds ratio (95% interval) | One-sided p |
| --- | --- | --- | --- |
| Baseline: unstratified | 117 | 2.05 (0.87 to 5.36) | 0.077 (Fisher; two-sided 0.137) |
| **Primary: within whine-count quintiles** | 117 | **1.02 (0.34 to 3.13)** | **0.62** (exact route 0.61) |

The baseline: 44 of 54 yes-reported dogs had NLP (81%), against 43 of 63 others (68%). The one-sided Fisher p
is above 0.05. **Frozen verdict: "not reproduced here".** The falsifier rule needs the crude link at p ≤ 0.05
first, so it does not apply. Read descriptively, the stratified log OR keeps 2% of the crude log OR.

**Strata (label-free edges 4, 12, 27.2 and 54.6 f0 whines).**

| Quintile (f0 whines) | Dogs | Had NLP | Reported yes | NLP, yes / no |
| --- | --- | --- | --- | --- |
| 1 to 4 | 26 | 5 (19%) | 7 | 1 of 7 / 4 of 19 |
| 5 to 12 | 22 | 18 (82%) | 10 | 9 of 10 / 9 of 12 |
| 13 to 27 | 22 | 18 (82%) | 11 | 9 of 11 / 9 of 11 |
| 28 to 54 | 23 | 23 (100%) | 13 | 13 of 13 / 10 of 10 |
| 55 or more | 24 | 23 (96%) | 13 | 12 of 13 / 11 of 11 |

21 of the 30 dogs without NLP made 4 or fewer f0 whines. Above 4 whines, nearly every dog had NLP. The
reported-yes share rises from 27% in the lowest quintile to 54% to 57% in the top two. So the crude odds ratio
mixes two links with count: count with NLP, and count with the owner's report.

**Secondary checks (frozen, not verdict-changing).**

| Check | Dogs | Result |
| --- | --- | --- |
| 1. Tertile strata | 117 | MH OR 1.62 (0.60 to 5.17), p = 0.25 |
| 2. Decile strata | 117 | MH OR 1.10 (0.43 to 2.96), p = 0.58 |
| 3. Quintile × neuter strata | 112 | MH OR 0.84 (0.28 to 2.77), p = 0.73; crude on the same dogs 1.85 (0.78 to 4.73), Fisher p = 0.12 |
| 4. Whine count by report | 54 yes, 63 no | Median 25 against 15 f0 whines; AUC 0.61; two-sided p = 0.038 |
| 5. NLP ratio by report, ≥ 10 f0 whines | 40 yes, 40 no | Median 0.185 against 0.203; AUC 0.52; one-sided p = 0.36 |
| 6. NLP share by quintile | 117 | 19%, 82%, 82%, 100%, 96% (table above) |
| 7. Exact conditional p, second route | — | 0.612, 0.251, 0.579, 0.724 against permutation 0.617, 0.254, 0.580, 0.728 (quintiles, tertiles, deciles, count × neuter) |

No bootstrap draw was undefined in any check.

### Exploratory, decided after the score

Not part of the frozen plan and not verdict-changing. Output:
[`2026-12-23-t60-nlp-whine-count-exploratory.json`](2026-12-23-t60-nlp-whine-count-exploratory.json), SHA-256
`e95e1a0f83a3b812fd410cebef3f43189c2b42acfce6f8c7a21ba7c7ec388eb5`, from
`experiments/t60_nlp_whine_count_explore.py`. Reason: the paper's estimate was adjusted for neuter status
by a fitted model, and my frozen baseline was not. Could the adjustment, not the count, explain why the
link did not reproduce?

| Check | Dogs | Result |
| --- | --- | --- |
| E1. Neuter strata only (non-model analogue of SRP + neutered) | 112 | MH OR 1.92 (0.85 to 5.21), p = 0.10 |
| E2. The "count explains" rule against E1 as the baseline | 112 | Not applicable: E1's p = 0.10 > 0.05. The count × neuter OR (0.84) is below 1, so none of E1's excess remains |
| E3. Crude Fisher p by a hypergeometric tail, second route | 117 | 0.0769, same as the frozen value |
| E4. Dogs with sex, neuter, age and trauma all known (the paper's likely model sample) | 104 (48 yes, 29 without NLP) | Crude 1.95 (0.80 to 5.14), Fisher p = 0.10; neuter strata 1.99 (0.83 to 5.32), p = 0.096; count × neuter quintiles 0.80 (0.26 to 2.72), p = 0.72 |

No non-model route here recovers the published OR 3.24 (p = 0.005). The neuter adjustment moves the crude
OR little. Within count strata, with or without neuter, the OR is near 1 on every sample tried.

### Self-check

The analyst checked the decisive numbers by a second route. The exact conditional p matched the
permutation p in every check (above). The crude Fisher p matched a hypergeometric tail (E3). The primary MH
OR was recomputed by hand from the published stratum tables: numerator 0.577 + 1.227 + 0.818 + 0.240,
denominator 0.923 + 0.409 + 0.818 + 0.663, ratio 1.017 (the 28 to 54 stratum has no dog without NLP and
carries no information; the top stratum got the 0.5 correction). Unit tests on synthetic data check tied
strata, the estimator and its correction, the exact against the permutation p, a count-only link that
vanishes within strata, the eligibility order and the decision rule. This is a self-check by the same agent,
not an independent replay.

## Conclusion

In this table, the owner-report link to NLP occurrence is weaker than published. Without the paper's model,
it does not reach p ≤ 0.05 (crude OR 2.05, p = 0.077; neuter-adjusted 1.92, p = 0.10). So the frozen verdict is
"not reproduced here", and the falsifier for the paper's reading was not formally tested. Descriptively,
nearly all of the crude difference sits between whine-count levels: within count quintiles the OR is 1.02,
and the per-whine NLP ratio shows no difference among dogs with 10 or more whines. Dogs reported as having
problems whined more in the lab (median 25 against 15 f0 whines, p = 0.038). Within strata, the interval
(0.34 to 3.13) is too wide to rule out an odds ratio near the published 3.2. This says nothing about what a
whine means or what a dog feels.

## Evidence strength

Weak. One published table, reanalysed; not a replication on new dogs. 117 dogs, of which only 30 lack NLP,
mostly in the lowest count stratum. The frozen verdict rests on a crude p near the 0.05 threshold (0.077).

## Limits

- The frozen baseline is unadjusted. The paper's 3.24 comes from a fitted logistic model after backward
  selection. Fitting that model was not allowed in this run. The gap between 3.24 and the non-model analogues
  here (1.92 to 1.99) is unexplained: model form, sample or coding could differ.
- Quintiles hold count only roughly. The lowest stratum spans 1 to 4 whines, where NLP rises fast with count.
  Deciles gave a similar answer (1.10).
- The owner's answer is a report, collected with the visit. The dogs were not assigned to anything.
- Check 4 (p = 0.038) is one of several secondary checks, with no correction for multiple tests.
- One 3-minute lab separation per dog. The NLP codes are the authors' codes of their own recordings,
  which are not public.

## One next discriminating test

Refit the published Table S4 model (NLP occurrence ~ SRP + neutered) on this table, then add log(number of f0
whines), with a runner allowed to fit models; this can share #60's scoring run. If the table gives SRP ≈ 1.17
and the count term drops it below half, the count explanation holds for the paper's own model. If the table
does not give about 1.17, the published table and the published model differ, and that gap is the next
audit.

## Reproduction

From a clean worktree of `loop-t60-nlp-whine-count`. `MOESM2_PATH` is supplementary file 2 from
`https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-021-83614-1/MediaObjects/41598_2021_83614_MOESM2_ESM.xlsx`
(SHA-256 `f8e9fc16…7188a`; the scripts refuse any other file).

```
uv venv --python 3.13 /tmp/t60v
uv pip install --python /tmp/t60v/bin/python -r experiments/t60_nlp_whine_count_requirements.txt
/tmp/t60v/bin/python -I experiments/t60_nlp_whine_count.py MOESM2_PATH --out /tmp/t60.json
/tmp/t60v/bin/python -I experiments/t60_nlp_whine_count_explore.py MOESM2_PATH --out /tmp/t60x.json
/tmp/t60v/bin/python -m unittest tests.test_t60_nlp_whine_count
```

The two outputs should match the SHA-256 values above. Each run takes a few seconds.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-60, parent
  [#60](https://github.com/lazarevtill/pets2human/pull/60). Plan commit `fa22b70`, code commit `cbcb540`,
  [PR #91](https://github.com/lazarevtill/pets2human/pull/91).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill was track owner,
  data steward, analyst and first self-checker. The roles overlap in one agent. The independent checker is a
  separate agent that replays the PR afterwards.
- Output from each role and unresolved responsibility: steward, licence re-read on 2026-12-23, input
  digests and source row S333; analyst, the frozen run, the secondary checks and the labelled exploratory
  checks; self-check, as above. Unresolved: the published model refit, which needs a runner allowed to fit
  models.
- Independent replay or self-check: self-check only so far. No fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md) (S333, use-log row for PR #91) and
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). No README discovery changed: the README does not
  report this published link.
