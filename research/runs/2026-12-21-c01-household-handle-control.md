# Run: C01 · do meows beat their own background on unseen households?

- Status: proposed (plan frozen; nothing scored yet)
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
  ([S07](https://doi.org/10.3390/ani9080543), split not checked here); cat-held-out accuracy of 0.49–0.60 against a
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

Not run.
