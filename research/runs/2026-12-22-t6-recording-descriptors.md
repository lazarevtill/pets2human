# Run: DogSpeak · do recording descriptors alone recover breed on unheard dogs?

- Status: **contradicted within scope** (not shown under the frozen rule; plan frozen in `36df63e`,
  harness committed in `ec634ca`, scored once)
- Species and scope: dogs; DogSpeak only; breed is dataset metadata, not situation, meaning or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; a second Claude agent checked the result, not blind
  (see [Handoffs](#handoffs-and-track-record))
- Repository commit, runtime version, date, command: plan written on `49cad9a` (main), 2026-12-22,
  Python 3.13 with [T-6's pinned packages](../../experiments/dogspeak_requirements.txt). Scored on
  `ec634ca`: `python -m experiments.t6_recording_descriptors DIR` (see [Reproduce](#reproduce))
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

## Results

Scored once on 2026-12-22 from a clean checkout of `ec634ca`: 2 worker processes, 12 min 47 s wall
time (248 s of CPU) on a busy laptop. [Aggregate output](2026-12-22-t6-recording-descriptors.json),
SHA-256 `e4617c8097dc247a35340cd30b5071ee7f48d287a51f8be44a23129da6d9471c`. T-6's input digest
passed, and the replay gate passed: arm B gave 0.4311 held out and 0.4987 random, and its mean
confusion equals T-6's published table cell for cell. No deviation from the plan.

**Verdict under the frozen rule: not shown, and the falsifier is met.** The six recording descriptors
reached 9% of the cepstral arm's held-out score above chance (95% interval 1% to 18%). The upper bound
is below the planned 25%, so the claim that these descriptors recover a substantial share of T-6's
breed signal is contradicted within scope. Their own score above shuffled labels was not significant
either (p = 0.060).

| Breed, dogs held out, 2,520 clips, 126 dogs | Macro-F1 | 95% interval | Range over 20 fold draws | p (200 shuffles) |
| --- | --- | --- | --- | --- |
| Shuffled breed, arm A refitted (chance) | 0.188 | 0.160 to 0.220 (95% of shuffles) | | |
| **A: six recording descriptors (primary)** | **0.210** | **0.190 to 0.230** | 0.196 to 0.227 | **0.060** |
| C: A plus log duration (secondary) | 0.215 | 0.194 to 0.236 | 0.199 to 0.239 | 0.055 |
| B: T-6's 41 cepstral features (reference) | 0.431 | 0.395 to 0.466 | 0.421 to 0.440 | T-6: 0.005 |

| Derived | Value | 95% interval |
| --- | --- | --- |
| **Share of B above chance reached by A** | **0.092** | **0.007 to 0.175** |
| Share reached by C | 0.113 | 0.027 to 0.197 |
| B minus A | 0.221 | 0.184 to 0.258 |

Eleven of 200 shuffles scored at least as high as arm A, and ten as high as arm C. Chance for arm A
(0.188) is below 0.2. A likely explanation, not tested here, is that a level-only model given
meaningless labels puts most clips into a few classes; the run did not record the shuffles'
confusions. T-6's published chance for arm B is 0.200.

**Also reported (planned; none can change the verdict)**

1. Arm C: above, 0.215, p = 0.055, share 0.11 (0.03 to 0.20). Duration adds almost nothing.
2. Random clip split against dogs held out: A 0.226 (0.204 to 0.248) against 0.210, a rise of 0.016;
   C 0.239 against 0.215, 0.024; B 0.499 against 0.431, 0.068 (T-6). The descriptors barely
   recognize dogs or channels under a linear model either.
3. Arm A held out, F1 by breed: chihuahua 0.31, German shepherd 0.25, husky 0.29, pitbull 0.11,
   shiba inu 0.08. Mean confusion over draws, actual rows and predicted columns in the same order:

   | | Chihuahua | German shepherd | Husky | Pitbull | Shiba inu |
   | --- | --- | --- | --- | --- | --- |
   | Chihuahua | 186.8 | 80.0 | 78.8 | 28.0 | 26.4 |
   | German shepherd | 139.7 | 143.8 | 154.1 | 48.3 | 34.0 |
   | Husky | 111.1 | 110.8 | 176.4 | 57.6 | 24.0 |
   | Pitbull | 136.6 | 123.1 | 168.8 | 40.4 | 31.0 |
   | Shiba inu | 222.0 | 154.3 | 156.0 | 55.4 | 32.3 |

   Arm A sends 61% of clips to chihuahua or husky, and predicts shiba inu, the largest class
   (620 clips), for only 148 clips in all.
4. Arm B equals T-6: 0.4311 held out, 0.4987 random, same confusion.

### Self-check (same agent, no model fitted)

`experiments/t6_recording_descriptors_check.py` recomputes the six descriptors on the same 2,520 clips
by a second route (integer samples, sliding windows, amplitudes): the largest difference from the
harness is 1.4 × 10⁻¹⁴ dB, and both routes count the same clipped and DC values. Recounting macro-F1
from the published mean confusions gives 0.2104, 0.4312 and 0.2153, within 0.0001 of the reported
scores. This
checks the descriptor code and the reported arithmetic, not the folds or the classifier, which the
replay gate checked against T-6.

### Exploratory, after seeing the scores

- **Dogs do differ in level; breeds hardly do.** The same check script finds that between-dog
  differences hold 33% of the variance in RMS level, 30% in peak, 17% in crest factor, 17% in clipped
  share, 12% in DC offset and 20% in dynamic range. With 20 clips per dog, about 5% would be expected
  from chance alone. 83 of 2,520 clips contain at least one clipped sample. The level differences
  between channels exist but do not line up with breed.
- **The share does not hinge on the chance choice.** With T-6's 0.200 as the chance for arm B, the
  share is 0.097; with 0.200 for both arms, 0.045. Both are well below 0.25.
- Small dogs pull together: arm A calls shiba inu clips chihuahua more often than anything else (222
  of 620), and arm B's most common error for them is also chihuahua (162). Whether that is size,
  loudness or chance is not tested.

## Conclusion

On these 126 DogSpeak dogs, six numbers describing level, peak, crest factor, clipping, DC offset and
dynamic range of the released clips recover at most about 18% of T-6's held-out breed score above
chance, and were not shown to beat shuffled labels at all. For the one frozen linear model, on clips
the authors had already denoised and trimmed, simple gain, loudness or clipping habits of the
channels therefore do not explain most of the breed signal T-6 found with cepstral features.

**Remaining confounds and limits**

- This argues against a level-and-gain shortcut for this linear model on the released clips. It does
  not rule out a channel shortcut. A microphone's or platform's
  spectral colouring lives in the cepstra, not in these numbers, and remains as T-6 left it.
- The authors denoised every clip with AudioSep and cut it with a bark detector. Level, clipping and DC
  offset describe that output, which may have removed level differences that the original videos had.
- One linear model, as frozen. A nonlinear model could find more in the same six numbers; T-6 found
  that a more flexible model gained more from a random split.
- The observed score averages 20 fold draws and each shuffle averages 5. The p-values are
  approximate because these statistics differ. Fewer draws may increase the null spread, but
  the direction of the error is unknown. The draws vary the score by about 0.03 and the
  shuffles by about 0.06.
- Intervals resample dogs with predictions fixed and leave out the variation from training on other
  dogs. Results cover dogs with at least 20 usable clips. Some labels are wrong (T-6's release audit).
- Same clips as T-6, so a reanalysis, not new dogs. Breed is metadata; nothing here concerns
  situation, meaning or feeling.

**What it means for the translator goal.** On dogs it has never heard, a linear model on these six
numbers gets little of T-6's breed cue from how loud or how clipped the released clips are. That level
normalization is a minor concern for this kind of cue is a hypothesis, not a conclusion: no
level-normalized refit of arm B was run, a nonlinear model might find more, and the clips were
already denoised. It does not show that the cue is in the dog's voice.

**One next discriminating test.** Repeat arm B on the same folds with each clip's mean cepstrum
removed, keeping only the 20 cepstral SDs and log duration. A fixed microphone or platform colouring
adds a constant to every frame's cepstrum, so it vanishes with the mean. If the held-out breed score
falls to chance, stationary spectral colouring (channel or average voice) carries it. If it stays well
above chance, the signal lies in how the call changes over time, which a fixed channel cannot supply.

## Reproduce

Fetch the clips under the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse), outside the
repository, with T-6's [reader](../../experiments/dogspeak_split_audit.py), which checks the pinned
metadata and the sampled clips. From the repository root, with Python 3.13:

```sh
pip install -r experiments/dogspeak_requirements.txt
python -m experiments.dogspeak_split_audit fetch DIR
python -m unittest tests.test_t6_recording_descriptors tests.test_dogspeak_split_audit
python -m experiments.t6_recording_descriptors DIR > out.json   # about 13 min with 2 workers
diff out.json research/runs/2026-12-22-t6-recording-descriptors.json
python -m experiments.t6_recording_descriptors_check DIR
```

The scoring run used `python -I` with the repository root added to `sys.path` and called the module's
`main()`, which is equivalent. Output is deterministic: every random step uses seed 20261221.

## Sources and permission

S01, DogSpeak by Lekhak, Wang, Dang and Zhu ([release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset)
at revision `34c9047dcff6744700ce772d6acb313884ba8b14`; [paper, S12](https://doi.org/10.1145/3746027.3758298)),
licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Subset: T-6's 2,520
clips from 126 dogs, already downloaded for T-6 and checked against T-6's pinned digest. Actions: local
reading, descriptor and cepstral computation, and fitting of logistic regression models, for
non-commercial research, under the owner's [S01 decision](../../SOURCES.md#s01-dogspeak-reuse).
Published: original code, counts, scores, intervals and mean confusion tables. Not published: audio,
file names, dog IDs, per-clip descriptors or features, predictions or models. **Gap, restated:** the
clips were cut from YouTube and TikTok videos, and the published sources do not document permission
from the video owners. The authors were not asked. No other external material was used.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-6 (protocol H2); parent
  [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit `36df63e`, harness `ec634ca`;
  [PR #49](https://github.com/lazarevtill/pets2human/pull/49).
- Track owner / data steward / analyst / checker: @lazarevtill owner; Claude Code (Opus 5.5) for
  @lazarevtill as data steward and analyst (one agent in both roles). Checker: a second Claude agent
  (Opus 5.5) checked head `31c842b` on 2026-12-22. It was not blind (it read the PR) and passed the
  result with minor issues.
- Output from each role and unresolved responsibility: steward: source terms, input digest and
  eligibility counts; analyst: harness, synthetic tests, one scoring run, aggregate JSON, self-check;
  checker: the replay below. Unresolved: an independent reimplementation; no human has checked the
  audio or the code.
- Independent replay or self-check; separate fresh-data replication if any: the replay gate reproduced
  T-6's arm exactly, and the descriptor self-check above was written by the analyst. The checker reran
  the scoring harness from a clean checkout of `31c842b` on the local DogSpeak folder; the output was
  byte-identical to the committed JSON (same SHA-256). It reran the self-check script (every quoted
  number matched), compared arm B with T-6's run record cell for cell, checked every number in this
  record, the PR, LOG and DISCOVERY_REVIEWS against the JSON, confirmed that the plan section was not
  edited after scoring and that the verdict follows the frozen rule, checked the diff for private
  data, and ran the tests and link checker. This is a replay of the same code on the same data, not
  an independent reimplementation. No fresh-data replication.
- Cleanup after the check (2026-12-22, wording only; no score, rule or plan text changed): the
  translator-goal paragraph and the conclusion now say "one linear model on the released, denoised
  clips" and present level normalization as a hypothesis; the explanation of arm A's chance below 0.2
  is marked untested; the PR title, PR body, LOG and DISCOVERY_REVIEWS rows carry the same scope
  qualifiers, and the title says "above chance".
- Links to contribution log, source-use row and proposed discovery impact: [log](../../LOG.md),
  [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery
  impact: none; it qualifies T-6's confound list (for one linear model on the released clips, level
  and gain are unlikely to explain its breed score).
