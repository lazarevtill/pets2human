# Run: do YAMNet's cat call classes agree with the call types people name?

- Status: **supported within scope, for Meow against Purr only; weak.** Kappa 0.585 (95% interval 0.335 to 0.815) on 30 observations from 23 observers. The plan's bar was met, but the interval reaches below 0.4. Whether Meow and Purr also fire on other calls was not tested. Hiss had no labelled items and never scored above 0.1; Caterwaul was named twice and missed both times. Independently checked at `bb910cf`; see [Changes after independent check](#changes-after-independent-check-2026-12-22).
- Species and scope: domestic cats. Sound-event labels only. iNaturalist observations with licensed sounds (primary arm), and published ethogram excerpts labelled by researchers (secondary arm, reported apart).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first checker in sequence. A separate checker agent reviewed the PR afterwards.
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

## Results (scored once, 2026-12-22)

The script ran once on the plan's rules, at commit `2ad2ae5`, in 24 s. Aggregate output: [JSON](2026-12-22-ext-yamnet-cat-labels.json).

### Who was eligible

| Step | Observations |
| --- | --- |
| In the frozen query | 343 |
| No CC licence on the observation | 22 |
| Sound shared with an earlier observation | 0 |
| No description | 178 |
| Description names no call word | 112 |
| Names two types or an unmapped one | 1 |
| **Eligible and scored** | **30, from 23 observers** |

Every sound of the 30 items decoded (all 419 did in the decode-only pass). Hiss was named by no eligible observation.

### Primary result

**Kappa 0.585, 95% observer-bootstrap interval 0.335 to 0.815.** No resample was undefined.

| Named by the observer | Items | YAMNet: Meow | Purr | Hiss | Caterwaul | none | Recall |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Meow | 11 | **7** | 1 | 0 | 0 | 3 | 0.64 |
| Purr | 17 | 0 | **16** | 0 | 0 | 1 | 0.94 |
| Hiss | 0 | | | | | | |
| Caterwaul | 2 | 1 | 1 | 0 | **0** | 0 | 0 of 2 |

- Accuracy 0.767 (0.565 to 0.917). The majority baseline (always Purr) scores 0.567, with kappa 0.
- Macro recall over the three named types 0.53; the baseline's is 0.33.
- Coverage: 26 of 30 items had a qualifying window. The four without one were 3 Meow and 1 Purr.
- YAMNet's generic Cat class passed 0.1 on the same 26 items, and on none of the 4 without a call class.
- Precision, from the table: 7 of 8 Meow predictions and 16 of 18 Purr predictions were named that way.

**Verdict under the frozen rule: supported within scope** (kappa at least 0.4, interval above 0).
In practice this is a test of **Meow against Purr**. They make up 28 of the 30 items.
The forecast (kappa about 0.3) was too low. Purr did better than forecast; Hiss and Caterwaul did as badly as forecast.

### Expert excerpts (secondary, descriptive)

| File | Label | Prediction | Qualifying windows | Mean of the label class there |
| --- | --- | --- | --- | --- |
| Kappel meow | Meow | **Meow** | 3 of 7 | 0.56 |
| Kappel purr | Purr | **Purr** | 7 of 31 | 0.21 |
| BEH 3829, 6 meows | Meow | **Meow** | 13 of 14 | 0.67 |
| Kappel hiss | Hiss | none | 0 of 6 | (Hiss at most 0.004) |
| Kappel spit | Hiss | none | 0 of 6 | (Hiss at most 0.004) |
| Kappel yowl | Caterwaul | Purr, by a tie | 1 of 8 | 0.148, equal to Purr |
| Kappel copulatory cry | Caterwaul | Meow | 15 of 39 | 0.27, Meow 0.34 |

Three of seven are right: both meows and the purr. **Both hiss excerpts get no call class at all. Neither Caterwaul excerpt is named Caterwaul.**
At window level Caterwaul does fire. It is the top call class in 5 of the 15 qualifying windows of the copulatory cry, with a highest score of 0.74, but loses to Meow on the mean.
It also scores on meows: its mean is 0.24 over the 13 qualifying windows of the BEH 3829 meows.
So Caterwaul did not win any item here and did not separate cries from meows. This rests on 4 items.
The yowl prediction is an exact tie. YAMNet's scores come in steps of 1/256, and the rule takes the earlier class in its order. This tie rule was not written in the plan.
No iNaturalist item was decided by a tie.

### Checks named in the plan

