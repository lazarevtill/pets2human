# Run: DogSpeak · does quiet residual audio inside denoised clips predict breed?

- Status: **blocked, plan only.** The plan was frozen in `99c5a28`. The training guard refused the
  scoring code, so no cepstrum was computed and no model fitted. The eligibility counts were rerun
  by the committed harness ([blocker](#blocker-2026-12-22-the-training-guard-refused-the-scoring-code))
- Species and scope: dogs; DogSpeak only; breed and sex are dataset metadata, not situation, meaning
  or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker pending
- Repository commit, runtime version, date, command: plan written on `49cad9a` (main), 2026-12-22,
  Python 3.13 with [T-6's pinned packages](../../experiments/dogspeak_requirements.txt). Command, once
  the harness exists: `python -m experiments.t6_residual_frames DIR`
- Dataset source, pinned version and permitted use: S01 DogSpeak at revision
  `34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`, CC BY-NC-SA 4.0. Local,
  non-commercial analysis and training under the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse)
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  Lekhak, Wang, Dang and Zhu ([S01 release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset),
  [S12 paper](https://doi.org/10.1145/3746027.3758298)); terms
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Changes: clips are cut into
  frames, reduced to cepstral summaries, then to aggregate scores
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  T-6's 3,344 sampled candidate clips from 130 dogs, checked by T-6's digest of the sampled names and
  contents; the eligible subset below. Local, non-commercial model fitting. Published: code, counts,
  scores and intervals only. Not published: audio, file names, dog IDs, features, per-clip predictions
  or fitted models
- Documented basis for each step and any unresolved gap: the owner's S01 decision (PR #17) covers this
  local, non-commercial analysis and training. **Open gap, restated as that decision requires:** the clips
  were cut from YouTube and TikTok videos, and the published sources do not document permission from the
  video owners
- Labels and meaning: breed and sex as listed by the dataset authors for each dog ID

## Plan, frozen before any cepstrum was computed

**Question.** DogSpeak clips were denoised with AudioSep and cut by a bark detector (S12). In the quiet
frames well below each clip's peak, what is left is denoiser residue, room tone, reverberation tails and
codec noise rather than the bark itself. On dogs the model has never heard, does that quiet residual
predict breed, and what share of the loud bark core's above-chance score does it reach?

**Why this test.** T-6 ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)) found breed above
chance on unheard dogs (macro-F1 0.431, shuffled labels 0.200). It named channel habits shared by a
breed's videos as the strongest surviving confound and noted that no background-only control was
possible, because the clips were already denoised and trimmed. This run builds the closest available
substitute from inside the clips. It is independent of
[#49](https://github.com/lazarevtill/pets2human/pull/49), which asks the same channel question with
six level and gain numbers over whole clips; this run uses the spectrum of the quietest frames instead.

**Claim under test.** The quiet residual frames recover breed on unheard dogs, at half or more of the
loud frames' score above chance. If so, T-6's held-out breed signal cannot be attributed to the bark.

**Competing explanations and predictions**

| Explanation | Q (quiet frames) | Share of L |
| --- | --- | --- |
| Breed groups differ in channel: room, microphone, platform codec, denoiser residue | above chance | high (0.5 or more) |
| The bark carries breed, and the residual is breed-neutral noise | near chance | below 0.25 |
| Bark tails and reverberation leak into the quiet frames at −30 dB | above chance | any; the −40 dB sensitivity is meant to probe this |

A high share does not prove a channel confound, because leaked bark energy would look the same. A low
share does not rule out channel colouring of the bark itself.

**Frames.** Per clip, as in T-6: subtract the clip mean, then 25 ms frames (400 samples at 16 kHz)
every 10 ms, starting at sample 0 and ending where a whole frame still fits. Frame level = 20 log10 of the
RMS of the frame, unwindowed. Peak = the highest frame level in the clip.

- **Quiet frame (gate 30 dB):** level at most peak − 30 dB, **and** at least 5 frame steps (50 ms
  between frame starts) from every frame whose level is within 20 dB of the peak.
- **Loud frame:** level within 10 dB of the peak (at least the peak frame itself).

**Eligibility, label-free.** Candidates: T-6's seeded sample (dogs with at least 20 clips; up to 26
clips each, order shuffled with seed 20261221), digest-checked. Usable, as in T-6: at least 0.2 s, not
silent, and PCM unique among the candidates. Eligible clip: usable and at least 10 quiet frames. Eligible
dog: at least 8 eligible clips. Each eligible dog keeps its first 12 eligible clips in T-6's seeded
order. **Stop rule:** if fewer than 60 dogs remain or any breed has fewer than 8 dogs, nothing is scored
and the run is reported blocked.

Counted on 2026-12-22 before this plan was written (label-free, plus dogs per breed and sex from the
metadata): 3,344 candidates from 130 dogs; 1,418 eligible clips in 103 dogs; **1,147 clips after the cap
of 12.** Dogs (female / male): chihuahua 7 / 8, German shepherd 11 / 15, husky 14 / 7, pitbull 10 / 10,
shiba inu 9 / 12. The stop rule is passed. The proposer had estimated 1,544 clips in 103 dogs. Five
variants of the frame rule (a 30 or 40 ms gap, no mean removal, a Hann window, no gap) gave 1,465 to 1,632
clips in 103 to 111 dogs, none exactly 1,544, so the rule written above is the one frozen. No quiet frame
in any candidate clip was digital silence.

**Arms, on the same clips, folds and classifier**

- **Q, quiet residual (primary):** mean and SD of T-6's 20 mel cepstra over the clip's quiet frames
  (40 values). T-6's per-frame cepstra unchanged: Hann window, 512-point power spectrum of integer
  samples, 40 triangular mel bands 100–7600 Hz, natural log of (band + 1), DCT-II. No duration.
- **L, loud core (reference):** the same 40 values over the clip's loud frames.

**Split and classifier.** As in T-6, by calling its fold code. Five dog-held-out folds per draw,
balanced over the ten breed and sex cells; 20 draws, seeds 20261221 to 20261240. Q and L use the same
folds in each draw. Each fold: standardize on the training dogs; multinomial logistic regression, L2,
C = 1, balanced class weights, at most 5,000 iterations. Nothing is tuned, so there is no validation set.

**Chance.** 200 shuffles of breed between whole dogs of the same sex (seeds from
`SeedSequence(20261221)`). For each shuffle, folds are redrawn 20 times and both arms are refitted, so
real and shuffled scores are the same statistic. Chance for an arm = its mean shuffled score.

**Primary metrics.** Macro-F1 for each arm, pooled over all clips in each draw, then averaged over the
20 draws. Permutation p = (1 + shuffles at or above the real score) / 201. Quiet share =
(Q − chance Q) / (L − chance L). 95% percentile interval from 10,000 resamples of dogs within breed, with
predictions fixed; each resample uses the same dogs in every draw and both arms, and chance stays fixed.

**Decision rule**

- **Contradicted** (the residual carries no detectable breed, which supports a signal in the bark core):
  Q p ≥ 0.05 and the share's upper bound is below 0.25.
- **Supported within scope** (T-6's held-out breed signal cannot be attributed to the bark itself):
  Q p < 0.05, share at least 0.5 and its lower bound above 0.25.
- **Inconclusive:** anything else.
- Guard, added by the owner while freezing: if L itself does not beat its shuffles (L p ≥ 0.05), the
  share has no meaning and the verdict is inconclusive.

**Sensitivity: a −40 dB gate.** The same eligibility, arms, folds, shuffles and rule with quiet frames
at most peak − 40 dB. It cannot change the verdict. Counted before this plan: only **375 clips in 37
dogs** qualify, chihuahua 1 / 2, German shepherd 5 / 6, husky 4 / 2, pitbull 4 / 2, shiba inu 3 / 8.
That fails the stop rule, so the frozen sensitivity is reported as blocked. As a pre-specified
**exploratory** substitute, Q and L are still scored on those 37 dogs with 20 draws and 200 shuffles.
With three chihuahuas it is underpowered, and no rule is applied to it.

**Also reported, whatever they show:** the 20-draw range of each arm; per-class F1 and mean confusion for
both arms; L p; frames per clip (median quiet, median loud) and median level of quiet frames below the
peak.

**Seed, budget and stop.** Seed 20261221 throughout. One scoring run, at most 2 worker processes, about
15 minutes. No retuning. If a run fails for a software reason before any score is printed, it is fixed
and rerun; anything decided after a score is seen is labelled exploratory.

**Already inspected before freezing**

- Frame levels of all 3,344 candidate clips, used only for the eligibility counts above, the five
  frame-rule variants, and the count of digitally silent quiet frames. No cepstrum was computed, no level
  was summarized by breed, and no model was fitted.
- Dogs per breed and sex among eligible dogs, for the stop rule.
- T-6's published results, and #49's frozen plan (not its results).

**Known limits before scoring.** One dog is one channel, so dog, room, microphone and upload settings
cannot be separated. The quiet frames are not a true background: they lie inside the trimmed clips and
are what the denoiser left. Bark energy 30 dB down can still leak in. Intervals resample dogs with
predictions fixed and leave out the variation from training on other dogs. Breed is metadata; nothing here
concerns situation, meaning or feeling.

## Blocker, 2026-12-22: the training guard refused the scoring code

**Nothing was scored.** No cepstrum was computed, no model fitted and no breed-wise number seen.

Before any fit, `ml_pipeline/PIPELINE.md` (not tracked by Git) held the three override lines this
run was given, word for word. Writing the scoring step was then refused. The guard's message said
that nothing is fit before its first gate, quoted the classifier's fitting line, and asked for data
inspection, the user's explicit approval and a dated approval line in that file.

The guard found the file. It skips any gate line containing a negation word, and its list includes
"waiting". Each override line says "without waiting" and quotes "withou waiting for me", so it reads
none of them as an approval. [#48](https://github.com/lazarevtill/pets2human/pull/48) hit the same
cause. The run's instructions forbid disabling the guard or routing around a denial. The lines were
not reworded, and no fit was moved into code the guard does not read. The guard also refuses any edit
whose text looks like a new approval line, so only the user can record one.

**What ran instead.** A model-free harness at `aef0c4f` applies the frozen frame rule, eligibility and
stop rule to both thresholds. It reproduced the counts in the plan exactly. The aggregate output is
[the JSON record](2026-12-22-t6-residual-frames.json).

| Quiet threshold | Dogs | Clips | Stop rule | Dogs, female / male: chihuahua, German shepherd, husky, pitbull, shiba inu |
| --- | --- | --- | --- | --- |
| −30 dB (primary) | 103 of 130 | 1,147 | passed | 7 / 8, 11 / 15, 14 / 7, 10 / 10, 9 / 12 |
| −40 dB (sensitivity) | 37 | 375 | failed | 1 / 2, 5 / 6, 4 / 2, 4 / 2, 3 / 8 |

3,168 of the 3,344 candidates are usable under T-6's rules. Descriptive, label-free, and seen only
after the plan was frozen: eligible clips have a median of 32 quiet and 27 loud frames, and their
quiet frames sit a median 37.5 dB below the peak (46.4 dB at the −40 dB threshold). So most quiet frames
lie only a few dB under the −30 dB threshold. That makes the leakage row of the rival table a live
concern for whoever scores this. It is an observation, not a result.

**Exact missing input.** The user must record the approvals for the guard's first two steps (data
preparation and model fitting) in `ml_pipeline/PIPELINE.md`, worded so the guard accepts them. Its own
messages ask for one dated approval line per step. Alternatively, the guard's negation check can be
fixed. Then the scoring step can be written exactly as frozen above and run once. Nothing in the plan
needs to change. The eligibility, folds and seeds are already fixed.

## Reproduce

From the repository root, with [T-6's pinned packages](../../experiments/dogspeak_requirements.txt) and
T-6's DogSpeak folder (`metadata.csv` and the 3,344 sampled clips in `clips/`):

```bash
python -m unittest tests.test_t6_residual_frames      # synthetic checks only
python -I -c 'import runpy, sys; sys.path.insert(0, "."); runpy.run_module("experiments.t6_residual_frames", run_name="__main__")' DIR
```

The second command prints the counts in the JSON record (plain `python -m experiments.t6_residual_frames DIR`
gives the same). Run at `aef0c4f` on Python 3.13, numpy 2.3.5, in under a minute on one process.

## Limits and next test

- No breed result exists. Neither the claim nor its rivals were tested.
- The −40 dB sensitivity fails the stop rule. Even once scoring is allowed, it can only be exploratory.
- The proposer's 1,544-clip estimate was not reproduced. The frozen rule gives 1,418 eligible clips before the cap.
- Synthetic tests check the frame rule, the cap, the stop rule and the candidate filters, not dogs.

**Next discriminating test.** Once the user records approvals the guard accepts, score Q against L
exactly as frozen. If Q stays at chance with a share below 0.25, T-6's held-out breed signal sits in
the bark frames. If the share reaches 0.5, it cannot be attributed to the bark.

## Sources and permission

S01 DogSpeak, by Lekhak, Wang, Dang and Zhu
([release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) at revision
`34c9047dcff6744700ce772d6acb313884ba8b14`; methods in the
[S12 paper](https://doi.org/10.1145/3746027.3758298)), licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Basis: the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) for local, non-commercial analysis and
training. Subset: T-6's 3,344 sampled clips, already on this machine, checked against T-6's pinned
digests. Actions: read locally, cut into frames and reduced to frame levels and counts. Nothing was
fitted. Published: original code, counts and medians. Not published: audio, file names, dog IDs,
frame levels or other features. **Open gap:** the clips were cut from YouTube and TikTok videos, and
the published sources do not document permission from the video owners. No other external material
was used.

## Handoffs and track record

- Track T-6, tests [H2](../../docs/protocol.md); parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6);
  related channel test [#49](https://github.com/lazarevtill/pets2human/pull/49); same blocker as
  [#48](https://github.com/lazarevtill/pets2human/pull/48). Plan commit `99c5a28`, harness `aef0c4f`,
  [PR #58](https://github.com/lazarevtill/pets2human/pull/58) (draft)
- Owner @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill. Checker pending
- Outputs: the frozen plan, the eligibility harness with synthetic tests, and the count JSON. Unresolved:
  the approvals, then the scoring step and its single run
- Check: the harness reran the plan's eligibility counts and matched them. The earlier count came from a
  throwaway script by the same agent, so this is a self-check, not an independent replay
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S01 and S12,
  [discovery review](../../DISCOVERY_REVIEWS.md) (no discovery changed)
