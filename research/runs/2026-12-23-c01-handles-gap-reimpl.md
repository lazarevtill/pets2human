# Run: C01 · does new code, written from #35's frozen plan alone, reproduce the handles-vs-gap background match?

- Status: **reproduced** under the frozen rule: 0.985 (0.938 to 1.000), p = 0.00005, the same as
  #35. Plan frozen in `55bdeeb`; harness `e4e1b53`; scored once on 2026-12-23; output committed in
  `4d02d0e` before #35's code was opened. An independent check of head `c938954` passed on
  2026-12-23 (see [Changes after independent check](#changes-after-independent-check-2026-12-23))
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

## Results

Everything above this heading is the frozen plan of `55bdeeb`. Only the status line has changed,
and the handoffs section below has been filled in.

**Audit first, counts only.** `--audit` on 2026-12-23 matched #35's frozen feasibility count on
every number: 439 clips, 21 cats, 11 homes; 30 recordings, 25 sessions; 149 clips located, none in
two recordings (best r of the 140 other searched clip–recording pairs at most 0.532; lowest r of a
located clip 0.99998). Margin 0.5 s: 9 recordings, 40 clips, 7 cats, 5 homes (1, 1, 1, 3 and 3
recordings), 57 pieces, 6 isolation, 2 food and 1 brushing. Margin 0.25 s: 11 recordings, 52 clips,
5 homes, 99 pieces. Editor's rule: 2 recordings, 7 clips, 1 home. **No code changed after the
audit.**

**Scored once** with harness `e4e1b53`. [Aggregate output](2026-12-23-c01-handles-gap-reimpl.json),
SHA-256 `5139880cec067b92d611521d8a9c968b7e974a5f5b7021aab2265a8d1500f8bf`.

**Verdict under the frozen rule: reproduced.** p ≤ 0.05 and the interval lies above 0.5. The
accuracy differs from #35's published 0.985 by −0.0002, so it is not numerically different.

| Measure | Units | This run | #35 (read after `4d02d0e`) |
| --- | --- | --- | --- |
| **Different homes (primary)** | 5 homes, 9 recordings, 40 clips | **0.98476** (0.93822 to 1.000), p = 0.00005 | 0.98476 (0.93823 to 1.000), p = 0.00005 |
| Null mean | 20,000 shuffles | 0.49911 | 0.49911 |
| Same home, other recording | 2 homes | 0.8625, p = 0.00125 | 0.8625, p = 0.00125 |
| Margin 0.25 s, different homes | 5 homes, 11 recordings, 52 clips | 0.9837 (0.9262 to 1.000), p = 0.00005 | 0.9837 (0.9262 to 1.000), p = 0.00005 |
| Margin 0.25 s, same home | 3 homes | 0.8608, p = 0.00065 | 0.8608, p = 0.00065 |
| Handle minus gap level | 5 homes | +0.446 dB (−0.022 to +0.915) | +0.447 dB (−0.023 to +0.917) |
| Handle copy check, all located | 298 handles | 287 inside, 163 above r = 0.999 | 287, 163 |
| Handle copy check, scored clips | 80 handles | 79 inside, 46 above r = 0.999 | 79, 46 |

- Per home, against other homes: 1.000, 0.986, 0.977, 0.972 and 0.989 (homes 1 to 5 here, by
  sorted private code). Within a home: 1.000 and 0.725. Each matches one of #35's homes to five
  decimals, with the same recordings, clips and pieces (#35 numbers homes by amount of data).
- p = 0.00005 is 1/20,001, the smallest value 20,000 shuffles can give.
- As in [#35](2026-12-22-c01-handles-vs-gap-background.md), even the same-home p-values use
  gap shuffles across all homes. They cannot establish discrimination within homes. At the
  0.5 s margin only two homes contribute to that comparison, with just 3! × 3! = 36 possible
  assignments if home is held fixed.

**Checks named in this plan (cannot change the verdict)**

| Check | Different homes | Same home |
| --- | --- | --- |
| 7. Without level (both coefficient-0 values dropped, 24 values) | 0.963 (0.860 to 1.000), p = 0.00005 | 0.8625, p = 0.0013 |
| 8a. Power spectrum divided by 256 | 0.987 (0.947 to 1.000), p = 0.00005 | 0.856, p = 0.0014 |
| 8b. Loud frames on the int16 scale | 0.98476 (0.93822 to 1.000), p = 0.00005; same 57 pieces | 0.8625, p = 0.00125 |

Level is not needed for the match. The two choices #35's text left open do not move the verdict.

**Self-check (same agent, not independent).** A second scoring run gave a byte-identical JSON. A
brute-force recount of the primary accuracy, with explicit loops and direct dot products instead of
the harness's matrix shortcut, gave 0.9847633744855967, equal to the harness.

### Comparison with #35's code, read after `4d02d0e` (exploratory)

After the output was committed, `experiments/c01_handles_gap.py` and the functions it imports from
`c01_handle_control.py` and `cat_call_order.py` were read and compared with the new code.

- **Same choices** on every point the text left open that matters here: Pearson location by FFT
  sums, frames from 80f with no padding, |rfft(·, 256)|² with no rescaling, unnormalised HTK-mel
  weights at bin frequencies, the orthonormal DCT, population SD, scaling on the handles, the
  jackknife and the ≥ observed − 1e-12 rule.
- **Different choices, no effect on counts or accuracies:** #35 computes frame power and level on
  the int16 scale, this run on dBFS with a 1e-9 floor (check 8b shows identical pieces); #35
  excludes frames strictly closer than the margin, this run at or below it.
- **The one numerical difference:** the level differs by 0.001 dB, because this run adds the 1e-9
  floor on the dBFS scale, where it is not negligible for the quietest handles. With the floor
  removed, the same code gives +0.44716 dB, #35's value.
- **Same permutation draws.** Both call `rng.permutation(R)` 20,000 times from
  `default_rng(20261221)`, so the null means agree to five decimals. The p-values are therefore the
  same draws, not a second sample; both sit at the floor of 1/20,001.
- **Not in this plan:** #35 also gave an interval for the same-home stratum at 0.25 s (0.445 to
  1.000) and a level at 0.25 s. #35's "without level" drops only the coefficient-0 mean (0.962,
  0.860 to 1.000); this run drops its SD too (0.963).

### Exploratory, decided after scoring

- **Can #35's next test run?** It asks whether handles pick their own recording over another
  recording of the same cat in the same situation. Of the 36 pairs of eligible recordings, 1
  shares cat and situation (3 share the cat). At the 0.25 s margin, 4 of 55 pairs do. Across all
  30 recordings, 29 of 435 pairs do, but most recordings have fewer than 3 gap pieces. Counts
  only; no score was computed. `--exploratory` prints these counts and the level without the
  floor. It was added after scoring; the scoring output stayed byte-identical.

### Controls and remaining confounds

- **Undocumented code choices (this run's rival): rejected.** New code from the text alone gives
  the same counts and the same accuracies to five decimals. Check 8 shows the two open choices do
  not matter here.
- **A bug in #35's code that inflates the match: not found.** The brute-force recount agrees.
- **Recorder gain only: rejected again.** 0.963 without level.
- **The cat's own sounds near calls (#35's rival 3): not addressed.** This run uses the same rule
  and data, so it inherits that confound unchanged. The independent check's exploratory split of
  the handles leans toward this rival, with overlapping intervals (see
  [Changes after independent check](#changes-after-independent-check-2026-12-23)).
- **Shared author.** Both codes were written by Claude Opus 5.5 agents reading text by the same
  project. The very close match shows that the text fixes the computation. It does not show that
  the design is right.

## Conclusion

#35's background match does not rest on one code path. New code written from #35's frozen plan
text, without its code, gives the same verdict and the same numbers: in 5 CatMeows homes, a clip's
0.4 s handles match the quiet gaps of their own uncut recording over another home's in 98.5% of
swaps (93.8% to 100%). This is a reproduction on the same data, not a replication on new homes. It
does not explain why the same handles failed to see the isolation room within a cat in
[#32](https://github.com/lazarevtill/pets2human/pull/32); the two tests use different references
and contrasts. Nothing here says what a meow means.

**Evidence strength:** strong for the narrow claim that the verdict is computed as the text says;
unchanged (5 homes, one dataset, mostly isolation) for the claim about background itself.

## Limits

- Same data as #35 and T-8. 5 homes, 9 recordings, 40 clips. No fresh-data replication.
- The analyst knew the headline. Both implementations come from the same model family, and the
  plan texts were very detailed, so this tests the code, not independent judgement.
- The permutation draws are the same as #35's, by design of the shared seed and call.
- The gap rule excludes located clips and loud frames only; quiet calls or movement may remain.

## One next discriminating test

#35's own next test, made runnable: at the 0.25 s margin, 4 pairs of eligible recordings share
cat and situation. Freeze a plan that scores, for those pairs only, whether a clip's handles pick
their own recording over the other recording of the same cat in the same situation. If they do,
the handle background is specific to the recording, not to the room or cat. With 4 pairs, the
plan must state in advance what result would count as uninformative.

Added after the independent check: that plan should also name the checker's exploratory split as a
secondary report, not a new verdict. The inner 0.2 s of each handle matched its own recording's
gaps at 0.993 (0.961 to 1.000) and the outer 0.2 s at 0.928 (0.770 to 1.000). Two readings fit:
cat sound near calls, or outer edges of handles that are not exact copies copy the recording less
well (10th-percentile r 0.45 outer against 0.97 inner). Reporting the same split only for handles
with r above 0.999 removes the second reading. If the inner part still matches better there, the
cat-sound rival gains weight.

## Changes after independent check, 2026-12-23

A separate checker agent replayed head `c938954`
([comment](https://github.com/lazarevtill/pets2human/pull/94#issuecomment-7983458900)). Decision:
pass. The scored JSON was byte-identical. It found no leakage (the nearest gap piece is 4,015
samples from any handle, beyond the 4,000-sample margin), no tuning on reserved groups and no
miscounted groups. Using each clip's call core in place of its handles dropped the match to 0.653
(0.070 to 1.000), p = 0.14, so the test can fail. Those checks are the checker's own exploratory
scripts, not part of this PR.

The plan, code, scored JSON, counts and verdict are unchanged. Only records changed:

1. **Pending check.** LOG.md, DISCOVERY_REVIEWS.md, the status line and the handoffs said the
   independent check was pending. They now cite the check.
2. **The checker's exploratory split, named for the next test.** Inner 0.2 s of each handle 0.993
   (0.961 to 1.000), outer 0.2 s 0.928 (0.770 to 1.000). This leans toward the cat-sound rival, but
   the intervals overlap, and outer edges of handles that are not exact copies copy the recording
   less well. Added to the controls list and to the next test, with a way to separate the two
   readings. It is exploratory and changes no verdict.

Rerun after the edits, with the same cache and runtime: the 8 synthetic tests pass; `--audit` is
byte-identical to the first audit; the scoring run again gives SHA-256
`5139880cec067b92d611521d8a9c968b7e974a5f5b7021aab2265a8d1500f8bf`; `--exploratory` gives the same
counts (1 of 36, 4 of 55, 29 of 435) and +0.44716 dB; the full suite passes (496 tests, 1 skipped).

## Reproduce

Download `dataset.zip` and `extras.zip` from [Zenodo record 4008297](https://doi.org/10.5281/zenodo.4008297)
under its terms. No extraction is needed; the harness reads the archives and checks both MD5
values. From the repository root, with Python 3.13, numpy 2.4.6, scipy 1.17.1 and soundfile 0.14.0:

```sh
python -m unittest tests.test_c01_handles_gap_reimpl
OMP_NUM_THREADS=2 python -I experiments/c01_handles_gap_reimpl.py DATASET_ZIP EXTRAS_ZIP --audit
OMP_NUM_THREADS=2 python -I experiments/c01_handles_gap_reimpl.py DATASET_ZIP EXTRAS_ZIP research/runs/2026-12-23-c01-handles-gap-reimpl.json
shasum -a 256 research/runs/2026-12-23-c01-handles-gap-reimpl.json   # 5139880c…
OMP_NUM_THREADS=2 python -I experiments/c01_handles_gap_reimpl.py DATASET_ZIP EXTRAS_ZIP --exploratory
```

The scoring run takes about 50 s on one core. In this loop the archives were the read-only cache
copies `work/cache/S03/dataset.zip` and `work/cache/S03/extras.zip`.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #35](https://github.com/lazarevtill/pets2human/pull/35) (plan commit `4821f57`), grandparent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); location text from
  [PR #8](https://github.com/lazarevtill/pets2human/pull/8). Plan commit `55bdeeb`; harness
  `e4e1b53`; output `4d02d0e`; [PR #94](https://github.com/lazarevtill/pets2human/pull/94).
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  as track owner, data steward, analyst and first self-check, one agent in all four roles. A
  separate cycle 5 checker agent replayed the PR afterwards
  ([independent check](https://github.com/lazarevtill/pets2human/pull/94#issuecomment-7983458900)).
- Output from each role and unresolved responsibility: steward, archive digests, terms basis and
  the counts-only audit; analyst, harness, synthetic test, one scoring run and the comparison with
  #35; self-check, a byte-identical replay and a brute-force recount. The independent check of head
  `c938954` passed on 2026-12-23: byte-identical output, no leakage, no tuning on reserved groups.
  No responsibility is unresolved.
- Independent replay or self-check; separate fresh-data replication if any: this run is an
  independent reimplementation of #35's code path on the same data, plus a self-check by the same
  agent. No fresh data.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). The
  README sentence on how #35 was checked is updated.
