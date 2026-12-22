# Run: do people recognize growl context above chance when growls and dogs, not answers, are the unit?

- Status: **supported within scope** for the overall claim; food guarding and play above chance,
  threat not; the two agonistic situations are **not shown apart** once dogs and listeners are
  resampled (falsifier met, borderline). Plan frozen in `cb422d4`, calibration committed in
  `7f69179`, real answers scored once. Reanalysis of one study, not a new sample. An independent
  check of `4c8c786` reproduced every number; its fixes are listed under
  [Changes after independent check](#changes-after-independent-check-2026-12-22).
- Species and scope: dog growls, judged by human listeners. One published listening study, reanalyzed.
  No sounds are played or fetched. This is a check of how a published claim was counted, and a human
  baseline for any growl "translator". It is not evidence about what dogs mean.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first checker in sequence. An independent checker
  agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branch from `49cad9a`; Python 3.13, numpy 2.4.6,
  scipy 1.17.1; 2026-12-22. Commands are under [Reproduction](#reproduction).
- Dataset source, pinned version and permitted use: see [Source](#source). CC BY 4.0, analysis with credit.
- Creator, collection and annotation credits: Tamás Faragó, N. Takács, Ádám Miklósi and Péter
  Pongrácz, [Dog growls express various contextual and affective content for human listeners](https://doi.org/10.1098/rsos.170134),
  Royal Society Open Science 4:170134, 2017. Growls recorded and listener answers collected by the
  authors. Changes: answers reduced to aggregate accuracies.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet "Context recognition" of supplement 3 and Tables S2 and S3 of supplement 2. Non-commercial
  research. Only aggregate numbers and original code are published. No per-listener rows, no listener
  ID, age or gender, and no audio. Per-growl accuracy would be published only as sample codes a1–c8,
  which identify no person.
- Documented basis: both figshare items state CC BY 4.0 (API read 2026-12-22, version 1 of each);
  the article states CC BY 4.0. New source ID S166 (the plan said S77; renumbered after the
  independent check because PR #64 also claims S77. See
  [Changes after independent check](#changes-after-independent-check-2026-12-22)).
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

## Synthetic calibration (2026-12-22, committed in `7f69179` before scoring)

Synthetic answers on the real design. Not evidence about listeners or dogs.

| World | Grouped lower bound > 1/3 | Pooled binomial p < 0.05, above 1/3 | Mean pooled accuracy |
| --- | --- | --- | --- |
| N1, all answers random | 0.25% | 1.75% | 0.330 |
| N2, each growl has its own pull, unrelated to situation | 0.75% | **13.75%** | 0.332 |
| N3, each dog has its own pull, listeners have preferences | 0.75% | **9.5%** | 0.333 |
| A1, true mean accuracy about 0.60 | 99.5% (power) | 100% | 0.600 |

The guard passed. The grouped interval is conservative here (nominal 2.5% per side). The paper's
pooled binomial test calls chance-level growls "recognized" 9.5% to 13.75% of the time when growls or
dogs differ in how they sound.

## Results (2026-12-22, scored once)

**Design checks.** All passed: digests, 280 rows, 40 listeners x 7 positions, repeat = first growl,
every sequence in Table S3, codes against Table S2, `correct` column. 240 eligible answers, 24 growls,
18 dogs (12 with an agonistic growl), 9 to 11 answers per growl.

**Reproduction of the paper.** Pooled accuracy 152 of 240 = 63.3% (printed 63%). Per situation: food
guarding 58.75% (printed 60%; 47 of 80, so one answer apart — a 1.25-point mismatch, reported and not
corrected), threatening 50.0% (printed 50%), play 81.25% (printed 81%). Exact binomial against 1/3,
as in the paper: p = 3.7 x 10⁻²¹; Wilson 95% interval 0.571 to 0.692.

**Primary.** A = **0.635**, two-stage 95% interval **0.517 to 0.748** (5,000 draws; 1 draw discarded
because it held no growl of one situation). Lower bound above 1/3: **supported**. People named the
recording situation of these growls above chance with growls, dogs and listeners as units.

**Per situation** (uncorrected 95% intervals; check 1 = answer-preference control):

| Situation | Growls (dogs) | A_c | 95% interval | D_c, check 1 | 95% interval | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Food guarding | 8 (8) | 0.588 | 0.394 to 0.772 | 0.345 | 0.108 to 0.572 | above chance |
| Threatening | 8 (8) | 0.503 | **0.275** to 0.730 | 0.317 | 0.058 to 0.571 | **not above chance** |
| Play | 8 (8) | 0.813 | 0.639 to 0.957 | 0.694 | 0.481 to 0.877 | above chance |

Threat growls drew the threat answer more often than other growls did (D above 0), but listeners gave
that answer least often (29% of answers, against 36% food guarding and 35% play), so threat accuracy
itself is not shown above 1/3.

**Secondary.** B = **0.620**, two-stage 95% interval **0.466 to 0.767** (food guarding 0.70, threat
0.54). Lower bound at or below 0.5: **falsifier met**. With dogs and listeners resampled, the data do
not show food-guarding and threat growls told apart beyond the dog. They do not show the opposite
either: the interval reaches 0.77. See the exploratory check below: this verdict is borderline.

**Checks**

| Check | Result |
| --- | --- |
| 2. Where the width comes from (A) | two-stage 0.517–0.748 (width 0.230); dogs only 0.565–0.699 (0.134); listeners only 0.561–0.709 (0.148); answers as independent, Wilson 0.571–0.692 (0.121), computed here (the paper printed only a binomial p). The grouped interval is 1.9 times the pooled one. The grouped interval is conservative (calibration above), so 1.9 is an upper bound on how much too narrow the pooled interval is |
| 3. Leave one dog out | A 0.618 to 0.653 over 18 drops; B 0.597 to 0.649 over 12 drops; no drop crosses chance. No single dog carries either point estimate |
| 4. Same dog, two situations | share answered "food guarding", its food-guarding growl minus its threat growl: dog 1 +0.06, dog 3 +0.57, dog 5 0.00, dog 6 +0.26. Three of four positive, one zero. Four dogs; no test |
| 5. Outline's per-dog mean | 0.629, 0.469 to 0.781 (two-stage); description only |
| 6. Repeat consistency | 24 of 40 listeners (0.60) gave the same answer to the repeated growl; 0.34 expected from answer shares |
| 7. Reproduction | see above; food guarding differs from the print by one answer |

**Correction to the plan text (no rule changed).** The plan says any growl-blind rule scores exactly
1/3 on A. That is exact only when every listener uses the same rule, such as the planned baseline of
always giving the most common answer. When the rule differs between listeners, 1/3 holds on average;
the synthetic world N3 covers that case. Found by the unit test before scoring. The same holds for
B (exactly 0.5) and D_c (exactly 0): exact for one shared rule, on average otherwise (added after the
independent check).

### Exploratory, decided after seeing the results

- *B with one factor resampled.* The outline proposed a dog-only bootstrap for B; the frozen plan
  resampled dogs and listeners. Dogs only: **0.529 to 0.715**. Listeners only: 0.521 to 0.719. Each
  alone keeps the lower bound above 0.5; only both together reach 0.466. So no single factor
  causes the miss: it appears only when dogs and listeners are resampled together. The
  frozen verdict stands. The calibration shows the grouped interval is conservative, so this is a
  borderline miss, not evidence of no separation. B itself was not calibrated.
- *Pooled confusion* (rows: recording situation; columns: answer). Most errors are agonistic
  swaps: 54 of 88 wrong answers.

| Situation \ answer | Food guarding | Threatening | Play |
| --- | --- | --- | --- |
| Food guarding | 47 | 23 | 10 |
| Threatening | 31 | 40 | 9 |
| Play | 8 | 7 | 65 |

## Conclusion

The paper's overall claim survives proper counting: 40 people named the recording situation of 24
growls from 18 dogs above chance (0.635, 0.517 to 0.748). Play growls carry most of it. Food guarding
also clears chance; threat does not. Telling the two agonistic situations apart is borderline: it
holds with dogs or listeners resampled alone, not with both. The forecast in the plan matched on every
point. This is human naming of recording situations, not dog intent or meaning.

**Evidence strength.** Moderate for the overall claim: the grouped interval is calibrated on this
design and conservative, and no single dog carries it, but it is one study's 24 recordings
reanalyzed. Weak for the agonistic pair: the verdict sits at the boundary and depends on resampling
dogs and listeners together.

**Limits**

- Same data as the paper; not a replication. One lab, 18 dogs, 40 young adult listeners
  (age 26 ± 7), one listening session each.
- Play growls differ in bout rhythm (Table S2: more, shorter growls). Listeners may name rhythm, not
  situation. No acoustic model was fitted.
- Each situation was recorded in one setting (food from a conspecific; a threatening stranger;
  tug-of-war with the owner). Background sounds of those settings could cue listeners. Audio was not
  checked.
- Listeners could ask to hear a growl again, and each rated six other growls first.
- Per-situation statements are uncorrected; B was not calibrated; the dog numbers in Table S2 are
  taken as stable identities.
- The listener table (Table S1) was not used; gender and dog ownership effects reported by the paper
  were not rechecked.

**One next discriminating test.** On recordings where every dog gives both a food-guarding and a
threat growl, does the two-way accuracy B stay above 0.5 within dogs, with dogs and new listeners
resampled? Here only four dogs gave both (three positive, one zero). That design separates situation
from caller; it needs new recordings or a dataset with that structure.

## Changes after independent check (2026-12-22)

An [independent check](https://github.com/lazarevtill/pets2human/pull/66#issuecomment-7937719488)
of `4c8c786` reran all four commands and got a byte-identical JSON. Its own replay (other readers,
its own bootstrap, another seed) matched every count and point estimate, and every interval within
Monte Carlo error. It found no problem with the order of plan, calibration and scoring. It asked for
four fixes. None changes a number or a verdict. The plan sections above are unchanged, except the
source ID label.

1. **Source ID collision.** PR #64 claimed S77 for another source two minutes before this plan. On
   2026-12-22, S68, S69, S70, S75, S77, S79, S84, S88, S93 to S97, S120 and S121 were claimed by open
   branches. The Faragó supplements are now **S166** (was S77) and Owen (2007) is **S167** (was S78), numbered after this
   PR so that parallel PRs are unlikely to pick them. Neither was used on `main` or on any open
   branch. The maintainer assigns the final numbers at merge.
2. **Width ratio wording.** The discovery row said the paper's pooled test is "1.9 times too narrow".
   The grouped interval is conservative (0.25% to 0.75% false positives against a nominal 2.5%), so
   1.9 is only an upper bound. The row, the log row and check 2 now say "the grouped interval is 1.9
   times the pooled one", with that bound. The Wilson interval was computed here; the paper printed
   only a binomial p. The PR text no longer calls it the paper's interval.
3. **Which factor the agonistic miss depends on.** The exploratory note said the result holds "for
   these 40 listeners across these dogs, but not clearly for listeners in general", and the evidence
   strength said it "depends on resampling listeners". Both pointed at one factor. Listeners alone
   keep B above 0.5 (0.521 to 0.719), as do dogs alone. The miss appears only when both are resampled
   together. Both sentences now say so.
4. **Plan and code.** `verdicts()` did not read the calibration guard, although the plan says a
   failed guard downgrades positive verdicts. It now does, and records `calibration_guard_passed` in
   the JSON. Scoring also stops unless the calibration is already in the output file. A new unit test
   checks that a failed guard turns positive verdicts into "inconclusive" and leaves negative ones.
   The guard passed, so no verdict changes. The "exact only for one shared rule" correction now
   names B and D_c as well as A.

**Rerun.** The calibration, the scoring and the exploratory step were run again from an empty output
file with the fixed harness. The only change in the JSON is the new `calibration_guard_passed: true`
field. Scoring the real answers again gives the same numbers because the code is deterministic; no
decision used the rerun. The unit test (6 cases) and the full suite pass.

## Reproduction

From the repository root, with the two supplement files in a folder `DATA` (digests above; the
harness checks them):

```sh
python -m unittest tests.test_growl_listener_grouping
python -m experiments.growl_listener_grouping DATA/rsos170134_si_003.xlsx DATA/rsos170134_si_002.docx --out OUT.json --simulate
python -m experiments.growl_listener_grouping DATA/rsos170134_si_003.xlsx DATA/rsos170134_si_002.docx --out OUT.json
python -m experiments.growl_listener_grouping DATA/rsos170134_si_003.xlsx DATA/rsos170134_si_002.docx --out OUT.json --exploratory
```

Runtime about 40 s for the calibration and a few seconds for the rest (numpy 2.4.6, scipy 1.17.1;
[requirements](../../experiments/growl_listener_grouping_requirements.txt)). Output:
[aggregates JSON](2026-12-22-ext-growl-listener-grouping.json). It holds counts per sample code
(a1–c8) and the authors' dog numbers, no listener rows, IDs, ages or genders.

**Self-check (same agent).** A separate plain-Python recount of the 240 answers, outside the harness
and not committed, gave the same 152 correct, A = 0.6346, per-situation accuracies and B = 0.6204.
The bootstrap intervals were not recomputed independently by this agent.

**Independent check.** A separate checker replayed the bootstrap intervals with its own code and
seed. They agree within Monte Carlo error (for example A 0.518 to 0.746 against 0.517 to 0.748, B
0.460 to 0.766 against 0.466 to 0.767). See the
[check comment](https://github.com/lazarevtill/pets2human/pull/66#issuecomment-7937719488).

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-66 (opened as [NEW]), no
  parent; plan `cb422d4`, calibration `7f69179`; [PR #66](https://github.com/lazarevtill/pets2human/pull/66). Related: T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19)) listed the
  record; B01 ([PR #10](https://github.com/lazarevtill/pets2human/pull/10)) applied the Kroodsma point to
  dogs as listeners. No open PR tests human judgments of dog calls; [#52](https://github.com/lazarevtill/pets2human/pull/52)
  and [#55](https://github.com/lazarevtill/pets2human/pull/55) use growl acoustics from another study.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5) as
  owner, steward and analyst, and first self-check. A separate checker agent checked `4c8c786`; the
  same agent then made the fixes listed above.
- Output from each role and unresolved responsibility: steward — digests, terms, design map (above);
  analyst — harness, test, calibration, one scoring run, labeled exploratory checks; self-check — the
  recount above; checker — full rerun and own replay of counts, point estimates and intervals.
  Open: calibration of B, and any acoustic or background control.
- Independent replay or self-check: self-check by the same agent, then an independent replay that
  matched ([check comment](https://github.com/lazarevtill/pets2human/pull/66#issuecomment-7937719488)).
  No fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md) (S166, S167), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md): qualifies a
  published finding; no new discovery.
