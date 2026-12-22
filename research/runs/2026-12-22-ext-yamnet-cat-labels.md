# Run: do YAMNet's cat call classes agree with the call types people name?

- Status: **proposed, plan frozen**. Nothing has been scored.
- Species and scope: domestic cats. Sound-event labels only. iNaturalist observations with licensed sounds (primary arm), and published ethogram excerpts labelled by researchers (secondary arm, reported apart).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first checker in sequence. An independent checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branch `ext-yamnet-cat-labels` from `49cad9a`; Python 3.13 with [pinned packages](../../experiments/yamnet_cat_labels_requirements.txt) and macOS `afconvert`; 2026-12-22. Command: `python -m experiments.yamnet_cat_labels INAT_DIR KAPPEL_DIR BEH_WAV YAMNET_DIR SCRATCH_DIR OUT_JSON`

## Question

YAMNet is an open sound tagger trained on AudioSet. It has four cat call classes: **Meow, Purr, Hiss and Caterwaul**.
Do these classes agree with the call type a person names for the same recording?

This gates Q23, a planned call-type test on open recordings. Q23 could use YAMNet to label calls only if the classes pass here.

Labels on both sides are **vocal event labels**: what sound was heard. They are not situations, recipient behaviour or intent. Nothing here says what a call means.

## Data and terms

