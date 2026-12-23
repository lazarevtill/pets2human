# Run: T-9 · does new code, written from #29's frozen plan alone, reproduce the eight-cat other-homes meow match?

- Status: **reproduced** under the frozen rule (#29's counts, numbers and verdict "supported within
  scope"). Both edge-summary checks (S1, S3) give "cat plus home" instead, by small margins. No
  edge-only score significantly exceeded chance. The plan below was frozen at `07fab38` before any code or score; results
  start at [Results](#results--2026-12-23). Wording fixed after the independent check, numbers
  unchanged (see [Changes after independent check](#changes-after-independent-check-2026-12-23)).
- Species and scope: cats; CatMeows 1.0.2 only; the 8 cats outside the ten-cat home that #29
  scored. An independent reimplementation of [PR #29](https://github.com/lazarevtill/pets2human/pull/29)
  on the same data, not new data.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-check, one agent in all
  four roles. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: base `9c9343b` (origin/main); Python 3.13.13,
  numpy 2.4.6, scipy 1.17.1, soundfile 0.14.0; 2026-12-23;
  `python -I experiments/t9_other_homes_reimpl.py DATASET_ZIP OUT.json` (written after this commit)
- Dataset source, pinned version and permitted use: CatMeows 1.0.2,
  [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip`, 8,861,099 bytes,
  MD5 `b5fa911bcd6514e39dfef6876f747df4`, SHA-256
  `214000280e6ef33b10e39ef063ccc1f2f83d789ab57f2a5d111da63b06f659ae`. Both digests checked on
  2026-12-23 against the values #29 and the shared cache record. `extras.zip` is not used. The
  Zenodo record states CC BY-NC 4.0; the dataset paper says CC BY 4.0. This run follows the
  stricter record ([S03](../../SOURCES.md#s03-catmeows)).
- Creator, collection and annotation credits, source and terms links, changes: Luca Andrea Ludovico,
  Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello (S03),
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The clips, their cutting and the
  situation, cat, breed, sex, owner and session codes are theirs. Requested citation: Ludovico et
  al., [CatMeows: A Publicly-Available Dataset of Cat Vocalizations](https://doi.org/10.1007/978-3-030-67835-7_20), 2021.
  Changes: audio read locally inside the archive, reduced to features, then to aggregate scores.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  the 440 WAVs in `dataset/` of `dataset.zip` (439 admitted): 187 clips of the metric cats for
  scaling and 213 clips of the test cats for scoring. Read inside the archive, no extraction.
  Non-commercial research. No new recordings, no animal contact, no playback. Published: counts,
  accuracies, intervals and p-values overall and per numbered cat, and original code. Not
  published: audio, file names, cat or owner codes, features, per-clip or per-block output.
- Documented basis for each step and any unresolved gap: the recorded S03 decision allows this
  non-commercial analysis with credit. It is the same use #9 and #29 made of the same archive. No
  new source ID is needed; the reserved IDs S353, S354 and S355 stay unused. No gap known.
- Labels and meaning: situation (brushing, food, isolation) and session number are the authors'
  recording metadata, not vocal events or intents. Cat identity is the authors' cat code. A match
  says which recording belongs to which cat. It says nothing about what a meow means.

## How the plan was read (blinding)

The new code is written from two texts only, taken from the repository and saved in a private
scratch folder:

```sh
git show 7a4a5d7:research/runs/2026-12-22-t9-identity-other-homes.md > "$S/plan29.md"     # #29 plan commit, whole file (no Results yet)
git show ae60694:research/runs/2026-12-21-cat-identity-one-household.md > "$S/plan_t9.md"  # T-9 plan commit, whole file (no Results yet)
shasum -a 256 "$S"/*.md
# 016c20c92965507c866d8bfceca60124d5ed31a966b2d7987d6bf9059740da47  plan29.md
# 9a4aacdb93a577230cf188b2d764cd34604aaa4d46deb1fd71012570cc042854  plan_t9.md
```

**Not opened before this run's output is committed:** `experiments/cat_identity_one_household.py`,
`experiments/cat_identity_other_homes.py`, the folder `experiments/cat_identity_check/`, their
tests (`tests/test_cat_identity_one_household.py`, `tests/test_cat_identity_other_homes.py`),
#29's JSON, the Results and later sections of #29's and T-9's records, and T-9's pinned
requirements file. The new code imports none of them. T-9's `pitch()` is named in its text but was
not read, so the pitch arm below uses this plan's own tracker.

**Not blind to the target.** The task text gave #29's headline: vocal 0.788 (0.49 to 1.00),
handles 0.443, Δ 0.344 (0.012 to 0.677), p 0.00025, verdict "supported within scope". It also said
that T-9's independent replay found three unstated harness choices (interval clipping, centroid
averaging, tie order), without their values. The PR list showed #29's title ("yes, for these eight
cats"). The SOURCES.md use-log row of #29 (counts only) was seen while checking S03. The scout that
proposed this test had read #29's whole record, JSON and per-cat values; this agent has not.

**Other text read.** The frozen plan of [PR #94](https://github.com/lazarevtill/pets2human/pull/94)
(commit `55bdeeb`), for format. It spells out C01's feature text, which T-9's text points to
("as in C01"). The feature details below follow T-9's text; where T-9's text is silent, they follow
#94's reading of C01's text, which is named as such.

## Question

[PR #29](https://github.com/lazarevtill/pets2human/pull/29) swapped T-9's cohorts: the ten-cat
home set the scaling and the 8 CatMeows cats that live in other homes were scored. It found that
these cats could be matched across session numbers by their meows (0.788) better than by the edges
of the same clips (0.443), and called it "supported within scope". The README discovery
"eight cats in eight other CatMeows homes gave 79% with meows and 44% with surrounding audio" rests
on it. Its Δ interval starts at 0.012, and its only check was a rerun of the same code.

**Can new code, written only from #29's and T-9's frozen plan texts, reproduce #29's counts,
accuracies and verdict?**

**Claim under test:** #29's verdict does not depend on undocumented choices in its code.

## Eligibility (from #29's plan, with every unstated detail fixed here)

1. **Archive.** The harness checks the SHA-256 above and stops otherwise. It needs exactly 440 WAVs
   under `dataset/`. Each is mono, 16-bit PCM, 8,000 Hz, or the run stops. Audio is read as int16
   values held in float64.
2. **Names.** Fields: situation, cat, breed, sex, owner, and a final code of session digit plus a
   two-digit counter. The **session number** is the first digit of the final code (4 stays).
   A cat's **home** is its most common owner code. A clip whose owner code differs from its cat's
   majority is a filename error and is dropped. A tie stops the run. Expected: 439 clips, 21 cats,
   11 homes.
3. **Metric cats:** the cats of the home with the most cats; a tie stops the run. Expected: 10
   cats, 187 clips. Never scored.
4. **Test cats:** every cat outside that home whose clips cover at least two session numbers.
   Expected: 8 cats in 8 homes, 213 clips, 7 female and 1 male; clips per cat 54, 48, 27, 27, 26,
   21, 5, 5; session numbers per cat 2, 2, 3, 3, 3, 3, 3, 4. Not used: 3 cats with 5, 14 and 20
   clips. Fewer than 5 test cats stops the run.
5. **Numbering.** Test cats are numbered T01 to T08 by clip count, largest first; a tie is broken
   by the private cat code in sorted order.
6. **Blocks and cells.** A block is one cat, one situation and one session number (expected 47). A
   cell is one situation and one session number. Expected blocks per cell for sessions 1, 2, 3
   (and 4): brushing 6, 6, 6; food 5, 5, 4; isolation 4, 7, 3, 1.

## Measurement

- **Segments.** Vocal: samples 4,000 to n − 4,000 (0.5 s to 0.5 s before the end). Handles: the
  first 3,200 and the last 3,200 samples. A vocal segment shorter than 200 samples stops the run.
- **`summary(segments)`** (T-9's text; framing and band details from #94's reading of C01): each
  segment's mean is removed; 200-sample symmetric Hann frames (`numpy.hanning(200)`) every 80
  samples, no padding, frame f covers samples 80f to 80f + 199 of its segment; power spectrum
  |rfft(frame, 256)|² of the integer-valued samples, not rescaled; 20 triangular HTK-mel bands
  (mel = 2595·log10(1 + f/700), 22 points evenly spaced in mel from 100 to 3,800 Hz, band b peaks
  at point b + 1 with weight 1 and is 0 at points b and b + 2, linear in Hz between, evaluated at
  the bin frequencies k·8000/256, no area normalisation); ln(band + 1); orthonormal DCT-II
  (`scipy.fft.dct`, `norm="ortho"`), coefficients 0 to 12; frames of all segments pooled. Output:
  mean over frames of coefficients 1 to 12 and population SD of coefficients 0 to 12, 25 values.
- **Vocal arm:** `summary([vocal])` plus ln(clip duration in seconds, n / 8000), 26 values.
- **Handles arm:** `summary([first 3,200, last 3,200])`, 25 values.
- **Pitch arm (secondary):** this plan's own autocorrelation tracker after Boersma (1993), because
  T-9's `pitch()` was not read. On the mean-removed vocal segment: 240-sample frames (three periods
  of 100 Hz) every 80 samples, no padding, `numpy.hanning(240)`; r(τ) is the frame's
  autocorrelation divided by its value at 0, divided by the window's normalised autocorrelation;
  lags 6 to 80 samples (1,333 to 100 Hz); the best lag is the largest r, refined by a parabola
  through its neighbours when both exist; F0 = 8000 / lag. A frame is voiced if r ≥ 0.45 and its
  energy is above 0. Features: median log2 F0 over voiced frames; 90th minus 10th percentile
  (`numpy.percentile`, linear); mean log2 F0 of the last third of the voiced frames minus the first
  third (thirds by position in the time-ordered voiced list: index < m/3 and index ≥ 2m/3; 0 if
  m < 3); ln(clip duration). A clip with no voiced frame uses all its frames, voiced or not; a clip
  with no frame stops the pitch arm. Both counts are reported.
- **Scaling, from the metric cats only, separately per arm.** Subtract each metric cat's mean
  from its clips' features; S = summed cross-products / (187 − 10). With s the square roots of S's
  diagonal and R its correlation matrix, W = diag(1/s) · (0.5 R + 0.5 I)^(−1/2), the symmetric
  root from an eigendecomposition. A clip's row is x·W, with x its raw feature row. A block vector
  is the mean over its clips of x·W. Nothing is fitted on the test cats; nothing is tuned.

## Comparison, baseline and metric

- **Swap rule** (primary metric). For each unordered pair of test cats i, j and each unordered
  pair of cells u, v with different session numbers where both cats have a block in both cells
  (u the earlier cell in sorted situation-and-session order), with a the block vectors in u and b
  those in v: the match scores 1 if `a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i`, 0.5 if both sides are
  exactly equal, else 0. Expected: **128 matches from 24 pairs of cats, covering all 8 cats.**
- **Matching accuracy:** the mean of the matches within each pair of cats, then the mean over pairs.
  Chance is 0.5.
- **Δ:** vocal accuracy minus handles accuracy, on the same matches.
- **Baselines:** chance 0.5 and the handles arm (the background control).
- **Comparison:** this reimplementation's values against #29's published ones.

## Grouped split, null, interval and seed

- **Grouping.** Nothing is trained, so there is no train or test set. The metric cats (one home)
  set the scaling; the test cats (eight other homes) are scored; no cat or home is on both sides.
  Every match compares blocks from two different session numbers. The interval resamples cats.
- **Null.** One `numpy.random.default_rng(20261221)`. Order 0 is the true labelling. For orders 1
  to 19,999, and for each cell in sorted situation-and-session order, `rng.permutation(n_cell)`
  reassigns the cell's block vectors among its cats (the cat at sorted position p takes block
  perm[p]). The same orders serve every arm, every check and the secondary subset. One-sided
  p = (number of orders, the true one included, scoring at least the true value − 1e-12) / 20,000.
  p1 for vocal accuracy, p2 for Δ, **p = max(p1, p2)**. Handles and pitch get their own p from the
  same orders.
- **Interval.** Leave one test cat out: drop every pair that includes it and recompute the
  accuracy (scaling unchanged). SE = sqrt((n − 1)/n · Σ(θ₋c − mean θ₋)²), n = 8. 95% interval
  = full estimate ± t(0.975, 7)·SE, clipped to [0, 1] for accuracies and [−1, 1] for Δ.

## Pre-score audit (from #29's plan)

The loudest 0.25 s (2,000 samples) of each test clip, the window with the largest sum of squared
mean-removed samples (first maximum), is searched in every test clip of another session number
that has at least 2,000 samples: Pearson r with every window of that length (each window centred
on its own mean), from FFT sums; the maximum over lags. If any r exceeds 0.90, the run stops before
scoring and reports the count; the question is then blocked by data. The number of comparisons is
reported.

## Decision rule (#29's, unchanged)

- *Supported within scope:* p ≤ 0.01 **and** the Δ interval lies above 0.
- *Contradicted:* p > 0.05 **and** either the vocal interval's upper end is below 0.75 or the
  Δ interval's upper end is below 0.
- *Inconclusive:* anything else.
- *Wording:* if vocal p ≤ 0.01 while the Δ interval reaches 0 or below, the finding is "cat plus
  home". If supported but the pitch arm has vocal p > 0.05, "cat plus headset or home".
- Handles with p ≤ 0.05 are reported as background that identifies cat and home together.

## Frozen reproduction rule and falsifier

- **Reproduced:** every count below equals #29's, vocal accuracy is within ±0.02 of 0.788,
  handles accuracy within ±0.02 of 0.443, Δ within ±0.03 of 0.344, **and** this run's verdict under
  #29's rule is "supported within scope".
- **Verdict reproduced, numbers not:** counts and verdict match, but at least one value is outside
  its tolerance.
- **Not reproduced (falsifier):** any count differs, or the verdict differs.
- **Blocked:** the pre-score audit finds shared audio, or the archive check fails. Nothing scored.
- **Counts:** 439 clips, 21 cats, 11 homes; 10 metric cats, 187 clips; 8 test cats in 8 homes,
  213 clips, 7 female and 1 male, clips 54, 48, 27, 27, 26, 21, 5, 5, session numbers 2, 2, 3, 3,
  3, 3, 3, 4; 3 unused cats with 5, 14 and 20 clips; 47 blocks; the ten cells' block counts above;
  128 matches, 24 pairs, 8 cats; 74 matches, 22 pairs, 8 cats in the other-situation subset.
- Every numeric gap is traced to a named ambiguity below and reported. Nothing is tuned toward
  #29's values. #29's intervals (0.49 to 1.00; 0.012 to 0.677) and p (0.00025) are compared and
  reported; they enter the rule only through the verdict.

**Forecast:** the counts reproduce and the vocal and handles accuracies land within tolerance.
The Δ interval's lower end is close to 0, so under some defensible choice in the checks below it
may reach 0, which would turn #29's wording into "cat plus home".

## Named ambiguities and checks, fixed before scoring

These cannot change the reproduction verdict. Each check is reported with its own accuracies,
p-values from the same orders, intervals and verdict under #29's rule.

| ID | Unstated detail | Primary choice | Check |
| --- | --- | --- | --- |
| A1 | How the two handles combine | Two segments, each mean-removed, frames pooled | S1: one concatenated 6,400-sample segment |
| A2 | Whose duration enters ln duration | Whole clip | S2: the vocal segment |
| A3 | Scale of the power spectrum before ln(band + 1) | Squared rfft magnitude of integer samples | S3: divided by 256 |
| A4 | Centre of the jackknife interval | Full-sample estimate | S4: bias-corrected n·θ − (n − 1)·mean θ₋ (intervals only) |
| A5 | The permutation draw sequence | As above | None; p differs from #29's by draw noise (SE about 0.0001 at p = 0.00025) |
| A6 | Pitch tracker settings | As above | None; affects the pitch arm only |
| A7 | Partial last frame | Dropped | None |
| A8 | Tie comparison | Both sides compared exactly as written | None |

## Also reported, whatever they show (from #29's plan)

1. **Other session and other situation:** the matches where u and v differ in situation.
2. **Pitch and duration** as the vocal arm, against the same handles, on the primary matches.
3. Per numbered cat: vocal and handles accuracy over the pairs that include it, and the range of
   the leave-one-cat-out estimates. The handles p-value and the null means.

## Process and stop rule

1. Write the harness and a synthetic test. Run `--audit`: archive digest, WAV headers, name counts
   and durations; no feature or similarity.
2. If the audit counts differ from #29's, only code that does not do what this plan says may be
   fixed. No rule is changed to move a count toward #29's. Every change after the audit is listed.
3. Run the pre-score audit, then score once, at most 2 processes, a few minutes. Commit the output.
4. Only then may #29's JSON and code be opened, to trace any gap to its cause. Anything decided
   after that is exploratory and labelled so.

## Competing explanations

| Explanation | Reimplementation result |
| --- | --- |
| #29's verdict holds and its text is complete enough | reproduced, values close |
| #29's verdict hangs on an unstated choice | not reproduced, or supported only under some of S1 to S4 |
| #29's code has a bug that favours the meow | Δ well below 0.344, or verdict "cat plus home" |
| The text misstates the cohort or matches | counts differ |

## Data already inspected before freezing

- The two plan texts above (hashes), #94's plan text, and #29's headline from the task text.
- The archive's MD5 and SHA-256; the 440 entry names; counts of name-field shapes (situation,
  breed, sex, final-code length). No audio, WAV header, duration or feature has been read.
- **No feature, similarity, match or score has been computed in this run.**

## Known limits before scoring

- Same data and the same project's texts as #29: this tests the code path and the text, not the
  finding on new cats.
- 8 cats, two with 5 clips; the leave-one-cat-out interval is wide.
- The agent knew the target numbers.
- The pitch arm cannot reproduce T-9's tracker, so it is a check of the idea, not of #29's numbers.

## Results · 2026-12-23

Scored once at commit `7944e37` (harness, test and output committed together, #29's code and JSON
still unopened). Runtime about 20 s, one process. Output:
[2026-12-23-t9-other-homes-reimpl.json](2026-12-23-t9-other-homes-reimpl.json), SHA-256
`876703bcba6697e4dec168f632acaad206a22b64398982e67e063c2f1b8a7616`.

**Audit.** Every count matched #29's on the first audit run, so no code or rule changed after it:
439 clips, 21 cats, 11 homes; 10 metric cats with 187 clips; 8 test cats in 8 homes, 213 clips,
7 female and 1 male, clips 54, 48, 27, 27, 26, 21, 5, 5, session numbers 2, 2, 3, 3, 3, 3, 3, 4;
3 unused cats (5, 14 and 20 clips); 47 blocks with the planned cell counts; 128 matches, 24 pairs,
8 cats; 74 matches, 22 pairs, 8 cats in the other-situation subset. Clips last 1.09 to 4.00 s.
WAV headers all mono 16-bit 8 kHz.

**Pre-score audit.** 30,206 comparisons, none above r = 0.90 (highest 0.651). Scoring went ahead.

**Primary (128 matches, 24 pairs, 8 cats).**

| Arm | Accuracy | 95% interval | One-sided p | #29 published |
| --- | --- | --- | --- | --- |
| Vocal | 0.788 | 0.492 to 1.000 | 0.00005 | 0.788 (0.49 to 1.00) |
| Handles | 0.443 | 0.121 to 0.766 | 0.772 | 0.443 |
| Vocal minus handles (Δ) | 0.344 | 0.012 to 0.677 | 0.00045 | 0.344 (0.012 to 0.677) |

p = max(0.00005, 0.00045) = **0.00045** (#29: 0.00025). Verdict under #29's rule: **supported
within scope**, no wording limit. Gaps to the published values: vocal −0.0002, handles +0.0005,
Δ +0.0004, all within tolerance. **Reproduction rule: reproduced.** The p gap is draw noise
(A5): 9 rather than 5 of 20,000 orders reached the true Δ. Null means: vocal 0.500, handles 0.500.
Leaving one cat out, vocal ranges 0.708 to 0.864, handles 0.342 to 0.534, Δ 0.261 to 0.413.
The handles alone did not significantly exceed chance (p = 0.77). Their interval includes 0.766.

**Also reported (uncorrected p).**

1. Other session and other situation (74 matches, 22 pairs, 8 cats): vocal 0.846 (0.629 to
   1.000), p 0.00015; handles 0.360; Δ 0.486 (0.087 to 0.885), p 0.0001. Supported under the rule.
2. Pitch and duration as the vocal arm (this run's own tracker): 0.813 (0.559 to 1.000), p 0.00005;
   minus handles 0.370 (0.044 to 0.695), p 0.00055. Vocal p ≤ 0.05, so the "headset" wording limit
   does not apply. No clip needed the all-frames fallback.
3. Per numbered cat (pairs, vocal, handles): T01 7, 0.683, 0.504; T02 4, 1.000, 0.950; T03 7,
   0.982, 0.436; T04 7, 0.815, 0.409; T05 7, 0.754, 0.392; T06 6, 0.696, 0.522; T07 5, 0.900, 0.333;
   T08 5, 0.500, 0.100.

**Named checks (fixed before scoring).** The vocal arm is 0.788, p 0.00005 in all four.

| Check | Handles | Δ (95% interval) | p | Verdict under #29's rule |
| --- | --- | --- | --- | --- |
| Primary | 0.443 | 0.344 (0.012 to 0.677) | 0.00045 | supported within scope |
| S1 handles as one joined segment | 0.458 | 0.330 (−0.019 to 0.678) | 0.0006 | inconclusive, "cat plus home" |
| S2 duration of the vocal segment | 0.443 | 0.344 (0.012 to 0.677) | 0.00045 | supported within scope |
| S3 power divided by 256 | 0.493 | 0.295 (−0.055 to 0.644) | 0.00245 | inconclusive, "cat plus home" |
| S4 bias-corrected jackknife | 0.443 | 0.344 (0.016 to 0.681) | 0.00045 | supported within scope |

The meow arm does not move. The handles arm does: joining the two edges, or raising the floor of
ln(band + 1) relative to the spectrum, moves handles toward 0.5 and Δ's lower end below 0. The
handles sit near the recorder's codec floor (C01), so the +1 in ln(band + 1) decides how much of
their quiet bands the features keep. In every check the handles stay at chance (p 0.53 to 0.77),
every leave-one-cat-out Δ is 0.19 or above, and Δ's p is 0.0025 or below (values from the JSON
above; added after the independent check).

## Exploratory, after the output was committed

Labelled exploratory: decided and done after seeing the results.

- **Trace to #29's code and JSON** (plan step 4). #29's JSON and the `summary` and feature lines of
  `experiments/cat_identity_one_household.py` were opened after `7944e37` was pushed. #29's code
  pools the frames of the two separately mean-removed edges (this run's A1 choice) and uses the
  unscaled squared magnitude of the integer samples (A3). It takes the duration of the vocal
  segment (S2 here), which leaves the true-order result unchanged. Every estimate, interval,
  leave-one-cat-out range and per-cat value in the primary and other-situation results, and the
  audit's 30,206 comparisons, equal #29's JSON to the five decimals it reports. Only the p-values
  differ: Δ 0.00045 against 0.00025, handles 0.772 against 0.777, from different permutation draws.
  #29's own pitch tracker gave 0.838 and Δ 0.395 (−0.045 to 0.835); this run's tracker gives 0.813
  and 0.370 (0.044 to 0.695). Neither triggers the headset limit.
- **A reading of the published numbers.** The vocal interval itself starts at 0.492, below chance.
  Δ's interval clears 0 partly because the handles score below chance (0.443, not significant).
  With handles at exactly 0.5, the margin's lower end would be about −0.008. No new test was run.
- **Self-check.** A second run gave a byte-identical JSON. The synthetic test passes, and the full
  suite (`python -m unittest discover -s tests`) passes.

## Conclusion, evidence and limits

- **Conclusion, no stronger than the evidence:** #29's text is complete enough: new code written
  from it alone gives #29's counts, numbers and verdict. The eight cats are matched across sessions
  by their meows under every check (0.788, p 0.00005). The lower confidence bound for Δ
  is only 0.012. The verdict holds under the most literal reading of T-9's text ("subtract each
  segment's mean", "power spectrum of integer samples"), which is also what #29's code does. It
  fails by small margins under the two less literal edge summaries tested: edges joined into one
  segment (S1, Δ's lower end −0.019) and power divided by 256 (S3, −0.055). #29's rule then says
  "cat plus home". That label follows from a wide eight-cat t interval. Every leave-one-cat-out
  Δ stays at 0.19 or above and Δ's p stays at 0.0025 or below. No edge-only score significantly
  exceeded chance (p 0.53 to 0.77). These results neither establish nor exclude home cues.
- **Evidence strength:** strong for the code path (an independent rebuild matches to five
  decimals). Moderate for the fragility of the margin over background (two pre-named checks, one
  dataset, 8 cats). Nothing here bears on what a meow means.
- **Limits:** same data and the same project's texts as #29; not a replication on new cats. The
  analyst knew the headline. S1 to S3 are three of many possible choices; S1 is a less literal
  reading of "subtract each segment's mean" and S3 of "power spectrum of integer samples". p-values
  are Monte Carlo. 8 cats, two with 5
  clips; T02's handles (0.950) and T08's (0.100) pull the handles interval wide. The handles are a
  weak background control (#32), so a margin over them is weak evidence of a voice either way.
- **Proposed discovery impact:** qualifies the README sentence on the eight other-home cats: the
  numbers reproduce, but the lower bound of the lead over surrounding audio is near zero and
  changes sign under two less literal summaries of the edges. Home cues remain possible.
- **One next discriminating test:** a floor sweep of the background arm, frozen in advance. On the
  same 128 matches, score the handles with ln(band + c), with c set beforehand from the metric cats'
  handle band energies (for example their 1st, 10th and 50th percentiles), and the vocal arm
  unchanged. If Δ's lower end stays above 0 at every floor, the current wording holds. If it falls
  below 0 where the handles carry the most identity, the README should say "cat plus home".

## Reproduce

From a clean worktree at this PR's head, with the archive above (SHA-256 checked by the harness):

```sh
OMP_NUM_THREADS=2 python -I experiments/t9_other_homes_reimpl.py DATASET_ZIP OUT.json --audit   # counts only
OMP_NUM_THREADS=2 python -I experiments/t9_other_homes_reimpl.py DATASET_ZIP OUT.json           # about 20 s
shasum -a 256 OUT.json   # 876703bcba6697e4dec168f632acaad206a22b64398982e67e063c2f1b8a7616
python -m unittest tests.test_t9_other_homes_reimpl
```

Python 3.13.13, numpy 2.4.6, scipy 1.17.1, soundfile 0.14.0. The archive is read in place; no
scratch copy of audio is made.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-9 (second cohort); parent
  [PR #29](https://github.com/lazarevtill/pets2human/pull/29) (plan commit `7a4a5d7`), grandparent
  [PR #9](https://github.com/lazarevtill/pets2human/pull/9) (plan commit `ae60694`). Plan commit
  `07fab38`; scored output `7944e37`;
  [PR #96](https://github.com/lazarevtill/pets2human/pull/96).
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  as track owner, data steward, analyst and first self-check, one agent; an independent checker
  agent replays afterwards.
- Output from each role and unresolved responsibility: steward, digests, terms and name counts;
  analyst, harness, synthetic test, scored JSON and this record; self-check, byte-identical replay
  and the post-commit trace to #29's JSON. The [independent check](https://github.com/lazarevtill/pets2human/pull/96#issuecomment-7984783949) of
  `2070075` reran everything to a byte-identical JSON and asked for five record fixes, made below.
- Independent replay or self-check; separate fresh-data replication if any: this run is itself an
  independent reimplementation of #29's code path on the same data, by an agent that did not read
  #29's code before scoring. No fresh data.
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log),
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md); README sentence on the eight other-home cats
  qualified.

## Changes after independent check (2026-12-23)

An [independent check](https://github.com/lazarevtill/pets2human/pull/96#issuecomment-7984783949) of head `2070075` ran the harness from a fresh
worktree and got a byte-identical JSON (SHA-256 `876703bc…7616`). It matched every count, the audit,
all four checks, and #29's JSON to five decimals. It found no rule changed after scoring. It asked for
five fixes. None changes a number, a verdict or the frozen plan. After the fixes the harness was
rerun and gave the same JSON hash, and the unit test and the full suite pass.

1. **LOG row.** The #96 row had 4 cells in a 6-column table. It now has the Sources cell (S03) and
   the Next step cell. The next step moved out of the result cell.
2. **"Two of three."** The README and the conclusion said "two of three" plausible summaries of the
   edges or surrounding audio. Only two edge summaries were tested, S1 and S3. S2 changes the meow's
   duration, not the edges. They now say "both other edge summaries tested". LOG, DISCOVERY_REVIEWS,
   the Status line and the PR body say the same.
3. **The gap in the text.** The conclusion said "nothing in the text explains them". T-9's text says
   "subtract each segment's mean" and "power spectrum of integer samples", and both support #29's
   choices. The record admitted the less literal reading only for S3. The conclusion and limits now
   say: the verdict holds under the most literal reading and fails by small margins (−0.019 and
   −0.055) under two less literal ones.
4. **What "cat plus home" means here.** No edge-only score significantly exceeded chance (p 0.53
   to 0.77), every leave-one-cat-out Δ stays at 0.19 or above, and Δ's p stays at 0.0025 or below.
   So "cat plus home" is the rule's label for a wide eight-cat t interval. It is not evidence that
   home sound identifies the cats. The Results, the conclusion, the README, LOG and DISCOVERY_REVIEWS
   now say so. These values were read from the committed JSON. Nothing new was computed.
5. **Ready while the check was pending.** The PR was marked ready while this record said
   "independent check pending". The handoff now cites the check.

The checker also tested a rival, exploratory and not rerun here: without ln(duration), vocal is
0.785 (0.499 to 1.000) and Δ 0.341 (0.006 to 0.677); duration alone gives 0.537, p 0.30. So clip
length does not carry the vocal match.
