# Run: do the project's findings survive counting all of its tests?

- Status: proposed, plan frozen before the statistics were collected
- Species and scope: cats and dogs; the project's own published run records. No recording, table or animal is measured.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable; Claude Code (Opus 5.6) wrote the plan
- Input: `LOG.md`, `discoveries/README.md` and `research/runs/` at `781ac5b` (main, 2026-12-23)
- External inputs: none

## Question

The project has run dozens of tests since 2026-12-21, many on the same few datasets. With that many tests, some results
pass a 95% rule by luck. **Does every entry in the discoveries index still pass when all scored tests are counted?**

- **Hypothesis:** all six entries keep a false-discovery-adjusted p of 0.05 or less.
- **Competing explanation:** some entries passed only because many tests were run, each judged alone.

## What was known when this was written

The author had read every index entry and most log rows, so the intervals of the six entries were known. Three have a
required difference whose lower bound is close to zero: #9 (0.02 to 0.71), #29 (0.01 to 0.68) and #40 (0.03 to 0.20,
p = 0.024). No adjusted value had been computed, and the size of the family was not known. This is an audit of known
results, not a prediction.

## Which tests count

Every dated row of the log's Contributions table is listed once. A row is **in the family** if all of these hold:

1. it scored a planned primary comparison on data from real animals, or from people hearing real animals;
2. that comparison could have come out against its hypothesis;
3. it asked a new question or used new data.

Left out, each with its reason: documentation, source searches, blocked or unscored plans, simulations, checks of files or
software, and rebuilds or replays of an earlier test on the same data. A replay is not a second chance to find something.
A row with two co-equal primary tests counts twice.

## The number taken from each test

1. List the comparisons with a null value that the frozen rule *required* for "supported". Secondary and exploratory
   results are not used.
2. For each, take the p-value the record reports for that comparison. One-sided values are doubled, up to 1. A value at a
   permutation floor is used as printed.
3. If there is no p-value, approximate a two-sided one from the reported 95% interval: standard error = width / 3.92,
   z = |estimate − null| / standard error. These are marked approximate.
4. If a test required several comparisons, its p is the **largest** of them, because all had to pass.
5. A test whose rule was "the effect is smaller than a margin" uses the margin as its null.
6. A family member with neither a p-value nor an interval gets p = 1, and is listed.

## Decision rule

Benjamini–Hochberg over the whole family, 5% level.

| Outcome | Verdict |
| --- | --- |
| All six entries have adjusted p ≤ 0.05 | Hypothesis supported |
| At least one does not | Contradicted for the entries named; propose a sentence for each in the README and index |

An entry that fails is not shown to be false. It means that its evidence alone does not separate it from what this many
tests would turn up. An entry that passes can still be explained by its listed confound. The adjustment knows nothing
about confounds.

## Secondary results, which cannot change the verdict

1. Holm's stricter correction on the same family.
2. The number of tests judged "supported" that keep adjusted p ≤ 0.05, and the split of their p-values between
   0.01 or less and 0.01 to 0.05.
3. **New animals.** For each "supported" test about animals: has the same question been scored on animals that were not
   in the original sample, and with what verdict? Same-data rebuilds do not count.
4. **Reuse.** For each source, how many family members scored it. For S02, DogSpeak and CatMeows, how many scored
   overlapping held-out animals.
5. The same adjustment with the finished drafts that are not on `main` yet: #33, #52, #54 and #74.
6. Approximation check: for tests that report both a p-value and an interval, compare the two.
7. Leave out every member that got p = 1, and repeat the primary.

## Procedure and roles

Two agents extract the family and the numbers separately from the run records, with this plan and without each other's
table. A row counts as agreed if both give the same family decision and p-values within 0.005, or within 10% if
larger. The plan's author settles the rest by reading the record, before any adjustment is computed, and reports how many
there were. The adjustment script reads the settled table. A third agent checks the script and a sample of rows.

The author is not independent of the project: the same account and model family ran most of these tests. The extraction
rules above are meant to leave little room for choice.

- Seed: none needed. Resource budget: seconds of CPU.
- Stop condition: one settled table, one adjustment run.
- Publication: a table of statistics already public in this repository, with links. No animal-level data.

## Amendment 1 · 2026-12-23, before any adjusted value was computed

Two agents filled in the tables separately. They agreed on the family decision for 88 of 89 log rows and on the deciding
p-value for 59 of 63 tests. No number was read differently, though #78 was entered in two units. The five differences came from cases this plan had not settled. The
rulings below were written after seeing the unadjusted values and before running any adjustment.

1. **Wrong side.** If a required result lies on the wrong side of its null or bar, its interval could still give a small
   two-sided p, although it speaks against the hypothesis. Such a comparison gets p = 1. That applies to 13 of the 87.
2. **Conditions on a point value alone** have no null distribution and are not comparisons. This affects #3, #40 and #86.
   In #40, an index entry, the rule also asked that same-date pairs score above 0.5. They scored 0.53.
3. **#47 is out.** It checks how wide a kind of interval is, not anything about animals.
4. **#64** uses its Holm-adjusted p (0.069), because its frozen rule did.
5. **#68** compares several breeds at once. Such a test has no direction, so its p is not doubled.
6. **#46** counts as inconclusive, as its record says. Its frozen label was "contradicted at this scale".

**Added sensitivity, which cannot change the verdict: intervals first.** For #9 and #29 the reported p for "meow beats
background" (0.00025) comes from reordering clips among the same cats, under a null with no cue in either recording part.
Their intervals treat cats as the sample and barely clear zero. The primary keeps the plan's rule and uses the reported
p. The sensitivity uses the interval wherever a comparison has both. Rough mental estimates for #9 and #29 on that basis
(about 0.04 each) were made before this was written.

Settled tables: [tests](2026-12-23-findings-multiplicity-tests.csv) and
[required comparisons](2026-12-23-findings-multiplicity-parts.csv).

## Handoffs and track record

- Track ID: T-108; parent contributions are the six index entries (#9, #29, #39, #40, #50, #83)
- Track owner: @lazarevtill; Claude Code (Opus 5.6) acting
- Extraction: two Claude agents, separately. Checker: a third
- Links to log, source-use row and discovery impact: added with the result
