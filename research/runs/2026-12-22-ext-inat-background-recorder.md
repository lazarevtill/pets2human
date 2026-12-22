# Run: does the background of open cat recordings identify the recorder on another date?

- Status: **supported within scope** (plan frozen in `32f8975`; scored once with harness `5b22a77`, then run once more
  after a bug fix in `9f9aa08`; same verdict. An independent check of `e90419d` reproduced every number; wording and
  limits revised after it, see [Changes after independent check](#changes-after-independent-check-2026-12-22))
- Species and scope: cats; iNaturalist sound recordings of domestic cats from observers who uploaded sounds on 2 or more dates
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as track
  owner's agent, data steward, analyst and first checker; an independent checker agent reviews the PR afterwards
- Repository commit, runtime version, date, command: plan written on `49cad9a` (origin/main), 2026-12-22. Python 3.13.
  Planned command: `python -I experiments/inat_background_recorder.py CACHE_DIR YAMNET_DIR OUT_DIR`
- Dataset source, pinned version and permitted use: S88 (new), iNaturalist, [frozen query](https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&created_d2=2026-12-22)
  fetched 2026-12-22. S65 YAMNet for frame gating. Details below
- Creator, collection and annotation credits, source and terms links: each sound's creator, credited through the query
  link and a private credit list (sound ID, licence, attribution string). No creator names, logins, places or pet names
  in Git. [iNaturalist Terms of Use](https://www.inaturalist.org/pages/terms) (dated 2023-07-11) and
  [API recommended practices](https://www.inaturalist.org/pages/api+recommended+practices)
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: see Source and eligibility.
  Local non-commercial analysis; only aggregate numbers are published
- Labels and meaning: observer account and observation date are upload metadata. They are not cat identity, situation,
  or intent. The "vocal" comparison arm is not cat identity either: one observer may record several cats
- Hypothesis / competing explanation: see Question and Competing explanations
- Predictions and falsifier fixed before testing: see Decision rule
- Split rule, unique group counts, duplicate and overlap audit: see Grouping and Source and eligibility
- Baseline, comparison and primary metric: pairwise matching accuracy, chance 0.5; see Primary statistic
- Seed, validation procedure, resource budget and stop condition: seed 20261222; no tuning; about 10 minutes with 2
  processes; stop rule below
- Results: see [Results](#results)
- Control outcome and plausible remaining confounds: see [Results](#results) and [Conclusion](#conclusion)
- Reproduction artifacts: [`experiments/inat_background_recorder.py`](../../experiments/inat_background_recorder.py),
  [test](../../tests/test_inat_background_recorder.py), [aggregate JSON](2026-12-22-ext-inat-background-recorder.json)
- Conclusion: see [Conclusion](#conclusion)
- One next discriminating test: see [Next test](#next-test)

## Question

In iNaturalist cat recordings from observers with sounds on 2 or more dates, does the non-vocal background match
recordings to the same observer across dates better than chance?

## Why this matters

[T-9](2026-12-21-cat-identity-one-household.md) scored the background at the edges of the same clips at 0.505 when
ten cats shared one home and one headset model. [PR #29](https://github.com/lazarevtill/pets2human/pull/29) found 0.443
for eight cats in other CatMeows homes. Both controls used one recording setup. A T-9 replication on web recordings
would have one person, phone and room per cat. If the background alone matches a person across dates, it can pose as
cat identity there, and T-9's "background at chance" cannot be assumed.

The question also bears on [T-18](2026-12-21-cat-source-audit.md)'s open point: whether one uploader stands for one
home or setup.

## Independence

T-9's and C01's background arms measured S03: one home, or 11 households with the same headset model. This sample is
many phones, apps and places. It uses no S01, S02 or S03 data.

## Competing explanations

| Explanation | Primary (background) | Check 1: discordant dates | Check 2: same format |
| --- | --- | --- | --- |
| Background carries no recorder identity; T-9's control holds | 0.5 | 0.5 | 0.5 |
| Phone or room persists within an observer | above 0.5 | above 0.5 | above 0.5 |
| File format only (codec, sample rate) | above 0.5 | above 0.5 | 0.5 |
| Steady drift in phones or the platform over the years | above 0.5 | below 0.5 | above 0.5 |
| Leftover cat or voice sound in the "background" | above 0.5 | above 0.5 | above 0.5 |

The last row cannot be separated by these checks. The frame rule below is meant to keep it small. Check 3 shows how
strong the louder cat frames are by comparison.

## Source and eligibility

**Source S88: iNaturalist observations of *Felis catus* (taxon 118552) with sounds.** Frozen query:
`https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&created_d2=2026-12-22`.
The shared cache holds 419 sounds from 343 observations by 205 observers, 414,112,055 bytes. Its private manifest
`sounds_manifest.tsv` has SHA-256 `01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e`; every
sound file's SHA-256 is listed there and in the cache's `MANIFEST.md`. The harness stops if any file's digest differs.
Licences: CC BY-NC 304, CC0 72, CC BY 33, CC BY-NC-SA 7, CC BY-SA 3. Sounds without a licence, or with a
no-derivatives licence, were excluded by the query.

**Basis.** Each sound keeps its creator's licence. All five allow non-commercial analysis with credit. The iNaturalist
Terms of Use bar using iNaturalist data to train AI or machine-learning systems *for commercial purposes*; this use is
non-commercial and trains nothing. YAMNet (S65, Apache 2.0) is run unchanged. Only aggregate numbers are published.
No audio, file name, sound or observation ID, login, place, description or pet name goes into Git. Share-alike and
attribution apply to shared copies or adaptations of a work; none is shared. Credit is given through the query link,
and a private credit list keeps each sound's ID, licence and attribution. The fetch used 4 API requests and one
download per sound at about 1 per second, within the API practices.

**Recordings.** One sound file is one recording. Files with the same SHA-256 keep only the lowest sound ID.

- *Scored observers:* observers with recordings on 2 or more distinct `observed_on` dates. 37 observers, 228
  recordings before the audio rules.
- *Metric recordings:* all other recordings (159 single-date observers with 181 recordings, and 10 recordings without
  a date). They set the feature scaling only and are never scored.
- A recording enters an arm if it has enough frames of that arm (below). A **block** is one observer on one date with at
  least one eligible recording. An observer is scored if it has 2 or more blocks.
- *Near copies:* within each scored observer, the loudest 0.25 s of each recording (8 kHz) is compared with every
  recording of that observer from another date by normalized cross-correlation. If the peak exceeds 0.90, the
  recording with the higher sound ID is dropped. The count is reported.
- *Stop rule:* if fewer than 10 observers are scored in the background arm, report counts only and call the result
  inconclusive.

## Measurement

**Decoding.** PyAV (FFmpeg) decodes each file, averages the channels and resamples with FFmpeg's resampler to
8 kHz 16-bit for features and 16 kHz float for YAMNet.

**Gating.** YAMNet (S65 `yamnet.tflite`, SHA-256 `4d8b4a53…d5baf`) runs on the 16 kHz signal scaled so that its
99.99th percentile of absolute values is 0.9, as in [#21](https://github.com/lazarevtill/pets2human/pull/21),
zero-padded by 7,800 samples on each side. Windows of 15,600 samples are centred every 0.2 s. A window is
*flagged* if any of these class scores is above 0.1:

- cat set: Animal (67), Domestic animals, pets (68), Cat (76), Purr (77), Meow (78), Hiss (79), Caterwaul (80)
- voice set: classes 0–18 and 24 (speech, shouting, whispering, laughter, singing), as in #21

**Frames.** As T-9 at 8 kHz: 200-sample Hann frames every 80 samples. Each frame belongs to the YAMNet window whose
centre is nearest to its centre. Frame energy is the sum of squares of the frame after removing the recording's mean.

- **Background frame:** its window is not flagged, and its energy is below the recording's 30th percentile of frame
  energies. A recording needs at least 2.0 s (200 frames).
- **Vocal frame (comparison arm only):** in its window a cat-specific class (76–80) is above 0.1 and no voice class is
  above 0.1, and its energy is at or above the recording's 70th percentile. A recording needs at least 0.5 s
  (50 frames).

**Features.** T-9's cepstra on the selected frames: 256-point power spectrum of integer samples, 20 triangular
HTK-mel bands 100–3800 Hz, natural log of (band + 1), orthonormal DCT-II coefficients 0–12. Keep the mean of 1–12 and
the SD of 0–12: 25 features per arm. As in T-9, the mean of coefficient 0 (level) is left out. T-9's vocal log duration
has no meaning for selected frames and is not used.

**Scaling.** T-9's `whitener` (correlations shrunk halfway to identity), estimated per arm from the metric recordings
only. Most metric observers have one recording, so the spread is taken between recordings around their overall mean,
not within an individual as in T-9. A block vector is the mean over its recordings of x·W.

## Grouping

The observer is the unit of uncertainty. The two sides of every comparison are on different dates. Same-date
recordings of one observer are averaged into one block and never compared with each other.

## Primary statistic

T-9's swap test with observers in place of cats. Block vectors are centred on their mean over all scored blocks. For
observers i ≠ j, take a date pair d < d' of i and a date pair e < e' of j. Let a_i, b_i be i's blocks on d and d',
and a_j, b_j be j's blocks on e and e'. The match is correct if

`a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i`

A tie counts 0.5. Every date pair of each observer is used. **Matching accuracy** averages the matches within each pair
of observers, then all pairs of observers equally. Chance is 0.5. Nothing is fitted to scored observers and nothing is
tuned.

**Note on the proposal.** The test proposal named a per-pair logistic regression (C = 1). It is not used. T-9's 0.505
came from this swap test, so the same statistic gives the direct comparison. Also, the local ml-pipeline training guard
needs a user-approved gate before any model is fitted, and this run has none. No model is fitted anywhere in this run.

**Uncertainty.** 10,000 observer bootstrap draws: observers are resampled with replacement, and each pair of distinct
observers gets weight m_i·m_j from their multiplicities. Percentile 95% interval.

**Null.** 10,000 orders including the true one. Each shuffles all block vectors among all scored blocks; observers
and their date slots stay fixed. p is the share of orders scoring at least the true value. One-sided, because a
background that matches the observer *less* than chance is not the effect in question.

Seed 20261222 (`numpy.random.default_rng`), for the bootstrap, then the shuffles.

## Decision rule

One primary test.

- **Supported within scope (background identifies the recorder across dates):** the interval's lower end is above 0.5
  and p ≤ 0.05.
- **Contradicted (falsifier met; T-9's control holds for these recordings):** the interval includes 0.5 and its upper
  end is at most 0.60.
- **Inconclusive:** anything else.

**Forecast:** above chance, about 0.6 to 0.7.

## Named checks

Reported whatever they show. They cannot change the verdict. p-values are uncorrected.

1. **Discordant dates.** Only matches where (d − e)(d' − e') < 0, that is, one observer's pair of dates lies inside
   the other's span. A steady drift in phones or the platform over the years pushes these
   below 0.5, so a score above 0.5 there cannot come from drift.
2. **Same format.** Only matches where every recording in the four blocks has the same codec and sample rate.
3. **Vocal arm, for comparison.** The swap test on blocks that have both arms, with the background on the same blocks
   beside it. Not read as cat identity.
4. **Cosine AUC.** For each scored observer, the AUC of cosine similarities between its own blocks (all on different
   dates) against those between its blocks and other observers' blocks. Mean over observers; interval from resampling
   the observers' AUCs (approximate, as these share negatives). Chance 0.5.

Each check reports its counts of observers, pairs and matches, with a bootstrap interval. A check with fewer than 5
observer pairs is reported as not estimable.

Also reported: recordings, blocks and observers per arm; background seconds per recording; date gaps; formats; the
near-copy count.

## Synthetic validation

Before scoring, a test under `tests/` runs the statistic on synthetic vectors with the real block structure from the
metadata (no audio): no observer signature should give about 0.5, and a planted one should give clearly more. These
are checks of the code, not evidence about cats.

## Already inspected

- T-18 ([PR #18](https://github.com/lazarevtill/pets2human/pull/18)) counted observations by licence. The proposal
  counted observers and dates only. The planner counted iNaturalist totals. Nobody listened to or scored audio.
- This agent, before writing this plan: the private manifest's columns; 419 sounds, 343 observations, 205 observers;
  10 sounds without a date; 37 observers with 2 or more dates (228 sounds; 2 to 19 dates each, 20 with exactly 2);
  159 single-date observers (181 sounds, 16 of them with 2 or more sounds); captive flag and quality grade counts.
- Container headers only, no samples decoded: all 419 files open. Recordings of scored observers last 18.7 s at the
  median (10% to 90%: 4.7 to 58.1 s); 193 of 228 last at least 6.7 s. Their codecs: MP3 85, AAC 79, PCM 64. Sample
  rates: 44.1 kHz 123, 48 kHz 94, other 11. The metric recordings are mostly AAC (132 of 181).
- YAMNet was timed on synthetic noise only.
- No audio sample has been decoded, no YAMNet score and no feature computed on any recording.
- T-9's run record and harness, and PR #29's summary, were read.

## Known limits

- Observer accounts are a proxy for a recorder. One account may use several phones or places, and a household may
  share an account. Dates come from the uploader and may be wrong.
- The frame rule depends on YAMNet. Quiet cat sounds that YAMNet misses can leak into the background arm, and the same
  cat is often recorded by the same observer. The checks cannot remove this.
- Uploads pass through iNaturalist and phone apps, which may re-encode them. The same-format check addresses only the
  container and rate.
- The scaling comes from other observers' recordings, mostly one per observer.
- 37 observers before the audio rules; a weak background signature may end inconclusive.
- Matching two observers is easier than naming one of many.

## What this decides for the translator

- **If supported:** on web recordings, the background carries who recorded, across dates. Any test of cat identity or
  context on such data needs a background arm scored the same way, and recorder-held-out splits. T-9's 0.505 does not
  transfer.
- **If contradicted:** for these recordings, T-9's control assumption holds across phones and rooms at this resolution.
- **If inconclusive:** neither is settled; a web replication of T-9 must still score its own background.

This test says nothing about meaning, feelings or intent.

## Results

Everything above this heading is the frozen plan of `32f8975`. Only the status line, the template fields that
point to the sections below and the handoff section at the end have changed.

**Verdict under the frozen rule: supported within scope.** Quiet background matched cat recordings to the same
observer across dates far better than chance. The forecast was 0.6 to 0.7; the estimate is higher.

### Two runs: as scored, and after a bug fix

The harness was scored once from `5b22a77` (8 minutes, 2 processes). An exploratory audit after scoring then found a
bug in the near-copy step. PyAV returns float32 audio, and the running sum of squares in `peak_similarity` lost
precision in quiet stretches. "Correlations" reached 716, so the rule flagged 118 pairs and dropped 43 recordings,
mostly by mistake. None of the flagged pairs was the same decoded audio, and only 12 still exceeded 0.90 after a
300 Hz high-pass. The fix (`9f9aa08`) decodes to float64 and skips windows more than 80 dB below the loudest one. A
regression test reproduces the failure (old code 120.9, new 0.10). The scoring code and the decision rule did not
change. The fixed harness was run once more from `9f9aa08`.

The float64 decoding also changed which frames fell below the 30th percentile in 10 recordings. Background features
moved by at most 0.25 on a scale of about 6; no recording changed eligibility.

| Run | Near copies dropped | Observers, pairs | Matching accuracy, chance 0.50 | 95% interval | p | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| As scored, `5b22a77` ([JSON](2026-12-22-ext-inat-background-recorder.json)) | 43 (bug) | 19, 171 | 0.771 | 0.649 to 0.893 | 0.0001 | supported |
| **Corrected, `9f9aa08`** ([JSON](2026-12-22-ext-inat-background-recorder-corrected.json)) | 16 | 20, 190 | **0.770** | **0.652 to 0.882** | 0.0001 | **supported** |

p is the smallest possible with 10,000 orders. The rest of this section reports the corrected run. The as-scored
checks are in its JSON and point the same way.

### Who was scored (corrected run)

| Stage | Recordings | Observers with 2+ dates |
| --- | --- | --- |
| 419 files; 4 exact copies dropped; 2 MP3 files could not be decoded | | |
| Scored observers' recordings, decoded | 224 | 36 |
| After the near-copy rule (16 dropped) | 208 | |
| In blocks of observers with 2+ background dates | 110 (86 blocks) | 20 |

Many recordings are short or mostly loud: background per scored-observer recording had a median of 2.4 s (10% to
90%: 0.3 to 7.9 s), so only about half reached 2 s. Metric recordings: 189, of which 75 had 2 s of background and
set the scaling. The stop rule (10 observers) was not reached. Two dates of the same observer were a median 343 days
apart (10% to 90%: 27 to 828). The 110 recordings came in 10 codec and rate combinations (AAC 51, MP3 32, PCM 27);
7 of the 20 observers used more than one.

### Primary and named checks (corrected run; checks uncorrected)

| Test | Observers, pairs | Estimate | 95% interval | p |
| --- | --- | --- | --- | --- |
| **Primary: background, chance 0.50** | 20, 190 | **0.770** | 0.652 to 0.882 | 0.0001 |
| 1. Discordant dates only (time drift would push this below 0.5) | 20, 87 | 0.794 | 0.665 to 0.902 | 0.0001 |
| 2. Same codec and sample rate in all four blocks | 16, 22 | 0.884 | 0.709 to 0.990 | 0.0001 |
| 3. Same blocks: background | 11, 55 | 0.715 | 0.563 to 0.861 | 0.012 |
| 3. Same blocks: louder cat frames (not cat identity) | 11, 55 | 0.683 | 0.435 to 0.863 | 0.026 |
| 3. Cat frames minus background | 11, 55 | −0.032 | −0.336 to +0.206 | |
| 4. Cosine AUC, mean over observers, chance 0.50 | 20 | 0.719 | 0.622 to 0.808 (approximate) | |

Neither a drift in phones or the platform over the years nor the file format explains the match: both checks stay
near the primary. Where both could be measured, the louder cat frames matched the observer no better than the quiet
background, with a wide interval (11 observers).

### Exploratory, chosen after seeing the result

[`experiments/inat_background_recorder_explore.py`](../../experiments/inat_background_recorder_explore.py), on the
corrected run's private features. These cannot change the verdict.

| Check | Observers, pairs | Estimate | 95% interval |
| --- | --- | --- | --- |
| E1. No near-copy drop at all | 20, 190 | 0.792 | 0.675 to 0.903 |
| E2. Both observers' dates at least 30 days apart | 18, 153 | 0.791 | 0.673 to 0.907 |
| E2. Both at least 180 days apart | 14, 91 | 0.812 | 0.656 to 0.930 |
| E3. Nearest block on another date is the same observer's (chance 0.039) | 20 | 0.204 | 0.082 to 0.345 |

**Self-check.** The same script recounts the primary with plain loops and a separately written whitener:
0.7696, 20 observers, 190 pairs, identical to the harness. On the first run it gave 0.7714, also identical. The
synthetic tests pass: no signature gives about 0.5, a planted one is found, and a steady drift pushes the
discordant-dates check below 0.5. This is a second implementation by the same agent, not an independent check.

## Conclusion

In open iNaturalist recordings of cats, in pairwise tests, the quiet part that YAMNet did not mark as cat or voice
matched the same iNaturalist observer across dates: pairwise accuracy 0.77 (0.65 to 0.88; chance 0.50), 20
observers, median gap 343 days. An observer account stands in for a recorder; it is not a person. The match held
where time drift works against it, within one file format, across gaps of 180 days or more, and whether near copies
were dropped or not. Naming one observer among 20 from the nearest block on another date worked 20% of the time
against 4% by chance.

T-9's background control scored 0.505 in one home with one headset model. It cannot be assumed to carry over to web
recordings: there, quiet background matched the observer, and the louder cat frames matched no better, with a wide
interval (difference −0.03, −0.34 to +0.21, 11 observers). This is a finding about recordings and recorders, not
about cats. It says nothing about meaning, feelings or intent.

**Strongest surviving confounds.** (1) Quiet cat sound, or room echo of the calls, that YAMNet misses or flags only
weakly, from the same cat recorded by the same person on both dates. The independent checker's stricter gate
(exploratory, chosen after seeing the result) supports this concern: on 10 observers it gave 0.602 (0.381 to 0.852,
p 0.14), against 0.718 for the harness gate thinned to the same frame count. See
[Changes after independent check](#changes-after-independent-check-2026-12-22). So "background alone" is not shown.
(2) Phone and place cannot be separated: one observer usually records with the same phone in the same home.

**Evidence strength: moderate for the frozen primary, weak for "the background alone".** One frozen primary test,
with the interval well above 0.5, a p-value at the floor and two named rival checks that hold. An independent check
reproduced every number. Against it: 20 observers; a bug that forced a second run (the verdict did not change);
YAMNet's cat gate was not checked by ear; and a stricter gate, on half the observers, falls to an interval that
includes chance. How much of the match comes from quiet frames near the calls is open.

**For the translator.** On web recordings, recorder and animal are confounded. A cat identity or context test on
such data needs a background arm scored with the same statistic and recorder-held-out splits; per-animal
calibration there would partly learn the recorder. For [T-18](2026-12-21-cat-source-audit.md): an uploader behaves
like one recording setup across dates, which is also why a model can learn the uploader instead of the situation.

## Next test

Separate phone from place. Within the same observers, compare the background match between pairs of dates recorded
at nearby places and at distant ones (iNaturalist coordinates, used privately, for example more than 1 km apart).
If the match holds across distant places, the phone carries it; if it falls to 0.5, the room does.

## Changes after independent check (2026-12-22)

A separate checker agent replayed `e90419d` in a fresh worktree with its own venv
([comment](https://github.com/lazarevtill/pets2human/pull/77#issuecomment-7940271726)). The harness, the exploratory
script and its own recount without the study's scoring code all gave the committed numbers: primary 0.7696
(0.6521 to 0.8816), p = 0.0001. Its decision was "fix needed" for wording and one missing limit. The verdict under
the frozen rule stands. The frozen plan above is unchanged; the earlier wording is in Git history.

1. **The claim was worded too strongly.** The README said quiet background "alone" matched "the person recording"
   77% of the time, and that T-9's control "does not carry over". "Alone" is not shown (item 3). 77% is a pairwise
   accuracy; naming the observer among 20 worked 20% of the time (E3). An observer account is not a person. The
   README, Conclusion, LOG row and PR body now say: in pairwise tests, quiet background that YAMNet did not mark as
   cat or voice matched the same iNaturalist observer across dates; quiet cat sound near the calls is not ruled out;
   T-9's control cannot be assumed to carry over. The frozen plan's "T-9's 0.505 does not transfer" stays as written
   and should be read the same way.
2. **Cat frames against background.** "About as well as the louder cat frames" is now "no better, with a wide
   interval": the difference is −0.03 (−0.34 to +0.21) on 11 observers.
3. **Stricter gate, added to the confounds and evidence strength.** This is the checker's exploratory check, chosen
   after seeing the result. Its code is not in this repository. A frame had to score cat and voice at most 0.05 in
   its own YAMNet window and at most 0.1 in the windows 0.2 s before and after. Only 10 observers (39 blocks) kept
   2 s of background. On those same blocks:

   | Background frames (checker, exploratory) | Estimate | 95% interval | Shuffle p |
   | --- | --- | --- | --- |
   | Harness gate | 0.772 | 0.607 to 0.919 | 0.002 |
   | Harness gate, randomly thinned to the strict frame count | 0.718 | 0.547 to 0.909 | 0.002 |
   | Stricter gate | 0.602 | 0.381 to 0.852 | 0.14 |
   | Stricter minus thinned | −0.12 | −0.33 to +0.02 | |

   Fewer frames explain about 0.05 of the drop. Most of the rest comes from quiet frames near cat or voice windows,
   or weakly flagged by YAMNet. With 10 observers, one thinning draw and one variant, this is not decisive. It bears
   on the named confound of leftover cat sound or room echo of the calls. The checker's other exploratory checks
   held: leaving one observer out gave 0.748 to 0.808; dropping digitally silent frames gave 0.784; shuffling
   background only among blocks of the same format still gave p = 0.003 (300 shuffles, the floor), although
   format alone matched observers at 0.90.
4. **SOURCES use row.** It said 224 recordings were measured and 189 others set the scaling. The harness decodes and
   measures all 413 distinct decodable files (419, less 4 exact copies and 2 undecodable). 224 of them belong to the
   36 observers with two or more dates. Of the 189 others, 75 set the background scaling and 84 the vocal scaling.
5. **Nits; no number changes.**
   - Seed order. The plan says the seed feeds the bootstrap, then the shuffles. The code draws the shuffles first
     (`shuffles` before `swap_test` in `score`). The code was not changed after scoring; all numbers come from the
     code's order.
   - Command. The plan's `python -I experiments/inat_background_recorder.py` fails: isolated mode leaves the
     repository off the path, and the harness imports T-9's functions from `experiments`. Use
     `python -m experiments.inat_background_recorder` from the repository root, as in the reproduction line.
   - The LOG row now puts the background on the same blocks (0.715) beside the cat frames (0.683).

**Rerun for this revision.** No code changed. From `e90419d`, with a fresh private output folder and the pinned
packages, the harness took 9 minutes with 2 processes. All 58 aggregate values equal the committed corrected JSON,
and the exploratory output equals its `exploratory` block. Tests: `python -m unittest tests.test_inat_background_recorder`
9 OK; `python3 -m unittest discover -s tests` without numpy, 158 run, 54 skipped, OK.

## Handoffs and track record

- Track ID: T-9 (cat identity), parent C01. Plan commit `32f8975`; harness `5b22a77` (scored once); bug fix
  `9f9aa08` (run once more). [PR #77](https://github.com/lazarevtill/pets2human/pull/77).
- Track owner's agent, data steward, analyst and first checker: Claude Code (Opus 5.5), one agent in all roles, for
  @lazarevtill. It froze the plan, checked terms and digests, wrote the harness and tests, scored, found and fixed
  the bug, ran the exploratory checks and wrote the records.
- Independent checker: a separate agent replayed `e90419d` in its own worktree and venv and recounted the primary
  with its own code ([comment](https://github.com/lazarevtill/pets2human/pull/77#issuecomment-7940271726)). Decision:
  fix needed, for wording and one limit; the verdict stands. This revision addresses every finding; see
  [Changes after independent check](#changes-after-independent-check-2026-12-22).
- Unresolved: no human listened to the frames; the stricter-gate sensitivity rests on one variant by the checker,
  not in this repository.
- Reproduction: `python -m experiments.inat_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR` (about 8 minutes with 2
  processes; packages in [the requirements file](../../experiments/inat_background_recorder_requirements.txt)), then
  `python -m experiments.inat_background_recorder_explore CACHE_DIR OUT_DIR` and
  `python -m unittest tests.test_inat_background_recorder`. CACHE_DIR holds the private manifest and the 419 sounds
  of the frozen query, checked against the pinned digests.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) (S88), [discovery review](../../DISCOVERY_REVIEWS.md).
