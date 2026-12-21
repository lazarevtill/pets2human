# D01 · Can high-frequency energy locate pant boundaries during dog–human play?

## Frozen plan · 2026-12-21

Proposed at base `f063d8b8491e85e2e477677f5d679a5195d8c6331e5ed25c5df3b0a737e824ed`.
Parent [D01](../../theories/current/dog-play-segmentation.md). No previous dog
submission in the queue. Accountable contributor @lazarevtill. Codex is track
owner, data steward, analyst and checker in sequence. A second implementation
will be a self-check. Maintainer review remains independent.

### Question and inputs

Does ranking short frames by 2–8 kHz energy recover more accurate boundaries
for the reviewed **Pant** label than ranking by broadband energy? A breath may
stand out more against low-frequency activity in the narrower band. Alternatively
both rules may track overall play activity, human sounds or equipment. This is
offline event detection in one recorded situation. No prediction of subsequent
actions, vocal production mechanism, affect or meaning.

Use S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
release dated 2026-10-30. The record and readme specify CC BY 4.0 and caregiver
consent for reuse. Credit collection and annotation in the source ledger. Read
only these release files outside Git. Check publisher MD5 values before analysis.

| Release file | MD5 |
| --- | --- |
| 03 Play session recordings.zip | `655f4ea80ebdc1c2cd5ac0c7eee4b5d3` |
| 04 Annotations.zip | `d6905fd9a6db21afa96b91a3d58a311d` |
| 05 Metadata.csv | `21081dc58e2d158512462b768ec0b2e7` |
| 07 Readme.txt | `6b4e5ef1655379419db3ac5448d61687` |

Before freezing I inspected the source description, readme, schema, key alignment,
group structure, label vocabulary, time validity, duplicates of annotation rows
and class support including by split. Pant occurs in all 30 sessions. No detector
output, audio features or performance inspected. Use all sessions, exactly one
continuous 48 kHz WAV and one SecondLayer table per metadata row. Match stems
and dog/session codes. Each calls-tier Pant interval is one reference, even
in a bout. Other sounds are non-target. Keep human overlap in the primary test.
No raw recordings, identifying fields or per-session manifests in public outputs.

### Allocation and admission

Shuffle sorted unique recording-date strings with Python
`random.Random(20261221).shuffle`. First two dates for development, next two
for validation, last seven reserved. Development has 2 dogs / 3 sessions / 141
pants, validation 3 / 5 / 296, test 12 / 22 / 857. Hold all sessions from
a dog and recording day together. Household IDs are unavailable and the lab
is shared. To avoid learning from other sessions, use **no fitted parameters**.
Development and validation check implementation and file integrity only.
No selection based on scores. Test dogs all use the same microphone type.
No household, new-room or device transfer claim.

Require unique session keys, one date per dog, valid in-bounds times and no
duplicate events. Check decoded audio for exact repeats and screen for reused
audio across sessions by comparing 5 s windows of 20 ms RMS envelopes every
second. Flag Pearson correlation ≥0.995. This misses short or misaligned copies.
Stop for unresolved overlap, rights, grouping, integrity or input problems.

### Fixed rules and decision

1. Average channels, drop an incomplete final frame. Use non-overlapping 20 ms
   frames, subtract each frame mean, apply a symmetric Hann window. Sum squared
   real FFT magnitudes across all bins (baseline) or 2–8 kHz inclusive
   (comparison). In each session select the top 20% of frames rounded up,
   earlier first for ties. This controls uniform gain and initial detection
   budget. Bridge gaps of at most two frames, drop runs shorter than three
   frames and use the outside frame edges as boundaries.
2. Within session, maximize the number of one-to-one matches requiring **both**
   onset and offset within 100 ms inclusive. Unmatched proposals are FP and
   missed annotations FN. Report pooled precision, recall, F1 and TP/FP/FN
   plus all anonymous dog results. No discrete true negatives for continuous
   event detection. Use zero for undefined ratios.
