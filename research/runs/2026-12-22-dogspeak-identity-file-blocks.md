# Run: DogSpeak · is dog identity mostly recording locality? Random clips versus distant file blocks

- Status: **blocked before scoring** by the local training guard ([blocker](#blocker-2026-12-22-before-any-model-was-fitted)).
  Plan frozen in `62fdd456` before any model was fitted for this question
- Species and scope: dogs; DogSpeak (S01) only; the same 126 dogs and 2,520 clips as
  [T-6](2026-12-21-dogspeak-split-inflation.md). "Dog" is the release's dog ID, which is one
  channel. Nothing here concerns situation, meaning or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as owner's agent, data steward and analyst. Checker: pending
- Date: 2026-12-22. Runtime: Python 3.13, [pinned packages](../../experiments/dogspeak_requirements.txt)
- Command (after the code commit): `python -m experiments.dogspeak_identity_blocks DIR`, where DIR
  holds T-6's `metadata.csv` and `clips/` outside Git

## Question

Recognizing which DogSpeak dog made a clip is easy when training and test clips are drawn at random
from the same dog, because neighbouring clips may come from the same video, room and microphone.
**When a dog's training clips come from one end of its file range and its test clips from the other,
how much of the random-split identity score above chance remains?**

This is a within-dog version of protocol [H2](../../docs/protocol.md): a random split against a
time/source ablation. It needs no new recordings and no new labels.

## Claim under test and competing explanations

| Explanation | Distant blocks (B) against random clips (R) |
| --- | --- |
| Identity is mostly recording locality: neighbouring clips share video, room, microphone and noise | B falls far towards chance; ratio well below 1 |
| Identity is a stable property of the dog's voice, or of the whole channel | B close to R; ratio near 1 |
| File order is arbitrary, so the blocks do not separate recordings | B close to R for a reason unrelated to identity; the order check below finds no locality |
| Dog aging or equipment change over a channel's lifetime | B below R, without telling the two apart |

## Data, version and terms

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) by Lekhak, Wang, Dang and
Zhu, revision `34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256
`558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`, described in the
[DogSpeak paper](https://doi.org/10.1145/3746027.3758298) (S12). License
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Basis: the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) for local, non-commercial analysis and
training. **Open gap:** the published sources do not document permission from the YouTube and
TikTok video owners. Only aggregate counts, scores and intervals are published; no audio, file
name, file number, dog ID, feature, prediction or model.

## Eligibility

T-6's admission, reused unchanged (`dogspeak_split_audit.admit`): dogs with at least 20 usable
clips; 20 clips per dog drawn with seed 20261221; usable means at least 0.2 s, not silent and not a
PCM copy within the sample; the candidate files must match T-6's pinned digest. Result: 126 dogs,
2,520 clips. File numbers are the leading integer of each release file name in `metadata.csv`.

## Splits (groups: clips within each dog; every dog is in training and test in every arm)

- **R, random clips.** For each draw, each dog's 20 clips are shuffled; 10 train, 10 test. 20 draws,
  seeds 20261221 to 20261240 (`numpy.random.default_rng(seed)`, one permutation per dog in
  admission order).
- **B, distant file blocks.** Each dog's 20 clips are ranked by file number. The 10 lowest train and
  the 10 highest test; then the reverse. B is the mean of the two directions.

## Model

T-6's 41 features (`dogspeak_split_audit.features`: mean and SD of 20 mel cepstra plus log
duration). Standardized on the training clips of each split (`StandardScaler`). Multinomial logistic
regression, L2, C = 1, balanced class weights, `max_iter=5000`, over 126 dogs. Nothing is tuned, so
there is no validation set. 22 fits in total.

## Metric, uncertainty and decision rule

- **Metric:** balanced top-1 accuracy over 126 dogs (mean per-dog share of its 10 test clips named
  correctly); chance 1/126. Secondary metric: top-5 accuracy, chance 5/126.
- **Primary:** ratio = (B − 1/126) / (R − 1/126), with R the mean over 20 draws.
- **Interval:** 95% percentile interval from 10,000 resamples of the 126 dogs with replacement
  (seed 20261221) over the stored per-dog hit counts; R, B and the ratio are recomputed in each
  resample. Predictions are fixed, so variation from refitting is left out.
- **Decision rule (top-1 ratio only):**
  - *Recording locality explains much of identity* (supported within scope) if the upper end of the
    interval is below 0.5.
  - *Identity transfers across distant parts of the file order* if the lower end is at least 0.8.
  - *Inconclusive* otherwise, and also if R's own interval does not lie above chance.
- **Reading condition, fixed now:** the transfer reading names file order, not videos. It is read as
  "across distant parts of a channel" only if the order check below finds locality (interval above
  0). If the order check finds none, a high ratio says only that file order does not matter.

## Also reported, cannot change the verdict

1. **Order check (no model).** Within each dog, Spearman correlation over its 190 clip pairs between
   file-number distance and Euclidean distance of the 41 features standardized over all 2,520 clips.
   Mean over dogs, with a 95% interval from 10,000 dog resamples. Above 0 means acoustically closer
   clips sit closer in file order.
2. **Secondary subset:** the 31 dogs with at least 500 clips in the release, whose blocks are further
   apart. Ratio and interval from the same stored predictions, resampling those dogs only.
3. Top-5 accuracy of R and B and the top-5 ratio, with intervals.
4. Each B direction separately; R's range over the 20 draws.
5. Distance between blocks: median share of a dog's release file range covered by its 20 clips,
   median release files between the two blocks at their boundary, and between the block medians,
   for all dogs and the subset.

## Rival explanations and known limits before scoring

- File order is only a proxy for source video and upload time. The release does not say how files
  were numbered.
- One dog is one channel, so voice, room, microphone and editing habits of the channel are not
  separable. Aging and equipment change both lower B.
- For dogs with few release clips the blocks are close in file order. At the boundary, the median
  gap is 4 release files (see below), so some test clips may share a video with training clips; the
  secondary subset addresses this.
- Re-encoded near copies within a dog are not removed; if adjacent in file order they raise R.
- B's training block may contain fewer recordings than R's training set. That is part of what
  "locality" means here and is not separated from distance.

## Data already inspected before freezing

- The [T-6 record](2026-12-21-dogspeak-split-inflation.md) in full, including its exploratory
  consecutive-file-number breed score (0.487 against 0.499 for random clips) and its note that the
  DogSpeak paper's individual-dog test used random clips and that a later paper quotes about 52% for
  DogSpeak. The DogSpeak paper's identity tables were not read.
- Titles of open DogSpeak pull requests (#47 to #49, #56 to #59). None concerns dog identity.
- Metadata and counts only, today, by a throwaway script outside the repository: all 156 dogs in the
  release have unique, contiguous, non-overlapping file numbers. Admission reproduced 126 dogs and
  2,520 clips (164 too short, 12 PCM copies, 4 dogs left short). Release clips per admitted dog:
  min 20, median 121.5, max 11,914; 31 dogs have at least 500 (shiba inu 12, husky 9, chihuahua 4,
  pitbull 3, German shepherd 3). Share of a dog's file range covered by its 20 clips: min 0.675,
  median 0.937, max 1.0; all 20 lie inside the dog's range. Release files between the blocks at
  their boundary: min 1, median 4, max 549.
- No feature was computed and no model fitted for this question. No identity score was seen.

## Stop rule and budget

Score once, at most 2 processes, about 15 minutes. No retuning. If the run crashes, only bugs may be
fixed and the run repeated; the record will say so. Anything decided after the scores are seen is
labeled exploratory.

## Blocker, 2026-12-22, before any model was fitted

The plan above is unchanged. Writing the harness `experiments/dogspeak_identity_blocks.py` was refused
by the local ml-pipeline training guard ("nothing is fit before Gate A"). The git-ignored
`ml_pipeline/PIPELINE.md` in this worktree holds, word for word, the three gate lines the run's
orchestrator supplied. The guard's negation filter matches "waiting" in "without waiting", so it
reads none of them as given. The same cause stopped #33, #37, #43, #48 and #57. As instructed, the
guard was neither switched off nor worked around.

- **Done:** plan frozen and pushed; metadata and counts listed above; the harness was drafted but
  never written to disk, run or committed.
- **Not done:** no feature computed for this question, no model fitted, no score seen, no order check.
- **Exact missing input:** an entry in that file, recorded by the user, that the guard accepts for
  all three gates (A, B and C) and that avoids its negation words such as "waiting"; or the user runs
  the scoring step.
- **Next:** with an accepted entry, write the harness and synthetic tests as frozen, commit them
  before scoring, score once and complete the records. LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md
  are deferred to that result, as in #57.

## Handoffs and track record

- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent: T-6 ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)); plan commit: `62fdd456`
- Owner @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), which froze the plan, checked
  data, counts and terms, and stopped at the guard. Checker: pending; nothing scored to check
- Records: LOG.md, SOURCES.md (S01, S12) and DISCOVERY_REVIEWS.md deferred to the result
