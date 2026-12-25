# Run: which results scored since #108 survive counting all of the project's tests?

**Short answer: 10 of 11 new "supported" results are kept, one is not.** "Kept" means that a result retains adjusted significance at 0.05 under the assumptions of the procedure. It excludes neither chance nor the rival explanations. Counting 89 tests together, all but [#135](https://github.com/lazarevtill/pets2human/pull/135) (0.10) have a Benjamini–Hochberg value of 0.05 or less. Six of the ten also pass the two stricter corrections: #105, #118, #125 for purrs, #126, #129 and #131. The other four, #122, #128, #133 and #134, pass only the first.
Each result keeps the rival explanations its record names. The 89 tests are the inventory as frozen; [#130](https://github.com/lazarevtill/pets2human/pull/130) went on hold afterwards, and [without it](#current-scope-24-december-2026) the same ten are kept.

For [#131](https://github.com/lazarevtill/pets2human/pull/131), eligible recordings of the same dog agreed more often on bark versus whine than recordings of different dogs. The adjustment cannot separate the dog from the kennel, neighbours or coder. Adjusted significance does not establish an individual habit, identify a dog or translate a call. The original plan and inventory labels retain their wording. For #131, “habit” names the test of adjusted agreement against zero.

- Status: **contradicted: not every new "supported" result is kept.** Plan `a85509d`, amended and with both tables at `4187f97`, computed once at `4187f97`; table corrected after an independent check, same verdict ([corrections](#corrections-after-the-check))
- Species and scope: the project's own published run records on dogs and cats. No recording, table or animal is measured
- Track: T-108 continued ([#108](https://github.com/lazarevtill/pets2human/pull/108)). Owner @lazarevtill; one agent wrote the plan and the table; a second agent checks the table against the records and rebuilds the result
- Input: run records and log rows of the pull requests listed below; the p-values T-108 took from 66 earlier tests, copied from its published result file
- External inputs: none

## Question

T-108 asked whether the project's findings survive counting all of its tests. Since then about two dozen more tests were scored, by two parallel runs. With so many tests, some pass a 95% rule by luck. **Which of the new "supported" results are kept when all tests are counted together?**

**Hypothesis:** every new result called "supported" by its own frozen rule keeps an adjusted p of 0.05 or less.
**Falsifier:** at least one does not.

## What was known when this was written

All results named below except two: **#134 and #135 have frozen plans and are not scored.** So this is a look back for most tests. Results near the line are known to be #126 (one cat carries it), #133 (p = 0.007) and #128 (p = 0.010). No adjusted value was computed.

## Which tests count

T-108's rules, unchanged: a planned primary comparison was scored, on data from real animals or on people's judgements of them; it could have come out against its hypothesis; it asked a new question or used new data. Rebuilds, blocked or unscored plans and checks of files are left out.

| | Pull requests |
| --- | --- |
| **Counted** | #60, #105, #106, #107, #115, #117, #118, #119, #120, #121, #122, #124, #125 (purrs and meows, two co-equal tests), #126, #127, #128, #129, #130, #131, #132, #133, #134, #135 |
| **Held** for source review; only in a second calculation | #112, #114, #123 |
| **Left out:** a file check; no scored primary; a restated test | #111; #104, #110, #113, #116; #109 |
| **Earlier tests** | T-108's 62, and the finished drafts #33, #52, #54 and #74 that it lists |

If #134 or #135 is not scored when the rest is ready, it is left out and named.

## The number taken from each test

As in T-108: the p-value the record reports for the comparison that its frozen rule required; one-sided values doubled; the largest, if several had to pass; without a p-value, one from the 95% interval; 1 if the result lies on the wrong side of its bar.

- **#129** tested ten behaviours at once and required one. Its p is the smallest of the ten **already adjusted** values.
- **#131** counts as "the dog matters", against no habit.

## Decision rule

Benjamini–Hochberg at 5% over old and new tests together. A new "supported" result is **kept** if its adjusted p is 0.05 or less.

A result that is not kept is not shown to be false. A result that is kept can still be explained by the rivals its record names; the adjustment knows nothing about them.

## Secondary, which cannot change the verdict

1. Holm's stricter correction.
2. The new tests alone.
3. p-values from intervals first, reported ones second.
4. With the held tests.
5. Whether an earlier "supported" result is lost because the family grew.
6. **What the open questions need:** for each inconclusive test whose plan names a difference worth finding, the number of units (dogs, cats, studies) for 80% power at that difference, from the spread its own interval shows. The size that was observed is not used.

## Known limits

- The tests are not independent: several use the same animals (#117, #118 and #121; #133 and #134; #129 and #131).
- Only the primary comparison of each test counts. Secondary results that are quoted elsewhere are not covered.
- Both parallel runs were written by the same kind of agent, with the same habits.

## Amendment before adjusting (2026-12-24, after the maintainer's comment on `a85509d`)

No adjusted value had been computed. #134 and #135 were scored after the plan was frozen and are counted.

- **#132 moves to the held group.** Its first score used one article whose licence version its plan did not allow. The corrected number (17 studies) is used in the second calculation only. **23 new comparisons** remain in the main count.
- **Exact records.** The table names the head commit of each pull request from which the numbers were taken. A later change of a record does not change this audit.
- **No test is counted twice.** T-108's 62 tests come from `main` at `781ac5b`, that is from pull requests up to #103; its four drafts are #33, #52, #54 and #74. None of these numbers is in the new list, and the code stops if one is. Two pull requests on the same animals but with different questions stay two tests.
- **Dependent tests.** Benjamini–Hochberg is not guaranteed if tests depend on each other in any way. **Added:** the Benjamini–Yekutieli value, which is, next to Holm's. A result that passes only the first is reported as such.
- **Rough numbers.** A p-value from an interval assumes a symmetric, normal spread. Several intervals are not like that. The output lists which tests this concerns. The numbers of animals for 80% power are rough in the same way and are orders of magnitude, not plans.
- **Checks of the table.** The code stops at impossible p-values, intervals without width, unknown verdicts, repeated rows and units or differences that are not above zero.

## Command

Standard library only.

```sh
python -m unittest tests.test_findings_multiplicity_update
R=research/runs/2026-12-24-findings-multiplicity-update
python -m experiments.findings_multiplicity_update $R-new.csv $R-old.csv
```

---

## Results

Computed at `4187f97`, exit 0; corrected as listed below. [Output, first and corrected](2026-12-24-findings-multiplicity-update.json), [new tests](2026-12-24-findings-multiplicity-update-new.csv), [earlier tests](2026-12-24-findings-multiplicity-update-old.csv). 23 new comparisons (11 supported, 9 inconclusive, 3 contradicted) and 66 earlier ones.

| | New result called "supported" | p | Adjusted p (Benjamini–Hochberg) | Passes both stricter corrections | Main weakness |
| --- | --- | ---: | ---: | --- | --- |
| #105 | Play-sound types match across dogs in long sounds | < 0.0001 | < 0.0001 | yes | small effect: 0.56 against 0.50 |
| #131 | Bark or whine labels agreed more often in eligible same-dog recordings than across dogs | < 0.0001 | < 0.0001 | yes | shared kennel, neighbours or coder |
| #125 | Purrs noted in episodes with more recorded contact | 0.0001 | 0.0007 | yes | hearing a purr in a near cat |
| #129 | Less tail wagging in whining than in barking minutes | 0.0004 | 0.0021 | yes | one difference in general activity |
| #118 | A dog's pant profile carries over to a second microphone | 0.0002 | 0.0011 | yes | one recording date carries it |
| #126 | Purrs share 5-second samples with contact, six cats | 0.0005 | 0.0021 | yes | one cat carries it; without that cat 0.10 |
| #134 | Kittens' later calls in a recording tend to be longer | 0.0098 | 0.025 | no | settling in at the start |
| #128 | More pulls on vocal than on quiet walks | 0.010 | 0.025 | no | something met on the walk prompts both |
| #122 | Howling goes with spitz more than with hound ancestry | 0.012 | 0.029 | no | fails its own check on breed names given by owners |
| #133 | A kitten's voice carries over three weeks | 0.015 | 0.035 | no | weakest of the kept: body size; falls without one litter |
| #135 | Whines in episodes with more door sniffing | 0.046 | **0.10** | no | dogs differ in how much being alone changes them |

- **#135 is not kept** in any variant. It is not shown to be false.
- **No earlier result is newly lost.** #37 and #40 were already above 0.05 in T-108.
- With the new tests alone, with p-values from intervals, and with the held tests the same ten are kept. From intervals, #118 misses Holm's correction by a little.
- The p-values of #105, #117, #122, #127 and #131 come from intervals and are rough.

**What the open questions need.** Units for 80% power at the difference that the test's own rule names. Orders of magnitude, not plans:

| Test | Question | Difference | Now | Needed, roughly |
| --- | --- | ---: | ---: | ---: |
| #60 | do whine measures help to flag separation problems | 0.05 | 84 dogs | 701 |
| #106 | do cats answer some calls more than others | 0.15 | 13 homes | 40 |
| #115 | does howling rise with ancient ancestry | 0.05 | 1,037 dogs | 3,206 |
| #119 | does growl length sway listeners | 0.40 | 23 dogs | 65 |
| #121 | do pants identify a dog beyond loudness | 0.11 | 9 dogs | 24 |
| #124 | do cats call more while exploring | 0.10 | 22 cats | 56 |

The other inconclusive tests (#125 for meows, #127, #130) name no difference worth finding, so no number is given.

### Independent check

A second agent wrote its own table from the run records before opening this one, and its own code. Same values for all 11 supported tests and the same verdict; the older list equals T-108's; no pull request is in both. It was not fully blind: its brief named the ten of eleven. Its further looks:

- **The ten stay kept** with every one-sided p doubled or not, without #60, without the four drafts, and with tests on the same animals merged by their smallest p.
- **#133 is the weakest of them.** It is lost with 38 more tests without an effect, without its largest litter, or with a t-test over 11 litters.
- With the largest p of tests on the same animals, the group of #118, #117 and #121 would not pass.

### Corrections after the check

None changes a verdict. The first output is kept.

- #134 and #135 now point to the commits that hold their results.
- #130 lies on the wrong side of its bar, so its p is 1 by T-108's rule, not 0.77.
- #121 had its interval as a second requirement, unlike the other tests with the same rule. It is one requirement now.
- Units are what the intervals resample: dates for #105 and #117, homes for #106, litters for #133.
- **Two sizes are withdrawn:** 0.05 for #130 and for the meows of #125. Their plans named them as detectable or not, not as worth finding.
- Reasons for leaving tests out: #104, #109 and #110 were scored, unlike the plan says, but not as planned or not with cleared rights. #84 was missing from the list; its estimates are withdrawn. With #104, #109 and #110 added, the checker finds the same verdict.

### Current scope, 24 December 2026

The 89 tests above are the **historical inventory**, frozen at `4187f97` and corrected once. It is not changed any more.

After it was computed, #130 went on hold, because the permission for its supplement is open. **With #130 in the held group, 88 tests remain. The same ten results are kept, #135 is not (0.10), and the same six pass both stricter corrections.** #130 was inconclusive, so it was never among the eleven. [Table of the current scope](2026-12-24-findings-multiplicity-update-new-current-scope.csv).

### Did the plans promise more than the tests could find?

In a retrospective check on 24 December 2026, eight scored plans among #124 through #140 gave a size they expected to detect. The two largest shortfalls against explicit forecasts were for #124 and #138. Their published intervals imply standard errors about 1.5 times the planning estimates of 0.037 and 0.062. Variation between animals can be missed when planning from shifts or shuffles alone.

| Plan | Size above or below the null | Plan's expectation | Estimated SE | Approximate chance of detection |
| --- | --- | --- | ---: | ---: |
| #124 | 0.10 | about 8 in 10 | 0.0566 | 42% |
| #125 | 0.05 of the episode | usually | purrs 0.0125, meows 0.0163 | 96%, 79% |
| #128 | 0.13 | usually | 0.0446 | 83% |
| [#129](https://github.com/lazarevtill/pets2human/pull/129) | 0.06 to 0.17 across ten behaviours | usually | 0.0212 to 0.0488 | pawing 43%, facing away 66%, other eight 73% to 92% |
| #130 (held) | 0.10 to 0.15 | could be found | 0.0311 | 89% to over 99% |
| #133 | 0.15 (65% against 50%) | usually | 0.0503 | 91% |
| #135 | 0.08 | usually | 0.0263 | 86% |
| [#138](https://github.com/lazarevtill/pets2human/pull/138) | 0.21 | about 9 in 10 | 0.0957 | 59% |
| #138 | 0.105 | about 4 in 10 | 0.0957 | 20% |

**How to check the estimates.** Divide each individual 95% interval width by 3.92, then divide the assumed size by that SE to get r. For a two-sided 5% normal comparison use Φ(r − z) + Φ(−r − z), where Φ is the standard normal cumulative distribution and z = 1.960. For #125 use the first Holm cutoff (z = 2.241) for both calls. For #133 use the one-sided Φ(r − 1.645). Inputs come from the current-scope table above, including the previously recorded summary for #130. Its permission question remains open.

Two checks use separate run records. For #129 only the range was frozen. Its sensitivity note reconstructs individual sizes after scoring from 3.649 times each shuffled SD rounded to 0.01 and uses z = 2.807 for ten tests. For #138 the interval is −0.2949 to 0.0801 across 17 dogs. The normal calculation here gives 59% and 20% where its own record gives rough estimates of 5 and 1 in 10. This later study is outside both inventories.

These estimates hold the observed width fixed and simplify the original resampling, multiple testing and verdict rules. They cannot establish actual power or a smallest worthwhile difference. Neither inventory nor any verdict changes.

- #126, #127, #131, #132 and #139 gave no detection size. #134 warned that litters would add variation to its shuffled spread of 0.013. Its interval implies an SE of 0.051.
- #137 gave targets but remains unscored. #140 forecast an interval half-width of 0.27 from between-dog variation in T-131 and observed about 0.21.
- For new plans, check the spread between independent animals or litters in comparable work and allow for uncertainty in that estimate.

### What the kept results say together

Six suggestions for study design. Each rests on few studies, most on one place, and none says what a call means.

1. **Compare recordings within dogs and report the time gaps.** In the Florida shelter (#131), the exploratory estimate at gaps of at least 28 days was 0.01 in 35 dogs (interval −0.27 to 0.30). Persistence remains uncertain. The study establishes no time cutoff. Other studies compared recorded behaviour within dogs and within cats (#125, #128, #129).
2. **Keep kinds of call apart.** The same dog wags its tail less in whining than in barking minutes (#129).
3. **Note the place in the series.** A kitten's later calls in a recording tend to be longer (#134; seen at six weeks, not at three, which is exploratory).
4. **Do not trust a voice match from one recording.** Three weeks later it is much weaker (#133).
5. **Record what the animal meets and does.** Pulls, contact and activity go with calls (#125, #126, #128), and each of these could be prompted by something else at the same time.
6. **Say how well people agree on the labels.** For calls this is often missing or moderate ([#132](https://github.com/lazarevtill/pets2human/pull/132), inconclusive).

### Limits

- **"Kept" means only that a result retains adjusted significance at 0.05 under the assumptions of the procedure.** Neither a p-value nor an adjusted one excludes chance, and neither says anything about the main weaknesses in the table. They stay open for every kept result, the six that pass all corrections included.
- The correction covers primary comparisons only. Exploratory looks, hundreds of them, are not in it.
- Most of the ten have not been repeated on other animals. That is the next step for each of them, before any more tests on the same tables.

### Not checked

The raw data of the tests, and T-108's numbers against their records.

### Roles and sources

- Owner @lazarevtill. One agent wrote the plan, the table, the code and the text. A second agent did the independent check.
- External inputs: none.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