| Check | Items | Kappa (95% interval) | Meow recall | Purr recall |
| --- | --- | --- | --- | --- |
| Primary | 30 | 0.585 (0.335 to 0.815) | 7/11 | 16/17 |
| Threshold 0.05 | 30 | 0.632 (0.380 to 0.854) | 7/11 | 17/17 |
| Threshold 0.2 | 30 | 0.551 (0.348 to 0.761) | 6/11 | 16/17 |
| Window vote instead of mean | 30 | 0.585 (0.335 to 0.815) | 7/11 | 16/17 |
| One observation per observer | 23 | 0.508 (0.275 to 0.761) | 6/10 | 10/11 |
| Largest observer (5 items) left out | 25 | 0.531 (0.276 to 0.772) | 6/10 | 12/13 |
| Items with a qualifying window only | 26 | 0.759 (0.461 to 1.000) | 7/8 | 16/16 |

- **Rival 1, poor word labels:** partly. On expert labels YAMNet also gets Meow and Purr right and Hiss and Caterwaul wrong. So the Hiss and Caterwaul failure is not only a labelling problem.
- **Rival 2, majority class:** no. YAMNet beats the always-Purr baseline on accuracy and macro recall, and kappa corrects for chance.
- **Rival 3, one observer:** no. With one item per observer, or without the largest observer, kappa stays above 0.5. Those intervals reach down to about 0.28.
- **Rival 4, threshold or rule:** no. Kappa stays between 0.55 and 0.63.
- **Rival 5, a cat is heard but not the call:** small. Of 7 misses, 4 had no window where any cat class, including the generic Cat, passed 0.1. On items with a qualifying window, kappa is 0.76.

### Exploratory (chosen after seeing the results)

- **What YAMNet hears instead.** Over all 521 classes, the expert hiss excerpt is heard mostly as Speech, Breathing and Snoring. The spit excerpt is heard as Silence, Cap gun and Gunshot. The yowl excerpt is heard as Speech, Animal and Wild animals. The hiss and yowl videos may contain human speech.
- **Hiss never fires.** In all 1,448 iNaturalist windows the Hiss score stays at or below 0.059. Purr passes 0.1 in 437 windows, Meow in 55, Caterwaul in 39.
- **Per-class recall intervals** (observer bootstrap): Meow 0.33 to 0.91, Purr 0.78 to 1.00.
- **Label audit by reading.** I read the 30 eligible descriptions privately. In two, the named call may not be in the recording. One asks whether the sound was a yowl. In the other, the cats went quiet once recording started. Both counted as disagreements. Without them, kappa is 0.663 on 28 items (no interval computed). Two other Meow misses say the call is faint or was recorded by chance.

### First check (self-check, not independent)

A second route on the same saved scores: scikit-learn's kappa gives 0.585. A separately written observer bootstrap (4,000 resamples, another seed) gives 0.326 to 0.820. I wrote both routes, so this checks arithmetic only.

## Changes after independent check (2026-12-22)

