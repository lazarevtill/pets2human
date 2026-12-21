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
