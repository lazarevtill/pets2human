# Run: do the project's findings survive counting all of its tests?

- Status: **contradicted for one of six index entries under the frozen rule**, which uses reported p-values: #40, matching
  dogs by their play pants (0.11). The rule is close to arbitrary here. Read by intervals instead, #40 passes (0.04) and
  #9 and #29, matching cats, do not (0.08, 0.09). Three entries pass both BH analyses (#39, #50, #83).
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
p-value for 59 of 63 tests. No number was read differently, though #78 was entered in two units.
The five differences came from cases this plan had not settled. The rulings below were
written after seeing the unadjusted values and before running any adjustment.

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

## Results, 2026-12-23 (one run, commit `3976249`)

The family has 62 scored tests: 24 supported, 24 inconclusive, 13 contradicted and 1 under its own label. The other 27
log rows are documentation, searches, blocked plans, file or method checks, and rebuilds on the same data.

Of 24 tests originally called supported, 22 pass the primary Benjamini–Hochberg (BH) adjustment
and 14 pass Holm at 5%. Among the six indexed entries, five pass primary BH and three pass Holm.
BH targets the expected proportion of false discoveries among rejections under its assumptions.
Holm controls the chance of any false rejection even with dependent tests, provided the input
p-values are valid. Neither method corrects for omitted analyses or supplies independent animals.

| Index entry | Largest required p | Primary BH | BH, intervals first | Holm, primary inputs |
| --- | --- | --- | --- | --- |
| #9 ten cats in one home | 0.0005 | 0.002 | **0.08** | 0.025 |
| #29 eight cats in other homes | 0.0005 | 0.002 | **0.09** | 0.025 |
| #39 play sound types | under 0.0001 | under 0.0001 | under 0.0001 | under 0.0001 |
| #40 play pants, same day | 0.048 | **0.11** | 0.04 | 1.0 |
| #50 puppy whines | 0.002 | 0.007 | under 0.0001 | 0.09 |
| #83 DogSpeak file range | 0.005 | 0.014 | 0.015 | 0.21 |

Bold marks values above 0.05. Values are two-sided.

**Verdict under the frozen rule: contradicted for #40.** Its reported one-sided p of 0.024 becomes 0.048 two-sided. That
ranks 28th of 62, where the correction asks for 0.023 or less. Its BH-adjusted p-value is 0.106.
That value does not estimate the probability that this finding is false. Its own record calls the interval across
dogs "the better-founded evidence", and on that interval #40 passes (0.04).

**So #9, #29 and #40 each pass on one of their two numbers and fail on the other.** The deciding reported p for #9 and
#29 shuffles cats among whole blocks of clips. It asks whether the meow's lead over the background would arise if neither
carried any cue to the cat. The interval asks whether the lead would hold for other cats like these. It gives about 0.04
for each before correction. The frozen rules of #29 and #40 required both the p-value and an interval above 0; #9's rule
used the p-value alone. All three rest on 8 to 10 animals.

**What to take from this:** only #39, #50 and #83 are robust to counting all tests. The other three need new animals.

### Secondary results

1. **Holm:** 14 of 24 supported tests pass, including #9, #29 and #39.
2. **Supported tests:** 22 of 24 pass. #37 (meow against background in later sessions, adjusted p 0.08) fails with #40.
   Its interval is lopsided (0.045 to 0.268), which the formula handles badly. From the side nearer zero, its p is about
   0.002 and it passes.
   22 of the 24 have p of 0.01 or less, and 2 lie between 0.01 and 0.05.
3. **New animals:** 6 of the 24 have a partner test on animals or recorders outside their sample, in three loose pairs.
   #9 and #29 use different cats from the same dataset. #6 and #43 ask whether random splits flatter a score, on different
   dogs and labels. #77 and #87 ask about recorders, one with cats and one with dogs. For the other 18 we found none on
   `main`. No pair repeats the same measurement on a new source.
4. **Reuse:** three datasets carry 38 of the 62 tests: S02 14, S01 (DogSpeak) 12 and S03 (CatMeows) 12. S02 has 17 dogs
   in all. Its 12 reserved dogs were scored again and again, so they are not fresh for a new S02 test. The planned count of
   overlapping held-out animals was not made test by test. From the tables, only #41 with #81 (S02) and #9 with #29 (S03)
   are pairs without shared animals.
5. **With the finished drafts** #33, #52, #54 and #74 (66 tests): the same entry fails, and 25 of 27 supported tests pass.
   #33 matches 13 cats from outside CatMeows, which would give #9 and #29 a sample from another source. It has no
   background control.
