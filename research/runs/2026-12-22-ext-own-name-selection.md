# Run: does cats' rebound to their own name survive including cats that did not habituate?

- Status: **inconclusive** under the frozen rule (stop rule 3 cap). Plan frozen in `f2b5033`
  before the data table was opened; harness committed in `67cdd28` before the single scoring run.
- Species and scope: domestic cats as listeners to human speech. A reanalysis of one published
  habituation study. This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner agent, data steward, analyst and first self-check. An
  independent checker agent replayed the PR at `997393b`
  ([check](https://github.com/lazarevtill/pets2human/pull/75#issuecomment-7938872465)); see
  [Changes after independent check](#changes-after-independent-check-2026-12-22).
- Repository commit, runtime version, date, command: branch `ext-own-name-selection` from
  `49cad9a`; Python 3.13 with scipy 1.17.1 and pypdf 6.1.1; 2026-12-22;
  `python -I experiments/own_name_selection.py XLSX PDF` (see [Results](#results-2026-12-22)).
- Dataset source, pinned version and permitted use: see [Source](#source).
- Creator, collection and annotation credits, source and terms links, changes and applicable
  notices: see [Source](#source).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  the response-magnitude table of Experiments 1–4, read locally. Non-commercial research. No
  audio or video exists in the supplement and none is used. Only aggregate numbers are published:
  no cat names, owner details or per-cat rows.
- Documented basis for each step and any unresolved gap: article Rights statement, CC BY 4.0.
- Labels and meaning: a **response magnitude** is the mean of blind raters' 0–3 scores for one
  clip. Raters compared the cat's behaviour before and after a recorded word, with the word masked.
  It is an observed orienting response. It says nothing about what the name means to the cat.
- Hypothesis / competing explanation: see [Plan](#plan).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule).
- Split rule, unique group counts, duplicate and overlap audit: no model is fitted, so there is
  no train/test split. The unit is the cat. All cats are scored once. Cats share households, and
  some cats took part in more than one experiment; see [Robustness](#robustness-checks).
- Baseline, comparison and primary metric: see [Primary test](#primary-test).
- Seed, validation procedure, resource budget and stop condition: seed 20261222; one scoring run
  (47 s CPU); stop rules below.
- Results: [below](#results-2026-12-22). Experiment 1, every cat: +0.64 on the 0–3 scale (95%
  interval +0.07 to +1.20), exact p = 0.052. Selection alone predicts +0.18 (−0.27 to +0.63) for
  the habituated cats; they show +0.95.
- Control outcome and plausible remaining confounds: under the plateau null, selection alone does
  not explain the Experiment 1 habituated rebound, but can explain those of Experiments 3 and 4.
  Both depend on the null model (see [Sensitivity](#descriptive-experiments-2-and-3)). Remaining:
  the name is the most familiar word; the null's shape is assumed.
- Reproduction artifacts: [aggregate JSON](2026-12-22-ext-own-name-selection.json),
  [harness](../../experiments/own_name_selection.py),
  [exploratory check](../../experiments/own_name_selection_explore.py),
  [self-check](../../experiments/own_name_selection_check/self_check.py),
  [tests](../../tests/test_own_name_selection.py).
- Conclusion: see [Conclusion](#conclusion).
- One next discriminating test: see [Next test](#next-test).

## Plan

**Question.** [Saito and coauthors (2019)](https://doi.org/10.1038/s41598-019-40616-4) played each
cat four nouns, then its own name, all in its owner's voice. In Experiment 1, 11 of 16 cats
responded less to noun 4 than to noun 1. Only these "habituated" cats were analysed: their
response rose from noun 4 to the name, t(10) = −3.34, P = 0.007. With every tested cat included,
is the response to the name still above the response to noun 4? Could the selection alone
produce the rebound?

**Why the paper does not settle it.** Keeping only cats whose noun 4 response was low picks cats
whose noun 4 score was low partly by chance. Their next score tends to be higher even if the name
is just one more word. This is regression to the mean. The paper does not report the five
excluded cats or the size of this effect.

**Competing explanations**

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Cats respond more to their own name than to a fifth word | rebound with all cats; habituated rebound above the selection-only range | Primary test and rival simulation |
| Selection on a low noun 4 score makes the rebound | all-cat rebound near zero; habituated rebound inside the selection-only range | Rival simulation |
| Habituation continues, so a fifth word would draw even less | the all-cat test is conservative | Sensitivity null 1 |
| Trial order does not matter at all; all five scores are exchangeable | larger selection-only rebound | Sensitivity null 2 |
| Cats in one home are not independent (same owner voice, same visit) | the all-cat result weakens when homes are the unit | Robustness check 1, if homes can be told apart |
| One or two cats drive the result | leave-one-out p-values cross 0.05 | Robustness check 2 |
| The name is the most familiar word, not recognised by sound | same as the first row | **Cannot be ruled out here**; the paper's Experiment 2 addresses it |

## Source

Saito, Shinozuka, Ito and Hasegawa, *Domestic cats (Felis catus) discriminate their names from
other words*, Scientific Reports 9:5394 (2019), [10.1038/s41598-019-40616-4](https://doi.org/10.1038/s41598-019-40616-4).
[Author correction](https://doi.org/10.1038/s41598-019-46257-x) (2019): ages and household counts
in Methods and Table S5 only; no response data changed. Article and supplementary information
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (article Rights statement, Crossref
licence field). Fetched by the batch data steward on 2026-12-22 and kept outside Git:

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 2, data, XLSX](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-019-40616-4/MediaObjects/41598_2019_40616_MOESM2_ESM.xlsx) | 76,814 | `18c94ec3ab4263ea1b8e96f331c25c344bcd81b1e8c2b303391c70ee096d04ee` |
| [ESM 1, supplementary tables and figure, PDF](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-019-40616-4/MediaObjects/41598_2019_40616_MOESM1_ESM.pdf) | 860,804 | `41dcc8c57e0358327105504ac82ed6dc5441f9f8f981b87ce81098008b9ffb13` |

The supplementary tables list cats by name (the correction names two of them). Names stay out of
Git. New source ID: S93 (the next free number on other open branches was unclear; the maintainer
may renumber).

**Data already inspected before this commit.** The full article text (results, methods, printed
counts and test statistics, figure captions) and the author correction. File sizes and SHA-256.
The XLSX and the supplementary PDF have **not** been opened. Figure 2 shows means of habituated
cats only. No figure or text gives the excluded cats' scores, so the all-cat answer is not
foreseeable from print.

**Printed numbers the harness must reproduce** (habituated = noun 4 below noun 1):

| Experiment | Speaker | Words | Cats | Habituated | Rebound among habituated |
| --- | --- | --- | --- | --- | --- |
| 1 | owner | nouns | 16 | 11 | 9 of 11 rose; t(10) = −3.34 |
| 2 | owner | other cats' names | 34 (24 home, 10 café) | 15 (6 home, 9 café) | home 6 of 6, café 3 of 9 |
| 3 | owner | nouns | 29 (20 home, 9 café) | 21 (14 home, 7 café) | 13 of 21; t(20) = −2.46 |
| 4 | unfamiliar women | nouns | 33 | 20 | 13 of 20; t(19) = −2.10 |

## Eligibility

- For each cat, y1 … y4 are the response magnitudes to the words in presentation order, and y5
  to its own name. If the table gives single raters' scores, y is their mean per clip, as in the
  paper.
- Eligible: every cat with y1, y4 and y5 present. Missing cats are counted and reported.
- Habituated: y4 < y1, strictly, as in the paper's wording.
- d = y5 − y4 for each cat.

**Stop rules.**

1. If the table holds only habituated cats, publish the exclusion counts as an audit and stop.
2. If presentation order cannot be recovered (noun 1 versus noun 4), stop at an audit.
3. If the rule does not give 11 of 16, or the habituated paired t differs from −3.34 by more than
   0.01, report the discrepancy and continue. If the table marks habituated cats, use that mark
   for the habituated subset. The verdict is then capped at inconclusive.

## Primary test

Experiment 1, every eligible cat.

- *Statistic:* the mean of d over all eligible cats.
- *Test:* exact two-sided sign-flip test. Under the null, d is symmetric about zero, as when noun
  4 and the name are exchangeable within a cat. p = share of all 2^n sign patterns with
  |mean| ≥ |observed mean|. When the scores lie on a grid of 1/2520 (means of up to ten raters'
  integer scores), the count is exact by a sum-count table; otherwise by 1,000,000 random patterns
  with the seed.
- *Interval:* 95% percentile bootstrap over cats, 10,000 resamples, seed 20261222.
- *Beside it, the paper's analysis:* the same numbers for the habituated cats, with the paired t.
  A random-intercept model with two scores per cat gives the same t as a paired t-test.

## Rival simulation: selection alone

A world where the name is just a fifth noun, analysed with the paper's rule.

- *Primary null, "plateau":* fitted on the noun trials (y1–y4) of all eligible cats only; the
  name scores are not used. Trial means m1–m4 from the data; m5 = m4. A cat effect and trial noise,
  both normal, with variances from a one-way random-effects analysis of the noun residuals
  (method of moments, cat variance floored at 0). Scores are clipped to 0–3.
- Each run draws as many cats as are eligible, applies y4 < y1, and records the habituated count,
  the mean rebound of the habituated cats, and their paired t. Runs with fewer than two
  habituated cats are counted and left out of the t summary.
- 10,000 runs, seed 20261222.
- *Reported:* the expected rebound (mean over runs), its 2.5–97.5% range, the share of runs at or
  above the observed habituated rebound (with +1 in numerator and denominator), and the share of
  runs in which the published analysis (habituated cats, two-sided paired t, p ≤ 0.05, positive
  rebound) would report a rebound. The same share for a paired t on all cats is a calibration
  check.

## Decision rule

The hypothesis is that the Experiment 1 rebound does not depend on the habituation exclusion.

- *Supported within scope:* all-cat mean d > 0 with exact p ≤ 0.05, **and** the observed
  habituated rebound lies above the 97.5th percentile of the plateau null.
- *Falsifier:* all-cat exact p > 0.05, **or** the observed habituated rebound lies inside the
  plateau null's 95% range. Either means the published Experiment 1 result depends on the
  exclusion. This would not show that cats fail to tell their names apart. It would limit what
  Experiment 1 alone shows.
- *Reversed:* all-cat mean d < 0 with p ≤ 0.05 is reported as contradicted in the other direction.
- One primary test, so no correction for multiple tests. Secondary and robustness results are
  reported whatever they show and cannot change the verdict.

**Forecast (planner's, not a test).** The rebound shrinks with every cat included and may
survive. The selection-only null gives a positive expected rebound.

## Secondary analyses

1. *Experiment 4* (unfamiliar speakers, 33 cats): the primary test and the plateau null, the same
   way, with its own fitted null. Reported with the same labels, but it does not change the
   primary verdict.
2. *Experiments 2 and 3, descriptive:* the same numbers for Experiment 3 (all cats) and for
   Experiment 2 home cats and café cats separately, if the table marks the environment. Experiment
   2 home cats are the most selected group (6 of 24).

## Robustness checks

1. *Homes as the unit:* if the XLSX or supplementary tables tell homes apart, average d within
   each home and repeat the exact sign-flip test over homes. If they do not, say so.
2. *One cat at a time:* the all-cat test with each cat left out; report the smallest and largest p.
3. *The excluded cats alone:* mean d and sign-flip p for the non-habituated cats, descriptive.
4. *Sensitivity null 1, "continued decline":* m5 = m4 + (m4 − m1)/3.
5. *Sensitivity null 2, "exchangeable":* each cat's five observed scores shuffled within the cat
   in each run, then the paper's rule applied.

Sensitivity nulls are reported beside the primary null. They cannot change the verdict.

## Limits known before the run

- A reanalysis of one study's published scores. The raters, clips and stimulus recordings are not
  re-examined.
- 16 cats in Experiment 1. A true effect of moderate size could fail the all-cat test.
- Some cats appear in more than one experiment (4 of Experiment 4's cats were in Experiment 1),
  so the experiments are not independent samples.
- A rebound to the name shows that cats can tell the name from other words by sound. It does not
  show what the name means to them.

## Implementation notes before scoring

Written after the plan commit `f2b5033` and after reading the table layout, before any score
was computed. No analysis choice in the plan changed.

- *Layout read.* The XLSX has one sheet per experiment, one row per clip, with each rater's 0–3
  score and their average. Every tested cat is present: 16, 34, 29 and 33 cats with five clips
  each. Words are labelled by presentation order (Noun or Name 1–4, then the cat's own name).
  Stop rules 1 and 2 do not apply. Every printed average equals its raters' mean.
- *One split cat ID.* In Experiment 2 one cat's four word clips and its name clip carry IDs
  that differ only in letter case, in adjacent rows. Cat IDs are matched ignoring case.
- *Homes.* The XLSX has no home column. Supplementary Tables S2–S5 give an owner ID per cat: 11
  owners in Experiment 1 and 21 in Experiment 4, as the article and its correction state. The
  table rows are in the same order as the XLSX cats, but some IDs are spelled differently.
  Rows are paired by position, and the harness stops if any ID that matches exactly sits at
  another position. Owner stands in for home; in Experiment 2 two owners share one home.
- *Simulated cats.* The simulations draw as many cats as have all five scores (all of them).
- *Software.* Standard library, plus scipy 1.17.1 for t-test p-values and pypdf 6.1.1 to read
  owner IDs from the PDF ([requirements](../../experiments/own_name_selection_requirements.txt)).
  The exact sign-flip count divides the scaled scores by their common divisor; the result is
  the same.
- *Tests* on synthetic inputs only: [tests/test_own_name_selection.py](../../tests/test_own_name_selection.py).

## Results (2026-12-22)

Scored once, from the repository root, with the [requirements](../../experiments/own_name_selection_requirements.txt)
installed and the two supplementary files passed by path:

```sh
python -I experiments/own_name_selection.py 41598_2019_40616_MOESM2_ESM.xlsx 41598_2019_40616_MOESM1_ESM.pdf
```

The output is the [aggregate JSON](2026-12-22-ext-own-name-selection.json) (SHA-256
`d51312ee165a9d5ff9dbd03da4b50c593d02e7e1cffc901ad19f4e417ef0bb7f`). It holds no cat or owner IDs.
Scores are response magnitudes on the 0–3 scale. d = own name minus noun 4, so a positive d is a
rebound. The paper prints t with the opposite sign.

**Reproduction.** Every printed count matched: 16, 34, 29 and 33 cats; 11, 6 + 9, 21 and 20
habituated; 9, 6, 3, 13 and 13 that rose. The habituated paired t matched for Experiment 3 (2.46)
and Experiment 4 (2.10), but not for Experiment 1: 3.20 against the printed 3.34. Stop rule 3
therefore caps the Experiment 1 verdict at inconclusive.

### Primary: Experiment 1, every cat

16 cats from 11 owners.

| Cats | n | Mean d | 95% interval (bootstrap) | Rose / fell | Exact sign-flip p |
| --- | --- | --- | --- | --- | --- |
| **All** | 16 | **+0.64** | +0.07 to +1.20 | 12 / 4 | **0.052** |
| Habituated (the paper's subset) | 11 | +0.95 | +0.40 to +1.52 | 9 / 2 | 0.012 |
| Not habituated (left out by the paper) | 5 | −0.04 | −1.10 to +1.06 | 3 / 2 | 1.00 |

Reported beside it, not the primary test: a paired t on all 16 cats gives 2.15, p = 0.048.

### Rival: selection alone

10,000 simulated Experiment 1 studies under the plateau null, where the name is just a fifth noun:

- The habituated cats' expected rebound is **+0.18** (95% range −0.27 to +0.63). The observed +0.95
  lies above that range. 0.04% of runs reached it.
- The paper's analysis (habituated cats, paired t, p ≤ 0.05, positive) reported a rebound in
  **10.3%** of these studies. A paired t on all cats did so in 2.4%, close to the nominal 2.5%.

### Verdict

**Inconclusive under the frozen rule**, because the printed t was not reproduced (stop rule 3).
Without the cap the rule would read "falsifier met": with every cat counted, the exact p is 0.052,
just above 0.05. The second condition held. Under the plateau null, which the frozen rule uses,
selection alone does not explain the Experiment 1 habituated rebound.

### Robustness checks (pre-declared; cannot change the verdict)

| Check | Result |
| --- | --- |
| Homes as the unit (11 owners; 5 with two cats) | mean +0.85, exact p = 0.027 |
| One cat left out at a time | p from 0.015 to 0.10 |
| The 5 cats left out, alone | −0.04, p = 1.00 |
| Sensitivity null 1, continued decline | expected −0.01 (−0.44 to +0.43); observed above |
| Sensitivity null 2, exchangeable | expected +0.42 (−0.30 to +1.10); observed inside, 6.6% of runs at or above |

### Secondary: Experiment 4, unfamiliar speakers

33 cats from 21 owners. All cats: **+0.13** (−0.18 to +0.43), 19 rose, 13 fell, 1 tied, exact
p = 0.43. The 20 habituated cats: +0.38 (+0.04 to +0.74), t = 2.10 as printed. Selection alone
predicts +0.20 (−0.06 to +0.47), so the observed rebound lies inside the range; 8.7% of runs reached
it. Under the same rule as the primary, the falsifier is met on both conditions. The paper's
analysis reported a rebound in **29%** of simulated no-discrimination studies of this size. Homes
as the unit: +0.23, p = 0.16. The all-cat interval (−0.18 to +0.43) still contains the kept cats'
+0.38, so the all-cat rebound is not detectable, not shown to be absent.

### Descriptive: Experiments 2 and 3

| Group | All cats: mean d, exact p | Habituated: n, mean d | Selection alone: expected (95% range) | Subset paired t reports a rebound under the null |
| --- | --- | --- | --- | --- |
| Exp 3, nouns, multi-cat homes and café (29) | +0.06, p = 0.74 | 21, +0.32 | +0.17 (−0.13 to +0.46) | 18% |
| Exp 2, other cats' names, homes (24) | −0.17, p = 0.42 | 6, +1.11 | +0.43 (−0.10 to +0.95) | 31%\* |
| Exp 2, other cats' names, café (10) | −0.27, p = 0.46 | 9, −0.09 | +0.06 (−0.44 to +0.56) | 4%\* |

\* A stand-in, not the paper's Experiment 2 analysis. The simulation runs a paired t on each
environment's habituated cats (5 df for homes). The paper fitted a mixed model to all 15
habituated cats, then a post-hoc t(13) = −3.43. The Exp 3 share uses the paired t, as frozen.

In Experiment 2 the 18 home cats the paper left out responded less to their own name than to the
fourth name: −0.60, 16 of 18 fell, exact p = 0.0017. The 6 kept cats all rose, above the
selection-only range. Selection works both ways: the cats left out were those with a high fourth
score.

Sensitivity nulls move the "reports a rebound" shares. Continued decline gives 2.0% (Exp 1), 16%
(Exp 4), 3.3% (Exp 3) and 44% (Exp 2 homes); the exchangeable null gives 17%, 35%, 36% and 29%.

They also move where the kept cats' rebound falls. Added after the independent check; the
numbers were already in the JSON.

| Kept cats' rebound | Plateau (primary): expected (95% range), share at or above | Continued decline | Exchangeable |
| --- | --- | --- | --- |
| Exp 1, +0.95 | +0.18 (−0.27 to +0.63), 0.04%: above | −0.01 (−0.44 to +0.43), 0.01%: above | +0.42 (−0.30 to +1.10), 6.6%: inside |
| Exp 4, +0.38 | +0.20 (−0.06 to +0.47), 8.7%: inside | +0.14 (−0.12 to +0.40), 3.2%: inside, near the edge | +0.31 (−0.05 to +0.66), 33%: inside |
| Exp 3, +0.32 | +0.17 (−0.13 to +0.46), 15%: inside | +0.02 (−0.27 to +0.31), 2.1%: **above** | +0.35 (−0.03 to +0.74), 56%: inside |

So the Exp 1 rebound lies above the selection-only range under two of the three nulls, and inside
it under the exchangeable null. The Exp 3 rebound lies inside the range under two of the three
nulls, and above it under continued decline. The Exp 4 rebound lies inside under all three, but
near the edge under continued decline.

### Exploratory, after scoring

Decided after the results; these do not change the verdict.

- *Why the t differs* ([script](../../experiments/own_name_selection_explore.py)). The printed
  Experiment 1 t equals the unpaired t on the same 11 cats, 3.344. In those cats, noun 4 and
  own-name scores correlate at −0.13. A random-intercept model then estimates the cat variance at
  zero and returns the unpaired t. So the table is the one the paper analysed. The cap's trigger
  is a model detail, not different data. In Experiments 3 and 4 the correlation is positive (0.64
  and 0.21) and the paired t matches.
- *Floor.* Of the 5 Experiment 1 cats left out, 4 responded more to noun 4 than to noun 1 and 1
  scored the same. A floor of non-responding cats does not drive the all-cat result.

### Self-check

A [second implementation](../../experiments/own_name_selection_check/self_check.py) by the same
agent, with its own XLSX parsing of the printed averages, enumeration of all 65,536 sign patterns,
and a 200,000-run numpy plateau null with another generator. It gives 16 cats, 11 habituated,
mean d +0.6437, exact p 0.05194, and a null of +0.178 (−0.271 to +0.634). This is a self-check,
not an independent replay.

### Forecast

The planner forecast that the rebound shrinks but may survive. It shrank from +0.95 to +0.64 and
missed 0.05 by 0.002.

## Changes after independent check (2026-12-22)

An independent checker agent replayed the PR at `997393b`
([check](https://github.com/lazarevtill/pets2human/pull/75#issuecomment-7938872465)). It reran the
harness in a fresh venv and got a byte-identical JSON. Its own reimplementation (openpyxl, all
2^16 sign patterns, its own bootstrap and a 20,000-run numpy plateau null) matched every count and
test value. It found no problem with the numbers, the frozen verdict or the process. It found six
wording and disclosure problems. The plan, the harness and the JSON are unchanged. The original
text is in commit `997393b`.

1. *"The rebound disappears / is removed" in Exp 3 and 4 said too much.* The all-cat means are
   +0.06 (−0.24 to +0.34) and +0.13 (−0.18 to +0.43). The Exp 4 interval still contains the kept
   cats' +0.38. The Conclusion, the DISCOVERY_REVIEWS row and the PR now say "not detectable with
   every cat counted".
2. *"In Exp 1 the rebound is not a product of selection alone" did not name the model.* It holds
   under the plateau and continued-decline nulls. Under the pre-declared exchangeable null, the
   observed +0.95 lies inside the range, and 6.6% of runs reach it. The text now names the model.
3. *Sensitivity nulls for Exp 3 and 4 were given only as shares.* The table under
   [Descriptive](#descriptive-experiments-2-and-3) now gives their ranges. Under continued decline,
   Exp 3's kept-cat rebound (+0.32) lies above the selection-only range (top +0.31, 2.1% of runs);
   Exp 4 is near the edge (3.2%). The checker's own exploratory AR(1) null, fitted because noun
   correlations fall with lag, puts Exp 3 at 11% and Exp 4 at 4.9%. That model is the checker's;
   it is not in this PR's code. The evidence strength below now states this dependence.
4. *The DISCOVERY_REVIEWS row said "exact p = 0.052, so the frozen verdict is inconclusive".* The
   p value alone would meet the falsifier. The verdict is inconclusive only because stop rule 3
   caps it. The row now says so.
5. *The SOURCES row said "all 112 tested cats".* 112 is the number of cat-sessions. Some cats
   took part in more than one experiment, so there are fewer distinct cats. The row now says
   "112 cat-sessions".
6. *The Exp 2 "paper's analysis" share used a stand-in.* The simulation runs a paired t on 6 home
   cats (5 df). The paper fitted a mixed model to all 15 habituated cats, then a post-hoc
   t(13) = −3.43. The column is now labelled "subset paired t", with a note. The 10–31% range in
   the summary now separates the stand-in.

Rerun on 2026-12-22 after these edits: same inputs (SHA-256 checked), same command, JSON SHA-256
`d51312ee…` again. The exploratory and self-check scripts print the same values.
`python -m unittest discover -s tests` passes (see the PR).

## Conclusion

Under the plateau null that the frozen rule uses, the Experiment 1 own-name rebound of the kept
cats (+0.95) is not a product of selection alone; the continued-decline null agrees, but under
the exchangeable null it lies inside the selection-only range (6.6% of runs). With every cat
counted it is +0.64 on a 0–3 scale, but the frozen exact test gives p = 0.052. That alone would
meet the falsifier; the verdict is capped at inconclusive by stop rule 3. In Experiments 3 and 4,
the rebound is not detectable with every cat counted (+0.06, −0.24 to +0.34; +0.13, −0.18 to
+0.43). These intervals do not rule out a rebound the size of the kept cats' in Exp 4. Under the
plateau null, the kept cats' rebound lies within what selection alone produces, and the subset
paired t reports a rebound in 10% (Exp 1) to 29% (Exp 4) of studies where cats do not tell the
name from other words, and in 31% of a stand-in for the Exp 2 home analysis. The evidence that cats pick out their name rests mainly on Experiment 1, and there it
sits at the 0.05 boundary when every cat counts. This does not show that cats fail to recognise
their names. It shows that the published analysis overstates the evidence.

**Evidence strength.** Moderate for the method point: in these data the habituated-only analysis
cannot separate a rebound from selection in Experiments 3 and 4. This depends on the null model.
Exp 4 lies inside the range under all three pre-declared nulls, but near the edge under continued
decline (3.2%). Exp 3 lies inside under the plateau and exchangeable nulls, but above the range
under continued decline (2.1%). Weak either way for the Experiment 1 all-cat rebound, which sits
at the boundary (exact 0.052, paired t 0.048, homes 0.027, leave-one-out 0.015 to 0.10). One
reanalysis of one published table. Self-checked, and replayed by an independent checker agent on
the same data. Not replicated on new cats.

**Limits.**

- The plateau null assumes normal cat and trial effects clipped to 0–3. The size of the selection
  effect, and the 10–31% shares, depend on that model; the sensitivity nulls move them both ways.
- A reanalysis of one table. Clips, raters and stimuli are not re-examined. Owner stands in for
  home, and owners were paired with cats by table position.
- 16 cats in Experiment 1. Some cats took part in several experiments, so the experiments are not
  independent samples.
- Familiarity: the name is the word the cat hears most. This run cannot separate recognising the
  name by its sound from responding to any very familiar word.
- An orienting response to the name says nothing about what the name means to the cat.

## Next test

Run this frozen harness, unchanged and before opening the scores, on a habituation dataset that
includes a control arm in which cats hear a fifth noun instead of their name, with the same
habituation rule. The control arm measures the selection rebound directly, with no model. If the
name arm's rebound beats the control arm's with every cat counted, the Experiment 1 result is
supported; if not, it is selection. This project runs no new playback, so it needs an existing
dataset of that design or one shared by its authors.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-75 (new track, opened as
  [NEW]); no parent. Plan commit `f2b5033`; harness commit `67cdd28`;
  [PR #75](https://github.com/lazarevtill/pets2human/pull/75).
- Track owner / data steward / analyst / checker: @lazarevtill accountable. Claude Code (Opus
  5.5) acted as owner agent, data steward, analyst and self-checker: one agent in sequence. A
  separate checker agent then replayed the PR.
- Output from each role and unresolved responsibility: steward, source terms, digests, layout
  audit and owner pairing (above); analyst, the harness, single run and JSON; self-check, a
  second implementation of the decisive numbers; checker, a byte-identical replay, its own
  reimplementation and six wording fixes (above). Open: maintainer review.
- Independent replay or self-check: self-check (see [Self-check](#self-check)) and an
  independent checker agent's replay on the same data
  ([check](https://github.com/lazarevtill/pets2human/pull/75#issuecomment-7938872465)). Both are
  agents, not people. No fresh-data replication exists.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md) (S93), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md):
  qualifies a published finding; no project discovery changed.
