# Run: C01 · do meows beat their own background on unseen households?

- Status: **inconclusive** (plan frozen in `9e4c0ad`, scored once)
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for
  food, isolation in an unfamiliar place)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; a separately started agent checks the result
- Date: 2026-12-21. Runtime: Python 3.13, [pinned packages](../../experiments/c01_requirements.txt)
- Command: `python -m experiments.c01_handle_control WAV_DIR --predictions PRIVATE.csv`

## Plan, frozen before any model was fitted to real audio

**Question.** On households the model has never heard, does the meow predict the recorded
situation better than (a) the label prior and (b) the non-vocal audio around the same meow?

**Why it is testable.** The [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20)
says each clip keeps 0.5 s before and after the vocalization, about 1 s of "only background
noise". That gives the matched background control the [C01 theory](../../theories/current/cat-context.md)
asks for, clip by clip. Situation is tied to place in this dataset: isolation was recorded
somewhere unfamiliar, brushing and food at home.

**Competing explanations and predictions**

| Explanation | Handles-only arm | Vocal minus handles |
| --- | --- | --- |
| The meow carries situation information | near the label prior | above 0 |
| Room, handling noise or recorder state explains the apparent signal | above the label prior | near or below 0 |

**Source.** CatMeows 1.0.2, [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297),
`dataset.zip`, MD5 `b5fa911bcd6514e39dfef6876f747df4` as listed by Zenodo, SHA-256
`214000280e6ef33b10e39ef063ccc1f2f83d789ab57f2a5d111da63b06f659ae`. The Zenodo record states
CC BY-NC 4.0 and "scientific research and non-commercial purposes"; the paper says CC BY 4.0.
This run follows the stricter record. No audio, file name, cat or owner code is published.

**Eligibility.** All 440 clips, minus one. One clip has an owner code that differs from every
other clip of the same cat. Its waveform is the same recording as another clip of that cat
(r = 1.0000, cut 0.1 s apart). Rule: a cat's minority owner code is a filename error, and that
clip is dropped. Expected: 439 clips, 21 cats, **11 households**. Five clips carry an
undocumented session code 4; their cat and owner codes are normal, so they stay.

**Split.** Leave one household out, 11 folds. This keeps cats, sessions and repeated-meow
sequences together. Ten of the 21 cats share one household with 187 clips, so holding out
cats alone would not hold out households. No setting is tuned, so there is no validation set.
Each clip is scored once per arm.

**Arms.** Identical clips, features and classifier.

- *Vocal:* samples from 0.5 s to 0.5 s before the end, plus log duration of that core.
- *Handles:* the first 0.4 s and last 0.4 s. The 0.1 s next to the meow is not used.
- *Features:* per segment, subtract the mean; 200-sample Hann (symmetric) frames every 80
  samples, no padding; 256-point power spectrum of integer samples; 20 unnormalized
  triangular HTK-mel bands, 100–3800 Hz; natural log of (band + 1); orthonormal DCT-II,
  coefficients 0–12; mean and population SD over all frames (26 values).
- *Classifier:* features standardized on training homes; multinomial logistic regression, L2,
  C = 1, unpenalized intercept, class weights n / (3 × class count).

**Baselines.** Most frequent training label, and random guessing in proportion to training
labels (mean of 2,000 draws). The prior reference is the larger macro-F1 of the two.

**Primary metric.** Macro-F1 pooled over all held-out clips, and the paired difference
Δ = vocal − handles. Uncertainty: 95% percentile interval from 10,000 bootstrap resamples of
the 11 households, with predictions fixed. Seed 20261221.

**Decision rule**

- *Supported within scope:* the vocal interval lies above the prior reference **and** the Δ
  interval lies above 0.
- *Contradicted (falsifier):* the Δ interval lies below 0, or the vocal interval lies below
  the prior reference.
- *Inconclusive:* anything else. Under [H1](../../docs/protocol.md) that is not evidence for
  a vocal signal.
- Separately, background is called informative if the handles interval lies above the prior
  reference and the block-permutation p < 0.05.

**Secondary and sensitivity checks**, reported whatever they show; they cannot change the verdict:

1. 1,000 label permutations between whole cat–situation–session blocks inside households, refitted.
2. Handles cut to the outer 0.25 s, against leakage of the meow into the handles.
3. Only clips whose core peaks at least 20 dB above their handles.
4. The largest household removed from training and scoring.
5. Vocal arm without duration.

