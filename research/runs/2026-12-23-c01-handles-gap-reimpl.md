# Run: C01 · does new code, written from #35's frozen plan alone, reproduce the handles-vs-gap background match?

- Status: **proposed** (this commit freezes the plan; nothing has been scored)
- Species and scope: cats; CatMeows 1.0.2 only; the clips that can be found in the 30 uncut
  recordings published beside the dataset. An independent reimplementation of
  [PR #35](https://github.com/lazarevtill/pets2human/pull/35) on the same data, not new data.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-check, one agent in all
  four roles. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: base `9c9343b` (origin/main); Python 3.13.13,
  numpy 2.4.6, scipy 1.17.1, soundfile 0.14.0; 2026-12-23;
  `python -I experiments/c01_handles_gap_reimpl.py DATASET_ZIP EXTRAS_ZIP OUT.json` (written after
  this commit)
- Dataset source, pinned version and permitted use: CatMeows 1.0.2,
  [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297). `dataset.zip` MD5
  `b5fa911bcd6514e39dfef6876f747df4`, SHA-256
  `214000280e6ef33b10e39ef063ccc1f2f83d789ab57f2a5d111da63b06f659ae`, 8,861,099 bytes;
  `extras.zip` MD5 `7663bb5e1de2c808beeb202a52dc99ab`, SHA-256
  `81d1206a632f5d5052bcd9f804be10a02a6f7a2b8ab9a35858d105483159b4f2`, 4,142,654 bytes. Both
  checked on 2026-12-23 against #35's pinned MD5 values. The Zenodo record states CC BY-NC 4.0;
  the dataset paper says CC BY 4.0. This run follows the stricter record
  ([S03](../../SOURCES.md#s03-catmeows)).
- Creator, collection and annotation credits, source and terms links, changes: Luca Andrea Ludovico,
  Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello (S03),
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The clips, their cutting, the
  uncut recordings and the situation, cat, owner and session codes are theirs. Changes: audio read
  locally from the archives, reduced to features, then to aggregate scores.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  the 440 WAVs in `dataset/` of `dataset.zip` (439 admitted) and the 30 WAVs in `sequences/` of
  `extras.zip`, read inside the archives without extraction. Non-commercial research. No new
  recordings, no animal contact, no playback. Published: counts, accuracies, levels, intervals and
  p-values per numbered home, and original code. Not published: audio, file names, cat or owner
  codes, features, per-clip or per-recording output.
- Documented basis for each step and any unresolved gap: the recorded S03 decision allows this
  non-commercial analysis with credit. It is the same use #8 and #35 made of the same two archives.
  No new source ID is needed. No gap known.
- Labels and meaning: no situation label enters the statistic. A **recording** is one uncut file;
  its cat, situation and session come from the authors' file name. A **home** is the cat's majority
  owner code, as in C01. Situation codes are recorded situations, not intents. A match of handles
  to a recording's quiet stretches says nothing about what a meow means.

## How the plan was read (blinding)

The new code is written from three texts only, each taken from the repository at base `9c9343b`
and saved in a private scratch folder:

```sh
git show 4821f57:research/runs/2026-12-22-c01-handles-vs-gap-background.md > "$S/plan35.md"   # #35 plan commit, whole file (no Results yet)
sed -n '11,107p' research/runs/2026-12-21-c01-household-handle-control.md > "$S/c01_plan.md"   # C01 "Plan, frozen before..." section
sed -n '1,187p'  research/runs/2026-12-21-cat-call-order.md            > "$S/t8_plan.md"     # T-8 header to "Reproduce", above "Results"
shasum -a 256 "$S"/*.md
# d4df5ab825976b4c6c4aa4479d08247a6264ad0e8911c09b17acc3bcfd2d6d77  plan35.md
# 590468e97c2f40d2b0e5d6541a2f8bca740c2c817b03bdb011812017a810514d  c01_plan.md
# 356abeffd9f312fcab062c645c06726539d4fc86f5b26ec71d62d7b046800399  t8_plan.md
```

**Not opened before this run's output is committed:** `experiments/c01_handles_gap.py`,
`experiments/c01_handle_control.py`, `experiments/cat_call_order.py`, their tests, the checker
folders `experiments/c01_check` and `experiments/cat_call_order_check`, #35's JSON, and the
Results and later sections of #35's record. The new code imports none of them.

**Not blind to the target.** The task text gave #35's headline (0.985, 0.938 to 1.000; 5 homes,
9 recordings, 40 clips, 7 cats, 57 pieces, 149 located clips). The PR #35 title and the first
part of its LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md rows were seen in passing, including that
#35 reported a check "without level". The blinding is to the code and the detailed results, not
to the headline.

## Question

C01 ([#1](https://github.com/lazarevtill/pets2human/pull/1)), T-9 and
[#26](https://github.com/lazarevtill/pets2human/pull/26) use the outer 0.4 s at each end of a
clip (the *handles*) as the clip's background. [#35](https://github.com/lazarevtill/pets2human/pull/35)
found that a clip's handles match the quiet gaps of their own uncut recording over another
home's recording (swap accuracy 0.985, 0.938 to 1.000). That result was checked only by a
non-blind replay of its own code. It also sits uneasily with
[#32](https://github.com/lazarevtill/pets2human/pull/32), where the same handles did not see the
isolation room within a cat.

**Can new code, written only from #35's frozen plan text, reproduce #35's verdict?**

**Claim under test:** #35's verdict ("handles represent the recording background") does not depend
on undocumented choices in #35's code.

## Eligibility (from #35's plan, with every unstated detail fixed here)

1. **Clips.** The 440 WAVs of `dataset/`. A name has the fields situation, cat, breed, sex,
   owner, and a final code of session digit plus two-digit counter. A cat's **home** is its most
   common owner code among its clips. A clip whose owner code differs from its cat's majority is a
   filename error and is dropped (C01's rule). Expected: 439 clips, 21 cats, 11 homes. A tie in a
   cat's owner codes stops the run. Session code 4 stays.
2. **Recordings.** The 30 WAVs of `sequences/`. A recording's session is (situation, cat, session
   digit), the digit is the one before `SEQ`. Expected: 30 recordings, 25 sessions.
3. **Location.** Audio is read as int16 values in float64. A clip's **core** is its samples
   4,000 to n − 4,000 (the clip without its 0.5 s handles). Each admitted clip with the same session
   as the recording is searched in that recording: the Pearson correlation of the core with every
   window of the same length (each window centred on its own mean), computed with FFT sums. The
   best lag is the maximum. The clip is **located** if the best correlation is above **0.999**. A
   clip located in two recordings is reported and kept in the one with the higher correlation
   (expected: none). Its **span** is from 4,000 samples before the core's start to 4,000 samples
   after its end, the whole clip.
4. **Loud frames.** The recording's mean is removed and samples are divided by 32,768 (dBFS).
   Frames of 200 samples every 80 (25 ms every 10 ms), no padding: frame f covers samples 80f to
   80f + 199. Power = mean square; level = 10·log10(power + 1e-9). A frame is **loud** if its level
   exceeds the recording's 20th-percentile frame level (`numpy.percentile`, linear) by more than
   **10 dB**.
5. **Gap background.** Frame f is excluded if the distance between its window and any loud
   frame's window, or any located clip's span, is at most the margin (0.5 s = 4,000 samples).
   The distance between [a, b) and [c, d) is max(0, c − b, a − d). Frame f stands for samples 80f
   to 80f + 79. Each run of consecutive kept frames, from f0 to f1, stands for samples 80·f0 to
   80·f1 + 79. It is cut from its start into non-overlapping 0.4 s (3,200-sample) pieces; a shorter
   remainder is dropped.
6. **Eligible recording:** at least 1 located clip and at least **3** gap pieces. The others are
   dropped and counted.

## Features

- `summary(segments)`: each segment's mean is removed; 200-sample symmetric Hann frames
  (`numpy.hanning(200)`) every 80 samples, no padding; power spectrum |rfft(frame, 256)|² of the
  integer-valued samples, not rescaled; 20 triangular HTK-mel bands (mel = 2595·log10(1 + f/700),
  22 points evenly spaced in mel from 100 to 3,800 Hz, weights evaluated at the bin frequencies
  k·8000/256, peak 1, no area normalisation); ln(band + 1); orthonormal DCT-II
  (`scipy.fft.dct`, `norm="ortho"`), coefficients 0 to 12; frames of all segments pooled; mean and
  population SD: 26 values.
- **Handles:** `summary([clip[:3200], clip[-3200:]])` on the dataset clip.
- **Gap:** `summary([piece])` for each gap piece, averaged over the recording's pieces.
- **Scaling:** centre each feature and divide by its population SD over the handle vectors of the
  clips that enter the test; apply the same transform to the gap vectors. A zero SD becomes 1.

## Comparison, baseline and metric

- **Swap accuracy** (primary metric), for clips i and j from different recordings A and B: 1 if
  (h_i − h_j)·(g_A − g_B) > 0, 0.5 if exactly 0, else 0. Chance is 0.5. Clip pairs inside one
  recording are never scored.
- **Strata.** Primary: A and B from different homes. Secondary: same home, different recordings.
- **Averaging.** Clip pairs within each unordered recording pair; then, for each recording, the
  mean over its recording pairs in the stratum; then recordings within a home; then homes with
  equal weight. Recordings and homes without a pair in the stratum are left out of that stratum.
- **Comparison:** this reimplementation's primary accuracy against #35's published 0.985 (0.938 to
  1.000). **Baselines:** chance 0.5 and the permutation null below.

## Grouped split, null, interval and seed

- **Grouping.** Nothing is trained, so there is no train or test set. The held-out unit is the
  home: the primary stratum only compares recordings from different homes, and the interval
  resamples homes. Recording, cat, session and home stay together.
- **Null.** The gap vectors are shuffled among the eligible recordings (all homes together),
  handles untouched, and both strata are recomputed. 20,000 permutations, each
  `rng.permutation(R)` from one `numpy.random.default_rng(20261221)`. One-sided p = (1 + number of
  permutations at or above the observed value, tolerance 1e-12) / 20,001. The null mean is
  reported. Because #35 did not state its drawing call, p can differ from #35's by draw noise.
- **Interval.** Delete-one-home jackknife of the primary accuracy: each home removed with all its
  pairs, scaling held at the full-set values. SE = sqrt((H − 1)/H · Σ(θ₋ₕ − mean θ₋)²); 95% interval
  = estimate ± t(0.975, H − 1)·SE, clipped to [0, 1]. Not computed for fewer than 3 homes.

## Frozen reproduction rule and falsifier

- **Reproduced:** the reimplementation meets #35's rule for "handles represent the recording
  background": p ≤ 0.05 **and** the jackknife interval lies above 0.5.
- **Not reproduced (falsifier):** p > 0.05, or the interval includes 0.5.
- **Blocked:** fewer than 3 eligible homes. Nothing is scored.
- **Numerically different:** the primary accuracy differs from 0.985 by more than 0.05. Reported
  beside the verdict; it does not change it.
- The eligibility counts are reported against #35's: 149 located clips, none in two recordings;
  9 recordings, 40 clips, 7 cats, 5 homes (1, 1, 1, 3 and 3 recordings), 57 pieces; situations 6
  isolation, 2 food, 1 brushing; margin 0.25 s, 11 recordings, 52 clips, 5 homes; editor's rule
  (1 s, 0.8 s), 2 recordings, 7 clips, 1 home. A count that differs is reported; the harness count
  is used.

**Forecast:** reproduced, primary accuracy 0.95 to 1.00. The most likely difference is in the
location or eligibility counts, from unstated correlation and framing details.

## Also reported, cannot change the verdict

From #35's plan:

1. **Same home, different recording:** estimate and p from the same permutations; no interval.
2. **Margin 0.25 s:** its own eligible set and scaling, the same statistic, null (seed restarted)
   and interval.
3. **Handle copy check:** for each located clip, the Pearson correlation of each 0.4 s handle with
   the recording at the implied position (first handle from span start, last handle ending at span
   end). Reported: handles fully inside the recording, and those above r = 0.999.
4. **Level, description only:** per clip, 10·log10(mean square of both mean-removed handles) −
   10·log10(mean square of all the recording's mean-removed gap pieces), both on the dBFS scale
   with 1e-9 added; averaged by recording, home and then over homes, with the same jackknife.
5. Per numbered home (numbered by sorted private owner code): recordings, clips, gap pieces and
   both strata's accuracies. The null mean.
6. The editor's rule (1 s margin, 0.8 s pieces): counts only.

Added by this plan, named before scoring:

7. **Without level:** the primary statistic with both coefficient-0 values (mean and SD) dropped,
   24 values, same null and interval. If the match is only recorder gain, it falls toward 0.5.
8. **Unstated-detail sensitivity:** the primary statistic with (a) the power spectrum divided by
   256 before the bands, and (b) the loud-frame levels computed on the int16 scale instead of dBFS.
   Each with its own counts, null and interval. This asks whether the verdict hangs on choices #35's
   text left open.

## Process and stop rule

1. Write the harness and a synthetic test. Run an `--audit` that prints the location and
   eligibility counts and computes no feature, similarity or level.
2. If the audit counts differ from #35's, only code that does not do what this plan says may be
   fixed. No rule is changed to move a count toward #35's. Every change after the audit is listed.
3. Score once, at most 2 processes, a few minutes. Commit the output.
4. Only then open #35's code and JSON, diff the counts and results, and report the differences.
   Anything decided after that is exploratory.

## Competing explanations

| Explanation | Reimplementation result |
| --- | --- |
| #35's verdict holds and its text is complete enough | reproduced, accuracy near 0.985, counts close |
| #35's verdict depends on an unstated code choice | not reproduced, or reproduced only under some of check 8's choices |
| #35's code has a bug that inflates the match | not reproduced, or accuracy well below 0.985 |
| The match is recorder gain only | reproduced, but check 7 near 0.5 |

## Data already inspected before freezing

- #35's frozen plan text, the C01 plan section and T-8's text above its Results (hashes above).
- #35's headline numbers and counts, as given in the task text. The scout agent that proposed this
  test had read #35's whole record and JSON; this agent has not.
- The 30 file names in `extras.zip` and the clip names' field pattern (no audio). WAV headers of all
  470 files: mono, PCM 16-bit, 8 kHz.
- Both archives' MD5 and SHA-256.
- **No location, frame level, handle or gap feature, similarity or level has been computed in
  this run.**

## Known limits before scoring

- Same data and same people's text as #35: this tests the code path, not the finding on new homes.
- 5 homes, mostly isolation; the interval from 5 homes is wide.
- The agent knew the target numbers.
- The C01 and T-8 texts were written by the same project as #35; shared wording can carry shared
  mistakes.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #35](https://github.com/lazarevtill/pets2human/pull/35) (plan commit `4821f57`), grandparent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); location text from
  [PR #8](https://github.com/lazarevtill/pets2human/pull/8). This plan commit and the PR are added
  after push.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  as track owner, data steward, analyst and first self-check, one agent; an independent checker
  agent replays afterwards.
- Output from each role and unresolved responsibility: steward, digests, terms and counts;
  analyst, harness, test and output after this commit; checker pending.
- Independent replay or self-check; separate fresh-data replication if any: this run is itself an
  independent reimplementation of #35's code path, on the same data. No fresh data.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
