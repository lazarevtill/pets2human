# Run: T-9 · does new code, written from #29's frozen plan alone, reproduce the eight-cat other-homes meow match?

- Status: **proposed** (this commit freezes the plan; nothing has been scored)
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-9 (second cohort); parent
  [PR #29](https://github.com/lazarevtill/pets2human/pull/29) (plan commit `7a4a5d7`), grandparent
  [PR #9](https://github.com/lazarevtill/pets2human/pull/9) (plan commit `ae60694`). This plan
  commit and the PR are added after push.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  as track owner, data steward, analyst and first self-check, one agent; an independent checker
  agent replays afterwards.
- Output from each role and unresolved responsibility: steward, digests, terms and name counts;
  analyst, harness, test and output after this commit; checker pending.
- Independent replay or self-check; separate fresh-data replication if any: this run is itself an
  independent reimplementation of #29's code path on the same data. No fresh data.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
