# Run: DogSpeak · do quiet frames before a clip's first bark match its dog across the file range as well as quiet frames after its last bark?

- Status: **inconclusive** under the frozen rule, sub-case "unresolved" ([results](#results-2026-12-23)).
  Far band, 17 dogs: quiet frames before the first near-peak frame (within 20 dB of the clip's peak)
  matched their dog in 0.689 of pairwise tests (0.619 to 0.754), quiet frames after the last
  near-peak frame in 0.758 (0.670 to 0.831). D = +0.069 (−0.006 to +0.138). Plan frozen in
  `23f5f21` before any extra clip was fetched and before any cepstrum, distance or score; harness
  and tests in `7a32aa2`; scored once. Self-checked by a second route. An
  [independent check](https://github.com/lazarevtill/pets2human/pull/93#issuecomment-7981501638)
  at `8bd718f` reproduced every number and asked for wording and disclosure fixes, made on
  2026-12-23 ([changes](#changes-after-independent-check-2026-12-23)). In the frozen title and plan,
  "bark" means a near-peak frame
- Outputs: [scored run](2026-12-23-t65-lead-trail-quiet.json), SHA-256
  `7647abac40eed8bf871d7db0180fec5cf95d9984e267fa9e03b091c9805fd88a`;
  [exploratory run](2026-12-23-t65-lead-trail-quiet-exploratory.json), SHA-256
  `bc86ca8f06e2b6f0abdf9eb1df29111a9ab600a1e34267275e328a1a6bd4351b` (was
  `32f8b37336df401c90dafcc70d193c79c44ceb28bf872f2672b3a8e7d4eb6307` before the label-free
  clip-edge counts were added after the check)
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
`curl -fL`, retries and at most 4 connections, in the background. One dog's files live in two release
folders; the fetch tries the first and then the second. (Wording changed after the plan commit only to drop
that dog's ID; nothing else in the plan changed.) Any file that cannot be fetched or does not
match its published digest stops the run; the record will say so. Then score once, one process, a
few minutes. If the run crashes, only bugs are fixed and the run is repeated; the record will say
so. Anything decided after the scores are seen is labelled exploratory.

## Fetch, 2026-12-23

After the plan commit, positions 31 to 120 were fetched into a new cache folder, `S01-bands-120/`,
with `curl -fL`, retries and 4 connections, in about 20 minutes. All 6,871 files arrived. 90 of
the split dog's files were not in its first release folder and came from the second, as planned. Every file
matched its published digest in `listing.csv` (6,869 SHA-256, 2 Git blob SHA-1): 351,447,788 bytes;
SHA-256 of the sorted (file, SHA-256) list
`743c5cea00ad235f6fa4ba1d1dceeb45c658db139971cd1b1710f15fa63ff73e`. The folder was made read-only and
added to the cache manifest. The scoring step repeats every check.

## Implementation notes, before scoring

Fixed in the harness commit `7a32aa2`, before any cepstrum, distance or score was computed on real
data:

- Code: [`experiments/t65_lead_trail_quiet.py`](../../experiments/t65_lead_trail_quiet.py), synthetic
  tests in [`tests/test_t65_lead_trail_quiet.py`](../../tests/test_t65_lead_trail_quiet.py). It
  imports only origin/main modules: T-6's `sample` and constants, and #58's `frame_levels`, `masks`,
  `cepstra` and its constants.
- The `count` step is the one that made the pre-freeze table. Rerun at the harness commit, it gives
  the same table.
- "Unreadable" means the `wave` module cannot open the bytes as mono 16-bit 16 kHz. Drops are counted
  over all 9,751 candidates, by the first failing reason, in the order unreadable, too short, silent,
  PCM copy.
- The swap rule is computed as (t_i − t_j)·(R_i − R_j) > 0. A tie is a difference of the two sides
  below 1e-9. A test checks this against the literal four-distance rule.
- Items 2, 4, 7, 8 and 9 are scored only if at least 10 dogs pass their own admission. Item 2's
  clips are z-scored over R, N and F together.
- Synthetic tests: bands follow file rank, skip excluded files and keep the seeded order; the
  published-digest check; drop reasons; the leading, trailing and interior split; the swap rule
  against the literal rule with a tie; pair weights against an explicit dog resample; the verdict
  bars; a planted hum under the whole clip is found on both sides ("channel reading"); a planted
  tone after the bark only is found on the trailing side only ("tail-leak reading"); too few dogs
  block before any score.

## Results, 2026-12-23

Scored once at `7a32aa2`: one process, 10 s wall clock, with the planned command. Python 3.13.13,
numpy 2.4.6 and scikit-learn 1.10.0 (imported by the origin/main modules, never called). Output:
[`2026-12-23-t65-lead-trail-quiet.json`](2026-12-23-t65-lead-trail-quiet.json). Intervals are 95%
percentile intervals from 2,000 paired resamples of dogs, with clips fixed.

**Inputs and admission.** The rebuilt positions 1 to 30 equal #83's 2,880 cached files, and their
sorted digest is #83's `911d8d30…f0a0`. Positions 31 to 120 equal the 6,871 fetched files. Every
file matched its published digest. Drops by first reason over all 9,751 candidates: 380 shorter than
0.2 s, 13 PCM copies, 5 unreadable; 9,353 usable. **17 dogs and 574 clips** pass the primary
admission (8 to 20 clips per band, median 20); 15 dogs were dropped. Breeds: 7 shiba inu, 5 husky,
3 pitbull, 1 chihuahua, 1 German shepherd. The pre-freeze projection of about 20 dogs was a little
high.

**Verdict under the frozen rule: inconclusive, sub-case "unresolved".** D is +0.069 (−0.006 to
+0.138). The upper end is above the 0.05 bar of the channel reading. The lower end is just below 0,
so neither the tail-leak reading nor the "mixed" sub-case applies. Leading frames match far above
chance (lower end 0.619).

| 17 dogs, 136 dog pairs; far band; chance 0.5 | Leading (before the first near-peak frame) | Trailing (after the last) |
| --- | --- | --- |
| acc_F | 0.689 (0.619 to 0.754) | 0.758 (0.670 to 0.831) |
| Null: mean, 95% range, p (1,000 band shuffles) | 0.501 (0.421 to 0.579), p = 0.001 | 0.500 (0.407 to 0.593), p = 0.001 |
| Per dog, median (range) | 0.679 (0.569 to 0.837) | 0.750 (0.613 to 0.910) |
| **D = trailing − leading** | | **+0.069 (−0.006 to +0.138)** |

The forecast had the verdict and the leading score right (0.68). It put the trailing score (0.72)
and D (+0.03) too low.

### Named checks, as planned; none changes the verdict

1. **Per arm:** in the table. Both arms lie above every band shuffle.
2. **Near band:** all 17 dogs also had 8 eligible near-band clips (914 clips in R, N and F). Near
   band: leading 0.685 (0.623 to 0.742), trailing 0.788 (0.716 to 0.847), **D_N +0.103 (+0.046 to
   +0.162)**; all 17 dogs score higher with trailing frames. Far band in this set: D_F +0.068
   (−0.010 to +0.140).
3. **Unequalised** (all frames on each side, same clips): leading 0.682 (0.608 to 0.755), trailing
   0.761 (0.662 to 0.848), D +0.079 (−0.013 to +0.173).
4. **40 dB gate** (at least 4 clips per band): 12 dogs, 273 clips (4 to 20 per band, median 7).
   Leading 0.524 (0.421 to 0.618), trailing 0.749 (0.588 to 0.859), D +0.225 (+0.078 to +0.343). At
   this gate the leading frames do not match their dog above chance, and all 12 dogs score higher
   with trailing frames.
5. **Frames (no score):** per admitted clip, 3 to 186 leading quiet frames (median 5), 3 to 306
   trailing (median 12), m 3 to 58 (median 4). The selected leading frames sit a median 42.1 dB
   below the peak, the trailing ones 34.4 dB. Per clip, the trailing frames are a median **8.1 dB
   louder**; 478 of 574 clips have louder trailing frames. Mean distance from the near-peak run:
   leading 7.0 frame steps, trailing 10.0 (medians). So the trailing frames are louder although they
   sit farther from the near-peak run.
6. **Composition of #89's quiet arm (no score):** the rebuild of #89's admission gives 22 dogs and
   1,041 clips, as #89 reported. Of its 69,471 quiet frames, 9.0% are leading, 66.1% interior and
   24.9% trailing. So 91% of #89's quiet frames came after the first near-peak frame.

### Robustness items, as planned

7. **Gap 10:** only 2 dogs pass. Not scored.
8. **m ≥ 5:** only 5 dogs pass. Not scored.
9. **Fresh clips only** (positions 31 to 120, never scored by #83 or #89): 10 dogs, 314 clips.
   Leading 0.697 (0.574 to 0.804), trailing 0.834 (0.733 to 0.909), D +0.138 (+0.055 to +0.234);
   all 10 dogs score higher with trailing frames.
10. **Means only** (19 values per arm): leading 0.720 (0.651 to 0.780), trailing 0.812 (0.713 to
    0.887), D +0.092 (+0.010 to +0.162). The SDs of three-frame summaries do not drive D.
11. **Cross-arm:** leading test clips against trailing centroids 0.602 (0.533 to 0.672); trailing
    test clips against leading centroids 0.615 (0.534 to 0.690). Both are above chance but far below
    the same-arm scores. The two sides share only a small part of their cue.
12. **Per dog, far band:** in the table; 14 of 17 dogs score higher with trailing frames; median
    per-dog D +0.063.
13. **Admission:** above.

Every scored leading against trailing comparison has D above 0. Its interval excludes 0 in the near band, the 40 dB gate,
the fresh clips and the means-only check, but not in the primary or the unequalised check. These
checks share dogs and reference centroids, so they are not independent confirmations.

### Exploratory, chosen after the scores were seen

Output: [`2026-12-23-t65-lead-trail-quiet-exploratory.json`](2026-12-23-t65-lead-trail-quiet-exploratory.json),
code: [`t65_lead_trail_quiet_explore.py`](../../experiments/t65_lead_trail_quiet_explore.py). Same 17
dogs, 574 clips and resample weights. These do not change the verdict.

Does the trailing advantage follow the louder frames nearest the near-peak run? Each side keeps m
frames, but chosen differently:

| Frames kept per side | Leading | Trailing | D | Level gap, trailing minus leading |
| --- | --- | --- | --- | --- |
| Nearest the near-peak run (the primary, reproduced) | 0.689 | 0.758 | +0.069 (−0.006 to +0.138) | 8.1 dB |
| Farthest from the near-peak run | 0.657 (0.580 to 0.731) | 0.738 (0.653 to 0.822) | +0.081 (−0.003 to +0.165) | 3.3 dB |
| Quietest | 0.675 (0.601 to 0.748) | 0.742 (0.660 to 0.825) | +0.068 (−0.009 to +0.143) | 3.4 dB |

Cutting the level gap from 8 dB to about 3 dB leaves D where it was. So the extra trailing match does
not seem to sit only in the loudest frames just after the last near-peak frame. This is weak: with a
median of 12 trailing frames, the farthest frames are often still close to it.

Added after the independent check, label-free, no score (`clip_edges_after_check` in the same JSON):
in 489 of the 574 clips the selected leading frames include one of the clip's first 3 frames (its
opening 45 ms). In 192 the selected trailing frames include one of its last 3. In 81 a frame above
the 30 dB gate comes before at least one selected leading frame (in 50, before all of them). With 3
frames cut from each clip end, 2 dogs keep 8 eligible clips per band, and 10 keep 4.

### Self-check, second route by the same agent

A scratch script, not committed, redid the primary another way. It rebuilt the bands with integer
rank bounds, decoded with soundfile instead of `wave`, computed frame levels and masks in plain loops
from #58's plan text, applied the literal four-distance rule in loops, and summed the resample
weights pair by pair. It used #58's cepstra and the same seed. Same result: 17 dogs, 574 clips;
leading 0.6892 (0.6187 to 0.7540), trailing 0.7578 (0.6703 to 0.8311), D interval −0.0057 to
+0.1381.

### Reading, no stronger than the evidence

In these 17 DogSpeak dogs, quiet frames **before** a far-band clip's first near-peak frame (within
20 dB of the clip's peak) matched the clip's own dog in 69% of pairwise tests (chance 50%). The tail
of the clip's near-peak sound cannot reach these frames. So #89's quiet-frame match is not only the
tails of near-peak sound. Some dog- or channel-specific sound is there before the first near-peak
frame. Earlier, quieter sound (20 to 30 dB below the peak), breathing or a clip-start effect can
still reach them. In 489 of 574 clips the selected leading frames include one of the clip's first 3
frames, so in these data the leading cue cannot be told apart from a clip-start effect, such as the
detector's cut or the denoiser starting up. The checker's exploratory probe without the 81 clips
that have above-gate sound before a selected leading frame still found leading 0.654 (0.559 to
0.738) on 11 dogs, and 0.709 (0.631 to 0.781) on 23 dogs at 4 clips per band.

Quiet frames **after** the last near-peak frame matched better, 76%. The frozen interval for the
difference just includes 0, so the rule says inconclusive. Every scored check points the same way,
and four of them exclude 0. The trailing frames are also about 8 dB louder. At the stricter 40 dB
gate, leading frames no longer matched (0.52) while trailing frames did (0.75).

*Interpretation, not tested here:* both rivals carry part of the quiet-frame match. A part before
the first near-peak frame fits the recording chain, the denoiser or the clip start, or sound such as
breathing. A trailing surplus fits sound that lingers after the near-peak sound, or a difference
between clip starts and clip ends. This run does not tell those apart. Exploratory: the surplus
stays when the louder trailing frames are left out.

Context for #89: 91% of #89's quiet frames came after the first near-peak frame. So #89's quiet arm
was mostly the part where tails of near-peak sound can reach.

For a translator: DogSpeak dog IDs are one channel each. Quiet frames at the clip start, before the
first near-peak frame, still tell dogs apart, so a DogSpeak feature needs a channel control. None of
this concerns situation, meaning or intent, and nothing here is a translation.

**Evidence strength:** inconclusive for the primary D. Moderate, within scope, that quiet frames
before the first near-peak frame, mostly the clip's opening frames, match far-band dogs above chance
(0.619 lower end, every band shuffle beaten, same in the near band and on fresh clips, but not at the
40 dB gate). This does not show sound before a bark, because a clip-start effect is not separated.
Weak for a trailing surplus: one sign across all checks, but the primary interval touches 0 and the
checks share dogs. Plan, harness and the single scoring run were committed in order. A second route
by the same agent matched every primary number. An independent checker reproduced every number,
rebuilt the split and the swap rule in its own loops, and found the same verdict. One dataset, 17 of
32 dogs, 7 of them shiba inu.

### Limits

- Clips with quiet frames on both sides are a selected minority: 574 admitted of 9,353 usable.
  17 of 32 dogs pass; 7 are shiba inu.
- Most summaries rest on 3 to 5 frames per side (median m 4). The means-only check agrees, but the
  features are noisy.
- Distance is matched by rank, not time. The trailing frames sit farther from the near-peak run (10
  against 7 frame steps) and are louder.
- The arms are set by the first and last near-peak frame, not by a bark label. Leading frames are
  not pure channel. They can hold breathing, distant sound or the tail of an earlier, quieter sound.
  In 81 of 574 clips a frame above the 30 dB gate comes before a selected leading frame (in 50,
  before all of them).
- Leading frames sit at clip starts and trailing frames at clip ends. In 489 of 574 clips the
  selected leading frames include one of the clip's first 3 frames; in 192 the selected trailing
  frames include one of its last 3. Cutting 3 frames from each end leaves 2 eligible dogs. So a
  clip-start effect (the detector's cut, the denoiser starting up) limits the leading match itself,
  not only D, and it is not tested.
- Power: the D interval has a half-width of about 0.072. Its upper end falls below 0.05 only if D is about
  −0.02 or lower. So with 17 dogs the frozen rule could hardly return the channel reading, even if
  both arms matched equally.
- The primary's candidates include positions 1 to 30, which #83 and #89 scored before. The
  fresh-clip check agrees in direction, on 10 dogs.
- The fetch depth (120) and the frame bar (m ≥ 3) were chosen from the label-free count on positions
  1 to 30, before any score. The scout's suggested bar (5) admitted too few dogs.
- The gap-10 and m ≥ 5 checks had too few dogs to score. The 40 dB check rests on 4 to 20 clips per
  band.
- The intervals resample dogs, with clips fixed. Variation from drawing other clips is left out.
- The run used the shared environment's numpy 2.4.6 and scikit-learn 1.10.0, not T-6's pins.
- The exploratory picks and the clip-edge counts were chosen after the scores. The self-check was
  done by the same agent. The checker's probes were its own exploratory choices.

### One next discriminating test

Separate a lingering tail from a clip-edge effect. Freeze a time bar, for example trailing quiet
frames at least 300 ms after the last near-peak frame, where a room tail should have died away. Pick
leading frames at the same level as those trailing frames. Count eligible clips label-free first. If
these late trailing frames still beat level-matched leading frames, the surplus is a clip-end
effect, not a tail. If the surplus disappears, sound lingering after the near-peak sound carries it.
This test keeps the leading frames at the clip start. So it can separate a tail from a clip-end
effect, but not sound before the first near-peak frame from a clip-start effect. That needs leading
frames well inside the clip, which DogSpeak's cut clips rarely give (2 dogs at 8 clips per band).

### Reproduce

From the repository root, with DIR the shared cache's `S01/` (`metadata.csv`, `listing.csv` and #83's
2,880 `clips/`) and EXTRA a folder whose `clips/` holds positions 31 to 120. Any route to the same
files works, because the code checks the metadata digest, rebuilds the candidates and checks every
clip against its published digest. The fetch list comes from the `list` step and stays outside Git.

```sh
python -m pip install -r experiments/dogspeak_requirements.txt   # numpy; scikit-learn is imported, not called
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet import main; main()" \
  list DIR > /private/fetch_list.tsv       # 'name<TAB>release folder(s)', 6,871 lines; one dog has two folders
# fetch each file from
#   https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset/resolve/34c9047dcff6744700ce772d6acb313884ba8b14/dogspeak_released/<folder>/<name>
# into EXTRA/clips/, trying the listed folders in order
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet import main; main()" \
  count DIR                                 # the pre-freeze table
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet import main; main()" \
  score DIR EXTRA > research/runs/2026-12-23-t65-lead-trail-quiet.json
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet_explore import main; main()" \
  DIR EXTRA > research/runs/2026-12-23-t65-lead-trail-quiet-exploratory.json
python -m unittest tests.test_t65_lead_trail_quiet   # synthetic; most tests skip without numpy
```

On this machine: DIR = the shared cache's `S01/`, EXTRA = its `S01-bands-120/`. Both JSON files should
match the SHA-256 values at the top.

### Sources and permission

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) (S01) by Lekhak, Wang,
Dang and Zhu, revision `34c9047`, described in their [paper](https://doi.org/10.1145/3746027.3758298)
(S12, cited for the dataset only), under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Basis: the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) for local, non-commercial analysis.
Subset: `metadata.csv` (pinned SHA-256), the file listing of the 33 folders of the 32 dogs with at
least 500 clips, #83's 2,880 clips, and 6,871 more clips from the same bands (positions 31 to 120),
fetched once into the local cache. Actions: decoded, cut into frames and reduced in memory to
cepstral summaries of leading and trailing quiet frames; compared by distance to band centroids. No
model was fitted. Published: counts, scores, intervals and original code. Not published: audio, file
names, file numbers, dog IDs, features or per-clip values. Nothing adapted from the dataset is
shared. **Open gap:** the published sources do not document permission from the YouTube and TikTok
video owners. No new source ID; S336 to S338 stay unused.

## Changes after independent check, 2026-12-23

A separate checker agent replayed this PR at `8bd718f`
([comment](https://github.com/lazarevtill/pets2human/pull/93#issuecomment-7981501638)). It matched
every number and the verdict, and asked for four fixes. The maintainer's
[earlier comment](https://github.com/lazarevtill/pets2human/pull/93#issuecomment-7981337092) asked
for the first one too. The frozen plan, the scored code path and the scored JSON are unchanged. The
verdict is unchanged: inconclusive, "unresolved".

1. **Wording (major).** The status, reading, evidence, PR body, LOG row and DISCOVERY_REVIEWS row
   said "before the first bark", "after the last bark" and "this clip's bark tail cannot reach
   them". The arms are set by the first and last near-peak frame, within 20 dB of the clip's peak.
   The text now says that, and the tail statement now covers only the near-peak sound. The frozen
   title and plan keep their words; there "bark" means a near-peak frame. The PR title changed the
   same way. The checker found above-gate frames (20 to 30 dB below the peak) before a selected
   leading frame in 81 of 574 clips (in 50, before all of them). Its exploratory probe without those
   clips: leading 0.654 (0.559 to 0.738), trailing 0.724, D +0.070 (−0.073 to +0.207), 11 dogs and
   344 clips; at 4 clips per band, leading 0.709 (0.631 to 0.781), D +0.081 (−0.002 to +0.166), 23
   dogs. The 81 and 50 were recounted here, label-free; the probe's scores are the checker's and
   were not rerun.
2. **Clip start (minor).** New label-free counts, no score, in the exploratory JSON
   (`clip_edges_after_check`): in 489 of 574 clips the selected leading frames include one of the
   clip's first 3 frames; in 192 the selected trailing frames include one of its last 3. With 3
   frames cut from each clip end, 2 dogs keep 8 eligible clips per band (10 keep 4). So the leading
   match cannot be separated from a clip-start effect in these data. The reading, evidence, limits
   and next test now say this, and that the next test cannot separate it either.
3. **Listing digest (minor).** The code checked every clip against `listing.csv` but not
   `listing.csv` itself. It now stops unless `listing.csv` has the pinned SHA-256
   `d19d372234c0812fc377a897d5da5e35298da535d242742a63a7c6d2fc2f8c05`. A synthetic test covers the
   stop. The file matched in the scored run, so no number changes.
4. **Power (minor).** The limits now say that the D interval's half-width (about 0.072) meant the
   channel reading needed D at about −0.02 or lower, so the rule could hardly return it with 17 dogs.

Also: the status, evidence and handoffs no longer say the independent check is pending. The module
docstrings say near-peak frame instead of bark. Rerun after these changes with the planned commands:
the scored JSON is byte-identical (`7647abac…d88a`). The exploratory JSON keeps all earlier keys
unchanged and adds `clip_edges_after_check`; its SHA-256 changed from `32f8b373…6307` to
`bc86ca8f…351b`. Full suite: 501 tests, 1 skipped, OK.

## Handoffs and track record

- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)); next test named by
  [PR #89](https://github.com/lazarevtill/pets2human/pull/89); this PR
  [#93](https://github.com/lazarevtill/pets2human/pull/93); plan commit `23f5f21`; harness commit
  `7a32aa2`
- Track owner, data steward, analyst and first self-check: Claude Code (Opus 5.5) for
  @lazarevtill, who is accountable. The roles overlap, because one agent held all of them. As data
  steward it checked the S01 conditions, fetched the extra clips into a new read-only cache folder,
  checked every clip's published digest, and kept identifiers out of Git and the JSON. As analyst it
  wrote the harness and tests, scored once and ran the exploratory step. As first self-check it redid
  the primary by a second route
- Independent checker: a separately started agent replayed this PR at `8bd718f`
  ([comment](https://github.com/lazarevtill/pets2human/pull/93#issuecomment-7981501638)). It read the
  frozen plan before the record, reproduced both JSON files byte for byte and the pre-freeze count,
  checked every digest, rebuilt the arm split and the four-distance rule in its own loops, and probed
  three rivals. Decision: fix needed, for wording and disclosure. The fixes are listed in
  [Changes after independent check](#changes-after-independent-check-2026-12-23)
- Codex's automated review of `8bd718f` failed to run and was not retried here. The maintainer's
  review and the #83 and #89 integration remain open
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log) (S01, S12) and
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md), each for PR #93. No README discoveries change:
  #83's and #89's DogSpeak readings are not on main, and the primary is inconclusive
