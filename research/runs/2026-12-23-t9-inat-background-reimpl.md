# Run: does an independent reimplementation reproduce the iNaturalist cat background-observer match from the frozen plan text alone?

## Frozen plan · 2026-12-23

- Status: **supported within scope: reproduced** (plan frozen in `d6f5d09`; harness `dfc41f9`; scored once, result
  committed in `4223a31` before #77's code or JSON was opened; an independent check on 2026-12-23 reproduced it, see
  [Changes after independent check](#changes-after-independent-check--2026-12-23))
- Species and scope: cats; the S88 iNaturalist cat recordings that #77 used. A second, independent build of
  #77's computation on the same recordings. Not a replication on new cats. No claim about meaning, affect or intent.
- Contributor GitHub handle and agent's role: @lazarevtill is the accountable owner. Claude Code (Opus 5.5), one
  agent of loop cycle 4, is track owner for this test, data steward, analyst and first self-check. An independent
  checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: base `9c9343b9d8288508bc0a05d5d735f003b34a85bf`
  (origin/main). Python 3.13.13 in a private venv with NumPy 2.5.5, PyAV 19.1.0 (its bundled FFmpeg 9.1,
  libswresample 7.6.100) and ai-edge-litert 2.5.0, CPU, 2 worker processes. 2026-12-23. Command, once the harness
  exists: `python -I experiments/inat_background_reimpl.py CACHE/inaturalist-cats CACHE/S65 --out OUT.json --workers 2`
- Dataset source, pinned version and permitted use: S88, iNaturalist observations of *Felis catus* (taxon 118552)
  with sounds, [frozen query](https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&created_d2=2026-12-22)
  fetched 2026-12-22 for #77. Each sound keeps its creator's licence: CC0, CC BY, CC BY-NC, CC BY-SA or
  CC BY-NC-SA. S65 YAMNet for LiteRT, revision `fcd63e19`, Apache 2.0, run unchanged.
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: each sound's
  creator, credited through the query link and the private credit list kept with the shared cache (sound ID, licence,
  attribution). [iNaturalist Terms of Use](https://www.inaturalist.org/pages/terms) (2023-07-11). See the
  [S88](../../SOURCES.md#source-ledger) and S65 ledger rows. Changes: decoded, averaged, resampled, gated by S65 and
  reduced in memory to cepstral averages. No source file is redistributed.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: all 419 cached
  sounds, the private `sounds_manifest.tsv` (SHA-256
  `01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e`; every sound's SHA-256 is in it and in the
  cache `MANIFEST.md`), and S65 `yamnet.tflite` (SHA-256
  `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`) with `yamnet_label_list.txt`. Read locally from
  the shared cache, which is not copied. Non-commercial research. Public outputs are counts, accuracies, intervals
  and p-values only. No audio, file name, sound or observation ID, login, place, description, date or per-recording
  value.
- Documented basis for each step and any unresolved gap: the same use as merged #77. All five licences allow this
  non-commercial analysis with credit. The iNaturalist Terms bar only training AI or machine-learning systems for
  commercial purposes; this use is non-commercial and trains nothing. Both source IDs exist already, so no new
  source rows. The reserved IDs S330 to S332 are not used. No gap for this use.
- Labels and meaning: observer account and `observed_on` date are upload metadata. They are not cat identity,
  situation or intent. YAMNet classes are a model's guesses, used only to gate frames.

### Question

#77 ([PR #77](https://github.com/lazarevtill/pets2human/pull/77)) found that quiet background, outside YAMNet's cat
and voice windows, matched iNaturalist cat recordings to the same observer across dates. Pairwise accuracy was
0.770 (0.652 to 0.882) on 20 observers, chance 0.50, p = 0.0001: supported. Its only check so far was a
same-code replay and a recount from the harness's own features.

If the test is rebuilt only from #77's frozen plan text, without #77's code, tests or JSON, does the new build give
the same accuracy and the same verdict?

A match removes implementation error in decoding, gating, framing, cepstra, scaling, near copies and scoring as an
explanation of the 0.770. It does not touch the open rival that quiet cat sound leaks into the background. A
mismatch would qualify or withdraw the README discovery "Web recordings", and #87 and #88, which import #77's
harness.

### Blinding and independence

- Design text used: #77's plan as frozen in `32f8975`
  (`git show 32f8975:research/runs/2026-12-22-ext-inat-background-recorder.md`, 239 lines, SHA-256
  `978472e863c4c4346b5d8494eb7b5e9a6c0800877b6b7bbdbb4665a221671221`). Plus the prose of the merged record's section
  "Two runs: as scored, and after a bug fix": decode to float64; the near-copy step skips windows more than 80 dB
  below the loudest. Definitions that plan cites, as text only: the frozen T-9 plan (`ae60694`, sections
  Measurement and Scaling) for the cepstra and the whitener, and the #77 plan's statement of #21's YAMNet scaling
  and voice classes (checked against the #21 record's prose).
- Not opened before scoring: `experiments/inat_background_recorder*.py` and its requirements file,
  `tests/test_inat_background_recorder.py`, both #77 JSON files, the #77 diff, the rest of the merged #77 record,
  the branch code of #87 and #88, `experiments/cat_identity_one_household.py`, `experiments/cat_identity_check/`,
  the C01 cepstral code, and the YAMNet code of #21, #68 and #76. I read the header of
  `tests/test_puppy_whine_identity.py` for test conventions and #90's frozen plan for the record format only.
- Known before scoring (from the README, LOG.md, SOURCES.md, the task text and the #77 section above):
  0.770 (0.652 to 0.882), 20 observers, 190 pairs, 110 recordings, p = 0.0001, 16 near copies dropped, median gap
  343 days; the as-scored run's 0.771 with 43 near copies; check 1 0.794; check 2 0.884; on 11 observers with both
  arms, background 0.715 and cat frames 0.683; the checker's stricter gate 0.602 on 10 observers; 4 exact copies
  dropped, 2 files undecodable, 224 recordings of 36 observers with 2 or more dates, 75 metric recordings in the
  background scaling and 84 in the vocal scaling; and #87's and #88's headline results on the same harness. So the
  rebuild is blind to code, not to the result.
- Independent of #90 (S02 pants), #82 to #89 and the six blocked drafts. Not D01's collar-microphone work.

### Eligibility and groups (#77's rules)

- One sound file is one recording. Files with the same SHA-256 keep only the lowest sound ID.
- Scored cohort: recordings of observers with recordings on 2 or more distinct `observed_on` dates. Metric
  recordings: all others. They set the scaling only and are never scored.
- A recording enters an arm if it has enough frames of that arm. A block is one observer on one date with at least
  one eligible recording. An observer is scored if it has 2 or more blocks. The two sides of every comparison are on
  different dates.
- Near copies: within each observer of the scored cohort, the loudest 0.25 s of each recording (8 kHz) is compared
  with every recording of that observer from another date by normalized cross-correlation. If the peak exceeds
  0.90, the recording with the higher sound ID is dropped.
- Stop rule: fewer than 10 observers scored in the background arm gives counts only.

### Measurement (#77's rules)

PyAV decodes, averages channels and resamples with FFmpeg's resampler to 8 kHz 16-bit and 16 kHz float. YAMNet runs
on the 16 kHz signal scaled so that its 99.99th percentile of absolute values is 0.9, zero-padded by 7,800 samples
on each side, windows of 15,600 samples centred every 0.2 s. A window is flagged if any class of the cat set (67,
68, 76 to 80) or the voice set (0 to 18 and 24) scores above 0.1. Frames are 200-sample Hann frames every 80
samples at 8 kHz, each assigned to the nearest window centre. Energy is the sum of squares after removing the
recording's mean. Background frame: window not flagged, energy below the recording's 30th percentile; at least
200 frames. Vocal frame (check 3 only): a cat class 76 to 80 above 0.1 and no voice class above 0.1, energy at or
above the 70th percentile; at least 50 frames. Features: T-9's 25 cepstral values. Scaling: T-9's whitener from the
metric recordings of the arm. Block vector: mean of x·W over its recordings.

### Readings fixed before scoring

Where the text leaves a choice, this is my reading. A1 to A18 apply to the primary run.

1. **A1 Integrity.** The run stops unless the manifest's SHA-256 is `01b9f90c…`, every sound file's SHA-256 equals
   its manifest row, and `yamnet.tflite` is `4d8b4a53…`. Only the manifest is read; the observation pages are not
   needed.
2. **A2 Keys.** File `sounds/<sound_file>`; observer `observer_login`; date = first 10 characters of `observed_on`
   as an ISO date, empty means no date; sound ID = integer `sound_id`. Codec = FFmpeg codec name of the first audio
   stream (for example `aac`, `mp3`, `pcm_s16le`); rate = that stream's sample rate. PCM variants count as
   different codecs.
3. **A3 Decoding.** PyAV decodes the first audio stream. FFmpeg converts each decoded frame to planar float64
   (`av.AudioResampler(format="dblp")` at the frame's own layout and rate). Channels are averaged in NumPy. The mono
   float64 signal goes through `av.AudioResampler(format="dbl", layout="mono", rate=R)` for R = 8,000 and 16,000,
   flushed at the end. "16-bit" at 8 kHz: times 32,768, rounded, clipped to −32,768 to 32,767, kept as float64. A
   file that raises a decoding error or yields no samples is undecodable: counted and left out of every cohort.
4. **A4 Cohorts.** Built after exact copies and undecodable files are removed. Recordings without a date go to the
   metric set whoever made them.
5. **A5 YAMNet input.** Gain g = 0.9 / `np.percentile(|x16|, 99.99)` (linear interpolation); g = 1 if that is 0. No
   clipping. Window k is samples 3,200k to 3,200k + 15,599 of the padded signal, for k = 0 to ⌊n16 / 3,200⌋, so its
   centre is at k × 0.2 s. Input as float32; the score row is the model's 521 outputs.
6. **A6 Window flags.** Flagged: any score among classes 67, 68, 76–80, 0–18 and 24 is above 0.1. Cat-only (vocal
   arm): the largest of classes 76–80 is above 0.1 and no voice class is above 0.1.
7. **A7 Frames.** y = x8 − mean(x8). Frame j covers samples 80j to 80j + 199, for j = 0 to ⌊(n8 − 200) / 80⌋. Its
   centre is (80j + 99.5) / 8,000 s; its window is round(centre / 0.2), clipped to the last window (no ties occur).
   Energy is Σy² over the frame, without the Hann window.
8. **A8 Frame rules.** Background: not flagged and energy < `np.percentile(E, 30)` (strict). Vocal: cat-only and
   energy ≥ `np.percentile(E, 70)`. Percentiles over all frames of the recording, linear interpolation.
9. **A9 Cepstra.** Frame values of y times `np.hanning(200)` (symmetric), zero-padded to 256, power |rfft|². Mel bands:
   HTK mel 2595·log10(1 + f / 700); 22 points equally spaced in mel from 100 to 3,800 Hz; band b rises from point b
   to b + 1 and falls to b + 2, linear in Hz on the bin frequencies k · 8,000 / 256, peak 1, not normalized. Natural
   log of (band + 1). Orthonormal DCT-II over the 20 bands, coefficients 0–12. Features: mean over frames of
   coefficients 1–12, then the population SD of 0–12.
10. **A10 Whitener.** Per arm, from the metric recordings eligible in that arm. S = covariance around their overall
    mean (divisor n − 1). s = square roots of its diagonal, R its correlation matrix,
    W = diag(1/s) · (0.5R + 0.5I)^(−1/2), symmetric root from an eigendecomposition. Recording vector x·W.
11. **A11 Near copies.** Run on all decodable recordings of the scored cohort, before arm eligibility. Template: the
    2,000-sample stretch of y with the largest Σy² (any start; the first if tied). Against another recording's y,
    every full 2,000-sample window τ gives r = Σ t_c·s_τ / (‖t_c‖ · √(Σs_τ² − (Σs_τ)² / 2,000)), with t_c the
    template minus its mean. Windows whose centred energy is below 10⁻⁸ of the largest in that recording (80 dB) are
    skipped. Peak = largest signed r. Float64 with NumPy FFTs. Both directions of each pair of recordings on
    different dates of one observer are computed; the pair is flagged if either peak exceeds 0.90. Each flagged pair
    drops its higher sound ID (union over pairs, no order effects). Recordings shorter than 2,000 samples are skipped.
12. **A12 Blocks.** Block vector = mean of its eligible, kept recordings' x·W. Centred on the mean over all scored
    blocks of the arm.
13. **A13 Matches.** For each pair of scored observers i < j, every date pair d < d' of i and e < e' of j. Correct if
    a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i; exact equality counts 0.5. Pair accuracy is the mean of its matches.
    **A** is the unweighted mean over observer pairs.
14. **A14 Bootstrap.** `numpy.random.default_rng(20261222)`. 10,000 draws of `rng.integers(0, n, n)` over the n scored
    observers; multiplicities m; A_b = Σ m_i·m_j·acc_ij / Σ m_i·m_j over distinct observers i < j. Draws with zero
    weight are skipped and counted. 2.5th and 97.5th percentiles.
15. **A15 Null.** Then 9,999 × `rng.permutation(B)` reassign the B scored block vectors to the fixed block slots;
    with the true order, 10,000 orders. p = (1 + number of shuffled A ≥ true A) / 10,000. Checks 1 and 2 use the
    same orders.
16. **A16 Checks.** Check 1: matches with (d − e)(d' − e') < 0, dates as day numbers. Check 2: every recording in the
    four blocks has the same (codec, rate). Check 3: blocks present in both arms; observers with 2 or more such
    blocks; each arm re-centred over these blocks; one set of 9,999 orders shared by both arms. Check 4: centred
    background block vectors; per observer, cosines among its own blocks against cosines between its blocks and
    every other scored observer's blocks; AUC with ties 0.5; mean over observers; interval from 10,000 bootstrap
    means of the observers' AUCs. A check with fewer than 5 observer pairs is not estimable.
17. **A17 RNG order.** Primary bootstrap, primary orders, then bootstraps of checks 1, 2, 3 vocal and 3 background,
    then check 3's orders, then check 4's bootstrap. Sensitivity runs reuse no draws; they report A only.
18. **A18 Stop.** If fewer than 10 observers are scored in the background arm, only counts are reported, and this
    test counts as not reproduced.

### Primary comparison and decision rule

The reimplemented primary matching accuracy A against #77's published 0.770. #77's own rule is applied too:
supported if the bootstrap lower end is above 0.5 and p ≤ 0.05.

- **Reproduced:** |A − 0.770| ≤ 0.02 and #77's rule gives supported.
- **Not reproduced (falsifier):** the lower end is at most 0.5, or |A − 0.770| > 0.05.
- **Partly reproduced:** anything else.

Reported beside it, without changing the verdict: observers (#77: 20), observer pairs (190), recordings scored
(110), near copies dropped (16), exact copies (4), undecodable files (2), scored-cohort recordings and observers
(224, 36), metric recordings per arm (75, 84), check 1 (0.794), check 2 (0.884), check 3 (0.715 against 0.683 on
11 observers) and check 4. After scoring, each difference is traced by diffing against #77's code; that tracing is
exploratory.

**Forecast:** reproduced, with A within 0.01 of 0.770 and 20 ± 1 observers scored.

### Sensitivity to my readings

Fixed now and reported, without changing the verdict. Each gives A only.

- **S1 Largest-group sensitivity:** A with each scored observer's pairs left out in turn (vectors unchanged); the
  range.
- **S2 Mel triangles linear in mel** instead of in Hz (the other common HTK reading); whitener re-estimated, same
  eligibility.
- **S3 Near copies after eligibility:** the near-copy rule applied only among background-eligible recordings.
- **S4 PCM merged:** check 2 with all `pcm_*` codecs counted as one codec.

### Synthetic validation

Before scoring, `tests/test_inat_background_reimpl.py` checks on synthetic data only: the swap test gives about 0.5
without an observer signature and clearly more with one; ties count 0.5; the near-copy peak is about 1 for an
embedded copy and low for independent noise; skipped silent windows cannot produce a large r; the whitener turns its
own metric data into unit-diagonal correlations shrunk halfway; the mel bank and DCT have the planned shapes; and
frame selection follows the percentile and flag rules. These are code checks, not evidence about cats.

### Already inspected

- Before this plan: the column names of the private manifest; the cache's file extensions (m4a 207, mp3 102,
  mpga 8, wav 102); the YAMNet label list (class names at the planned indices); the model's input and output shapes
  (15,600 float32 samples in, 521 scores out). The task scout counted placed observer dates in metadata only.
- No audio sample has been decoded, no YAMNet score and no feature computed by this agent on any recording.

### Known limits

- Same recordings and the same YAMNet model as #77, so this tests the implementation, not the finding on new cats.
- Blind to code but not to the result. Readings A1 to A18 were chosen knowing the target numbers.
- The leaked-cat-sound rival of #77 is untouched.
- Some readings (FFmpeg version, PyAV conversion path, mel triangles) can move features slightly. S2 bounds one of
  them; the others are traced after scoring.

### What this decides

- **Reproduced:** the 0.770 does not rest on #77's code. The README warning stands on two implementations.
- **Not reproduced:** the README discovery and #87 and #88 rest on implementation choices until the difference is
  traced. The README sentence would be qualified or withdrawn.
- **Partly reproduced:** the verdict stands but the number moves; the traced differences say which step matters.

## Additions after the plan commit, before scoring

- **A2 path.** The manifest's `sound_file` column already holds the `sounds/` folder, so the harness reads
  `CACHE/<sound_file>`. Found by a crash on the first file. No reading changed.
- **Extraction-only pass.** `--extract-only` decoded, gated and summarised every file, then printed counts and stopped.
  No block vector was formed and nothing was compared or scored. It gave 4 exact copies, 2 undecodable files
  (`InvalidDataError`), 413 recordings, 224 cohort recordings of 36 observers and 189 metric recordings. These match
  #77's published counts. Nothing was changed after it. Harness and tests were committed in `dfc41f9` before scoring.

## Results, scored once on 2026-12-23

Scored once from harness `dfc41f9` (script SHA-256
`c7796f67bc0e5d29b525ef3cbe999b311c0e8ef26033680f25261063ab7dd108`). After scoring, only the NumPy import was made
optional, so the offline CI without third-party packages can load the module and skip its tests (script SHA-256 now
`89ee390ed91d28df2f8dc940e76228fad096de77f3fe07acd435e8a5f717696d`). A rerun of the head script gave JSON identical
to the committed file apart from the two runtime fields. 1.7 minutes with 2 worker
processes (YAMNet and features 0.8 minutes). Output: [2026-12-23-t9-inat-background-reimpl.json](2026-12-23-t9-inat-background-reimpl.json)
(SHA-256 `4976401b55c5cbc2c4c3bb72d4bcde43d59df8839cbe6466ea3d30e379258ff0`), committed in `4223a31` before #77's
code or JSON was opened.

**Who was scored.** 419 files, 4 exact copies, 2 undecodable, 413 recordings. Scored cohort: 224 recordings of 36
observers. Metric: 189 recordings; 75 set the background scaling and 83 the vocal scaling (#77: 84). Near copies: 1,428
pairs of recordings compared, 27 flagged, 17 recordings dropped (#77: 16). 124 cohort recordings had at least 2.0 s of background.
Scored: 20 observers, 86 blocks, 110 recordings. Blocks per observer: 15, 14, 9, 6, 5, 4, 4, 3, 3, 3 and ten
with 2.

**Primary** (10,000 observer draws, 10,000 orders, seed 20261222):

| | Rebuild | #77 corrected run |
| --- | --- | --- |
| Matching accuracy, chance 0.50 | **0.7704** | 0.7696 |
| 95% observer interval | **0.651 to 0.884** | 0.652 to 0.882 |
| p, one-sided | 0.0001 (smallest possible) | 0.0001 |
| Observers, observer pairs, matches | 20, 190, 30,954 | 20, 190, 30,954 |
| Recordings, blocks | 110, 86 | 110, 86 |
| Near copies dropped | 17 | 16 |

**Decision (frozen rule): reproduced.** |A − 0.770| = 0.0004 ≤ 0.02, and #77's rule gives supported (lower end
0.651 > 0.5, p = 0.0001). The forecast was met: A within 0.01 of 0.770 and 20 observers.

**#77's named checks, recomputed** (cannot change the verdict; p uncorrected; #77's corrected run in brackets):

| Check | Observers, pairs, matches | Accuracy | 95% interval | p |
| --- | --- | --- | --- | --- |
| 1 Discordant dates | 20, 87, 8,316 | 0.795 (0.794) | 0.662 to 0.906 | 0.0001 |
| 2 Same codec and rate | 16, 22, 972 | 0.886 (0.884) | 0.708 to 0.997 | 0.0001 |
| 3 Blocks with both arms: background | 11, 55, 4,290 | 0.716 (0.715) | 0.572 to 0.866 | 0.012 (0.012) |
| 3 Blocks with both arms: cat frames | 11, 55, 4,290 | **0.653 (0.683)** | 0.396 to 0.853 | **0.057 (0.026)** |
| 4 Cosine AUC | 20 | 0.719 (0.719) | 0.620 to 0.810 | – |

In every check, the observer, pair and match counts equal #77's. Two other counts differ, both shown above: 83 vocal
metric recordings (#77: 84) and 17 near copies dropped (#77: 16). Only the cat-frame arm of check 3 moved by more
than 0.002.

**Sensitivity to my readings** (fixed in the plan; A only):

- S1 one observer's pairs left out at a time: 0.749 to 0.809.
- S2 mel triangles linear in mel: 0.772, 20 observers.
- S3 near copies only among background-eligible recordings: 3 dropped, A 0.770 unchanged, 20 observers.
- S4 all PCM codecs counted as one: check 2 gives 0.837 on 31 pairs and 1,007 matches.

## Exploratory, after scoring: diff against #77's code

After `4223a31` I read `experiments/inat_background_recorder.py`, the T-9 functions it imports
(`framed`, `summary`, `whitener`, `correct`) and #77's corrected JSON. Both codes follow the same rules for
eligibility, gating sets, frame rules, cepstra, whitener, blocks, matches, centring and the shuffle p. They differ in
these readings:

| | #77's code | This rebuild |
| --- | --- | --- |
| D1 Decoding | each channel resampled as float32, then averaged | averaged in float64, then resampled |
| D2 16-bit scale | clip to ±1, × 32,767 | × 32,768, then clip |
| D3 YAMNet input | scaled signal clipped to ±1 | not clipped |
| D4 Cepstra | each frame's own mean removed | the recording's mean removed |
| D5 Near copies | float signal; template not centred; cosine against raw window energy | integer signal; Pearson r |
| D6 Bootstrap draws | `multinomial`, shuffles drawn first | `integers`, bootstrap drawn first |
| D7 Ties | gain below 1e-9 | exact zero |

`experiments/inat_background_reimpl_explore.py` reruns this harness with #77's readings switched in. Output:
[exploratory JSON](2026-12-23-t9-inat-background-reimpl-explore.json) (SHA-256
`2fea6fcb4c8889f115a7e6cc593842669718cd5f4d306ad711e47cd8dd79694e`, script SHA-256
`bc6452041f8405eb1f45210f0c5613b4f77216a4ea29903775d1519d62353126`).

| Variant | Near copies | Vocal metric | A | Check 1 | Check 2 | Check 3 background | Check 3 cat frames | Check 4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| As scored | 17 | 83 | 0.7704 | 0.7955 | 0.8860 | 0.7158 | 0.6533 | 0.7192 |
| D1 + D2 | 17 | 84 | 0.7695 | 0.7956 | 0.8860 | 0.7160 | 0.6552 | 0.7184 |
| D3 | 17 | 83 | 0.7705 | 0.7955 | 0.8855 | 0.7165 | 0.6800 | 0.7186 |
| D4 | 17 | 83 | 0.7698 | 0.7945 | 0.8846 | 0.7152 | 0.6529 | 0.7192 |
| D5 on the integer signal | 12 | 83 | 0.7704 | 0.7955 | 0.8860 | 0.7158 | 0.6533 | 0.7192 |
| D1 to D5 and D7 | 12 | 84 | **0.7696** | **0.7939** | **0.8842** | **0.7150** | **0.6828** | **0.7188** |
| #77 corrected JSON | 16 | 84 | 0.7696 | 0.7939 | 0.8842 | 0.715 | 0.6828 | 0.7188 |

With #77's readings switched in, this code gives every point estimate in #77's JSON to 4 decimals. Intervals
were not compared across variants; they also depend on D6.

- **Primary.** D1 and D4 move A by less than 0.001 each. No difference moves it more.
- **Cat frames in check 3.** D3 explains most of the gap (0.653 to 0.680). Clipping YAMNet's input probably changes
  its scores in the loudest windows, where cat frames are taken. This arm rests on few frames and is the most fragile
  number here.
- **Near copies.** Rule as #77 coded it, on its float signal: 16 dropped, all also dropped by this rebuild. This
  rebuild drops one more. The same rule on the 16-bit signal drops 12. None of these differences reaches the score:
  with 17 or 12 drops the score keeps the same 110 recordings and the same A to 16 digits, and S3 (the rule applied
  only among background-eligible recordings) drops 3 and leaves A unchanged.
- **A defect in this rebuild, no effect.** Two cohort recordings have a constant loudest 0.25 s. Their NCC is NaN in
  10 pairs, and Python's `max` let a NaN hide the other direction's peak in 4 pairs. With a NaN guard, 31 pairs are
  flagged instead of 27, and the same 17 recordings are dropped. Every number is unchanged. The scored harness is
  left as it was; reuse it with the guard (`peak_nan_safe` in the exploratory script).

## Interpretation

- Control outcome and plausible remaining confounds: the background arm and #77's checks behave as published. Time
  drift (check 1) and file format (check 2) still do not explain the match. Leaked quiet cat sound in the background
  is untouched: both codes use the same YAMNet gate.
- Conclusion, no stronger than the evidence: a coding error in #77's harness is unlikely to explain its 0.770. New
  code written from the plan text alone gives 0.770 (0.651 to 0.884) on the same 20 observers, and every remaining
  difference is traced to a named reading. The README warning "a replication on such recordings must score its own
  background" now rests on two implementations. #87 and #88 import #77's harness; this rebuild supports that harness
  on cats but did not rerun their analyses. Nothing here says what a cat sound means.
- Evidence strength: strong for computational reproducibility of the background result on the same recordings. Weak
  for check 3's cat-frame arm, which moves by 0.03 and crosses p = 0.05 between two defensible readings. No new
  biological evidence.
- Limits: same recordings, same YAMNet model, same accountable handle and the same agent family as #77. So this is a
  replay by new code, not a replication. My readings were fixed before seeing the code but after knowing the
  published numbers. Both codes follow one plan text, so an error in the plan would not show. 20 observers.
- One next discriminating test (revised on 2026-12-23 after the independent check; the first version could not run,
  see below): compare YAMNet thresholds 0.1 and 0.05 on one fixed set, the 13 observers that keep 2 or more
  background blocks at 0.05. Fix one scaling for both gates and a 10-observer stop rule before scoring. If accuracy
  at 0.05 stays near that at 0.1, leaked quiet cat sound is less likely to carry the match. If it falls toward 0.5,
  it is more likely. Unlike #77's checker's stricter gate (0.602 on 10 observers), this keeps the sample fixed.
  Stricter gates cannot run on these recordings: 5 observers keep 2 or more blocks at 0.02 and 2 at 0.01. The
  checker's exploratory try of this comparison is already known, so on these recordings the test is not blind, and at
  13 observers it may stay inconclusive.

## Changes after independent check · 2026-12-23

A separate checker agent of loop cycle 4 checked head `8d37139`
([comment](https://github.com/lazarevtill/pets2human/pull/92#issuecomment-7982120934)). From a clean worktree it
reproduced the primary result (0.7704, 0.651 to 0.884, p = 0.0001, 20 observers), every count and check, both JSON
files and every digest. It found no leakage, no miscounted groups and no tuning on scored groups. Decision: fix
needed, text only. Nothing in the plan, harness, scored numbers or verdict changed. Its three findings:

1. **The next test could not run.** The record proposed scoring thresholds 0.1, 0.05, 0.02 and 0.01 "on the
   observers that keep 2 or more blocks at 0.01". The checker counted observers that keep 2 or more background
   blocks: 20 at 0.1, 13 at 0.05, 5 at 0.02 and 2 at 0.01; a ±1 s guard band around flagged windows keeps 7. So the
   fixed set at 0.01 is one observer pair, below the 10-observer stop rule. I recounted with this harness's decode,
   gate, frame and near-copy functions (counts only, no accuracy computed; a scratch script, not committed) and got
   the same five numbers. The next test above now compares 0.1 with 0.05 on the 13 observers kept at 0.05, as the
   checker suggested. The checker's exploratory try of it, after seeing the data: 0.750 at 0.1 against 0.632 at 0.05
   with each gate's own whitener, and 0.782 against 0.753 with identity scaling, intervals about 0.42 to 0.95. So the
   scaling choice matters, and the next plan must fix it in advance. These numbers and counts are already inspected
   for any such plan on these recordings.
2. **Wording.** "Every check count matches #77" was too broad. The observer, pair and match counts of every check do
   equal #77's, but the vocal-arm metric count (83 against 84) and the near copies dropped (17 against 16) differ.
   The results now say so, and "Who was scored" shows #77's counts beside them, as the plan promised.
3. **Check status.** The status line, the handoff section, LOG.md and DISCOVERY_REVIEWS.md no longer say the
   independent check is pending; they cite it.

Rerun after these changes: the primary harness gave JSON identical to the committed file apart from the two runtime
fields. `python -m unittest discover -s tests` passes with the shared venv (501 tests, 2 skipped) and with a bare
Python 3.13 (477 tests). The exploratory script was not rerun; no code changed, and the checker's rerun matched its
committed JSON.

## Reproduction

From a clean worktree at this PR's head, with the shared cache `$C` (S88 `inaturalist-cats/` and S65 `S65/`;
digests above and in the cache `MANIFEST.md`):

```sh
uv venv --python 3.13 env && uv pip install --python env/bin/python -r experiments/inat_background_reimpl_requirements.txt
env/bin/python -m unittest tests.test_inat_background_reimpl -v
OMP_NUM_THREADS=2 nice -n 10 env/bin/python -I experiments/inat_background_reimpl.py \
  "$C/inaturalist-cats" "$C/S65" --out primary.json --workers 2
OMP_NUM_THREADS=2 nice -n 10 env/bin/python -I experiments/inat_background_reimpl_explore.py \
  "$C/inaturalist-cats" "$C/S65" --out explore.json
```

`primary.json` should equal the committed JSON apart from the two runtime fields. The exploratory run takes about
15 minutes. `$C` is the shared, read-only data cache of the loop, outside Git.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-9 (web-recording background). Parent: PR #77,
  merged, plan `32f8975`. This test: plan `d6f5d09`, harness `dfc41f9`, primary result `4223a31`,
  [PR #92](https://github.com/lazarevtill/pets2human/pull/92).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5), one agent of loop cycle 4, in the owner,
  steward, analyst and first self-check roles, for @lazarevtill. The rebuild is independent of #77's code, not of
  its agent family. Independent checker: a separate agent of loop cycle 4, on 2026-12-23, at head `8d37139`.
- Output from each role and unresolved responsibility: steward, the digests and terms above; analyst, the harness,
  tests and both JSON files; self-check, the extraction-only count match, the synthetic tests and the exploratory
  diff; checker, a clean-worktree replay and the three text fixes above. Unresolved: none for this test.
- Independent replay or self-check; separate fresh-data replication if any: an independent replay on 2026-12-23
  reproduced every number. No fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: [log](../../LOG.md),
  [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
