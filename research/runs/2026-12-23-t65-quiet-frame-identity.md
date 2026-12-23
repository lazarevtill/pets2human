# Run: DogSpeak · do quiet non-bark frames carry dog identity across the file range as well as bark frames do?

- Status: **proposed**. Plan frozen in this commit, before any cepstrum, distance or score was
  computed for this question
- Species and scope: dogs; DogSpeak (S01) only; the release dogs with at least 500 clips, on the
  2,880 clips that [PR #83](https://github.com/lazarevtill/pets2human/pull/83) fetched. "Dog" is the
  release's dog ID, which is one web channel. Nothing here concerns situation, meaning or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check. A separately started
  checker agent replays the PR afterwards
- Date: 2026-12-23. Python 3.13.13, numpy 2.4.6 (the shared environment also holds scikit-learn,
  which the imported origin/main modules load but this run never calls)
- Command (after the code commit), from the repository root, with DIR the folder holding
  `metadata.csv`, `listing.csv` and `clips/` outside Git:
  `python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_quiet_frame_identity import main; main()" DIR`
- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)). This is the next test that open
  [PR #83](https://github.com/lazarevtill/pets2human/pull/83) names. It uses only code on
  origin/main and does not need #83 to merge

## Question

PR #83 found that a DogSpeak dog's clips from the far end of its file range match the dog almost as
well as clips next to its reference band (ratio 0.963, 0.864 to 1.092). It used whole clips. One
dog is one channel, so the stable cue may be the dog's voice or the uploader's recording chain.
#83 named that rival but did not score it.

**In the 32 DogSpeak dogs with at least 500 release clips, does a far-band clip's quiet residual
audio (no bark) match its own dog's reference band as well as its loud bark frames do?** The match
is the T-9 nearest-centroid swap test. No model is trained or tuned.

## Claim under test and competing explanations

| Explanation | Quiet arm against loud arm, far band |
| --- | --- |
| Channel: the cue that survives the file range is the recording chain (room, microphone, phone, codec, denoiser residue) | acc_F quiet near acc_F loud; Q_F near 1 or above |
| Voice: the bark carries the stable cue; the residual is mostly dog-neutral noise | acc_F quiet well below acc_F loud; Q_F well below 0.5 |
| Leak: bark tails, breathing or other dog sounds sit in the quiet frames | Q_F high, like the channel reading; the 40 dB gate sensitivity is meant to probe it |
| Mixed: both arms carry part of the cue | Q_F between 0.5 and 0.8 |

A high Q_F says the bark frames are not needed to match a dog across its file range. It does not
prove the cue is the channel, because quiet frames can hold low-level dog sound. A low Q_F does
not rule out channel colouring of the bark frames.

## Data, version and terms

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) by Lekhak, Wang, Dang and
Zhu, revision `34c9047dcff6744700ce772d6acb313884ba8b14`, described in the
[DogSpeak paper](https://doi.org/10.1145/3746027.3758298) (S12). License
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Basis: the owner's [S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) (PR #17) for local,
non-commercial analysis. This run pins the revision, credits the authors and S12, publishes only
aggregates and original code, and trains nothing. **Open gap:** the published sources do not
document permission from the YouTube and TikTok video owners. No clip, feature, file name, file
number or dog ID goes into Git, the JSON output or the PR. No new source ID is needed (S320 to S322,
reserved for this test, stay unused). SOURCES.md gets a use-log row only.

Inputs, all in the shared local cache that #83's run filled (read-only, outside Git):

- `metadata.csv`, 3,738,829 bytes, SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05` (the pinned T-6 digest).
- `listing.csv`, the Hub file listing of the 33 release folders of the 32 dogs, 5,884,781 bytes,
  SHA-256 `d19d372234c0812fc377a897d5da5e35298da535d242742a63a7c6d2fc2f8c05`. Each row is a file name
  and its published digest (SHA-256 for LFS files, Git blob SHA-1 for the rest).
- `clips/`, 2,880 WAV files, 143,965,020 bytes. Every file is checked against `listing.csv` before
  use. The cache's own `SHA256SUMS` has SHA-256
  `70afe78d6ce66207f7aa7d88c44e5eb61ac536fb8fe43e55af5474d8e429411d`.

## Bands and candidates (rebuilt from #83's frozen plan text, new code)

#83's plan commit `ba8aab6` fixed the bands. This run rebuilds them in new code and does not import
#83's code:

- Dogs: every dog ID with at least 500 rows in the pinned `metadata.csv` (32 dogs).
- Excluded: every file that T-6's `sample()` drew (3,344 files).
- Per dog, its n metadata rows are ranked by leading file number, k = 0 to n − 1. Reference R:
  10k < n. Near N: n ≤ 10k < 2n. Far F: 10k ≥ 9n.
- One `random.Random(20261223)`. Dogs in sorted dog-ID order, bands in the order R, N, F. Each
  band's non-excluded files, in file-number order, are shuffled with that generator. The first 30
  are candidates. The code stops unless the 2,880 candidates equal the cached file set.

## Frames, arms and admission (fixed now)

- Frames and masks: `experiments/t6_residual_frames.py` on origin/main (#58), unchanged.
  `frame_levels`: 25 ms frames every 10 ms after removing the clip mean, dB of mean square.
  `masks(level, 30)`: **quiet** = at most 30 dB below the clip's peak frame and at least 5 frame
  steps from every frame within 20 dB of the peak; **loud** = within 10 dB of the peak.
- Usable clip, as in T-6 and #83: readable as mono 16-bit 16 kHz, at least 0.2 s, not all zeros,
  and not a PCM copy of another readable candidate (all copies dropped).
- **Eligible clip:** usable, with at least 10 quiet frames **and** at least 10 loud frames (#58's
  MIN_QUIET for each arm). Both arms use the same clips, so the arms differ only in frames.
- **Per band:** the first 20 eligible clips in the shuffled candidate order (#83's cap).
- **Eligible dog:** at least 8 eligible clips in each of R, N and F (#58's MIN_CLIPS). Other dogs are
  dropped and counted. **Stop rule:** fewer than 10 eligible dogs means blocked, nothing scored.
- This replaces the scout's 20 clips per band. Before freezing, the label-free count below found no
  dog with 20 eligible clips in every band. The bar of 8 is #58's existing value, not a new choice.

## Features

#58's `arm_features`: per clip and arm, the mean and SD of T-6's 20 mel cepstra over that arm's
frames (40 values). The mean of cepstrum 0 (level) is dropped, as T-9 and #83 dropped level. That
leaves **39 values per arm.** (The scout's outline said "40 features, mean of c0 dropped"; #58's arm
features have no duration term, so dropping c0 leaves 39.) Each arm is z-scored over all admitted
clips of all dogs and bands, without labels. Nothing is fitted or tuned. No classifier is used.

## Comparison (the swap rule of T-9, one test clip at a time)

R_i is the mean of dog i's admitted reference clips in that arm. For dogs i ≠ j, a test clip t_i of
dog i and t_j of dog j, both from band N:

- correct if |t_i − R_i|² + |t_j − R_j|² < |t_i − R_j|² + |t_j − R_i|², half a point if tied
  (difference under 1e-9).

Each dog pair's score is its share correct over all n_i × n_j clip pairings. acc_N is the mean over
all dog pairs. acc_F is the same with band F. Chance is 0.5. The reference band is never tested.

## Metric, uncertainty and decision rule

- **Primary:** Q_F = (acc_F quiet − 0.5) / (acc_F loud − 0.5).
- **Interval:** 95% percentile interval from 10,000 resamples of dogs with replacement
  (`numpy.random.default_rng(20261223).multinomial`). A pair of distinct original dogs counts
  w_i × w_j times, where w is how often each dog was drawn. All accuracies and ratios are recomputed
  in each resample from the same weights. Clips and centroids stay fixed.
- **Decision rule:**
  - **Supported, channel reading:** lower end of Q_F at least 0.8. The quiet residual carries the
    far-band identity about as well as the bark frames.
  - **Contradicted, channel reading falsified:** upper end of Q_F below 0.5. The bark frames carry
    clearly more of the identity that survives the file range.
  - **Inconclusive:** otherwise, and also if the lower end of acc_F loud is not above 0.5.
- **Falsifiers:** a Q_F upper end below 0.5 falsifies "the surviving cue is the recording chain"
  for these dogs and features. A lower end of at least 0.8 falsifies "the bark carries the stable
  cue and the residual is dog-neutral".

## Named checks, reported whatever they show; none can change the verdict

1. **Per arm and band:** acc_N and acc_F for quiet and loud, with intervals; Q_N, the same share
   for the near band.
2. **Far over near per arm:** (acc_F − 0.5) / (acc_N − 0.5) for quiet and for loud, with intervals.
   A quiet arm that fades more than the loud arm would point to locality in the residual.
3. **Label-shuffle null:** 1,000 permutations of whole test bands among dogs
   (`numpy.random.default_rng(20261224)`), the same permutation for both bands and both arms;
   reference centroids stay in place. For each arm and band: null mean, 95% range and
   p = (1 + draws at or above the observed value) / 1,001.
4. **Frames:** median and range of quiet and loud frames per admitted clip; median dB of the quiet
   frames below the peak.
5. **40 dB gate sensitivity:** quiet at most 40 dB below the peak, the same rules otherwise. Too few
   dogs reach 8 clips per band at 40 dB (0 in the count below), so this check admits dogs with at
   least **4** eligible clips per band (cap 20). Reported: acc_N, acc_F per arm and Q_F with
   intervals. A Q_F that falls with the stricter gate would point to leak from the bark.

## Robustness items, fixed now; none can change the verdict

6. **Level kept:** all 40 arm values, c0 mean included.
7. **Fixed count:** the first 8 eligible clips per band for every eligible dog, so every dog and band
   has the same number of clips.
8. **Whole-clip bridge:** #83's whole-clip features (`dogspeak_split_audit.features`, 41 values, c0
   mean dropped: 40) on the same admitted clips. acc_N, acc_F and the far-over-near ratio. This links
   the arms to #83's spent whole-clip result on this subset.
9. **Per dog:** each dog's mean far-band swap score over its partners, per arm; the number of dogs
   whose quiet score is below its loud score.
10. **Admission:** drops by reason over all 2,880 candidates, dogs dropped, clips per band, breeds
    of the eligible dogs.

## Forecast

acc_F quiet about 0.75, acc_F loud about 0.85, Q_F about 0.7, so inconclusive. Fewer clips per
band than #83 should lower both arms a little.

## Split and groups

Groups are dogs. Every eligible dog has a reference band and two held-out test bands. The test bands
are the reserved data. They are scored once. Nothing is tuned, so there is no validation set.
Dog-level resampling carries the uncertainty. Video IDs are not published, so file bands are a
proxy for recordings, not a split by video.

## Rival explanations and known limits before scoring

- One dog is one channel. Voice, room, microphone, phone and editing are not separable by dog.
- Quiet frames can contain dog sound: bark tails beyond 50 ms, breathing, panting, distant barks.
  The 40 dB check probes this only weakly, with few clips.
- Loud frames also carry the channel's colouring. Q_F compares two mixtures, not voice against
  channel.
- The clips were denoised with AudioSep and cut by a detector (S12). The residual is partly the
  denoiser's output, which may differ between channels.
- The quiet arm rests on fewer, often longer clips. Eligibility depends on clip length, so the
  admitted clips are not a random subset of #83's.
- Eligibility drops 10 of 32 dogs in the count below. The 22 kept dogs may not be typical.
- The intervals resample dogs, with clips fixed. Variation from drawing other clips is left out.
- The swap test asks "which of two dogs". Its scale differs from top-1 identity scores.

## Data already inspected before freezing

- PR #83's full record on its branch, which reports its JSON numbers (whole-clip swap accuracies on all 1,920 of its
  admitted clips: near 0.876, far 0.862; ratio 0.963, 0.864 to 1.092; same-breed and same-band
  exploratory numbers). #58's record and JSON (breed scores of quiet and loud arms on T-6's clips,
  quiet share 0.62). T-65's record. The T-9 swap rule.
- On 2026-12-23, by a throwaway script outside the repository, on the cached S01 files only:
  - The rebuilt candidate set equals the 2,880 cached files, and every cached file matches the
    cache's `SHA256SUMS`.
  - Frame levels and the two masks of every candidate, used only for counts. Drops: 100 shorter
    than 0.2 s, 4 PCM copies, 3 unreadable. At 30 dB, 1,218 usable clips have fewer than 10 quiet
    frames and 268 fewer than 10 loud frames; 1,375 clips are eligible. No quiet frame is digital
    silence. Median 33 quiet and 28 loud frames per eligible clip.
  - Dogs with at least K eligible clips in every band, 30 dB gate: K = 3: 30, 4: 29, 5: 28, 6: 26,
    **8: 22 (1,041 clips with the cap of 20)**, 10: 17, 12: 8, 15: 5, 20: 0. At 40 dB: K = 3: 23,
    **4: 20 (548 clips)**, 5: 13, 6: 8, 8: 0.
- No cepstrum, centroid, distance or score was computed for this question. The breeds of the
  eligible dogs were not looked up.

## Stop rule and budget

Score once, one process, a few minutes. If the run crashes, only bugs are fixed and the run is
repeated; the record will say so. Anything decided after the scores are seen is labelled
exploratory.

## Implementation notes, before scoring

Fixed in the harness commit, before any cepstrum, distance or score was computed:

- Code: [`experiments/t65_quiet_frame_identity.py`](../../experiments/t65_quiet_frame_identity.py),
  synthetic tests in [`tests/test_t65_quiet_frame_identity.py`](../../tests/test_t65_quiet_frame_identity.py).
  It imports only origin/main modules: T-6's `metadata`, `sample`, `read` and `features`, and #58's
  `frame_levels`, `masks` and `arm_features`.
- The code rebuilds the 2,880 candidates and stops unless they equal the cached file set. Each clip is
  checked against `listing.csv`: SHA-256 for LFS files, Git blob SHA-1 for the rest.
- "Unreadable" means the `wave` module cannot open the file as mono 16-bit 16 kHz.
- Drops are counted over all 2,880 candidates, by the first failing reason, in the order unreadable,
  too short, silent, PCM copy, fewer than 10 quiet frames, fewer than 10 loud frames.
- A tie is |2 (t_i − t_j)·(R_i − R_j)| < 1e-9, which is the difference of the two sides of the
  distance rule. A test checks the rearranged rule against the literal one.
- The null permutes whole test bands for the quiet and loud arms only, as planned.
- Items 6 to 9 use the primary's dogs and the same 10,000 resample weights. Item 7 z-scores over its
  own clips. Item 5 uses its own dogs and a new generator with the same seed. The rule is printed for
  items 6 and 7 for reference only; the verdict comes from the primary alone.
- Synthetic tests: bands follow file rank and skip excluded files; the published-digest check; the
  verdict bars; the swap rule against the literal distance rule with a tie; pair weights against an
  explicit dog resample; a planted voice cue is found by the loud arm only; a planted channel cue is
  found by the quiet arm (and also by the loud arm, because the floor colours the loud frames' mel bands
  away from the tone); admission drop reasons and the per-band minimum.

## Bug fix after the first run, before any score

The first run at `cc17f52` stopped before any cepstrum or score was computed. `describe` counted
distinct breeds (5) as dogs, so the stop rule of 10 dogs fired on both gates. It printed admission
counts only: 22 eligible dogs and 1,041 clips at 30 dB, 20 dogs and 548 clips at 40 dB, as in the
pre-freeze count, and the breeds of the eligible dogs (30 dB: 9 shiba inu, 6 husky, 3 pitbull,
2 chihuahua, 2 German shepherd). The fix counts dog IDs, and a test now checks it. Nothing else
changed. The scoring run follows this commit.

## Handoffs and track record

- Track ID, parent and plan commit: T-65, parent T-6; next test named by PR #83; plan commit is this
  commit
- Track owner, data steward, analyst and first self-check: Claude Code (Opus 5.5) for
  @lazarevtill, who is accountable. The roles overlap, because one agent holds all of them
- Independent checker: a separately started agent, after the results commit
- Records: LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md rows follow with the results
