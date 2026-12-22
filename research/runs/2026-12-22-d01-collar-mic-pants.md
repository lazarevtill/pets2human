# Run: does the dog's collar microphone recover pant time and single breaths better than the room microphone?

- Status: **proposed** (plan frozen before any M1 audio is downloaded or scored)
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; checker pending
- Repository base `49cad9a7882c3c2ee8ba4e6ee66ad416f85c23daa8c9d1be866125520f946be7`, date 2026-12-22.
  Code (`experiments/d01_collar_mic.py`) follows in a separate commit before scoring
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01, parents [#3](https://github.com/lazarevtill/pets2human/pull/3)
  and [#16](https://github.com/lazarevtill/pets2human/pull/16); plan commit and PR recorded after push
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data steward and
  analyst; checker pending
- Output from each role and unresolved responsibility: plan only
- Independent replay or self-check; separate fresh-data replication if any: none yet
- Links to contribution log, source-use row and proposed discovery impact: added with the result
