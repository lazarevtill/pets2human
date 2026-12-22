# Run: DogSpeak · do recording descriptors alone recover breed on unheard dogs?

- Status: **proposed** (plan frozen before any descriptor was computed or any model fitted)
- Species and scope: dogs; DogSpeak only; breed is dataset metadata, not situation, meaning or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker pending
- Repository commit, runtime version, date, command: plan written on `49cad9a` (main), 2026-12-22,
  Python 3.13 with [T-6's pinned packages](../../experiments/dogspeak_requirements.txt). Command, once
  the harness exists: `python -m experiments.t6_recording_descriptors DIR`
- Dataset source, pinned version and permitted use: S01 DogSpeak at revision
  `34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`, CC BY-NC-SA 4.0. Local,
  non-commercial analysis and training under the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse)
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  Lekhak, Wang, Dang and Zhu ([S01 release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset),
  [S12 paper](https://doi.org/10.1145/3746027.3758298)); terms
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Changes: clips are reduced to
  level numbers and cepstral summaries, then to aggregate scores
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  T-6's 2,520 clips from 126 dogs, checked by T-6's digest of the sampled file names and contents.
  Local, non-commercial model fitting. Published: code, counts, scores and intervals only. Not published:
  audio, file names, dog IDs, features, per-clip predictions or fitted models
- Documented basis for each step and any unresolved gap: the owner's S01 decision (PR #17) covers this
  local, non-commercial analysis and training. **Open gap, restated as that decision requires:** the clips
  were cut from YouTube and TikTok videos, and the published sources do not document permission from the
  video owners
- Labels and meaning: breed and sex as listed by the dataset authors for each dog ID

## Plan, frozen before any descriptor was computed

**Question.** On dogs the model has never heard, do six recording descriptors (level, peak, crest
factor, clipping, DC offset and dynamic range) recover breed, and what share of T-6's above-chance
held-out breed score do they reach?

**Why this test.** T-6 ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)) found breed above
chance on unheard dogs (macro-F1 0.431, shuffled labels 0.200) and named channel habits shared by a
breed's videos as the strongest surviving confound. One dog is one channel there. This run asks how far
numbers that describe the recording's level and gain, not its spectrum, go towards T-6's score on the
same clips, folds and classifier.

**Claim under test.** Recording descriptors alone recover breed on unheard dogs above chance and reach
at least a quarter of the cepstral arm's held-out score above chance.

**Competing explanations and predictions**

| Explanation | Arm A (descriptors) | Share of B |
| --- | --- | --- |
| Breeds differ in recording habits: gain, loudness normalization, clipping | above chance | at least 0.25 |
| Breeds differ in how loud and how abrupt their calls are (size, howling) | above chance | any; not separable from the row above with these numbers |
| The cepstral arm's breed signal is spectral (voice or microphone colouring), not level | near chance | below 0.25 |
| Denoising and trimming by the dataset authors removed level differences between channels | near chance | below 0.25 |

So a positive result does not show a channel confound, and a negative one does not rule out
spectral channel colouring. It bounds how much of T-6's score simple level and gain numbers can carry.

**Eligibility.** Exactly T-6's: dogs with at least 20 usable clips; 20 clips per dog chosen with seed
20261221 from up to 26 candidates; usable means at least 0.2 s, not silent and PCM unique among the
candidates. Checked on 2026-12-22 by T-6's `audit` step (counts only): 126 dogs, 2,520 clips; dogs
(female / male): chihuahua 9 / 11, German shepherd 9 / 17, husky 16 / 8, pitbull 13 / 12, shiba inu
14 / 17. Dropped candidates: 164 too short, 12 repeated PCM; 4 dogs left with fewer than 20.

**Arms, on the same clips and folds**

