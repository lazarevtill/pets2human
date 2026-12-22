# Run: DogSpeak · how many clips does an open sound tagger hear as non-dog sound, and does that differ by breed?

- Status: **supported within scope, as a candidate only**. Scored once. YAMNet hears 24% of the clips as non-dog
  sound, and the share differs by breed (p = 0.004). The breed-linked part comes from other-animal and other classes,
  which also fits the tagger mishearing some breeds' calls. Speech, the most frequent winning non-dog class, does not differ by breed.
- Species and scope: dogs; the 2,520 DogSpeak clips of 126 dogs that [T-6](2026-12-21-dogspeak-split-inflation.md)
  scored. Breed and sex are dataset metadata. The tagger's output is a second opinion about what a clip sounds
  like, not ground truth, and says nothing about situation, meaning or feeling.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) acts as
  track owner, data steward and analyst. Checker: a second Claude agent (Opus 5.5), not blind; see the handoffs.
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

## Results, 2026-12-22

**The tagger hears 612 of the 2,520 clips (24.3%, 95% interval 21.7% to 26.9%) as something other than a dog, and
the share differs between breeds (Kruskal–Wallis H = 14.5, permutation p = 0.004, ε² = 0.12).** Under the frozen rule
this makes non-bark content a **candidate channel confound for T-6**. The share is also well above the 10% bound.

Scored once at commit `e1e1c91`, one process, 150 s, 7,271 windows. Python 3.13.13, `ai-edge-litert` 2.5.0,
NumPy 2.4.6, SciPy 1.17.1. Output [JSON](2026-12-22-dogspeak-yamnet-label-validity.json), SHA-256
`6c04a5142ce2296ccdc40570e1f3caded7d9b84503735d65032c2402f7d91448`. 126 dogs, 20 clips each.

Intervals below resample dogs within breed (10,000 draws); p values come from 2,000 permutations of breed between
whole dogs of the same sex (smallest possible 0.0005).

| Non-dog share, by breed (dogs) | All non-dog groups | Speech-like | Music | Other animals | Other |
| --- | --- | --- | --- | --- | --- |
| Chihuahua (20) | 31.3% (23.5–39.3) | 14.5% | 3.5% | 17.0% | 23.3% |
| German shepherd (26) | 16.9% (12.3–21.7) | 11.4% | 3.8% | 7.7% | 10.0% |
| Husky (24) | 19.2% (14.2–24.6) | 13.5% | 3.1% | 6.5% | 10.8% |
| Pitbull (25) | 25.6% (19.6–32.2) | 14.6% | 2.8% | 12.6% | 16.2% |
| Shiba inu (31) | 28.9% (23.4–34.5) | 13.9% | 5.8% | 17.3% | 16.8% |
| **All 126 dogs** | **24.3% (21.7–26.9)** | 13.5% (11.8–15.3) | 3.9% (3.1–4.8) | 12.3% (10.6–14.1) | 15.2% (12.9–17.4) |
| Breed p (ε²) | **0.004 (0.12)** | 0.61 (0.02) | 0.077 (0.07) | 0.0005 (0.17) | 0.011 (0.10) |

A clip counts in a group column when that group's score beats the dog group's, so a clip can count in more than one
column. The group tests are five uncorrected tests on the same dogs.

**Where the breed difference comes from.** Speech is the most frequent single winning class: it is the highest
non-dog class in 233 of the 612 non-dog clips, and about one clip in seven has a speech-like score above its dog score.
As a group, "other" beats the dog score more often (15.2% against 13.5%).
It does not differ by breed (p = 0.61). The breed-linked part is in the other-animal and other classes: chihuahua and
shiba inu clips score above the dog group on other animals more than twice as often as German shepherd and husky
clips. As frozen in the plan, that pattern fits YAMNet mishearing some breeds' own calls as well as it fits channel
contamination. The most frequent winning non-dog classes after Speech were Cat (36 clips), Livestock (28), Roaring
cats (25), Music (20), Fowl (13), Crying (13), Wild animals (13), Turkey (12) and Grunt (12).

**Checks, frozen in the plan; none can change the verdict**