**Budget and stop.** One scoring run, a few CPU minutes, no retuning. Stop after the checks
above and one independent replay.

**Already inspected before freezing**

- Label and household counts, format, durations, and energy pooled over all clips: the outer
  0.4 s has a median of −68 dBFS against −34 dBFS in the core; the core peak is less than
  20 dB above the handle peak in 7.6% of clips.
- A duplicate search that did use situation labels to describe matches: of the 0.25 s clip
  edges found in another clip at r > 0.98, 16 of 20 were in the same household and same
  situation. This hints that some handles repeat within a session.
- Published results on the same clips: 2019 class recalls of 93–100%
  ([S08](https://doi.org/10.3390/ani9080543), split not checked here); cat-held-out accuracy of 0.49–0.60 against a
  0.50 majority ([MeowSense](https://github.com/sbor3937/MeowSense)); and, cat-held-out,
  65.9% for whole clips and 60.9% for the quietest 20% of each clip
  ([meow-decoder](https://github.com/ATHARV-IIT-BOMBAY/meow-decoder)). The last one makes the
  background explanation a live prediction, not a surprise. Neither repository
  reports holding out households or uses the documented handles.
- The harness was tested only on synthetic noise with a tone planted in one arm.

**Known limits before scoring.** Eleven households are few, and one holds 43% of clips, so an
inconclusive result is likely. The vocal core also contains background, so a vocal advantage
would not prove that the meow alone carries it. Handles sit near the codec floor, so a weak
handles arm would not prove that background is harmless.

## Results

Scored once from a clean checkout of `9e4c0ad`. [Aggregate output](2026-12-21-c01-household-handle-control.json).

**Verdict under the frozen rule: inconclusive. This is not evidence that meows carry
situation information to unseen households, and not evidence that they don't.**

| Held-out households, 439 clips | Macro-F1 | 95% interval | Accuracy | F1 brushing / food / isolation |
| --- | --- | --- | --- | --- |
| Most frequent label | 0.223 | – | 0.501 | 0 / 0 / 0.668 |
| Guessing by label prior | 0.325 | – | – | – |
| Vocal core with duration (primary) | 0.376 | 0.254 to 0.434 | 0.385 | 0.355 / 0.284 / 0.490 |
| Vocal core without duration (sensitivity) | 0.416 | 0.334 to 0.448 | — | — |
| Handles only | 0.394 | 0.316 to 0.508 | 0.415 | 0.468 / 0.241 / 0.474 |
| Vocal minus handles | −0.018 | −0.192 to 0.110 | | |

- Neither comparison passes: the vocal interval includes the label prior, and Δ includes 0.
- The background explanation is not established either. The handles interval also reaches
  below the prior, and shuffling labels between session blocks gives p = 0.16 for handles and
  p = 0.15 for the vocal core.
- Both arms are less accurate than always answering "isolation".
- The handles got more clips right than the meow in 8 of 11 households; the vocal arm led
  mainly in the largest one (86 against 58 of 187).

Confusion, actual rows and predicted columns in the order brushing, food, isolation:
vocal `[[43,63,21],[30,41,21],[42,93,85]]`, handles `[[69,29,29],[35,26,31],[64,69,87]]`.
Support is 127 / 92 / 220. Per-household counts are in the aggregate output.

**Prespecified sensitivity checks**

| Check | Clips / homes | Vocal | Handles | Δ (95% interval) |
| --- | --- | --- | --- | --- |
| Handles cut to outer 0.25 s | 439 / 11 | 0.376 | 0.371 | 0.006 (−0.131 to 0.095) |
| Core at least 20 dB above handles | 406 / 11 | 0.353 | 0.386 | −0.033 (−0.196 to 0.075) |
| Largest household removed | 252 / 10 | 0.388 | 0.388 | −0.000 (−0.106 to 0.079) |
| Vocal without duration | 439 / 11 | 0.416 | 0.394 | 0.022 (−0.131 to 0.101) |

Every Δ interval includes 0. Without duration, the vocal interval (0.334 to 0.448) sits just
above the prior. That is one of several exploratory checks and does not change the verdict.

The plan's check 3 did not define "peaks". The harness compares the loudest 25 ms frames. The
checker compared single samples, which keeps 361 clips; Δ is about −0.03 either way.

### Independent replay

A separate Claude agent wrote its own implementation from the plan text, with its own filterbank
and Newton solver, and saved its numbers before opening the harness or the results. All 439
predictions agree in both arms, and the verdict is the same. It confirmed the dropped clip:
sample-identical to another clip of the same cat, situation and session over 1.59 s. It found no
leakage and no bug that affects the result. This is a second implementation on the same
recordings by another AI agent, not a replication on new cats.

### Post hoc challenges

Chosen by the checker after the result was known. Features and classifier are unchanged; the
analyst reproduced the point estimates with the original harness.

| Change | Vocal | Handles | What it suggests |
| --- | --- | --- | --- |
| None: households held out | 0.376 | 0.394 | Frozen test |
| Cats held out, 21 folds | 0.373 | 0.446 | Sharing a household may help the background arm (+0.05, −0.00 to 0.12) |
| Random session blocks, 11 folds | 0.460 | 0.442 | In familiar homes the pipeline appears to read situation, about equally from both arms (against shuffled blocks, p ≈ 0.007 and 0.024) |
| Random clips, 11 folds | 0.572 | 0.502 | Random splits overstate transfer by 0.20 (vocal) and 0.11 (handles) |
| Households held out, each cat's mean removed | 0.455 | 0.407 | A cat-specific offset may hide a vocal signal |

- Random clips still score 0.501 and 0.439 when labels are shuffled between session blocks, so
  most of that score comes from recognizing the session, not the situation.
- Removing each cat's mean uses that cat's other unlabeled clips, so it is a different task.
  The vocal arm then beats shuffled labels (p = 0.002), but its lead over the handles is still
  uncertain (0.049, interval −0.033 to 0.123). Treat it as a hypothesis for new data.

## Conclusion

With this fixed pipeline on 11 CatMeows households, neither a meow advantage over matched
background nor its absence was shown. Scores from random clip splits, and from cat-held-out
splits that divide a shared household, should not be read as transfer to new households.

**What this means for the translator** (added after scoring, when the project goal was restated in
[PR #5](https://github.com/lazarevtill/pets2human/pull/5)). A translator has to work in homes it has
never heard and beat the background there. This test does not show that yet, so a score from random
or cat-held-out clips is not enough to ship on. It also raises, but does not settle, whether a
translator needs a short calibration on each cat.

**Remaining confounds and limits**

- Situation and place are tied together in this dataset, so no split of it can separate them fully.
- One household supplies 43% of clips and 10 of 21 cats; two households have a single situation
  or nearly so. Intervals from 11 households are rough, and they hold the fitted models fixed.
- Features are simple averages. A stronger model could find a signal this one misses.
- Handles sit near the recorder's codec floor, and the vocal core also contains background.
- These are three recorded situations, not needs, feelings or meanings.

**One next discriminating test.** On households outside CatMeows, using existing permitted
recordings where the situations share a room, freeze the per-cat-mean version in advance and ask
whether the vocal arm beats matched handles. A Δ interval above 0 would support a vocal signal;
one below 0 would count against it.

## Reproduce

Download `dataset.zip` from Zenodo under its terms, check the MD5, and extract the WAV files
outside the repository. From the repository root, with Python 3.13:

```sh
pip install -r experiments/c01_requirements.txt
python -m unittest discover -s tests
python -m experiments.c01_handle_control WAV_DIR
```

During maintainer review the runner gained an input check before fitting. It
requires 440 WAVs, the single audited exclusion, 439 retained clips, 21 cats
and 11 households. It checks a digest of all sorted WAV filenames and contents
against the pinned archive, including the excluded recording. The scoring code
and the frozen decision rule are unchanged.

The scoring run took 23 seconds with 8 worker processes. The [checker's scripts](../../experiments/c01_check)
are kept exactly as they ran, with fixed paths: copy them to a scratch directory mounted at `/c`,
then run `replay.py /d`, `perm.py`, `challenge.py`, `extra.py` and `dup.py /d`, with the WAV files at `/d`.
Never commit the prediction files they write; those contain clip names.

## Handoffs and track record

- Plan text since freezing: only the status line and one source label (S07 became S08, to avoid a
  clash with PR #2) have changed.
- Track C01; parent: [cat context transfer](../../theories/current/cat-context.md); plan commit
  `9e4c0ad`; [PR #1](https://github.com/lazarevtill/pets2human/pull/1)
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles. Checker: a second Claude agent started without the result.
- Steward output: source terms, checksum, label audit. Analyst output: harness, tests, aggregate
  JSON. Checker output: blind replay, code review, post hoc challenges.
- Unresolved: no human has checked the audio or the code, and there is no fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
  Proposed discovery impact: none.