6. **Approximation check:** 45 comparisons on `main` and in the drafts report both numbers. They fall on the same side
   of 0.05 in 40.
7. **Without the 15 members that got p = 1:** #40 still fails (0.08), and the other five pass. The first run reported
   "none" here, because the code dropped only members without any number. Fixed after the independent check.

### Checks of this audit's own choices (exploratory, after the result)

- If one-sided values are not doubled, #40 still fails (0.06).
- If only the 14 tests on S02 are counted, #40 still fails (0.11). If only dog tests are counted, it fails (0.12).
- #40 passes if intervals are used (0.04), or if only the ten tests of matching animals count and p is one-sided (0.04).
- #9's record also gives a stricter shuffle by cat and day, with p up to 0.055. On that value #9 fails (0.21).
- #39, #50 and #83 passed in the BH variants above. Only #39 of these three passed Holm.
- The interval formula is wrong for ratios, which should be compared on a log scale. This affects #10 and #83. On a log
  scale the primary verdict is the same, and "intervals first" keeps 21 supported tests, not the 20 in the JSON.

## Corrections after the independent check, 2026-12-23

Amendment 1 is left as written, except that its lines were re-wrapped after it was pushed. Two of its lists are
incomplete. No verdict changes.

- **Point conditions** (ruling 2) also exist in #6, #34, #42, #43, #44, #56, #76 and #81. #34, #42 and #44 failed theirs and
  still carry small p-values here. If those three are set to p = 1, #40 is at 0.12.
- **Wrong side** (ruling 1) also applies to the first comparison of #7 and to #31, #32 and #46. That makes 17, not 13. Their
  reported p-values were used, and no index entry changes.

### Maintainer check · 2026-12-23

A separate calculation from the submitted tables reproduced the primary BH and Holm adjustments
for all 62 tests. It also reproduced the indexed results with intervals first, with four additional
PRs and after omitting p = 1. The interval-based p-values are normal approximations. The primary
calculation uses reported values where available, including the permutation tests for #9, #29 and
#40. It uses approximations for #39 and #83.

The code now applies Amendment 1 to a flagged result even when a small reported p-value is present.
The only such overlap in the supplied tables is #74. Doubling its reported 0.62 already gave 1 after
capping, so the original JSON still reproduces byte for byte. A separate sensitivity check applied
the direction flag in memory to the first comparison of #7, #31, #32 and #46. The tables stayed intact.
The primary counts stayed at 22 for BH and 14 for Holm. Omitting p = 1 then left 46 tests instead
of 47 and gave #40 a BH value of 0.079. The original verdict stands.

## Limits

- The family is one person's reading of what counts as a test, although two agents applied it almost identically. All
  were run by the same account and model family.
- Exploratory and secondary comparisons are not counted. The true number of looks at the data is larger.
- The primary BH guarantee assumes independence or suitable positive dependence. Many tests share animals.
- Passing says nothing about confounds. Each index entry's strongest rival explanation still stands.
- Interval-based p-values assume a roughly normal estimate. Several come from fewer than 12 animals.

## One next discriminating test

Score #40's frozen plan on dogs recorded on at least two different days, in any released recordings with clear terms.
That is the one design that could both add evidence and remove its main rival, the recording day. None is in the source
ledger now.

## Reproduction

```
python -m experiments.findings_multiplicity \
  research/runs/2026-12-23-findings-multiplicity-tests.csv \
  research/runs/2026-12-23-findings-multiplicity-parts.csv --out OUT.json
python -m unittest tests.test_findings_multiplicity
```

Standard library only. [Result JSON](2026-12-23-findings-multiplicity.json).

## Handoffs and track record

- Track ID: T-108; parent contributions are the six index entries (#9, #29, #39, #40, #50, #83)
- Track owner: @lazarevtill; Claude Code (Opus 5.6) acting
- Extraction: two Claude agents, separately. Checker: a third
- Settling the differences, amendment 1, the script and this section: the plan's author, not an independent agent
- **Independent check, 2026-12-23: pass with fixes.** A third Claude agent recomputed every adjusted value from the tables and
  the plan before opening the results, and all matched. It checked about 34 family members and 5 left-out rows against
  their records. It found that the first wording reported #40's failing number without its passing one, and it corrected
  the explanation of the p-values, the partner tests and secondary 7. Not checked: the other rows, the draft records
  (#33, #52, #54, #74), and the raw data behind any p-value
- [Log](../../LOG.md#contributions), [use log](../../SOURCES.md#use-log), [discovery review](../../DISCOVERY_REVIEWS.md);
  [PR #108](https://github.com/lazarevtill/pets2human/pull/108)
