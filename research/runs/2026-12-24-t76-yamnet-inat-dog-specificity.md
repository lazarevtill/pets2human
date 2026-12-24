# Run: does YAMNet name Meow or Purr on iNaturalist dog recordings?

- Status: **proposed. Plan frozen in this commit, before any YAMNet score on these files was computed.**
- Species and scope: domestic cats are the target of the tagger labels; the test recordings are of domestic dogs. Sound-event labels from an open tagger only. Open iNaturalist recordings of dogs (S316), with iNaturalist recordings of cats (S88) as a reference arm.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t76-yamnet-inat-dog-specificity` from `781ac5b`; Python 3.13.13 in an own venv with [the T-76 pins](../../experiments/yamnet_cat_labels_requirements.txt) (ai-edge-litert 2.5.0, numpy 2.4.6) and macOS `afconvert`; 2026-12-24. The command is added with the code, after this commit.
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
- Results: not yet run.
- Control outcome and plausible remaining confounds: not yet run.
- Reproduction artifacts (public, payload-free): added with the results.
- Conclusion, no stronger than the evidence: not yet run.
- One next discriminating test: added with the results.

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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-76; parents #76, #85, #114. Plan commit: this commit. PR: added after the draft opens.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) as track owner, data steward, analyst and first self-checker, under @lazarevtill. An independent checker agent replays the PR afterwards.
- Output from each role and unresolved responsibility: data steward, this plan's data and terms section; analyst, code and results to follow.
- Independent replay or self-check: to follow.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
