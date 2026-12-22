# D01 · Can two annotation passes locate the same seconds of panting?

**Supported within scope · [results below](#results).** On 12 dogs the two
passes agreed on sustained pant activity more often than expected from the
amount of panting in each ten-second stretch. Their shared starting labels
could account for the agreement.

## Frozen plan · 2026-12-22

Proposed by Codex for @lazarevtill, based on
`ee2b248`. Parent [#16](https://github.com/lazarevtill/pets2human/pull/16) compared
events, overlap and shared time. It found 221 of 857 reviewed pants matched at both
edges within 100 ms. This audit asks a different question. Even if people divide
bouts differently, do they agree on *which seconds* contain mostly panting beyond
what the local rate of panting alone predicts?

## Inputs and what is already known

Dogs in recorded human–dog play, one laboratory. Use only the two annotation tables
per session in file 04 and session grouping and durations from 05 of
[Cuaya et al., Dog play pant, 2026-10-30](https://doi.org/10.5281/zenodo.23806945).
[Credits including annotators and reviewer](../../SOURCES.md#s02-dog-play-pant).
The Zenodo record and readme 07 specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
and the readme records consent to reuse annotations. Local noncommercial analysis,
transforming intervals into binary bins and publishing anonymous counts and scores
with attribution. No media, personal fields, raw tables, new recordings or contact.

| File | SHA-256 |
| --- | --- |
| 04 Annotations.zip | `01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5` |
| 05 Metadata.csv | `20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e` |
| 07 Readme.txt, terms only | `221f4f8a3450d553a0f439e453766ac852feaa2d3371a6d4fe2edec4fe5472b3` |

Prior D01, T-11 and B01 reports and code, including the early end of one reviewed
table, were available before this plan. The expert edited the first pass. Agreement
can reflect inherited labels. Both cohorts have already been analyzed in earlier
work. This is a retrospective audit of measurement, with no new test of animal
behavior, detector, intention or word meaning. No score for this design seen yet.

## Split and eligibility

Require the pinned files, 30 distinct session stems, one table per stem per layer,
17 dogs each on one of 11 dates. Reuse D01's sorted unique dates shuffled with
Python Random(20261221). First four dates are a descriptive check (five dogs, eight
sessions). The other seven dates are primary (12 dogs, 22 sessions). No fitting,
tuning or pooling across cohorts. Abort on a mismatch or cross-part dog.
Pinned filenames and tables establish the recorded grouping only. No media
duplicate test is possible here.

Use integer microseconds rounded to nearest. Include whole seconds starting at
zero before the earliest of session duration and either layer's last annotation
end across **all** labels. This excludes uncertain tails, possibly some real
silence too. Mark only first-layer E and reviewed Pant. An interval is an
annotation that may group breaths. Never connect sessions.

## Thirty comparisons decided before scoring

Cross all six questions with all five alternatives on identical seconds. Each
combination answers a separate measurement question. The 30 comparisons are
correlated. Only M × L decides the result. The other 29 are descriptive, with
no search for a winning rule.

| Code | A positive second in that layer | Reason for asking |
| --- | --- | --- |
| M | At least 500 ms covered by the union of pants | Locate sustained activity despite different cuts |
| A | Any positive overlap | Do brief fragments change the picture? |
| F | Entire second covered by the union | Do unbroken stretches agree? |
| S | Any annotated start in [t, t+1) | Can the two passes locate entries? |
| E | Any annotated end in (t, t+1] | Can they locate exits? |
| R | A start as in S after a full second free of earlier pants | Are restarts after pauses more stable than all starts? |

For R, require at least one second of observable history before the start.
Count a gap of exactly one second. Use original edges without creating artificial
ends at the analysis cutoff. Multiple hits in a second count once.

| Code | Substitute for aligned first-pass labels | Rival explanation |
| --- | --- | --- |
| L | Uniform shuffle within each successive 10-second block, including a final short block | Both passes merely locate the same busy stretches |
| P | Uniform shuffle across the whole session | Session prevalence explains the match |
| D | Move labels one second later, wrapping the last to the first | Slow persistence makes precise alignment unnecessary |
| V | Reverse the sequence within the session | Broad symmetric patterns survive a reversal |
| Y | Mark every second positive | High occupancy rewards indiscriminate predictions |

Shuffles include fixed points. Compute the exact expected true positives per block
as first count × reviewed count / block length. This gives exact expected F1
because each shuffle preserves both margins. No circular shift crosses sessions.

## Metric and falsifier

Sum counts by dog across sessions. Score first against reviewed, using positive
F1 = 2 × shared positives / (first positives + reviewed positives). For each
question omit dogs with neither layer positive from **both** sides of every
comparison and report support. Retain single-sided zeros. Report aggregate
confusions, dog means and paired mean differences (aligned minus alternative).
Report per-dog primary counts without identifiers. Also show the result without
the dog with most eligible seconds, breaking ties by first metadata appearance.

Resample whole recording dates with replacement 10,000 times in shuffled split
order with Python Random(20261222), reset per cohort. Keep all dogs on each
sampled date. Use percentile endpoints at sorted indices floor(0.025 × (n−1))
and floor(0.975 × (n−1)). Skip empty resamples and report how many contributed.
Report ranges omitting each date. Seven dates give limited precision.

**Prediction.** A useful one-second occupancy target should have mean M F1 at
least 2/3 (the absolute floor in #16) and add over 0.10 F1 beyond L. Ten points
is a proposed practical margin, chosen before testing. Support requires both
lower bounds and every leave-one-date-out estimate to clear the respective
thresholds, with all 12 primary dogs eligible. Contradict if either upper bound
and every corresponding leave-one-date-out estimate miss that threshold.
Otherwise report inconclusive, including missing primary support. Decide using
unrounded values. Neither success nor failure establishes independent reliability.

## Execution and handoff

Codex owns the track, source checks and analysis. A separate checker will
reconstruct the primary comparison from the plan and pinned inputs before
seeing my results. First commit the plan and open a draft. Test invented
edge cases, then make one scoring pass per cohort. Allow 15 minutes of CPU
time per implementation using Python 3.11+ and its standard library. Stop on
a mismatch and preserve failed attempts. Publish the program, aggregate JSON,
all comparisons, limitations and a next test in this contribution.

### Implementation details and attempt history

The two implementations agreed to use repeated `Random.choice` draws in shuffled
split order before either scored. Only complete seconds [0, floor(cutoff)) are
retained, with an end exactly at the cutoff assigned to the preceding second.
The checker's first path check stopped before scoring because the first-layer
names have compound extensions. Match table basenames before the first dot.
The checker then completed one pass from the frozen plan without seeing the
analyst's code or numbers. Its aggregate counts arrived before the analyst ran.
The two implementations therefore check arithmetic on the same records, with
one blind reconstruction. No outcome or threshold changed.

Before scoring, one synthetic assertion expected one hit for a reversed
five-second pattern. Reversing the underlying list gives zero. The test now
computes that expectation from the list. No change to the scoring code.


A separate review of the public counts at `e3a700e` found a reporting mismatch.
For a negative outcome the checker would print a shorter verdict string than
the verifier expects. The wording now agrees. A synthetic case with disjoint
labels tests both programs and the verifier together. The published positive
output is unchanged.

## Results

**The primary comparison cleared both predeclared thresholds.** For 12 dogs in
22 sessions on seven dates, the mean dog F1 for a second at least half covered
by pant labels was **0.748** (95% date bootstrap interval 0.708–0.799).
The ten-second shuffle gave **0.523**. The paired gain was **0.225**
(0.168–0.282). Both lower bounds exceed the proposed floors of 2/3 and 0.10.

- Across 4,780 complete seconds, both marked 1,493 positive. The first pass
  alone marked 189, the reviewed pass alone 648, and neither marked 2,450.
  That is 1,682 first-pass positives and 2,141 reviewed positives. These
  pooled counts describe support. The estimator weights each dog equally.
- Leaving out each date in turn gave F1 of 0.737–0.771 and gains of
  0.211–0.244. Removing the dog with most seconds gave 0.755 and 0.220.
  All 10,000 resamples contributed. Trimming at the common endpoint excluded
  187 whole seconds relative to the recorded durations.
- The descriptive cohort had five different dogs, eight sessions on four dates,
  2,507 complete seconds and eight trimmed whole seconds. F1 was 0.848 versus
  0.637, a gain of 0.210 (0.148–0.301). It did not choose the rule.

### All 30 comparisons

The first numeric column gives aligned F1. The next five columns give the
**gain over the named alternative** on the primary dogs, in F1 units. Each
entry compares the same dogs and seconds. All 12 dogs contributed to each row.
Only the first gain in the first row was used for the decision.

| Target | Aligned | Local shuffle | Session shuffle | One second late | Reversed | Always positive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.748 | 0.225 | 0.326 | 0.162 | 0.348 | 0.111 |
| Any | 0.821 | 0.157 | 0.243 | 0.103 | 0.263 | 0.050 |
| Full | 0.669 | 0.263 | 0.392 | 0.173 | 0.410 | 0.179 |
| Start | 0.561 | 0.346 | 0.390 | 0.416 | 0.394 | 0.264 |
| End | 0.586 | 0.376 | 0.419 | 0.418 | 0.431 | 0.292 |
| Restart | 0.516 | 0.370 | 0.403 | 0.464 | 0.416 | 0.315 |

[Full results](2026-12-22-d01-pant-seconds.json) include all control means,
paired date intervals and deletion ranges in both cohorts, positive and
negative counts, and anonymous per-dog primary results. In each control
`shared` counts shared positives, using the expected count for a shuffle.

[Thirty follow-up ideas](2026-12-22-d01-next-tests.md) map each observed difference to a possible challenge on new evidence.

**Challenge.** The strongest primary rival was calling every second positive
(F1 0.636). The mean gain over it was only 0.111 (0.034–0.232). In a post hoc
check, **3 of 12 dogs** scored below this constant rule. For any overlap, the
gain over always positive was 0.050 (−0.007 to 0.138), despite the highest
aligned F1. This is why raw F1 alone is a poor reason to choose that target.
A one-second delay still scored 0.586 on majority occupancy, consistent with
persistence over time. Event starts, ends and restarts gave lower absolute
agreement even when the gain over a shuffle was large.

**Interpretation.** The two linked annotation passes share information about
the location of sustained activity beyond local prevalence. Their agreement
does not distinguish true timing from inherited marks. The fixed grid also
hides subsecond errors, and trimming may favor well-marked stretches.
The 100 ms boundary finding in [#16](2026-12-21-d01-annotation-agreement.md)
stands. The new unit measures time occupied, not individual breaths. There
are only seven primary dates, and the 29 descriptive intervals are marginal,
without adjustment for selecting among comparisons. No detector was evaluated.

**Next discriminating test.** On authorized play sessions from different dogs,
use two independent annotations produced without access to each other. Freeze
the same majority rule and ten-second shuffle. Report the constant-positive
comparison per dog. If either prespecified threshold fails consistently,
the shared edits or recording conditions here may be necessary for this result.

## Reproduction and roles

- D01 · [PR #27](https://github.com/lazarevtill/pets2human/pull/27) ·
  [plan](https://github.com/lazarevtill/pets2human/commit/be0f2237337bbc69ce0958e5dce2b0855067e5416f307acc975257d67de8200a)
  · [scoring code](https://github.com/lazarevtill/pets2human/commit/39747e57bf76d3e556f710dc70e12a61e6437465816384cca3c30cb77358ad0d).
  CPython 3.11.18, standard library, 2026-12-22.
- @lazarevtill is accountable. Codex coordinated, verified the terms, checked
  group separation and ran the [bit-mask analysis](../../experiments/pant_seconds.py).
  A separate Codex subagent saw only the plan and the inputs and wrote the
  [independent recount](../../experiments/pant_seconds_recount.py) using an
  interval sweep, sets and rational arithmetic. Both implementations agreed
  on every target's margins, all 30 rival overlaps, F1 means and paired gains
  to the reported precision in both cohorts. Both recovered the primary
  intervals and deletion checks. These results use the same observations.
- The [log](../../LOG.md), [credits](../../SOURCES.md) and
  [discovery review](../../DISCOVERY_REVIEWS.md) record a qualification
  of D01. The next owner needs independent annotations before testing transfer.

From the repository root, after checking the S02 terms above, use an empty
private directory outside Git. The scripts check the pinned input digests.
Run the following on the completed PR revision.

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
curl -fsSL "$base/07%20Readme.txt/content" -o "$work/07"
curl -fsSL "$base/04%20Annotations.zip/content" -o "$work/04"
curl -fsSL "$base/05%20Metadata.csv/content" -o "$work/05"
python3.11 -m unittest discover -s tests -p test_pant_seconds.py
python3.11 -m experiments.pant_seconds "$work" > "$work/result.json"
cmp "$work/result.json" research/runs/2026-12-22-d01-pant-seconds.json
python3.11 -m experiments.pant_seconds_recount "$work" > "$work/check.json"
python3.11 -m experiments.pant_seconds_verify "$work/result.json" "$work/check.json"
```

Aggregate SHA-256 digests on the recorded runtime

- `result.json` · `1b01f0a2848e63cf5cbd996315600db60d7ab437a1bb56fa320ffc5506d3a1aa`
- `check.json` · `26fb9b93920c9b5fb3b71442b262a125bd67684fbf2a1ec37ae3905afbac4ecd`
