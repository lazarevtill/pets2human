# Run: does a random event split overstate play-sound classification on dogs from held-out dates?

- Status: **blocked before scoring** (plan frozen in `c51211a`; no harness code committed,
  no audio read and no model fitted by this run; see [Blocker](#blocker-2026-12-22)). A
  payload-free recount script was added after the check; see
  [Notes after the check](#notes-after-the-independent-check-2026-12-22)
- Species and scope: dogs; S02 Dog play pant only; reviewed sound-type labels during
  dog–human social play in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; checker pending
- Repository commit, runtime version, date, command: plan commit `c51211a`; Python 3.13, numpy
  2.3.5, scipy 1.16.3, scikit-learn 1.7.2; 2026-12-22;
  `python -I experiments/s02_split_inflation.py DATA_DIR` (not yet written; see
  [Blocker](#blocker-2026-12-22)). Support recount: `python -I experiments/s02_event_counts.py DATA_DIR`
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-6, parent
  [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit `c51211a`;
  draft [PR #43](https://github.com/lazarevtill/pets2human/pull/43)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill
  as owner, data steward and analyst; a second Claude agent as checker
- Output from each role and unresolved responsibility: data steward checked digests, archive
  members, label counts and terms; analyst stopped at the training guard before writing the
  harness. Unresolved: the gate entry above, then harness, tests and one scoring run
- Checker: a second Claude agent checked head `f75a670` on 2026-12-22. It was not blind: it had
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
- Independent replay or self-check: the checker's recount above; nothing was scored
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log) and
  [discovery review](../../DISCOVERY_REVIEWS.md) rows for PR #43; no discovery changed while
  blocked
