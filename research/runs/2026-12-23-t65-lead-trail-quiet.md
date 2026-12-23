# Run: DogSpeak · do quiet frames before a clip's first bark match its dog across the file range as well as quiet frames after its last bark?

- Status: **proposed**, plan frozen in this commit before any extra clip was fetched and before any
  cepstrum, centroid, distance or score was computed for this question
- Species and scope: dogs; DogSpeak (S01) only; the release dogs with at least 500 clips, in
  #83's file bands. "Dog" is the release's dog ID, which is one web channel. Nothing here concerns
  situation, meaning or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check. A separately started
  checker agent replays the PR afterwards
- Date: 2026-12-23. Shared environment: Python 3.13.13, numpy 2.4.6 (scikit-learn 1.10.0 is
  imported by the origin/main modules and never called; soundfile 0.14.0 only for the self-check)
- Command (after the code commit), from the repository root, with DIR the `S01/` folder
  (`metadata.csv`, `listing.csv`, `clips/`) and EXTRA the folder of the extra clips, both outside Git:
  `python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet import main; main()" score DIR EXTRA`
- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)). This is the next test that open
  [PR #89](https://github.com/lazarevtill/pets2human/pull/89) names. It is also the no-model form
  of merged [PR #58](https://github.com/lazarevtill/pets2human/pull/58)'s open rival, "channel or
  leaked bark tails". It uses only code on origin/main and new code. It does not need #83 or #89
  to merge

## Question

#89 found that a far-band clip's quiet frames (30 dB or more below the peak, 50 ms from it) match
its own DogSpeak dog almost as well as its bark frames do (Q_F 0.852, 0.691 to 1.029). Two rivals
remain. The match may come from the recording chain (room, microphone, codec, denoiser). Or it may
come from low-level dog sound, such as a bark's reverberation tail, leaking into the quiet frames.
#89's checker split the quiet frames by distance to louder sound. Nobody has split them by
direction.

A bark's tail can reach only the frames after it. **In the DogSpeak dogs with at least 500 release
clips, do a far-band clip's quiet frames before its first near-peak frame match its own dog's
reference band as well as its quiet frames after its last near-peak frame?** The match is the T-9
swap test used by #83 and #89. No model is trained or tuned.

## Claim under test and competing explanations

| Explanation | Leading arm (before the first near-peak frame) against trailing arm (after the last) |
| --- | --- |
| Channel or denoiser: the cue is in the recording chain, present before and after the bark | Leading acc_F well above 0.5; D near 0 |
| Tail leak: the bark's tail carries the cue into the following quiet frames | D clearly above 0; leading acc_F near 0.5 |
| Mixed: the chain carries part, the tail adds more | Leading acc_F above 0.5 and D above 0 |
| Clip-edge effect: the detector's cut or the denoiser treats clip starts and ends differently | Any D; the frame-level check below shows level and distance differences |

Equal matching does not prove the cue is non-vocal. Leading frames can hold breathing before a
bark, or the tail of an earlier bark cut off by the detector. A trailing advantage does not prove
the tail is vocal identity rather than room reverberation, which is part of the channel too.

## Data, version and terms

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) by Lekhak, Wang, Dang and
Zhu, revision `34c9047dcff6744700ce772d6acb313884ba8b14`, described in the
[DogSpeak paper](https://doi.org/10.1145/3746027.3758298) (S12). License
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Basis: the owner's [S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) (PR #17) for local,
non-commercial analysis. This run pins the revision, credits the authors and S12, publishes only
aggregates and original code, and trains nothing. **Open gap:** the published sources do not
document permission from the YouTube and TikTok video owners. No clip, feature, file name, file
number or dog ID goes into Git, the JSON output or the PR. No new source ID is needed (S336 to
S338, reserved for this test, stay unused). SOURCES.md gets a use-log row only.

Inputs in the shared local cache, outside Git:

- `S01/metadata.csv`, 3,738,829 bytes, SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05` (the pinned T-6 digest).
- `S01/listing.csv`, the Hub file listing of the 33 release folders of the 32 dogs, 5,884,781 bytes,
  SHA-256 `d19d372234c0812fc377a897d5da5e35298da535d242742a63a7c6d2fc2f8c05`. Each row is a file
  name and its published digest (SHA-256 for LFS files, Git blob SHA-1 for the rest).
- `S01/clips/`, #83's 2,880 candidates (positions 1 to 30 of each band), 143,965,020 bytes. The
  cache's `SHA256SUMS` has SHA-256 `70afe78d6ce66207f7aa7d88c44e5eb61ac536fb8fe43e55af5474d8e429411d`.
  The sorted (file, SHA-256) list must hash to #83's
  `911d8d301b8c08e68b72dd12d83c8eef3038dd0238d16b84747b5a8e9060f0a0`.
- **New:** a new cache folder with positions 31 to 120 of the same bands (6,871 files; bands with
  fewer files give all they have). Fetched after this commit with `curl -fL` and retries from the
  pinned revision. Every file must match its published digest in `listing.csv`. Count, bytes and the
  digest of the sorted (file, SHA-256) list go into the results and the cache manifest.

Why the extension: the label-free count below shows that quiet frames before the first near-peak
frame are rare. No dog reaches 8 eligible clips per band in #83's 30 candidates at any useful frame
bar. The extra clips come from the same bands, in #83's own shuffled order, under the same S01
decision. None of them has been scored by anyone.

## Bands and candidates (rebuilt from #83's frozen plan text, new code)

#83's plan commit `ba8aab6` fixed the bands. This run rebuilds them in new code and imports neither
#83's nor #89's code:

- Dogs: every dog ID with at least 500 rows in the pinned `metadata.csv` (32 dogs).
- Excluded: every file that T-6's `sample()` drew (3,344 files).
- Per dog, its n metadata rows are ranked by leading file number, k = 0 to n − 1. Reference R:
  10k < n. Near N: n ≤ 10k < 2n. Far F: 10k ≥ 9n.
- One `random.Random(20261223)`. Dogs in sorted dog-ID order, bands in the order R, N, F. Each
  band's non-excluded files, in file-number order, are shuffled with that generator.
- **Candidates: positions 1 to 120 of each shuffled band.** Positions 1 to 30 are #83's 2,880
  files. The code stops unless they equal the cached set. Positions 31 to 120 are the new files.

## Frames, arms and admission (fixed now)

- Frames: `experiments/t6_residual_frames.py` on origin/main (#58), unchanged. `frame_levels`:
  25 ms frames every 10 ms after removing the clip mean, dB of mean square. `masks(level, 30)`:
  **quiet** = at least 30 dB below the clip's peak frame and at least 5 frame steps from every frame
  within 20 dB of the peak (the **near-peak** frames).
- **Leading** = quiet frames before the first near-peak frame. **Trailing** = quiet frames after
  the last near-peak frame. Quiet frames between the first and last near-peak frames (interior)
  are left out.
- **Equalised per clip:** m = min(number leading, number trailing). Each arm keeps the m frames on
  its side nearest the near-peak run: the last m leading frames and the first m trailing frames.
  So both arms have the same number of frames, at matched rank distance from the bark.
- Usable clip, as in T-6, #83 and #89: readable by the `wave` module as mono 16-bit 16 kHz, at
  least 0.2 s, not all zeros, and not a PCM copy of another readable candidate among all 120
  positions of all bands (all copies dropped).
- **Eligible clip:** usable, with **m ≥ 3**. The scout suggested 5. The label-free count below found
  that m ≥ 5 projects about 11 dogs even with the extension, too close to the stop rule; m ≥ 3
  projects about 20. Both arms use the same clips, so the arms differ only in frames.
- **Per band:** the first 20 eligible clips in candidate order (#83's cap).
- **Eligible dog:** at least 8 eligible clips in R and in F (#58's MIN_CLIPS). **Stop rule:** fewer
  than 10 eligible dogs means blocked, and nothing is scored.

## Features

#58's `cepstra` (T-6's 20 mel cepstra per frame). Per clip and arm: the mean and SD of the cepstra
over that arm's selected frames, with the mean of cepstrum 0 (level) dropped, as T-9, #83 and #89
dropped level. **39 values per arm.** Each arm is z-scored over all its admitted clips (R and F of
the eligible dogs), without labels. Nothing is fitted or tuned. No classifier is used.

## Comparison (the swap rule of T-9, one test clip at a time)

R_i is the mean of dog i's admitted reference clips in that arm. For dogs i ≠ j, a test clip t_i of
dog i and t_j of dog j, both from band F:

- correct if |t_i − R_i|² + |t_j − R_j|² < |t_i − R_j|² + |t_j − R_i|², half a point if the two sides
  differ by less than 1e-9.

Each dog pair's score is its share correct over all n_i × n_j clip pairings. acc_F is the mean over
all dog pairs. Chance is 0.5. Each arm is matched against its own arm's centroids: leading test
frames against leading reference frames, trailing against trailing. The reference band is never
tested.

## Metric, uncertainty and decision rule

- **Primary:** D = acc_F(trailing) − acc_F(leading), on the same clips and dog pairs.
- **Interval:** 95% percentile interval from 2,000 resamples of dogs with replacement, the same
  weights for both arms (paired). One `numpy.random.default_rng(20261223)`: first the 2,000
  multinomial weight draws, then the 1,000 permutations of the null. A pair of distinct original
  dogs counts w_i × w_j times, where w is how often each dog was drawn. Clips and centroids stay
  fixed.
- **Null:** for each arm, 1,000 permutations of whole F test bands among dogs, the same permutation
  for both arms. Reference centroids stay in place. Null mean, 95% range and
  p = (1 + draws at or above the observed value) / 1,001.
- **Decision rule, frozen now:**
  - **Channel reading** (supported within scope): the lower end of leading acc_F is above 0.5
    **and** the upper end of D is below 0.05.
  - **Tail-leak reading** (supported within scope): the lower end of D is above 0 **and** the lower
    end of leading acc_F is at most 0.5.
  - **Inconclusive** otherwise. The record names the sub-case: "mixed" if the lower end of D is
    above 0 and the lower end of leading acc_F is above 0.5; "no match" if neither arm's lower end
    is above 0.5; "unresolved" for the rest.
- **Falsifiers:** a D lower end above 0 falsifies "leading and trailing frames match equally" (the
  pure channel reading) for these dogs and features. A leading acc_F lower end above 0.5 together
  with a D upper end below 0.05 falsifies "the quiet-frame match is mostly bark tails".

## Named checks, reported whatever they show; none can change the verdict

1. **Per arm:** acc_F for leading and trailing with intervals, and the null for each.
2. **Near band:** the dogs with at least 8 eligible clips in R, N and F. acc_N and acc_F per arm,
   D_N and D_F, with intervals (own generator, same seed and order).
3. **Unequalised:** the primary's clips and dogs, but each arm uses all of its side's quiet frames.
   acc_F per arm and D.
4. **40 dB gate:** `masks(level, 40)`, m ≥ 3, at least 4 eligible clips per band in R and F (the
   count shows too few dogs at 8). Scored only if at least 10 dogs pass. acc_F per arm and D.
5. **Frame-level description, no score:** per admitted clip, the numbers of leading and trailing
   quiet frames and m; the median dB below the peak of each arm's selected frames; the median per-clip
   difference (trailing minus leading) in mean selected-frame level; the median mean distance in
   frame steps of each arm's selected frames from the near-peak run. A louder trailing arm would fit
   a tail.
6. **Composition of #89's quiet arm, no score:** with #89's admission (at least 10 quiet and 10 loud
   frames, first 20 per band, at least 8 per band in R, N and F, positions 1 to 30), the share of
   its quiet frames that are leading, interior and trailing.

## Robustness items, fixed now; none can change the verdict

7. **Gap 10:** leading and trailing frames at least 10 frame steps (100 ms) from the near-peak run,
   m ≥ 3, own admission (8 clips per band, scored only if at least 10 dogs). acc_F per arm and D.
8. **Stricter frame bar:** m ≥ 5, own admission (8 clips per band, scored only if at least 10 dogs).
9. **Fresh clips only:** positions 31 to 120 only, which #83 and #89 never scored, own admission
   (8 clips per band, scored only if at least 10 dogs).
10. **Means only:** the primary's clips, 19 values per arm (means of cepstra 1 to 19).
11. **Cross-arm:** leading test clips against trailing reference centroids, and trailing test clips
    against leading reference centroids, both arms z-scored together. High cross-arm scores mean the
    two sides share one cue.
12. **Per dog:** each dog's mean far-band score over its partners, per arm; the number of dogs with
    a higher trailing than leading score.
13. **Admission:** drops by reason over all candidates, dogs dropped, clips per band, breeds of the
    eligible dogs.

Items 3, 10, 11 and 12 use the primary's resample weights. Items 2, 4, 7, 8 and 9 have their own
dogs and their own `default_rng(20261223)`, used the same way.

## Forecast

Both arms above chance: leading acc_F about 0.68, trailing about 0.72. D about +0.03, with an
interval roughly −0.02 to +0.08. So probably inconclusive, sub-case "unresolved" or "mixed".

## Split and groups

Groups are dogs. Every eligible dog has a reference band and a held-out far band (and a near band
in check 2). The test bands are the reserved data. They are scored once. Nothing is tuned, so
there is no validation set. Dog-level resampling carries the uncertainty. Video IDs are not
published, so file bands are a proxy for recordings, not a split by video.

## Rival explanations and known limits before scoring

- One dog is one channel. Voice, room, microphone, phone, codec and denoiser are not separable by
  dog.
- Leading frames are not pure channel. They can hold breathing before a bark, distant sound, or the
  tail of an earlier bark that the detector cut off.
- Trailing frames can hold room reverberation, which is channel, not voice. So a trailing advantage
  says "the bark's aftermath", not "the dog's voice".
- Leading frames sit at the clip start and trailing frames at the clip end. The detector's cut and
  the denoiser (AudioSep, S12) may treat the two edges differently.
- Clips with leading quiet frames are a selected minority. The admitted clips are not a random
  subset of #83's or #89's.
- Three frames per side make noisy summaries, especially the SDs. The noise is the same in both
  arms. Item 8 checks m ≥ 5 and item 10 drops the SDs.
- Rank-matched distance is not exact time-matched distance. Item 5 reports both arms' distances.
- The intervals resample dogs, with clips fixed. Variation from drawing other clips is left out.
- The swap test asks "which of two dogs". Its scale differs from top-1 identity scores.

## Data already inspected before freezing

- PR #83's record (whole-clip swap scores on its 1,920 clips: near 0.876, far 0.862; ratio
  0.963, 0.864 to 1.092). PR #89's record, which reports its JSON numbers (22 of 32 dogs; 1,041 clips; median
  36 quiet and 28 loud frames per clip; quiet acc_F 0.787, loud 0.837; Q_F 0.852, 0.691 to 1.029;
  40 dB Q_F 0.746). #89's checker's exploratory leak probe on the same clips, as reported in #89's
  record: quiet frames at least 100 ms from louder sound 0.681; as many random quiet frames 0.745;
  as many nearest to louder sound 0.772; frame counts alone 0.660. #58's record (quiet and loud breed
  scores on T-6's other clips). T-65's record. The T-9 swap rule.
- Positions 1 to 30 of every band (#83's 2,880 clips) were scored by #83 (whole clips) and #89
  (all quiet frames, bark frames). This run's primary uses them as candidates too. Item 9 leaves
  them out.
- On 2026-12-23, with the uncommitted count step of this harness, on the cached S01 files only
  (frame levels and masks, no cepstrum, distance or score):
  - The rebuilt positions 1 to 30 equal the 2,880 cached files, every file matched its published
    digest, and the sorted (file, SHA-256) list hashed to #83's value.
  - Drops: 100 shorter than 0.2 s, 4 PCM copies, 3 unreadable; 2,773 usable.
  - At 30 dB: 1,380 usable clips have no leading quiet frame and 911 no trailing one. Median per
    clip: 1 leading, 5 trailing, m = 0. Clips with m ≥ 1: 1,176; ≥ 3: 759; ≥ 5: 414; ≥ 10: 103. No
    selected frame is constant (digital padding).
  - Dogs with at least 8 eligible clips in R and F: m ≥ 3: 1; m ≥ 5: 0. At 4 clips: m ≥ 3: 14
    (222 clips); m ≥ 5: 1. At 40 dB, m ≥ 3 and 4 clips: 1 dog.
  - Per dog and band, the share of the 30 candidates with m ≥ 1, 3 and 5 (dogs unnamed), and each
    band's file count. From these, a projection of eligible dogs at 120 positions: m ≥ 3 and 8
    clips about 20 dogs; m ≥ 4 about 13; m ≥ 5 about 11. At 40 dB, m ≥ 3, 120 positions: about 8
    dogs at 8 clips and about 9 at 6. This chose the depth (120) and the bar (m ≥ 3).
- No cepstrum, centroid, distance or score was computed for this question. No extra clip was
  fetched. The breeds of the eligible dogs were not looked up.

## Fetch, stop rule and budget

Fetch positions 31 to 120 of each band (6,871 files, about 340 MB) into one new cache folder, with
`curl -fL`, retries and at most 4 connections, in the background. dog_7's files live in two release
folders; the fetch tries the first and then the second. Any file that cannot be fetched or does not
match its published digest stops the run; the record will say so. Then score once, one process, a
few minutes. If the run crashes, only bugs are fixed and the run is repeated; the record will say
so. Anything decided after the scores are seen is labelled exploratory.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-65; next test of #89; plan
  commit is this commit; PR to follow
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill holds the
  track owner, data steward, analyst and first self-check roles. A separately started checker agent
  replays the PR afterwards
- Output from each role and unresolved responsibility: to follow
- Independent replay or self-check; separate fresh-data replication if any: to follow
- Links to contribution log, source-use row and proposed discovery impact: to follow