| Check | Share (95% interval) | Breed p |
| --- | --- | --- |
| 3. "Canidae, dogs, wolves" counted as dog | 24.3% (21.7–26.9), identical | 0.004 |
| 4. Any human voice class above the dog group | 16.4% (14.3–18.6) | 0.10 |
| 5. Confident: the winning non-dog score is at least 0.5 | 8.0% (6.8–9.3) | 0.12 |
| 6. First window only | 24.7% (22.0–27.4) | 0.0045 |
| 7. Dog group score below 0.1 | 16.3% (14.0–18.7) | 0.017 |

- Check 3: the wolf class never decided a clip.
- Check 5: when only confident non-dog scores count, the share falls to 8% and no breed difference is shown
  (chihuahua 8.0%, German shepherd 5.2%, husky 6.3%, pitbull 10.4%, shiba inu 9.7%). Much of the breed-linked share
  rests on low scores.
- Check 6: the first window alone gives the same answer, so the extra windows of longer clips are not the cause.
- Check 8: dog shares range from 0 to 0.75 (quartiles 0.10, 0.25, 0.30); 14 of 126 dogs have at least half of their
  clips heard as non-dog.

**Self-check by a second route.** A separate script by the same agent, sharing only T-6's clip selection, redid the
windowing, the class ranges (typed from the plan table), the clip rule and a hand-written tie-corrected H, with other
seeds: 612 non-dog clips, share 0.2429 (0.217 to 0.270 from 2,000 draws), H = 14.469, p = 0.007. This repeats the
calculation on the same audio with the same tagger; it is not independent evidence. The recount script is not
published, so this paragraph cannot be rerun from the repository. The checker's own recount (also unpublished; see
the handoffs) gave the same 612 clips, H = 14.469 and per-breed shares.

## Conclusion

On T-6's clips, an open tagger hears a quarter as something other than a dog. That is a fact about the tagger's
output, not about what is in the clips. Under the frozen rule, the non-dog share differs by breed, so non-bark content
stays a **candidate** confound for T-6's held-out breed signal. It is not shown to be one. The breed-linked part comes
from other-animal and other classes, and no breed difference is shown when only confident non-dog scores count
(p = 0.12). Mishearing of some breeds' calls fits that as well as contamination does. The clearest kind of
contamination, speech as the tagger hears it, beats the dog score in about one clip in seven but does not differ by breed. T-6's result is not withdrawn: this run fits no breed model.

**What it means for the translator goal.** A web bark corpus that has been denoised and cut by a bark detector
still holds sound that a general tagger calls speech in about one clip in seven. Models trained on such clips may
learn from it, so a sound-type filter or a listening check belongs before training.

## Limits

- YAMNet output is not ground truth, and no person listened. In the [S02 run](2026-12-21-s02-speech-detectors.md) it
  flagged only 16% of marked human voice time in play recordings, so it can miss speech; here it may also call barks
  speech. Neither error rate is known for these clips.
