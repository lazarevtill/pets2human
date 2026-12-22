# Run: do Berlin cats' meows get longer or shorter within one recording?

- Status: **inconclusive** within scope: tau +0.122, and both 95% intervals cross +0.25 (plan frozen in
  `8d23265`, scored once from `8fa942a`). Evidence strength: weak.
- Species and scope: domestic cats; the meows measured by Russo, Schild and Knörnschild 2025 (S40) in
  Berlin homes and shelters. Published per-call duration only; no audio exists here.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as
  track owner's agent, data steward, analyst and first checker. An independent checker agent reviews afterwards.
- Repository commit, runtime version, date, command: plan written on 2026-12-22 from `49cad9a`; Python 3.13,
  numpy 2.4.6, standard library for the workbook. Command, fixed before scoring:
  `python -m experiments.s40_meow_order XLSX > research/runs/2026-12-22-ext-s40-meow-order.json`
- Dataset source, pinned version and permitted use: see [Source and terms](#source-and-terms).
- Track: T-8, an independent sample. [PR #8](https://github.com/lazarevtill/pets2human/pull/8) tested CatMeows (S03).
  This run uses other cats, other homes, another microphone and another cutting team.

## Question

Take each S40 recording with 3 or more measured meows of one cat. Does meow duration rise or fall with the
meow's position in the recording, in a direction the cats share? Is any shared trend larger than T-8's
±0.25 Kendall tau margin?

**Claim under test:** as in T-8's ten CatMeows homes, S40's cats share no trend of meow length with call
order as large as |tau| = 0.25.

T-8 found tau −0.042 (95% interval −0.159 to 0.131) in 10 Italian homes. That result is the reference. It
is quoted from [its JSON](2026-12-21-cat-call-order.json), not refitted. No S03 data is used here.

## Why this sample is independent

T-8 used clips cut by the CatMeows authors in three induced situations, with a collar microphone, in 10 homes
in Italy. S40 recorded cats in 12 households and 2 shelters in Berlin, for 1 h per day, with a handheld
shotgun microphone at 2 to 20 cm. The authors cut and measured the meows themselves. No cat is shared.
[PR #33](https://github.com/lazarevtill/pets2human/pull/33) uses the same table for cat identity (T-9). It asks
a different question with a different statistic; nothing here depends on it.

## Source and terms

Russo, D., Schild, A. B. and Knörnschild, M. (2025). Meows encode less individual information than purrs and
show greater variability in domestic than in wild cats. *Scientific Reports* 15, 43490.
[doi:10.1038/s41598-025-31536-7](https://doi.org/10.1038/s41598-025-31536-7). Recordings by A. Schild;
measurements by the authors.

- **File:** Supplementary Material 2, `41598_2025_31536_MOESM2_ESM.xlsx`, 210,396 bytes, SHA-256
  `96e9ce58d7835f2e4c18eecbc4f7a479f9a4fd82e6092f05393cf5714d93d45c` (the digest pinned in PR #33).
  Sheet `Data S1_meows F. catus` only. Columns read: file name, cat ID, duration. Kept outside Git.
- **Supplementary Material 1** (`41598_2025_31536_MOESM1_ESM.docx`, 38,815 bytes, SHA-256
  `72e277cc413e29cda402ac570823e621fa1c1c2207e553210d73c94afcadb628`) was read for Table S1. It lists name,
  sex, breed and call counts per cat. **It has no home or household column**, so no cat-to-home map exists.
- **Licence basis for this use.** The [article of record](https://pmc.ncbi.nlm.nih.gov/articles/PMC12695941/)
  carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its Associated Data section lists both
  supplements among the materials included in the article. The methods identify the authors’ duration
  measurements as part of Data S1. No separate credit exception was found for these tables. As in T-18,
  this analysis relies on the article licence for the authors’ own tables. No separate licence explicitly
  naming the files was found, as [PR #33](https://github.com/lazarevtill/pets2human/pull/33) notes.
  This record covers local analysis and aggregate reporting only. It does not assess model training
  or redistribution of the files.
- **Use:** local, non-commercial analysis of durations and of call order. **Published:** original code and
  aggregate numbers only. Cats are numbered by amount of data. No cat name, cat ID, file name, date or
  per-call row is published. **Changes:** durations are reduced to rank statistics and percentages.
- Consent: the paper reports written consent from owners and shelters. No animal is recorded, contacted or
  exposed to anything by this run.

## What counts as a recording and as order

Each file name holds the cat's name, a 3- or 4-digit **recording number**, the authors' call label (for
example "Meow" or "MeowLang"), a **call counter**, a 4-digit token that reads as a day and month, `BP_` and
a final token. The paper does not describe the names.

**Correction to the proposal, made from names only, before any duration was read.** The proposal assumed
that the token after `BP_` is the call order. It is not. It repeats within most recordings (unique in 2 of
the 34 recordings with 3 or more meows), and its values (`0020`, `0,120`, `0512`, `0,105`) read as band-pass
filter limits in kHz. The call counter is the only order in the names. Most recordings number all labels
in one series (for example "Meow 2", "MeowLang 3", "Meow 4").

Frozen rules:

- **Recording** = one cat ID and one recording number. Each such pair has a single date token (checked).
- **Order** = rank of the call counter within the recording. Gaps in the counter (in 11 of the 32 eligible
  recordings) are ignored; only order is used.
- The result is **conditional on the counter following time**. The authors "manually scanned recordings and
  stored meows", so a running count in scan order is plausible. It cannot be checked without audio.

## Eligibility

- All 276 rows, minus 4 whose name marks the caller as only "wahrscheinlich" (probably) the named cat: 272 calls.
- Recordings with 3 or more calls: 34 recordings, 247 calls, 13 cats.
- Minus 2 recordings whose counter repeats (two numbering series, so order is unknown).
- **Eligible: 32 recordings, 228 calls, 12 cats.** 3 to 22 calls per recording. Recordings per cat: 1, 1, 2,
  2, 2, 2, 2, 3, 3, 4, 5, 5. The proposal estimated about 30.

## Primary statistic (T-8's, with cats as the top unit)

1. Duration as published (seconds).
2. For each recording, Kendall tau-a between duration and call order: (pairs with the later call longer −
   pairs with it shorter) / all pairs. Ties count zero. T-8's own function is reused.
3. For each cat, the mean tau of its recordings, weighted by calls − 1.
4. **Estimate:** the mean over cats, weighted by the square root of the cat's total of calls − 1.

T-8 used households as the top unit. S40 publishes no home map, so cats are the top unit here. Some cats may
share a household (the paper: one household had four cats, the others one or two). Check C1 addresses this.

## Uncertainty and p

- **Bootstrap interval (primary):** 95% percentile interval from 10,000 draws, seed 20261222. Each draw
  samples cats with replacement, then each drawn cat's recordings with replacement, and repeats steps 3 and 4.
- **Sign-flip interval (T-8's):** T-8's exact sign-flip test over the 12 cat values with the same weights, and
  the interval that inverts it. It is in the verdict because a percentile bootstrap over 12 cats can be too
  narrow. This is stricter than the proposal.
- **Permutation p:** shuffle call order within every recording, 10,000 times, seed 20261222. Two-sided:
  p = (1 + shuffles with |estimate| at least the observed) / 10,001. It tests whether order carries any
  duration information. It does not enter the margin verdict.

## Decision rule and falsifier

- **Supported within scope (T-8's null transfers):** both 95% intervals lie inside −0.25 to +0.25.
- **Contradicted (falsifier):** both intervals lie wholly above +0.25, or both wholly below −0.25.
- **Inconclusive:** anything else.
- Also stated, without changing the verdict: whether the bootstrap interval excludes 0 and whether the
  permutation p is at most 0.05. A small shared trend inside the margin would be reported as such.
- Every result is labelled conditional on the counter being call order.

**Forecast (planner and owner):** the interval lies inside or straddles ±0.25. With about 30 recordings and
12 cats, inconclusive is likely. Contradicted is unlikely given T-8.

## Secondary, descriptive

On T-8's scale for its 25% check: the change in duration from first to last call in percent (T-8's least-squares
log slope, weighted as above), and the same per call step (log slope divided by calls − 1). Both with the same
bootstrap. T-8 found +5.7% first to last (interval −4.5% to 26.7%).

## Checks, reported whatever they show; none changes the verdict

- **C1, shared homes.** Cats recorded on the same date token in any of their admitted recordings are merged
  into one unit, a proxy for shared households and visits. This gives 5 units (1, 1, 2, 4 and 4 cats). Same
  statistic with these units on top, bootstrap over units with recordings nested, and the sign-flip test.
  With 5 units the smallest sign-flip p is 1/16, so only the direction and width are informative.
- **C2, length labels.** 14 eligible calls in 7 recordings carry an author label that names length ("Lang",
  "Kurz", "langgezogen"). The owner saw these labels next to their counters before freezing. C2 drops those
  calls and rescores recordings that keep 3 or more calls. A real trend should not depend on them.
- **C3, planted trend (positive control).** Each recording's real durations are multiplied by 1.25^x, with x
  running evenly from −0.5 at the first call to +0.5 at the last: a 25% lengthening, T-8's margin case. Also
  1.25^−x, a 20% shortening. The estimate, both intervals and the verdict are reported. This shows whether a
  T-8-sized change would be seen here, given S40's own spread.

## Competing explanations

| Explanation | Primary | C1 (shared homes) | C2 (no length labels) |
| --- | --- | --- | --- |
| Meows change with call order in a shared direction | shared tau | same direction | same direction |
| Counter is not time (scan order, quality, label series) | anything | anything | anything |
| Cutting or band-pass settings that vary with order | shared tau | same | same |
| Each cat or home has its own routine | near 0, wide | near 0, wider | near 0 |
| No shared change | near 0 | near 0 | near 0 |

The counter and band-pass rows cannot be excluded with this table. They limit any claim.

## Data already inspected

- The article: abstract, methods on recording, licence and data statements. No band-pass or naming rule is described.
- Table S1 of Supplementary Material 1: names, sex, breed and call counts per cat. No homes.
- The workbook: sheet names, the header row, and every file name of the meow sheet with cat names masked,
  so the labels, counters, date tokens and band-pass tokens were seen. Cat IDs were read for grouping.
- Counts from names only: recordings, calls per recording, counter and band-pass uniqueness, date clusters,
  length-labelled calls.
- **Not inspected:** any duration, centroid or MFCC value, any summary of them, or any statistic relating
  them to order. Nothing has been scored. Earlier work on this file (T-18, PR #33) did not read measurements.
- Known before: T-8's result and its spread on CatMeows.

## Stop rule and budget

One scoring run, one process, about a minute. Stop before scoring if the workbook hash differs, the sheet does
not hold 276 rows, a file name does not parse, the eligible counts differ from 32 recordings, 228 calls and 12
cats, or a duration is not a positive number. Nothing is tuned. Anything decided after the score is labelled
exploratory.

## What this decides for the translator

- **If supported:** two independent sources agree. A single clip stays the input unit for duration.
- **If contradicted:** T-8's null does not transfer. A model of earlier calls becomes worth testing for duration.
- **If inconclusive:** neither choice gains support from this run.

None of these says what a change in length would mean to a cat or to a listener.

## Known limits

- Published duration per call, not audio. No background, level, pitch or cut-position control is possible.
- 12 cats, an unknown number of homes. Call order is not clock time, and the counter is assumed to be order.
- The authors chose which calls to cut and measure. Their selection is inherited.

## Results

Scored once, on 2026-12-22, from `8fa942a`. [Aggregate output](2026-12-22-ext-s40-meow-order.json).
Everything above this heading is the frozen plan. Only the status line and the handoff section have
changed since.

**Verdict under the frozen rule: inconclusive.** Both intervals cross +0.25. The data neither confirm
nor contradict T-8's null on this sample. The pre-declared side statements: the bootstrap interval
includes 0; the permutation p is at most 0.05.

| Measure | Units | Tau | Bootstrap 95% | Sign-flip 95% | p |
| --- | --- | --- | --- | --- | --- |
| **Meow length (primary)** | 12 cats | +0.122 | −0.024 to 0.299 | −0.001 to 0.286 | sign-flip 0.051; permutation 0.041 |
| C1, cats merged by shared dates | 5 units | +0.088 | −0.100 to 0.266 | unbounded | sign-flip 0.31 |
| C2, without length-labelled calls | 12 cats, 30 recordings, 211 calls | +0.167 | 0.010 to 0.342 | 0.034 to 0.322 | sign-flip 0.020 |
| C3, planted 25% longer | 12 cats | +0.249 | 0.106 to 0.412 | 0.132 to 0.406 | sign-flip 0.001 |
| C3, planted 20% shorter | 12 cats | −0.079 | −0.224 to 0.089 | −0.182 to 0.056 | sign-flip 0.17 |
| T-8 reference (S03, quoted, not refitted) | 10 households | −0.042 | | −0.159 to 0.131 | sign-flip 0.51 |

Change in duration, as description: +13.1% from first to last call (−5.7% to +37.2%), and +2.3% per
call (−1.0% to +6.7%). T-8 found +5.7% (−4.5% to 26.7%).

Nine of the 12 cats have a positive tau. The cat with the most data has −0.04.

- **The direction is lengthening, but it is not established.** The permutation p (0.041) says call order
  carries some duration information. The sign-flip p for a direction shared by cats is 0.051. Neither
  is corrected for the checks, and the bootstrap interval includes 0.
- **C1:** with cats merged by shared dates, the estimate falls to +0.088 and the interval widens. If cats
  in one home share a trend, the 12-cat intervals are too narrow.
- **C2:** without the 14 calls whose label names length, the estimate rises to +0.167 and both intervals
  exclude 0. Those labels did not create the positive direction.
- **C3:** a planted 25% lengthening moved tau by only +0.13 (0.122 to 0.249), and a planted 20% shortening by
  −0.20. In T-8 a planted 25% gave tau 0.28 to 0.29 from −0.04, a shift of about 0.32. So durations vary
  more within an S40 recording, and here the ±0.25 rank margin stands for a change well above 25%. A
  T-8-sized change could not have been called contradicted on this sample. That limits what any verdict
  here could say.
- S40 points to lengthening (+0.12), T-8 to no change (−0.04). The intervals overlap. No test of the
  difference was planned.

### Self-check (same agent, second code path)

[`selfcheck.py`](../../experiments/s40_meow_order_check/selfcheck.py) reads the workbook with pandas and
openpyxl, parses names by splitting on underscores and computes tau-a with plain loops. It found the same
32 recordings, 228 calls and 12 cats, and the same estimate, +0.12188. This is a self-check by the agent
that wrote the harness, not an independent replay.

Exploratory, decided after the score, no verdict change:

- Durations tie inside 4 recordings. Tau-b (scipy) gives +0.123 instead of +0.122.
- Leaving out one cat at a time gives estimates from +0.097 to +0.162.

## Conclusion

In these 12 Berlin cats, later meows in a recording tended to be longer: Kendall tau +0.12, interval −0.02 to
0.30. That interval excludes neither no trend nor a trend at T-8's ±0.25 margin. T-8's null is neither
confirmed nor contradicted by this independent sample. Any trend here is conditional on the counter being
time order. Shared homes, cutting choices or band-pass settings could also produce it.

**For the translator:** no change. A single clip stays the input unit for duration by default, but this run
adds no support for that choice.

## Limits

- 12 cats in an unknown number of homes (5 date clusters as a proxy). With homes on top, the interval widens.
- Call order is the authors' counter, assumed to follow time. It is not clock time.
- The band-pass setting varies within recordings and may change measured duration. It was not analysed.
- The authors chose which calls to cut and measure, and did not publish how duration was measured.
- Here the ±0.25 rank margin corresponds to more than a 25% change, so the margin test is weak on this sample.
- No correction across the primary test and its checks.

**One next discriminating test.** On recordings with a time stamp per meow and known homes, test whether the
lengthening holds with homes as units and with elapsed time instead of the call counter.

## Reproduce

Download Supplementary Material 2 from the
[article page](https://doi.org/10.1038/s41598-025-31536-7) under CC BY 4.0, check its SHA-256 and keep it
outside the repository. From the repository root:

```sh
pip install -r experiments/cat_call_order_requirements.txt
python -m unittest discover -s tests
python -m experiments.s40_meow_order XLSX --audit
python -m experiments.s40_meow_order XLSX > research/runs/2026-12-22-ext-s40-meow-order.json
pip install -r experiments/s40_meow_order_check/requirements.txt
python -I experiments/s40_meow_order_check/selfcheck.py XLSX research/runs/2026-12-22-ext-s40-meow-order.json
```

The scoring run took about 40 s of CPU time with numpy 2.4.6 (about 4 minutes on a shared machine).
`--audit` gives the counts without reading the duration column.

## Handoffs and track record

- Track ID: T-8 (independent sample). Parent: [PR #8](https://github.com/lazarevtill/pets2human/pull/8).
  Plan commit `8d23265`; harness `8fa942a`, scored once; [PR #51](https://github.com/lazarevtill/pets2human/pull/51).
- Track owner: @lazarevtill. Data steward, analyst and first checker: Claude Code (Opus 5.5), one agent in all
  three roles. Independent checker: a separate agent, after this PR is ready.
- Steward output: digests, terms, eligibility and the correction of the order rule. Analyst output: harness,
  tests and the score. First check: the second code path above. No human has checked the code or the table,
  and there is no fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
