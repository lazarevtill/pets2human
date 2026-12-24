# Run: does YAMNet name Meow or Purr on iNaturalist dog recordings?

- Status: **Descriptive result. [Independent check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107) reproduced the counts. Source review remains open for the existing report. Further media use remains on hold.** Under #76's rule, YAMNet named Meow or Purr on 18 of 349 dog-labelled recordings from 247 accounts. The observer-weighted rate was **0.058 (95% interval 0.032 to 0.087)**. The longest third had a higher rate of 0.124 (0.065 to 0.194). The recordings lack verified labels for the presence or absence of cat calls. Plan `5951466` preceded scoring. [Results](#results-scored-once-2026-12-24)
- Species and scope: iNaturalist observations labelled as dogs (S316) with cat observations as a reference (S88). The measured outcome is a label assigned by YAMNet (S65).
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replayed the run ([check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107), pass).
- Repository commit, runtime version, date, command: branch `loop-t76-yamnet-inat-dog-specificity` from `781ac5b`; Python 3.13.13 in an own venv with [the T-76 pins](../../experiments/yamnet_cat_labels_requirements.txt) (ai-edge-litert 2.5.0, numpy 2.4.6) and macOS `afconvert`; 2026-12-24. Commands in [Reproduction](#reproduction) ([script](../../experiments/yamnet_inat_dog_specificity.py), written after the plan commit).
- Dataset source, pinned version and permitted use: see [Data and terms](#data-and-terms-data-steward-step).
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: see [Data and terms](#data-and-terms-data-steward-step).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: see [Data and terms](#data-and-terms-data-steward-step).
- Documented basis for each step and any unresolved gap: see [Data and terms](#data-and-terms-data-steward-step).
- Labels and meaning: **vocal event labels from a tagger** (Meow, Purr, Hiss, Caterwaul, Cat, and six dog classes). The iNaturalist taxon (dog or cat) is metadata about the observed animal, not a label for each sound in the file. No situation, recipient behaviour or intent is used or claimed. Nothing here says what a call means.
- Hypothesis / competing explanation: see [Question](#question) and [Rival checks](#rival-checks-named-now-reported-whatever-they-show).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule-frozen).
- Split rule, unique group counts, duplicate and overlap audit: see [Units, eligibility and draw](#units-eligibility-and-draw).
- Baseline, comparison and primary metric: see [Metrics](#metrics).
- Seed, validation procedure, resource budget and stop condition: see [Seeds, budget and stop rules](#seeds-budget-and-stop-rules).
- Results: see [Results](#results-scored-once-2026-12-24).
- Control outcome and plausible remaining confounds: see [Rival checks, results](#rival-checks-results) and [Limits](#limits).
- Reproduction artifacts (public, payload-free): [aggregate JSON](2026-12-24-t76-yamnet-inat-dog-specificity.json), [script](../../experiments/yamnet_inat_dog_specificity.py), [test](../../tests/test_yamnet_inat_dog_specificity.py).
- Conclusion, no stronger than the evidence: see [Conclusion](#conclusion).
- One next discriminating test: see [Next test](#one-next-discriminating-test).

## Open source review and replay after the hold

The earlier wording at `ce9268b` claiming acceptance of the aggregate report is withdrawn. The [review question](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8021036301) remains open. The [independent inventory check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107) documents reported licences and a matching result. The maintainer checked public records and synthetic tests only. No separate owner clearance is documented for the recordings, descriptions or existing report. Verify the permission and attribution basis for each use before closing the review.

The [iNaturalist licence guidance](https://help.inaturalist.org/en/support/solutions/articles/151000173511-how-do-licenses-work-on-inaturalist-should-i-change-my-licenses-) distinguishes observation descriptions from sounds. The reported sound inventories exclude ND and unlicensed sounds. R5 checked the observation licence separately. The [terms](https://www.inaturalist.org/pages/terms) restrict commercial AI training. This analysis used a fixed tagger locally and reported only aggregates. Individual creator credits remain private with the source records.

The draft still needs review. Further media downloads, analysis, description processing and segment replay remain on hold. The [FSD50K 1.0 metadata](https://zenodo.org/records/4060432) counts below credit Eduardo Fonseca, Xavier Favory, Jordi Pons, Frederic Font and Xavier Serra. Dataset curation is CC BY. Clip permissions are separate and remain unresolved. Absence of a cat label is a screening criterion. Confirm acoustic absence independently before treating any clip as a verified negative. The #85 limits remain unchanged.

## Maintainer review after scoring (2026-12-24)

The original plan below used dog observations as presumed negatives. An observation identifies the focal animal. Other sounds may occur in the recording. The counts support a naming rate conditional on the dataset and recording lengths. Specificity and false-positive rates require verified negative examples.

The following plan and source statements preserve the author's rationale at the time of scoring. The initial [source review](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8016687196) covers the individual recordings, observation descriptions, permissions for this use and required credit. Hold media analysis and segment replay until those checks are complete. The maintainer checked the public aggregates and synthetic tests only.

## Changes after independent check (2026-12-24)

The [independent check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107) at `9ff9fd7` passed. It found no wrong number and five minor problems. No number in this record or the JSON changed.

- **What the checker replayed.** `score` from the PR head gave a JSON byte-identical to the committed one. The checker's own code, which does not import the PR module, matched the eligibility, the 18 named files, the primary 0.0578 (0.0318 to 0.0868) and the cat reference. An earlier attempt of the check ran `listen` from `b772d2a`; its window scores were byte-identical to the author's.
- **Process disclosure (checker side).** That `listen` run was at about 02:11 to 02:21 UTC, after the maintainer's 01:52 UTC hold on media analysis. The checker disclosed the timing but did not explain why the run proceeded after the hold. The reason and any intervening authorization remain undocumented. The matching output does not resolve this discrepancy. The checker's later run used `score` only: it re-hashed the cached files and read the CC-licensed descriptions in memory, and decoded no audio.
- **Rights (finding 3).** The checker found no missing or conflicting right for this exact use: each sound has its own CC licence and none is ND; the use is local non-commercial analysis with an unchanged model; only aggregates are published; the iNaturalist Terms bar only commercial AI training, and nothing is trained. This is the checker’s assessment. The source review remains open. The status line, evidence strength, handoffs and the LOG, SOURCES and DISCOVERY_REVIEWS rows now cite the check instead of "independent replay pending".
- **R5 language (finding 1).** R5 matches English words only. This is now in [Limits](#limits). The R5 word list is not changed, because a wider list chosen now would be a change after seeing results.
- **Next test (finding 2).** The old line was a precondition. It is replaced by a concrete test on verified negatives in [Next test](#one-next-discriminating-test). The old text is kept there, struck through. The clip and uploader counts in it come from the cached FSD50K metadata only (labels and clip info); no FSD50K media was read.
- **Marginal names (finding 4, the checker's exploratory rival).** One line is added under [Rival checks, results](#rival-checks-results). It supports R1.
- **Not rerun by the author.** `listen` and `score` were not run again, because the maintainer asked for no further recording or segment scoring until the source review ends. The script and the JSON are unchanged since `b772d2a`, so the checker's byte-identical `score` replay still applies. Only text changed. The synthetic tests and the full test suite were rerun at this revision (see [Reproduction](#reproduction)).
- **Private scores deleted.** As the plan says, the private per-file window scores were deleted after the independent check. A new `score` replay now needs `listen` first, which remains on hold.

## Question

[PR #76](https://github.com/lazarevtill/pets2human/pull/76) froze a rule that turns YAMNet window scores into one cat call name per recording.
[PR #114](https://github.com/lazarevtill/pets2human/pull/114) (open, head `63c2f32`) found that the rule's Meow and Purr agree with FSD50K's listener-checked cat labels (kappa 0.733, 0.645 to 0.823; Meow recall 0.803).
It could not show **specificity**: how often the rule names Meow or Purr on sound that holds no meow or purr.
[PR #85](https://github.com/lazarevtill/pets2human/pull/85) tried this on six other cat calls and found Meow on 2 of 6 (weak).
So Q23 stays blocked for automatic Meow and Purr event labels.

**Primary question:** under #76's frozen rule, how often does YAMNet name Meow or Purr on open iNaturalist recordings of dogs, which should hold no cat call, with observer accounts as units? Is that false-name rate at or below 0.10, a bar fixed now?

Why dogs: a translator front end in a home with a dog and a cat must not call dog sounds meows before any meaning is considered.
Dog recordings are a hard, realistic negative set: whines, yelps and howls are tonal like meows.

FSD50K media access is on hold, so the test uses cached iNaturalist recordings whose licences were already checked for this kind of use.

## Data and terms (data steward step)

| Set | Source | Exact files | Terms |
| --- | --- | --- | --- |
| Test (dogs) | S316: iNaturalist observers, observations of *Canis familiaris* with sounds, without dingo, [frozen #70 query](https://api.inaturalist.org/v1/observations?taxon_id=47144&sounds=true&without_taxon_id=924041&created_d2=2026-12-22), read 2026-12-23 | 427 sound files from 249 observer accounts. `sounds_manifest.tsv` SHA-256 `44ae2d37cd07fc9c570fd6ff7d4c1b55c20c1a720f7937c25a88190729ff8c1f`; per-file `SHA256SUMS` (SHA-256 `b49f97a94751c344b23f7f24df9382deb2b7fc783889e5a6e6d7735def23ec5f`, 432 lines, all match). Observation pages `page_001.json` to `page_004.json`, SHA-256 `11733c6e…`, `4b718971…`, `130088c0…`, `fd3f5273…` | Each sound keeps its own licence, read from the iNaturalist API: CC BY-NC 369, CC BY 36, CC0 15, CC BY-SA 6, CC BY-NC-SA 1. [Terms of Use](https://www.inaturalist.org/pages/terms), [API practices](https://www.inaturalist.org/pages/api+recommended+practices) |
| Reference (cats) | S88: iNaturalist observers, observations of *Felis catus* with sounds, [frozen query](https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&created_d2=2026-12-22) of 2026-12-22 | 419 sound files from 205 observer accounts. `sounds_manifest.tsv` SHA-256 `01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e`; per-file SHA-256 in the manifest. Observation pages SHA-256 `7e98b724…`, `da9cbe4c…` | Each sound keeps its own licence: CC BY-NC 304, CC0 72, CC BY 33, CC BY-NC-SA 7, CC BY-SA 3. Same terms links |
| Tagger | S65, Google [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) | `yamnet.tflite`, SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf`; `yamnet_label_list.txt`, SHA-256 `8e1267a120c1932b7273c0d0e0c5529edbb9a35512b437b1c8982baa59047051` (521 classes) | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged, not redistributed |

- **Basis.** The iNaturalist Terms (2023-07-11) bar commercial AI training; nothing is trained here. Every sound is under a CC licence that allows non-commercial analysis with credit. The use matches the recorded S316 and S88 rows: local non-commercial analysis, decoding, S65 run unchanged, only aggregates published, nothing redistributed. [#87](https://github.com/lazarevtill/pets2human/pull/87) ran YAMNet on the same dog files and [#76](https://github.com/lazarevtill/pets2human/pull/76) on the same cat files.
- **Descriptions.** Observation descriptions carry the observation's own licence, separate from the sound's ([#78's correction](2026-12-22-ext-meow-time-vs-count.md)). Rival check R5 reads the description only where the observation licence is CC0 or CC BY family, in memory, and publishes counts only. Observations without a CC licence (11 of the 404 dog observations with a fetched sound) are not read and are counted as unscreened.
- **Public output:** counts, rates, intervals and original code. No audio, spectrogram, window score of a single file, sound or observation ID, login, date, place or file name.
- **Private:** per-file window scores, the draw and anything tied to one file or account stay in a private folder outside Git and are deleted after the independent check.
- **No new source ID.** S316, S88 and S65 exist. This PR adds a use-log row.
- **Credit.** Each sound's creator is credited by the attribution string iNaturalist gives (`(c) <name>, some rights reserved (<licence>)`). The list of names stays in the private cache manifest, as for S316 and S88.

## Data already inspected

Before this commit I read, from the manifests and observation pages only:

- Dogs: 427 files, 418 distinct SHA-256 (9 duplicate files), 249 observer accounts, 12 accounts with more than 5 files, 356 files if each account is capped at 5 (before duplicate removal). Observation licences of the 404 observations with a fetched sound: CC BY-NC 338, CC BY 34, CC0 16, CC BY-SA 3, CC BY-NC-SA 2, none 11.
- Cats: 419 files, 415 distinct SHA-256, 205 accounts, 11 with more than 5 files, 312 if capped. Observation licences: CC BY-NC 248, CC0 40, CC BY 25, CC BY-SA 5, CC BY-NC-SA 3, none 22.
- One SHA-256 is in both caches. 38 accounts posted sounds in both.
- File extensions and the first bytes of the `.mp3` and `.mpga` files (some are AAC streams). I ran `afconvert` on the 7 dog `.mpga` files to see whether it decodes them: all returned 0. The decoded output was deleted unheard and unscored.
- The cycle 13 scout counted dog descriptions that name exactly one call word: 17 bark and 6 howl. Too few to use as labels; not used here.
- **No YAMNet output on any dog file has been looked at by me or, as far as the records show, anyone.** [#87](https://github.com/lazarevtill/pets2human/pull/87) ran YAMNet on these dog files only to gate frames with dog and voice classes; per-file Meow and Purr results were never reported, and its private scratch is not read here.
- The cat arm is partly seen: #76 scored 30 described cat observations (kappa 0.585) and #77/#88/#92 used cat classes to gate frames. It is a reference arm only and plays no part in the decision rule.

## Scoring rule (unchanged from #76)

- The code imports `decode`, `Yamnet`, `windows`, `predict`, `THR` and `ORDER` from [`experiments/yamnet_cat_labels.py`](../../experiments/yamnet_cat_labels.py) unchanged.
- Decode each file with macOS `afconvert` to 16 kHz mono 16-bit WAV, scaled to −1..1, no level change (AAC streams saved as `.mp3` or `.mpga` are read through an `.aac` link, as in #76).
- YAMNet windows: 15,600 samples (0.975 s), hop 7,680 (0.48 s). Zeros pad the end.
- **Qualifying window:** the highest of Meow, Purr, Hiss and Caterwaul (YAMNet rows 78, 77, 79, 80) exceeds **0.1**.
- **Named class:** the class with the highest mean score over qualifying windows; no qualifying window gives "none". Exact ties go to the earlier class in the order Meow, Purr, Hiss, Caterwaul.
- **False name:** a dog file whose named class is Meow or Purr.
- Extra rows read for the rival checks: Cat (76) and the six dog call classes Bark (70), Yip (71), Howl (72), Bow-wow (73), Growling (74) and Whimper (dog) (75).
- **No fitting and no tuning.** YAMNet runs as published. The run is deterministic apart from the seeded draw and bootstrap.

## Units, eligibility and draw

- **Unit:** the observer account. Each sound file is one item.
- **Digests:** every file must match its manifest SHA-256 and each manifest its pinned digest, or the run stops.
- **Duplicates:** within each cache, a file whose SHA-256 repeats is kept once, under the lowest observation ID (then the lowest sound ID); its account is that observation's account. Any SHA-256 found in both caches is dropped from both arms.
- **Draw:** at most **5 files per account**, chosen at random with seed **20261224**. Accounts in sorted order, each account's files in sound-ID order, one fresh generator per species (the same method as #114's draw). The all-files version is rival check R2.
- **Decode failures** are excluded and counted.
- **Held-out split:** none is needed. Nothing is fitted or tuned, so every account is held out. All dog accounts are reserved and scored once.

## Metrics

- **Primary:** the **observer-weighted false-name rate**: for each dog account, the share of its drawn files named Meow or Purr; then the mean over accounts. 95% percentile interval from **10,000 bootstrap resamples of dog accounts**, seed 20261224.
- Also reported: the file-level pooled rate (named files over drawn files) with the same account bootstrap, and Meow and Purr separately.
- **Secondary S1:** the cat-minus-dog difference in observer-weighted Meow-or-Purr naming rate. The bootstrap resamples the union of cat and dog accounts jointly, so an account that posted both species keeps both.
- **Secondary S2:** the AUROC of each file's highest Meow-or-Purr window score (the maximum over windows of the larger of Meow and Purr; no threshold), cat files against dog files; ties count one half; files weighted by how often their account is drawn; the same joint bootstrap. Cat files are not all cat calls, so this is a descriptive reference, not a sensitivity measure.
- **Secondary S3:** the false-name rate per 0.975 s window: the share of dog windows in which the top of the four call classes exceeds 0.1 and is Meow or Purr. Observer-weighted (each account's windows pooled over its drawn files), with the dog-account bootstrap; also pooled.
- **Baselines:** perfect specificity, a false-name rate of 0. And the positive likelihood ratio of a Meow name, cat meow against dog recording: #114's Meow recall 0.803 divided by the pooled dog Meow-named rate; and of a Meow-or-Purr name: #114's 195 of 227 (0.859, its confusion matrix) divided by the pooled dog Meow-or-Purr rate. The interval carries only the dog rate's bootstrap interval; #114's uncertainty is not propagated, and #114 is still open.

## Decision rule (frozen)

On the primary observer-weighted rate and its 95% interval:

- **Specific within scope:** the upper bound is **0.10 or less**.
- **Not specific (falsifier met):** the lower bound is **0.10 or more**. Q23 then stays blocked for automatic Meow and Purr labels.
- **Inconclusive:** otherwise.

**Forecast** (from the scout, before any score): a dog false-name rate of about 0.05 to 0.15, with whines and yelps the likely source. So inconclusive or narrowly specific.

## Rival checks (named now, reported whatever they show)

None can change the verdict.

- **R1 Length.** Long files have more windows, so more chances for one qualifying window. The drawn dog files are cut into thirds by decoded duration (cuts from durations alone, computed before any score is read). Pooled false-name rate per third with the account bootstrap, and the median windows per third. If the window count drives false names, the rate rises across thirds.
- **R2 All files.** The same rates on every eligible dog file, with no cap per account.
- **R3 Any cat call.** The rate at which the rule names any of Meow, Purr, Hiss or Caterwaul (anything but "none").
- **R4 Generic Cat.** The rate of dog files where the Cat class exceeds 0.1 in at least one window.
- **R5 Cat words.** Drop dog files whose observation has a CC observation licence and whose description names a cat word, then recompute the primary. Cat words, whole words, case-insensitive: #76's Meow and Purr patterns, plus `cats?`, `kittens?`, `kitty`, `kitties`. Observations without a CC licence are kept and counted as unscreened.
- **R6 Cat-owning accounts.** Dog false-name rate for accounts that also posted S88 cat sounds against the other accounts (pooled, account bootstrap). If false names come from real cats in shared homes, the first group is higher.
- **E1 Dog calls (exploratory, as the test specification asks).** Dog files where at least one dog call class (rows 70 to 75) exceeds 0.1 in some window, against files where none does: pooled false-name rate in each. Among false-named files, how often each dog class exceeds 0.1.

## Seeds, budget and stop rules

- Seed 20261224 for the draw (one fresh generator per species) and for each bootstrap (one fresh generator per call).
- About 830 files decoded and run through YAMNet with 2 threads under `nice`; expected under 30 minutes. One scoring run.
- **Stop rules:** a digest mismatch stops the run. If more than 10% of the drawn dog files fail to decode, the verdict is "blocked". If fewer than 100 dog accounts remain after eligibility, the verdict is "inconclusive: too few accounts".
- Two steps, as in #114: `listen` runs the tagger and writes private window scores, printing counts only; `score` applies the rule once and writes aggregates. Any rerun of `score` after a fix will be logged here with the reason.

## Results (scored once, 2026-12-24)

`listen` ran once (about 15 minutes on a shared, heavily loaded machine) and `score` ran once. No rerun. All numbers are in the [aggregate JSON](2026-12-24-t76-yamnet-inat-dog-specificity.json).

**Eligibility.**

| | Dogs (S316) | Cats (S88) |
| --- | --- | --- |
| Files in the cache | 427 from 249 accounts | 419 from 205 accounts |
| Repeated files dropped (same SHA-256) | 9 | 4 |
| File in both caches, dropped | 1 | 1 |
| Eligible | 417 from 247 accounts | 414 from 205 accounts |
| Drawn (at most 5 per account) | 349 | 309 |
| Not decoded | 0 | 0 |

Two dog accounts dropped out because all their files were dropped as repeats or as the file in both caches. The 349 drawn dog files hold 6,402 s of sound (median 11.2 s) in 13,148 windows.

**Primary.** On the 349 drawn dog files, #76's rule named: none 322, Meow 11, Purr 7, Hiss 5, Caterwaul 4.

| Measure (dog files, 247 accounts) | Estimate | 95% interval |
| --- | --- | --- |
| **Meow or Purr, observer-weighted (primary)** | **0.058** | **0.032 to 0.087** |
| Meow or Purr, pooled (18 of 349) | 0.052 | 0.030 to 0.076 |
| Meow only, observer-weighted (11 files) | 0.036 | 0.016 to 0.059 |
| Purr only, observer-weighted (7 files) | 0.022 | 0.006 to 0.042 |

**Historical decision.** The frozen rule returned “specific within scope” because the upper bound of 0.087 was below 0.10. The archived JSON retains that decision. The threshold applies to the observed naming rate. It cannot establish specificity without verified negatives.

- The observed naming rate fell in the forecast range of 0.05 to 0.15.
- Two files were decided by an exact tie. Both were Meow against Caterwaul and went to Meow, as #76's code does. Reversed, they would give 16 of 349, so the ties can only lower the rate (from the self-check script, below).

**Secondary.**

| Measure | Estimate | 95% interval |
| --- | --- | --- |
| Cat reference: Meow or Purr on 309 cat files, 205 accounts, observer-weighted (214 files) | 0.699 | 0.638 to 0.755 |
| S1 cat minus dog, joint bootstrap over 414 accounts (38 with both species) | 0.641 | 0.573 to 0.706 |
| S2 AUROC of the highest Meow-or-Purr window score, cat files against dog files | 0.869 | 0.836 to 0.900 |
| S3 per window, observer-weighted (50 of 13,148 dog windows) | 0.0055 | 0.0018 to 0.0104 |
| S3 per window, pooled | 0.0038 | 0.0013 to 0.0080 |

- On cat files the rule named Meow 140, Purr 74, none 86, Caterwaul 8, Hiss 1. Cat files are not all cat calls, so 0.699 is not a recall.
- Across all dog-labelled files, the rule assigned Meow or Purr to 50 of 13,148 windows. Windows within a file share the recording context.
- **Baseline limitation.** The frozen calculation combines a tagger output rate here with recall from [#114](https://github.com/lazarevtill/pets2human/pull/114), a different sample still under source review. The archived ratios omit uncertainty in that recall and lack a verified false-positive denominator. They cannot be used as diagnostic likelihood ratios.

## Rival checks, results

The plan specified these checks before scoring. They describe the scope of the primary rate.

| Check | Files (accounts) | Meow or Purr named | Observer-weighted (95% interval) |
| --- | --- | --- | --- |
| R1 shortest third, 0.9 to 8.1 s, median 9 windows | 116 (93) | 4 | 0.032 (0.005 to 0.070) |
| R1 middle third, 8.2 to 16.6 s, median 23 windows | 116 (96) | 2 | 0.014 (0.000 to 0.038) |
| **R1 longest third, 17.0 to 217.2 s, median 56 windows** | 117 (93) | **12** | **0.124 (0.065 to 0.194)**; pooled 0.103 (0.051 to 0.165) |
| R2 all 417 eligible dog files, no cap | 417 (247) | 23 | 0.058 (0.032 to 0.087) |
| R3 any cat call class named (Meow, Purr, Hiss or Caterwaul) | 349 (247) | 27 | 0.086 (0.054 to 0.121) |
| R4 generic Cat class above 0.1 in some window | 349 (247) | 35 | 0.109 (0.074 to 0.147) |
| R5 cat-word descriptions dropped (342 screenable, 7 not, 3 dropped) | 346 (244) | 18 | 0.059 (0.032 to 0.087) |
| R6 accounts that also posted S88 cat sounds | 88 (38) | 4 | 0.065 (0.005 to 0.143) |
| R6 other accounts | 261 (209) | 14 | 0.057 (0.029 to 0.089) |

- **Checker's exploratory rival (chosen after seeing the result, not rerun by the author).** The names are marginal. 12 of the 18 named files rest on a single qualifying 0.975 s window, and 5 of the 18 peak at a Meow-or-Purr score of about 0.11. With a 0.2 cut, 10 files stay named. On each file's first 20 windows (about 10 s), 14 stay named, 0.042 (0.020 to 0.066). This supports R1: longer files give more chances for one marginal window.
- **R1 is the main qualifier.** The longest third contained 12 of the 18 recordings labelled Meow or Purr. Its point estimate exceeded 0.10 and its interval crossed 0.10. Longer recordings provide more windows in which a label can occur.
- R2 and R5 gave similar rates. None of the three files dropped by R5 received a Meow or Purr label.
- R3 and R4 would not meet the bar: Hiss and Caterwaul add 9 files, and the generic Cat class fires on 1 dog file in 10.
- R6 compares accounts that posted both kinds of observation with the other accounts. Posting patterns cannot identify which animals were present in a recording.

**Exploratory (E1, named in the plan as exploratory).**

- Where some dog call class (Bark, Yip, Howl, Bow-wow, Growling or Whimper (dog)) exceeds 0.1 in some window: 16 of 229 files named Meow or Purr, 0.077 (0.041 to 0.117). Where none does: 2 of 120, 0.020 (0.000 to 0.051). False names mostly come with dog calls YAMNet also hears.
- Dog classes above 0.1, among the 18 files labelled Meow or Purr and the 331 others: Bark 12 (67%) and 185 (56%); Yip 11 (61%) and 170 (51%); Bow-wow 11 (61%) and 193 (58%); Whimper (dog) 10 (56%) and 146 (44%); Howl 5 (28%) and 38 (11%); Growling 5 (28%) and 52 (16%). Howls are the most over-represented; whines only mildly. Long files hear more classes, so this is not separated from length. The forecast's "whines and yelps" is not clearly supported.

## Self-check (second route, same agent)

- A separate script (private, not committed) rebuilt the duplicate removal, the draw and #76's rule from the plan text, without importing the analysis code. It matched exactly: 247 accounts, 349 files, 18 named, observer-weighted 0.0578, pooled 0.0516. With a different bootstrap generator its interval was 0.031 to 0.087.
- The same script listed the classes in the two ties (Meow and Caterwaul, both).
- A privacy check found no observer login, sound ID or observation ID in the JSON.
- This is a self-check on the same data by the same agent, not an independent check and not a replication.

## Evidence strength

**Descriptive only.** The rate is estimated for these 247 accounts with this mix of recording lengths. The author's self-check reproduced the aggregate. An [independent check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107) replayed `score` byte for byte and matched the main numbers with its own code. See the [open review](#open-source-review-and-replay-after-the-hold).

## Limits

- Nobody checked the recordings by ear for cat calls. Description and account screens cannot establish their absence.
- R5 splits descriptions into a-z words and matches English cat words plus #76's meow and purr spellings (these include `miau`). Cat words in other languages, such as `gato`, `Katze` or `chat`, and words in other scripts are not screened. So R5 is weaker for descriptions not in English.
- The estimate covers this length mix (median 11.2 seconds). A window rate cannot establish performance on continuous audio.
- #85 found Meow on other types of cat calls. Automatic Meow and Purr labels for Q23 remain blocked. This study did not test speech, television or birds.
- **One platform.** iNaturalist recordings are chosen by their uploaders and are mostly short recordings of calling dogs.
- The ratio calculation borrows recall across datasets. The figures are retained only in the historical record.
- The cat arm is a reference, not ground truth: 86 of 309 cat files got no name, and #76 had already scored 30 of its observations.
- Accounts are treated as independent. One person may use two accounts.

## Conclusion

YAMNet assigned Meow or Purr to about 6% of the sampled dog-labelled recordings when each observer account received equal weight. The estimated rate varied by recording length. The study cannot tell how many assignments were errors.

## One next discriminating test

First independently confirm the absence of cat sounds in candidate clips after source clearance. Run #76’s rule unchanged on verified negatives only. FSD50K's evaluation set is labelled exhaustively for its vocabulary, which includes Cat, Meow, Purr and Hiss. Its metadata lists 190 evaluation clips labelled Dog, Bark or Growling and none of those four cat labels, from 141 uploaders (counted from the cached metadata only; no media read). Freeze before scoring: uploaders as units, the observer-weighted Meow-or-Purr naming rate, the 0.10 bar, the 5 clips with both dog and cat labels kept out, and a report by length thirds. If the upper bound is 0.10 or less, the rule meets the bar on verified negatives, which this PR could not show. If the lower bound is 0.10 or more, YAMNet names dog sound as Meow or Purr too often for Q23. Otherwise it is inconclusive. This needs FSD50K media use cleared first; #114 is on hold for that.

~~Resolve source permissions and attribution before any further use. A future test of specificity would also require independently verified labels for cat-call presence and absence. The original 10-second segment proposal would address duration only.~~ (replaced after the independent check: a precondition, not a test)

## Reproduction

The author's commands below document the original run with pinned packages. Media access, scoring and segment replay remain on hold. The existing aggregate report is still under review. The synthetic tests need no recordings.

```
uv venv --python 3.13 venv && VIRTUAL_ENV=$PWD/venv uv pip install -r experiments/yamnet_cat_labels_requirements.txt
venv/bin/python -m experiments.yamnet_inat_dog_specificity listen DOG_DIR CAT_DIR YAMNET_DIR PRIVATE_DIR
venv/bin/python -m experiments.yamnet_inat_dog_specificity score DOG_DIR CAT_DIR PRIVATE_DIR OUT_JSON
```

- DOG_DIR is the S316 cache (`sounds_manifest.tsv` SHA-256 `44ae2d37…`), CAT_DIR the S88 cache (`01b9f90c…`), YAMNET_DIR the S65 folder (`yamnet.tflite` `4d8b4a53…`). PRIVATE_DIR must be outside Git.
- The run is deterministic. OUT_JSON should be byte-identical to the committed JSON.
- I ran both steps as `python -I -c "import sys, runpy; sys.path.insert(0, '<worktree>'); runpy.run_module('experiments.yamnet_inat_dog_specificity', run_name='__main__', alter_sys=True)" <step> ...`, so no file next to the data could be imported.
- Tests: `python -m unittest tests.test_yamnet_inat_dog_specificity` (6 tests). The full `python -m unittest discover -s tests` passed at `b8e010e`: 694 tests, 2 skipped (run in two halves by file name, because the shared machine was heavily loaded). After the independent check, with only text changed, both passed again: the 6 targeted tests in the T-76 venv and in the shared venv, and the full suite in one run (694 tests, 2 skipped).
- The [independent check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107) replayed `score` at `9ff9fd7`: byte-identical JSON.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-76; parents [#76](https://github.com/lazarevtill/pets2human/pull/76), [#85](https://github.com/lazarevtill/pets2human/pull/85), [#114](https://github.com/lazarevtill/pets2human/pull/114). Plan commit `5951466`. PR [#123](https://github.com/lazarevtill/pets2human/pull/123).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) as track owner, data steward, analyst and first self-checker, in sequence, under @lazarevtill. The roles overlap in one agent. A separate checker agent did the [independent check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107).
- Output from each role and unresolved responsibility: data steward, the data and terms section and the privacy check; analyst, the script, test, JSON and results; self-checker, the second route above. Further media use and verified event labels remain open.
- Independent replay or self-check: self-check by a second route matched exactly. [Independent check](https://github.com/lazarevtill/pets2human/pull/123#issuecomment-8019860107): pass, `score` replay byte-identical. No replication on new recordings.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md), [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). Proposed impact: no discovery changed; it qualifies the T-76 tool checks.
