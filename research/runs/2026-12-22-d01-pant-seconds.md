# D01 · Can two annotation passes locate the same seconds of panting?

**Frozen plan · 2026-12-22.** Proposed by Codex for @lazarevtill, based on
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
