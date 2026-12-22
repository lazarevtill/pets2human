# Run: does a random event split overstate play-sound classification on dogs from held-out dates?

- Status: **H2 supported here, at the margin**: scored once on 2026-12-22 at commit `c85b75b`
  after a [delay at the training guard](#scoring-delay-note-2026-12-22); the gap clears the
  frozen 0.05 bar by about 0.001. See [Results](#results-2026-12-22). Plan frozen in `c51211a` and
  unchanged
- Species and scope: dogs; S02 Dog play pant only; reviewed sound-type labels during
  dog–human social play in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; a second Claude agent checked the
  result at `9246e71` ([Handoffs](#handoffs-and-track-record))
- Repository commit, runtime version, date, command: plan commit `c51211a`; harness and tests
  committed in `c85b75b` before scoring; Python 3.13.13, numpy 2.3.5, scipy 1.16.3, scikit-learn
  1.7.2; scored 2026-12-22 with `python -I experiments/s02_split_inflation.py DATA_DIR`. Support
  recount: `python -I experiments/s02_event_counts.py DATA_DIR`
- Dataset source, pinned version and permitted use: S02, Zenodo
  [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows analysis and
  adaptation with credit and a notice of changes. Files, checked by SHA-256 before use:
  `03 Play session recordings.zip` (`339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389`,
  MD5 `655f4ea80ebdc1c2cd5ac0c7eee4b5d3`, the copy PR #21 pinned), `04 Annotations.zip`
  (`01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5`, MD5
  `d6905fd9a6db21afa96b91a3d58a311d`) and `05 Metadata.csv`
  (`20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e`, MD5
  `21081dc58e2d158512462b768ec0b2e7`)
- Creator, collection and annotation credits: Laura V. Cuaya and coauthors, collected at the
  BARKS Lab, Eötvös Loránd University; annotators Louisa Pillwax, Csenge Reisinger and Liene
  Kruskopa; reviewer Paula Pérez-Fraga ([credit](../../SOURCES.md#s02-dog-play-pant))
- Exact input subset, intended actions, commercial status, consent and limits on public
  outputs: all 30 play-session WAVs, the reviewed (second-layer) annotation tables and the
  metadata. Audio is read locally from the archive without extracting it, cut into 0.3 s
  windows, reduced to 26 summary numbers per window and used to fit local, non-commercial
  classifiers. The readme reports caregiver consent for sharing and reuse. Only aggregate
  counts and scores are published: no audio, features, predictions, models, file names, dog
  codes, names or dates
- Labels and meaning: the reviewer's sound category for an annotated dog sound (an observed
  acoustic event type). It is not a situation, an intent or a translation

## Plan, frozen before any audio was read

**Question.** For the reviewed play-sound types Pant, Growl, Grunt and Other, how much higher
does a classifier score when events are split at random than when whole recording dates are
held out? This is [H2](../../docs/protocol.md) for event types, on the T-6 track. [PR
#6](https://github.com/lazarevtill/pets2human/pull/6) answered it for DogSpeak breed labels
(dogs held out); here the label is an acoustic event type, the source is different, and the
held-out unit is the recording date.

**Why this matters for the translator goal.** Any sound-type step in a translator will meet new
dogs on new days. If random event splits are optimistic for event types too, every S02 or similar
result scored that way needs a held-out date or dog to be believed.

**Claim under test.** H2 for event types: a random event split overstates transfer to dogs
recorded on a date the model never heard.

**Competing explanations and predictions**

| Explanation | Random (R) | Sessions held out (S) | Dates held out (G) |
| --- | --- | --- | --- |
| Types sound alike across dogs and days; little leakage | ≈ G | ≈ G | baseline |
| Neighbouring events of the same bout or session share sound | > S | ≈ G | baseline |
| The dog, its day, room setup or microphone carries the score | > G | > G | baseline |

**Unit and eligibility.** One reviewed event on the `calls` tier of the second annotation layer,
labelled `Pant`, `Growl`, `Grunt` or `Other`. Excluded labels: `Bark/yelp` (48), `Moan` (33),
`Sneeze` (25), `Whine` (13), `Cough/woof` (10), `Shake` (7). No background requirement. The
window is `[onset, onset + 0.3 s]` whatever the annotated length: events shorter than 0.3 s use
their available length padded with the audio that follows. An event whose window runs past the
end of its recording is dropped and counted (metadata durations predict none).

Support, counted before any audio was read: Pant 1,294, Growl 198, Grunt 163, Other 264
(1,919 events), 30 sessions, 17 dogs, 11 recording dates. Pant occurs on 11 dates, Growl on 7,
Grunt and Other on 10 each; Growl in 13 sessions of 10 dogs. Events shorter than 0.3 s:
Pant 102, Growl 26, Grunt 77, Other 99.

**Audio and features.** Each session WAV is read from the archive with `scipy.io.wavfile`,
channels averaged, put on the 16-bit integer scale (16-bit samples as is, 32-bit integer samples
divided by 65,536, floating-point samples multiplied by 32,768) and resampled from 48 to 16 kHz
with `scipy.signal.resample_poly(x, 1, 3)`. Windows are cut at `round(t × 16000)`, 4,800
samples. Features: `c01_handle_control.summary` unchanged (C01's cepstral summary: mean and
population SD of 13 cepstral coefficients, 26 numbers). It was written for 8 kHz, so at 16 kHz
its frames are 12.5 ms every 5 ms and its 20 bands cover 200–7600 Hz. No duration feature.

**Classifier, identical in every arm and fold.** `StandardScaler` fitted on the training
events, then `LogisticRegression(C=1, max_iter=5000, class_weight="balanced")`, otherwise
scikit-learn 1.7.2 defaults (lbfgs, L2). Nothing is tuned, so there is no validation set.

**Arms (splits and groups).** Each arm predicts every eligible event once per fold draw.

- **R, random events:** `StratifiedKFold(5, shuffle=True, random_state=seed)` over events,
  stratified by class, repeated for seeds 20261221 to 20261230 (10 draws).
- **S, sessions held out (intermediate):** `GroupKFold(5)` over the 30 sessions (scikit-learn
  1.7.2, no shuffling, so the assignment is deterministic). A dog's other session on the same
  date can be in training.
- **G, dates held out:** leave one recording date out, 11 folds. Every dog was recorded on one
  date, so each fold holds out whole dogs, their sessions and that day's setup.

**Primary metric.** Pooled 4-class macro-F1 per arm: macro-F1 of the confusion table summed over
all held-out events. For R, the mean over the 10 seeds of each seed's pooled macro-F1.
**Primary quantity: gap = R − G.**

**Uncertainty.** 95% percentile interval from 10,000 resamples of the 11 dates with replacement,
seed 20261221. In each resample both arms' pooled macro-F1 are recomputed from the stored
out-of-fold predictions restricted to the resampled dates (a date drawn twice counts twice); R is
again the mean over its 10 seeds. This is a **fixed-prediction interval**: models are not refitted,
so it ignores variation from refitting on other dates.

**Decision rule (fixed before scoring)**

- *H2 supported here:* the gap interval lies above 0 **and** the gap is ≥ 0.05.
- *Counterexample to H2 for event types:* the gap interval includes 0 and its upper end is
  below 0.05, or the whole interval lies below 0.
- *Inconclusive:* anything else.

**Also reported, whatever they show; none changes the verdict**

1. Each arm's macro-F1 and date-resample interval; R − S and S − G with intervals from the same
   resamples.
2. Per-class F1 and confusion tables for every arm (R: per-class F1 averaged over seeds,
   confusion summed over seeds).
3. The spread of R over its 10 seeds (minimum and maximum pooled macro-F1).
4. Leakage share: the share of R-arm test events with a same-session training event whose onset
   lies within 5 s (|Δ onset| ≤ 5 s), mean and range over seeds; also the same share restricted
   to training events of the same class.
5. Label prior for G: guessing in proportion to each fold's training class counts, mean pooled
   macro-F1 over 1,000 draws (seed 20261221). Context only.
6. Per date (numbered by event count): support and correct counts for G, and mean correct counts
   for R over seeds.

**Rival explanations kept open.** A gap would not say which of dog identity, bout adjacency,
date-specific room or microphone setup (3 of 30 sessions use a cardioid microphone), annotator
conventions (annotators were assigned per session) or class-mix shift between dates causes it.
Holding out a date also shifts the class mix (Growl is on 7 dates), which can lower G for reasons
other than shortcuts. A small or absent gap would not show the features capture sound type well:
both arms could be poor. Pant labels mostly mark whole bouts, and the 0.3 s window sees only
their start. Nothing here bears on what the sounds mean to a dog.

**Data already inspected before freezing.** By this run: the three files' checksums, archive
member and table counts, metadata fields (sessions, dogs, dates, microphones, durations),
calls-tier label counts, the per-class support, dates, sessions and dogs quoted above, and counts
of events shorter than 0.3 s. No audio sample was read and no model was fitted. Earlier runs in
this repository read S02 audio for other questions ([D01](2026-12-21-d01-pant-boundaries.md),
[speech detectors](2026-12-21-s02-speech-detectors.md), [movement](2026-12-21-play-sound-next-movement.md)).
The open draft [PR #39](https://github.com/lazarevtill/pets2human/pull/39) plans a vocal-vs-background
test on a subset of the same events with dates held out; its plan and code were read, no scores
from it were seen, and none of its code is used here. The dataset paper's per-category counts are
known.

**Independence from PR #39.** That test asks whether the sound beats its background with dates
held out. This one asks how much a random split inflates the score, uses every eligible event
(no clean-background requirement) and a different fit setting, and shares only the source.

**Known limits before scoring.** Eleven dates are few, and Growl comes from 7 of them, so the
interval may be wide. All dogs are young and recorded in one laboratory. Pant dominates (67%),
and balanced class weights trade accuracy for the rarer classes. The D01 reserved dates were
spent on D01; nothing here is tuned, so no reserved set is needed.

**Budget and stop.** One scoring run, at most 2 processes and about 15 minutes. A crash before
any score is printed may be fixed and rerun, and the fix recorded. Nothing is changed after scores
are seen; anything decided later is labelled exploratory.

## Blocker, 2026-12-22

Added after the plan commit; the plan above is unchanged.

The data check passed before the plan was frozen: the three local S02 files match the SHA-256
digests above, the archive holds 30 session WAVs matching the 30 metadata rows and 30 reviewed
tables, and the support counts are as quoted. CC BY 4.0 allows this local analysis with credit.

Writing `experiments/s02_split_inflation.py` was then refused by the local ml-pipeline training
guard (a pre-write hook): "evaluating on the test split is locked until Gate C". The git-ignored
`ml_pipeline/PIPELINE.md` in this worktree holds the three gate lines the run's instructions
supplied, word for word. They contain "without waiting", and the guard's negation filter treats
any gate line containing "waiting" as not approved, so Gates A, B and C all read as unapproved.
[#33](https://github.com/lazarevtill/pets2human/pull/33),
[#34](https://github.com/lazarevtill/pets2human/pull/34) and
[#37](https://github.com/lazarevtill/pets2human/pull/37) stopped on the same cause. As the
instructions require, the guard was neither switched off nor worked around: no harness was
written by another route, no audio was read and no model was fitted.

**Exact missing input.** A gate entry for this worktree that the guard accepts (Gates A, B and
C, or the matching overrides), recorded by the user. Alternatively, the user runs the scoring
step. Once that exists, the next owner writes the harness and its synthetic tests exactly as
frozen above, commits them before scoring and scores once.

## Notes after the independent check, 2026-12-22

Added after the check of `f75a670` and before any score. The plan above is unchanged; nothing
here changes the arms, the metric or the decision rule.

**Rival explanation to state with any verdict: unequal training size.** R and S train on about
80% of the events in each fold (5 folds); G leaves one of 11 dates out, so it trains on about
91% of the events on average. More training data favours G, which pushes R − G and S − G toward
0 and makes the counterexample branch slightly easier to reach. A counterexample or inconclusive
verdict must name this. A date split with 5 folds would separate it; if run, it is exploratory.

**Reproduction artifacts (public, payload-free).** `python -I experiments/s02_event_counts.py
DATA_DIR` checks the SHA-256 and MD5 digests of files 03, 04 and 05, matches the 30 archive
WAVs, 30 metadata rows and 30 reviewed tables by name, and prints only aggregate counts. It reads
archive member names, the reviewed tables and the metadata, the same inputs listed under "Data
already inspected", and no audio sample. Run on the local files on 2026-12-22, it reproduced every
count quoted in the plan: calls-tier labels (the one `Cough/woof` label with a trailing
non-breaking space counts as `Cough/woof`), per-class support, dates, sessions and dogs, events
shorter than 0.3 s, 3 cardioid sessions and 0 windows past the end of a recording.
`tests/test_s02_event_counts.py` checks it on a synthetic fixture. No scoring artifact exists yet.

**One next discriminating test.** Once a gate entry the guard accepts exists, score the frozen
plan once. The pattern of R, S and G separates bout or session adjacency (R > S ≈ G), dog, day
or microphone shortcuts (R and S > G), and transfer (R ≈ G).

## Scoring delay note, 2026-12-22

Scoring was delayed because the local training guard refused the orchestrator's first override
wording: the gate lines contained "without waiting", which the guard reads as not approved (see
[Blocker](#blocker-2026-12-22)). That was a wording problem in the run's instructions, not in the
plan. The plan text above is unchanged since `c51211a`. A second runner agent (Claude Code, Opus
5.5) resumed the run on 2026-12-22 under a gate entry the guard accepted, which records the user's
approval of fully automatic research for this batch. Before writing code it confirmed from the
branch history that no harness, result file or score existed, and reran the support recount on
the local files: same digests and counts (1,919 events, 30 sessions, 17 dogs, 11 dates, 0 windows
past the end). It then wrote the harness and tests, committed them in `c85b75b` and scored once.

Implementation choices the plan left open, all fixed in `c85b75b` before any score:

- **Exploratory arm G5:** `GroupKFold(5)` over dates, so about 80% of events train, as in R and S.
  It tests the training-size rival named [after the check](#notes-after-the-independent-check-2026-12-22)
  and does not enter the verdict.
- Dates are numbered 1–11 by descending event count (ties broken by the date, which is never
  published); the date resample draws on that numbering.
- Pooled macro-F1 is the mean of the four per-class F1 values of the summed confusion table
  (C01's `macro_f1`). The verdict is taken on unrounded values.
- Run as `python -I` (which leaves the repository off the import path), the script adds the
  repository root itself, to reuse C01's `summary` and `macro_f1` unchanged.

## Results, 2026-12-22

**On these play sessions, a random event split overstated 4-class sound-type macro-F1 by 0.051
(95% date-resample interval 0.020 to 0.060) relative to holding out whole recording dates. By the
frozen rule this is "H2 supported here", but only just: the gap clears the 0.05 bar by about
0.001, and the interval reaches down to 0.020.** Most of the gap already appears once whole
sessions are held out; a small dog, day or microphone effect is not excluded.

Scored once at commit `c85b75b` in 1 min 40 s, one process. Output
[`2026-12-22-s02-event-split-inflation.json`](2026-12-22-s02-event-split-inflation.json), SHA-256
`b9a6d00688e391a2e23880960741b44681d66c9534955c84829849462268cc7b`. 1,919 events (Pant 1,294,
Growl 198, Grunt 163, Other 264), 30 sessions, 11 dates; no window ran past the end of its
recording. SciPy warned that it skipped a non-audio WAV chunk it did not recognise; the sample data
were read.

| Arm | Pooled macro-F1 (95% interval) | Accuracy | Training share per fold |
| --- | --- | --- | --- |
| R, random events (mean of 10 seeds; seeds 0.531–0.547) | 0.537 (0.472–0.565) | 0.592 | 0.80 |
| S, sessions held out | 0.498 (0.428–0.535) | 0.557 | 0.80 |
| G, dates held out | 0.486 (0.440–0.516) | 0.556 | 0.91 |
| G5, dates held out in 5 folds (exploratory) | 0.485 (0.435–0.513) | 0.551 | 0.80 |
| Label prior for G (mean of 1,000 draws) | 0.240 | | |

| Difference | Value (95% interval) |
| --- | --- |
| **R − G, primary** | **0.051 (0.020 to 0.060)** |
| R − S | 0.040 (0.020 to 0.063) |
| S − G | 0.011 (−0.020 to 0.029) |
| R − G5 (exploratory) | 0.053 (0.028 to 0.062) |
| G5 − G (exploratory) | −0.002 (−0.009 to 0.002) |

Each R seed minus G gives 0.044 to 0.061, so with the least favourable seed the gap would sit
below 0.05.

**Which explanation?** The pattern is R > S ≈ G, the row "neighbouring events of the same bout or
session share sound". S − G's interval includes 0 but reaches 0.029, so a small dog, day or
microphone effect is not excluded; it is not needed for most of the gap. In R, 88.2% of test events
(87.7–88.6% over seeds) had a training event from the same session within 5 s, and 69.2%
(68.0–71.1%) had one of the same type.

**Training size, the rival named before scoring, does not explain the gap.** Exploratory: the
5-fold date split, training on 80% like R, scored 0.002 below G (−0.009 to 0.002), and R − G5 was
0.053 (0.028 to 0.062).

**Per class** (F1; R averaged over seeds). Exploratory reading: the random split helped the rare
types most.

| Type | R | S | G | R − G |
| --- | --- | --- | --- | --- |
| Pant | 0.694 | 0.668 | 0.677 | 0.017 |
| Growl | 0.652 | 0.608 | 0.566 | 0.086 |
| Grunt | 0.422 | 0.371 | 0.352 | 0.070 |
| Other | 0.381 | 0.345 | 0.352 | 0.030 |

Dates held out, confusion (actual rows, predicted columns; R summed over seeds and S are in the
JSON):

| | Pant | Growl | Grunt | Other |
| --- | --- | --- | --- | --- |
| Pant | 722 | 57 | 138 | 377 |
| Growl | 11 | 120 | 66 | 1 |
| Grunt | 22 | 38 | 84 | 19 |
| Other | 85 | 11 | 27 | 141 |

Sound types did transfer to unheard dates: G's 0.486 is about twice the label prior of 0.240.
Pant and Other are often confused with each other, and Grunt with Growl.

**Per date** (numbered by event count; exploratory reading of the planned table). R's mean correct
count minus G's, dates 1 to 11: +31.9, +10.8, +17.5, +9.9, +0.3, −4.9, +3.7, +1.2, +0.4, −1.3,
+0.2; 69.7 events in total. Dates 1 and 3 (656 of 1,919 events) carry 49.4 of them. The gap is
therefore uneven across dates, which may be why resamples mostly gave smaller gaps than the full
data and the point estimate sits near the top of its interval.

**Synthetic validation, not evidence about dogs.** `tests/test_s02_split_inflation.py` checks the
decision rule, the sample-format scaling, the window drop, the leakage share and two invented data
sets: with one type per session and session-specific features R − G exceeds 0.3; with type-specific
features and no session cue |R − G| < 0.05 and the verdict is a counterexample.

**Conclusion, no stronger than the evidence.** In one laboratory's play recordings, with C01's
cepstral summary and a linear classifier, scoring sound types on randomly split events overstated
performance on dogs from an unheard date by about 0.05 macro-F1 (0.02 to 0.06), about a tenth of
the held-out score, most of it appearing once sessions are held out. S02 or similar sound-type
scores from random event splits need a session- or date-held-out check before they are believed.
[PR #6](https://github.com/lazarevtill/pets2human/pull/6) found a gap of 0.068 (0.056 to 0.082)
for DogSpeak breed labels with dogs held out; the source, label and held-out unit differ, so neither
result replicates the other. Nothing here concerns what the sounds mean to a dog.

## Limits, after scoring

- The size criterion is met only at the point estimate: 0.0509 against 0.05, and most of the
  interval lies below 0.05. Read it as a small inflation of about 0.02 to 0.06, not as "at least
  0.05".
- The interval resamples dates with predictions fixed and ignores refitting variation. It is a
  percentile interval whose point estimate sits near the upper end; its shape was not summarised
  further, which would need a rerun.
- Eleven dates, two of which carry most of the gap; one laboratory; young dogs. One feature set and
  a linear classifier; in #6 a more flexible model gained more from random splits.
- Annotators were assigned per session, so the within-session gain could be annotation convention
  as well as sound. Pant labels mostly mark whole bouts and the 0.3 s window sees only their start.
- Labels are acoustic event types, not situations, intent or translation.

**One next discriminating test.** Split the R − S gain into bout adjacency and session-level cues
(room, microphone placement, annotator). Freeze a random event split that drops from training every
same-session event within 5 s of a test event, with training size matched to R by random removal,
on the same features and classifier. If adjacency drives the gap, it should fall to about S
(0.498); if session-level cues drive it, it should stay near R (0.537).

**Reproduce.** DATA_DIR holds S02 files 03, 04 and 05 under those short names; both scripts check
the pinned digests first.

```
python -I experiments/s02_event_counts.py DATA_DIR
python -I experiments/s02_split_inflation.py DATA_DIR > research/runs/2026-12-22-s02-event-split-inflation.json
python -m unittest tests.test_s02_split_inflation tests.test_s02_event_counts
```

About 2 minutes in one process on a laptop. Runtime as in the header.

## Sources and permission

S02, "Dog play pant: An annotated dataset of dog vocalizations during dog-human social play", by
Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge
Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, collected at the BARKS Lab,
Eötvös Loránd University; annotation by Louisa Pillwax, Csenge Reisinger and Liene Kruskopa,
review by Paula Pérez-Fraga. [Zenodo 10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
2026-10-30 release, [dataset paper](https://www.nature.com/articles/s41597-026-09095-x), terms
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([credit](../../SOURCES.md#s02-dog-play-pant)).
Subset: files 03 (recordings), 04 (only the reviewed second-layer tables, `calls` tier, four types)
and 05 (metadata), checked against the SHA-256 and MD5 digests above. Actions, local and
non-commercial: 30 WAVs read from the archive without extracting, channels averaged, rescaled and
resampled to 16 kHz, 1,919 windows of 0.3 s reduced to 26 numbers each, 71 logistic regressions
fitted (50 R, 5 S, 11 G, 5 G5) and predictions summarised as counts. CC BY 4.0 permits this
analysis and adaptation with credit and a notice of changes; the readme reports caregiver consent
for sharing and reuse. Published: code, synthetic tests, and aggregate counts, scores and intervals
derived from the source (a change: summaries, not source material); dates appear only as numbers
1–11 ordered by event count. Not published: audio, features, predictions, models, file names, dog
codes, names or dates; the source files are not redistributed and keep their own license. Not
used: first-pass annotations, video and other files. No other external input. No gap is known for
this use.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-6, parent
  [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit `c51211a`; harness and
  tests `c85b75b`, committed before scoring; [PR #43](https://github.com/lazarevtill/pets2human/pull/43)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst (one runner agent froze the plan; a second runner agent resumed
  and scored it on 2026-12-22). A second Claude agent checked the plan at `f75a670` and another
  checked the scored result at `9246e71`
- Output from each role and unresolved responsibility: data steward checked digests, archive
  members, label counts and terms before the plan and again on resuming; analyst wrote the harness
  and synthetic tests, committed them before scoring and scored once. Unresolved: no fresh-data
  replication
- Plan checker: a second Claude agent checked head `f75a670` on 2026-12-22. It was not blind: it had
  this record and the PR. It confirmed that `c51211a` holds only the plan and that the plan lines
  are byte-identical in `f75a670`, with no code or result commits. It found no private identifier
  in the diff or PR body. It confirmed that each dog has a single date, that the classifier and
  seeds are fixed, and that C01's summary runs at 12.5 ms frames every 5 ms over 200–7600 Hz at
  16 kHz. From the local files it recomputed every digest and count quoted here, and it confirmed
  the guard's negation filter as the blocker. All 20 test modules passed and no link was broken.
  It reported one major issue: no LOG, SOURCES or DISCOVERY_REVIEWS row. Three were minor: unequal
  training size between arms as an unstated rival explanation, a stale "this plan commit" header,
  and no committed command for the support counts or the reproduction and next-test fields. The
  next commit added the three rows, the recount script and its test, the
  [notes above](#notes-after-the-independent-check-2026-12-22) and the header fix. No audio was
  read and nothing was fitted or scored
- Result checker: a second Claude agent (Opus 5.5) checked head
  `9246e71dd35ebdf4e92042f8978ca3e799cbebb18826e94132a636f4bdde2698` on 2026-12-22. It was not
  blind: it had this record, the PR and the batch record. It confirmed the commit order (plan only
  in `c51211a`; no audio read before `c85b75b`; code unchanged in `9246e71`) and that the plan
  section is byte-identical at `c51211a` and HEAD. It found no private identifier in the diff or
  JSON. It confirmed that the arms, classifier, bootstrap, label prior, leakage measure and verdict
  code match the plan, and checked every figure in this record, the PR, LOG and DISCOVERY_REVIEWS
  against the JSON. All 22 test modules passed and no link was broken. It replayed the scorer on the
  local S02 files 03, 04 and 05; the output was byte-identical to the committed JSON. It found no
  major issue. Two were minor: the Results lead and the ledger rows ruled out dog or day effects
  more firmly than S − G (0.011, −0.020 to 0.029) allows, and "rules out training size" overstated
  one exploratory 5-fold date split. The next commit softened those lines; no number, code or plan
  line changed. It did not check whether the scorer was run only once
- Independent replay or self-check: the result checker's replay above reproduced the JSON byte for
  byte. No fresh-data replication
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log) and
  [discovery review](../../DISCOVERY_REVIEWS.md) rows for PR #43; proposed impact: no new finding
  about dogs; supports protocol H2 for event types, at the margin