| Arm | Source | Exact files | Terms |
| --- | --- | --- | --- |
| Primary | iNaturalist observations of *Felis catus* (taxon 118552) with sounds. [Frozen query](https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&created_d2=2026-12-22), fetched 2026-12-22 | 343 observations, 205 observers, 419 sound files (207 m4a, 102 mp3, 102 wav, 8 mpga). Per-file SHA-256 kept privately | Each sound keeps its observer's licence: CC BY-NC 304, CC0 72, CC BY 33, CC BY-NC-SA 7, CC BY-SA 3. Unlicensed and no-derivatives sounds are not in the query. Descriptions are read only for observations that carry a CC licence (321 of 343) |
| Secondary | Kappel, Riedel, Becker, Hicks, Warlich-Zach and Ganslosser, [Vocalisations of the domestic cat, additional files to the ethogram](https://doi.org/10.5281/zenodo.8404046), Zenodo v1, 2023 | 6 of 12 videos, the ones that map: `8_cat_meow.mp4` (MD5 `92c78d0cccc3b9317241114d03b8bd7a`), `9_cat_purr.mp4` (`258fc5af5ae3887c7593058ad7237243`), `5_cat_hiss.mp4` (`03a7e76aa99d81cc7eac43ebede141be`), `11_cat_spit.mp4` (`535ea94bb155c13a04a93ee10d1f502f`), `7_cat_yowl.mp4` (`98a07a12755f9ec9c6f133347e333733`), `3_cat_copulatory.mp4` (`f8e05ae93721175e1e601282b474af83`). Left out: trill, chatter, chirp, growl, yawn, sneeze | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), Zenodo record |
| Secondary | Sedova, Volodin, Erofeeva, Alekseeva, Naidenko and Volodina, [Supplementary material to BEH 3829](https://doi.org/10.6084/m9.figshare.24025593.v1), figshare, 2023, supplement of S41 | `BEH 3829 Audio file.wav`, 327,634 bytes, MD5 `02c72fb8bfb7810677b0b5ee213c506a`: one meow from each of 6 cats | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), figshare item |
| Tagger | S65, Google [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) | `yamnet.tflite`, SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`, and `yamnet_label_list.txt` (521 classes; Purr 77, Meow 78, Hiss 79, Caterwaul 80, counted from 0) | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged, not redistributed |

- Use: local, non-commercial analysis. Audio is decoded to private scratch copies, scored, and deleted. Descriptions are reduced to one call category per observation.
- Public output: counts, scores and original code only. No audio, description text, observation or sound IDs, user names, places or dates.
- iNaturalist API practice: the shared cache made 4 API requests and one download per sound, about 1 per second. This run makes no network requests.
- New source IDs: S120 for the Kappel excerpts, S121 for the iNaturalist set. The BEH 3829 file is noted under S41.

## Data already inspected

- T-18 ([PR #18](https://github.com/lazarevtill/pets2human/pull/18)) counted an earlier iNaturalist query by licence and by English keywords. Its keyword rule was not published and is not reused.
- The planner read the Zenodo and figshare file lists and checksums and the iNaturalist totals.
- Before this commit I read: the JSON field names; per-observation licence counts (CC BY-NC 248, CC0 40, CC BY 25, CC BY-SA 5, CC BY-NC-SA 3, none 22); that 161 of 343 observations have any description text; 205 observers; sounds per observation (1 for 303, up to 16); file extensions; the Zenodo and figshare record metadata; the YAMNet label list.
- **No description text was read, no audio was decoded or heard, and nothing was scored.**

## Labels from descriptions (frozen before any audio is scored)

Each description is lowercased and split into words of letters a to z. A word counts for a category only if it matches one of these patterns in full:

| Category | Words (regular expressions) |
| --- | --- |
| Meow | `me+o+w+(s\|ed\|ing\|ings)?`, `mia+o+u?w?(s\|ed\|ing)?`, `miau+s?`, `mew(s\|ed\|ing\|l\|ls\|led\|ling)?` |
| Purr | `pu+r{2,}(s\|ed\|ing)?` |
| Hiss | `hi+s{2,}(es\|ed\|ing)?`, `spit(s\|ting)?` |
| Caterwaul | `yowl(s\|ed\|ing)?`, `caterwaul(s\|ed\|ing)?`, `howl(s\|ed\|ing)?`, `wail(s\|ed\|ing)?` |
| Other call (not mapped) | `growl(s\|ed\|ing)?`, `snarl(s\|ed\|ing)?`, `trill(s\|ed\|ing)?`, `chirp(s\|ed\|ing\|y)?`, `chirrup(s\|ed\|ing)?`, `chatter(s\|ed\|ing)?` |

- An observation is labelled only if its description names **exactly one category** and that category is one of the four mapped ones. Two mapped types, or any unmapped call word, make it ineligible.
- Situation words such as "in heat", "fight" or "hungry" are not call words and are ignored.
- Negation ("not purring") is not handled. This is a stated limit.

## Eligibility

- **iNaturalist item = one observation.** It needs a CC observation licence, an eligible description label, and at least one sound that decodes.
- If two observations share a sound file with the same SHA-256, only the one with the lower observation number is kept.
- **Expert items = 7 files.** Ethogram labels map as fixed in the plan: meow to Meow, purr to Purr, hiss and spit to Hiss, yowl and copulatory to Caterwaul. BEH 3829 is one file labelled Meow.

## Scoring rule

- Decode each file with macOS `afconvert` to 16 kHz mono 16-bit WAV. Scale to −1..1. No level change. If `afconvert` cannot decode a file, it is listed and dropped. If more than 10% of eligible items fail, the failing files are decoded with PyAV in a pinned private environment before any scoring, and this is reported.
- YAMNet windows: 15,600 samples (0.975 s), hop 7,680 samples (0.48 s). Zeros pad the end so the last part is covered; a clip shorter than one window becomes one window.
- All windows from all sounds of an item are pooled.
- **Qualifying window:** the highest of the four cat call scores exceeds 0.1.
- **Item prediction:** the class with the highest mean score over qualifying windows. If no window qualifies, the prediction is **"none"**.
- YAMNet's generic "Cat" class (76) is not a call type and is not used for prediction. Its coverage is reported.

## Metrics, baseline and uncertainty

- **Primary metric:** unweighted Cohen's kappa between the human label (4 categories) and YAMNet's prediction (the 4 classes plus "none"), over all eligible iNaturalist items. "None" counts as disagreement.
- Also: per-class recall, the confusion matrix, accuracy and coverage (share of items with any qualifying window).
- **Baseline:** the majority class. It always predicts the most common human label. Its kappa is 0 by definition; its accuracy and macro recall are reported beside YAMNet's.
- **Uncertainty:** observer bootstrap. Observers are resampled with replacement, 2,000 times, seed **20261222**, 95% percentile interval. Resamples where kappa is undefined are dropped and counted.
- **No fitting and no tuning.** YAMNet is used as published. The threshold 0.1 and the rules above are fixed now. Every eligible item is held out; the observer is the group. All items are scored once.

## Prediction and falsifier

- **Forecast:** kappa about 0.3. Meow and Purr recall fair; Hiss and Caterwaul poor or too rare.
- **Too few:** with fewer than 20 eligible observations or fewer than 10 observers, the result is inconclusive and only described.
- **Falsifier:** kappa below 0.4, or a 95% interval that includes 0. Then the four classes are **not usable vocal event labels** for this kind of recording, and Q23 stays blocked.
  - If the whole interval is below 0.4: contradicted.
  - If the point is below 0.4 but the interval reaches 0.4, or the interval includes 0: inconclusive, falsifier met.
- **Supported:** kappa at least 0.4 and the interval's lower end above 0. Even then, the support covers only the mapped types and recordings like these.
- Per-class recall is shown only for classes with at least 5 items; smaller classes are given as counts.

## Rival explanations and checks (named now)

1. **The words are poor labels, not YAMNet.** Expert arm: if YAMNet names the expert excerpts correctly but fails on iNaturalist, the rival gains. If it also fails on an expert excerpt of a type, the rival loses for that type. Seven items allow no statistics; the arm is descriptive.
2. **Agreement comes only from the majority class.** Kappa corrects for chance; per-class recall and macro recall are compared with the majority baseline.
3. **One observer drives the result.** Robustness: one observation per observer (the lowest observation number), and leaving out the observer with the most items.
4. **The 0.1 threshold or the mean rule decides it.** Robustness: thresholds 0.05 and 0.2; and a window vote (most frequent top class among qualifying windows) instead of the mean.
5. **YAMNet hears a cat but not the call type.** Report kappa on items with any qualifying window, and the share of items where the generic Cat class exceeds 0.1.

Robustness checks are reported beside the primary result. They do not change the verdict. Anything chosen after seeing results is labelled exploratory.

## Budget and stop condition

- One scoring run, under 30 minutes of CPU, 2 threads. If a code error stops the run before it writes scores, the error is fixed, the rerun is reported, and nothing else changes.
- Private scratch (decoded WAVs, per-item scores with IDs) stays outside Git and is deleted at the end.

## Amendment 1, before scoring (2026-12-22)

A decode-only pass over all 419 iNaturalist files, with no YAMNet, found 6 `.mp3` files that `afconvert` could not open.
They hold AAC streams (ADTS), not MP3. `afconvert` picks its parser from the file extension.
The script now gives such files to `afconvert` through a link ending in `.aac`. All 419 files then decode.
This is still `afconvert`; PyAV is not needed. No audio had been scored when this was decided.

## Results

Not yet run.

## Handoffs and track record

- Track ID: `[NEW]` until GitHub assigns a PR number. Parent: Q20 of the open-data batch; gates Q23. Related: T-18 ([PR #18](https://github.com/lazarevtill/pets2human/pull/18)) for the source counts, [PR #21](https://github.com/lazarevtill/pets2human/pull/21) for the YAMNet runtime. [PR #68](https://github.com/lazarevtill/pets2human/pull/68) checks YAMNet on dog clips, not cat call types.
- Track owner, data steward, analyst and first checker: Claude Code (Opus 5.5) for @lazarevtill, in sequence. Independent checker: a separate agent after the PR is ready.
- Independence: no S01, S02 or S03 data. The repository has used YAMNet only for human speech in S02.
