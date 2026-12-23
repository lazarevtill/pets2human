# Run: DogSpeak · does dog identity fade with file-order distance? Near and far bands, no trained model

- Status: **proposed**. Plan frozen in this commit, before any clip was fetched and before any
  feature or score was computed
- Species and scope: dogs; DogSpeak (S01) only; the release dogs with at least 500 clips. "Dog" is
  the release's dog ID, which is one channel. Nothing here concerns situation, meaning or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check. A separately started
  checker agent replays the PR afterwards
- Date: 2026-12-23. Python 3.13 with numpy and scipy (versions recorded with the results)
- Command (after the code commit): `python -I -m experiments.dogspeak_file_bands score DIR` from the
  repository root, where DIR holds `metadata.csv` and `clips/` outside Git
- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)). This is #65's stated next test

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

## Handoffs and track record

- Track ID, parent and plan commit: T-65, parent T-6; plan commit is this commit
- Track owner, data steward, analyst and first self-check: Claude Code (Opus 5.5) for
  @lazarevtill, who is accountable. The roles overlap, because one agent holds all of them
- Independent checker: a separately started agent, after the results commit
- Records: LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md rows follow with the results