A separate checker agent reviewed head `bb910cf` ([comment](https://github.com/lazarevtill/pets2human/pull/76#issuecomment-7938604547)). It reran both commands to identical JSON.
Its own second route, which does not import this code, found the same funnel (30 items, 23 observers), 1,448 windows, kappa 0.585 and the same confusion table. Its bootstrap (seed 7, 5,000 resamples) gave 0.318 to 0.812.
It found no tuning, no use of reserved groups and no rights problem. It asked for wording fixes only. Nothing in the plan, code, scores or verdict changed.

1. **SOURCES.md use-log row.** It said only the sounds of the 30 eligible observations were decoded. Amendment 1 decoded all 419 once, without scoring. The row now says so. The checker confirmed that 6 files fail as `.mp3`, all 6 are ADTS AAC, and all decode through the `.aac` link. All 419 carry CC0, CC BY, CC BY-SA, CC BY-NC or CC BY-NC-SA, so the use is covered.
2. **Overclaim about Q23.** The record said "Meow and Purr can serve as coarse, automatic sound labels", and the PR body said "Q23 may use Meow and Purr as coarse sound labels". Eligibility dropped every description that named another call, so specificity was never tested. Both now say to check specificity first, as the LOG row and the next test already did. The Status line and Evidence strength say the same.
3. **Caterwaul wording.** "Cannot" is replaced by "did not win any item and did not separate cries from meows". The window-level numbers are added under the expert table. They were already in the JSON (`qualifying_top_class_matches`, `mean_scores_qualifying`, `exploratory.expert_all_classes.max_caterwaul`); no new computation.
4. **Check status.** LOG.md, DISCOVERY_REVIEWS.md, this record and the PR body now say the result was independently checked.

Rerun for this revision: both commands from a clean scratch gave JSON byte-identical to the committed file; the scratch was deleted again. The full test suite passed again (154 tests, shared venv); after the text edits, `tests.test_licensing` and `tests.test_yamnet_cat_labels` passed again (13 tests).

## Evidence strength

**Weak.** One frozen test met its bar on 30 observations from 23 observers. The interval is wide and its lower end is below 0.4.
It covers Meow against Purr only, and not whether either class fires on other calls. The labels are observers' words, not blind listening labels.
Independently checked: a separate agent reran it to identical JSON, and its own second route gave the same 30 items and kappa (interval 0.318 to 0.812 at another seed).

## Limits

- Hiss was never named in an eligible description, and Caterwaul only twice. Their failure rests on 2 iNaturalist items and 4 expert excerpts.
- The rule reads English words only. Two eligible descriptions are partly in Spanish or Italian and passed on their English words. Negation is not handled.
- An item is a whole observation. It can hold several calls and other sounds.
- iNaturalist users mostly record their own cats close up at home. Long purr recordings may be easier than field recordings with other sounds.
- The expert excerpts are short videos. Some may contain human voices.
- YAMNet's training data (AudioSet) may hold similar recordings. Overlap was not checked.
- Nothing here says what any call means. A Meow label is a sound class, not a message.

## What follows for Q23

- **Meow and Purr** are not yet cleared as labels. They told the two calls apart here, but eligibility dropped every description that named another call. So this test never asked whether they fire on trills, chirps, growls or other calls. Meow was also the prediction for one item named Caterwaul and for the expert copulatory cry. Check their specificity first (next test). If they pass, state this kappa and interval with them and expect misses on quiet calls.
- **Hiss and Caterwaul** are not usable on this evidence. Hiss never fired. Caterwaul did not win any item and did not separate cries from meows. Q23 stays blocked for them, or needs labels from people.

## One next discriminating test

**Are YAMNet's Meow and Purr specific to those calls?** Score the six ethogram excerpts that map to no YAMNet class (trill, chatter, chirp, growl, yawn, sneeze), same record and licence, with this frozen rule.
Freeze the bar first: if YAMNet names Meow or Purr on more than one of the six, the two classes are not specific enough to label calls for Q23.

## Reproduction

```sh
uv venv --python 3.13 venv && uv pip install --python venv/bin/python -r experiments/yamnet_cat_labels_requirements.txt
venv/bin/python -m experiments.yamnet_cat_labels INAT_DIR KAPPEL_DIR BEH_WAV YAMNET_DIR SCRATCH_DIR research/runs/2026-12-22-ext-yamnet-cat-labels.json
venv/bin/python -m experiments.yamnet_cat_labels explore KAPPEL_DIR BEH_WAV YAMNET_DIR SCRATCH_DIR research/runs/2026-12-22-ext-yamnet-cat-labels.json
python -m unittest tests.test_yamnet_cat_labels
```

- Needs macOS (`afconvert`). The script checks the MD5 of each expert file, the SHA-256 of `yamnet.tflite`, and the SHA-256 of each iNaturalist sound against the manifest.
- INAT_DIR holds the frozen query's API pages as `observations/page_*.json`, each sound as `sounds/<sound id>.<ext>`, and `sounds_manifest.tsv` with `sound_id` and `sha256` columns.
  The pages used here have SHA-256 `7e98b724901b6d87278e111136aea1e256dd89fed1060482d42903eb3eec7a69` and `da9cbe4ca02f7949f2c00a50973ee1b1023e336f8ee74efd4520fe5f1af22472`.
  They hold user names and places, so they stay private. iNaturalist records can change, so a new fetch may not give the same 30 items.
- The private scratch (per-item scores with IDs) was deleted after the record was written.

## Handoffs and track record

- Track ID: **T-76**, [PR #76](https://github.com/lazarevtill/pets2human/pull/76); plan commit `f022aa5`, scoring code and Amendment 1 at `2ad2ae5`. Opened as `[NEW]`. Parent: Q20 of the open-data batch; gates Q23. Related: T-18 ([PR #18](https://github.com/lazarevtill/pets2human/pull/18)) for the source counts, [PR #21](https://github.com/lazarevtill/pets2human/pull/21) for the YAMNet runtime. [PR #68](https://github.com/lazarevtill/pets2human/pull/68) checks YAMNet on dog clips, not cat call types.
- Track owner, data steward, analyst and first checker: Claude Code (Opus 5.5) for @lazarevtill, in sequence. The steward step checked terms, digests and the eligibility funnel; the analyst step wrote and ran the script; the first check was the second-route recount above. Independent checker: a separate agent at `bb910cf`, decision "fix needed, minor", all wording; fixed as listed above. Unresolved: no blind listening labels exist for these recordings.
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md) use-log row and ledger rows S120, S121 and S41, [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none; this checks a tool, not cats.
- Independence: no S01, S02 or S03 data. The repository has used YAMNet only for human speech in S02.
