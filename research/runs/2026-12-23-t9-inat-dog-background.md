# Run: does the background of open dog recordings identify the recorder on another date?

- Status: **supported within scope** (plan frozen in `a4f0c24`; harness committed in `7a19ab5` before scoring and
  scored once from it). Independently checked at `9f3cb74`: every number reproduced, decision pass
  ([check](https://github.com/lazarevtill/pets2human/pull/87#issuecomment-7978253364); see
  [Changes after independent check](#changes-after-independent-check-2026-12-23))
- Species and scope: dogs; iNaturalist sound recordings of domestic dogs from recorder accounts that uploaded sounds on
  2 or more dates
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5), one agent, acts
  as track owner's agent, data steward, analyst and first self-checker. A separate checker agent replayed the PR at
  `9f3cb74` and passed it
- Repository commit, runtime version, date, command: plan written on `9c9343b` (origin/main), 2026-12-23. Python 3.13,
  packages as in [#77's requirements](../../experiments/inat_background_recorder_requirements.txt). Planned command,
  from the repository root: `python -m experiments.inat_dog_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR`
- Dataset source, pinned version and permitted use: iNaturalist dog sounds of #70's
  [frozen query](https://api.inaturalist.org/v1/observations?taxon_id=47144&sounds=true&without_taxon_id=924041&created_d2=2026-12-22),
  fetched 2026-12-23. Source ID [S316](../../SOURCES.md#source-ledger), the dog counterpart of S88; the SOURCES.md
  use-log row names the source in full. S65 YAMNet for frame gating. Details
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
- Results: see [Results](#results)
- Control outcome and plausible remaining confounds: see [Results](#results) and [Conclusion](#conclusion)
- Reproduction artifacts: [`experiments/inat_dog_sounds_fetch.py`](../../experiments/inat_dog_sounds_fetch.py) (fetch,
  SHA-256 `843d2ff6…10bd`, published unchanged in the harness commit),
  [`experiments/inat_dog_background_recorder.py`](../../experiments/inat_dog_background_recorder.py),
  [exploratory script](../../experiments/inat_dog_background_recorder_explore.py),
  [test](../../tests/test_inat_dog_background_recorder.py), [aggregate JSON](2026-12-23-t9-inat-dog-background.json)
- Conclusion: see [Conclusion](#conclusion)
- One next discriminating test: see [Next test](#next-test)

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

## Results

Everything above this heading is the frozen plan of `a4f0c24`. Only the status line, the role line and the template
fields that point to the sections below have changed.

**Verdict under the frozen rule: supported within scope.** Quiet background matched dog recordings to the same
recorder account across dates far better than chance. The forecast was about 0.7; the estimate is higher.

The harness was scored once from `7a19ab5` (2 minutes with 2 processes, both passes). Nothing was rerun or changed
after scoring.

### Who was scored

| Stage | Recordings | Recorders with 2+ dates |
| --- | --- | --- |
| 427 files; 9 exact copies dropped; 4 MP3 files could not be decoded | | |
| Scored recorders' recordings, decoded | 186 | 36 (37 before decoding; corrected after the independent check) |
| After the near-copy rule (0 dropped) | 186 | |
| In blocks of recorders with 2+ background dates | 52 (43 blocks) | **11** |

Most dog recordings are short or mostly loud. Background per scored-recorder recording had a median of 0.7 s
(10% to 90%: 0.0 to 6.2 s), so only 52 of 186 reached 2 s. That left 11 scored recorders, just above the stop rule
of 10. Metric recordings: 228, of which 59 had 2 s of background and set the background scaling, and 123 the dog-frame
scaling. Two dates of the same recorder were a median 299 days apart (10% to 90%: 15 to 1,037). The 52 recordings came
in 9 codec and rate combinations (AAC 32, MP3 10, PCM 10); 4 of the 11 recorders used more than one.

### Primary and named checks (checks uncorrected)

| Test | Recorders, pairs | Estimate | 95% interval | p |
| --- | --- | --- | --- | --- |
| **Primary: background, chance 0.50** | 11, 55 | **0.831** | **0.702 to 0.954** | 0.0001 |
| 1. Discordant dates only (time drift would push this below 0.5) | 10, 25 | 0.835 | 0.649 to 1.000 | 0.0002 |
| 2. Same codec and sample rate in all four blocks | 4, 6 | 0.922 | 0.667 to 1.000 | 0.0025 |
| 3. Same blocks: background | 7, 21 | 0.864 | 0.706 to 0.988 | 0.0004 |
| 3. Same blocks: louder dog frames (not dog identity) | 7, 21 | 0.675 | 0.401 to 0.920 | 0.074 |
| 3. Dog frames minus background | 7, 21 | −0.189 | −0.505 to +0.035 | |
| 4. Cosine AUC, mean over recorders, chance 0.50 | 11 | 0.765 | 0.643 to 0.881 (approximate) | |
| 5. Same blocks: harness background gate | 7, 21 | 0.812 | 0.622 to 0.991 | 0.001 |
| 5. Same blocks: harness gate thinned to the strict frame count | 7, 21 | 0.831 | 0.610 to 1.000 | 0.0006 |
| 5. Same blocks: stricter gate | 7, 21 | 0.806 | 0.573 to 0.988 | 0.0017 |
| 5. Strict minus thinned | 7, 21 | −0.025 | −0.059 to 0.000 | |
| 5. Strict minus harness gate | 7, 21 | −0.006 | −0.111 to +0.154 | |

p = 0.0001 is the smallest possible with 10,000 orders. Neither a drift over the years nor a single file format
explains the match, though check 2 rests on 4 recorders. Where both could be measured, the louder dog frames matched
the recorder no better than the quiet background, with a wide interval.

**Check 5, the rival test for leftover dog sound.** Unlike for cats, the stricter gate barely moved the match: 0.806
against 0.831 for the harness gate thinned to the same frame count, a drop of 0.025 (−0.059 to 0.000) on the same 7
recorders. For cats, #77's checker found 0.602 against 0.718 on 10 observers. So for these dog recordings, quiet
frames next to windows YAMNet flags as dog or voice carry little of the match. Quiet dog sounds that YAMNet never
flags (panting, sniffing, collar noise) are not tested by this check.

### Named secondary checks (from #77's exploratory script, named in the plan)

| Check | Recorders, pairs | Estimate | 95% interval |
| --- | --- | --- | --- |
| E1. No near-copy drop (no near copies were found, so the same as the primary) | 11, 55 | 0.831 | 0.702 to 0.954 |
| E2. Both recorders' dates at least 30 days apart | 9, 36 | 0.785 | 0.636 to 0.937 |
| E2. Both at least 180 days apart | 8, 28 | 0.785 | 0.630 to 0.931 |
| E3. Nearest block on another date is the same recorder's (chance 0.069) | 11 | 0.406 | 0.192 to 0.630 |

**Self-check.** The loop recount with a separately written whitener gave 0.8309 on 11 recorders and 55 pairs,
identical to the harness. This is a second implementation by the same agent, not an independent check. The dog
settings were also confirmed inside a worker process on synthetic audio before scoring. Tests: `python -m unittest
discover -s tests` passes in the shared venv (494 run, 1 skipped) and without third-party packages (470 run, 267
skipped). In a venv with only the pinned packages, 3 C01 tests that need scikit-learn error, with or without this PR's
changes. The exploratory script and its stratified-shuffle test were added after scoring.

### Exploratory, chosen after seeing the result

[`experiments/inat_dog_background_recorder_explore.py`](../../experiments/inat_dog_background_recorder_explore.py), on
the private features of the scored run. X2 and X3 copy the idea of #77's checker's format checks; the code is new.
These cannot change the verdict.

| Check | Result |
| --- | --- |
| X1. Leave one recorder out (11 runs) | 0.801 to 0.874 |
| X2. Background shuffled only among blocks with the same set of codec and rate (9 strata; 2 blocks alone in theirs; 5 strata, with 13 of the 43 blocks, hold one recorder only) | 0.831 (the overall estimate, not a within-format effect size), p = 0.0036 |
| X3. File format alone (one-hot codec and rate per block), swap test | 0.901 (0.783 to 0.979), p = 0.0001 |

File format alone matches recorders even better than background: most accounts keep one phone app or file type.
X2 holds format fixed and the background still matches the recorder (p = 0.0036). But X2 only changes the null; its
0.831 is the overall estimate. In 5 of the 9 strata (13 of 43 blocks) one recorder used that format alone, so there
format and recorder cannot be told apart. The independent checker centred each format's blocks on their mean and
scored the 7 recorders in formats shared by 2 or more recorders: 0.749 (0.471 to 0.956), p = 0.011 (exploratory, the
checker's code). So some of the match holds within a format, but that interval reaches chance. Format and phone
remain entangled, and the strata are small.

## Conclusion

In open iNaturalist recordings of dogs, in pairwise tests, the quiet part that YAMNet did not mark as dog or voice
matched the same recorder account across dates: pairwise accuracy 0.83 (0.70 to 0.95; chance 0.50), 11 recorders,
median gap 299 days. This repeats #77's cat result (0.77, 20 observers) on a different species and recording set, with
the same frozen harness and decision rule. The match held where time drift works against it, across gaps of 180 days
or more, and when any one recorder was left out. Shuffling background only among blocks of the same file format
still gave p = 0.0036, but in 5 of 9 formats only one recorder took part; within formats shared by 2 or more
recorders, the checker's format-centred rescore gave 0.749 (0.471 to 0.956; 7 recorders), so the within-format
match is uncertain. Naming one recorder among 11 from the nearest block on another date worked 41% of the time,
against 7% by chance. A recorder account stands in for a recorder; it is not a person, and it is not a dog.

The stricter gate, the check that weakened the cat result, barely changed this one (−0.025, −0.059 to 0.000,
7 recorders). The louder dog frames had a lower point estimate. The interval includes a small gain (−0.19, −0.50 to +0.04,
7 recorders). This is a finding about recordings and recorders, not about dogs. It says nothing about meaning,
feelings or intent.

**Strongest surviving confounds.** (1) File format and phone: format alone matches recorders at 0.90, and only 4
recorders could be scored within one format. The within-format checks (exploratory) suggest format is not all of it,
but the format-centred rescore on 7 recorders reaches chance. The checker found that the level of the quiet frames
alone matches at 0.785 (0.642 to 0.899): much of the match is how loud the quiet parts are, which points to the
phone, the app's gain or the room, not to the dogs. (2) Quiet dog sounds that YAMNet has no class for, from the same
dog recorded by the same person. Dropping windows that YAMNet tags as panting, sniffing, whimpering and similar
classes left the match unchanged (0.827, the checker's exploratory check); untagged sounds are still untested.
(3) Phone and place cannot be separated: one account usually records with one phone in one home.

**Evidence strength: moderate within scope.** One frozen primary test with the interval well above 0.5, p at the
floor, a self-check that reproduces it exactly, an independent check that reproduced every number, and named rival
checks that hold. Against it: 11 recorders, just above the stop rule; checks 2, 3 and 5 rest on 4 to 7 recorders; the
within-format match is uncertain; the gate was not checked by ear. The level check is consistent with similar recording conditions across dates.
It cannot isolate device, location, recording habits or untagged sounds. Account overlap with #77 was not ruled out.

**For the translator.** On web dog recordings, as on web cat recordings, recorder and animal are confounded. A dog
identity or context test on such data (DogSpeak in [T-65](https://github.com/lazarevtill/pets2human/pull/83),
Barkopedia, future collections) needs a background arm scored with the same statistic, a file-format control and
recorder-held-out splits. The README's "Web recordings" caveat now has a dog replication.

## Next test

Separate file format from phone and room. Pool this sample with #77's cat sample (S88) and keep only date pairs where
the recorder's codec or sample rate changed between the two dates. If the background still matches the recorder there,
the format is not the carrier; if it falls to 0.5, it is. Frozen thresholds as here; recorders as the unit.

## Changes after independent check (2026-12-23)

A separate checker agent replayed `9f3cb74` in a fresh worktree with its own venv and the pinned packages
([check](https://github.com/lazarevtill/pets2human/pull/87#issuecomment-7978253364)). It reproduced every field of
the main and `--explore` JSON, recounted the primary through its own YAMNet scoring path (0.8309 again) and checked
the diff for private data. Decision: pass. The verdict under the frozen rule stands. The frozen plan above is
unchanged; the earlier wording is in Git history.

1. **X2 did not reproduce exactly.** `stratified()` looped over `set(strata)`, whose order follows Python's string
   hash seed. The checker got p = 0.0031 to 0.0039 across seeds. The loop now runs over `sorted(set(strata))`, and a
   new test checks that the shuffles are the same under 4 hash seeds. The fixed script gives p = 0.0036 under every
   seed tried (0 to 3 and unset), the same value as first reported, which came from one unpinned seed. Because the
   random stream after X2 moved, X3's interval is now 0.7830 to 0.9792 (was 0.7826); its estimate and p are
   unchanged. The JSON's exploratory block is updated.
2. **Miscount.** The 186 decodable recordings of scored recorders come from 36 accounts, not 37. One two-date
   account lost both its files to the MP3 decode errors. The "Who was scored" table and the SOURCES.md row are fixed.
   The plan's 37 counts accounts before decoding and stays as written.
3. **X2's estimate is not a within-format effect.** X2 changes only the null; 0.831 is the overall estimate. In 5 of
   the 9 strata (13 of 43 blocks) one recorder used that format alone, so format and recorder cannot be told apart
   there. The script now prints these two counts. The X2 row, the paragraph below it, the Conclusion and the
   confounds now say so and cite the checker's format-centred rescore (below).
4. **Check 5 wording.** "Did not weaken this one" is now "barely changed this one": strict minus thinned is −0.025
   (−0.059 to 0.000), a small drop.
5. **Ledger row.** No source ID was reserved for this run at that revision; S316 and its ledger row (the dog
   counterpart of S88) were added later (note below).

**The checker's own rival tests** (exploratory, chosen after seeing the result; its code is not in this repository):

| Check by the checker | Recorders | Result |
| --- | --- | --- |
| Also drop windows where Breathing, Gasp, Pant, Snort, Sniff, Whimper, Wail, Crying, Wild animals or Canidae score above 0.1 (median 0% of background frames removed) | 11 (42 blocks) | 0.827, against 0.825 for the harness gate and 0.825 thinned to the same count |
| Level only: mean log energy of the quiet frames, one number per block | 11 | 0.785 (0.642 to 0.899), p = 0.0001 |
| Shape only: mean cepstra 1–12, without the SDs | 11 | 0.776 (0.605 to 0.928) |
| Digital silence | | not the cause: no recording had half its background below 1 LSB RMS |
| Format removed: each format's mean block vector subtracted | 11 | 0.546 (0.285 to 0.815), but this removes all identity in the 13 single-recorder blocks by construction |
| Format removed, only the formats shared by 2 or more recorders | 7 | 0.749 (0.471 to 0.956), p = 0.011 |

So quiet dog sounds that YAMNet tags under these classes do not carry the match; untagged ones are still untested.
Much of the match comes from how loud the quiet parts are. Some of it holds within a format, but that interval
reaches chance. In the checker's words, the result shows that the recording chain persists across dates. That is one interpretation of the level match. The device and location remain confounded.

**Rerun for this revision.** From this revision, with a fresh private output folder and the pinned packages, the main
run took 75 s with 2 processes. Its JSON, the `--explore` JSON and the private feature files equal those of the
scored run. The exploratory script gives the same output under `PYTHONHASHSEED` 0 to 3 and unset. Tests:
`python -m unittest tests.test_inat_dog_background_recorder` 7 OK; `python -m unittest discover -s tests` in the
shared venv 495 run, 1 skipped, OK; without third-party packages (Python 3.13) 471 run, 268 skipped, OK. In the venv
with only the pinned packages the same 3 C01 tests that need scikit-learn error, as before.

2026-12-23: source ID S316 assigned to the iNaturalist dog sounds; ledger row added and the "no source ID"
placeholders replaced. No number or verdict changed.

## Handoffs and track record

- Track ID: T-9 (recorder background), parent [PR #77](https://github.com/lazarevtill/pets2human/pull/77) and the
  README "Web recordings" finding. Plan commit `a4f0c24`; harness `7a19ab5` (scored once).
  [PR #87](https://github.com/lazarevtill/pets2human/pull/87).
- Track owner's agent, data steward, analyst and first self-checker: Claude Code (Opus 5.5), one agent in all roles,
  for @lazarevtill. It checked the terms, fetched and pinned the data, froze the plan, wrote the wrapper, check 5 and
  tests, scored once, ran the named and exploratory checks and wrote the records.
- Independent checker: a separate agent replayed `9f3cb74` in a fresh worktree with its own venv and recounted the
  primary through its own scoring path
  ([check](https://github.com/lazarevtill/pets2human/pull/87#issuecomment-7978253364)). Decision: pass; five small
  record fixes, none changing the verdict. This revision addresses every finding; see
  [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Unresolved: no human listened to the frames. Source ID: S316 (ledger row added 2026-12-23).
- Reproduction, from the repository root with the pinned packages
  ([requirements](../../experiments/inat_background_recorder_requirements.txt)) and `OMP_NUM_THREADS=2`:
  `python -m experiments.inat_dog_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR` (about 2 minutes with 2
  processes), then `python -m experiments.inat_dog_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR --explore` and
  `python -m experiments.inat_dog_background_recorder_explore CACHE_DIR OUT_DIR`, and
  `python -m unittest tests.test_inat_dog_background_recorder`. CACHE_DIR is the shared cache `inaturalist-dogs/`
  (427 sounds, manifest SHA-256 `44ae2d37…8c1f`); to rebuild it, `python -m experiments.inat_dog_sounds_fetch
  CACHE_DIR` (files the server no longer serves will differ). YAMNET_DIR is S65. OUT_DIR is a new private folder.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) (S316 ledger and use-log rows),
  [discovery review](../../DISCOVERY_REVIEWS.md), README "Web recordings".