- The rule counts any non-dog score above the dog score, however low. Check 5 shows how much depends on that.
- The intervals treat each dog's 20 clips and the tagger's scores as fixed; they leave out tagger noise.
- The clips were denoised by the authors, so removed sound cannot be seen, and some labels are wrong
  ([T-6 release audit](2026-12-21-dogspeak-split-inflation.md#release-audit-complete-descriptive)).
- Breed is metadata, and only five breeds with 20 to 31 dogs each are compared. Body size and call type go with breed.
- On another machine, small floating-point differences in the tagger could move a few clips across the rule.

## Next discriminating test

Refit T-6's frozen dogs-held-out breed arm (same features, classifier and fold seeds) on the 1,908 clips the tagger
hears as dog only, against the same number of clips removed at random from each dog. If non-dog content carries
breed, held-out macro-F1 falls more with the tagger's removal than with the random one. A blinded listening check of
a sample of flagged clips would then tell contamination from mishearing.

## Reproduce

The 3,344 sampled clips take about 160 MB; the run takes about 3 minutes on one core.

```sh
work=$(mktemp -d)
python3 -m experiments.dogspeak_split_audit fetch DOGSPEAK_DIR  # T-6's sample; read the S01 conditions first
curl -fsSL https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/resolve/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675/yamnet.tflite -o "$work/yamnet.tflite"
curl -fsSL https://raw.githubusercontent.com/audioset/ontology/d417d32bf59c711abb5910fd2f76a0eb44697991/ontology.json -o "$work/ontology.json"
python3 -m venv "$work/venv" && "$work/venv/bin/pip" install -r experiments/s02_speech_detectors_requirements.txt
"$work/venv/bin/python" -m experiments.dogspeak_yamnet DOGSPEAK_DIR "$work" > "$work/result.json"
diff research/runs/2026-12-22-dogspeak-yamnet-label-validity.json "$work/result.json"
```

The script checks both downloads against the SHA-256 digests above, the clip sample against T-6's digest, and the
class groups against this plan. [Tests](../../tests/test_dogspeak_yamnet.py) cover the group precedence, windowing,
ties, permutations within sex, resampling within breed, a planted breed difference and every verdict branch, on
made-up data only.

## Sources and permission

- **S01 DogSpeak** by Lekhak, Wang, Dang and Zhu ([release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset),
  revision `34c9047`; [paper](https://doi.org/10.1145/3746027.3758298), S12), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
  Subset: T-6's 2,520 admitted clips, read locally and scored by an unchanged tagger, for non-commercial research under
  the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse). Changes: clips cut into windows and reduced to
  aggregate shares. **Gap:** the clips come from YouTube and TikTok videos, and the published sources do not document
  permission from the video owners; this run does not resolve that.
- **S65 YAMNet for LiteRT** by Google ([model](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675)),
  [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0): run unchanged; its embedded label names are quoted in
  the JSON; the model is not redistributed.
- **S70 AudioSet ontology** by Google ([ontology.json](https://github.com/audioset/ontology/blob/d417d32bf59c711abb5910fd2f76a0eb44697991/ontology.json),
  commit `d417d32`), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): its class hierarchy was read to
  group YAMNet's classes. Only the resulting index lists and class names are published, with credit; no description
  text or example links are copied.
- **Published:** original code, the plan, aggregate counts, shares and intervals, and class names. **Not published:**
  audio, file names, dog IDs, per-clip scores, features, predictions or models. Local outputs stay outside Git.

## Handoffs and track record

- Track T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6). Frozen plan commit `480d093`; code commit
  `e1e1c91`, before any clip was tagged; [PR #68](https://github.com/lazarevtill/pets2human/pull/68).
- Owner @lazarevtill. Track owner, data steward and analyst: Claude Code (Opus 5.5), working for @lazarevtill.
- Checker: a second Claude agent (Opus 5.5) checked head `6e29e1c` on 2026-12-22, not blind (it read the PR). Result:
  pass with minor issues. It confirmed that the plan commit holds only the plan and that the frozen text is unchanged,
  found no private data in the diff, and matched every number in the record, PR, log and review row to the JSON. It
  reran the 8 new tests and the full suite (all pass) and the link checker (0 broken). In a fresh venv from the pinned
  requirements it reran `main()`; the output was byte-identical to the committed JSON (SHA-256 `6c04a514…`). Its own
  recount, sharing only `admit()` with this PR, gave 612 clips, share 0.2429, H = 14.469 and the same per-breed
  shares. It did not check the permutation p by a second route or whether a listener would agree with the tagger.
- Cleanup after the check, 2026-12-22, wording only, no rescoring: "Speech, the most common non-dog sound (13.5%)" became
  "the most frequent winning non-dog class", because 13.5% is the speech-like group share and the "other" group is
  larger; the PR no longer says check 6 shows that clip length does not explain the result, only that the extra windows
  of longer clips are not the cause; the self-check script is now marked unpublished. The frozen plan is unchanged.
- Outputs: the steward checked the S01 conditions, S65 terms and S70 license, and pinned all three; the analyst wrote
  the harness and tests, scored once and wrote this record. Unresolved: a blind replay by a person, and the video-owner gap.
- Self-check: the second-route recount above, by the same agent on the same audio. Checker replay as above. No fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S01, S12, S65 and S70,
  [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none; it qualifies how T-6 is read.
