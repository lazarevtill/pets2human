# Run: which results scored since #108 survive counting all of the project's tests?

- Status: **plan frozen, two of the tests not scored yet, nothing adjusted**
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
