# Run: do YAMNet's Meow and Purr classes agree with FSD50K's listener-checked cat labels?

- Status: **plan frozen, not scored.** This commit holds the plan alone. Nothing has been fetched, decoded or scored.
- Species and scope: domestic cats. Sound-event labels only: which call a clip holds. Freesound clips in FSD50K 1.0 whose labels human listeners checked. No situation, recipient behaviour or intent. Nothing here says what a call means.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t76-yamnet-fsd50k-cats` from `781ac5b`. Python 3.13.13 in an own venv with [the T-76 pins](../../experiments/yamnet_cat_labels_requirements.txt) (ai-edge-litert 2.5.0, numpy 2.4.6) and macOS `afconvert`. 2026-12-23. Commands (script added in the next commit):
  - `python -m experiments.yamnet_fsd50k_cats select FSD_DIR WILD_CSV PRIVATE_DIR OUT_JSON` (labels and metadata only)
  - `python -m experiments.yamnet_fsd50k_cats fetch PRIVATE_DIR OUT_JSON`
  - `python -m experiments.yamnet_fsd50k_cats listen YAMNET_DIR PRIVATE_DIR`
  - `python -m experiments.yamnet_fsd50k_cats score PRIVATE_DIR OUT_JSON`

## Question

[PR #76](https://github.com/lazarevtill/pets2human/pull/76) found that YAMNet's Meow and Purr agree with the call word iNaturalist observers wrote: kappa 0.585 (0.335 to 0.815), 30 observations from 23 observers. The support is weak.
[PR #109](https://github.com/lazarevtill/pets2human/pull/109) (open) restated a run on 42 Commons clips from 30 uploaders: kappa 0.363 (0.157 to 0.593), inconclusive.
[PR #85](https://github.com/lazarevtill/pets2human/pull/85) found Meow also fires on some other calls. So automatic Meow and Purr labels stay blocked for Q23.

**Primary question.** FSD50K 1.0 has clips that listeners checked as Cat with exactly one of Meow or Purr. On these clips, does YAMNet's call name under #76's frozen rule agree with the listener label at **Cohen's kappa of 0.4 or more**, with the **uploader-bootstrap 95% interval above 0**?

The sample is about five times larger than #76's and the labels come from listeners checking AudioSet classes, not from uploader text.

## Data and terms (data steward step)

| Input | Source | Exact files | Terms and basis |
| --- | --- | --- | --- |
| Labels and metadata | S412: Eduardo Fonseca, Xavier Favory, Jordi Pons, Frederic Font and Xavier Serra, [FSD50K 1.0](https://doi.org/10.5281/zenodo.4060432), Zenodo record 4060432 | `FSD50K.ground_truth.zip` 334,701 B, MD5 `ca27382c195e37d2269c4c866dd73485`, SHA-256 `db2396260a7b1fb06feb6ccac71685794fc89917d71c3a8d64a1de85c2cc0ebf`; `FSD50K.metadata.zip` 6,700,838 B, MD5 `b9ea0c829a411c1d42adb9da539ed237`, SHA-256 `9a738e032546f9a2c6e3d04566928d04a65fb79b422cc9d78bb781723537bd19`; `FSD50K.doc.zip` 6,984 B, MD5 `3516162b82dc2945d3e7feba0904e800`, SHA-256 `a5c314ad2bf93d01b5921aa4270c70c90e28ac9a283ba9f08167490e728deb85` | The dataset as a whole is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (`FSD50K.doc/LICENSE-DATASET`). The README says each clip keeps the licence its uploader set on Freesound, listed in `{dev,eval}_clips_info_FSD50K.json`. The Zenodo API licence field reads `other-at`. |
| Audio | The same clips, by Freesound uploaders | Each drawn clip from the [Hugging Face mirror](https://huggingface.co/datasets/Fhrozen/FSD50k/tree/ccf1acaff12f3f4a4c10052dddafbb6d22152c9b) at revision `ccf1acaf`. A clip is used only if its CRC-32 matches the central directory of the official Zenodo `FSD50K.{dev,eval}_audio.zip`, read from the zip tail by HTTP range. The mirror is transport only. Method copied with credit from [#112](https://github.com/lazarevtill/pets2human/pull/112). | Each clip's own licence as recorded in the release. **Primary: CC0 1.0 and CC BY 3.0 only.** Secondary arm: CC BY-NC 3.0 and CC Sampling+ 1.0 added, for non-commercial analysis only, as in #112. |
| Tagger | S65, Google [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) | `yamnet.tflite`, SHA-256 `4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf` | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged, not redistributed. |
| Deduplication list | S11, [meow-decoder](https://github.com/ATHARV-IIT-BOMBAY/meow-decoder) `benchmark/wild_labels.csv` at `ca63738b` | SHA-256 `eb3af882c63cabd1c5f25c91a164d3524523456934906ed9cb86b7817771bc84` (the pin in `experiments/meow_time_vs_count.py`) | MIT. Only the Freesound sound IDs (parsed from the `page` column) and the `license` column are read. S11's wild-clip audio is not touched (declined in #109). |

- **Licence basis.** The per-clip licence comes from the release that MTG-UPF, which runs Freesound, published. It is the operator's own record, not a third-party list. Creative Commons licences cannot be revoked, so the licence granted for the release stands. CC0 and CC BY allow analysis with credit. CC BY-NC and Sampling+ allow this local non-commercial analysis.
- **TV and video rips.** Under the owner's rule, audio taken from TV, film or web video has unclear rights. A frozen regex screens title, description and tags before any fetch, case-insensitive, whole words: `\b(youtube|tv|television|films?|movies?|rip|ripped|recorded from)\b`. A hit removes the clip.
- **Use.** Local, non-commercial analysis. Clips are fetched to private scratch, decoded to 16 kHz mono, reduced to class scores and deleted after the check. Nothing is played to any animal or person.
- **Public output.** Original code and aggregate counts, kappas, recalls and intervals. No clip ID, title, description, tag, uploader name or audio. A private credit list keeps each clip's ID, uploader, licence and title.
- **Source ID.** FSD50K is S412 in the open [#110](https://github.com/lazarevtill/pets2human/pull/110) and [#112](https://github.com/lazarevtill/pets2human/pull/112). Neither is merged. This test's reserved IDs S410 and S411 are already used by open #107 and #110 for other sources. So this PR adds the same S412 row, with the same text, for the same source. The maintainer should keep one copy when the PRs merge. No other new source ID.

## Data already inspected

- Before this commit I read FSD50K's labels, licences, uploader names (counted only), PP/PNP ratings and the text fields (regex only). I read S11's Freesound IDs and licence column.
- **No audio was fetched, decoded or heard. No YAMNet output on these clips exists for this test.**
- Counts from the metadata, Cat clips without Dog or Bark, by cat call labels (Meow, Purr, Hiss, Growling are the only cat calls in the vocabulary; there is no Caterwaul):
  - Meow only: 224 clips, 131 uploaders (CC0 86, CC BY 94, CC BY-NC 35, Sampling+ 9). 20 are on S11's list.
  - Purr only: 105 clips, 91 uploaders (45, 35, 20, 5). None on S11's list.
  - Meow and Purr: 22 clips, 19 uploaders. Hiss only: 10 clips, 5 uploaders. Growling only: 7 clips, 3 uploaders. No call label: 59 clips, 36 uploaders. Seven more clips carry other call mixes.
  - The rip regex hits 4 Meow-only, 2 Meow-and-Purr and 1 no-call clip. The draft regex without word bounds hit one more Meow-only clip.
- The draw below was made with the selection code of the next commit, on metadata only, so the eligible counts are fixed now.
- **Side audit already seen (counts only).** 24 of S11's 123 Freesound IDs are FSD50K Cat clips: 20 Meow only, 2 Hiss only, 1 Hiss and Growling, 1 Growling only. For all 24, S11's licence column and FSD50K's recorded licence name the same licence family (CC0 14, CC BY 8, CC BY-NC 2).
- Public results already known: #76 and #109 above. #112 ran YAMNet on 247 FSD50K cat clips (one per uploader, all four licences, no rip screen) and reported dog-class false alarms only, not cat classes. I have not seen #112's private scores.

## Eligibility and draw (fixed before any fetch)

- **Primary pool:** FSD50K 1.0 dev and eval clips with Cat, without Dog or Bark, whose cat call labels are exactly one of Meow or Purr (no Hiss or Growling). Licence CC0 1.0 or CC BY 3.0. Not on S11's list. No rip-regex hit.
  - 329 Cat clips of these kinds; 260 with a primary licence; 241 not on S11's list; 237 without a rip hit, from 160 uploaders.
- **Draw:** at most 5 clips per uploader, `numpy.random.default_rng(20261223)`. Uploaders in sorted order, their clips sorted by numeric ID, one `rng.choice` per uploader (the draw of #112).
  - **Drawn: 227 clips from 160 uploaders: 147 Meow, 80 Purr.** CC0 115, CC BY 112. Evaluation part 86. PP-only label 153.
- **Listener label:** Meow or Purr, from FSD50K's ground truth. Dev labels were checked for presence; eval labels were checked exhaustively.
- **Unit and groups:** the uploader. FSD50K's dev and eval parts share no uploader.
- **Held-out split:** nothing is trained or tuned, so every clip is held out. Each clip is scored once. #76's threshold and rule are fixed.

## Scoring rule (unchanged from #76)

- Decode with macOS `afconvert` to 16 kHz mono 16-bit, scaled to −1..1, no level change.
- YAMNet windows of 15,600 samples (0.975 s), hop 7,680 (0.48 s); zeros pad the end.
- **Qualifying window:** the highest of Meow, Purr, Hiss and Caterwaul exceeds **0.1**.
- **Named class:** the highest mean score over qualifying windows. No qualifying window gives **"none"**. Exact ties go to the earlier class in Meow, Purr, Hiss, Caterwaul; tie-decided clips are counted.
- Reused unchanged from [`experiments/yamnet_cat_labels.py`](../../experiments/yamnet_cat_labels.py): `decode`, `Yamnet`, `windows`, `predict`, `kappa`, `accuracy`, `bootstrap`, `verdict`.

## Comparison, metric and decision

- **Comparison:** the listener label (Meow or Purr) against YAMNet's named class (Meow, Purr, Hiss, Caterwaul or none). Hiss, Caterwaul and none count as disagreement.
- **Baseline:** always "Meow" (the majority), kappa 0. I report accuracy and macro recall beside YAMNet's: 0.648 and 0.5.
- **Primary metric:** unweighted Cohen's kappa over the drawn clips.
- **Interval:** 95% percentile interval over 2,000 uploader bootstrap resamples, **seed 20261223**, passed explicitly (#76's default seed is 20261222; #109 slipped on this).
- **Decision (#76's rule, unchanged):**
  - fewer than 20 clips or 10 uploaders: inconclusive;
  - kappa at least 0.4 and lower bound above 0: **supported within scope**;
  - upper bound below 0.4: **contradicted (falsifier met)**;
  - otherwise (kappa below 0.4 with the interval reaching 0.4, or a lower bound at or below 0): **inconclusive, falsifier met**.
- **Falsifier:** kappa below 0.4, or an interval that includes 0.
- **Forecast:** kappa about 0.5. Meow recall above Purr recall.
- **What follows:** only "supported" clears Meow against Purr as vocal event labels on clean Freesound-type recordings that hold one of the two. #85's specificity failure stays a separate gate for Q23.
- **Stop rules:** if more than 10% of the 227 primary clips are unavailable, fail the CRC or fail to decode, no verdict is given and the run is reported blocked. No rerun to improve a score. Budget: under 1 GB of audio, under 10 minutes of YAMNet.

## Secondary and robustness (named now; none can change the verdict)

All on the primary draw unless stated. Each reports kappa with the same uploader bootstrap and seed.

1. **One clip per uploader:** each uploader's lowest-numbered drawn clip.
2. **Dev versus eval part.**
3. **PP-rated labels only:** the Meow or Purr label was rated "present and predominant" and never "present but not predominant".
4. **NC and Sampling+ added:** a separate draw on the same rule with all four licences: 289 clips from 203 uploaders (186 Meow, 103 Purr).
5. **S11 uploaders excluded:** also drop every clip of the uploaders of the 24 S11 IDs.
6. **Thresholds 0.05 and 0.2, and the window vote rule** (as #76).
7. **Largest uploader left out; covered clips only** (as #76).
8. **Generic Cat class:** share of clips where YAMNet's Cat class exceeds 0.1 in any window, and that share among clips named "none".
9. **Recall intervals** for Meow and Purr over the same bootstrap.

## Descriptive arms (no verdict)

Same licence, S11, rip and draw rules. Reported as named-class counts, the share named Meow or Purr, and the generic Cat share.

- **Meow and Purr both labelled:** 15 clips, 13 uploaders.
- **Hiss only:** 8 clips, 4 uploaders. A specificity check as in #85: how often Meow or Purr is named.
- **Cat with no call label:** 44 clips, 31 uploaders. How often Meow or Purr is named.

## Independence

- Different recordings and labellers from #76 (iNaturalist S121, uploader-named calls), #85 (Kappel S120 excerpts) and #109 (S11 wild list). The S11 Freesound IDs inside FSD50K are removed here.
- Labels are FSD50K's listener-checked AudioSet classes, not uploader text.
- Not a duplicate of #112 (other thread). #112 asks whether YAMNet tells dog barks from growls. It used FSD50K cat clips only for dog-class false alarms. Many of the same cat recordings appear here, but this test scores YAMNet's cat classes.
- A search of all PRs and remote branches on 2026-12-23 found no PR or branch asking this question on FSD50K cats.

## Results

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-76; parents #76, #85 and #109. Plan commit: this commit. PR: draft, opened after this push.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as track owner, data steward, analyst and first self-checker. The roles overlap in one agent. An independent checker agent replays the PR afterwards.
- Output from each role and unresolved responsibility: data steward, the terms and eligibility above; analyst, the run and records after this commit.
- Independent replay or self-check: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
