# Run: DogSpeak · how many clips does an open sound tagger hear as non-dog sound, and does that differ by breed?

- Status: **proposed**. Plan frozen before any clip was tagged.
- Species and scope: dogs; the 2,520 DogSpeak clips of 126 dogs that [T-6](2026-12-21-dogspeak-split-inflation.md)
  scored. Breed and sex are dataset metadata. The tagger's output is a second opinion about what a clip sounds
  like, not ground truth, and says nothing about situation, meaning or feeling.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) acts as
  track owner, data steward and analyst. Checker: pending.
- Date: 2026-12-22. Runtime: Python 3.13 with the [pinned LiteRT packages](../../experiments/s02_speech_detectors_requirements.txt).
- Command (added with the code, before scoring): `python -m experiments.dogspeak_yamnet DOGSPEAK_DIR MODEL_DIR`

## Plan, frozen before any clip was tagged

**Question.** T-6 found that breed is recognized above chance on dogs the model never heard
(macro-F1 0.431, shuffled labels 0.200), but one dog is one web channel, so channel habits could carry
that signal. One such habit is sound that is not the dog: speech, music, other animals or noise left in the
clips after the authors' denoising and bark detection. How many of the T-6 clips does an open sound tagger
hear as something other than a dog, and does that share differ between breeds?

**Claim under test.** Non-dog content, as YAMNet hears it, differs by breed across DogSpeak dogs, and so is a
candidate channel confound for T-6's held-out breed signal. The opposite reading, that the clips are dog sound
as far as the tagger can tell, is what T-6 tacitly assumed.

**Eligibility.** Exactly T-6's admitted clips: `admit()` in [the T-6 reader](../../experiments/dogspeak_split_audit.py),
which checks the pinned metadata and the SHA-256 digest of the sampled candidates. Counted on 2026-12-22 before
freezing: 126 dogs, 2,520 clips (20 per dog), 16 kHz mono 16-bit, 0.21 to 20.99 s, median 1.02 s. Dogs by breed
(female / male): chihuahua 9 / 11, German shepherd 9 / 17, husky 16 / 8, pitbull 13 / 12, shiba inu 14 / 17.

**Data and terms.** S01 [DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset), revision
`34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256 `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`,
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), by Lekhak, Wang, Dang and Zhu, described
in their paper (S12). Basis: the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse) for local,
non-commercial analysis. The clips were cut from YouTube and TikTok videos, and the published sources do not
document permission from the video owners. That gap stays open. Only aggregate numbers and original code are
published: no audio, file name, dog ID, per-clip score, feature or prediction.

**Tagger.** S65 [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675)
(Google, Apache 2.0), `yamnet.tflite` SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`,
the same file as in the [S02 speech detector run](2026-12-21-s02-speech-detectors.md). It returns 521 AudioSet class
scores per window of 15,600 samples (0.975 s). Its embedded label list was read; it was run unchanged and is not
redistributed. Packages: `ai-edge-litert==2.5.0`, `numpy==2.4.6`, `scipy==1.17.1`, installed in a new virtual
environment from the pinned file.

