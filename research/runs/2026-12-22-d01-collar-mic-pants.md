# Run: does the dog's collar microphone recover pant time and single breaths better than the room microphone?

> **Correction, 2026-12-23 ([PR #111](https://github.com/lazarevtill/pets2human/pull/111)): this run was not a clean test of a collar microphone.** The release names
> the `M1` files as the collar recordings. The [audit](2026-12-23-d01-same-recording-audit.md) found evidence of a mix in the 14 dogs with both comparison tracks.
> For three dogs only one comparison track is available. Read "collar" as the released `M1` file. The physical source of `M3` remains uncertain.

**Short answer: not answered.** The frozen rule for locating each session in the collar recording accepted only
8 of 24 sessions, so 3 of 13 dogs could be scored and the plan's minimum of 6 was not met. On those 3 dogs the
collar minus room difference on the chance-corrected pant-time score was small (+0.013, collar higher for 2 of 3
dogs), far below the 0.10 bar, and neither microphone beat its own shifted copy. A different alignment feature,
checked afterwards without labels, places all 24 sessions. No outcome of the 10 dropped dogs was output or
inspected, so they can carry a new frozen test.

- Status: **inconclusive (too few aligned dogs)**: the frozen alignment rule admitted 3 of 13 dogs, below the
  planned minimum of 6 (plan frozen in `ac4a697`, code in `25471c3` and `93fbe12` before scoring, scored once)
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; checker: a second Claude agent (Opus 5.5), not blind, see the handoffs
- Repository base `49cad9a7882c3c2ee8ba4e6ee66ad416f85c23daa8c9d1be866125520f946be7`, date 2026-12-22.
  Scored at `93fbe12fb0a503229abb7e25a23c58517b2e50e93948addb920c76af2e784dc7` with Python 3.13.13, NumPy 2.2.6,
  SciPy 1.15.3, SoundFile 0.13.1. [Aggregate output](2026-12-22-d01-collar-mic-pants.json)
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
  release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the readme reports caregiver
  consent for public sharing and reuse. Local analysis with credit; only aggregates published

## Plan

**Question.** D01's energy rules found almost no reviewed pants ([17 of 857 at 100 ms](2026-12-21-d01-pant-boundaries.md)),
although the first annotation pass found [221](2026-12-21-d01-annotation-agreement.md). One untested explanation is
distance: the session audio used for annotation comes from a room microphone (a shotgun aimed at the play area, or
a ceiling cardioid), so a pant competes with the caregiver's voice, footsteps and toys. The release also contains,
for every dog, a RØDE Wireless GO II clip-on microphone that the [data paper](https://doi.org/10.1038/s41597-026-09095-x)
says was attached to the dog's collar (`M1` in `02 Raw recordings.zip`). **On the same frames, does the D01
broadband energy rule recover reviewed pant time better from the collar microphone than from the room microphone?**
Second, **are single breaths periodic enough in the collar audio to be counted inside a pant bout?**

**Why it matters for the translator.** If distance is what made the energy detectors fail, a dog-worn microphone is
the cheapest fix and D01 should be rerun on collar audio. If not, the next detector must change the method, not the
microphone. If single breaths show up on the collar, D01 can treat a breath as the unit; if not, the bout stays the unit.

**Claim under test.** Collar audio raises the chance-corrected pant-time score of the unchanged D01 detector by at
least 0.10 over room audio on the same dogs, frames and annotations.

**Labels and meaning.** The reference is the expert-reviewed SecondLayer `calls`/`Pant` intervals (an observed sound
event, usually a bout of several breaths). `noise`/`Human` intervals mark human vocal sounds. The reviewer listened to
the room microphone, not the collar. No situation, intent or meaning is inferred.

### Inputs (all outside Git)

| Release file | Use | Checksum |
| --- | --- | --- |
| `02 Raw recordings.zip` (43,391,278,265 bytes) | Only the `M1` (collar) WAV members of the frozen dogs, fetched by HTTP range reads of the central directory and member data | Archive MD5 `6af8991ffedefe4b01b73c0084b5da40` (publisher); each member's CRC-32 from the central directory is verified on the decompressed bytes |
| `03 Play session recordings.zip` | Room-microphone session audio | MD5 `655f4ea80ebdc1c2cd5ac0c7eee4b5d3` (verified on the local copy) |
| `04 Annotations.zip` | SecondLayer tables (reference); FirstLayer not used | MD5 `d6905fd9a6db21afa96b91a3d58a311d` (verified) |
| `05 Metadata.csv` | Dog, session and date keys | MD5 `21081dc58e2d158512462b768ec0b2e7` (verified) |
| `07 Readme.txt` | Terms, microphone roles | MD5 `6b4e5ef1655379419db3ac5448d61687` (verified) |

The whole raw archive cannot be MD5-checked without downloading 43 GB; the per-member CRC-32 is the integrity check.
Files 03, 04, 05 and 07 are admitted with D01's unchanged `experiments.d01.inputs.audit` (checksums, session keys,
one date per dog, valid times, duplicate and reused-audio screen, expected split counts).

### Eligibility and dog list (frozen here, before any M1 download)

- Order dogs by D01's date allocation: sorted unique recording dates shuffled with `random.Random(20261221)`;
  the seven reserved dates first (in shuffled order), then the four explored dates; dogs by number within a date.
  Take dogs in that order up to **13 dogs**, adding a dog only while the decompressed M1 bytes stay **≤ 1.8 GB**.
- Result, computed from the public central directory and metadata only: **all 12 reserved dogs plus the first
  explored dog; 13 dogs, 8 dates, 24 sessions, 942 reviewed pants, 395 Human intervals**; 13 M1 members,
  715,998,108 compressed and 1,596,935,932 decompressed bytes. The ordered list of dog codes stays private; its SHA-256
  (comma-joined `P-xx` codes) is `a7fd1a40fb420f07429bef82ba878217b1d725ddf2f04c81813e242e4872d978` and the script
  refuses to run on any other list.
- Every dog has exactly one M1 member. The 22 reserved sessions use the shotgun as room microphone, the explored dog's two sessions
  the ceiling cardioid (stereo, channels averaged as in D01).

### Alignment (no annotations used)

The session WAV is a cut of a room-microphone recording, so each session is located in the dog's M1 file:

1. 20 ms RMS envelopes (non-overlapping 960-sample frames) of M1 channel 0 and of the session (channels averaged).
   Subtract each envelope's mean; full cross-correlation (FFT). The lag with the highest value is the offset.
2. **Accept** a session if the best value is at least **2×** the highest value at any lag more than **1 s** (50 frames)
   from the best lag. If any session of a dog fails, **drop the dog** and report how many were dropped.
3. M1 is resampled to the session rate if the rates differ (both are 48 kHz in the headers).
4. Both microphones are scored on the stretch of the session that the aligned M1 file covers. If that stretch is
   **under 90%** of a session, drop the dog. (One M1 header gives a shorter duration than the listed session length.)

### Detector (unchanged)

`experiments.d01.score.masks` (first output: broadband, top 20% of 20 ms frames by energy in the scored stretch, ties
earlier first) and `experiments.d01.score.intervals` (bridge gaps of ≤ 2 frames, drop runs < 3 frames), imported
unchanged and applied separately to each microphone over the identical stretch. No fitted parameters.

### Primary metric, comparison and uncertainty

- Frame-level pant time on the 20 ms grid of the scored stretch. A reference frame is positive when its midpoint lies
  inside a reviewed Pant interval. A detector frame is positive when it lies inside a detected interval.
- Per dog and microphone, pool TP, FP and FN over the dog's sessions; F1 = 2TP / (2TP + FP + FN).
  **F1_shift**: the same detector frame mask circularly shifted by half the stretch (`np.roll`, length // 2), rescored.
- **Score = (F1 − F1_shift) / (1 − F1_shift)**; 0 at the shifted level, 1 for perfect agreement.
- **Primary statistic: mean over dogs of (collar score − room score).** 95% percentile interval from **10,000**
  resamples of whole recording dates with replacement (dog-weighted mean within each draw), NumPy
  `default_rng(20261221)`, as in D01. Eight dates make this descriptive.

### Decision rule and falsifier (primary)

| Outcome | Verdict |
| --- | --- |
| Lower bound > 0 **and** mean ≥ 0.10 | **Supported**: distance limited the energy detector; rerun D01 on collar audio |
| Upper bound < 0.10 | **Contradicted**: distance is not what made the energy detector fail |
| Anything else | **Inconclusive** |

The editor's brief read "contradicted if the interval includes 0 or the mean is < 0.1 with an upper bound < 0.1";
I read the qualifier as applying to both clauses, so an upper bound below 0.10 is required for "contradicted".
My expectation is that the collar helps; the falsifier is an upper bound below 0.10.

### Secondary analyses (frozen; reported, not part of the primary verdict)

**(a) D01 boundary F1.** Per microphone, D01's one-to-one matching with both edges within 100 ms
(`experiments.d01.score.counts`, including its recount), references restricted to pants wholly inside the scored
stretch, detector intervals mapped to session time. Pooled per dog; mean dog F1 per microphone and the paired
difference (collar − room) with the same date interval.

**(b) Single breaths.** For each microphone: 4th-order Butterworth band-pass 2–8 kHz (zero-phase, `sosfiltfilt`),
envelope = RMS over 10 ms frames. Windows of 1.5 s (150 envelope frames):
- *pant windows*: tiled from the start of each reviewed Pant interval, non-overlapping, wholly inside it and inside
  the stretch;
- *unannotated windows*: a 1.5 s grid from the start of the stretch, keeping windows that overlap no SecondLayer
  interval of any tier or label.

Per window, subtract the mean and compute the normalized autocorrelation r(k) = Σ x_t x_{t+k} / Σ x_t²; its value is
the highest **local maximum** of r(k) at lags 0.10–0.50 s (k = 10–50 frames, neighbours k ± 1 evaluated); a window
with no local maximum there gets −1. Threshold per microphone and dog: the **95th percentile** (NumPy linear) of its
unannotated windows; a pant window **passes** if its value is above the threshold. A dog enters (b) if it has at
least one pant window and at least 20 unannotated windows.
Report per microphone the mean over dogs of the share of passing pant windows, its date interval, the paired
difference (collar − room) with its date interval, the number of dogs with collar share ≥ 50%, and the median breath
rate (1 / lag of the chosen peak) among passing windows, pooled and as the median of dog medians.

| Outcome (b) | Reading |
| --- | --- |
| Collar share ≥ 50% in more than half of the dogs, mean difference ≥ 0.20 and its lower bound > 0 | Single breaths are recoverable from the collar |
| Upper bound of the mean collar share < 0.25 | Not recoverable here; D01 should keep the bout as its unit |
| Anything else | Inconclusive |

**(c) Handling and collar-rub rival.** Rerun the primary score and (b) after excluding 20 ms frames (primary) and
windows (b) within 1 s of any Human interval (midpoint within the padded interval for frames; any overlap for
windows). Detector outputs and rankings are not recomputed. Report the same statistics.

**Also reported:** alignment counts and peak-ratio range; coverage; mean F1, F1_shift and score per microphone;
the leave-one-date-out range of the primary mean; the number of dogs where the collar scored higher; per-dog paired
differences in sorted order without identifiers.

### Rival explanations

| Rival | What it predicts | Check |
| --- | --- | --- |
| The reviewer annotated from the room microphone, so pants heard only on the collar count as false positives | Penalizes the collar; a "contradicted" result is then weaker | Stated limit; FirstLayer not used |
| Collar rubbing, scratching and handling are loud on the collar and not pants | Collar gain disappears or reverses near people | (c) |
| The caregiver's voice dominates the room audio | Room improves when human stretches are removed | (c) |
| The detector ranks whole-session energy, so any louder sound source wins | Both microphones near the shifted level | Score subtracts the shift control |
| Misalignment | Collar near the shifted level | 2× peak rule; aligned frames on the same grid |

### Data already inspected (honest list)

- Metadata and archive structure: the raw archive's central directory (member names, sizes, CRC-32, compression), and
  the 13 frozen M1 WAV headers (PCM, 2 channels, 48 kHz, 16-bit; one 32-bit), read by range requests to set the size
  cap and the coverage rule. An earlier format check by the editor (not by me) reported duplicate stereo channels and
  the same duration as M2. No M1 audio samples were decoded or listened to.
- Counts per session in the SecondLayer tables (pants, Human intervals, all intervals) for the 13 dogs.
- Earlier work on these dogs: D01's detector results on the room audio of the 12 reserved dogs (17 of 857 matched;
  per-dog results published), the annotation agreement run, and T-11's room-microphone periodicity exploration on the
  explored dogs (0–13% of 1.5 s pant windows passed a 5% threshold), which includes the 13th dog. The (b) method
  follows that exploration, so a low room share is foreseeable. **No collar audio has been examined.**

### Stop rule and budget

One scoring pass, single process, CPU, about 15 minutes; M1 download ≤ 1.8 GB into a new empty private folder,
deleted after scoring. No tuning, no second pass with changed settings. If the alignment drops so many dogs that
fewer than 6 dogs or 4 dates remain, report the primary as **inconclusive (too few aligned dogs)**. Exploratory
analyses after scoring, if any, are labelled as such.

## Results · 2026-12-22

### Alignment, the blocking step

| Envelope (20 ms RMS) | Sessions accepted (of 24) | Dogs with every session accepted (of 13) | Median peak ratio | Lag within 1 frame of the onset lag |
| --- | ---: | ---: | ---: | ---: |
| **Linear, mean removed (frozen)** | **8** | **3** | **1.55** | 11 |
| Log, exploratory | 21 | 10 | 2.95 | 24 |
| Onset (rises of the log envelope), exploratory | 24 | 13 | 16.6 | 24 |

The frozen rule needs the best cross-correlation peak to be at least twice the best peak more than 1 s away.
With linear envelopes the peak ratio had a minimum of 1.04 and a median of 1.55, so 16 sessions failed and 10
dogs were dropped. The 3 remaining dogs come from 3 dates, with 4 sessions and 218 reviewed pants. The lowest
coverage, 34% of a session, belonged to a rejected session: the 8 sessions that passed the 2× rule (24 − 16 in
`scored_once`) are the 8 that also passed the 90% coverage rule in the alignment check. *Not in the committed
JSON and not produced by a committed command:* the peak-ratio maximum (7.84) and the split of the 3 kept dogs
(two reserved dogs and the explored dog). Scratch checks by the author and by the checker, outside the
repository, both gave these values.

*Exploratory, after scoring, alignment only (no pant labels, no detector output), with no ground-truth lag:* in
all 8 sessions the frozen rule accepted, its lag was within one 20 ms frame of the onset lag. In 13 of the 16 it
rejected, its best lag was elsewhere, so the 2× rule refused lags that disagree with the onset lag. Log and onset
envelopes gave lags within one frame of each other in all 24 sessions. Both come from the same RMS envelope, so
this agreement is not independent validation. A likely reason, not tested here, is that long loud stretches such
as speech and handling dominate linear energy and broaden the correlation peak. This points to the alignment
feature rather than the data as the limit, but it does not prove it, and it does not show what the collar would
score on the dropped dogs.

### Primary: pant-time score on the 3 aligned dogs (descriptive)

| Microphone | Mean dog F1 | Mean dog F1, shifted half a session | Mean score (F1 − shift) / (1 − shift) | Frames TP / FP / FN |
| --- | ---: | ---: | ---: | --- |
| Room | 0.241 | 0.316 | −0.108 | 8,509 / 5,584 / 42,331 |
| Collar | 0.248 | 0.315 | −0.095 | 8,677 / 5,443 / 42,163 |

- **Collar minus room: +0.013**, 95% date interval −0.001 to +0.032 (3 dates), leave-one-date-out +0.003 to
  +0.020; the collar was higher for 2 of 3 dogs. Per dog: −0.001, +0.008, +0.032.
- **Verdict under the frozen rule: inconclusive (too few aligned dogs).** With 3 dogs and 3 dates the interval
  has almost no meaning. The supported bar (mean ≥ 0.10 with lower bound > 0) was not met, and the upper bound is
  below 0.10, so if these three dogs had been enough the rule would have said *contradicted*. I do not report
  that as the verdict.
- Both scores are **below zero**. For these dogs, the loudest 20% of frames fall in reviewed pant time less often
  than the same frames shifted by half a session. Whatever makes frames loud here (voices, toys, impacts,
  handling) tends to happen outside pant time, on either microphone.

### Secondary analyses

- **(a) D01 boundary F1 at 100 ms:** 0 of the 214 pants lying wholly inside the scored stretches matched on either microphone (room 1,353 false
  positives, collar 1,422). Mean dog F1 0 for both. D01's recount by bipartite matching agreed on every count.
- **(b) Single breaths: no usable answer.** Only 1 of the 3 dogs had the 20 fully unannotated 1.5 s windows
  needed for a threshold, because annotations cover most of these sessions. In that dog, 9.1% of pant windows
  passed on the collar (21 windows) against 3.4% on the room microphone (8 windows). The median rate among
  passing windows was 3.7 Hz on the collar and 3.6 Hz on the room microphone. Applied mechanically, the frozen
  rule says *not recoverable*, because the collar share's one-date "interval" is 0.09 to 0.09, below 0.25, and
  the JSON keeps that verdict. One dog and one date give no spread, so I do not count that as evidence. *This
  reading was decided after seeing the result.*
- **(c) Without frames and windows within 1 s of Human intervals:** collar minus room +0.010 (−0.002 to
  +0.033), collar higher for 1 of 3 dogs; room −0.158, collar −0.148. The breath shares for the same single dog
  were 2.8% (room) and 9.5% (collar). Excluding human sounds did not lift either microphone above its shifted copy.

### Checks

- D01's unchanged admission passed (30 sessions, 7,361 envelope windows, maximum cross-session r 0.981755).
  All 13 M1 members matched their central-directory CRC-32 and size. The first fetch stopped after two members
  when DNS failed. The resumed fetch checked those two again from disk and downloaded the other 11.
- **Self-check on the same data by a second route.** Direct NumPy correlation recomputed alignment
  acceptance, and searchsorted frame labels recomputed the primary scores. Both gave 8 accepted sessions, 3 dogs,
  3 dates, mean difference 0.012658 and the same three per-dog values. The script is not in the repository, so
  this self-check cannot be reproduced from the published files. It shares D01's detector and decoder, so it checks the
  arithmetic, not the method.
- **Second agent's replay (not blind).** A second Claude agent (Opus 5.5) read the PR and reran the committed
  fetch, `score` and `alignment` commands at `c6336f7` on 2026-12-22 with the same package versions. Both
  outputs had the SHA-256 values under Reproduce and equal the committed JSON blocks.
- Runtime on CPU, one process: fetch about 9 min over the two attempts (716 MB compressed, 1.6 GB written), scoring 2 min 21 s, alignment check 2 min 8 s.
  Raw M1 copies and the session audio copy were deleted after the checks.

### What this means for D01

The question is still open. The scored dogs do not suggest a large collar advantage, and on them both microphones
fall below the shift control. Three dogs cannot rule out an effect, though. The exploratory alignment check
suggests that the loss of 10 dogs came from the alignment feature rather than the data, without proving it.
For the next D01 detector, this run shows that whole-session energy ranking fails on both microphones in these
3 dogs. It also shows that 1.5 s windows with no annotation are too rare in 2 of the 3 dogs to set a per-dog
threshold.

**Next discriminating test.** Freeze the onset-envelope alignment (same 2× and ±1 s rule) before scoring. Then
score the 10 dogs dropped here once, with this plan's primary metric and decision rule. Their outcomes were
never output or inspected. (The scoring pass computed tallies in memory for the 4 accepted sessions of dropped
dogs and discarded them.) The 4 dogs not downloaded may be added if the size cap allows. For (b), set the
threshold from windows that overlap no *dog* sound, or use 0.5 s windows, fixed before scoring. The onset
feature was chosen after seeing alignment results (no outcomes) on these sessions, and the new plan must say so.

### Reproduce

From the repository root at this PR's head (the scoring code is unchanged since `93fbe12`). Check the release
terms before fetching. Keep everything outside Git.

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
for name in 07%20Readme.txt 05%20Metadata.csv 04%20Annotations.zip 03%20Play%20session%20recordings.zip
do
  curl -fsSL "$base/$name/content" -o "$work/${name%%\%*}"
done
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/d01/requirements.txt
"$work/env/bin/python" -m unittest tests.test_d01_collar_mic -v
"$work/env/bin/python" -m experiments.d01_collar_mic fetch "$work" "$work/m1_collar"   # ~716 MB by range reads
"$work/env/bin/python" -m experiments.d01_collar_mic score "$work" "$work/m1_collar" > "$work/result.json"
"$work/env/bin/python" -m experiments.d01_collar_mic alignment "$work" "$work/m1_collar" > "$work/alignment.json"
shasum -a 256 "$work/result.json" "$work/alignment.json"
rm -r "$work/m1_collar" "$work/03"
```

Expected SHA-256: `result.json`
`b62fc39dc19d21345e6ccad2baf928b4a4a0d8790951617e60c316747531920d`, `alignment.json`
`cf050f1690e918693145030c7ebfc9613977ac60499296b813cc061507f9012c`. The public
[JSON](2026-12-22-d01-collar-mic-pants.json) holds both outputs unchanged under `scored_once` and
`exploratory_alignment_after_scoring`.

### Sources and permission

S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge Reisinger,
Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant*, [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945)
(2026-10-30), with the [data paper](https://doi.org/10.1038/s41597-026-09095-x). Collected at the BARKS Lab,
Eötvös Loránd University. The record states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the
readme reports caregiver consent to public sharing and reuse. That covers this analysis and the adapted
summaries, with credit and a notice of changes. **Used:** files 03, 04, 05 and 07 (MD5 above) and, from file 02,
only the 13 `M1` collar WAVs of the frozen dogs, fetched by range requests and checked by CRC-32.
**Changes:** collar channel 0 aligned to the session audio, scored with D01's energy rule, band-pass envelopes
and autocorrelation reduced to the counts and means above. **Published:** code and aggregate numbers only. No
audio, features, detector outputs, file names, dog codes, names or dates. The ordered dog list is published only
as a SHA-256. **Deleted:** all raw M1 copies and the session-audio copy, after scoring and the checks. No video
was fetched. **Gap:** the archive-level MD5 of file 02 could not be checked without the full 43 GB download.
Member CRC-32s were checked instead.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01, parents [#3](https://github.com/lazarevtill/pets2human/pull/3)
  and [#16](https://github.com/lazarevtill/pets2human/pull/16); plan `ac4a697e87e0ffebcf65d88e73022830cf587fb98781cfc8726b314dc061f438`
  (committed alone and pushed before any M1 download); [PR #41](https://github.com/lazarevtill/pets2human/pull/41)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data steward and
  analyst (one agent in sequence). Checker: a second Claude agent (Opus 5.5) checked head `c6336f7` on
  2026-12-22, not blind (it read the PR), and passed it with minor issues
- Output from each role and unresolved responsibility: the steward verified terms, checksums, member CRC-32s and
  deleted the raw copies. The analyst scored once at `93fbe12` and added the exploratory alignment command afterwards,
  without changing the scoring code. The checker reran the full reproduce path (fetch of the 13 collar members with
  CRC-32 checks, `score` and `alignment`) with the same package versions. Both outputs matched the SHA-256 values
  under Reproduce and the committed JSON. It also confirmed that the plan commit was pushed alone before the fetch
  code, that the plan text is unchanged since `ac4a697` and that the scoring code is unchanged since `93fbe12`, and it
  found no private data in the diff. Its minor issues were fixed in a wording cleanup on 2026-12-22, with no
  rescoring: the breath rates (3.6 Hz room, 3.7 Hz collar, not 3.7 Hz on both); the three alignment facts missing
  from the JSON (the coverage one is now derived from the JSON, the other two are labelled as scratch checks); lag
  agreement stated as within one 20 ms frame, with no claim that the feature alone caused the loss; "never computed"
  corrected to "never output or inspected"; "the collar was no better" replaced by the size of the difference; and
  the unpublished self-check labelled as not reproducible from the repository. Still open: a blind independent
  checker, and a new frozen plan for the 10 unscored dogs.
- Independent replay or self-check; separate fresh-data replication if any: self-check by a second route on the same
  data (agreed exactly); a replay of the committed commands by a second agent that was not blind (identical
  outputs); no blind independent replay; no new dogs
- Links: [contribution log](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log), proposed discovery
  impact [no change](../../DISCOVERY_REVIEWS.md)
