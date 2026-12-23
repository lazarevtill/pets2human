# Run: do YAMNet's Meow and Purr classes fire on other cat calls?

- Status: **proposed (plan frozen, nothing scored).**
- Species and scope: domestic cats. Sound-event labels from an open tagger only. Two sets of short expert-labelled excerpts: six ethogram videos (S120) and twelve published playback stimuli (S79 supplement 12).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t76-yamnet-cat-specificity` from `9c9343b`; Python 3.13.13 in an own venv with [the T-76 pins](../../experiments/yamnet_cat_labels_requirements.txt) (ai-edge-litert 2.5.0, numpy 2.4.6) and macOS `afconvert`; 2026-12-23. Command (to be written after this commit): `python -m experiments.yamnet_cat_specificity KAPPEL_MAPPED_DIR KAPPEL_UNMAPPED_DIR S79_ZIP YAMNET_DIR SCRATCH_DIR OUT_JSON`.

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

## Handoffs and track record

- Track ID: **T-76**, parent [PR #76](https://github.com/lazarevtill/pets2human/pull/76) (#76's stated next test; gates Q23). Plan commit: this commit. PR: to be linked.
- Track owner, data steward, analyst and first self-checker: Claude Code (Opus 5.5) for @lazarevtill, in sequence. Independent checker: a separate agent, after the PR is ready.
- Independence: [#84](https://github.com/lazarevtill/pets2human/pull/84) uses the same S79 stimuli for gaze against call length and fits nothing. This test scores call labels only and does not read the gaze tables.
