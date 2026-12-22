# Run: DogSpeak · is dog identity mostly recording locality? Random clips versus distant file blocks

- Status: **inconclusive** under the frozen rule ([results](#results-2026-12-22)). Plan frozen in
  `62fdd456` before any model was fitted for this question; harness committed in `208d778` before
  scoring; scored once. Scoring was first [blocked by the local training guard](#blocker-2026-12-22-before-any-model-was-fitted)
- Species and scope: dogs; DogSpeak (S01) only; the same 126 dogs and 2,520 clips as
  [T-6](2026-12-21-dogspeak-split-inflation.md). "Dog" is the release's dog ID, which is one
  channel. Nothing here concerns situation, meaning or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as owner's agent, data steward and analyst. Checker: a second Claude agent
  (Opus 5.5), not blind, replayed the score byte for byte ([handoffs](#handoffs-and-track-record))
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

## Resumed, 2026-12-22: scoring delayed, plan unchanged

Scoring was delayed because the training guard refused the orchestrator's first override wording,
not because of anything in the plan. The plan text above is unchanged. A second runner agent,
Claude Code (Opus 5.5), resumed the track on 2026-12-22. The git-ignored gate file now holds the
orchestrator's corrected wording, which records the user's request of that day for fully automatic
research, and the guard accepts it. Before any model was fitted the agent confirmed that no score existed (only `62fdd456` and
`23a01cf9` on the branch, no result file), re-checked the data (the `metadata.csv` digest; 156
release dogs; admission again 126 dogs and 2,520 clips with 164 too short, 12 PCM copies and 4 dogs
left short; 31 admitted dogs with at least 500 release clips) and the S01 terms. It then wrote the
harness and synthetic tests as frozen, committed them in `208d778` and scored once.

Implementation choices fixed in that commit, before any score was seen:

- R draws one `rng.permutation(20)` per dog in admission order and trains on the clips whose
  permuted value is below 10.
- The 10,000-dog resampling matrix (seed 20261221) is shared by R, B, the ratio, top-5 and the order
  check. The 31-dog subset uses its own resample with the same seed.
- Block distances are counted in each dog's release files, not in file numbers. The pre-plan
  numbers "min 1, median 4, max 549" were differences in file number. Counted as files strictly
  between the blocks, they are 0, 3 and 548, as the checker noted. Item 5 reports the latter.
- The run used `python -I` with the repository put on `sys.path` (command below), because Python
  that reads downloaded data runs isolated here. The module is the same.

## Results, 2026-12-22

Scored once: 22 fits, 2 processes, 47 s wall clock. Every fit converged, with at most 63 solver
iterations against the cap of 5,000. Aggregate output:
[`2026-12-22-dogspeak-identity-file-blocks.json`](2026-12-22-dogspeak-identity-file-blocks.json).
Intervals are 95% percentile intervals from 10,000 resamples of dogs, with predictions held fixed.

**Verdict under the frozen rule: inconclusive.** The top-1 ratio is 0.833 (0.762 to 0.903). Its upper
end is above 0.5, so the locality reading is not met. Its lower end is below 0.8, so the transfer
reading is not met either. R lies well above chance, so that clause does not apply.

| 126 dogs, top-1, chance 0.008 | Score | 95% interval |
| --- | --- | --- |
| R, random clips (mean of 20 draws; range 0.243 to 0.267) | 0.256 | 0.228 to 0.286 |
| B, distant file blocks (mean of both directions) | 0.215 | 0.185 to 0.245 |
| B, lowest 10 train / highest 10 train | 0.201 / 0.229 | not computed |
| **Ratio (B − chance) / (R − chance)** | **0.833** | **0.762 to 0.903** |

Also reported. None of these can change the verdict:

1. **Order check:** mean within-dog Spearman correlation between file-number distance and feature
   distance 0.067 (0.044 to 0.090). It is above 0 in 86 of 126 dogs. Clips that sound alike sit
   slightly closer in file order, so file order carries some locality, though weakly. Had the
   transfer bar been met, the reading condition would have named "distant parts of a channel".
2. **31 dogs with at least 500 release clips:** R 0.260 (0.193 to 0.336), B 0.227 (0.173 to 0.289),
   ratio 0.870 (0.767 to 0.996). Chance is still 1/126, because the model chooses among all dogs.
3. **Top-5,** chance 0.040: R 0.466 (0.434 to 0.498), B 0.420 (0.383 to 0.456), ratio 0.893
   (0.838 to 0.945).
4. **Directions and draws:** B 0.201 when the lowest block trains and 0.229 when the highest trains.
   R ranges from 0.243 to 0.267 over 20 draws.
5. **Distance between blocks, in release files of each dog.** For all dogs: the 20 clips cover a
   median 0.937 of the dog's file range (min 0.675). The median number of files strictly between the
   blocks at the boundary is 3 (0 to 548). Block medians are a median 53.5 files apart (10 to 4,538).
   For the 31-dog subset: coverage 0.931 (min 0.675), 44 files at the boundary (1 to 548), and block
   medians 574.5 files apart (248 to 4,538).

**Reading, no stronger than the evidence.** With this pipeline (41 cepstral summary features and one
linear model), clips from the opposite end of a dog's file order keep most of the identity score
above chance. *Post-hoc, not part of the frozen rule, which has no bar at 1:* the dog-resampled
interval (0.762 to 0.903) lies below 1, and both block directions (0.201 and 0.229) score below R's
lowest of 20 draws (0.243). This points to some of the random-clip score depending on nearness in
file order. It rests on only 2 block fits and an interval that holds the 22 fits fixed, so it is a
direction, not a tested claim. The following comparison is *exploratory* and was not planned as a
test. The subset, whose blocks are hundreds of files apart, gives a similar ratio (0.870), so
adjacent clips at the block boundary do not visibly carry the high ratio. The subset's interval is
wide. What carries over may be the dog's voice or the channel's microphone, room and editing; one
dog is one channel, so these are not separated. None of this concerns situation, meaning or intent.

**Controls and remaining confounds.** The controls are chance (1/126 top-1 and 5/126 top-5), the
reversed block direction, and the order check showing that file order carries some locality. The
remaining confounds were listed before scoring. File order is only a proxy for source video. Channel
style and voice are confounded. Near-copies within a dog are not removed. B trains on fewer
recordings than R. The interval leaves out the variation that comes from refitting.

### Limits

- The video and upload time of each clip are unknown, so "distant" means distant in file order only.
  For the median dog, 3 release files separate the blocks at the boundary.
- One dog is one channel. The score cannot say whether a dog's voice or its owner's recording setup
  is recognized.
- The 20 clips per dog and the features are T-6's. A richer model may rely on locality more or less.
- Only 2 block fits exist, against 20 random draws. The intervals resample dogs, not fits.
- One scoring run. A second Claude agent replayed it with byte-identical output (see handoffs), on
  the same data with the same agent kind and pipeline, so that shows reproducibility, not
  independence.

### One next discriminating test

On the 31 dogs with at least 500 release clips, fetch new clips from three file-order bands: the
first 10% of the dog's range, a band next to it, and the last 10%. Train on the first band and test
on the other two. If identity is recording locality, the ratio falls as file distance grows. If it
is a stable channel or voice signature, the ratio stays flat. The distance bands and the slope bar
must be frozen before fetching. Adjacent bands are the positive control for locality.

### Reproduce

```sh
python -m pip install -r experiments/dogspeak_requirements.txt
python -m experiments.dogspeak_split_audit fetch DIR   # T-6's pinned sample, outside Git
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.dogspeak_identity_blocks import main; main()" DIR \
  > research/runs/2026-12-22-dogspeak-identity-file-blocks.json   # from the repository root
python -m unittest tests.test_dogspeak_identity_blocks   # synthetic; skips without numpy
```

`python -m experiments.dogspeak_identity_blocks DIR` is equivalent when DIR holds nothing executable.
The synthetic tests check four things. The two block masks are complements. Random halves give every
dog 10 training clips. The ratio and verdict follow the frozen bars. A planted drift along file order
lowers B, not R, and is caught by the order check. They also check that block distances are counted
in release files rather than file numbers.

### Sources and permission

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) (S01) by Lekhak, Wang, Dang
and Zhu, revision `34c9047`, described in their [paper](https://doi.org/10.1145/3746027.3758298) (S12;
cited for the dataset description only; its identity tables were not read), under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Basis: the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) for local, non-commercial analysis and
training. Subset: `metadata.csv` (pinned SHA-256) and T-6's 2,520 admitted clips of 126 dogs. These
were already on this machine from T-6 and were not downloaded again. Actions: the clips were read
locally and reduced to 41 features each. Twenty-two logistic regressions were fitted locally in one
scoring run, and the predictions were reduced to aggregate scores. Published here are counts, scores,
intervals and original code. Not published: audio, file names, file numbers, dog IDs, features,
predictions and models. Nothing adapted from the dataset is shared. **Open gap:** the published sources
do not document permission from the YouTube and TikTok video owners.

## Handoffs and track record

- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent: T-6 ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)); plan commit: `62fdd456`; harness commit: `208d778`
- Owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill, who is accountable. The
  first runner froze the plan, checked data, counts and terms, and stopped at the guard. The second
  runner resumed on 2026-12-22. It re-checked data and terms, wrote and committed the harness and
  tests, scored once and wrote these results. The roles overlap, because one agent kind held all of
  them
- Checker: a second Claude agent (Opus 5.5) checked head `d4c6e5066e392d58e6c25c3a32257e8aeffe87585f1c975d6dbe972c2e9c8578` on 2026-12-22, not
  blind (it saw the result). It reran the test runner (all modules, including the 5 new synthetic
  tests) and the link checker (0 broken), compared commit order and the frozen plan text with the
  harness, checked every reported number against the JSON and checked the diff for private data. It
  replayed the scoring once with `python -I` on the local DogSpeak sample (pinned `metadata.csv`
  digest; numpy 2.3.5, scipy 1.16.3, scikit-learn 1.7.2): 44.6 s, output byte-identical to the
  committed JSON, then deleted. The replay was not a new scoring decision. It found no blocker and
  two minor issues, both fixed in place: the reading leaned on excluding 1, which the frozen rule
  does not contain (now labelled post-hoc), and the records still said the checker was pending. It
  could not check that the score was produced only once before `d4c6e50`; commit times and the
  identical replay are consistent with that. An earlier check of the plan at `23a01cf` found the
  file-number distance wording corrected above
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log) (S01, S12) and
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) each have one row for PR #65; README unchanged
