# Run: DogSpeak · does dog identity fade with file-order distance? Near and far bands, no trained model

- Status: **identity transfers across distant parts of a channel**, under the frozen rule
  ([results](#results-2026-12-23)). The locality reading is contradicted within scope at band scale
  (near clips about 120 files from the reference, far clips about 1,000); locality at the scale of one
  source video is barely tested. Plan frozen in `ba8aab6` before any clip was fetched; harness and
  tests committed in `dba1cc8` before any feature or score was computed; scored once
- Species and scope: dogs; DogSpeak (S01) only; the release dogs with at least 500 clips. "Dog" is
  the release's dog ID, which is one channel. Nothing here concerns situation, meaning or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check. A separately started
  checker agent replays the PR afterwards
- Date: 2026-12-23. Python 3.13.13, numpy 2.4.6 (the scoring needs numpy only; the self-check also
  used soundfile)
- Command as planned in `ba8aab6` (after the code commit): `python -I -m experiments.dogspeak_file_bands score DIR` from the
  repository root, where DIR holds `metadata.csv` and `clips/` outside Git
- Command as run (replaces the planned one; same module, see the implementation notes): `python -I -c "import sys; sys.path.insert(0, '.'); from experiments.dogspeak_file_bands import main; main()" score DIR`
  from the repository root, where DIR holds `metadata.csv`, `listing.csv` and `clips/` outside Git
  (see [Reproduce](#reproduce))
- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)). This is #65's stated next test.
  This PR: [#83](https://github.com/lazarevtill/pets2human/pull/83)
- Outputs: [scored run](2026-12-23-t65-file-band-distance.json), SHA-256
  `a431c8927ba7758429616bc28664b8a7da2f69a5d354668c650339e4afde2035`;
  [exploratory run](2026-12-23-t65-file-band-distance-exploratory.json), SHA-256
  `7455eaff3469ff5b40f088712132fc86d73c892917f45a6739ed59ce88d3139f`

## Question

T-65 trained on one end of each dog's file order and tested on the other end. It kept 0.83
(0.76 to 0.90) of the random-clip identity score above chance. That run had no near-distance
comparison, so it could not show how fast identity fades with distance in file order.

**In the DogSpeak dogs with at least 500 release clips, do a dog's clips from the band right after
its reference band match it better than clips from the far end of its file range?** The match is a
nearest-centroid swap test. No model is trained or tuned.

## Claim under test and competing explanations

| Explanation | Far band (F) against near band (N) |
| --- | --- |
| Identity is mostly recording locality: neighbouring files share video, room, microphone and noise | acc_F falls far toward 0.5; ratio well below 1 |
| Identity is a stable voice or channel signature | acc_F stays near acc_N; ratio near 1 |
| File order does not track recordings at all | ratio near 1, and the within-dog distance control finds F no farther from R than N |
| Aging or equipment change over a channel's life | ratio below 1, without telling these apart from locality |

## Data, version and terms

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) by Lekhak, Wang, Dang and
Zhu, revision `34c9047dcff6744700ce772d6acb313884ba8b14`. `metadata.csv` SHA-256
`558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05` (3,738,829 bytes), checked on
2026-12-23. Described in the [DogSpeak paper](https://doi.org/10.1145/3746027.3758298) (S12).
License [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Basis: the owner's [S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) (PR #17) for local,
non-commercial analysis. This run pins the revision, credits the authors and S12, publishes only
aggregates and original code, and trains nothing. **Open gap:** the published sources do not
document permission from the YouTube and TikTok video owners. No clip, feature, file name, file
number or dog ID goes into Git, the JSON output or the PR. No new source ID is needed.

Clips are fetched once into a new local cache folder outside Git. Each file is checked against the
SHA-256 that the Hugging Face file listing publishes at the pinned revision. Count, total size and
a digest of the sorted (file, SHA-256) list are recorded with the results.

## Eligibility

- Dogs: every dog ID with at least 500 rows in the pinned `metadata.csv`. That is 32 dogs. T-65
  reported 31 such dogs among T-6's 126 admitted dogs. The 32nd is a shiba inu that T-6's admission
  left short. It cannot be named without T-6's audio, so all 32 enter and this run's own admission
  decides.
- Excluded clips: every file that T-6's `sample()` drew as a candidate (3,344 files, including its
  spares). This is a superset of T-6's 2,520 admitted clips, so every clip here is new.
- Bands: per dog, n release files are ranked by their leading file number, k = 0 to n − 1.
  Reference R: 10k < n (first 10%). Near N: n ≤ 10k < 2n (next 10%). Far F: 10k ≥ 9n (last 10%).
- Candidate order: `random.Random(20261223)`. Dogs in sorted dog-ID order, bands in the order R, N,
  F. Each band's eligible files are sorted by file number, then shuffled with that one generator.
  The first 30 per band are candidates: 32 × 3 × 30 = 2,880 files. Only these are fetched.
- Admission, in shuffled order, by T-6's usability rules: a clip is dropped if it is not mono
  16-bit 16 kHz, shorter than 0.2 s, silent (all samples zero), or a PCM copy of another fetched
  candidate (all copies are dropped, as in T-6). The first 20 usable clips of each band are kept.
  A dog with fewer than 20 usable clips in any band is dropped and counted. If fewer than 10 dogs
  remain, the question is blocked.

## Features

T-6's 41 features (`dogspeak_split_audit.features`: mean and SD of 20 mel cepstra plus log
duration), with the mean of cepstrum 0 dropped, as T-9 dropped level. That leaves 40. Each feature
is z-scored over all admitted clips of all dogs and bands, without labels. Nothing is fitted or
tuned. No classifier is used, so the local training guard does not apply.

## Comparison (the swap rule of T-9, one test clip at a time)

R_i is the mean of dog i's 20 reference clips. For dogs i ≠ j, a test clip t_i of dog i and a test
clip t_j of dog j, both from band N:

- correct if |t_i − R_i|² + |t_j − R_j|² < |t_i − R_j|² + |t_j − R_i|², half a point for a tie.

Each dog pair gives 20 × 20 = 400 clip pairings. acc_N is the mean over all dog pairs of each
pair's share correct. acc_F is the same with band F. Chance is 0.5. The reference band is never
tested, so every test clip is held out from the centroid it is compared with.

## Metric, uncertainty and decision rule

- **Primary:** ratio = (acc_F − 0.5) / (acc_N − 0.5).
- **Interval:** 95% percentile interval from 10,000 resamples of dogs with replacement
  (`numpy.random.default_rng(20261223).multinomial`). In a resample a pair of distinct original
  dogs counts w_i × w_j times, where w is how often each dog was drawn. acc_N, acc_F and the ratio
  are recomputed in each resample. Clips and centroids stay fixed.
- **Decision rule (T-65's thresholds):**
  - *Locality explains much of identity* (supported within scope) if the upper end of the ratio
    interval is below 0.5.
  - *Identity transfers across the file range* if the lower end is at least 0.8.
  - *Inconclusive* otherwise, and also if the lower end of acc_N's interval is not above 0.5.
- **Reading condition, fixed now:** the transfer reading says "across distant parts of a channel"
  only if control 1 below finds locality (its interval above 0). Otherwise it says only that file
  order does not matter here.
- **Falsifiers:** a lower end of at least 0.8 falsifies "identity is mostly locality" for these
  dogs and features. An upper end below 0.5 falsifies "a stable signature carries identity across
  the file range".

## Controls, reported whatever they show; none can change the verdict

1. **Within-dog distance, the locality positive control.** Per dog, the mean squared distance of
   its N clips and of its F clips to its own R centroid. Reported: the mean over dogs of
   ln(d_F / d_N), with an interval from the same 10,000 dog resamples, and the number of dogs with
   d_F > d_N. Above 0 means far clips sound less like the reference than near clips do.
2. **Duration-only arm.** The same swap test on the z-scored log duration alone: acc_N, acc_F and
   the ratio, with intervals.
3. **Band centroid against band centroid.** t_i is replaced by the mean of dog i's 20 test clips,
   so each dog pair gives one comparison. acc_N, acc_F and the ratio, with intervals.
4. **Label-shuffle null.** 1,000 permutations of whole test bands among dogs
   (`numpy.random.default_rng(20261224)`), the same permutation for N and F; reference centroids
   stay in place. Reported for acc_N and acc_F: null mean, 95% range and
   p = (1 + draws at or above the observed value) / 1,001.

## Robustness and exploratory items, fixed now; none can change the verdict

5. All 41 features, with level kept (T-65's feature set): acc_N, acc_F and the ratio.
6. Distance in release files between the median ranks of the sampled R and N clips and of the
   sampled R and F clips: minimum, median and maximum over dogs.
7. Per dog, the mean swap accuracy over its partners in N and in F; the number of dogs lower in F.
8. Admission counts: candidates fetched, drops by reason, dogs dropped.

## Forecast

acc_N about 0.9, acc_F about 0.8, ratio about 0.75 (interval roughly 0.6 to 0.9), so
inconclusive. Control 1 above 0.

## Split and groups

Groups are dogs. Every admitted dog has a reference band and two held-out test bands. The test
bands are the reserved data. They are scored once. Nothing is tuned, so no validation set exists.
Dog-level resampling carries the uncertainty. Video IDs are not published, so the bands are a proxy
for recordings, not a split by video.

## Rival explanations and known limits before scoring

- File order is only a proxy for source video and upload time. The release does not say how files
  were numbered. T-65's order check found weak locality (Spearman 0.067, 0.044 to 0.090).
- One dog is one channel. Voice, room, microphone and editing are not separable.
- N is adjacent to R, so some N clips may share a video with R clips. That is the point of the
  positive control, but it also means acc_N may be lifted by near-copies that the PCM rule misses.
- Aging and equipment change both lower acc_F. They are not separated from locality.
- The swap test asks only "which of two dogs", not "which of 32", so its scale differs from T-65's
  top-1 score. Only the ratio is compared.
- The intervals resample dogs, with clips fixed. Variation from drawing other clips is left out.

## Data already inspected before freezing

- The T-65 record and its JSON (ratio 0.833, 0.762 to 0.903; order check 0.067; 31-dog subset
  ratio 0.870, 0.767 to 0.996), the T-6 record and the T-9 swap rule in
  `experiments/cat_identity_one_household.py`.
- On 2026-12-23, `metadata.csv` only, by a throwaway count script outside the repository: 77,202
  rows and 156 dogs; 32 dogs have at least 500 rows (13 shiba inu, 9 husky, 4 chihuahua,
  3 pitbull, 3 German shepherd), 528 to 11,914 rows each; file numbers are unique within each of
  these dogs; T-6's `sample()` gives 3,344 candidate files; after excluding them the smallest band
  of any eligible dog has 46 files.
- No audio was fetched. No feature, distance or score was computed for this question.

## Stop rule and budget

Fetch at most 2,880 clips plus the file listing of the eligible dogs' folders, with at most 3
connections at a time, in the background. Score once, one process, a few minutes. If the run
crashes, only bugs are fixed and the run is repeated; the record will say so. Anything decided
after the scores are seen is labelled exploratory.

## Fetch and implementation notes, before scoring

- Fetch, 2026-12-23: the Hugging Face file listing of the 33 release folders of the 32 eligible
  dogs (one dog is split over two folders) at the pinned revision, then the 2,880 candidate clips with 3
  connections, about 10 minutes. Every clip matched its published digest: 2,880 files,
  143,965,020 bytes, SHA-256 of the sorted (file, SHA-256) list
  `911d8d301b8c08e68b72dd12d83c8eef3038dd0238d16b84747b5a8e9060f0a0`. The scoring step repeats
  this check and prints the same digest.
- Choices fixed in the harness commit `dba1cc8`, before any feature or score was computed:
  - The command uses `python -I` with the repository put on `sys.path`, because Python that reads
    downloaded data runs isolated here. The plan's `-m` form is the same module.
  - "Unreadable" covers any file that the `wave` module cannot open as mono 16-bit 16 kHz.
  - Hugging Face lists files stored outside LFS with a Git SHA-1, not a SHA-256, so the digest
    check uses the Git blob hash for those. The three unreadable candidates later turned out to be
    such files, and empty.
  - Drops are counted over all 2,880 candidates, not only up to each band's 20th usable clip.
  - The null uses one set of 1,000 permutations for both N and F.
- The harness was tested on synthetic data only before scoring. The swap rule is computed as
  (t_i − t_j)·(R_i − R_j) > 0, which a test checks against the literal distance rule.

## Results, 2026-12-23

Scored once: one process, 55 s wall clock. Aggregate output:
[`2026-12-23-t65-file-band-distance.json`](2026-12-23-t65-file-band-distance.json). Intervals are
95% percentile intervals from 10,000 resamples of dogs, with clips fixed.

**Admission.** All 32 dogs kept 20 usable clips in each band: 1,920 clips. Among the 2,880
candidates, 100 were shorter than 0.2 s, 4 were PCM copies and 3 were empty. No dog was dropped. So
the analysis has 32 dogs, not 31: the shiba inu that T-6 left short passes here.

**Verdict under the frozen rule: identity transfers across distant parts of a channel.** The lower
end of the ratio interval (0.864) is above 0.8. Control 1 lies above 0, so the reading condition
names "distant parts of a channel".

| 32 dogs, 496 dog pairs, 400 clip pairings each; chance 0.5 | Score | 95% interval |
| --- | --- | --- |
| acc_N, near band (10–20% of the file range) | 0.876 | 0.818 to 0.920 |
| acc_F, far band (90–100%) | 0.862 | 0.814 to 0.902 |
| **Ratio (acc_F − 0.5) / (acc_N − 0.5)** | **0.963** | **0.864 to 1.092** |

The forecast was wrong. It expected acc_F near 0.8 and a ratio near 0.75. The far band lost almost
nothing.

### Controls, as planned; none changes the verdict

1. **Within-dog distance (locality positive control).** Far clips lie farther from their own dog's
   reference centroid than near clips do. The mean ln(d_F / d_N) is 0.113 (0.026 to 0.195), about
   12% more squared distance. This holds in 23 of 32 dogs. So file order does carry acoustic
   drift. It just does not erase what tells the dogs apart.
2. **Duration only.** acc_N 0.579 (0.522 to 0.636), acc_F 0.612 (0.550 to 0.674), ratio 1.42
   (0.99 to 2.77). Length alone carried a weaker cue. This control cannot quantify its contribution to the main score.
3. **Band centroid against band centroid.** acc_N 0.970 (0.906 to 1.000), acc_F 0.992 (0.971 to
   1.000), ratio 1.05 (0.96 to 1.21). Averaged over 20 clips, the dogs are told apart almost
   perfectly in both bands.
4. **Label-shuffle null, 1,000 permutations of whole test bands.** acc_N: null mean 0.500, 95% range
   0.420 to 0.575, p = 0.001. acc_F: null mean 0.499, 0.419 to 0.576, p = 0.001. Both observed
   scores lie above every permutation.

### Robustness items, as planned

5. **All 41 features, level kept (T-65's set):** acc_N 0.881 (0.825 to 0.924), acc_F 0.868 (0.822 to
   0.905), ratio 0.964 (0.869 to 1.090). Dropping level changes nothing.
6. **Distance between bands, in release files between the median ranks of the sampled clips.** R to
   N: median 119.5 files (56.5 to 1,244). R to F: median 1,063 (475 to 10,956.5). So the near band
   is next to the reference band, but its clips are still about 120 files away from the reference
   clips.
7. **Per dog,** mean swap accuracy over its partners: near median 0.885 (0.589 to 0.971), far
   median 0.873 (0.728 to 0.973). 22 of 32 dogs score lower in the far band.

### Exploratory, chosen after the scores were seen

Output: [`2026-12-23-t65-file-band-distance-exploratory.json`](2026-12-23-t65-file-band-distance-exploratory.json),
code: [`dogspeak_file_bands_explore.py`](../../experiments/dogspeak_file_bands_explore.py). These
do not change the verdict.

- **Same band, closer clips.** Item 6 showed that "near" means about 120 files. To look at shorter
  range, each reference clip was matched against its own band's centroid with that clip left out.
  Reference clips of a dog lie a median 37 files apart (15 to 400). Score 0.906 (0.871 to 0.936).
  Against that, the far band keeps 0.89 (0.81 to 0.97) and the near band 0.93 (0.81 to 1.02) of the
  score above chance. The left-out centroid uses 19 clips, not 20. This hints at a small
  short-range effect, under 100 files, but it is one look, not a test.
- **Same-breed pairs only (126 pairs).** A pair of different breeds might be told apart by breed
  alone. Within breeds: reference band 0.868 (0.817 to 0.915), near 0.802 (0.704 to 0.888), far
  0.805 (0.725 to 0.876), ratio far over near 1.01 (0.83 to 1.31). Scores are lower within breeds,
  but the far band still matches as well as the near band.

### Reading, no stronger than the evidence

In these 32 dogs, with these 40 features and no trained model, a dog's clips from the far end of
its file range match it almost as well as clips from the band right after its reference band. File
order carries some acoustic drift (control 1), but the cue that separates dogs survives it. Breed
alone does not explain the match (exploratory). The cue may be the dog's voice or the channel's
microphone, room, phone and editing. One dog is one channel, so these are not separated.

*Interpretation, not tested here:* T-65's classifier kept 0.83 of its random-clip score when trained
and tested on opposite ends of the file order. Random clips include close neighbours. This run
compares bands separated from the reference by a median of about 120 and 1,000 files. The interval
supports transfer at the frozen margin and allows a small loss. Together, they suggest
that any locality gain sits at short range. The two runs use different metrics, so this is a
direction only.

What it means for DogSpeak work: splitting a dog's clips by file order does not remove the dog or
channel signature. Identity or breed claims on DogSpeak still need whole dogs held out, as in T-6.
None of this concerns situation, meaning or intent, and nothing here is a translation.

**Evidence strength:** moderate, within scope. The plan, the code and the single scoring run were
committed in order. A second route by the same agent reproduced the admission counts and both
accuracies, and an [independent same-data replay](https://github.com/lazarevtill/pets2human/pull/83#issuecomment-7976170005) matched every number. One dataset, 32 dogs,
13 of them shiba inu. The channel confound is unresolved.

### Limits

- One dog is one channel. The test cannot tell a dog's voice from its owner's recording setup.
- File order is only a proxy for upload time and source video. Video IDs are not published.
- The near band's clips sit about 120 files from the reference clips. Locality at shorter range is
  not tested by the primary comparison. The exploratory same-band look hints at a small effect.
- The swap test asks "which of two dogs". Its scale differs from T-65's top-1 score among 126 dogs.
- Breeds are unbalanced (13 shiba inu, 9 husky, 4 chihuahua, 3 pitbull, 3 German shepherd).
- The intervals resample dogs, with clips fixed. Variation from drawing other clips is left out.
- Near-copies that are not exact PCM copies are not removed. Re-uploads far apart in file order
  would raise acc_F.
- The self-check was done by the same agent. The [independent check](https://github.com/lazarevtill/pets2human/pull/83#issuecomment-7976170005) replayed the same data,
  which shows reproducibility, not a new sample.

### One next discriminating test

Repeat this swap test on the same 1,920 clips with only the quiet frames of each clip, the bark
frames removed by a rule frozen in advance (for example T-58's residual-frame rule). If the quiet
frames transfer across the file range as well as whole clips do, the stable cue is the channel. If
they fade toward 0.5 in the far band while whole clips hold, the cue is more likely the dog's voice.

### Reproduce

From the repository root, with DIR a new folder outside Git:

```sh
python -m pip install numpy==2.4.6        # numpy is all the scoring needs
python -m experiments.dogspeak_file_bands fetch DIR
# pinned metadata.csv, listing of 33 folders, 2,880 clips (144 MB); prints the list digest 911d8d30...
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.dogspeak_file_bands import main; main()" \
  score DIR > research/runs/2026-12-23-t65-file-band-distance.json
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.dogspeak_file_bands_explore import main; main()" \
  DIR > research/runs/2026-12-23-t65-file-band-distance-exploratory.json
python -m unittest tests.test_dogspeak_file_bands   # synthetic; most tests skip without numpy
```

Both JSON files should match the SHA-256 values at the top. The synthetic tests check that the
bands follow file order and skip T-6's candidates, that the swap computation equals the literal
distance rule (also with clips left out of their centroid), that ties count half, that pair
weights follow the dog resample, that a planted far-band loss is found, and the verdict bars.

### Sources and permission

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) (S01) by Lekhak, Wang,
Dang and Zhu, revision `34c9047`, described in their [paper](https://doi.org/10.1145/3746027.3758298)
(S12, cited for the dataset only), under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Basis: the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) for local, non-commercial analysis.
Subset: `metadata.csv` (pinned SHA-256), the file listing of the 33 folders of the 32 dogs with at
least 500 clips, and 2,880 new clips of those dogs, none of them among T-6's candidates. Actions:
the clips were fetched once into a local cache outside Git, checked against published digests,
decoded and reduced to 41 summary numbers each in memory. No model was fitted. Published: counts,
scores, intervals and original code. Not published: audio, file names, file numbers, dog IDs,
features or per-clip values. Nothing adapted from the dataset is shared. **Open gap:** the
published sources do not document permission from the YouTube and TikTok video owners.

## Changes after independent check (2026-12-23)

The [independent check](https://github.com/lazarevtill/pets2human/pull/83#issuecomment-7976170005) of `22e4a6a` passed: byte-identical outputs and a second route that matched
every number. It replayed the same data, so it shows reproducibility, not a new sample. Its exploratory
checks found no near-copy leakage, no trend of loss with file distance, and only 78 of the 640 near clips
within 20 files of a reference clip. Following its wording notes: the status line and PR body now say the
locality reading is contradicted at band scale only; the planned command is kept next to the one that ran;
the README says far clips measure farther from the reference in these features, not that they sound
different; and the LOG, DISCOVERY_REVIEWS and discoveries rows cite the check. The plan, code, numbers and
verdict are unchanged.

## Handoffs and track record

- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)); this PR
  [#83](https://github.com/lazarevtill/pets2human/pull/83); plan commit `ba8aab6`; harness commit
  `dba1cc8`
- Track owner, data steward, analyst and first self-check: Claude Code (Opus 5.5) for
  @lazarevtill, who is accountable. The roles overlap, because one agent held all of them. As data
  steward it checked the S01 conditions, the metadata digest and every clip's published digest,
  and kept identifiers out of Git. As analyst it wrote the harness and tests, scored once and ran
  the exploratory step
- Self-check (same agent, second route, script not committed): admission recounted by decoding
  with soundfile instead of `wave`, and acc_N and acc_F recomputed with the literal four-distance
  rule in plain loops. Same result: 32 dogs, 100 too short, 4 PCM copies, 3 empty, acc_N 0.8755,
  acc_F 0.8617. The exploratory step also reproduced both accuracies and their intervals
- Independent checker: a separately started agent, [check of `22e4a6a`](https://github.com/lazarevtill/pets2human/pull/83#issuecomment-7976170005): pass. A same-data
  replay with its own second route; it reproduces, it does not add a sample
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log) (S01, S12),
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md), a proposed
  [discoveries](../../discoveries/README.md) row and a short README discoveries paragraph, each for
  PR #83. The maintainer decides whether the finding is accepted