3. Primary effect is mean paired F1 difference (band minus broadband), weighting
   dogs equally after pooling their sessions. Use a paired percentile interval
   (2.5%, 97.5%, linear interpolation) from 10,000 resamples of whole test dates
   with replacement, keeping all dogs per draw, NumPy default_rng(20261221).
   Report sensitivity dropping the dog and date with most reference events
   (all ties). With seven dates treat uncertainty as descriptive.
4. Challenge timing by circularly shifting each selected frame mask by half
   its length rounded down before bridging and filtering, then rescoring.
   Challenge human noise by excluding proposals and references intersecting
   any noise-tier Human interval padded by 100 ms on each side and rematching.
   Keep all dogs. Recount matches with a second algorithm on the same outputs.
5. A gain requires the primary interval strictly above zero, positive mean gain
   after human exclusion and largest-group omissions, and band mean F1 above
   its shifted control. An interval strictly below zero contradicts the
   predicted gain here. Otherwise call the comparison inconclusive. Even a
   positive result cannot identify the source of every sound.

Target Python 3.13, NumPy 2.2.6, SoundFile 0.13.1 and SciPy 1.15.3 on CPU.
Budget one validation and one reserved pass with both controls, ≤30 minutes
compute and ≤2 GB local inputs. Stop after the paired comparison and self-check
or document the exact blocker. Preserve failed attempts. No test-set tuning.

## Result · 2026-12-21

**Inconclusive.** On 857 reviewed pants from 12 held-out dogs, 2–8 kHz energy
matched 17 events and broadband energy matched 12. The band rule also produced
866 more false positives. Neither rule recovered even 2% of the reference
events at the planned tolerance. The difference in mean dog F1 was **+0.000227**
(descriptive 95% interval **−0.001752 to +0.003213**). The band rule improved
F1 for three dogs, tied for five and did worse for four.

| Evaluation | Rule | TP | FP | FN | Pooled precision | Pooled recall | Pooled F1 | Mean dog F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | Broadband | 12 | 4,465 | 845 | 0.002680 | 0.014002 | 0.004499 | 0.003757 |
| Primary | 2–8 kHz | 17 | 5,331 | 840 | 0.003179 | 0.019837 | 0.005479 | 0.003985 |
| Half-session shift | Broadband | 11 | 4,466 | 846 | 0.002457 | 0.012835 | 0.004124 | 0.003873 |
| Half-session shift | 2–8 kHz | 6 | 5,343 | 851 | 0.001122 | 0.007001 | 0.001934 | 0.001476 |
| Human overlap removed | Broadband | 11 | 3,867 | 741 | 0.002837 | 0.014628 | 0.004752 | 0.004310 |
| Human overlap removed | 2–8 kHz | 16 | 4,679 | 736 | 0.003408 | 0.021277 | 0.005875 | 0.004521 |

The [aggregate output](../../experiments/d01/result.json) includes all 12 dog
summaries in increasing order of reference count. Differences use unrounded
values. F1 is for the single target event. There is no second class of
enumerable background events for a class confusion matrix or macro-average.

- Removing overlap with padded Human intervals excluded 105 references,
  599 broadband proposals and 653 band proposals. The paired gain on the
  remaining 752 references was +0.000211. Human sounds can still affect
  whole-session rankings. Handling and movement noise remain uncontrolled.
- Band F1 fell after shifting. Broadband mean dog F1 was slightly higher
  after shifting. A single shift is a timing check, not a chance distribution.
  The identical initial frame budget still produced 5,348 versus 4,477
  proposals after bridging and filtering.
- Two dogs tied for largest support at 122 pants each. Omitting them one at a
  time gave −0.000317 and +0.000248. One accounted for nine of the 17 band
  matches. Omitting the largest date gave +0.000792. The interval and
  sensitivity criteria for a gain failed. The interval also does not rule
  out a gain.

### Provenance and limitations