- **A, recording descriptors (primary, 6 columns).** Samples as 16-bit integers divided by 32,768, with
  no mean removed. (1) RMS level, dBFS; (2) peak level, dBFS; (3) crest factor, peak dB minus RMS dB;
  (4) share of samples with |x| ≥ 0.999; (5) DC offset, the mean sample; (6) dynamic range, peak dB minus
  the 10th percentile (numpy's default linear interpolation) of the RMS dB of 25 ms frames taken every
  10 ms (T-6's frame grid). Any RMS or peak below one quantization step (1/32,768) is raised to it, so
  digital silence stays finite. Crest factor is a linear combination of (1) and (2); it is kept as specified.
- **B, T-6's 41 cepstral features (reference).** T-6's `features()` unchanged: mean and SD of 20 mel
  cepstra and log duration.
- **C, A plus log duration (secondary, 7 columns).** Log duration in seconds, as in T-6.

**Split and classifier.** T-6's exactly, by calling its code unchanged. Five dog-held-out folds per draw,
balanced over the ten breed and sex cells; 20 draws, seeds 20261221 to 20261240, so the folds are T-6's.
Each fold: standardize on the training dogs; multinomial logistic regression, L2, C = 1, balanced class
weights. Nothing is tuned, so there is no validation set. T-6's random clip split is also fitted with
the same seeds, as a by-product of its code.

**Chance.** 200 shuffles of breed between whole dogs of the same sex, from
`SeedSequence(20261221).spawn(200)`; each shuffle is scored with dogs held out on 5 fold draws (T-6's
spawning scheme, so these are the first 5 draws of T-6's first 200 shuffles), and its score is the mean
over the 5. Arms A and C are refitted on every shuffle. **Chance** is the mean shuffled score of arm A;
it serves for every share. Arm B is not refitted on shuffles; T-6's published 0.200 is quoted beside it.

**Primary metric and uncertainty.** Arm A's held-out macro-F1, pooled over the 2,520 clips and averaged
over the 20 draws. Permutation p = (1 + number of shuffles scoring at least A) / 201.
Share = (A − chance) / (B − chance). 95% percentile intervals for A, B, C, B − A and the share from
10,000 resamples of dogs within breed (seed 20261221), with predictions fixed; the same resampled dogs
in every draw and arm, chance held fixed.

**Decision rule and falsifier**

- *Recording descriptors carry breed (supported within scope):* p < 0.05 **and** the share's lower bound
  is at least 0.25.
- *Not shown:* p ≥ 0.05 **or** the share's upper bound is below 0.25. If the upper bound is below 0.25,
  the claim is contradicted within scope (falsifier met). If only p ≥ 0.05, the descriptors were not
  shown to carry breed, which is not proof that they carry none.
- *Inconclusive:* anything else.

**Replay gate.** Before arm A is fitted, the runner checks that arm B reproduces T-6's published scores,
0.431 held out and 0.499 random, at three decimals. If not, it stops without scoring A, and the mismatch
is reported.

**Forecast, before scoring.** No confident forecast. T-6's univariate correlations with breed were at
most 0.25 for level and clipping, which makes a share above one half unlikely; a weak but nonzero
signal from level is plausible.

**Also reported, whatever they show; they cannot change the verdict**

1. Arm C's macro-F1, interval, p from its own shuffles, and share.
2. The random-clip-split score of each arm; for A, how much it rises over held-out dogs (descriptors
   recognizing dogs or channels).
3. Arm A's per-breed F1 and mean confusion over draws; the spread of each arm over the 20 draws.
4. Arm B's held-out and random scores, which must equal T-6's.

**Seed, budget and stop.** Seed 20261221 everywhere. One scoring run with at most 2 worker processes,
about 15 minutes. If the run stops on a software error before writing output, only that error is fixed,
the fix is recorded and the run repeated; descriptors, folds and classifier stay as frozen. No retuning
after any score is seen. Stop after the checks above.

**Data already inspected before freezing**

- T-6's own record: in these 2,520 clips, duration, level and the share of clipped samples each
  correlate with breed at |r| ≤ 0.25 (largest 0.25 was file number, not a feature); a third of the
  variance in level lies between dogs; all of T-6's scores, confusion and checks.
- In this run, before freezing: T-6's `audit` counts above, and timing of T-6's classifier on random
  synthetic numbers of the same shape. No descriptor was computed on a real clip and no model was fitted
  on real data.

**Known limits before scoring.** One dog is one channel, so dog, microphone, room and upload settings
cannot be separated. The authors denoised the clips with AudioSep and cut them with a bark detector, so
level, clipping and DC offset describe the released waveform after that processing, not the original
recording. Some labels are wrong (T-6's release audit). These clips were already used by T-6, so this is
a reanalysis, not new evidence on new dogs.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-6 (protocol H2); parent
  [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit and PR recorded after they exist.
- Track owner / data steward / analyst / checker: @lazarevtill owner; Claude Code (Opus 5.5) for
  @lazarevtill as data steward and analyst (one agent in both roles); checker pending.
