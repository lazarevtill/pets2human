# Run: DogSpeak · do quiet non-bark frames carry dog identity across the file range as well as bark frames do?

- Status: **inconclusive** under the frozen rule ([results](#results-2026-12-23)). Quiet frames kept
  0.852 of the bark frames' far-band score above chance (0.691 to 1.029). The lower end missed the 0.8
  bar; the upper end is far above the 0.5 falsifier. Plan frozen in `b03ff40` before any cepstrum,
  distance or score was computed; harness and tests in `cc17f52`; one bug fixed in `f82fdec` before any
  score ([note](#bug-fix-after-the-first-run-before-any-score)); scored once. Independently checked:
  byte-identical replay and a matching second route; wording fixed after the check
  ([changes](#changes-after-independent-check-2026-12-23))
- Outputs: [scored run](2026-12-23-t65-quiet-frame-identity.json), SHA-256
  `baab7c564e034e8eb111e751e983f6f9ed188190319e7dc3b506717e5218bcdf`;
  [exploratory run](2026-12-23-t65-quiet-frame-identity-exploratory.json), SHA-256
  `ddc61553951b32b927d9f96e66f7170bb8c9e2a4092f2362981c2499b19b189c`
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

## Results, 2026-12-23

Scored once at `f82fdec`: one process, 17 s wall clock, with the planned command. Python 3.13.13,
numpy 2.4.6 and scikit-learn 1.10.0 (imported by the origin/main modules, never called). Output:
[`2026-12-23-t65-quiet-frame-identity.json`](2026-12-23-t65-quiet-frame-identity.json). Intervals
are 95% percentile intervals from 10,000 resamples of dogs, with clips fixed.

**Inputs and admission.** The rebuilt 2,880 candidates equal the cached files, and every file
matched its published digest. The digest of the sorted (file, SHA-256) list is
`911d8d301b8c08e68b72dd12d83c8eef3038dd0238d16b84747b5a8e9060f0a0`, the value #83 recorded.
Drops by first reason over all candidates: 1,218 had fewer than 10 quiet frames, 180 fewer than 10
loud frames, 100 were shorter than 0.2 s, 4 were PCM copies and 3 were unreadable. (The pre-freeze
count of 268 short of loud frames also counted clips already short of quiet frames.) **22 dogs and
1,041 clips** remain; 10 dogs were dropped. Each dog has 8 to 20 clips per band (median 16). Breeds:
9 shiba inu, 6 husky, 3 pitbull, 2 chihuahua, 2 German shepherd.

**Verdict under the frozen rule: inconclusive.** Q_F is 0.852 (0.691 to 1.029). The lower end is
below the 0.8 bar. The upper end is far above the 0.5 falsifier. The loud arm's far-band score is
above chance (lower end 0.766), so the guard does not apply.

**Gate wording.** The plan says quiet frames are "at most 30 dB below the clip's peak frame" (and
"at most 40 dB" in item 5). That wording is inverted. The code uses #58's `masks` unchanged, which
keeps frames **at least** 30 dB (or 40 dB) below the peak. Every number here follows the code.

| 22 dogs, 231 dog pairs; chance 0.5 | Quiet frames (30 dB or more below the peak, 50 ms from it) | Loud frames (within 10 dB of the peak) |
| --- | --- | --- |
| acc_N, near band | 0.786 (0.713 to 0.851) | 0.869 (0.792 to 0.931) |
| acc_F, far band | 0.787 (0.718 to 0.855) | 0.837 (0.766 to 0.900) |
| Far over near, (acc_F − 0.5) / (acc_N − 0.5) | 1.002 (0.800 to 1.257) | 0.911 (0.766 to 1.078) |
| Quiet share of the loud score above chance | Q_N 0.775 (0.626 to 0.924) | **Q_F 0.852 (0.691 to 1.029)** |

The forecast had the verdict right but the share too low: it expected quiet 0.75, loud 0.85 and
Q_F about 0.7.

### Named checks, as planned; none changes the verdict

1. **Per arm and band:** in the table. The quiet arm keeps its whole score from the near to the far
   band. The bark arm loses a little.
2. **Far over near:** quiet 1.002 (0.800 to 1.257), loud 0.911 (0.766 to 1.078). The quiet arm does
   not fade more than the bark arm, so there is no sign that the residual's match is local to
   neighbouring files.
3. **Label-shuffle null, 1,000 permutations of whole test bands.** Quiet: near null mean 0.500
   (95% range 0.426 to 0.579), far 0.501 (0.420 to 0.583). Loud: near 0.500 (0.395 to 0.606), far
   0.500 (0.402 to 0.591). All four observed scores lie above every permutation, p = 0.001.
4. **Frames per admitted clip:** quiet 10 to 1,279 (median 36), loud 10 to 947 (median 28). The
   quiet frames sit a median 38.7 dB below the clip's peak.
5. **40 dB gate (at least 4 clips per band):** 20 dogs, 548 clips (4 to 20 per band, median 8.5);
   quiet frames a median 46.4 dB below the peak. Quiet acc_N 0.793 (0.723 to 0.859), acc_F 0.740
   (0.641 to 0.830). Loud acc_N 0.862 (0.780 to 0.928), acc_F 0.822 (0.727 to 0.905). Q_F 0.746
   (0.459 to 1.095). The stricter gate lowers the quiet far-band score a little, on a smaller and
   different set of clips. The interval is too wide to separate bark leak from noise.

### Robustness items, as planned

6. **Level kept (40 values per arm):** quiet acc_F 0.795 (0.727 to 0.861), loud 0.839 (0.768 to
   0.903), Q_F 0.869 (0.709 to 1.053).
7. **Fixed count, the first 8 clips per band:** quiet acc_F 0.760 (0.676 to 0.841), loud 0.807
   (0.728 to 0.880), Q_F 0.847 (0.634 to 1.092); Q_N 0.715 (0.501 to 0.924). Fewer clips lower both
   arms, but the share holds.
8. **Whole-clip bridge on the same clips:** acc_N 0.888 (0.826 to 0.939), acc_F 0.873 (0.811 to
   0.927), far over near 0.961 (0.861 to 1.072). This is close to #83's 0.876, 0.862 and 0.963 on all
   1,920 of its clips, so the 22 eligible dogs behave like #83's 32.
9. **Per dog, far band, mean over partners:** quiet median 0.777 (0.640 to 0.936), loud median 0.818
   (0.705 to 0.984). 17 of 22 dogs score lower with quiet frames than with bark frames.
10. **Admission:** above.

### Exploratory, chosen after the scores were seen

Output: [`2026-12-23-t65-quiet-frame-identity-exploratory.json`](2026-12-23-t65-quiet-frame-identity-exploratory.json),
code: [`t65_quiet_frame_identity_explore.py`](../../experiments/t65_quiet_frame_identity_explore.py).
Same clips, resample weights and null seed. These do not change the verdict.

- **Cross-arm swap.** Do quiet and bark frames carry the same cue or two different ones? Reference
  centroids from one arm, test clips from the other, each arm z-scored on its own. Bark reference,
  quiet test: near 0.735 (0.670 to 0.795), far 0.741 (0.681 to 0.803). Quiet reference, bark test:
  near 0.782 (0.693 to 0.862), far 0.744 (0.668 to 0.821). Null p = 0.001 for all four. So a far
  clip's quiet frames pick out its own dog's bark-frame centroid three times in four. Much of the cue
  is shared by both kinds of frame. That fits a recording chain that colours bark and residual
  alike, or bark energy leaking into the quiet frames. It does not rule out a separate part of the
  cue in each arm.
- **Same-breed pairs only (56 pairs).** Quiet acc_N 0.694 (0.594 to 0.813), acc_F 0.693 (0.615 to
  0.787). Loud acc_N 0.781 (0.657 to 0.905), acc_F 0.742 (0.656 to 0.835). Q_F 0.795 (0.524 to
  1.131). Breed alone does not explain the quiet match.

### Self-check, second route by the same agent

A scratch script, not committed, redid the run another way. It rebuilt the bands with integer
rank bounds, decoded with soundfile instead of `wave`, computed frame levels and both masks in
plain loops from #58's plan text, and scored with the literal four-distance rule in loops. It used
#58's cepstra. Same result: candidates equal the cache; 22 dogs, 1,041 clips; quiet 0.7863 and
0.7869, loud 0.8694 and 0.8367, Q_F 0.8520. At 40 dB: 20 dogs, 548 clips, Q_F 0.7460.

### Reading, no stronger than the evidence

In these 22 DogSpeak dogs, with #58's frames and features and no trained model, the quiet residual
of a far-band clip matched its own dog in 79% of pairwise tests. The bark frames matched in 84%.
The quiet frames sit a median 39 dB below the clip's peak and at least 5 frame steps (50 ms) from
any frame within 20 dB of it. That gate does not show they hold no dog sound: quieter barks, tails
and breathing can pass it. Their match does not fade between the near and the far band. The quiet share of the bark score above
chance is 0.85, but its interval (0.69 to 1.03) misses the 0.8 bar. So the frozen rule says
inconclusive.

The interval rules out the voice-only reading's prediction (a share below 0.5). The null shows the
residual is not dog-neutral. Exploratory: quiet and bark frames share much of one cue.

*Interpretation, not tested here:* #83's far-band match does not need the peak bark frames. Quiet
frames carry most of it too. Whether that is the recording chain, the denoiser's residue or
low-level dog sound is open. This run does not tell them apart. The checker's exploratory leak
probe ([below](#changes-after-independent-check-2026-12-23)) hints that low-level dog sound near
louder events carries part of the quiet-arm score.

For a translator: DogSpeak dog IDs are one channel each, not clean labels of a voice. A model
trained on them may learn an uploader's recording chain. None of this concerns situation, meaning or intent, and nothing here
is a translation.

**Evidence strength:** inconclusive for the primary share. Moderate, within scope, for the named
check that quiet frames alone match dogs across the file range far above chance. Plan, harness, bug
fix and the single scoring run were committed in order. A second route by the same agent matched
every primary number. One dataset, 22 of 32 dogs, 9 of them shiba inu. An independent checker
replayed both outputs byte for byte and matched every primary number with its own code. That shows
reproducibility on the same data, not a new sample. Not shown: that the cue is non-vocal.

### Limits

- Eligibility kept 22 of 32 dogs and 1,041 of 2,880 candidates. Clips with 10 quiet frames are
  longer, so the admitted clips are not a random subset of #83's.
- Quiet frames can hold low-level dog sound: bark tails beyond 50 ms, breathing, distant barks. The
  40 dB check is too wide to rule this out. The checker's exploratory leak probe hints that some
  of it does carry part of the quiet score (far frames 0.681 against 0.745 for as many random
  quiet frames; not paired, wide intervals).
- How the detector cut each channel's clips is itself a dog cue (checker, exploratory: clip length
  and frame counts alone give 0.660 in the far band). Neither arm uses these values, but eligibility
  does.
- Loud frames carry the channel's colouring too. Q_F compares two mixtures, not voice against
  channel.
- One dog is one channel. Voice, room, microphone, phone, codec and denoiser are not separable.
- Reference centroids use 8 to 20 clips, fewer than #83's 20.
- File bands are a proxy for source videos. Video IDs are not published.
- The intervals resample dogs, with clips fixed. Variation from drawing other clips is left out.
- The run used the shared environment's numpy 2.4.6 and scikit-learn 1.10.0, not T-6's pins.
- The cross-arm and same-breed checks were chosen after the scores. The self-check was done by the
  same agent. The independent check replayed the same data; it is not a new sample.

### One next discriminating test

Split each clip's quiet frames into those **before the first** near-peak frame and those **after
the last** one, with a bar frozen in advance, and run the same far-band swap test on each. A bark's
reverberation tail can reach only the trailing frames. If leading frames match as well as trailing
ones, leak from the bark is not what carries the match, and the channel or denoiser reading gains.
If trailing frames clearly beat leading ones, bark tails carry it. The checker's leak probe has
already looked at these clips by distance to louder sound. A frozen version must list it as data
already inspected, or use clips this PR did not score.

### Reproduce

From the repository root, with DIR a folder outside Git holding `metadata.csv`, `listing.csv` and
the 2,880 `clips/` of #83's bands. Here DIR was the shared cache `S01/`, filled once by #83's
`python -m experiments.dogspeak_file_bands fetch DIR` (on #83's branch). The code checks the
metadata and listing digests, rebuilds the candidates and checks every clip, so any route to the
same files works.

```sh
python -m pip install -r experiments/dogspeak_requirements.txt   # numpy; scikit-learn is imported, not called
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_quiet_frame_identity import main; main()" \
  DIR > research/runs/2026-12-23-t65-quiet-frame-identity.json
python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_quiet_frame_identity_explore import main; main()" \
  DIR > research/runs/2026-12-23-t65-quiet-frame-identity-exploratory.json
python -m unittest tests.test_t65_quiet_frame_identity   # synthetic; most tests skip without numpy
```

Both JSON files should match the SHA-256 values at the top.

### Sources and permission

[DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) (S01) by Lekhak, Wang,
Dang and Zhu, revision `34c9047`, described in their [paper](https://doi.org/10.1145/3746027.3758298)
(S12, cited for the dataset only), under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Basis: the owner's
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse) for local, non-commercial analysis.
Subset: `metadata.csv` (pinned SHA-256), the file listing of the 33 folders of the 32 dogs with at
least 500 clips, and the 2,880 clips of #83's bands, read from the local cache. Actions: decoded,
cut into frames and reduced in memory to cepstral summaries of quiet and loud frames; compared by
distance to band centroids. No model was fitted. Published: counts, scores, intervals and original
code. Not published: audio, file names, file numbers, dog IDs, features or per-clip values. Nothing
adapted from the dataset is shared. The independent checker read the same subset locally under the
same decision and published only aggregates in its PR comment. **Open gap:** the published sources do not document permission
from the YouTube and TikTok video owners. No new source ID; S320 to S322 stay unused.

## Changes after independent check (2026-12-23)

A separate checker agent replayed `631efd7` in a fresh worktree with the shared `S01/` cache
([comment](https://github.com/lazarevtill/pets2human/pull/89#issuecomment-7979598908)). Both
outputs were byte-identical to the committed JSON, and the full test suite passed. Its own second
route (own band rebuild, soundfile decoding, own levels and masks, literal four-distance rule,
explicit dog resample) matched every primary number. It found no tuning, no reuse of the reserved
bands and no rights problem. Decision: fix needed, wording only. The numbers and the verdict stand.
The frozen plan above is unchanged, and the earlier wording is in Git history.

1. **"No bark" overclaimed.** The gate keeps frames at least 30 dB below the peak and 50 ms from
   frames within 20 dB of it. Quieter barks, tails and breathing can pass. The results table
   header, the reading, the PR table header, the LOG question and the DISCOVERY_REVIEWS row now
   name the gate instead. The record's title, the frozen question and the module docstring keep
   "non-bark" and "(no bark)" as written; read them as "quiet by this gate".
2. **Inverted gate wording in the plan.** The plan says "at most 30 dB below the clip's peak
   frame". The code keeps frames at least 30 dB below it. A line under the verdict now says so.
3. **#83's reading.** "#83's transfer should not be read as a stable vocal cue" went past an
   inconclusive primary. The reading, the PR body and the DISCOVERY_REVIEWS row now say: #83's
   far-band match does not need the peak bark frames; quiet frames carry most of it too; whether
   that is the recording chain or low-level dog sound is open.
4. **Cross-arm line.** "It does not fit two separate cues" is replaced. A cross-arm score above
   chance shows a shared part of the cue. It does not rule out a separate part in each arm.
5. **Check status.** The status line, evidence strength, limits, handoffs, LOG row, DISCOVERY_REVIEWS
   row and PR body now cite the check instead of "pending". The SOURCES row now says the checker
   read the same subset locally.

**The checker's rival tests.** These are the checker's exploratory checks, chosen after the results
and run on the same scored clips. Its code is not in this repository, and this revision did not
rerun them. Far band, chance 0.5:

| Checker, exploratory | Dogs, clips | Far-band score |
| --- | --- | --- |
| Quiet frames at least 100 ms from any frame louder than the 30 dB gate | 18, 470 | 0.681 (0.573 to 0.785) |
| As many quiet frames, drawn at random | 18, 470 | 0.745 |
| As many quiet frames, nearest to louder sound | 18, 470 | 0.772 |
| The same three at 50 ms | 22, 832 | 0.749, 0.775, 0.784 |
| Q_F on the same 18 dogs: all quiet frames, then only the 100 ms frames | 18, 470 | 0.838, then 0.606 (0.271 to 0.942) |
| Clip length and quiet and loud frame counts only | 22, 1,041 | 0.660 (0.565 to 0.749) |
| Peak level, absolute quiet level, quiet level below the peak | 22, 1,041 | 0.593 (0.517 to 0.670) |

Quiet frames far from louder sound still match the dog well above chance. At equal frame counts,
the frames near louder sound carry more of the match. So low-level dog sound near events probably
carries part of the quiet-arm score. The comparison is not paired and the intervals are wide, so
this is a hint, not a test. It adds to the leak limit above. It does not change the verdict.

**Recommended claim limit, adopted.** Supported within scope: quiet frames alone match DogSpeak
dogs across the file range far above chance, and they do not fade from the near to the far band.
Inconclusive: whether they carry as much as the bark frames. Not shown: that the cue is non-vocal.

**Rerun for this revision.** No code changed. With the shared venv (Python 3.13.13, numpy 2.4.6)
and the planned commands, the scored run took 17 s and the exploratory run 12 s. Both outputs were
byte-identical to the committed JSON (SHA-256 `baab7c56…bcdf` and `ddc61553…189c`).
`python -m unittest discover -s tests`: 497 tests, 1 skipped, OK.

## Handoffs and track record

- Track: T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65)); parent T-6
  ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)); next test named by
  [PR #83](https://github.com/lazarevtill/pets2human/pull/83); this PR
  [#89](https://github.com/lazarevtill/pets2human/pull/89); plan commit `b03ff40`; harness commit
  `cc17f52`; bug fix `f82fdec`
- Track owner, data steward, analyst and first self-check: Claude Code (Opus 5.5) for
  @lazarevtill, who is accountable. The roles overlap, because one agent held all of them. As data
  steward it checked the S01 conditions, the metadata and listing digests and every clip's published
  digest, and kept identifiers out of Git and the JSON. As analyst it wrote the harness and tests,
  scored once and ran the exploratory step. As first self-check it redid the run by a second route
- Independent checker: a separately started agent replayed `631efd7` byte for byte and matched every
  primary number with its own code
  ([comment](https://github.com/lazarevtill/pets2human/pull/89#issuecomment-7979598908)). That shows
  reproducibility, not a new sample. Decision: fix needed, wording only; this revision addresses
  every finding ([changes](#changes-after-independent-check-2026-12-23))
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log) (S01, S12) and
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md), each for PR #89. No README discoveries change:
  #83's DogSpeak paragraph is not on main yet, and the primary is inconclusive. The maintainer decides
  whether to qualify #83's wording with this result
