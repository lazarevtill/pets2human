# Run: B01 · does a person speak higher just after a dog's play sound?

- Status: **inconclusive** (plan frozen in `2e48719`, harness and pre-scoring amendment in `5622ae4`,
  scored once on 2026-12-22). Human utterances after a dog sound were higher by +2.6 semitones on
  average, but the interval (+0.7 to +4.2) does not clear the planned 1-semitone bar
- Species and scope: dogs; one lab; dog–human play recorded by S02. The recipient is the human
  who speaks. Speaker identity (caregiver or researcher) is not annotated
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; a second Claude agent checked the head, not blind
  ([handoffs](#handoffs-and-track-record))
- Repository commit, runtime version, date, command: plan written on `49cad9a` (main), scored at
  `5622ae4`, 2026-12-22, Python 3.13.13, numpy 2.3.5, scipy 1.16.3. Command: the isolated
  `python -I` form under [reproduce](#reproduce), run from the repository root, where DIR holds
  release files 03, 04 and 05. The plan's `python -I -m` form does not find the package, because
  `-I` drops the current directory from the import path; the scoring run used `python -I` with the
  repository root added explicitly, which is the published form
- Dataset source, pinned version and permitted use: S02, Cuaya and coauthors,
  [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) on the record and in the readme
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  see [S02 in the source ledger](../../SOURCES.md#s02-dog-play-pant). Changes: session audio is
  averaged over channels, high-pass filtered at 60 Hz ([amendment](#amendment-before-scoring-2026-12-22-synthetic-signals-only)),
  cut at annotated human intervals and reduced to one pitch and one level number per interval, then
  to per-dog and pooled aggregates
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  files 03 (session audio), 04 (annotations, reviewed `SecondLayer` only) and 05 (metadata),
  SHA-256 below. Local, non-commercial analysis; no model is fitted. The readme reports that
  caregivers gave explicit consent for public sharing and reuse of identifiable audio and video;
  that covers caregivers' voices only. Some utterances may be the researchers' (the paper says a
  researcher was in the room and sometimes gave guidance); they are among the dataset's authors,
  who released the recordings under CC BY 4.0, but no separate consent for their voices is
  documented. Either way, nothing voice-derived is published:
  no audio, no pitch tracks, no per-utterance values, no dog codes, names or dates. Published:
  code, counts, per-dog differences sorted by size without identifiers, pooled scores and intervals
- Documented basis for each step and any unresolved gap: CC BY 4.0 permits analysis and adaptation
  with credit and a notice of changes; S02 files were analyzed under the same terms in PRs #3, #7,
  #13, #16, #21, #22 and #25 (see their [use-log rows](../../SOURCES.md#use-log)). No gap in the
  license basis; the consent note above covers caregivers' voices only
- Labels and meaning: reviewed annotation intervals. The `calls` tier holds every dog sound (Pant,
  Growl, Grunt, Bark/yelp, Moan, Whine, Cough/woof, Other, Sneeze, Shake); the `noise` tier holds
  "Human" (human vocalizations). These are observed sound events, not situations or intent

| Release file | SHA-256 |
| --- | --- |
| 03 (session audio, zip of WAV files) | `339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389` |
| 04 Annotations.zip | `01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5` |
| 05 Metadata.csv | `20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e` |

## Plan, frozen before any pitch or level was computed

**Question.** During play, is a human utterance that starts within 2 s after a dog sound ends
higher in pitch than the same person's other utterances, by at least one semitone?

**Place in the project.** [B01](../../theories/current/recipient-response.md) asks whether a dog's
sound changes what the listener does next. [PR #7](https://github.com/lazarevtill/pets2human/pull/7)
found that a dog's call does not make a human sound *more likely*. This test asks a different
question about the same listener: whether the *form* of the human sound changes after a dog sound,
as people's pitch rises in speech addressed to dogs. A change would be a recipient response, not a
translation of the dog's sound.

**Claim under test.** Human utterances that follow a dog sound within 2 s are at least one semitone
higher than human utterances with no dog sound in the 2 s before, within the same dog's sessions.

**Competing explanations and predictions**

| Explanation | Primary difference | Duration-matched | Within 30 s blocks | Level difference |
| --- | --- | --- | --- | --- |
| A prosodic reply: people raise pitch after a dog sound | ≥ +1 semitone | similar | similar | any |
| Short exclamations ("good!") follow dog sounds and are higher | above 0 | near 0 | any | any |
| Lively phases raise both dog sounds and the voice | above 0 | any | near 0 | any |
| Louder speech after a dog sound raises pitch as a side effect | above 0 | any | any | above 0 |
| Different speakers talk after dog sounds | either sign | either sign | either sign | any |
| Dog sounds the annotators missed leak into utterances near dog sounds | either sign | any | any | any |
| No link | within ±1 | within ±1 | within ±1 | near 0 |

The last two rivals cannot be separated with these data; see the limits below.

**Units.** Every reviewed `Human` interval that overlaps no `calls` interval (overlap: human start
before dog end and human end after dog start; touching ends do not overlap). For each unit, the
gap is its start minus the latest end of a dog sound ending at or before that start.

- **AFTER:** a dog sound ended 0 to less than 2.0 s before the start.
- **OTHER:** no dog sound ended in the 2.0 s before the start, and the start is at least 2.0 s
  into the session (so the whole 2 s is observed).
- Excluded: units that overlap a dog sound, and the units starting in the first 2 s of a session
  with no dog sound before them.

**Eligibility, counted from the annotations before any audio was read (2026-12-22).** 581 human
intervals in 30 sessions; 236 overlap a dog sound; 3 start in the first 2 s with no dog sound before
them; 140 AFTER and 202 OTHER remain across 17 dogs. A dog is eligible with at least 5 AFTER and
5 OTHER units. **10 dogs are eligible, from 7 recording dates**, with 121 AFTER and 200 OTHER units
(per dog, AFTER/OTHER: 6/5, 6/15, 7/7, 9/5, 10/10, 10/35, 14/70, 17/11, 19/7, 23/35). Every dog was
recorded on a single date. This set is frozen: a dog does not enter or leave it because of pitch.

**Audio and pitch (frozen before any real audio was analyzed).** Each session WAV is read from file
03 and scaled to ±1 by its integer type (float files as stored); the two-channel sessions are
averaged over channels. Each unit is the samples from `round(start × 48000)` to `round(end × 48000)`.

- Frames of 40 ms (1,920 samples) every 10 ms (480 samples), the first at the unit's start, only
  frames that lie wholly inside the unit. Each frame's mean is removed; no window.
- Normalized autocorrelation for lags τ = 80 to 640 samples (600 to 75 Hz):
  `r(τ) = Σ x[t] x[t+τ] / √(Σ_{t<N−τ} x[t]² · Σ_{t≥τ} x[t]²)`.
- A frame is **voiced** if its highest `r` in that range is at least 0.45. Its period is the first
  lag whose `r` reaches 90% of that highest value, moved forward to the local peak it belongs to (an
  octave guard, the same idea as T-9's tracker). F0 = 48000 / period.
- The unit's F0 is the median F0 of its voiced frames. Units with fewer than 5 voiced frames are
  dropped and counted, by class.
- **Semitone value:** `12 × log2(unit F0 / session reference)`, where the session reference is the
  median of the unit F0 values of all kept AFTER and OTHER units of that session.
- **Level:** the unit's RMS over all its samples in dB, minus the median of that over the kept units
  of the same session.

**Primary metric.** For each eligible dog, the median semitone value of its kept AFTER units minus
that of its kept OTHER units, pooling the dog's sessions after the per-session reference. The
primary metric is the mean of this difference over eligible dogs, each dog weighted equally. A dog
with no kept unit in one class after the voicing drop cannot give a difference; it is dropped and
counted. Fewer than 5 such dogs left means no primary test (stop rule).

**Uncertainty.** 95% percentile interval from 10,000 resamples of whole recording dates with
replacement, all of a date's eligible dogs together (B01's `interval()`, seed 20261221). Two-sided
permutation p: AFTER and OTHER labels are shuffled within each dog, keeping each dog's counts, 10,000
draws from `numpy.random.default_rng(20261221)`; p = (1 + draws with |mean| ≥ |observed|) / 10,001.

**Decision rule and falsifier** (on the primary interval only):

- *Supported within scope (a prosodic reply of at least 1 semitone):* the interval lies wholly above
  +1 semitone, or wholly below −1 semitone.
- *Contradicted (falsifier: no reply of that size):* the interval lies wholly within −1 to +1
  semitone.
- *Inconclusive:* anything else. A smaller shift may still exist; it is not what this test asks.

**Forecast, before scoring.** Seven dates give a coarse interval. A 1-semitone shift is large for
within-speaker pitch variation, so contradicted or inconclusive is more likely than supported.

**Also reported, whatever they show; they cannot change the verdict**

1. **Duration-matched subset.** Within each dog, all AFTER–OTHER pairs whose durations differ by at
   most 0.3 s are sorted by that difference (ties by AFTER start, then OTHER start) and taken
   greedily without reuse. A dog with at least 3 pairs gives the median AFTER minus median OTHER
   value of its paired units. Mean over those dogs, date interval as above.
2. **Within 30 s blocks.** Each session is cut into 30 s blocks by unit start. A block with at least
   one kept AFTER and one kept OTHER unit gives median AFTER minus median OTHER. A dog's value is the
   mean over its blocks; dogs with at least one block enter. Mean over dogs, date interval.
3. **Level.** The primary calculation with the level value instead of the semitone value, in dB.
4. Counts: units kept and dropped by class, voiced-frame share by class, dogs entering each estimate,
   and the per-dog primary differences sorted by size, without identifiers.

**Seed, budget and stop.** Seed 20261221 for every resample. One scoring run, at most 2 processes and
about 15 minutes. If the run fails on a software error before writing output, only that error is
fixed, the fix is recorded and the run is repeated; units, frames, thresholds and rules stay as
frozen. No retuning after any score is seen. Stop after the checks above.

**Data already inspected before freezing**

- Annotation counts only, on 2026-12-22: label and tier counts in the reviewed layer, the unit counts
  above, AFTER gaps (10 of 140 start within 0.05 s of a dog sound's end, 31 within 0.25 s) and unit
  durations (median 0.48 s AFTER, 0.58 s OTHER, shortest 0.12 and 0.08 s). Metadata: channels,
  microphones, bit depth and dates per dog.
- Earlier work on the same files: PR #7 (human sounds are not more likely after a call; scored on all
  dogs), PR #13 and #22 (counts), PR #21 (two speech detectors run on the audio of five dogs; only
  detector shares were computed), PR #25 (technical cuts made and deleted unheard). None computed
  pitch or level of human voices. No audio has been listened to for this run.

**Known limits before scoring.** One lab, 10 dogs, 7 dates. The speaker of each utterance is not
annotated, and caregivers and researchers may speak at different times and pitches. An unannotated
dog sound under a human utterance, which is more likely right after a dog sound, could bias its
pitch. The tracker has been checked only on synthetic signals; laughter and whispered speech are
treated like speech. This is a reanalysis of public annotations, not fresh data.

## Amendment before scoring (2026-12-22, synthetic signals only)

Made while writing the harness, before any real audio was read; committed with the code.

1. **High-pass filter.** Each session is filtered with a 4th-order Butterworth high-pass at 60 Hz,
   forward and backward (`scipy.signal.sosfiltfilt`), after channel averaging and before cutting.
   Reason: in the synthetic check, a 20 Hz rumble plus noise made 97 of 97 frames "voiced" at a
   spurious period, because slow signals correlate strongly at every short lag. After the filter,
   0 of 97. Level is measured on the same filtered signal.
2. **Peak rule made exact.** Only interior local maxima of `r` over the lag range count as peaks (a
   lag whose `r` is above the lag before and not below the lag after). Voiced: the highest such
   peak is at least 0.45. Period: the shortest lag among peaks within 90% of the highest. This is
   what "peak" and "moved forward to the local peak" were meant to say; a frame whose `r` only falls
   across the range (pure rumble) now has no peak and is unvoiced.

No threshold, frame, unit, metric or decision value changed.

## Results (scored once, 2026-12-22, at `5622ae4`)

**Verdict: inconclusive under the frozen rule.** The 95% interval of the primary metric runs from
+0.75 to +4.24 semitones. It does not lie wholly above +1 semitone, so a reply of at least one
semitone is not shown; it does not lie within ±1 semitone either, so such a reply is not ruled out.
[Aggregate output](2026-12-22-b01-human-pitch-after-dog.json).

| Estimate | Dogs (dates) | Mean | 95% interval, whole dates resampled |
| --- | --- | --- | --- |
| **Primary:** AFTER minus OTHER, median semitones per dog | 10 (7) | **+2.65** | **+0.75 to +4.24** |
| Duration-matched pairs (within 0.3 s, at least 3 pairs per dog) | 5 (4) | +0.59 | −1.44 to +4.22 |
| Within 30 s blocks holding both classes | 8 (6) | +4.18 | −0.86 to +9.93 |
| Level, AFTER minus OTHER (dB) | 10 (7) | +0.63 dB | −2.76 to +4.64 |

- Within-dog permutation (labels shuffled within each dog, 10,000 draws): two-sided p = 0.064.
- Per-dog primary differences, sorted, without identifiers: −2.00, −1.27, −0.02, +0.16, +1.59,
  +3.22, +4.49, +4.74, +4.93, +10.65 semitones. Seven of ten are above 0, six above +1.
- Voicing: 58 of 121 AFTER units and 87 of 200 OTHER units had fewer than 5 voiced frames and were
  dropped (48% and 44%). Voiced frames made up 26% of AFTER frames and 23% of OTHER frames. Kept:
  63 AFTER and 113 OTHER units. Every eligible dog kept at least one unit of each class, so all 10
  entered the primary metric. 19 sessions were read.
- Eligibility recount by the harness matched the frozen plan exactly: 581 human intervals, 239
  excluded (overlap or session start), 140 AFTER and 202 OTHER across 17 dogs; 10 eligible dogs from
  7 dates with 121 AFTER and 200 OTHER units.

**Self-check.** Separately written code by the same agent reproduced the dog count, the kept counts
and the mean exactly, and gave +0.78 to +4.28 with a different resampler ([handoffs](#handoffs-and-track-record)).

**Reading the controls (they cannot change the verdict).** The duration-matched subset keeps only
5 dogs and shrinks the mean to +0.6 semitones. That fits the rival in which short exclamations,
which follow dog sounds and are higher, carry the difference, but five dogs cannot separate it from
the loss of dogs. Within 30 s blocks the mean stays positive (+4.18, 8 dogs), but its interval
(−0.86 to +9.93) includes 0, so this control neither shows nor excludes that slow changes in
activity over a session produce the difference. Level does not differ clearly, which gives no
support to the louder-speech rival but does not exclude it.

**Exploratory, decided after seeing the results.** The primary interval lies above 0, so a smaller
upward shift is plausible; this test was not built to judge shifts below one semitone, and the
permutation p of 0.064 does not support even that on its own. One dog contributes +10.65 semitones;
without it the mean of the other nine is +1.76. A percentile interval from seven dates is probably
too narrow, not too wide.

**Control outcome and plausible remaining confounds.** The speaker of each utterance is unknown: if
a researcher or the caregiver tends to speak right after dog sounds, a difference between speakers
would look like a reply. Almost half of the units were dropped for weak voicing, and the dropped
share is similar in both classes. An unannotated dog sound under an utterance, more likely just
after a dog sound, could shift its pitch either way. Laughter and exclamations count as speech.

**Synthetic validation (separate from the animal result).** 11 synthetic tests: the tracker finds
80–550 Hz harmonic tones within 0.15 semitone, survives a strong second harmonic, leaves noise and
filtered rumble unvoiced; unit classes follow the 2 s rule at its edges; matching, blocks and the
verdict bounds behave as frozen; a planted +3 semitone shift is recovered as "supported" and a
planted null as "contradicted".

**Conclusion, no stronger than the evidence.** In 10 dogs' play sessions, human utterances that
began within 2 s after a dog sound tended to be higher than other utterances, by about 2.6
semitones on average, but the data do not show that the shift reaches one semitone, and the
duration-matched control, though small, shrinks it. This is a recipient-side observation about
voices, not a reading of what the dog's sound means.

**One next discriminating test.** Attribute each kept utterance to caregiver or researcher, from the
muted video and blind to its timing relative to dog sounds, then rerun the frozen contrast within
the caregiver only, with duration-matched pairs as the primary metric. A shift that survives within
one speaker and matched durations supports a prosodic reply; one that vanishes points to speaker
turns or short exclamations.

## Reproduce

From the repository root. The two commands that read the downloaded data run isolated (`-I`) with
the repository root added to the import path explicitly; the unit tests use synthetic signals only.

```sh
python -m unittest tests.test_b01_human_pitch            # synthetic checks, about 15 s
python -I -c "import sys; sys.path.insert(0, '.'); from pathlib import Path; from experiments.b01_human_pitch import main; main(Path(sys.argv[1]))" DIR > out.json   # about 80 s, 2 processes
python -I -c "import sys; sys.path.insert(0, '.'); from pathlib import Path; from experiments.b01_human_pitch_check import main; main(Path(sys.argv[1]))" DIR        # self-check, about 20 minutes on a busy machine
```

DIR holds release files 03, 04 and 05 under those names; the harness refuses other digests and any
eligibility count that differs from the plan. In the 2026-12-22 cleanup, the isolated harness
command above was rerun and its output was byte-identical to the committed JSON. scipy warns that
some WAV chunks that are not audio are skipped; the audio itself is read in full.

## Sources and permission

S02, *Dog play pant: An annotated dataset of dog vocalizations during dog-human social play*, by
Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge
Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm; collected at the BARKS Lab,
Eötvös Loránd University; annotated by Louisa Pillwax, Csenge Reisinger and Liene Kruskopa and
reviewed by Paula Pérez-Fraga ([Zenodo 10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
release of 2026-10-30; [paper](https://doi.org/10.1038/s41597-026-09095-x)). Terms:
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which permits analysis and adaptation
with credit and a notice of changes. The readme reports caregivers' explicit consent to public
sharing and reuse of identifiable audio and video, which covers caregivers' voices. Researchers'
voices, which some utterances may be, are those of the dataset's authors, who released the
recordings under CC BY 4.0; no separate consent for them is documented, and only aggregates are
published. Subset: files 03, 04 and 05 for the 19 sessions of 10 eligible dogs (all 30 sessions'
annotations were counted).
Actions: audio read locally by script, averaged over channels, high-pass filtered, cut at annotated
human intervals and reduced to one pitch and one level number per interval, then to per-dog
differences and pooled aggregates. Nobody listened to the audio. Published: code, counts, per-dog
differences without identifiers, means and intervals. Not published: audio, pitch tracks,
per-utterance values, file names, dog codes, names or dates. The local copies stay outside Git. No
gap in the license basis for this use.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01, after
  [PR #7](https://github.com/lazarevtill/pets2human/pull/7); plan `2e48719`, harness `5622ae4`;
  [PR #45](https://github.com/lazarevtill/pets2human/pull/45)
- Track owner / data steward / analyst / checker: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) for @lazarevtill as data steward and analyst (role overlap); checker: a second Claude
  agent (Opus 5.5), not blind (it read the PR)
- Output from each role and unresolved responsibility: steward verified the three file digests, the
  terms and consent, and counted eligibility from annotations before reading audio; analyst froze
  the plan, wrote the harness and tests, amended two tracker details before scoring, scored once and
  wrote this record. The checker checked head `f3ff9a3` on 2026-12-22 and passed it with minor
  issues: it confirmed the commit order (plan, then harness and amendment before any audio was
  read, then results) and that the frozen plan text is unchanged, grepped the diff for file names,
  dog names and dates (none), read the harness against the plan, matched every published number to
  the JSON, reran the tests and link checker, reran the harness with `python -I` on the pinned files
  (output byte-identical to the committed JSON) and reran the self-check (same mean, +0.78 to
  +4.28). Its four minor issues were fixed in a cleanup on 2026-12-22 without rescoring: the
  notice of changes now names the 60 Hz filter; the consent note no longer claims to cover
  researchers' voices; the reproduce commands that read data are the isolated `-I` form (the
  harness form rerun, byte-identical); and the 30 s block reading now states that its interval
  includes 0. Unresolved: a replay from independently written code by someone other than the
  analyst, a blind check, and speaker attribution
- Independent replay or self-check; separate fresh-data replication if any: the checker's rerun of
  the committed harness above, plus a self-check by the same agent with separately written code
  ([`b01_human_pitch_check.py`](../../experiments/b01_human_pitch_check.py)):
  units found by bisection, a time-domain tracker computed one lag at a time, and numpy date
  resampling; it shares only the audio reader and filter. It reproduced 10 dogs, 63 and 113 kept
  units and the mean of +2.6491 exactly, and gave +0.78 to +4.28 with its own resampler, the same
  verdict. Neither is an independently written replay, and neither is a replication on new dogs or
  people
- Links to contribution log, source-use row and proposed discovery impact: [LOG](../../LOG.md),
  [SOURCES use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS](../../DISCOVERY_REVIEWS.md): no
  discovery changed