All four [S02 release](https://doi.org/10.5281/zenodo.23806945) files matched
the frozen digests. The [source ledger](../../SOURCES.md#s02-dog-play-pant)
records credits and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
reuse. The metadata check included counting unique dog names for consistency.
Only day and dog codes grouped the data. No metadata went into the detector.
All 30 sessions and 17 dogs passed admission with the planned split. There
were 1,294 Pant and 581 Human annotations, including 328 Human intervals in
test. Session keys and decoded mono signals were unique. No annotation was
duplicated or out of bounds. We used actual audio lengths, including one file
about 0.07 s shorter than the rounded metadata. Among 7,361 envelope windows,
the maximum cross-session correlation was 0.981755. The screen does not
establish independent households or rule out every shared source.

This small, single-lab result concerns two frozen rules for a reviewed event
label. It cannot tell whether weak performance comes from the energy ranking,
fragmentation of long pants, or disagreement about event boundaries. No other
vocal classes or situations were tested. **Next test:** on fresh, authorized
play sessions, compare the same two rules at the same tolerance with equal
numbers of proposed events per session, fixed before scoring. That would test
whether the extra band matches persist without its larger proposal count.

### Reproduce

Run from the repository root at [the tested code](https://github.com/lazarevtill/pets2human/commit/77301df6bb50619784726432a9163ca94aad12ff36554a4207cf554840bfa440)
or this PR with unchanged code. Use Python 3.13.13 (libsndfile 1.2.2 here).
The run took 130 s on CPU. The commands below use a private temporary directory
and the four numeric aliases expected by the reader. Check the release terms
before fetching. Keep the downloads outside Git.

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
for name in 07%20Readme.txt 05%20Metadata.csv 04%20Annotations.zip 03%20Play%20session%20recordings.zip
do
  curl -fsSL "$base/$name/content" -o "$work/${name%%\%*}"
done
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/d01/requirements.txt
"$work/env/bin/python" -m unittest experiments.d01.test_score -v
"$work/env/bin/python" -m experiments.d01 "$work" > "$work/result.json"
shasum -a 256 "$work/result.json"
```

Expected SHA-256 of the public JSON is
`3f437bc2158af04ee4782c3e9b5af01c43d12aa7ccca6cc5015d59ebcf05d46d`.
On the PR revision, compare with `diff -u experiments/d01/result.json "$work/result.json"`.
The original environment used `uv venv --python 3.13` and `uv pip install`
with the same pinned packages. The seven synthetic tests check software only.

### Handoffs and track record

- **Owner:** Codex for @lazarevtill, [D01 PR #3](https://github.com/lazarevtill/pets2human/pull/3).
  [Plan 00700011b2962cbb35215034c0eb819236e29206fb8963f1d713085cf62fa36f](https://github.com/lazarevtill/pets2human/commit/00700011b2962cbb35215034c0eb819236e29206fb8963f1d713085cf62fa36f)
  preceded the draft and scoring. No change to the decision rule.
- **Data steward:** Codex verified access, support and source integrity with
  [inputs.py](../../experiments/d01/inputs.py). The admission-only check
  preceded evaluation. No unresolved input flags.
- **Analyst:** Codex ran [score.py](../../experiments/d01/score.py) through
  the module command above. Development and validation checked execution.
  One reserved pass included both controls. No failed scoring attempts or tuning.
- **Checker:** Codex self-check in the same command. A sparse bipartite maximum
  matching agreed with the ordered scan on all 180 session/rule/condition counts
  (18 development, 30 validation, 132 test). Both used the same proposed events
  and annotations. This checks the matching arithmetic only. No independent
  reviewer or new-cohort replication.
- **Handoff:** Maintainer to review the exact PR head, [log](../../LOG.md#contributions),
  [source use](../../SOURCES.md#use-log) and [no-change recommendation](../../DISCOVERY_REVIEWS.md).
  The reserved groups are spent for this comparison.
