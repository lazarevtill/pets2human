# Run: does the background of open dog recordings identify the recorder on another date?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dogs; iNaturalist sound recordings of domestic dogs from recorder accounts that uploaded sounds on
  2 or more dates
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5), one agent, acts
  as track owner's agent, data steward, analyst and first self-checker. An independent checker agent replays the PR
  afterwards
- Repository commit, runtime version, date, command: plan written on `9c9343b` (origin/main), 2026-12-23. Python 3.13,
  packages as in [#77's requirements](../../experiments/inat_background_recorder_requirements.txt). Planned command,
  from the repository root: `python -m experiments.inat_dog_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR`
- Dataset source, pinned version and permitted use: iNaturalist dog sounds of #70's
  [frozen query](https://api.inaturalist.org/v1/observations?taxon_id=47144&sounds=true&without_taxon_id=924041&created_d2=2026-12-22),
  fetched 2026-12-23. No source ID was reserved for this run; the SOURCES.md use-log row names the source in full, and
  a ledger row (the dog counterpart of S88) waits for a maintainer-assigned ID. S65 YAMNet for frame gating. Details
  below
- Creator, collection and annotation credits, source and terms links: each sound's creator, credited through the query
  link and a private credit list (sound ID, licence, attribution string). No creator names, logins, places or dog names
  in Git. [iNaturalist Terms of Use](https://www.inaturalist.org/pages/terms) (dated 2023-07-11, read again on
  2026-12-23) and [API recommended practices](https://www.inaturalist.org/pages/api+recommended+practices)
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: see Source and
  eligibility. Local non-commercial analysis; only aggregate numbers are published
- Documented basis for each step and any unresolved gap: see Basis
- Labels and meaning: recorder account and observation date are upload metadata. They are not dog identity,
  situation or intent. The "dog frames" comparison arm is not dog identity either: one account may record several dogs
- Hypothesis / competing explanation: see Question and Competing explanations
- Predictions and falsifier fixed before testing: see Decision rule
- Split rule, unique group counts, duplicate and overlap audit: see Grouping and Source and eligibility
- Baseline, comparison and primary metric: pairwise matching accuracy, chance 0.5; see Primary statistic
- Seed, validation procedure, resource budget and stop condition: seed 20261223; no tuning; about 15 minutes with 2
  processes; stop rule below
- Results: not yet
- Control outcome and plausible remaining confounds: not yet
- Reproduction artifacts: [`experiments/inat_dog_sounds_fetch.py`](../../experiments/inat_dog_sounds_fetch.py) (fetch,
  SHA-256 `843d2ff6…10bd`, published unchanged in the harness commit), `experiments/inat_dog_background_recorder.py`
  and its test, committed after this plan and before any scoring
- Conclusion: not yet
- One next discriminating test: not yet

## Question

In iNaturalist dog recordings from recorders with sounds on 2 or more dates, does the non-vocal background (no dog and
no voice class above 0.1, low energy) match recordings to the same recorder across dates better than chance?

## Why this matters

[PR #77](https://github.com/lazarevtill/pets2human/pull/77) asked this for cats. In pairwise tests, quiet background
matched the same iNaturalist observer across dates at 0.770 (0.652 to 0.882; 20 observers). The README now says a
replication on such recordings must score its own background. That finding rests on one species and one sample.

If the same holds for dogs, any dog identity or context result on web audio must beat a background arm scored the
same way. This includes DogSpeak ([T-65, #83](https://github.com/lazarevtill/pets2human/pull/83)), whose channel
rival is still open, and Barkopedia. If it fails for dogs, the cat result is narrower than the README suggests.
Either way the test qualifies a published finding.

## Independence

This is a replication of #77's design on new groups: other recorders, other recordings and another species. It is
not a replay. No PR or branch has fetched or analysed iNaturalist dog audio.
[PR #70](https://github.com/lazarevtill/pets2human/pull/70) (T-19) read this query's metadata and texts only and
published counts. This run uses no S01, S02, S03 or S88 data. A recorder could have uploaded both cat and dog sounds;
the cat sample is not used here, so that cannot leak scores, but the two results are not fully independent samples
of people.

## Competing explanations

| Explanation | Primary (background) | Check 1: discordant dates | Check 2: same format | Check 5: stricter gate |
| --- | --- | --- | --- | --- |
| Background carries no recorder identity | 0.5 | 0.5 | 0.5 | 0.5 |
| Phone or room persists within a recorder | above 0.5 | above 0.5 | above 0.5 | above 0.5 |
| File format only (codec, sample rate) | above 0.5 | above 0.5 | 0.5 | above 0.5 |
| Steady drift in phones or the platform over the years | above 0.5 | below 0.5 | above 0.5 | above 0.5 |
| Leftover dog or voice sound in the "background" | above 0.5 | above 0.5 | above 0.5 | lower than the thinned harness gate |

Check 5 is the rival test that #77's independent checker ran after seeing that result. Here it is named in advance.

## Source and eligibility

**Source: iNaturalist observations of *Canis familiaris* (taxon 47144) with sounds, without dingo (taxon 924041),
created up to 2026-12-22.** Frozen query, the same as #70's:
`https://api.inaturalist.org/v1/observations?taxon_id=47144&sounds=true&without_taxon_id=924041&created_d2=2026-12-22`,
read in pages of 200 ordered by ID with #70's `fetch_inat`. On 2026-12-23 it returned 573 observations with 607
sounds. Sound licences: CC BY-NC 370, none 177, CC BY 36, CC0 15, CC BY-SA 6, CC BY-NC-ND 2,
CC BY-NC-SA 1. Every sound had an https file.

**Eligible sounds:** a sound's own licence is CC0, CC BY, CC BY-NC, CC BY-SA or CC BY-NC-SA. Sounds without a
licence (all rights reserved) or with a no-derivatives licence are not fetched. 428 sounds qualify. Each was
downloaded once with `curl -fL` and retries, at about 1 per second. The server refused one file (HTTP 403, a
single-date account), so 427 files are cached. The fetch ran three times, 4 API requests each: the first run stopped
at the refused file; the second stopped because curl 8.14 with `--retry` exits 0 on a 403, so the script now also
checks that the file exists; the third finished. Files already cached were kept, not fetched again. A HEAD request
per file then compared each cached size with the server's. The shared private cache holds the files with the raw API
replies of the third run. Digests:

- `sounds_manifest.tsv` (private: logins, dates, file IDs), 102,190 bytes, SHA-256
  `44ae2d37cd07fc9c570fd6ff7d4c1b55c20c1a720f7937c25a88190729ff8c1f`
- sound files: 427 files, 283,619,309 bytes; each file's SHA-256 and size are in the manifest and in the cache's
  `SHA256SUMS` (432 lines, SHA-256 `b49f97a9…23ec5f`). The harness stops if any file's digest differs. 9 files are
  exact copies of another file
- API replies `page_001.json` to `page_004.json`: SHA-256 `11733c6e…`, `4b718971…`, `130088c0…`, `fd3f5273…`

**Basis.** Each sound keeps its creator's licence. All five allowed licences permit non-commercial analysis with
credit. The iNaturalist Terms of Use (2023-07-11, unchanged when read on 2026-12-23) say: "Users may not use any
iNaturalist data for training artificial intelligence, machine learning models, large language models, or similar
networks, algorithms, or systems for commercial purposes." This use is non-commercial and trains nothing. YAMNet (S65,
Apache 2.0) is run unchanged. Only the sound file, its licence and attribution, the recorder account and
`observed_on` are used. No description, tag, field, photo or place is read, so the observation licence is not needed
(this applies the lesson of #78). Share-alike and attribution apply to shared copies or adaptations; none is shared.
Credit is given through the query link, and a private credit list keeps each sound's ID, licence and attribution.
Nothing identifying goes into Git: no audio, file name, sound or observation ID, login, place, date or dog name.
S95 covers #70's metadata reads only; this audio use is recorded as its own use-log row.

**Recordings.** One sound file is one recording. Files with the same SHA-256 keep only the lowest sound ID.

- *Scored recorders:* accounts with recordings on 2 or more distinct `observed_on` dates. 37 accounts, 189 recordings
  and 166 account-date slots before the audio rules. Dates per account: 2 (21 accounts), 3 (4), 4 (4), 5 (2), 8 (3),
  17, 20 and 25 (1 each).
- *Metric recordings:* all other recordings: 238 recordings of 212 accounts with fewer than 2 dates (4 of them
  without a date). They set the feature scaling only and are never scored.
- A recording enters an arm if it has enough frames of that arm (below). A **block** is one recorder on one date with
  at least one eligible recording. A recorder is scored if it has 2 or more blocks.
- *Near copies:* exactly as #77, with its fixed float64 code. Within each scored recorder, the loudest 0.25 s of each
  recording (8 kHz) is compared with every recording of that recorder from another date by normalized
  cross-correlation. If the peak exceeds 0.90, the recording with the higher sound ID is dropped. The count is reported.
- *Stop rule:* if fewer than 10 recorders are scored in the background arm, report counts only, call the result
  inconclusive and the question blocked by sample size.

## Measurement

Exactly #77's harness, [`experiments/inat_background_recorder.py`](../../experiments/inat_background_recorder.py) at
`9c9343b`, with four settings swapped and nothing else changed: the two class lists, the manifest digest and the seed.

**Decoding.** PyAV (FFmpeg) decodes each file, averages the channels and resamples to 8 kHz 16-bit for features and
16 kHz float for YAMNet.

**Gating.** YAMNet (S65 `yamnet.tflite`, SHA-256 `4d8b4a53…d5baf`) runs on the 16 kHz signal scaled so that its
99.99th percentile of absolute values is 0.9, zero-padded by 7,800 samples on each side. Windows of 15,600 samples
are centred every 0.2 s. These lists were fixed before any audio was read and checked against S65's
`yamnet_label_list.txt`:

- dog set: Animal (67), Domestic animals, pets (68), Dog (69), Bark (70), Yip (71), Howl (72), Bow-wow (73),
  Growling (74), Whimper (dog) (75)
- dog-only set: 69 to 75
- voice set: classes 0–18 and 24 (speech, shouting, whispering, laughter, singing), as #77

**Frames.** As T-9 at 8 kHz: 200-sample Hann frames every 80 samples. Each frame belongs to the YAMNet window whose
centre is nearest to its centre. Frame energy is the sum of squares of the frame after removing the recording's mean.

- **Background frame:** in its window no dog-set and no voice class is above 0.1, and its energy is below the
  recording's 30th percentile. A recording needs at least 2.0 s (200 frames).
- **Dog frame (comparison arm only):** in its window a dog-only class is above 0.1 and no voice class is above 0.1,
  and its energy is at or above the recording's 70th percentile. A recording needs at least 0.5 s (50 frames).

**Features.** T-9's cepstra on the selected frames: the mean of DCT coefficients 1–12 and the SD of 0–12, 25 per arm.

**Scaling.** T-9's `whitener`, estimated per arm from the metric recordings only. A block vector is the mean over its
recordings of x·W.

## Grouping

The recorder account is the unit of uncertainty. The two sides of every comparison are on different dates. Same-date
recordings of one recorder are averaged into one block and never compared with each other.

## Primary statistic

T-9's swap test with recorders in place of cats, as #77. Block vectors are centred on their mean over all scored
blocks. For recorders i ≠ j, take a date pair d < d' of i and a date pair e < e' of j. With a_i, b_i the blocks of i
on d and d', and a_j, b_j those of j on e and e', the match is correct if

`a_i·b_i + a_j·b_j > a_i·b_j + a_j·b_i`

A tie counts 0.5. Every date pair of each recorder is used. **Matching accuracy** averages the matches within each
pair of recorders, then all pairs of recorders equally. Chance is 0.5. Nothing is fitted and nothing is tuned.

**Uncertainty.** 10,000 recorder bootstrap draws: recorders are resampled with replacement, and each pair of
distinct recorders gets weight m_i·m_j from their multiplicities. Percentile 95% interval.

**Null.** 10,000 orders including the true one. Each shuffles all block vectors among all scored blocks; recorders and
their date slots stay fixed. p is the share of orders scoring at least the true value. One-sided.

Seed 20261223 (`numpy.random.default_rng`). As #77's checker noted, the harness draws the shuffles first, then the
bootstrap.

## Decision rule

One primary test. The rule is #77's, unchanged (the harness's `verdict`).

- **Supported within scope (background identifies the recorder across dates, for dogs too):** the interval's lower
  end is above 0.5 and p ≤ 0.05.
- **Contradicted (falsifier met):** the interval includes 0.5 and its upper end is at most 0.60. This would falsify
  "web background identifies the recorder in general" for these dog recordings.
- **Inconclusive:** anything else, including the stop rule.

**Forecast:** above chance, about 0.7, about as for cats, so the README caveat carries over to dogs.

## Named checks

Reported whatever they show. They cannot change the verdict. p-values are uncorrected. A check with fewer than 5
recorder pairs is reported as not estimable.

1. **Discordant dates.** Only matches where one recorder's pair of dates lies inside the other's span. A steady drift
   over the years pushes these below 0.5.
2. **Same format.** Only matches where every recording in the four blocks has the same codec and sample rate.
3. **Dog-frame arm, for comparison.** The swap test on blocks that have both arms, with the background on the same
   blocks beside it, and their difference. Not read as dog identity.
4. **Cosine AUC.** Per recorder, the AUC of cosine similarities between its own blocks against those with other
   recorders' blocks. Mean over recorders, approximate interval.
5. **Stricter gate (the rival test for leftover dog sound).** #77's independent checker's rule, named here before
   scoring: a background frame must score dog set and voice at most 0.05 in its own window and at most 0.1 in the
   windows 0.2 s before and after, with the same energy rule and the same 2 s minimum. Beside it, on the same
   blocks: the harness's background frames, and the harness's background frames randomly thinned to the strict count
   in each recording (seed 20261223 plus the sound ID). Reported: the three swap tests (same shuffles), and the strict
   minus thinned and strict minus harness differences with recorder-bootstrap intervals. A strict arm near the thinned
   arm means leftover dog sound near the calls adds little; a strict arm near 0.5 with the thinned arm high means it
   carries much of the match.

Secondary checks from #77's exploratory script, now named in advance (`--explore`):

- E1: no near-copy drop at all.
- E2: only matches where both recorders' two dates are at least 30 days apart; at least 180 days apart.
- E3: naming one of many: is the nearest block on another date the same recorder's? Chance is reported.
- Self-check: the primary recounted with plain loops and a separately written whitener. Same agent, so a
  self-check, not an independent check.

Also reported: recordings, blocks and recorders per arm; background seconds per recording; date gaps; formats; the
near-copy count; undecodable files.

## Synthetic validation

#77's tests cover the harness. A new test under `tests/` checks, without audio, that the dog settings apply inside the
run and in worker processes and are restored afterwards, that the fetch keeps only open-licence sounds once each, that
the stricter gate is a subset of the harness gate and drops frames next to a flagged window, and that check 5 finds a
signature planted in one arm only. These are checks of code, not evidence about dogs.

## Already inspected

- The planner's scout ran one aggregate metadata count through the frozen query (nothing stored): 573 observations,
  424 sounds with an eligible licence, 246 recorders, 37 with sounds on 2 or more dates, 166 recorder-date slots.
- #70 read this query's metadata and texts for its audit and published counts.
- This agent, before writing this plan: the API replies' licence, file and date fields, reduced to the counts above
  (428 eligible sounds and 250 accounts; the scout's 424 and 246 seem to leave out the 4 sounds without a date).
- Container headers only, no samples decoded: all 427 files open. Recordings of scored recorders last 11.9 s
  at the median (10% to 90%: 3.8 to 49.8 s); 144 of 189 last at least 6.7 s. Their codecs: AAC 97, PCM 72, MP3 20.
  Sample rates: 44.1 kHz 107, 48 kHz 50, 8 kHz 21, 192 kHz 6, other 5. The metric recordings are mostly AAC (174 of
  238). The manifest's exact-copy count (9) and the file sizes were also read.
- No audio sample of a dog recording has been decoded or played. No YAMNet score and no feature has been computed on
  any dog recording. The new code was run only on synthetic signals.
- #77's run record, harness, exploratory script and the independent check of #77 were read, including its stricter
  gate result (0.602 on 10 cat observers).

## Known limits

- Recorder accounts stand in for a recorder. One account may use several phones or places, and a household may share
  an account. Dates come from the uploader and may be wrong.
- The frame rule depends on YAMNet. Quiet dog sounds that YAMNet does not mark, such as panting, sniffing, licking,
  collar or claw noise, can stay in the background arm. YAMNet has no dog class for these. The same dog is often
  recorded by the same person. Check 5 addresses only sounds next to flagged windows.
- Uploads pass through iNaturalist and phone apps, which may re-encode them. The same-format check addresses only the
  container and rate.
- The scaling comes from other accounts' recordings, mostly one per account.
- 37 accounts before the audio rules, and dog recordings may be mostly loud barking with little quiet; a weak
  background signature, or too few scored recorders, may end inconclusive.
- Matching two recorders is easier than naming one of many.

## What this decides for the translator

- **If supported:** for dogs too, web background carries who recorded across dates. Dog identity or context tests on
  web audio (DogSpeak, Barkopedia, future collections) need a background arm scored the same way and recorder-held-out
  splits. The README's "Web recordings" caveat extends from cats to dogs.
- **If contradicted:** the cat result does not generalize to these dog recordings at this resolution; the README
  caveat should say it is shown for cats only.
- **If inconclusive:** neither is settled for dogs; a web dog test must still score its own background.

This test says nothing about meaning, feelings or intent.
