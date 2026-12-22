# Run: do people recognize growl context above chance when growls and dogs, not answers, are the unit?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dog growls, judged by human listeners. One published listening study, reanalyzed.
  No sounds are played or fetched. This is a check of how a published claim was counted, and a human
  baseline for any growl "translator". It is not evidence about what dogs mean.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first checker in sequence. An independent checker
  agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branch from `49cad9a`; Python 3.13, numpy 2.4.6,
  scipy 1.17.1; 2026-12-22. Command, once the harness exists:
  `python -m experiments.growl_listener_grouping XLSX DOCX --out research/runs/2026-12-22-ext-growl-listener-grouping.json`
- Dataset source, pinned version and permitted use: see [Source](#source). CC BY 4.0, analysis with credit.
- Creator, collection and annotation credits: Tamás Faragó, Nikolett Takács, Ádám Miklósi and Péter
  Pongrácz, [Dog growls express various contextual and affective content for human listeners](https://doi.org/10.1098/rsos.170134),
  Royal Society Open Science 4:170134, 2017. Growls recorded and listener answers collected by the
  authors. Changes: answers reduced to aggregate accuracies.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet "Context recognition" of supplement 3 and Tables S2 and S3 of supplement 2. Non-commercial
  research. Only aggregate numbers and original code are published. No per-listener rows, no listener
  ID, age or gender, and no audio. Per-growl accuracy would be published only as sample codes a1–c8,
  which identify no person.
- Documented basis: both figshare items state CC BY 4.0 (API read 2026-12-22, version 1 of each);
  the article states CC BY 4.0. New source ID S77 (S68–S69 are already claimed by parallel PRs; the
  maintainer may renumber at merge).
- Labels and meaning: *context* is the recording situation named by the authors: "a dog guarding food
  from a conspecific (food guarding), when threatened by a stranger (threatening) and when playing
  tug-of-war with the owner (play)". *Answer* is a listener's forced choice among those three names.
  Neither is the dog's intent or a meaning. A correct answer means the listener named the situation.

## Question

[Faragó and coauthors (2017)](https://doi.org/10.1098/rsos.170134) report that 40 listeners named the
recording situation of 63% of growls (chance 33%, "Binomial test: p < 0.001"): play 81%, food guarding
60%, threatening 50%. The binomial test treats each of the 240 answers as independent. But the 240
answers come from 24 growl recordings by 18 dogs, each recording heard by about 10 listeners, and each
listener gave 6 answers. This is the pseudoreplication problem of [Kroodsma (1990)](https://doi.org/10.1016/S0003-3472(05)80180-0)
(S32): a few easy recordings can carry the total.

**Does accuracy stay above chance when growls, caller dogs and listeners are resampled, overall and per
context? And are the two agonistic situations told apart beyond the dog?**

## Source

| File | figshare item | Bytes | MD5 (figshare) | SHA-256 |
| --- | --- | --- | --- | --- |
| [`rsos170134_si_003.xlsx`](https://ndownloader.figshare.com/files/8283593), raw data | [10.6084/m9.figshare.4924565.v1](https://doi.org/10.6084/m9.figshare.4924565.v1) | 35,350 | `e97848dffe3179ef84b25fb5ea77ae2d` | `71a10b5dd6d513f2b1db395139e18f336f4ac835f303ea39cc4d2107c2f63ccd` |
| [`rsos170134_si_002.docx`](https://ndownloader.figshare.com/files/8283605), supplementary tables | [10.6084/m9.figshare.4924577.v1](https://doi.org/10.6084/m9.figshare.4924577.v1) | 22,748 | `f6b0cc9e5d6475ddd3aaa0df8da2daef` | `3d371a0ca764d99c4a0a68c0087981c3c54a7bcf382ade652ec21a6e8dd73988` |

Both checksums were recomputed locally and match. Files stay outside Git. The harness checks the SHA-256
before reading.

## Data already inspected before this plan

- Supplement 2 (docx) in full: Table S1 (listener gender, age, dog experience, bite history), Table
  S2 (sample code, situation, dog number, dog sex, age, size and growl measures), Table S3 (the six
  growls and the repeat in each of 20 playback sets).
- Supplement 3 (xlsx): sheet names and header rows (proposal stage); then, for the design only, the
  distinct values of `ID`, `order`, `sample` and `context`, the *set* of codes in `answer` and
  `correct` (FG, PL, TS and 0, 1), and each listener's sequence of samples. No answer was read
  against its growl; no count of answers or of correct answers was made.
- Paper: methods and the printed results quoted above. The 63%, 81%, 60% and 50% are therefore known.
- The T-19 audit (PR #19) listed the record without opening the supplement.

**Design facts from that inspection.** 280 rows = 40 listeners x positions 1–7. Position 7 repeats
position 1 ("to measure the reliability of the responses"); the authors excluded it from the main
analysis. The 20 sequences match Table S3 exactly. Nineteen sets were heard by 2 listeners, one by 1
and one by 3, so a growl has 9 to 11 answers, not exactly 10. 24 growls, 8 per situation, from 18
dogs. Five dogs gave more than one growl: dog 1 (food guarding and threatening), dog 2 (food guarding
and play), dog 3 (all three), dog 5 and dog 6 (food guarding and threatening). Twelve dogs gave an
agonistic growl. In some sets one listener heard two growls of the same dog.

## Eligibility

Positions 1–6 of the "Context recognition" sheet: 240 answers, 40 listeners, 24 growls, 18 dogs.
Position 7 is used only for the repeat-consistency description. The harness stops if any of these
fails: the file digests; 280 rows; 40 listeners each with positions 1–7; position 7 equals position 1;
every sequence matches Table S3; the sample letter (a, b, c) matches the context code (FG, TS, PL)
and Table S2; `correct` equals (answer == context) on every row; 24 samples, 18 dogs, 8 per situation.
The sample-to-dog map is read from Table S2 of the docx, not typed by hand.

## Rival explanations

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| People name growl situations above chance for growls like these | grouped lower bound of overall accuracy > 1/3 | Primary |
| A few easy recordings or dogs carry the total | answer-level interval excludes 1/3, grouped one does not; leave-one-dog-out swings | Primary, check 3 |
| Listeners prefer one answer, so one situation looks well recognized | per-situation accuracy above 1/3, but that answer is given as often to the other situations | Check 1 |
| Food-guarding and threat growls differ only between dogs, not as situations | agonistic two-way accuracy not above 0.5 with dogs resampled | Secondary, check 4 |
| Listeners differ more than growls | listener-only interval wider than dog-only interval | Check 2 |
| The play growls differ in bout rhythm (Table S2: more, shorter growls) | play easiest | **Not tested.** No model is fitted. This does not change what the listeners could do, only why |
| Answers are unreliable | repeat agreement near chance | Description only |

## Metrics

Write acc(g) for the share of growl g's eligible answers that name its situation.

**Primary metric A, context-balanced per-growl accuracy.** A = mean over the three situations of the
mean acc(g) of that situation's growls. With 8 growls per situation this equals the plain mean of the
24 per-growl accuracies. Any answering rule that ignores the growl scores exactly 1/3 on A, in the
data and in every resample. So the baseline "a listener who always gives the most common answer"
scores 1/3, and so does a listener who answers at random in any proportions.

*Changed from the outline before scoring:* the outline said "overall per-growl accuracy". In a
resample the mix of situations changes, and then a plain mean no longer has chance 1/3. The balanced
mean fixes that and is identical on the original data.

**Per-situation accuracy A_c** = mean acc(g) over the growls of situation c (three numbers).

**Secondary metric B, agonistic two-way accuracy.** Keep answers to food-guarding and threat growls
that chose food guarding or threatening (play answers dropped). For each such growl, acc2(g) = share of
those answers that are correct. B = mean over the two situations of the mean acc2(g). Chance is exactly
0.5 for any rule that ignores the growl.

*Changed from the outline before scoring:* the outline said "share correct per caller dog against 0.5".
A plain mean over dogs has chance 0.5 only if listeners pick both answers equally often, because 8 of
the 12 dogs gave only one of the two situations. The balanced B keeps chance at 0.5. The dog enters
through the resampling and the leave-one-dog-out check. The per-dog mean from the outline is reported
as a description.

## Uncertainty: the two-stage bootstrap

5,000 draws, seed 20261222, `numpy.random.default_rng`. In each draw:

1. resample dogs with replacement (all 18 for A and A_c; the 12 agonistic dogs for B); a drawn dog
   brings all its growls of the metric, and a dog drawn twice counts twice;
2. independently resample the 40 listeners with replacement; a listener drawn twice counts twice;
3. compute acc(g) for each drawn growl from the drawn listeners who answered it, then the metric with
   the drawn dog weights. Growls with no drawn answer drop out of that draw. A draw with no growl of a
   needed situation is discarded and counted.

The 95% interval is the 2.5% and 97.5% percentile. Point estimates come from the original data. This
crossed resampling of rows and columns ([Owen 2007](https://doi.org/10.1214/07-AOAS122)) tends to be
slightly wide, which favors the falsifier. Synthetic calibration below checks it on this design.

## Decision rules, fixed now

- **Primary.** Lower 95% bound of A > 1/3: *supported* — growl situation is named above chance with
  growls, dogs and listeners as units. Lower bound ≤ 1/3: *falsifier met* — the published above-chance
  claim rests on counting answers as independent.
- **Per situation.** For each c, lower bound of A_c > 1/3 counts as above chance only if check 1 also
  holds for c. Uncorrected 95% intervals; three statements, no family correction, said so in results.
- **Secondary.** Lower bound of B > 0.5: the two agonistic situations are told apart beyond the dog.
  Lower bound ≤ 0.5: *falsifier met* — they are not separated beyond the dog.
- **Calibration guard.** If, in any synthetic null world below, the grouped interval puts its lower
  bound above chance in more than 5% of datasets, every positive verdict is downgraded to
  *inconclusive*.

## Checks, reported whatever they show (none can turn a verdict positive)

1. *Answer preference.* For each c: D_c = A_c − (mean over the other two situations of the mean share
   of their growls answered c). Chance 0 for any rule that ignores the growl. Same bootstrap.
2. *Where the width comes from.* Intervals for A with dogs only resampled (listeners fixed) and with
   listeners only resampled (dogs fixed), next to the answer-level Wilson interval and the exact
   binomial test against 1/3 on the 240 pooled answers, as the paper did.
3. *Leave one dog out.* A without each of the 18 dogs, B without each of the 12: minimum, maximum and
   how many drops cross chance.
4. *Same dog, two situations.* Dogs 1, 3, 5 and 6 gave both a food-guarding and a threat growl. For
   each: share answered "food guarding" (among the two agonistic answers) for its food-guarding growl
   minus the same share for its threat growl. Four numbers and how many are positive. No test.
5. *The outline's per-dog mean.* Mean over the 12 agonistic dogs of each dog's share correct among its
   two-way answers, same bootstrap, description only.
6. *Repeat consistency.* Share of the 40 listeners whose position-7 answer equals their position-1
   answer, against Σ p_c², the agreement expected from the overall answer shares.
7. *Reproduction.* Pooled accuracy and per-situation pooled accuracy, compared with the printed 63%,
   81%, 60% and 50%. A mismatch above 1 point is reported, not corrected.

## Synthetic calibration (separate from the listener evidence)

Run before the real scoring, on the real design (the same 240 listener–growl slots and dog map) with
synthetic answers. 400 datasets per world, 1,000 bootstrap draws each, seed 20261222.

| World | How answers are made | What is reported |
| --- | --- | --- |
| N1 | every answer uniformly random | rate of grouped lower bound > 1/3; rate of pooled binomial p < 0.05 above 1/3 |
| N2 | each growl gets its own answer probabilities, Dirichlet(1, 1, 1), unrelated to its situation | same |
| N3 | as N2 but the probabilities belong to the dog, shared by its growls, and each listener has a Dirichlet(5, 5, 5) preference multiplied in | same |
| A1 | per growl, P(correct) = logistic(μ + u), u ~ Normal(0, 1), μ set so the mean is about 0.6; wrong answers split evenly | rate of grouped lower bound > 1/3 (power) |

## Forecast (not a decision rule)

The overall accuracy survives grouping. Play survives. Threatening does not clear 1/3 with grouping.
The agonistic pair B does not clear 0.5.

## Seed, budget and stop condition

Seed 20261222 for everything. Budget: under 10 minutes of CPU. The real data are scored once, after
the synthetic calibration is recorded. Any later change is labeled exploratory. If a design check fails,
stop and report the failure without scoring.

## Results

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: [NEW], no parent; this commit
  freezes the plan. Related: T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19)) listed the
  record; B01 ([PR #10](https://github.com/lazarevtill/pets2human/pull/10)) applied the Kroodsma point to
  dogs as listeners. No open PR tests human judgments of dog calls; [#52](https://github.com/lazarevtill/pets2human/pull/52)
  and [#55](https://github.com/lazarevtill/pets2human/pull/55) use growl acoustics from another study.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5) as
  owner, steward and analyst, and first self-check. An independent checker agent reviews afterwards.
- Output from each role and unresolved responsibility: steward — digests, terms, design map (above).
- Independent replay or self-check: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
