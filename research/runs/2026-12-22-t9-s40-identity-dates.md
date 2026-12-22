# Run: do S40's cats keep a recognizable meow from one recording to another, and does a clip split overstate it?

- Status: **proposed** (frozen plan; nothing scored)
- Species and scope: domestic cats; the 14 cats whose meows are measured in the published supplement of
  Russo, Schild and Knörnschild 2025 (S40). Published per-call measurements only; no audio exists here.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) acts as
  track owner's agent, data steward and analyst. Checker: pending.
- Repository commit, runtime version, date, command: plan written on 2026-12-22 from `49cad9a`; Python 3.13,
  numpy 2.3.5, scipy 1.16.3, scikit-learn 1.7.2. Command, fixed before scoring:
  `python -I experiments/cat_identity_s40.py XLSX > research/runs/2026-12-22-t9-s40-identity-dates.json`
- Dataset source, pinned version and permitted use: see [Source and terms](#source-and-terms).
- Track: T-9, an independent sample. [PR #9](https://github.com/lazarevtill/pets2human/pull/9) tested ten
  cats of one CatMeows home; this run uses other cats, other homes, another recorder and the authors' own
  measurements. [PR #12](https://github.com/lazarevtill/pets2human/pull/12) found the S45 replication blocked, and
  [PR #18](https://github.com/lazarevtill/pets2human/pull/18) counted S40's cats and dates but scored nothing.

## Question

Take two S40 cats, each recorded in two different recordings. Do the published measurements of their meows
show which recording belongs to which cat better than chance? Secondly, does the usual leave-one-clip-out
naming score overstate how well a cat is named from a recording the model has not heard?

**Claim under test:** S40's meows carry a cat-specific acoustic pattern that recurs across recordings.

## Source and terms

Russo, D., Schild, A. B. and Knörnschild, M. (2025). Meows encode less individual information than purrs and show
greater variability in domestic than in wild cats. *Scientific Reports* 15, 43490.
[doi:10.1038/s41598-025-31536-7](https://doi.org/10.1038/s41598-025-31536-7). Recordings by A. Schild; measurements
by the authors.

- **File:** Supplementary Material 2, `41598_2025_31536_MOESM2_ESM.xlsx` from Springer static content, fetched
  2026-12-22, 210,396 bytes, SHA-256 `96e9ce58d7835f2e4c18eecbc4f7a479f9a4fd82e6092f05393cf5714d93d45c`.
  Sheet `Data S1_meows F. catus`: 276 rows, 14 cats; per call a file name, cat name, sex, cat ID, duration,
  mean spectral centroid and the means of MFCC 1 to 10. It is kept outside Git and is not republished.
- **Licence statement on the article page (read 2026-12-22):** "Open Access This article is licensed under a
  Creative Commons Attribution 4.0 International License, which permits use, sharing, adaptation, distribution
  and reproduction in any medium or format, as long as you give appropriate credit to the original author(s) and
  the source, provide a link to the Creative Commons licence, and indicate if changes were made. The images or
  other third party material in this article are included in the article's Creative Commons licence, unless
  indicated otherwise in a credit line to the material."
- **Does it cover the supplement?** Yes, on the following basis. The two supplementary files are listed on the article page
  under the article's "Supplementary Information", with no separate licence or credit line. The article's data
  statement says "All data in this manuscript is available in the electronic supplementary material". The
  journal's [policies](https://www.nature.com/srep/journal-policies/editorial-policies) describe such files as
  part of "this published article (and its Supplementary Information files)" and correct them like the
  article. The workbook contains no licence or rights text of its own. Springer Nature's licensing pages say
  nothing specific about supplementary files. This is the remaining gap: no publisher sentence names the
  supplement explicitly. It matters only for redistribution, and this run redistributes nothing. Under the
  narrower journal rule that published materials are "freely available to any researcher wishing to use them
  for non-commercial purposes", this non-commercial analysis is covered as well. This is a project reading, not legal advice.
- **Use:** local, non-commercial analysis of the 12 numeric measurements; model fitting (linear discriminant
  analysis) on them. **Published:** code and aggregate numbers only. No cat name, cat ID, file name, date or
  per-call row is published. Consent: the paper reports written consent from the owners and shelters; no animal is
  recorded, contacted or exposed to anything by this run.

## What counts as a session

The methods say each cat "was recorded for 1 h each on one to five different days (on average, three days per
cat)" in 2020 and 2021. They do not describe the file names. Each file name holds the cat's name, a 3- or
4-digit **recording number**, a call label and number, a **4-digit token** before `_BP`, and a segment number.
All 22 distinct tokens read as valid day-month pairs, and no cat has more than four. Because the paper does not
confirm that they are dates, the frozen rule applies:

- **Primary session = recording number.** Each cat has its own recordings. This is the weaker split: several recordings
  of one cat can fall on the same day and setup. One cat has six recording numbers, but the paper reports at most five
  days, so recording numbers are not days. Three cats have all their recordings under a single token.
- **The token as a day** is used only in check S1, which cannot change the verdict.

## Eligibility and grouping

- **Calls:** all 276 rows, minus 4 whose file name marks the caller as only "wahrscheinlich" (probably) the
  named cat. 272 calls. The parsing check uses all 276, as published.
- **Block:** one cat, one recording; the mean of its calls. Recording numbers are matched within a cat, so a
  number reused by two cats gives two blocks.
- **Eligible cats:** two or more recordings after the exclusion: **13 of 14 cats, 49 blocks**. The cat
  with one recording takes part only in the metric and as a naming class.
- **Rank:** the order of a cat's recordings by recording number (1 to at most 6). A rank stratum is the set of
  eligible cats' blocks with the same rank.
- No duplicate file names; no two calls with identical measurements.

## Measurement and metric

The 12 published measurements: duration (s), mean spectral centroid (Hz), mean MFCC 1 to 10. They are
standardized over the 272 calls for numerical conditioning only; the statistic below does not change under
any rescaling of the features.

For cats i and j, the metric is the pooled within-cat scatter S of all *other* cats' calls (each cat's calls
minus that cat's mean), so it is estimated leave-pair-out and the scored pair never shapes its own metric.

## Primary statistic

For two eligible cats i, j and two ranks p < q that both cats have, let a_i, a_j be their blocks at rank p and
b_i, b_j those at rank q. The match is correct if

`(a_i − a_j)ᵀ S⁻¹ (b_i − b_j) > 0`,

that is, if pairing each cat with itself fits better than swapping the two cats (T-9's rule with a Mahalanobis
inner product). Ties (absolute value below 1e-9) count 0.5. Anything common to one rank cancels.
**Matching accuracy** averages matches within each pair of cats, then all pairs equally. Chance is 0.5.
13 cats give 78 pairs and 279 matches. The rank strata hold 13, 13, 12, 6, 4 and 1 blocks.

- **Null:** within each rank stratum, shuffle whole blocks among the eligible cats, independently between strata.
  S is recomputed from the shuffled labels. The single-recording cat never moves. 20,000 orders including the
  true one, seed 20261221. p is the share of orders scoring at least the observed accuracy (one-sided).
- **Interval:** delete-one-cat jackknife over the 13 eligible cats; the cat is removed everywhere, including the
  metric. 95% interval = estimate ± t(0.975, 12) × jackknife SE, clipped to [0, 1].

## Decision rule and falsifier

- **Identity supported within scope:** p ≤ 0.01 and the jackknife interval lies above 0.5.
- **Contradicted (falsifier):** p > 0.05 and the upper bound is below 0.75, halfway from chance to perfect.
- **Inconclusive:** anything else.
- **Limits on wording, fixed now:** there is no background control, so a positive result covers *cat plus home
  and recording setup*, not voice alone. Sessions are recordings that may share a day. If identity is supported
  but S1 has p > 0.05, the claim is "across recordings", not "across days".
- **Inflation claim (secondary S2):** supported if the cat-bootstrap 95% interval of the gap lies above 0;
  otherwise not supported.

## Parsing check, run first

14-way linear discriminant analysis (scikit-learn `LinearDiscriminantAnalysis()` defaults: SVD solver, priors
from class sizes) on all 276 calls and 12 features, leave-one-clip-out, plain accuracy. It must lie within ±5
points of the published 63.2% (58.2% to 68.2%), or the run stops before anything else is scored. The paper's
results section states 65.2% for the same analysis; that is inside the window too. The authors used stepwise
selection in SPSS, so an exact match is not expected.

## Also reported; none changes the verdict

- **S1, days:** the primary test with the 4-digit token as the session, ranked by month then day. 10 cats have two
  or more tokens: 27 blocks, 45 pairs, 68 matches. Same null with its own 20,000 orders from the same seed, jackknife over 10 cats.
- **S2, naming:** 14-way LDA as in the parsing check, on the 272 eligible calls. Balanced accuracy (mean recall)
  over the 13 eligible cats, scored (a) leaving out one clip and (b) leaving out that cat's whole recording,
  training on everything else. The gap is (a) minus (b). 95% interval: 10,000 bootstrap draws of the 13 cats
  with replacement (mean of per-cat recall differences, percentile), seed 20261221.
- **S2b, naming by day:** as S2, but leaving out the cat's whole token-day, over the 10 cats with two or more tokens,
  with its own leave-one-clip-out comparator and interval on the same 10 cats.
- Counts: calls, cats, blocks, strata sizes, pairs and matches for each test.

## Competing explanations

| Explanation | Primary | S1 (days) | S2 gap |
| --- | --- | --- | --- |
| A stable individual meow | above 0.5 | above 0.5 | small or moderate |
| Home, room and recording setup that differ by cat | above 0.5 | above 0.5 | small or moderate |
| A day's state or setup shared by same-day recordings | above 0.5 | near 0.5 | large |
| No cat-specific pattern beyond a recording | near 0.5 | near 0.5 | large if clip-out names cats |

The first two rows cannot be told apart here. Sex, age, size, breed and context (food anticipation or other
attention) are not controlled either; 12 of the 14 cats are male.

## Data already inspected

- The article: abstract, methods, results and statements on rights and data. The abstract gives 63.2% for
  meows and the results 65.2%.
- The workbook: sheet names, document properties (no licence text), the header row of the meow sheet, the
  structure of file names with cat names masked, and these counts: calls per cat, recordings and tokens per cat,
  calls marked "probably", recording numbers and tokens shared between cats, duplicates and cell types.
- **Not inspected:** any measurement value, summary or model fit. No score of any kind has been computed on
  these data by this project. T-18 counted cats and dates in the same file without measurements.
- Known from earlier work: T-9's result on CatMeows (0.871 across sessions; ten-way naming 0.62 with the same
  session allowed, 0.39 without).

## Stop rule and budget

One scoring run, at most two processes, about 15 minutes. Stop without scoring anything else if the workbook hash differs,
the sheet does not hold 276 rows of 14 cats with 12 numeric measurements, or the parsing check fails.
Nothing is tuned. Any analysis decided after seeing a score is labelled exploratory.

## Known limits

- Published averages per call, not audio: no background, pitch or level control is possible.
- 13 cats; homes are not given in the file, so cat and home cannot be separated.
- Recording numbers are a weaker session than days. The day reading of the token is plausible but unconfirmed.
- The authors chose which calls to cut and measure; their selection is inherited.
- Recognizable to this method does not mean recognized by cats or people, and says nothing about meaning.

## Handoffs and track record

- Track ID: T-9 (independent sample). Parent: [PR #9](https://github.com/lazarevtill/pets2human/pull/9). Plan
  commit: this commit.
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both roles.
  Checker: pending.
