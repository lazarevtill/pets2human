# Run: do YAMNet's Meow and Purr classes fire on other cat calls?

- Status: **falsifier met on the primary alone; weak. Meow and Purr are not shown specific to meows and purrs.** Meow was named on 2 of 6 unmapped ethogram excerpts (bar: more than 1). One of the two names comes from an exact tie, and at threshold 0.2 the count is 0 of 6. **The secondary S79 arm is blocked**: there is no documented basis for using its audio. Its results are withdrawn. Plan frozen in `fe88c68`, code in `52439d1`, scored once; S79 arm removed in `6ee7b76` after the [independent check](https://github.com/lazarevtill/pets2human/pull/85#issuecomment-7977447329). [Results](#results-scored-once-2026-12-23) · [Changes after independent check](#changes-after-independent-check-2026-12-23)
- The [original results with the S79 arm](https://github.com/lazarevtill/pets2human/blob/015f3faa4cce9b84852090fa639cbd742ceca87371a12eadf92732452878c12c/research/runs/2026-12-23-t76-yamnet-cat-specificity.md#results-scored-once-2026-12-23) remain in history. Their S79 numbers are withdrawn and must not be cited unless the owner records a basis for that audio.
- Species and scope: domestic cats. Sound-event labels from an open tagger only. Two sets of short expert-labelled excerpts: six ethogram videos (S120) and twelve published playback stimuli (S79 supplement 12).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t76-yamnet-cat-specificity` from `9c9343b`; Python 3.13.13 in an own venv with [the T-76 pins](../../experiments/yamnet_cat_labels_requirements.txt) (ai-edge-litert 2.5.0, numpy 2.4.6) and macOS `afconvert`; 2026-12-23. Command: `python -m experiments.yamnet_cat_specificity KAPPEL_MAPPED_DIR KAPPEL_UNMAPPED_DIR S79_ZIP YAMNET_DIR SCRATCH_DIR OUT_JSON` (S79_ZIP is `-` since the S79 arm was blocked) ([script](../../experiments/yamnet_cat_specificity.py), written after the plan commit).

## Question

[PR #76](https://github.com/lazarevtill/pets2human/pull/76) found that YAMNet's Meow and Purr classes agree with the call word people wrote for meows and purrs (kappa 0.585, 0.335 to 0.815).
Its eligibility rule dropped every recording that named another call. So it never asked whether Meow or Purr also fire on other calls.

**Primary (frozen by #76 before this run):** under #76's frozen scoring rule, does YAMNet name Meow or Purr on more than one of the six Kappel ethogram excerpts that map to no YAMNet class (trill, chatter, chirp, growl, yawn, sneeze)?

**Secondary (frozen here):** does it name Meow or Purr on the 9 non-purr stimuli of S79 (3 hiss, 3 yowl, 3 trill)? And does it name Purr on S79's 3 purrs?

This gates Q23, a planned call-type test on open recordings. Q23 could use Meow and Purr as automatic sound labels only if they are specific enough.

All labels here are **vocal event labels**: what sound the experts say was made. They are not situations, recipient behaviour or intent. Nothing here says what a call means.

## Data and terms (data steward step)

| Set | Source | Exact files | Terms |
| --- | --- | --- | --- |
| Primary | S120: Kappel, Riedel, Becker, Hicks, Warlich-Zach and Ganslosser, [Vocalisations of the domestic cat, additional files to the ethogram](https://doi.org/10.5281/zenodo.8404046), Zenodo v1, 2023. The record says the videos show "cats from our observations" | The six videos #76 left out. `1_cat_chatter.mp4` 6,909,210 bytes, MD5 `54825ce08df4bb738a5b69612091832c`, SHA-256 `9296f227605896e57030a10f7c7d4ee9867a4778f10c40ff83e5a41c937ddc8f`; `2_cat_chirp.mp4` 3,455,371, `9c791a4cb799c648c747b0997639573a`, `7ffd3dc54e12551a45617dc72a0b40afb9734b7338ca354a75de485eb2b03f80`; `4_cat_growl.mp4` 731,768, `284bc8a0ccbeb048c6dbe361dfa93e8d`, `f165aaff49de4c9882a295ba547836a356c40886abb59702a4fdb2eefdc0b9da`; `6_cat_yawn.mp4` 1,753,631, `0e455d545cdf7656af47c1a408474602`, `72482feca733232cc40956175712a626aa0f6836acf0708df69ca608ee84bfeb`; `10_cat_sneeze.mp4` 2,634,960, `ed034f70ca5e9e16bca5bd265ad6e44c`, `630f81a4ecd26283407e83649242f016c6fc1bd39a5db03f59265e2b69adcde2`; `12_cat_trill.mp4` 4,115,396, `ec2bb86ea427092ffa6eab92d681035c`, `4b9b0c7b626a543c42d8f280f00b250c5ca7c9f315e9b8969029e991fd8ae8af` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), Zenodo records API, checked 2026-12-23 (`license: cc-by-4.0`); the same basis #76 used for the other six |
| Control C0 | S120, the six videos #76 scored | MD5s as in the [#76 record](2026-12-22-ext-yamnet-cat-labels.md) and the T-76 script | as above |
| Secondary | S79: Spoelstra, Vonk, van Berlo, Kok and Kret, [PeerJ 10.7717/peerj.21292](https://doi.org/10.7717/peerj.21292), Supplemental Information 12, "All auditory stimuli used in the present study" | `peerj-14-21292-s012.zip`, 286,491 bytes, SHA-256 `ddec4debb1a91da6140b705484ec452c6cf4f4c9303a0e5e5b680be9f6bb7044`: 12 MP3 files named `Hiss1` to `Yowl3`; SHA-256 of their sorted hex digests, concatenated: `914f2ed880bdb0fc5fe7753d22722caf74aa887824fcbec265b96b9e4cc3a41d` (same check as [#84](https://github.com/lazarevtill/pets2human/pull/84)) | Article and supplements [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (PMC licence statement; PMC open-data `license_code` "CC BY"), as recorded for #84 |
| Tagger | S65, Google [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) | `yamnet.tflite`, SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`; `yamnet_label_list.txt` (521 classes) | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged, not redistributed |

- **Use:** local, non-commercial analysis. Audio is decoded to private scratch copies, scored and deleted. Nothing is played to any animal or person.
- **Public output:** counts, class names and scores per excerpt or stimulus, and original code. No audio, spectrogram or video frame.
- **Known gap for S79, repeated from #84:** the article says its stimuli came from freely available internet material, YouTube videos, or recordings by caregivers. It documents no permission from the makers of those videos. As data steward I judge the CC BY 4.0 licence a clear enough basis for this narrow use: measure only, never play, never publish audio. A wider use would need its own decision.
- **No new source ID.** S120, S79 and S65 exist. This PR adds a use-log row.
- **Cache:** the six new videos were fetched on 2026-12-23 with `curl -fL` from `https://zenodo.org/records/8404046/files/<name>`. Each MD5 matched the Zenodo API. SHA-256 and size are in the shared cache manifest and above.

## Data already inspected

- #76 scored the other six Kappel videos and published every outcome (see C0 below).
- #84 measured the length and level of the 12 S79 stimuli. Its public JSON gives mean active length per type: hiss 0.87 s, purr 3.1 s, trill 0.42 s, yowl 0.9 s. Nobody has run YAMNet on these stimuli.
- Before this commit I read: the Zenodo record metadata (licence, creators, description, file list, sizes, MD5s); the names and sizes of the 12 members of the S79 zip; the SHA-256 of each downloaded or zipped file.
- **No audio from the six new videos or the S79 stimuli was decoded, heard or scored.** No YAMNet output on them exists.

## Scoring rule (unchanged from #76)

- Decode each file with macOS `afconvert` to 16 kHz mono 16-bit WAV, scaled to −1..1, no level change. The S79 MP3s are read from the zip into private scratch first.
- YAMNet windows: 15,600 samples (0.975 s), hop 7,680 (0.48 s). Zeros pad the end; a clip shorter than one window becomes one window.
- **Qualifying window:** the highest of Meow, Purr, Hiss and Caterwaul exceeds **0.1**.
- **Named class:** the class with the highest mean score over qualifying windows. No qualifying window gives **"none"**.
- **Ties:** as in #76's code, an exact tie goes to the earlier class in the order Meow, Purr, Hiss, Caterwaul. Any item decided by a tie is flagged. I also report the count if every such tie went to the other class.
- The code reuses `predict`, `decode`, `Yamnet` and `expert_row` from [`experiments/yamnet_cat_labels.py`](../../experiments/yamnet_cat_labels.py) unchanged.
- **No fitting and no tuning.** YAMNet runs as published. Every item is scored once. No seed is needed: the run is deterministic.

## Units, groups and eligibility

- **Item:** one excerpt or stimulus, scored as a whole.
- **Primary items:** the 6 unmapped Kappel videos. All are eligible.
- **Secondary items:** the 12 S79 stimuli. Type from the file name (hiss, purr, trill, yowl). Non-target: 3 hiss, 3 yowl, 3 trill. Target: 3 purr.
- **Groups:** two independent sources. The Kappel videos show the authors' observed cats. The S79 stimuli come from other recordings; whether two stimuli of one type share a cat is unknown.
- **Held-out split:** none is needed. Nothing is trained, so every item is held out. Each item is scored once.
- If a file fails to decode it is listed. For the bars it counts as named Meow or Purr (worst case), and the count without it is given beside the result.

## Prediction and falsifier

- **Forecast:** Meow fires on at least one tonal call (trill or chirp). So 1 or 2 of 6, near the bar.
- **Primary falsifier (frozen by #76):** Meow or Purr named on **more than 1 of the 6** unmapped Kappel excerpts. Then the two classes are **not specific enough to label calls for Q23**.
  - 0 or 1 of 6: **specificity not contradicted** (weak, descriptive). Six items allow no statistics.
  - If YAMNet's generic Cat class exceeds 0.1 on fewer than 3 of the 6, a pass is also called **uninformative**: YAMNet mostly heard no cat, so it could not mislabel one.
- **Secondary bar (frozen here):** Meow or Purr named on **more than 2 of the 9** S79 non-purr stimuli counts against specificity. 0 to 2 of 9 does not contradict it.
- **Q23 gate:** Meow and Purr are weakly cleared for these call types only if both bars pass. If either fails, automatic Meow and Purr labels on open recordings that may hold other calls stay blocked.
- **Sensitivity (descriptive):** how many of S79's 3 purrs are named Purr. Fewer than 2 of 3 is reported as poor sensitivity on short stimuli. It does not change the specificity verdict.
- **Pooled rate:** Meow-or-Purr naming over all 15 non-target items (6 + 9), with an exact Clopper-Pearson 95% interval. Descriptive.

## Controls and robustness (named now)

- **C0, pipeline replay (control).** Score the six mapped Kappel videos in the same run. They must reproduce #76's published named classes and qualifying windows: meow Meow 3 of 7, purr Purr 7 of 31, hiss none 0 of 6, spit none 0 of 6, yowl Purr (tie) 1 of 8, copulatory cry Meow 15 of 39. If any differs, the run is reported as a pipeline failure and the primary is not interpreted.
- **R1, threshold.** Repeat with thresholds 0.05 and 0.2.
- **R2, rule.** Window vote (most frequent top class among qualifying windows) instead of the mean.
- **R3, does YAMNet hear a cat at all?** Share of items where the generic Cat class exceeds 0.1, and the named class among those.
- **R4, what else it hears.** The 3 classes with the highest mean score per item, from all 521 classes except Cat, Purr, Meow, Hiss and Caterwaul. This flags human speech, music or noise in the excerpts.
- **R5, how concentrated a false name is.** For each item named Meow or Purr: the number and share of qualifying windows whose top class is that class. A name that rests on one or two windows could come from a short meow or purr inside the excerpt. This is described, not used to change the count.

Robustness checks are reported beside the primary result and do not change the verdict. Anything chosen after seeing results is labelled exploratory.

## Rival explanations

1. **The excerpt also holds a meow or purr.** Ethogram videos of real cats may hold more than the labelled call. Then a Meow name would be right. R5 describes this; it cannot be settled without listening labels, which this run does not make.
2. **Other sounds drive the score.** Speech, music or handling noise in the videos. R4 describes this.
3. **The threshold or the mean rule decides it.** R1 and R2.
4. **YAMNet hears no cat, so "none" passes trivially.** R3 and the "uninformative" rule above.

## Budget and stop condition

- One scoring run, a few minutes of CPU, 2 threads. If a code error stops the run before it writes output, it is fixed, the rerun is reported, and nothing else changes.
- Private scratch (decoded audio, raw window scores) stays outside Git and is deleted at the end.

## Results (scored once, 2026-12-23)

The script ran once at commit `52439d1`, in about 3 s. No file failed to decode.
That run also decoded and scored the S79 stimuli. **Those results are withdrawn** (see [Changes after independent check](#changes-after-independent-check-2026-12-23)).
After the check, the script was rerun at `6ee7b76` with the S79 arm left out. The rerun is a replay, not a new score: C0 and every primary item are identical to the first run.
Aggregate output: [JSON](2026-12-23-t76-yamnet-cat-specificity.json), SHA-256 `0ff06d369a41fddc22a8cf4fdf911e90d069931ba1d8a04a0cb632a3d4471f85`.

### Control C0: the pipeline reproduces #76

All six mapped Kappel videos gave #76's published named class, qualifying windows and window count (meow Meow 3 of 7, purr Purr 7 of 31, hiss none 0 of 6, spit none 0 of 6, yowl Purr 1 of 8, copulatory cry Meow 15 of 39). **C0 passed**, so the primary is interpreted.

### Primary: six unmapped Kappel excerpts

| Excerpt | Named | Qualifying windows | Mean over qualifying windows | Generic Cat max | Top other classes (mean) |
| --- | --- | --- | --- | --- | --- |
| trill | **Meow, by an exact tie with Caterwaul** | 1 of 6 | Meow 0.199, Caterwaul 0.199 | 0.41 | Silence, Animal, Duck |
| chatter | **Meow** | 2 of 19 | Meow 0.129, Caterwaul 0.049 | 0.50 | Animal, Bird, Wild animals |
| yawn | Caterwaul | 2 of 6 | Caterwaul 0.500, Meow 0.373 | 0.59 | Domestic animals, Animal, Vehicle |
| chirp | none | 0 of 5 | | 0.004 | Speech 0.54, Inside small room |
| growl | none | 0 of 7 | | 0.04 | Speech 0.46, Animal |
| sneeze | none | 0 of 4 | | 0.06 | Inside small room, Domestic animals |

**Meow or Purr was named on 2 of 6. The bar was more than 1, so the falsifier is met.** YAMNet heard a cat (generic Cat above 0.1) on 3 of 6, so the result is not "uninformative" under the plan's rule.
On all three excerpts where it heard a cat, it named a call class: Meow twice and Caterwaul once (with Meow a close second).
Purr was not named on any of the six. The failure rests on Meow.
The forecast (1 or 2 of 6, Meow on a tonal call) held: Meow fired on the trill and on the chatter.

### Secondary: S79 playback stimuli (blocked)

- **Blocked. There is no documented basis for decoding and scoring these stimuli.** The paper says they came from internet material, YouTube videos and caregivers. It records no permission from their makers.
- The plan cited #84 as the basis. But #84's narrow audio use of the same files still waits for the owner's decision, so it gives no basis here. The maintainer asked on this PR to keep this arm blocked.
- The stimuli were still decoded and scored once, in the run above. Those numbers are withdrawn. They are not in the JSON, the verdict, the gate or any rate. They remain in the [history at `015f3fa`](https://github.com/lazarevtill/pets2human/blob/015f3faa4cce9b84852090fa639cbd742ceca87371a12eadf92732452878c12c/research/runs/2026-12-23-t76-yamnet-cat-specificity.md#secondary-s79-playback-stimuli) and must not be cited.
- **Missing input:** the owner's documented decision on this exact use: decode the 12 supplement-12 MP3s locally, score them with YAMNet once, and publish per-stimulus class names and counts only. If the owner records a basis, the arm can be restored from `015f3fa` as already scored. It must not be rescored.

### Gate

- **Q23 gate: blocked.** The plan blocks Q23 if either bar fails. The primary bar failed, so the blocked secondary cannot change the gate.
- The planned pooled rate over 15 items needs the secondary, so it is not reported. Six items allow no statistics (as the plan says), so no interval is given for 2 of 6.

### Robustness checks named in the plan

| Check | Primary (of 6) |
| --- | --- |
| Frozen rule (threshold 0.1, mean) | **2** |
| R1: threshold 0.05 | 2 |
| R1: threshold 0.2 | **0** |
| R2: window vote | 2 |
| Tie sent to the other class | **1** |

- **R1 and the tie rule:** the primary is fragile. At threshold 0.2 no unmapped excerpt is named Meow or Purr. The trill's name comes from one window where Meow and Caterwaul both score 51/256. Sent the other way, the count is 1 of 6, inside the bar.
- Both false Meow names are weak: the trill's Meow mean is 0.199 and the chatter's 0.129. #76's two true meows scored 0.56 and 0.67.
- **R3, does YAMNet hear a cat?** Generic Cat passed 0.1 on 3 of the 6. On those 3 it named Meow twice and Caterwaul once. It never answered "none" when it heard a cat.
- **R4, what else it hears.** The chirp and growl videos are heard mainly as Speech (mean 0.54 and 0.46). They may hold human voices; YAMNet heard no cat there, so these two "none" results say little about specificity.
- **R5, how concentrated the false names are.** Kappel trill: 1 qualifying window of 6. Kappel chatter: 2 of 19, both topped by Meow. A short meow inside these longer videos could explain them; this cannot be settled without listening.
- Hiss was not named on any of the six under any check (thresholds 0.05, 0.1 and 0.2, window vote).

### Exploratory (chosen after seeing the results)

- **Meow and Purr across the expert items with a settled basis.** Counting #76's published expert table (7 items) and the 6 primary items here: Meow was named on 5 items. Two were meows (Kappel meow, BEH 3829). Three were other calls: the Kappel copulatory cry, trill and chatter. Purr was named on 2 items: the Kappel purr and the Kappel yowl (by a tie). Caterwaul won only the yawn. These sets are not samples of real recordings, so these are not precision estimates.

### First self-check (not independent)

- Before the check, a second route on the saved raw window scores, written without importing the analysis code, gave the same named class for every item, including 2 of 6 on the primary. It also flagged the trill tie. A second full run gave byte-identical JSON. Both covered the withdrawn S79 arm too.
- After the S79 arm was removed, two runs from fresh scratch folders gave byte-identical JSON (SHA-256 above). C0 and all six primary items equal the first run's.
- I wrote both routes, so this checks arithmetic and determinism only.

### Independent check (2026-12-23)

A separate agent checked head `015f3fa` ([comment](https://github.com/lazarevtill/pets2human/pull/85#issuecomment-7977447329)). It did not write the PR. It is a replay on the same data, not a new sample.

- In a fresh worktree with its own venv, every input digest matched and the command gave byte-identical JSON.
- Its own second route, which imports no PR code and does its own decoding, windowing and model calls, gave the same named class, qualifying windows and window count for every item. The trill tie reproduced.
- Its exploratory checks, not in the plan: in the qualifying windows of the trill and chatter, Speech was at most 0.04 and generic Cat 0.20 to 0.50, so speech does not drive the false Meow names. A grid shifted by half a hop kept the primary at 2 of 6, and the trill was no longer a tie (Meow 0.096, Caterwaul 0.076). Some names that rest on one window moved: the Kappel yowl (C0) went from Purr to Caterwaul and the growl from none to Caterwaul.
- It found no code or arithmetic error and no tuning. Its decision was **fix needed**, because the S79 arm had no settled basis. The changes below follow it.

## Changes after independent check (2026-12-23)

The frozen plan above is unchanged, including the data steward's original S79 judgement. This section supersedes that judgement. The scoring rule, C0 and every primary number are unchanged.

1. **The S79 arm is blocked and its results are withdrawn (major).** The steward step judged the article's CC BY 4.0 licence a clear enough basis and cited #84. That was wrong: #84 says this audio use still waits for the owner's decision, and the licence of the article does not settle the third-party recordings inside it. The maintainer's preflight comment asked at 02:50:59 UTC to keep S79 decoding and scoring blocked. The scoring run had used the S79 stimuli already. The results commit `015f3fa` came 33 s after the comment and did not answer it. Now: the script takes `-` for S79_ZIP and then does not read the stimuli (`6ee7b76`). The analysis was rerun that way. The S79 numbers are out of the JSON, the headline, the title, the pooled rate and the gate reasoning. The PR body, LOG.md, DISCOVERY_REVIEWS.md and the SOURCES.md use-log row were updated in place.
2. **Evidence strength lowered to weak (major).** "Moderate for the gate decision" rested on the S79 arm. On S120 alone the evidence is weak: one of the two names comes from an exact tie, and threshold 0.2 gives 0 of 6. The falsifier is still met and Q23 stays blocked. The title, the LOG row and the DISCOVERY_REVIEWS row say the same.
3. **Hiss wording (minor).** "Hiss never fired" held only at the frozen threshold 0.1. At R1's 0.05 it did not hold for the S79 hisses. That sentence was about the withdrawn arm and is gone. The one remaining Hiss statement covers the six primary excerpts only, where Hiss was not named under any check.
4. **S79 ledger row (minor).** The arm is not restored. Still, the S79 ledger row now names supplement 12 and its third-party gap, so a later use does not repeat this mistake. This PR's use-log row names the supplement-12 audio, says it was decoded and scored once without a settled basis, and says the results are withdrawn.
5. **Check status (minor).** LOG.md, DISCOVERY_REVIEWS.md, this record and the PR body now cite the independent check instead of "pending".

Rerun for this revision: two runs with S79_ZIP `-` gave byte-identical JSON (SHA-256 `0ff06d36…71f85`). The scratch was deleted. `tests.test_yamnet_cat_specificity` gained a test for the blocked arm. The full suite passed (493 tests, 1 skipped, shared venv), and the two YAMNet modules passed in the pinned venv (10 tests).

## Evidence strength

**Weak.** On S120 alone, the primary meets its falsifier by the smallest margin.
One of its two names rests on an exact tie in a single window: sent the other way, the count is 1 of 6, inside the bar. At threshold 0.2 it is 0 of 6. Both false Meow names score 0.2 or less.
In the checker's exploratory half-hop grid shift the count stayed 2 of 6 and the trill was no longer a tie, so the count does not hang on the window grid.
The claim "Meow and Purr are not shown specific" is enough to keep Q23 blocked, because the frozen gate opens only if both bars pass. It does not show that Meow is unspecific in general: two weak Meow names on non-meow excerpts could also be short meows inside the videos.
Independently checked: an identical rerun and a separate second route matched. The S79 arm adds no evidence here.

## Limits

- 6 items from one source, plus 6 control items. No listening labels were made. The Kappel videos are longer than one call and may hold other calls or human voices.
- The S79 arm is blocked, so the planned second source is missing. This run has no yowl, hiss or purr items of its own.
- Purr was not named on any primary item, so this run says almost nothing about Purr's specificity.
- Scores come in steps of 1/256, so exact ties happen. The frozen tie rule favours Meow and Purr, which come first in #76's class order.
- This does not estimate how often YAMNet mislabels calls in real recordings. That depends on how common non-meow calls are there.
- YAMNet's training data (AudioSet) may include similar recordings. Overlap was not checked.
- Nothing here says what any call means. A Meow label is a sound class, not a message.
- Earlier uses: [#78](https://github.com/lazarevtill/pets2human/pull/78)'s check 4 kept windows where Cat, Meow or Caterwaul beat speech. That is a cat-versus-speech gate. This result means such windows are cat sounds, not necessarily meows.

## What follows for Q23

- **Meow and Purr are not cleared** as automatic call-type labels on open recordings that may hold other calls. A Meow name here may also mean a trill or a chatter.
- The failure rests on Meow. Whether Purr can serve as a purr detector needs its own test on a second source with a settled basis.
- Q23 can still use YAMNet's generic Cat class as a gate for "a cat is audible", then label call types by people.

## One next discriminating test

**Are the Meow names on the Kappel trill and chatter short meows inside the videos, or tagger errors?** Have two people, blind to YAMNet's output, mark any meow in the 12 Kappel videos, including the qualifying windows of the trill and chatter.
If they hear a meow there, rival 1 holds and the primary failure is a labelling problem; if not, Meow fired on non-meow calls. The S120 videos are CC BY 4.0, so they can be shared with credit. This needs two listeners and the owner's approval to recruit them, as for [#25](https://github.com/lazarevtill/pets2human/pull/25). The S79 stimuli can join only if the owner records a basis for them.

## Reproduction

```sh
uv venv --python 3.13 venv && uv pip install --python venv/bin/python -r experiments/yamnet_cat_labels_requirements.txt
venv/bin/python -m experiments.yamnet_cat_specificity KAPPEL_MAPPED_DIR KAPPEL_UNMAPPED_DIR - YAMNET_DIR SCRATCH_DIR research/runs/2026-12-23-t76-yamnet-cat-specificity.json
python -m unittest tests.test_yamnet_cat_specificity tests.test_yamnet_cat_labels
```

- Needs macOS (`afconvert`). The script checks the MD5 of all 12 Kappel videos, the SHA-256 of `yamnet.tflite`, and the order of the label list.
- KAPPEL_MAPPED_DIR holds the six videos #76 scored; KAPPEL_UNMAPPED_DIR the six listed above. Both come from [Zenodo 8404046](https://doi.org/10.5281/zenodo.8404046). YAMNET_DIR holds `yamnet.tflite` and `yamnet_label_list.txt`.
- At integration the harness was restricted to the Kappel arm. The S79 argument must be `-`. Any other path stops before opening inputs. A future restoration needs a documented basis for the exact use. The Kappel scoring rule is unchanged.
- The JSON is deterministic: two runs gave identical bytes.
- The private scratch (raw window scores) was deleted after each run.

## Handoffs and track record

- Track ID: **T-76**, [PR #85](https://github.com/lazarevtill/pets2human/pull/85); parent [PR #76](https://github.com/lazarevtill/pets2human/pull/76) (#76's stated next test; gates Q23). Plan commit `fe88c68`; scoring code `52439d1`, written after the plan and before any scoring; results `015f3fa`; S79 arm removed in `6ee7b76`.
- Track owner, data steward, analyst and first self-checker: Claude Code (Opus 5.5) for @lazarevtill, in sequence. The steward step checked the Zenodo licence, fetched the six videos and verified every digest. Its S79 judgement was wrong and is withdrawn (change 1). The analyst step wrote and ran the script once. The self-check was the second route and the determinism reruns above.
- Independent checker: a separate agent, [check of `015f3fa`](https://github.com/lazarevtill/pets2human/pull/85#issuecomment-7977447329), decision fix needed. The fixes are in [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Unresolved: the S79 arm waits for the owner's decision on the supplement-12 audio. No listening labels exist for these items (next test).
- Independence: [#84](https://github.com/lazarevtill/pets2human/pull/84) uses the same S79 stimuli for gaze against call length. This test no longer uses them.
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md) use-log row and S79 ledger note, [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none; this checks a tool, not cats.
