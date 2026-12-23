# Run: do YAMNet's Meow and Purr classes agree with FSD50K's listener-checked cat labels?

> **On hold for source review.** The [independent replay](https://github.com/lazarevtill/pets2human/pull/114#issuecomment-8012565571) passed on 2026-12-23. The primary draw used 115 CC0 and 112 CC BY clips.
> The separate historical sensitivity included 48 BY-NC and 14 Sampling+ clips. Its source basis remains
> unresolved. The frozen plan and historical estimates below record the attempt. They do not authorize reuse.

- Original statistical verdict: **supported within scope.** Kappa **0.733 (95% interval 0.645 to 0.823)** on 227 FSD50K clips from 160 uploaders (147 Meow, 80 Purr), against 0 for the majority baseline. All 11 named robustness checks keep kappa between 0.63 and 0.89, every lower bound above 0.54. **Specificity is not shown:** YAMNet also named Meow or Purr on 32 of 44 cat clips with no call label and on 3 of 8 hiss clips. **Clip length alone reaches kappa 0.427** (exploratory, after the independent check). YAMNet keeps its agreement within length thirds above 2.1 s, but not on the shortest clips, which are almost all meows. Plan frozen in `aadfb52`, code in `abfb325`, scored once. [Results](#results-scored-once-2026-12-23); [changes after independent check](#changes-after-independent-check-2026-12-24)
- The plan below is unchanged from `aadfb52`. The source hold and reproduction safeguards were added after scoring. The length rival was added after the independent check.
- Species and scope: domestic cats. Sound-event labels only: which call a clip holds. Freesound clips in FSD50K 1.0 whose labels human listeners checked. No situation, recipient behaviour or intent. Nothing here says what a call means.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An independent checker agent replayed the PR on 2026-12-23 ([pass](https://github.com/lazarevtill/pets2human/pull/114#issuecomment-8012565571)).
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

## Results (scored once, 2026-12-23)

Run on code `abfb325`. Aggregates in [the JSON](2026-12-23-t76-yamnet-fsd50k-cats.json).

**Inputs.** All 361 drawn clips (all arms) matched the CRC-32 of the official archive. 361 decoded and were tagged. The 227 primary clips hold 33.6 minutes of sound. No primary clip was lost, so the 10% stop rule did not apply.

**Primary.**

| | YAMNet, #76's rule | Majority baseline (always Meow) |
| --- | --- | --- |
| Kappa (95% uploader interval) | **0.733 (0.645 to 0.823)** | 0 |
| Accuracy | 0.855 (0.802 to 0.907) | 0.648 |
| Macro recall | 0.876 | 0.5 |
| Meow recall | 0.803 (0.730 to 0.874), 118 of 147 | 1 |
| Purr recall | 0.950 (0.899 to 0.989), 76 of 80 | 0 |
| Coverage (a call class over 0.1) | 0.903 | 1 |

- Confusion. Listener Meow: named Meow 118, Purr 1, Caterwaul 10, none 18. Listener Purr: Purr 76, none 4. Hiss was never named.
- **Verdict under #76's rule: supported within scope.** Kappa is at least 0.4 and the lower bound is above 0; the whole interval is above 0.4.
- **Forecast missed on both points.** Kappa was higher than the forecast 0.5. Purr recall was higher than Meow recall, not lower.
- 5 clips were decided by an exact tie (see the exploratory checks).
- YAMNet's generic Cat class passed 0.1 on 208 of 227 clips (0.916), and on 6 of the 22 clips named "none".

**Robustness (named in the plan; none can change the verdict).**

| Check | Clips | Uploaders | Kappa (95% interval) | Meow recall | Purr recall |
| --- | --- | --- | --- | --- | --- |
| One clip per uploader | 160 | 160 | 0.783 (0.700 to 0.868) | 0.842 | 0.938 |
| Development part | 141 | 83 | 0.716 (0.595 to 0.842) | 0.783 | 0.959 |
| Evaluation part | 86 | 77 | 0.762 (0.635 to 0.882) | 0.836 | 0.935 |
| PP-rated label only | 153 | 107 | 0.732 (0.619 to 0.845) | 0.786 | 1.000 |
| Historical: NC and Sampling+ added (own draw; on hold, disabled in `22d2b3f`) | 289 | 203 | 0.723 (0.644 to 0.806) | 0.801 | 0.932 |
| S11 uploaders also excluded | 220 | 156 | 0.734 (0.648 to 0.824) | 0.801 | 0.949 |
| Threshold 0.05 | 227 | 160 | 0.768 (0.679 to 0.855) | 0.823 | 0.975 |
| Threshold 0.2 | 227 | 160 | 0.626 (0.543 to 0.714) | 0.714 | 0.900 |
| Window vote | 227 | 160 | 0.746 (0.661 to 0.829) | 0.816 | 0.950 |
| Largest uploader left out | 222 | 159 | 0.728 (0.639 to 0.818) | 0.797 | 0.949 |
| Covered clips only | 205 | 153 | 0.892 (0.812 to 0.959) | 0.915 | 1.000 |

- No check moves the lower bound below 0.54. The weakest is threshold 0.2, where more meows fall to "none".
- The S11 side audit (counts only, seen before the plan): for all 24 S11 Freesound IDs inside FSD50K, S11's licence column and FSD50K's recorded licence name the same family (CC0 14, CC BY 8, CC BY-NC 2). This says the S11 column matched Freesound's own record at release time for these 24. It does not by itself admit #109's declined previews, which are different files.

**Descriptive arms (no verdict).**

| Arm | Clips | Uploaders | Named by YAMNet | Meow or Purr named (95% uploader interval) |
| --- | --- | --- | --- | --- |
| Meow and Purr both labelled | 15 | 13 | Purr 12, Meow 1, Caterwaul 1, none 1 | 13 (0.87, 0.71 to 1.00) |
| Hiss only | 8 | 4 | none 5, Meow 3 | 3 (0.38, 0.00 to 1.00) |
| Cat, no call label | 44 | 31 | Meow 28, Purr 4, Caterwaul 1, none 11 | 32 (0.73, 0.55 to 0.86) |

- Clips with both labels are mostly named Purr.
- **Specificity is not shown.** On cat clips without a Meow or Purr label, YAMNet named one of the two on most clips. These clips are all but one from the development part, whose labels were checked for presence, not exhaustively. So some may hold unlabelled meows. The arms are small and were not built to decide this.

**Exploratory checks (chosen after the score was seen; cannot change the verdict).**

- **Ties the other way.** If each of the 5 tie-decided clips went to the later tied class, kappa is 0.700 (0.612 to 0.791) and Meow recall 0.769.
- **Call words in the clip text** (title, description and tags, #76's word patterns, counts only). Of the 44 no-call clips, 15 name a meow or purr in their text. YAMNet named Meow or Purr on 12 of those 15 and on 20 of the other 29. Of the 8 hiss clips, none names a meow or purr, and YAMNet named Meow on 3. So part of the no-call result looks like missing labels and part looks like false names. Text silence does not prove there is no meow.

**Self-check (second route, same data).** [`yamnet_fsd50k_cats_check.py`](../../experiments/yamnet_fsd50k_cats_check.py) re-implements the naming rule, uses scikit-learn's `cohen_kappa_score` and its own uploader bootstrap. Kappa 0.7327 and the confusion table match exactly. Its interval with seed 1 is 0.640 to 0.822. The pool counts also match a separate metadata count made before the plan.

## Controls and confounds

- **Majority baseline:** kappa 0, accuracy 0.648. YAMNet's accuracy is 0.21 higher and its kappa interval is far from 0.
- **Uploader as unit:** one clip per uploader gives 0.783. Many clips from one uploader do not drive the result.
- **Label strength and part:** PP-only labels and the exhaustively labelled evaluation part give the same kappa.
- **Historical licence arm, on hold.** Its kappa was 0.723 versus 0.733 for the primary draw.
- **Overlap with #109:** S11 IDs and S11 uploaders removed; kappa unchanged.
- **Remaining confounds:**
  - FSD50K's candidate labels came partly from uploader tags mapped to the AudioSet ontology, then listeners checked them. YAMNet was trained on AudioSet with the same class definitions. Agreement on the ontology's own terms is expected to be higher than on free text (#76, #109).
  - The clips were picked because they hold one labelled call. This is not a stream with mixed or absent calls.
  - Purr clips may differ from meow clips in length and recording style, which can help any tagger. After the independent check, length alone gave kappa 0.427. See [changes after independent check](#changes-after-independent-check-2026-12-24).
  - An uploader is not a cat. The number of cats is unknown.
  - The rip regex is a crude screen. Seven clips were removed; other rips may remain.

## Conclusion

- On FSD50K Freesound clips that listeners labelled as a meow or a purr, YAMNet's Meow and Purr classes agree with the label: kappa 0.733 (0.645 to 0.823), 160 uploaders, under #76's rule with no tuning. This **supports #76's weak result** on a five times larger, independent sample, and clears Meow against Purr as vocal event names **for clean clips that hold one of the two**.
- Qualification added after the independent check (exploratory). Clip length alone reaches kappa 0.427 (0.294 to 0.548) on the same clips, so the majority baseline is a weak comparison. YAMNet still agrees within length thirds above 2.1 s (kappa 0.82 and 0.92). On the shortest third (up to 2.1 s, 72 meows and 4 purrs) its kappa is 0.19 (0.00 to 0.39), and 15 of the 18 meows it named "none" are there. So the claim holds for clips longer than about 2 s. It is weak for the shortest meows.
- It does **not** clear the classes as detectors. On cat clips without a call label and on hisses, Meow or Purr were often named. With #85, specificity stays the open gate for Q23.
- This is a check of a tool's labels. It says nothing about what a meow or a purr means.

**Evidence strength:** moderate for the narrow claim. Independent recordings and labellers, 160 uploaders, a frozen rule, one scoring run, 11 robustness checks, an exact self-check and an independent replay that matched every number. The useful comparison is 0.733 against 0.427 for clip length alone, not against the majority baseline. Limited by the label ontology shared with YAMNet's training, by the clean, preselected clips and by the length thirds being chosen after the score.

## Limits

- Clean single-call clips from Freesound. Home recordings with noise, speech or several calls may behave differently.
- Specificity not shown (see the descriptive arms). Development-part labels are not exhaustive.
- Licences come from the release-time record by Freesound's operator. They were not re-checked on today's Freesound pages.
- No one in this project listened to the clips. Label quality is FSD50K's.
- The forecast was wrong on both points, so the prior expectation was poorly calibrated.
- Clip length alone reaches kappa 0.427. On clips up to 2.1 s, almost all meows, YAMNet's agreement is weak (0.19). This was found after the score and rests on the checker's per-clip names, which were deleted.

## One next discriminating test

**Meow and Purr false names on exhaustively labelled clips.** In FSD50K's evaluation part, every label is complete. Take eval clips that carry no Meow and no Purr label: other animals, domestic sounds and human voice, uploaders as units. Freeze a bar before scoring, for example: Meow or Purr named on more than 5% of uploaders' clips under #76's rule. Passing would clear the two classes as detectors on clean clips for Q23. Failing would keep Q23 blocked, with the false-name rate measured. Report it by clip length too, since short clips behaved differently here.

## Reproduction

**Maintainer check, 2026-12-23.** Using NumPy 2.4.6 and the pinned S412 ground truth, metadata and S11 list,
the maintainer independently reproduced the selection from metadata only. The four retained draws have
227 primary and 67 descriptive clips. Their canonical manifest digest covers group membership, uploaders,
parts, licences and predominant labels. The historical fifth draw brought in another 67 clips, including
five CC0 or BY clips outside the primary draw. It is disabled pending review. The text screen can miss
copied material. A recorded licence and a matching checksum alone cannot establish creator rights.

Use a new private folder. For the metadata check, run only the setup and `select` steps below. The remaining
steps require clearance for the exact copies. The harness checks the draw before acquisition and decoding,
checks the official CRC at fetch, and checks the local file digest again before decoding. It rejects the
old mixed manifest. Do not repeat the historical acquisition. No sound was used for the maintainer check.

From a clean worktree at this PR's head, with the S412 metadata zips unpacked into `FSD_DIR` (digests above), S11's list at `WILD_CSV`, S65 in `YAMNET_DIR` and a private folder `PRIVATE_DIR`:

```
uv venv --python 3.13 venv && VIRTUAL_ENV=venv uv pip install -r experiments/yamnet_cat_labels_requirements.txt
venv/bin/python -m experiments.yamnet_fsd50k_cats select FSD_DIR WILD_CSV PRIVATE_DIR OUT_JSON
venv/bin/python -m experiments.yamnet_fsd50k_cats fetch PRIVATE_DIR OUT_JSON
venv/bin/python -m experiments.yamnet_fsd50k_cats listen YAMNET_DIR PRIVATE_DIR
venv/bin/python -m experiments.yamnet_fsd50k_cats score PRIVATE_DIR OUT_JSON
venv/bin/python -m experiments.yamnet_fsd50k_cats explore FSD_DIR PRIVATE_DIR OUT_JSON
venv/bin/python -m experiments.yamnet_fsd50k_cats length PRIVATE_DIR OUT_JSON   # after the check; needs only select
python -I experiments/yamnet_fsd50k_cats_check.py PRIVATE_DIR   # needs numpy and scikit-learn
```

`length` needs only the `select` output. It reads two central directories of about 4.0 and 1.0 MB from Zenodo by HTTP range and fetches no audio. The loop's cache paths: `FSD_DIR` from `work/cache/fsd50k-meta/`, `WILD_CSV` = `work/cache/S11/wild_labels.csv`, `YAMNET_DIR` = `work/cache/S65/`. `select` is deterministic and must reproduce the draw counts above. The original 361-clip fetch needed about 271 MB. YAMNet took about 7 minutes on two threads.

## Deviations from the plan

- Before scoring, a guard was added so that an empty subset returns a count instead of failing. It did not trigger.
- After scoring, the `explore` step and the self-check script were added. Both are labelled above. Nothing in the plan changed.
- After the independent check, the `length` step was added. See below.

## Changes after independent check (2026-12-24)

The [independent check](https://github.com/lazarevtill/pets2human/pull/114#issuecomment-8012565571) replayed `b682ed9` and passed. Every primary, robustness, descriptive and exploratory number matched. It had three minor findings. The frozen plan, the primary score and the verdict did not change. No audio was fetched or scored for these changes, as the maintainer asked.

**1. Clip length is a stronger rival than the majority baseline (exploratory).**

- Purr clips are much longer than meow clips: median 14.0 s against 2.2 s, pooled 6.1 s.
- The checker's rule uses length alone: Purr if a clip is longer than the pooled median, else Meow. It reaches kappa **0.427 (0.294 to 0.548)**, accuracy 0.714, Meow recall 0.667 and Purr recall 0.800. That alone passes #76's bar. So the majority baseline (kappa 0) is a weak comparison. The useful comparison is 0.733 for YAMNet against 0.427 for length.
- I reproduced the length numbers without audio. The new `length` step reads each clip's size from the central directory of the official Zenodo archive and turns bytes into seconds. It makes two small HTTP range reads per part and fetches no file data. The sizes give 2,016.9 s for the 227 primary clips, against 2,016.8 s from the decoded files. Kappa, interval, medians, cut points and third counts match the checker.
- Thirds of the pooled lengths, cut at 2.1 s and 12.1 s:

| Third | Clips (Meow, Purr) | Uploaders | Length alone, kappa | YAMNet, kappa (checker) |
| --- | --- | --- | --- | --- |
| Up to 2.1 s | 76 (72, 4) | 46 | 0 | 0.19 (0.00 to 0.39); Meow recall 0.69 |
| 2.1 to 12.1 s | 75 (48, 27) | 62 | 0.09 | 0.82 (0.68 to 0.94) |
| Over 12.1 s | 76 (27, 49) | 64 | 0 | 0.92 (0.82 to 1.00) |

- The YAMNet column is the checker's. I could not recompute it, because the per-clip scores were deleted after the run and new media access is on hold. The checker also found that 15 of the 18 meows named "none" are in the shortest third. Meow recall was 0.70 on meow clips up to the meow median length and 0.90 on longer ones.
- So the agreement is not a length artefact on clips above about 2 s. On the shortest clips, almost all meows, YAMNet misses more. The status line, conclusion, evidence strength, limits, LOG, DISCOVERY and README rows now carry this limit.
- The thirds were chosen after the score was seen. They cannot change the verdict.

**2. The historical NC and Sampling+ arm.**

- The plan named this arm as robustness check 4. Its 48 BY-NC and 14 Sampling+ clips were fetched by 22:04 CET and tagged by 22:21 CET with the rest.
- At 22:52 CET the maintainer asked to keep this arm disabled. The results commit `b682ed9` (22:56 CET) still reported it as an ordinary robustness row. It should have been marked on hold.
- Maintainer commit `22d2b3f` (23:23 CET) disabled the arm in the code, pinned the CC0 and BY draw by a digest and labelled the arm's result historical. This revision labels the robustness row the same way. A note in the JSON marks the `with_nc_and_sampling_plus` entries as historical and on hold.
- The verdict does not depend on this arm. Its result (kappa 0.723) stays in the record as history, not as a permitted use.

**3. Checker disclosure.**

- The checker followed the `b682ed9` reproduction command between 23:05 and 23:10 CET, before `22d2b3f` was pushed. So the replay also fetched and tagged the 62 NC and Sampling+ clips.
- The checker deleted all 361 clips and its per-clip scores after the check. It did not fetch or score anything at `22d2b3f`. My own clips and per-clip scores were deleted earlier.

**Reruns at this revision.**

- `select` in a fresh private folder passes the pinned draw digest: 294 clips in the same four draws (227 primary; 15, 8 and 44 descriptive).
- `length` as above. Its two central-directory digests are in the JSON.
- Module tests: 8 pass, including a new one for the central-directory reader with plain and ZIP64 end records. Full suite: 696 tests pass, 2 skipped.
- `fetch`, `listen`, `score`, `explore` and the self-check were not rerun. They need the clips, and media access stays on hold.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-76; parents [#76](https://github.com/lazarevtill/pets2human/pull/76), [#85](https://github.com/lazarevtill/pets2human/pull/85) and [#109](https://github.com/lazarevtill/pets2human/pull/109). Plan commit `aadfb52`; code `abfb325`; [PR #114](https://github.com/lazarevtill/pets2human/pull/114).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as track owner, data steward, analyst and first self-checker. The roles overlap in one agent. An independent checker agent replayed the PR on 2026-12-23 ([pass](https://github.com/lazarevtill/pets2human/pull/114#issuecomment-8012565571)).
- Output from each role and unresolved responsibility: data steward, the terms, rip screen, S11 deduplication and side audit; analyst, one scoring run, robustness, exploratory checks and records; self-checker, the second route above. Open: the maintainer's source review of the exact copies, and the S412 row shared with #110 and #112 for the maintainer.
- Independent replay or self-check: self-check by a second route on the same data, matching exactly. [Independent replay](https://github.com/lazarevtill/pets2human/pull/114#issuecomment-8012565571) by a checker agent from a fresh worktree: pass, every number matched. Neither is an independent person or a replication on new groups.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md) and [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md), PR #114 rows. Proposed impact: qualifies #76 (supports Meow against Purr naming on clean clips longer than about 2 s; specificity still open). A sentence is added to the README's "Detect a vocal event reliably" row.
