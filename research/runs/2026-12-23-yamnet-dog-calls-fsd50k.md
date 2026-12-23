# Run: does an off-the-shelf sound tagger find and name dog barks and growls on recorders it was not trained on?

- Status: **on hold for source review**. The [retrospective CC0 and CC BY comparison](#retrospective-cc0-and-cc-by-comparison)
  covers 259 clips. The [original results](#results-2026-12-23) remain historical. The plan below is preserved.
- Species and scope: dogs; sound clips that people uploaded to Freesound. Names of sounds only, nothing about why a dog calls
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan.
  A second Claude agent will be data steward and analyst, a third the checker
- Repository commit: branch from `781ac5b`, 2026-12-23

## Question

YAMNet is a free tagger trained on YouTube sound (AudioSet). **On dog clips from Freesound, does it tell barks from growls, with
each uploader counted once?** And how often does it miss a dog call, or report one where there is no dog?

- **Hypothesis:** yes, with balanced accuracy of at least 0.75, halfway between guessing (0.50) and perfect (1.00).
- **Competing explanations:** a simple difference in brightness is enough and the tagger adds nothing; a few prolific uploaders
  carry the result; it names nearly everything "bark".

**Why it matters.** The project cannot yet detect vocal events reliably. Several runs here already use YAMNet to find dog calls
([#110](https://github.com/lazarevtill/pets2human/pull/110), [#68](2026-12-22-dogspeak-yamnet-label-validity.md)) without knowing its error
rates on independent recorders. A translator has to name the kind of call before anything else.

## Data and terms

- **FSD50K 1.0**, Fonseca and coauthors, [Zenodo 4060432](https://doi.org/10.5281/zenodo.4060432). The dataset is CC BY 4.0. Each clip has its own
  licence in the release metadata: CC0, CC BY 3.0, CC BY-NC 3.0 or CC Sampling+ 1.0. A clip with any other or no licence is left out.
  Local, non-commercial analysis. Only totals, code and credit are published: no clip, clip ID, title or uploader name.
- Clips come one by one from the [mirror](https://huggingface.co/datasets/Fhrozen/FSD50k) at revision `ccf1aca`. Every file must match the
  CRC-32 in the central directory of the official Zenodo archive, or it is not used.
- **YAMNet**, Apache 2.0, the file already used here (SHA-256 `4d8b4a53…`), unchanged. No model is fitted.
- FSD50K's labels were proposed from tags and then checked by people who listened. They use AudioSet's class names, but the clips
  are Freesound's, not YouTube's.

## Data already inspected

- Labels, titles, licences and uploader counts of FSD50K. Counts used below: 507 clips with Dog and Bark but not Growling (180
  uploaders, one with 227 clips), 43 with Dog and Growling but not Bark (26 uploaders), 29 with both, 351 dog clips with neither.
- [#110](https://github.com/lazarevtill/pets2human/pull/110) ran YAMNet on 150 of FSD50K's *evaluation* clips labelled Bark or Growling, and on 300 without an
  animal. It reported how many had any dog-call window: 81% at threshold 0.05 and 67% at 0.5, against 0.5% and 0% of windows in the
  clips without an animal. It did not report which class won. So the detection numbers here are partly known. The naming result is not.

## Groups of clips, from labels alone

| Group | Rule |
| --- | --- |
| Bark | Dog and Bark, not Growling |
| Growl | Dog and Growling, not Bark |
| Other animal | Animal, but neither Dog nor Growling; one random clip from each of 300 random uploaders |
| Cat | Cat, neither Dog nor Growling; one random clip from each uploader |
| Human voice | Human_voice, no Animal; one random clip from each of 300 random uploaders |
| No animal, no voice | neither Animal nor Human_voice; one random clip from each of 300 random uploaders |

The uploader is the unit. In the dog groups at most 10 clips per uploader are used, drawn at random. Draws use seed 20261223 on sorted IDs.

## Measures

- Sound: 16 kHz mono, YAMNet windows of 0.975 s every 0.48 s, a short last window filled with silence. Clip score of a class: its highest window.
- **Bark score:** the highest of Bark, Yip and Bow-wow. **Growl score:** Growling. **Any dog call:** the highest of those, Howl and Whimper (dog).
- **Named "growl"** if the growl score is above the bark score, otherwise "bark". There is no "don't know" in the primary.

## Primary analysis

Within each uploader, the share of clips named correctly. Average over uploaders separately for barks and for growls. **Balanced accuracy =
mean of the two averages.** Interval: 95% percentile bootstrap over uploaders, 10,000 draws, seed 20261223; an uploader with both kinds is drawn as one.

| Outcome | Verdict |
| --- | --- |
| Lower end above 0.75 | Supported within scope |
| Upper end below 0.75 | Contradicted |
| Anything else | Inconclusive |

Fewer than 20 growl uploaders with usable sound: stop, report the count.

**Forecast.** Barks are nearly all named right and growls about two thirds, so balanced accuracy is near 0.8 and the verdict could be
"inconclusive". With 26 growl uploaders the interval will be about ±0.09.

## Secondary and controls, which cannot change the verdict

1. **Simple baseline.** The same naming by one number without a tagger: the spectral centroid of the loudest window. Its area under the curve (one
   value per uploader and kind, the mean over clips) against that of the growl score minus the bark score, with a paired bootstrap.
2. **Finding a call.** Share of uploaders' clips with any dog-call score at or above 0.05, 0.1, 0.2, 0.3 and 0.5, for barks and for growls.
3. **False alarms** at the same thresholds in the other four groups, by clip and per minute of sound.
4. Naming when only clips with a score of at least 0.1 in either are named: share named, and balanced accuracy among those.
5. **Clip length.** Balanced accuracy for clips under 2 s and from 2 s.
6. **Development and evaluation clips** of FSD50K separately, because #110 saw part of the evaluation clips.
7. **Howls and whines.** Among the 351 dog clips with neither label, those whose title names exactly one of howl or whine/whimper (27 and 14 clips, 17 and
   9 uploaders): how often do Howl and Whimper (dog) win among the six dog-call classes? Small and descriptive.
8. Without the uploader with the most clips in each group.

## Limits known in advance

- "Growl" on Freesound includes acted, edited and play growls. Titles are not checked against the sound, and nobody listens again.
- The labels were made by people who could read AudioSet's class descriptions. Agreement with YAMNet is agreement on names, not on meaning.
- Uploaders record for sound effects. Their clips are closer and cleaner than a home microphone would give, so error rates at home will be higher.
- An uploader is not a dog. Two accounts may belong to one person.
- YAMNet's training videos cannot be compared with Freesound clips. A shared recording is possible and would help YAMNet.

## Seed, budget, stop rule

Seed 20261223. About 1,800 clips, under 2 GB, an hour of CPU at two threads. One scoring run on pushed code. Sound is deleted after the check.

## Handoffs and track record

- New track. Related: D01 (finding vocal events), T-76 (cat call names), T-110 (uses this detector)
- Plan commit: the first commit of this branch. Log, source and discovery rows: added with the work

## Amendment 1 (2026-12-23, before any score)

Written and pushed after the sound was fetched and before YAMNet heard any of it. The text above is unchanged. The code is
[`experiments/yamnet_dog_calls.py`](../../experiments/yamnet_dog_calls.py), pushed in `8d5835a` before the download.

### What was fetched

All 1,471 drawn clips match the CRC-32 list of the official archive. None was left out for its licence: every clip of FSD50K 1.0 carries one
of the four listed ones. The clips come from 1,184 uploaders and last 247 minutes. The plan guessed 1,800 clips.

| Group | Clips that fit (uploaders) | Clips used (uploaders) | Minutes | Under 2 s | From the development part |
| --- | --- | --- | --- | --- | --- |
| Bark | 507 (180) | 288 (180) | 47.5 | 62 | 189 |
| Growl | 43 (26) | 43 (26) | 6.2 | 17 | 32 |
| Other animal | 3,376 (1,251) | 300 (300) | 64.8 | 39 | 198 |
| Cat | 422 (247) | 247 (247) | 43.1 | 57 | 133 |
| Human voice | 5,507 (1,393) | 300 (300) | 41.2 | 63 | 148 |
| No animal, no voice | 41,333 (6,135) | 300 (300) | 46.2 | 60 | 207 |
| Howl in the title | 27 (17) | 27 (17) | 4.3 | 2 | 25 |
| Whine or whimper in the title | 11 (7) | 11 (7) | 1.7 | 1 | 10 |

Licences of the clips used: CC0 1.0 710, CC BY 3.0 486, CC BY-NC 3.0 210, CC Sampling+ 1.0 65. Three uploaders have both barks and growls.
Of the 26 growl uploaders, 23 have a single growl clip. A cat clip can also be drawn as "other animal", so the two groups overlap.

### What the plan left open

1. **Draws.** Each group has its own generator, started at the seed. Uploaders are sorted by name and clips by number. The 300 uploaders are drawn first, then
   one clip of each. The licence filter comes before the draw.
2. **Howls and whines.** A title counts if one of its words starts with "howl", or with "whin" or "whimp", and no word starts with the other or with
   "bark", "growl", "yelp" or "yip". This gives the plan's 27 howl clips from 17 uploaders, but 11 whine clips from 7 uploaders, not 14 from 9. How
   the plan reached 14 is not recorded. Winning means a score strictly above all five other classes.
3. **Ties.** YAMNet's scores come in steps of 1/256, so exact ties can occur. By the plan's rule a tie is named "bark", also when both scores are zero.
   The number of ties is reported.
4. **Balanced accuracy in subsets** uses only the uploaders that still have a clip there. Bootstrap draws with no uploader of one kind are left out.
5. **Loudest window:** the largest mean square. **Centroid:** magnitude spectra of 32 ms Hann frames, summed over that window. A lower centroid counts as more
   growl-like, fixed now. Silent clips have no centroid and leave both sides of control 1.
6. **False alarms.** An alarm is an unbroken run of windows at or above the threshold. Alarms per minute = all alarms in the group divided by all
   minutes of sound. The share of windows flagged is added, because #110 counts windows. Intervals resample uploaders.
7. **"Finding a call"** is averaged like the primary: within the uploader first, then over uploaders.
8. **Control 8** leaves out the barks of the uploader with the most bark clips before the cap (227), and the growls of the one with the most growl clips (10).
9. **"Usable sound"** means the file decodes to at least one sample.

**Exploratory, named now:** what the numbers at 0.05, the setting of [#110](https://github.com/lazarevtill/pets2human/pull/110), say about that run. They are the 0.05 rows of
controls 2 and 3. No extra score is computed for it.

## Results (2026-12-23)

**Historical full sample.** The original naming result and all detection controls below include uses under review.
The open questions concern NC and Sampling+ terms for the reported use. The numerical verdict records the original decision only.

Scored once, on commit `8298df8`. All 1,471 clips decoded. Numbers: [aggregate JSON](2026-12-23-yamnet-dog-calls-fsd50k.json).
Brackets are 95% intervals from resampling uploaders.

**Supported within scope.** With each uploader counted once, YAMNet named on average 98% of an uploader's bark clips and 84% of an uploader's growl clips
correctly. Balanced accuracy is **0.911 (0.833 to 0.974)**. The bar was 0.75. The forecast was too low: it expected about 0.8 and said the verdict could be
"inconclusive".

**It depends a little on how the sound is resampled.** The independent check used other ways to reach 16 kHz and got 0.892 to 0.911, always with the same verdict. One growl
clip, the only one of its uploader, is a tie under one resampler and a narrow win under `afconvert`. In the check's own run the lower end was 0.811.

The growl side is thin. It rests on 26 uploaders, 23 of them with one clip, and its own interval is wide: 0.842 (0.688 to 0.962).

| Clips | Number | Uploaders, bark / growl | Balanced accuracy | Barks right | Growls right |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Primary** | 331 | 180 / 26 | 0.911 (0.833 to 0.974) | 0.98 | 0.84 |
| 4. Only clips with a score of at least 0.1 | 294 | 157 / 23 | 0.950 (0.883 to 0.997) | 0.99 | 0.91 |
| 5. Under 2 s | 79 | 35 / 5 | 0.886 (0.653 to 1.000) | 0.97 | 0.80 |
| 5. From 2 s | 252 | 161 / 23 | 0.915 (0.837 to 0.980) | 0.98 | 0.85 |
| 6. Development part | 221 | 100 / 15 | 0.956 (0.877 to 0.998) | 0.98 | 0.93 |
| 6. Evaluation part | 110 | 80 / 11 | 0.851 (0.700 to 0.988) | 0.97 | 0.73 |
| 8. Without the largest uploaders | 311 | 179 / 25 | 0.910 (0.831 to 0.974) | 0.98 | 0.84 |

Two of these rows would not clear the bar alone: clips under 2 s and the evaluation part, which has only 11 growl uploaders. The development part
would.

**Simple baseline (control 1).** The brightness of the loudest window hardly separates growls from barks: area under the curve 0.623 (0.497 to 0.745).
YAMNet's growl score minus its bark score reaches 0.950 (0.867 to 0.996). The difference is 0.327 (0.203 to 0.458), so
brightness alone does not do what YAMNet does.

**It does not call everything "bark".** On average 16% of an uploader's growls were named bark and 2% of an uploader's barks were named growl. Three bark clips had equal scores and were named
"bark" by the tie rule, one of them with both scores at zero. With `afconvert`, no growl clip was tied.

### Finding a call (control 2)

For each uploader and label, we measured the share of clips with at least one window at or above the threshold for any of the six dog-call classes.
We then averaged those shares, giving each uploader equal weight within each label.

| Threshold | Mean share of bark clips flagged | Mean share of growl clips flagged |
| --- | ---: | ---: |
| 0.05 | 86% (81 to 91) | 96% (87 to 100) |
| 0.1 | 85% (80 to 90) | 92% (80 to 100) |
| 0.2 | 83% (78 to 88) | 87% (73 to 98) |
| 0.3 | 82% (77 to 88) | 78% (61 to 92) |
| 0.5 | 74% (67 to 80) | 68% (50 to 84) |

### False alarms (control 3)

One clip per uploader. Share of clips with an alarm:

| Threshold | Other animal (300) | Cat (247) | Human voice (300) | No animal, no voice (300) |
| --- | ---: | ---: | ---: | ---: |
| 0.05 | 17% (12 to 21) | 32% (26 to 38) | 11% (8 to 15) | 5% (2 to 7) |
| 0.1 | 9% (6 to 13) | 18% (13 to 23) | 7% (4 to 10) | 3% (1 to 5) |
| 0.2 | 4% (2 to 7) | 6% (3 to 9) | 4% (2 to 6) | 2% (1 to 4) |
| 0.3 | 3% (1 to 5) | 4% (2 to 6) | 3% (1 to 5) | 2% (0 to 3) |
| 0.5 | 2% (1 to 4) | 2% (0 to 4) | 3% (1 to 5) | 0% (0 to 1) |

Alarms per minute of sound:

| Threshold | Other animal (65 min) | Cat (43 min) | Human voice (41 min) | No animal, no voice (46 min) |
| --- | ---: | ---: | ---: | ---: |
| 0.05 | 1.5 (1.0 to 2.1) | 3.8 (2.9 to 4.6) | 1.5 (0.9 to 2.1) | 0.5 (0.2 to 0.9) |
| 0.1 | 0.9 (0.5 to 1.3) | 2.0 (1.3 to 2.7) | 0.8 (0.4 to 1.3) | 0.4 (0.1 to 0.6) |
| 0.2 | 0.4 (0.2 to 0.8) | 0.6 (0.3 to 1.1) | 0.4 (0.2 to 0.7) | 0.2 (0.1 to 0.3) |
| 0.3 | 0.4 (0.1 to 0.7) | 0.4 (0.1 to 0.7) | 0.3 (0.1 to 0.5) | 0.1 (0.0 to 0.2) |
| 0.5 | 0.1 (0.0 to 0.2) | 0.2 (0.0 to 0.4) | 0.2 (0.1 to 0.4) | 0.0 (0.0 to 0.1) |

Cat clips set off the most alarms at 0.05. At 0.5 at most 3% of clips in any group set one off, but about a quarter of bark clips and a third of growl
clips are missed.

### Howls and whines (control 7, descriptive)

Howl was the top dog-call class in 24 of 27 clips with "howl" in the title (17 uploaders). Whimper (dog) was the top class in 4 of 11 clips with
"whine" or "whimper" in the title (7 uploaders). Nobody checked these titles against the sound.

## Exploratory: what this means for #110

[#110](https://github.com/lazarevtill/pets2human/pull/110) counts a window as a dog call when any of the six classes reaches 0.05. In FSD50K at that setting:

- **Clips flagged.** Averaged equally across uploaders, 86% (81 to 91) of bark clips and 96% (87 to 100) of growl clips triggered at least one flag.
  Recall for individual calls was not measured.
- **False alarms:** 1.5 (0.9 to 2.1) per minute on human voices, 1.5 (1.0 to 2.1) on other animals, 3.8 (2.9 to 4.6) on cats and 0.5 (0.2 to 0.9) on the rest.
- **By window:** 2.0% (1.2 to 2.9) of windows are flagged on voices and 0.8% (0.3 to 1.4) where there is neither animal nor voice. #110 chose its setting on
  clips without an animal, where 0.5% were flagged. Voices alone give more.
- **Size:** in the 35 videos behind its result, #110 flagged 284 of 2,971 windows, 9.6%. If they behaved like the voice clips here, about 2 of those
  9.6 points, one in five, would be false. Home videos may be noisier than these clips, so the true share is not known. This does not say in which
  direction #110's difference would move.

**Added after the score:** FSD50K's development labels can be incomplete, so some "false alarms" there may be dogs nobody labelled. In the evaluation
part, which was labelled exhaustively, the rates at 0.05 are 0.8 (0.4 to 1.3) per minute on voices, 1.1 (0.4 to 2.0) on other animals, 2.8 (1.8 to 3.9) on cats and
0.9 (0.2 to 1.8) on the rest. The first three are lower than in all clips, but the intervals overlap.

## Independent check

**Scope of the comparison.** The frozen question asked about recorders outside the training data.
The available labels identify uploaders. Overlap with the training videos cannot be ruled out.
The 331-clip result measures agreement with bark and growl labels. The threshold analysis counts
clips with at least one flagged window, so it cannot measure recall for individual calls.

A separate Claude agent wrote its own selection, resampling (SciPy), windows and statistics from the plan and Amendment 1. It saved its numbers before it opened this record.

| | Check, blind | This run |
| --- | ---: | ---: |
| Balanced accuracy | 0.892 (0.811 to 0.965) | 0.911 (0.833 to 0.974) |
| Barks right / growls right | 0.981 / 0.804 | 0.981 / 0.842 |
| Area under the curve, tagger / brightness | 0.946 / 0.612 | 0.950 / 0.623 |
| Under 2 s | 0.786 | 0.886 |
| Evaluation part | 0.851 | 0.851 |

The gap comes from the resampler alone: its code gives 0.9114 on this run's saved scores. All clip draws and counts match. All 1,471 clips match the checksums of the official archive.
Leaving out any one growl uploader gives 0.908 to 0.928. Counting only the class Bark against Growling gives 0.944.

**Sensitivity to licence exclusions.** Without the Sampling+ clips the result is 0.908 (0.832 to 0.973). Without Sampling+ and NC clips it is 0.960 (0.901 to 0.994), with
20 growl uploaders, the plan's minimum. The verdict is the same.

### Retrospective CC0 and CC BY comparison

The [independent checker’s reported sensitivity](https://github.com/lazarevtill/pets2human/pull/112#issuecomment-8007521436)
gave **0.960 balanced accuracy (95% interval 0.901 to 0.994)** after excluding BY-NC and Sampling+.
The frozen rule stops below 20 growl uploaders. This subset has exactly 20. The reported lower
bound exceeds 0.75, but the exclusion was retrospective and does not replace the frozen primary.
No subset detection rates or per-call recall follow from this number.

| Original draw after exclusions | CC0 1.0 | CC BY 3.0 | Clips | Uploaders |
| --- | ---: | ---: | ---: | ---: |
| Bark | 119 | 103 | 222 | 142 |
| Growl | 19 | 18 | 37 | 20 |
| Both labels combined | 138 | 121 | 259 | 160 distinct |

Two uploaders contribute to both rows. The maintainer reproduced these counts from the
[FSD50K 1.0 release](https://zenodo.org/records/4060432) by Eduardo Fonseca, Xavier Favory,
Jordi Pons, Frederic Font and Xavier Serra. The labels and metadata are credited under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Freesound creators' item-level
credits remain in the contributor's private list. The count check only groups the release
metadata and sums counts. It uses no recordings or per-clip scores.

To reproduce the counts, replace `FSD_DIR` with the parent directory of `FSD50K.ground_truth`
and `FSD50K.metadata`. The release ZIP MD5 values are `ca27382c195e37d2269c4c866dd73485`
and `b9ea0c829a411c1d42adb9da539ed237`, respectively. Use the harness at `0a42d81` with
NumPy 2.4.6. Rebuild the original draw first, keeping at most ten clips per uploader per
label with seed 20261223. Drop the excluded licences without drawing replacements.

```python
from experiments import yamnet_dog_calls as y

clips = y.load_clips("FSD_DIR")
who = {i: c["who"] for i, c in clips.items()}
kept = {}
for label in ("bark", "growl"):
    pool = [i for i, c in clips.items() if label in y.group_of(c)]
    original = y.draw(pool, who, y.CAP)
    kept[label] = [i for i in original if y.LICENCES[clips[i]["licence"]] in {"CC0 1.0", "CC BY 3.0"}]
    print(label, len(kept[label]), len({who[i] for i in kept[label]}))
print("distinct uploaders", len({who[i] for ids in kept.values() for i in ids}))
```

The comparison uses the original bark versus growl decision, including its bark tie rule.
Average correctness within each uploader and label, then average over uploaders for each
label and take the mean of those two rates. Under the plan, the percentile interval resamples
uploaders together across labels for 10,000 draws. The published aggregate JSON cannot
reconstruct the subset score or interval. The maintainer verified the denominators only.
The contributor's agent then recomputed the subset, see the next paragraph.

**Recomputed on 2026-12-23 from the stored scores.** The contributor's agent used the harness's own `naming` function on
the per-clip scores saved in the original run, joined to each clip's licence by its release ID. No recording was opened or
scored again. The counts equal the table above. Both subset point estimates match the checker's at three decimals.
For CC0 and CC BY, the upper limit was 0.995 in the replay and 0.994 in the check. Excluding only Sampling+
gave 0.828 to 0.974 in the replay and 0.832 to 0.973 in the check. The cause of these differences is unresolved.
The rows that include NC or Sampling+ clips remain historical pending source review.

| Clips kept | Clips | Bark / growl uploaders | Balanced accuracy | Barks named right | Growls named right |
| --- | ---: | ---: | ---: | ---: | ---: |
| CC0 and CC BY | 259 | 142 / 20 | 0.960 (0.901 to 0.995) | 0.975 (0.948 to 0.997) | 0.945 (0.829 to 1.000) |
| All but Sampling+ | 320 | 171 / 25 | 0.908 (0.828 to 0.974) | 0.980 (0.957 to 0.997) | 0.836 (0.679 to 0.962) |
| All (original) | 331 | 180 / 26 | 0.911 (0.833 to 0.974) | 0.981 (0.959 to 0.997) | 0.842 (0.688 to 0.962) |

The CC0 and CC BY filter excluded six growl clips, including three of the five missed growls. Those clip counts
alone cannot explain the size of the change in balanced accuracy, which weights uploaders equally within each label.

The replay below requires the original private `manifest.json` and `scores.json`. The harness does not write
`credits.json`, the separate mapping used here. With the release metadata from the count check above, the same
licence field is available as `clips[i]["licence"]` in place of `credits[i]["license"]`. In that case load only
`manifest` and `seen` from `PRIVATE`. Keep the inputs and clip identifiers private.

```python
import json
import numpy as np
from experiments import yamnet_dog_calls as y

manifest, seen, credits = (json.load(open(f"PRIVATE/{n}.json")) for n in ("manifest", "scores", "credits"))
ids = [(g, i) for g in ("bark", "growl") for i in manifest["groups"][g]
       if i in seen and y.LICENCES[credits[i]["license"]] in {"CC0 1.0", "CC BY 3.0"}]
top = np.array([np.max(seen[i]["scores"], 0) for _, i in ids])
print(y.naming(top, np.array([g for g, _ in ids]), np.array([manifest["clips"][i]["who"] for _, i in ids])))
```

## Limits

- **Easy cases.** Clips labelled with both a bark and a growl (29) were left out by the plan. A sound that changes from one to the other was not tested on purpose.
  44 of the 288 bark clips mention a growl in the title or tags, so some may still hold both.
- **Shared recordings.** Freesound clips are used in YouTube videos, and YAMNet was trained on YouTube sound. Overlap cannot be checked and would help YAMNet.
  This is the strongest rival explanation left.
- **What a growl clip is.** Titles and sound were not checked. Acted, edited and play growls may be among the 43 clips.
- **Whole clips.** The score is the highest window of a clip. It does not say when a call starts, or how many there are.
- **Clean recordings.** People upload sound effects. A home microphone across the room will probably miss more calls and may name them worse.
- **Uploaders, not dogs.** Two pairs of bark clips from different uploaders share sound; counting each pair as one uploader changes nothing. Nothing here is about single dogs, breeds or the reason for a call. "Growl" is the name of a sound, not of a mood.
- **Few growlers.** 26 growl uploaders, 23 with one clip. A handful of clips decides the growl side.

## Deviations

- Before the score: the choices in Amendment 1, among them 11 whine clips instead of the plan's 14.
- After the score: one exploratory table, false alarms in the evaluation part. Adding it left every earlier number unchanged.

## Next discriminating test

The same rule, unchanged, on barks and growls of known dogs recorded with a room microphone, each call labelled by two listeners who do not see
the scores, counted per dog. If the interval falls below 0.75 there, clean clips or shared recordings explain the result here.

## Credits and reproduction

FSD50K: Eduardo Fonseca, Xavier Favory, Jordi Pons, Frederic Font and Xavier Serra, [dataset](https://doi.org/10.5281/zenodo.4060432), CC BY 4.0, and the Freesound uploaders, each under
their own licence. They are not named here, because that would identify the clips. A private list holds creator, title, licence and page of every clip.
The contributors report local noncommercial analysis of CC BY-NC 3.0 and CC Sampling+ 1.0 clips. The scope of that use remains under review.
No clip or adaptation is distributed. YAMNet: Google, Apache 2.0. No endorsement is implied. Changes: sound resampled to
16 kHz and reduced to class scores, then to totals.

```
python -m unittest tests.test_yamnet_dog_calls -v
# Historical full-sample commands. Do not run while rights are unresolved.
python -m experiments.yamnet_dog_calls fetch FSD_DIR PRIVATE_DIR OUT_JSON
python -m experiments.yamnet_dog_calls listen YAMNET_DIR PRIVATE_DIR
python -m experiments.yamnet_dog_calls score PRIVATE_DIR OUT_JSON
```

Python with the packages in [`yamnet_cat_labels_requirements.txt`](../../experiments/yamnet_cat_labels_requirements.txt), and macOS `afconvert`. FSD_DIR holds the unpacked ground truth
(MD5 `ca27382c…`) and metadata (MD5 `b9ea0c82…`) archives.

## Roles in this run

- Plan: Claude Code (Opus 5.6). Data steward and analyst: a second Claude agent (Opus 5.6), which wrote the harness, Amendment 1 and this section.
- Self-check by the analyst: a second script in plain Python, reading the labels again, gives the same primary (0.9114) and the same shares found at 0.05. It uses
  the same saved scores, so it does not check the sound or YAMNet.
- Independent check: a third Claude agent, see the [independent check](#independent-check). The sound was deleted after it.
- Maintainer: @lazarevtill
