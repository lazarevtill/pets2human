# Run: does an off-the-shelf sound tagger find and name dog barks and growls on recorders it was not trained on?

- Status: proposed. Plan frozen by this commit; no clip has been scored for this question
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
