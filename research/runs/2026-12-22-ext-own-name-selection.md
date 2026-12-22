# Run: does cats' rebound to their own name survive including cats that did not habituate?

- Status: **proposed** (plan frozen before the data table was opened)
- Species and scope: domestic cats as listeners to human speech. A reanalysis of one published
  habituation study. This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner agent, data steward, analyst and first self-check. An
  independent checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branch `ext-own-name-selection` from
  `49cad9a`; Python 3.13, standard library only; 2026-12-22; command fixed in the result section.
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
  of under a minute; stop rules below.
- Results: not yet run.
- Control outcome and plausible remaining confounds: not yet run.
- Reproduction artifacts: not yet run.
- Conclusion: not yet run.
- One next discriminating test: not yet run.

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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: [NEW]; ID set after GitHub
  assigns the PR number. Plan commit: this commit.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus
  5.5) as owner agent, steward, analyst and self-check; independent checker agent afterwards.
- Output from each role and unresolved responsibility: pending.
- Independent replay or self-check: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the result.