**Class groups, frozen here.** Group membership follows the [AudioSet ontology](https://github.com/audioset/ontology/blob/d417d32bf59c711abb5910fd2f76a0eb44697991/ontology.json)
(Google, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), commit `d417d32`, `ontology.json` SHA-256
`9c685f4403eecc3ca9be37fd7285cf212feaaea6ff7229d3e7ca89e0d1f2d15d`, matched to YAMNet's labels by display name
(all 521 match). Indices are YAMNet output positions.

| Group | Rule | YAMNet indices |
| --- | --- | --- |
| Dog | Dog, Bark, Yip, Howl, Bow-wow, Growling, Whimper (dog) | 69–75 |
| Neither side | Animal, Domestic animals, pets (generic parents); Silence | 67, 68, 494 |
| Speech-like | Speech and its descendants, Human voice, Conversation, Narration. "Human voice" is an abstract AudioSet class that YAMNet does not output, so it adds nothing | 0–5 |
| Music | Music and its descendants | 25, 27–28, 87, 132–276 |
| Other animals | Animal and its descendants, minus the dog and generic classes | 76–86, 88–131 |
| Other | Every remaining class | 6–24, 26, 29–66, 277–493, 495–520 |

Groups are assigned in the order of the table, so a class with two parents goes to the first group that claims it.
Only Cowbell (87) is affected: it sits under both Music and Animal and is counted as music. The 511 non-dog
classes are in exactly one non-dog group. Human voice classes outside Speech and Music (6–24, 26, 29–34: shouts,
laughter, crying, singing, humming, groans, grunts) fall in "other", as do breathing sounds such as Pant (40), as the
editor's rule says; check 4 below counts the human voice classes separately.

**Tagging rule.** Samples are divided by 32,768, with no other scaling. Each clip of n samples is cut into
1 + ceil(max(0, n − 15,600) / 7,680) windows of 15,600 samples, starting every 7,680 samples (0.48 s, YAMNet's own
hop); the last window is padded with zeros. A group's clip score is the highest score of any class in the group in
any window. **A clip is non-dog if any non-dog group's clip score is strictly greater than the dog group's.**

**Groups and split.** No model is fitted, so there is no training or test split. The unit of uncertainty is the dog:
each dog's share is the fraction of its 20 clips that are non-dog.

**Primary metrics**

- (a) Overall non-dog share: non-dog clips / 2,520, which equals the mean of the 126 dog shares. 95% percentile interval
  from 10,000 bootstrap draws in which dogs are resampled with replacement within breed (seed 20261221).
- (b) Kruskal–Wallis H across the five breeds on the 126 dog shares (SciPy, tie-corrected; H = 0 if all shares are equal).
  p = (1 + number of permuted H ≥ observed H) / 2,001, from 2,000 permutations of breed between whole dogs of the same
  sex (seed 20261221). Effect size reported beside it: ε² = H / 125.

**Baseline and comparison.** There is no learned baseline. The comparison is between breeds, with the permutation
null as the reference, and the 10% bound below marks how much contamination would matter.

**Decision rule and falsifier**

1. Breed p < 0.05: **non-bark content is a candidate channel confound for T-6**. Claim supported within scope.
2. Breed p ≥ 0.05 and the upper end of the interval in (a) < 10%: **no tagger-visible contamination that could carry
   breed**. Claim contradicted within scope (the falsifier).
3. Breed p ≥ 0.05 and the share in (a) ≥ 10%: **contamination without a breed link**. Inconclusive for the confound.
4. Breed p ≥ 0.05, share < 10%, upper end ≥ 10%: inconclusive on the amount, no breed link shown.

A p ≥ 0.05 with 126 dogs does not show that breeds are equal; the per-breed shares and ε² show what size was not excluded.

**Also reported, whatever they show; they cannot change the verdict**

1. The share for each non-dog group (that group's clip score above the dog group's), with the same interval and
   permutation p. Five tests on the same dogs, not corrected.
2. Each breed's non-dog share (mean of its dog shares) with a within-breed dog bootstrap interval.
3. Sensitivity: "Canidae, dogs, wolves" (117), which AudioSet files under wild animals, moved to the dog side.
4. Any human voice: all 35 AudioSet "Human voice" descendants that YAMNet outputs (0–34), against the dog group.
   This overlaps with speech-like and other.
5. Confident non-dog: as the primary rule, and the winning non-dog clip score is at least 0.5.
6. First window only: the primary rule on each clip's first window, so long clips get no extra chances.
7. Clips whose dog-group clip score is below 0.1.
8. Spread of the 126 dog shares (minimum, quartiles, maximum) and the number of dogs with a share of at least 0.5.
9. The ten classes most often the highest-scoring non-dog class in non-dog clips, by name and clip count.

Checks 3 to 7 report a share, interval and breed p by the same method.

**How the result will be read.** A breed difference driven by speech-like or music content reads as channel
contamination. One driven by other animals or "other" also fits YAMNet mishearing some breeds' own calls (husky
howls as wolves, small-dog yips as birds or squeaks), which is about the barks, not the channel. Neither reading
says which channel habit carries T-6's breed signal; that needs a test that removes the flagged clips and refits.

**Rival explanations**

- YAMNet's errors on denoised, trimmed web audio: AudioSep artifacts may score as noise classes, and barks may score as
  knocks, claps or other animals. The tagger was trained on AudioSet, not on this audio.
- A dog's own panting, breathing or sniffing may score as the human-body classes Pant, Breathing or Sniff, which count
  as "other" under the frozen rule (check 9 names the classes that win).
- Clip length differs between dogs; longer clips give more windows and more chances for a non-dog score (check 6).
- Breeds differ in call type (howling, yipping), so a breed difference may be about the calls, not other sounds (checks 1, 3, 9).
- Some labels are wrong: one recording is filed under 8 dogs of all five breeds ([T-6 release audit](2026-12-21-dogspeak-split-inflation.md#release-audit-complete-descriptive)).

**Data already inspected before freezing.** For this run: the clip and dog counts and the duration range above,
from `audit()`; the YAMNet label list and model input and output shapes, without any audio; the AudioSet ontology.
No clip has been tagged. From the repository: the T-6 record, including its results (duration, level and clipping
summaries, near-copies, the copy audit, and the breed scores), and the [S02 speech detector run](2026-12-21-s02-speech-detectors.md),
where YAMNet missed most marked human voices in play recordings. Seen only as titles: open PRs [#49](https://github.com/lazarevtill/pets2human/pull/49)
(recording descriptors alone recovered 9% of the cepstral breed score) and [#58](https://github.com/lazarevtill/pets2human/pull/58)
(residual audio, a plan). The DogSpeak paper says the clips were denoised with AudioSep and cut by a bark detector,
so mostly dog sound is expected.

**Budget and stop.** One scoring run, at most 2 processes and about 15 minutes. If the run fails before printing
results, the error is fixed, recorded here and the run repeated. Groups, windows and rules are not changed after
any output is seen. Anything added afterwards is labelled exploratory. A human listening check is out of scope.

**Known limits before scoring.** YAMNet output is not ground truth, and no person listens to the clips. The clips
were already denoised, so sound the authors removed cannot be seen. A breed difference would make non-dog content
a candidate, not a demonstrated cause, of T-6's held-out breed signal.

## Handoffs and track record

- Track T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6). Plan commit and PR: added after the plan is pushed.
- Owner @lazarevtill. Track owner, data steward and analyst: Claude Code (Opus 5.5). Checker: pending.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md), updated with the result.
