# Run: do YAMNet's cat call classes agree with the call types uploaders named on the S11 wild list?

- Status: **proposed; plan frozen.** Nothing has been scored.
- Species and scope: domestic cats. Sound-event labels only. Freesound previews and Wikimedia Commons originals listed in S11's wild list, each labelled from what its uploader wrote.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t76-yamnet-wild-list` from `781ac5b`; Python 3.13.13 in an own venv with [the pinned packages of #78](../../experiments/meow_time_vs_count_requirements.txt) (ai-edge-litert 2.5.0, av 16.0.1, numpy 2.4.6) and macOS `afconvert`; 2026-12-23. Planned command: `python -m experiments.yamnet_wild_list score WILD_CSV CLIP_DIR YAMNET_DIR SCRATCH_DIR OUT_JSON`. The script's `fetch` and `audit` modes were written and run before this commit; its `score` mode is written but has not been run. The script is committed after this plan.

## Question

YAMNet is an open sound tagger trained on AudioSet. It has four cat call classes: **Meow, Purr, Hiss and Caterwaul**.
[PR #76](https://github.com/lazarevtill/pets2human/pull/76) asked whether they agree with the call type people name. On 30 iNaturalist observations from 23 observers it found kappa 0.585 (0.335 to 0.815). In practice that was Meow against Purr: no item named a hiss, and only 2 named a yowl.
[PR #85](https://github.com/lazarevtill/pets2human/pull/85) then found Meow named on 2 of 6 other ethogram calls.

**Here:** on a new set of uploaders, on two other platforms, do YAMNet's four call classes agree with the call type the uploader named, under #76's frozen rule, with uploaders as the group?
This list has 13 hiss clips from 11 uploaders and 18 yowl clips from 13 uploaders, so Hiss and Caterwaul can be tested for the first time.

This gates Q23, a planned call-type test on open recordings. Q23 could use a YAMNet class as an automatic call label only if that class passes here.

All labels are **vocal event labels**: what sound the uploader says the cat made. Situation words in S11's labels (food, brushing, isolation, going out) are used only to say that the clip holds meows. Nothing here is about recipient behaviour or intent, and nothing says what a call means.

## Data and terms (data steward step)

| Input | Source | Exact files | Terms |
| --- | --- | --- | --- |
| Labels | S11: ATHARV-IIT-BOMBAY, [meow-decoder](https://github.com/ATHARV-IIT-BOMBAY/meow-decoder), commit `ca63738bd8dfe36bd1c9ab1ebca8ee4976a0889d` | [`benchmark/wild_labels.csv`](https://raw.githubusercontent.com/ATHARV-IIT-BOMBAY/meow-decoder/ca63738bd8dfe36bd1c9ab1ebca8ee4976a0889d/benchmark/wild_labels.csv), 47,511 bytes, SHA-256 `eb3af882c63cabd1c5f25c91a164d3524523456934906ed9cb86b7817771bc84`: 179 rows from 135 uploader names (columns title, label, clarity, evidence, license, artist, page, url) | MIT |
| Clips | Freesound and Wikimedia Commons uploaders, one row each of the list | 178 of 179 rows, fetched 2026-12-23: 123 Freesound previews (MP3) and 55 Commons originals (27 ogg, 10 webm, 8 wav, 5 mp3, 3 flac, 2 oga); 535,864,727 bytes. Private `manifest.tsv` (row, status, bytes, SHA-256), SHA-256 `fb53fe07a6ac631bcb24b42f9b3ea5ac18b36b09a0f277dc8466e568595868d7`; SHA-256 of the row-sorted (row, SHA-256) list `9f8bb6cfb7b01b70cb4e448c680ed203f658359775e56da1f7231d4e0e730cee`. No byte duplicates | Each clip under its uploader's stated licence: CC0 96, CC BY (any version) 38, CC BY-SA (any version) 27, public domain 9, CC BY-NC 8. The 1 GFDL row is left out and was not fetched |
| Tagger | S65, Google [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) | `yamnet.tflite`, SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`; `yamnet_label_list.txt` (521 classes; Purr 77, Meow 78, Hiss 79, Caterwaul 80, Cat 76, counted from 0) | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged, not redistributed |

- **Licence basis.** The list is MIT. Every clip used carries [CC0](https://creativecommons.org/publicdomain/zero/1.0/), public domain, [CC BY](https://creativecommons.org/licenses/by/4.0/), [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/) or [CC BY-NC](https://creativecommons.org/licenses/by-nc/4.0/), as the list records it. Each allows local, non-commercial analysis with credit. The 8 CC BY-NC clips are used non-commercially. No clip is redistributed or adapted for publication.
- **Precedent.** The [#78 use-log row](../../SOURCES.md#use-log) covers this exact use: local analysis of the Freesound previews and Commons originals of this list, per-creator credit kept privately, only aggregates published. #78 left out the purr, hiss and imitation rows; this run uses them too, under the same terms. No new source ID is needed; S403 to S405 stay unused.
- **Licences are taken from the pinned list**, as in #78. They were not re-checked at the source. CC licences cannot be withdrawn for copies already obtained under them, but a file could have been replaced since S11 listed it. The digests below fix what was scored.
- **Fetch.** On 2026-12-23, with `curl -fsSL --retry 5 --retry-delay 30` and a generic client name, 1 s apart on Freesound and 5 s, later 10 s, apart on Commons. Commons answered HTTP 429 twice; curl waited out its Retry-After. Commons links were fetched without their tracking query. Freesound pages were not fetched (freesound.org's robots file asks Anthropic's crawler to stay away), only the listed preview files. Into the shared cache `S11-wild-clips/`, named by list row number; per-file status, size and SHA-256 in a private `manifest.tsv`. One Freesound file was cut short when a fetch pass was stopped; it was deleted and fetched again.
- **Integrity (steward check, before freezing).** All 55 Commons files match the SHA-1 and size the Commons API reports. All 123 Freesound files match the server's Content-Length.
- **Public output:** counts, kappa, recall, precision and confusion tables, and original code. No audio, title, file name, uploader name, page link or per-clip row. Per-clip credits stay in the private manifest and the pinned list.

## Data already inspected

- The planner's scout read the list's columns and its counts of labels (F 50, purr 30, yowl 18, hiss 13, human 12, out 11, wants_attention 10, meow 9, I 7, heat 6, greet 6, B 5, chirp 2), clarity, licences and uploaders per label.
- Before this commit I also read: the list digest; counts of label by clarity, by platform and by licence; file extensions by platform (Freesound: 123 MP3; Commons: 28 ogg, 10 webm, 8 wav, 5 mp3, 3 flac, 2 oga); uploaders by platform (Freesound 91, Commons 44).
- **S11's own results on these clips.** S11's README (read for the label meanings) reports that its AST AudioSet detectors caught 26 of 30 purrs (9 false alarms in 149 other clips), 5 of 13 hisses (1 in 166) and 10 of 18 "yowling in fights" (16 in 142), on the first 30 s of each clip. S11 changed its hiss threshold after the first Commons hisses failed. S11's `benchmark/wild.py` and `benchmark/sound_types.py` code was read. Its per-clip output, `benchmark/wild_report.json`, was **not** opened and will not be opened before scoring. These are AST outputs, not YAMNet outputs.
- The published aggregates of #76, #85 and #78. #78 ran YAMNet on the meow-series clips of this list (no purr, hiss or imitation rows) and published only pooled counts of detections where Cat, Meow or Caterwaul beat speech. No per-clip or per-class YAMNet output on this list exists.
- The fetch status, sizes and digests of the clips, and a decode-only pass with no YAMNet (`audit` mode, PyAV). All 178 files decode. Median decoded length (longest; total): Meow 11.2 s (527.6 s; 2,746 s), Purr 33.4 s (247.0 s; 1,912 s), Hiss 14.8 s (35.5 s; 178 s), Caterwaul 38.0 s (448.4 s; 1,566 s), imitations 2.5 s, heat 73.5 s, chirp 2.8 s.
- **No audio was heard. No YAMNet score on any of these clips has been computed.**

## Labels (frozen from the label names and S11's README alone)

| S11 label | Meaning from S11's README | Use here |
| --- | --- | --- |
| meow; F, I, B (food, isolation, brushing); out; wants_attention; greet | A meow, with the situation the uploader described | **Meow** |
| purr | Purring | **Purr** |
| hiss | Hissing | **Hiss** |
| yowl | "Yowling in fights" | **Caterwaul** |
| human | People imitating cats | Specificity arm, not primary |
| heat | A cat in heat; S11's code treats heat calls as yowl-like but keeps them apart from "yowl" | Described apart: a situation, not a call type |
| chirp | Chirping; YAMNet has no chirp class | Described apart |

- The clarity column (clear 166, likely 13) is not used for eligibility. A 'clear'-only check is below.
- Known weakness, stated now: a meow-situation clip can also hold purring (S11 reports purr detections on begging clips) or human speech. It still counts as Meow.

## Units, groups and eligibility

- **Item:** one list row, scored as a whole file. All windows of the file are pooled.
- **Group:** the uploader, as platform plus the list's uploader name, trimmed and case-folded (135 names, none merged by case-folding). One uploader may record several cats, and one person may upload under two names.
- **Eligible:** a row with an allowed licence, a fetched file whose SHA-256 matches the private manifest, not a byte copy of an earlier row (list order), and a file that decodes to at least one sample.
- **Primary items:** eligible rows mapped to Meow, Purr, Hiss or Caterwaul. All were fetched and decode: 158 items from 117 uploaders (Meow 97 from 70, Purr 30 from 29, Hiss 13 from 11, Caterwaul 18 from 13). Largest uploader: 12 items.
- **Held-out split:** nothing is trained or tuned, so every item is held out. Each item is scored once.

## Scoring rule (#76's rule, unchanged except the decoder)

- **Decoder (changed from #76, decided now):** PyAV 16.0.1 decodes every file to mono (mean of channels) at 16 kHz, through #78's `decode`, as #78 did on these same files. `afconvert`, #76's decoder, cannot read Ogg or WebM, which hold 39 of the 55 fetched Commons files. No level change. A decoder check is below.
- YAMNet windows: 15,600 samples (0.975 s), hop 7,680 samples (0.48 s). Zeros pad the end so the last part is covered; a clip shorter than one window becomes one window.
- **Qualifying window:** the highest of the four cat call scores exceeds **0.1**.
- **Item prediction:** the class with the highest mean score over qualifying windows. No qualifying window gives **"none"**.
- **Ties:** an exact tie goes to the earlier class in the order Meow, Purr, Hiss, Caterwaul, as in #76's code. Items decided by a tie are counted.
- YAMNet's generic Cat class (76) is not a call type and never decides. Its coverage is reported.
- The code reuses `windows`, `predict`, `kappa`, `bootstrap`, `summary`, `verdict` and `Yamnet` from [`experiments/yamnet_cat_labels.py`](../../experiments/yamnet_cat_labels.py), and `decode`, `wild_name` and the licence pattern from [`experiments/meow_time_vs_count.py`](../../experiments/meow_time_vs_count.py), unchanged.
- **No fitting and no tuning.** YAMNet runs as published.

## Metrics, baseline and uncertainty

- **Primary metric:** unweighted Cohen's kappa between the uploader's call type (4 categories) and YAMNet's prediction (the 4 classes plus "none"), over all primary items. "None" counts as disagreement.
- Also: per-class recall and precision, the confusion matrix, accuracy, macro recall and coverage (share of items with a qualifying window).
- **Baseline:** the majority class (Meow, 97 of 158 = 0.614). Its kappa is 0 by definition; its accuracy and macro recall are reported beside YAMNet's.
- **Uncertainty:** uploader-cluster bootstrap. Uploaders are resampled with replacement, **2,000** times, seed **20261223**, 95% percentile interval. Resamples where a statistic is undefined are dropped and counted. Every statistic on the same set of items uses the same resamples.

## Prediction and falsifier (frozen)

- **Too few:** fewer than 20 primary items or 10 uploaders: inconclusive, described only.
- **Supported within scope:** kappa at least **0.4** and the interval's lower end above **0** (#76's bar).
- **Falsifier:** kappa below 0.4, or an interval that includes 0. If the whole interval is below 0.4: **contradicted**. Otherwise **inconclusive, falsifier met**.
- **Per-class gates for Q23 (frozen per class).** A class is a usable call label on recordings like these only if both hold:
  1. its recall's lower bound is above the majority-class rate, that is the majority baseline's accuracy on the primary items (0.614): YAMNet finds the call more often than the trivial rule is right overall; and
  2. its precision's lower bound is above the class's share of primary items: when YAMNet names the class, the call is more likely than its base rate. This stops a class that fires on everything from passing on recall alone.
  The Hiss and Caterwaul gates are the new Q23 sub-gates. Meow and Purr get the same gates as a replication of #76.
- **Forecast:** kappa about 0.4 (0.3 to 0.5). Purr recall high and Purr passes its gate. Meow recall about 0.6 to 0.7, so Meow likely fails the recall gate. Hiss recall near 0 (in #76 the Hiss score never passed 0.06), so Hiss fails. Caterwaul recall about 0.2 to 0.4, so it fails.

## Rival explanations and checks (named now)

Reported beside the primary. They do not change the verdict. Anything chosen after seeing results is labelled exploratory.

1. **The rule's settings decide it.** Thresholds 0.05 and 0.2; a window vote (most frequent top class among qualifying windows) instead of the mean.
2. **A few uploaders drive it.** One clip per uploader (the first in list order); the largest uploader left out.
3. **YAMNet hears a cat but not the call.** Kappa on items with a qualifying window only; share of items where the generic Cat class passes 0.1, overall and among "none" items.
4. **Unsure labels add noise.** 'Clear' rows only.
5. **Long files dilute the call.** Only the first 30 s of each file, as S11's benchmark read them.
6. **Platform.** Freesound and Commons apart.
7. **Decoder.** #76's `afconvert` route on every primary file it can open; the share of identical item predictions and kappa on that subset with each decoder.
8. **#76's effective scope.** Kappa on the Meow and Purr items only.

## Specificity and side arms (described, no verdict)

- **Imitations (human, 12 clips, 10 uploaders):** how many YAMNet names Meow, any call class, or none; and how many pass 0.1 on the generic Cat class. If Meow is named on more than 6 of 12, the record says that Meow does not tell a cat from a person imitating one.
- **Heat (6) and chirp (2):** prediction counts only.
- S11's AST counts are compared with YAMNet's recall in words only. They used other thresholds, one tuned in part on these clips, and only the first 30 s.

## Budget and stop condition

- One scoring run, under 30 minutes of CPU, 2 threads. If a code error stops the run before it writes scores, the error is fixed, the rerun is reported, and nothing else changes.
- Private scratch (per-item scores keyed by list row) stays outside Git and is deleted at the end. The fetched clips stay in the shared read-only cache for the checker.

## Independence

- New uploaders on two other platforms than #76's iNaturalist set; Hiss and Caterwaul get enough items for the first time. The same person could upload to several platforms; that cannot be checked without names.
- Not independent of S11: the labels are S11's reading of the uploaders' words, and S11 has already published AST detector counts on these clips.
- AudioSet, YAMNet's training data, comes from YouTube, not Freesound or Commons. Copies of the same recordings there were not checked.

## Handoffs and track record

- Track ID: **T-76**, parent [PR #76](https://github.com/lazarevtill/pets2human/pull/76), follow-up to [PR #85](https://github.com/lazarevtill/pets2human/pull/85); gates Q23. Uses the S11 list like [PR #78](https://github.com/lazarevtill/pets2human/pull/78), for another question.
- Track owner, data steward, analyst and first self-checker: Claude Code (Opus 5.5) for @lazarevtill, in sequence. Independent checker: a separate agent, after this PR is ready.
