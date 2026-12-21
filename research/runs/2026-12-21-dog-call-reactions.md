# Run: B01 · does call type move a listening dog more when the caller is a dog?

- Status: **supported within scope, for these recordings** (reanalysis, answer foreseeable; plan frozen in `ed29688`, scored once)
- Species and scope: dogs as listeners; one published playback study, reanalyzed. This project
  plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst
- Date: 2026-12-21. Runtime: Python 3.13, standard library only
- Command: `python -m experiments.dog_call_reactions SUPPLEMENT_DIR`

> **This is not a blind test.** The published tables already fix its approximate answer: the two
> printed odds ratios below give a ratio near 12 and p near 0.001. The run can supply an exact
> number that nobody has printed, show how fragile it is, and limit the claim. It cannot count as
> a prediction that came true.

## Plan

**Question.** [Faragó and coauthors (2026)](https://doi.org/10.1038/s41598-026-46906-y) played one
minute of calls to each of 237 dogs and coded the first move: toward the speaker, away, or none.
Call type explained the first move for dog calls (Study 1) but not for human calls, human speech
or chimpanzee calls (Study 2). Is the call-type effect actually larger for dog calls?

**Why the paper does not settle it.** One significant and one non-significant result do not show
that two effects differ; that needs a [test of the difference](https://doi.org/10.1038/nn.2886).
The paper and its R script fit the two studies separately. The only pooled model in the script
compares the dogs' ages.

**Prior work**

- The authors' [2023 conference abstract](https://research.unipd.it/retrieve/ec390ce5-455c-4ee4-91d6-94d8abc9469e/CSF2023_abstractbook.pdf)
  describes 240 dogs in the same 12 groups. It reports contrasts within each caller species, with
  play calls of chimpanzees followed by *more* withdrawal than agonistic ones (p = 0.048), but no
  test of the difference between species. It also reports that noisier sounds were followed by
  withdrawal regardless of species and call type (p < 0.001). The 2026 paper does not repeat that.
- A [2021 abstract](https://real.mtak.hu/130459/1/7th-CSF-2021-Proceedings.pdf) from the same group
  reports 18 dogs hearing dog growls or whines, so some dog-call testing was done by then.
- [Huber and coauthors (2017)](https://doi.org/10.1007/s10071-017-1092-8) tested caller species by
  emotional valence directly in 53 dogs with other sounds. Only "approach the owner" showed an
  interaction (p = 0.023); approach to the loudspeaker did not (p > 0.15).
- Playback method papers warn that many listeners hearing the same recordings do not tell you about
  the whole call class ([Kroodsma 1990](https://doi.org/10.1016/S0003-3472(05)80180-0)), and that
  joining several recordings into one sequence
  [does not solve this](https://mmru.ubc.ca/wp-content/pdfs/Deecke%202006.pdf).

*What the search changed.* It replaced a shuffle of call types with an exact test, because shuffling
assumes no call-type effect at all, while the real null is an equal effect. It added check 4 and the
rule that limits the claim to these recordings. It added noisiness and testing period to the rivals.

**Competing explanations**

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Call type matters more when the caller is a dog | ratio above 1 | Primary test |
| Dogs react to call type about equally, whoever calls | ratio near 1 | This is the null |
| Some sounds draw every dog in, or push every dog away, whatever the call type | approach rates differ by source, ratio near 1 | Each source keeps its own rate |
| Listener sex or age differs between groups | ratio shrinks within sex and age | Check 3 |
| The effect belongs to these particular recordings, for example ten harsh growls | large primary ratio; the sources also differ widely among themselves | Check 4, only in part |
| Dog-call groups were tested in another period, or by another team | same as the first row | **Cannot be ruled out**: the table has no date or tester |
| Dogs avoid noisy sounds, and the dog growls were the noisiest | same as the first row | **Cannot be ruled out**: the table has no acoustic measures |

**Source.** Supplementary files of [10.1038/s41598-026-46906-y](https://doi.org/10.1038/s41598-026-46906-y),
fetched 2026-12-21, kept outside Git:

| File | SHA-256 |
| --- | --- |
| [1, raw data, CSV](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM1_ESM.csv) | `c89125df5357fd3b7d0753552dfe887254f2c2490706cdba6f3786f86baa9ff6` |
| [2, sequence script, Praat](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM2_ESM.praat) | `52d2c8d0d179f07581478e678ae48ed88d64260e1fe073cf44a2b02885af0990` |
| [3, figures and tables, PDF](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM3_ESM.pdf) | `7f9e89e8ec42b078dee7b30e9ea7e678ec7f52af715ba4736c8277b21dc50cd2` |
| [4, analysis script, R Markdown](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM4_ESM.rmd) | `c748b1d74021b3d2bce776c3c6e6c644e5421dfd1da4d5c1840a1615c9337011` |

The article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). None of the four files
states other terms. The human sounds used in the experiment are CC BY-NC-SA 4.0; no audio is in the
supplement and none is used here. The CSV lists dogs' names, so it is not copied into this repository.

**Eligibility.** All 238 rows minus the one dog that the authors' script removes (its age is
missing): 237 dogs, one row and one trial each. The harness reads that exclusion from their script.
Six dogs made no move and have no direction; the primary test leaves them out, as the paper did.

| Dogs per group | Distress | Agonistic | Play/comfort |
| --- | --- | --- | --- |
| Dog calls | 19 | 20 | 20 |
| Chimpanzee calls | 19 | 19 | 20 |
| Human non-verbal calls | 21 | 20 | 20 |
| Human speech | 18 | 21 | 20 |

**Contrast.** Agonistic against distress plus play/comfort. This is the paper's first stated
hypothesis ("hostile" against "non-hostile" calls), and the paper says that general sound rules
would make it hold for other species too. Two caveats: the paper proposed a second contrast,
positive against negative, and the first is the one that won in Study 1, so choosing it uses the
result; check 1 deals with that. Human speech counts as one of three "other" sources because Study 2
included it under the same prediction. It is acted English intonation, not a call; check 2 drops it.

**Primary test: one statistic, one two-sided p-value.** The unit is the dog.

- For each of the four sources, build a 2 × 2 table: agonistic or not, moved toward or away first.
- *Effect size:* **ratio** = (odds ratio of approach, non-agonistic against agonistic, for dog
  calls) / (the same odds ratio for the other sources, assumed common to the three).
- *Null:* ratio = 1. The shared odds ratio may take any value, and each source may have its own
  approach rate.
- *Test:* fix the row and column totals of all four tables, and the total number of dogs that
  approached after non-agonistic calls over the four tables. The number *x* of those that heard dog
  calls then has probability proportional to
  C(39′, x) · C(20′, m − x) · H(s − x), where 39′ and 20′ are the dogs that moved, m is all
  approaches to dog calls, s is the fixed total, and H(k) counts the ways the other three tables
  give k. This is the exact conditional test of equal odds ratios
  ([Zelen's setting](https://doi.org/10.1080/10618600.1996.10474706)) with one degree of freedom.
  p = twice the smaller tail, at most 1.
- *Estimate and 95% interval:* multiply each probability by ratio^x. The estimate makes the mean of
  x equal the observed value. The limits put 2.5% in each tail, so interval and p-value agree.
- Also reported as plain rates: approach-rate difference for dog calls, for the others pooled, and
  between the two, with Newcombe intervals. An effect can differ in odds and not in rates.
- The harness stops if the table does not reproduce the printed odds ratios and group sizes.

**Decision rule.** Five primary tests form one family: dog-call reactions, dog–human vocal
contingency, play rhythm, cat identity and cat call order. Holm correction applies across all five
at 0.05.

- *Supported within scope:* ratio above 1 and the p-value survives Holm. p ≤ 0.01 always survives.
- *Contradicted (falsifier):* ratio below 1 and the p-value survives Holm.
- *Inconclusive:* anything else.
- *Scope:* a supported result is worded "for these recordings" unless check 4 also has p ≤ 0.05.
  It is always labeled a reanalysis whose answer could be foreseen.

**Secondary checks**, reported whatever they show; none can turn the verdict positive:

1. *Choice of contrast.* The same test for positive against negative calls, and the primary p doubled.
2. *Fragile to a few dogs?* Drop each condition in turn. Dropping a source's agonistic group removes
   that source. The dog-agonistic group cannot be dropped: without it there is no contrast. Then
   put the six dogs without a move back as "did not approach".
3. *Sex and age.* The primary test with tables split by source, sex, and age above or up to the median.
4. *Recording sets.* All dogs in a group heard the same recordings, so each source supplies one
   recording set per call type. Take one log odds ratio per source (0.5 added to each cell) and
   compare dog calls with the mean of the other three by a t-test with 2 degrees of freedom.

**False positives and power**, 4,000 simulated studies each, with these group sizes, a 71% overall
approach rate and 2.5% of dogs not moving (`--simulate`):

| Simulated world | p ≤ 0.05 | p ≤ 0.01 |
| --- | --- | --- |
| No call-type effect | 2.4% | 0.5% |
| Sources differ in overall approach (55–85%) | 1.7% | 0.2% |
| Same, plus an equal fourfold call-type effect for every source | 2.2% | 0.4% |
| Recording sets differ by chance, SD 0.5 in log odds ratio | 4.7% | 1.5% |
| Recording sets differ by chance, SD 1.0 | **14.5%** | 6.3% |
| True ratio 4 | 38% | 18% |
| True ratio 9 | 80% | 60% |
| True ratio 14 | 93% | 80% |

The test is cautious under the first three nulls because small counts make exact p-values coarse.
**Power is poor.** A ratio of 9 means, for example, 84% against 36% approach for dog calls and no
difference for the others. Anything smaller would often be missed, so an inconclusive result would
not show equal effects. The SD 1.0 row shows what the primary test cannot see.

## What this decides for the translator

- *If supported:* wording about how another dog may react is developed from dog calls and dog
  listeners only. Emotion labels or rules learned from human or primate sounds are not carried over.
  The first candidate is "agonistic growl against other close-range dog calls", still to be tested
  with natural responses and new recordings.
- *If contradicted or inconclusive:* the translator does not present listener reactions as specific
  to dog calls, and natural vocal-to-response evidence (the dog–human contingency test in this
  family) comes before any wording about listeners.

Neither outcome says what a call means or what a dog feels or intends.

## Already inspected before freezing

- **Printed results.** Study 1: odds ratio 9.075 (9.07, 2.45 to 33.61 in Table S8), 57 dogs, and the
  valence and two-term models. Study 2: 0.75 (0.37 to 1.52 in Table S9), 174 dogs, and every model
  in Tables S8 and S9. Those tables include models with one parameter per group, so the full table of
  first moves by condition can be worked out from them. Also all model rankings (Tables 2, 3,
  S1–S3, S5), latency results (Figs. 3–5, Tables S4, S6), age and sex balance, and the two abstracts.
- **Arithmetic on printed numbers only.** Primary: ratio 12.1, interval 2.7 to 54, z = 3.3, p ≈ 0.001.
  Check 1: ratio 2.6, p ≈ 0.2. Check 4: t = 3.2 with 2 degrees of freedom, p ≈ 0.085. So the
  expected reading is "supported for these recordings, not shown for dog calls in general".
- **Raw table.** Columns, labels, missing values and group counts; first moves pooled over all
  conditions (164 toward, 67 away, 6 none); latency range. The first three rows were displayed with
  their outcomes. The harness was run once on the real rows with outcomes shuffled over all dogs.
  It was also checked that the table reproduces the two printed odds ratios and group sizes. No other
  outcome-by-condition number was computed.
- The number in the `sound` column identifies the order of the sequence (1 to 44), not a recording.

## Known limits before scoring

- One laboratory, one study, one contrast. The whole effect hangs on 20 dogs that heard ten
  food-guarding growls.
- The paper says groups were balanced for sex and age, not that dogs were assigned to them at
  random. It does not say whether the two studies ran in the same period.
- The three other sources need not share one odds ratio. If they differ, the primary p-value is too small.
- Every contrast was defined and tested by the authors first. This reanalysis adds no new dogs.
- First moves were coded from muted video, blind to condition, but the owner was in the room and
  could hear the sounds.
- "Agonistic", "distress" and "play" name recording situations, not feelings.

## Reproduce

Put supplementary files 1 and 4 in an empty directory outside the repository, then:

```sh
python -m unittest discover -s tests
python -m experiments.dog_call_reactions --simulate
python -m experiments.dog_call_reactions SUPPLEMENT_DIR
```

## Results

Scored once from a clean export of `ed29688`. [Aggregate output](2026-12-21-dog-call-reactions.json).
Everything above this heading is the frozen plan; only the status line has changed.

**Verdict under the frozen rule: supported within scope, for these recordings.** The call-type
effect on dogs' first moves was larger for dog calls than for the three other sources combined.

| First move toward the speaker | Agonistic | Distress and play |
| --- | --- | --- |
| Dog calls | 8 of 19 | 33 of 38 |
| Human, speech and chimpanzee calls | 44 of 59 | 79 of 115 |

| Quantity | Estimate | 95% interval | p |
| --- | --- | --- | --- |
| **Ratio of odds ratios (primary)** | 11.4 | 2.2 to 68 | 0.0019 |
| Difference in approach rate, dog calls | 45 points | 19 to 65 | – |
| Same difference, other calls | −6 points | −19 to 9 | – |
| Gap between those two | 51 points | 21 to 75 | – |

p is below 0.01, so it survives Holm correction across the five tests whatever the others show.

| Check | Ratio | 95% interval | p |
| --- | --- | --- | --- |
| 1. Positive against negative calls instead | 2.5 | 0.5 to 15 | 0.35 |
| 1. Primary p doubled for the choice of contrast | – | – | 0.0038 |
| 2. Weakest of 11 leave-one-condition-out runs (no dog distress) | 6.5 | 1.1 to 46 | 0.037 |
| 2. No move counted as no approach | 10.5 | 2.2 to 57 | 0.0018 |
| 3. Within sex and age half | 9.2 | 1.8 to 53 | 0.0048 |
| **4. One recording set per source** | 11.4 | 0.46 to 280 | **0.08** |

Check 4 is why the claim stops at these recordings. Every dog in a group heard the same calls, and
three comparison sources are too few to show that dog calls in general do this.

**Input check added after scoring.** Following the [maintainer's review of PR #1](https://github.com/lazarevtill/pets2human/pull/1),
the runner now also stops unless all 12 group sizes match the paper's Table 4; it already checked the files' SHA-256. The scoring code and the decision rule are unchanged, and a rerun gives the same output.

### Independent replay

A separate Claude agent rebuilt the test from the plan and saved its numbers before opening the
harness or the result. Every number matches. Logistic models agree (ratio 12.3; with Firth's
correction 11.0, p = 0.0007). It found one departure: the scored harness compared only the two study
totals with the paper, not all 12 group sizes as the plan promises. The checker compared those, and
they match; the harness now does too. Its [scripts](../../experiments/dog_call_reactions_check) are kept as they ran, with fixed
container paths. This is a replay of one published table, not a replication on new dogs.

### Corrections and post hoc challenges

- **A possible confound the plan missed.** The first 51 rows of the table are all dog-call trials,
  followed by the other sources, with only eight more dog-call rows near the end. If row order is
  test order, which the paper does not say, caller species and testing period are mixed.
- **A narrower "never tested".** The authors did fit source by motivation within the three other
  sources. What was not tested is dog calls against the rest.
- *Another contrast?* Testing all three call types jointly gives p = 0.0027.
- *Is one source responsible?* Without chimpanzee play the ratio is 9.6 (p = 0.005); without any
  chimpanzee calls p = 0.013. **Against human speech alone it is not shown**: 6.3 (0.89 to 50), p = 0.069.
- *Latency* points the same way, but comes from the same dogs and first moves, so it is not separate support.

## Conclusion

In this foreseeable reanalysis of one study, the difference between agonistic and other calls in
dogs' first moves was larger for dog calls than for the three other sources combined, for these
recordings. It does not show that this holds for dog calls in general or against each source, that
dogs ignore call type in other species, or that caller species is the cause. Noisiness and testing
period remain open.

**For the translator:** wording about a listening dog's reaction should be built from dog calls and
dog listeners, not borrowed from human or chimpanzee sounds. No such wording is ready.

## Handoffs and track record

- Track B01; parent: [recipient response](../../theories/current/recipient-response.md); plan commit
  `ed29688`; [PR #10](https://github.com/lazarevtill/pets2human/pull/10)
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles; a coordinating agent reviewed the plan and ran the score. Checker: a separate agent, given
  the plan before any result. No human has checked this yet.
- Budget and stop: one scoring run, seconds of CPU time, no changes afterwards.
- One next discriminating test: the same contrast on dogs that hear *different* growl, whine and play
  recordings, in existing permitted data, with noisiness measured. A ratio near 1 there would tie the
  published effect to these recordings.
