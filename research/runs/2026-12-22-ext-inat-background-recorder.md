# Run: does the background of open cat recordings identify the recorder on another date?

- Status: **proposed** (plan frozen in this commit; nothing scored)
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
- Results: none yet
- Control outcome and plausible remaining confounds: none yet
- Reproduction artifacts: planned `experiments/inat_background_recorder.py`, a test under `tests/`, aggregate JSON
- Conclusion: none yet
- One next discriminating test: after scoring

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

## Handoffs and track record

- Track ID: T-9 (cat identity), parent C01. Plan commit: this commit. PR: to be opened as a draft after this commit.
- Track owner's agent, data steward, analyst and first checker: Claude Code (Opus 5.5), one agent in all roles, for
  @lazarevtill. Independent checker: a separate agent, after the PR is ready.
- Unresolved: everything after the plan.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md), added
  with the result.
