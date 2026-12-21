# Run: DogSpeak · does a random clip split overstate breed recognition on unheard dogs?

- Status: proposed (plan frozen; owner cleared the [source gap](#source-gap-and-owner-decision) for
  local use; not scored yet). The release audit below is complete.
- Species and scope: dogs; DogSpeak only; breed and sex are dataset metadata, not situation or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst
- Date: 2026-12-21. Runtime: Python 3.11+ for `fetch`, `audit` and `copies` (standard library only)
- Commands: `python3 -m experiments.dogspeak_split_audit copies DIR` (no audio), then `fetch DIR`,
  `audit DIR` and `score DIR`. Only `score` needs [pinned packages](../../experiments/dogspeak_requirements.txt)

## Plan, frozen before any model was fitted

**Question.** This tests [H2](../../docs/protocol.md): how much higher does breed recognition
score when clips are split at random than when whole dogs are held out? And does the random-split
score need breed at all?

**Competing explanations and predictions**

| Explanation of a high random-split score | Real breed labels, dogs held out | Meaningless labels, random split |
| --- | --- | --- |
| Barks carry breed | stays well above shuffled labels | falls to chance |
| The model recognizes each dog or its recording channel | falls towards shuffled labels | stays high |

Meaningless labels: every dog gets another dog's breed, so each dog still has one consistent label.

**Source.** [DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset), revision
`34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256
`558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`, CC BY-NC-SA 4.0, not gated.
The [paper](https://doi.org/10.1145/3746027.3758298) says clips come from YouTube and TikTok
channels showing one dog each, were denoised with AudioSep and cut out by a bark detector. No audio,
file name or dog ID is published here.

**Eligibility.** Dogs with at least 20 usable clips; 20 clips per dog, drawn at random with seed
20261221 from up to 26 candidates. Usable: at least 0.2 s, not silent, and not byte-identical to
another candidate. Result: 126 dogs, 2,520 clips. Dogs by breed (female / male): chihuahua 9 / 11,
German shepherd 9 / 17, husky 16 / 8, pitbull 13 / 12, shiba inu 14 / 17.

**Splits.** Same clips, features and classifier, five folds, 80% of clips in training either way.

- *Random:* each dog's 20 clips are dealt at random, four per fold, so every dog is in training.
- *Dog held out:* each dog is in one fold, balanced over the ten breed and sex cells.

**Features.** Per clip: subtract the mean; 25 ms Hann frames every 10 ms; 512-point power spectrum
of integer samples; 40 triangular mel bands, 100–7600 Hz; natural log of (band + 1); 20 DCT-II
coefficients; their mean and SD over frames, plus log duration (41 values).

**Classifier.** Standardize on training folds; multinomial logistic regression, L2, C = 1, balanced
class weights. Nothing is tuned, so there is no validation set. Each clip is scored once per arm.

**Primary metric.** Gap = macro-F1 (random) − macro-F1 (dog held out), pooled over the 2,520
clips. 95% percentile interval from 10,000 bootstrap resamples of dogs within breed, predictions
fixed.

**Shuffled-label control.** 1,000 permutations of breed between whole dogs of the same sex. Folds
are redrawn and both arms refitted each time. Chance = mean shuffled score with dogs held out.

**Decision rule**

- *Supported within scope:* the gap interval lies above 0.
- *Contradicted (falsifier):* the gap interval includes 0 or less and its upper end is below 0.05.
- *Inconclusive:* anything else.
- Read separately: breed transfers to unheard dogs if the held-out permutation p < 0.05. The random
  split mostly measures dog or channel recognition if meaningless labels keep at least half of its
  score above chance.

**Secondary and sensitivity checks**, reported whatever they show; they cannot change the verdict:

1. Sex instead of breed, permuted within breed.
2. An RBF support vector machine (C = 1, default gamma), 200 permutations.
3. The spread of both arms over 20 other fold seeds.
4. Exploratory: hold out consecutive file numbers within each dog. Neighbouring numbers may share a
   source video, but the release does not say so.

**Budget and stop.** One scoring run of a few CPU minutes, no retuning. Then one recount of the
decisive numbers by a second route.

**Already inspected before freezing**

- The whole-release copy audit below, and per-dog clip counts.
- In the 2,520 clips: duration, level, share of clipped samples and file number, including their
  correlation with breed (largest 0.25, for file number, which is not a feature). Dogs differ in level: a third
  of its variance lies between dogs, which already favours the recognition explanation.
- A near-copy search between dogs, limited to each clip's 10 closest spectral neighbours: five pairs
  match at r > 0.9, three of them across breeds. They stay in. They are 0.4% of clips.
- From the DogSpeak paper: its breed and sex tests held dogs out, and its sex scores are described as
  only marginally above 0.5. Its individual-dog test used random clips. A later paper quotes about
  52% for DogSpeak. The results tables were not read.

**Known limits before scoring.** One dog is one channel, so dog, microphone, room and upload
settings cannot be separated. Clips were already denoised and trimmed, so no background-only control is
possible. Neither arm says anything about situation, meaning or feeling.

## Amendment 1, 2026-12-21, before any model was fitted

An advisor review pointed out that one draw of the folds could decide the verdict, and that any gap
above 0 counted as support. The plan above stays as written; these rules replace the matching parts.

- **Fold draws.** Both arms are scored on 20 fold draws, seeds 20261221 to 20261240. The primary gap
  is the mean over the draws.
- **Interval.** Each of the 10,000 dog resamples recomputes that mean, with the same resampled dogs in
  every draw and arm.
- **Supported within scope:** the interval lies above 0, the mean gap is at least 0.05, **and** the gap
  is above 0 in all 20 draws.
- **Contradicted (falsifier):** the interval's upper end is below 0.05, so any gap is too small to matter.
- **Inconclusive:** anything else, including a gap whose sign depends on the fold draw.
- **Shuffled labels.** 200 permutations instead of 1,000. Each is averaged over 20 fold draws, so real
  and shuffled scores are the same statistic. This applies to breed and sex.
- **Support vector machine.** 20 fold draws with real labels; 200 permutations with one draw each, for
  the chance level only, without a p-value.
- Check 3 is now part of the decision rule. Everything else is unchanged.

## Source gap and owner decision

DogSpeak's authors license it CC BY-NC-SA 4.0, which allows non-commercial sharing and adaptation.
The clips were cut from other people's YouTube and TikTok videos: the paper describes a web crawler
collecting about 59,700 videos from 156 channels. On 2026-12-21 its collection sections were read and
its full text, the dataset card and the authors' repository README were searched for permission,
consent, ethics and platform terms. They say nothing about the channel owners' permission. The
authors were not asked. Whether their license covers local model training here is therefore unclear,
and the [source policy](../../SOURCES.md#source-use-and-attribution) then says not to ingest or train.

- **Done before this was treated as blocking:** 3,344 clips were downloaded and 2,520 measured locally.
  The eligibility counts and the near-copy search come from them.
- **Not affected:** the release audit, which reads only the authors' metadata and published checksums.
- **Decision, 2026-12-21, before any model was fitted:** @lazarevtill, told of this gap, allowed local,
  non-commercial training on S01 for T-6. Basis: the authors' CC BY-NC-SA 4.0 license. No audio,
  features or model may be published. The gap itself stays open for any other use.

## Release audit: complete, descriptive

`copies` compares the published SHA-256 of all 77,202 files; no audio is needed. Counts cover clips
of at least 0.2 s.

| Count | Result |
| --- | --- |
| Sounds stored more than once, byte for byte | 108 sounds, 245 clips |
| of those, shared between dogs | 3 sounds, 13 clips, 12 dogs |
| shared between dogs of different breeds, and of different sexes | 2 sounds |
| most dogs on one sound | **8 dogs, all five breeds, both sexes** |

One 1.66 s recording cannot come from eight dogs, so at least seven of the eight dog labels are
wrong. The labels split across five breeds and evenly by sex, so at least five breed labels and four
sex labels are wrong too. The paper calls the dog IDs "guaranteed" because each channel shows one
dog; this sound is a counterexample. A stock sound effect would explain it, but that was not checked. Exact
copies are rare (13 of 77,202 clips between dogs), so they cannot explain a large split gap.
Re-encoded copies are not counted; the near-copy search suggests more exist. A separate script
recounted the table from the saved listing and agreed. That is a self-check.

## Results

Not scored yet.

## Handoffs and track record

- Track T-6, tests [H2](../../docs/protocol.md); frozen plan commit `c152405`; [PR #6](https://github.com/lazarevtill/pets2human/pull/6)
- Owner @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5). Checker: open; the copy
  recount above is a self-check
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S01 and S12,
  [discovery review](../../DISCOVERY_REVIEWS.md) (no change proposed)
