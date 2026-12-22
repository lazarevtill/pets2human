# Run: do dog play-sound types beat their own background on dogs from held-out dates?

- Status: **supported within scope** (plan frozen in `5ff46cf`, harness committed in `c1d8678`,
  scored once)
- Species and scope: dogs; S02 Dog play pant only; reviewed sound-type labels during
  dog–human social play in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; a second Claude agent (Opus 5.5)
  checked the head on 2026-12-22, not blind ([handoffs](#handoffs-and-track-record))
- Repository commit, runtime version, date, command: plan `5ff46cf`, scored at `c1d8678`;
  Python 3.13, numpy 2.3.5, scipy 1.16.3, scikit-learn 1.7.2; 2026-12-22;
  `python -I experiments/s02_sound_type_background.py DATA_DIR` (the plan wrote `-m`; see
  [deviations](#deviations))
- Dataset source, pinned version and permitted use: S02, Zenodo
  [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows analysis and
  adaptation with credit and a notice of changes. Files: `03 Play session recordings.zip`
  (MD5 `655f4ea80ebdc1c2cd5ac0c7eee4b5d3`, SHA-256
  `339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389`, the same file PR #21
  pinned), `04 Annotations.zip` (MD5 `d6905fd9a6db21afa96b91a3d58a311d`) and
  `05 Metadata.csv` (MD5 `21081dc58e2d158512462b768ec0b2e7`)
- Creator, collection and annotation credits: Laura V. Cuaya and coauthors, collected at the
  BARKS Lab, Eötvös Loránd University; annotators Louisa Pillwax, Csenge Reisinger and Liene
  Kruskopa; reviewer Paula Pérez-Fraga ([credit](../../SOURCES.md#s02-dog-play-pant))
- Exact input subset, intended actions, commercial status, consent and limits on public
  outputs: all 30 play-session WAVs, the reviewed (second-layer) annotation tables and the
  metadata. Audio is read locally, cut into 0.3 s windows, reduced to 26 summary numbers per
  window and used to fit local, non-commercial classifiers. The readme reports caregiver
  consent for sharing and reuse. Only aggregate counts and scores are published: no audio,
  features, predictions, models, file names, dog codes, names or dates
- Labels and meaning: the reviewer's sound category for an annotated dog sound (an observed
  acoustic event type). It is not a situation, an intent or a translation

## Plan, frozen before any audio was read

**Question.** On dogs recorded on a date the model never heard, does 0.3 s of the dog's
sound predict the reviewer's sound type (Pant, Growl, Grunt, Other) better than 0.3 s of the
same session's unannotated background just before that sound?

**Why this matters for the translator goal.** Any later claim about what a dog sound
means needs the sound types to be acoustically separable on new dogs, and needs that
separation to come from the sound, not from the room, the microphone or what is happening
around the sound. No S02 run has tested this yet; [D01](../../theories/current/dog-play-segmentation.md)
asks where sounds start and end, not what type they are.

**Competing explanations and predictions**

| Explanation | Background arm | Vocal minus background |
| --- | --- | --- |
| The sound itself carries its type to new dogs | near the label prior | above 0 |
| Session, date, microphone or play activity around the sound explains the score | above the label prior | near or below 0 |

**Unit and eligibility.** One reviewed event on the `calls` tier of the second annotation
layer, labelled `Pant`, `Growl`, `Grunt` or `Other`. Excluded labels: `Bark/yelp` (only 4
dogs), and `Moan`, `Sneeze`, `Whine`, `Cough/woof` and `Shake` (each at most 33 events). An
event is eligible if it has a **clean background window**: a 0.3 s window `[b, b + 0.3]` with
`b + 0.3 ≤ onset − 0.05 s` and `b ≥ max(0, onset − 5 s)` that overlaps no second-layer
interval on either tier (any label, including excluded ones and `Human`; intervals that only
touch the window do not overlap). When several windows qualify, the latest one is used.
The vocal window is `[onset, onset + 0.3 s]`, whatever the annotated length; an event whose
vocal window runs past the end of its recording is dropped and counted. The vocal window is
not cleaned: it may include the end of the sound, silence or another sound.

Recounted support with this rule, before any audio was read: Pant 1,144, Growl 135,
Grunt 118, Other 211 (1,608 events). Pant occurs on all 11 recording dates, Growl on 7,
Grunt on 9 and Other on 10. The editor's draft expected 1,139 / 134 / 115 / 212.

**Audio and features.** Each session WAV is read with `scipy.io.wavfile`, channels averaged,
put on the 16-bit integer scale (16-bit samples as is, 32-bit integer samples divided by
65,536, floating-point samples multiplied by 32,768), and resampled from 48 to 16 kHz with
`scipy.signal.resample_poly(x, 1, 3)`. Windows are cut at `round(t × 16000)`. Both arms use
`c01_handle_control.summary` unchanged (26 numbers: mean and population SD of 13 cepstral
coefficients). That function was written for 8 kHz audio. At 16 kHz its 200-sample frames
are 12.5 ms every 5 ms, and its 20 triangular bands, nominally 100–3800 Hz, cover
200–7600 Hz. This is fixed in advance and identical for both arms.

**Classifier.** `c01_handle_control.held_out` unchanged: features standardized on the
training folds, multinomial logistic regression, L2, C = 1, class weights balanced
(n / (4 × class count)), `tol = 1e-8`, `max_iter = 20000`. The editor's draft said
`max_iter = 5000`; C01's settings are kept so the fit is exactly C01's. No setting is tuned,
so there is no validation set.

**Split and groups.** Leave one recording date out: 11 folds over 11 dates, 17 dogs and 30
sessions. Every dog was recorded on one date, so each fold holds out whole dogs, their
sessions and that day's setup. Each event is scored once per arm.

**Label prior.** Random guesses in proportion to the training folds' class counts, mean
macro-F1 over 1,000 draws (seed 20261221).

**Primary metric.** Macro-F1 over the four classes, pooled over all held-out events
(`c01_handle_control.macro_f1`), and Δ = vocal − background. Uncertainty: 95% percentile
interval from 10,000 bootstrap resamples of whole dates, predictions fixed, the same draws
for both arms. Seed 20261221.

**Decision rule**

- *Supported within scope:* the Δ interval lies above 0 **and** the vocal interval lies
  above the label prior.
- *Contradicted (falsifier):* the upper end of the Δ interval is below 0.
- *Inconclusive:* anything else.

The background arm is described as informative if its interval lies above the label prior;
that description does not change the verdict.

**Also reported, whatever they show; none changes the verdict**

1. Confusion matrices, accuracy and per-class F1 for both arms.
2. Duration only: log annotated length (`tmax − tmin`) as the single feature, same classifier
   and folds; its macro-F1 and interval, and vocal minus duration.
3. Without human voice: events whose annotated interval or vocal window overlaps a `Human`
   interval are dropped and both arms refitted.
4. Shotgun only: sessions whose metadata lists the cardioid microphone are dropped and both
   arms refitted.
5. Per dog: support and correct counts for each arm from the primary predictions, dogs
   numbered by event count; the number of dogs where the vocal arm gets more right.
6. Eligible events shorter than 0.3 s, per class (their vocal window runs past the sound).

**Rival explanations kept open.** A vocal advantage would not show the sound alone carries
the type: the vocal window also contains background and, for short events, whatever follows.
It also would not show that the types mean anything to a dog. A strong background arm could
come from unannotated dog sounds, the bout a sound belongs to, or the play activity, not
only from the room or microphone. Duration differs by type and is checked separately.

**Data already inspected before freezing.** By this run: metadata fields (microphones,
channels, dates per dog, dogs per date), label counts on both tiers, the eligible support
per class and the number of dates carrying each class quoted above, the audio archive's
checksums and member count. No audio sample was read. Earlier runs in this repository read
S02 audio for other questions ([D01](2026-12-21-d01-pant-boundaries.md), [speech
detectors](2026-12-21-s02-speech-detectors.md), [movement](2026-12-21-play-sound-next-movement.md));
none classified sound types. The dataset paper's per-category counts are known.

**Known limits before scoring.** Eleven dates are few, and Growl comes from 7 of them, so the
interval may be wide. All dogs are young and recorded in one laboratory. Pant dominates
(71%), and balanced class weights trade accuracy for the rarer classes.

**Budget and stop.** One scoring run, at most 2 processes and about 15 minutes. A crash
before any score is printed may be fixed and rerun, and the fix recorded. Nothing is changed
after scores are seen; anything decided later is labelled exploratory.

## Results (2026-12-22)

Scored once at `c1d8678` in 70 s with 2 processes. [Aggregate output](2026-12-22-s02-sound-type-vs-background.json).

**Verdict under the frozen rule: supported within scope.** The difference interval lies above
0 and the vocal interval lies above the label prior. On dogs from recording dates it never
heard, 0.3 s of a reviewed play sound tells Pant, Growl, Grunt and Other apart better than
0.3 s of the same session just before the sound.

| Leave one date out: 1,608 events, 11 dates, 17 dogs | Macro-F1 | 95% date interval | Accuracy | F1 Pant / Growl / Grunt / Other |
| --- | --- | --- | --- | --- |
| Guessing by training label shares (prior) | 0.243 | – | – | – |
| Vocal 0.3 s from onset (primary) | 0.463 | 0.425 to 0.494 | 0.553 | 0.684 / 0.507 / 0.341 / 0.320 |
| Clean background 0.3 s before | 0.214 | 0.172 to 0.244 | 0.262 | 0.348 / 0.109 / 0.127 / 0.273 |
| **Vocal minus background** | **0.249** | **0.199 to 0.299** | | |
| Duration only (secondary) | 0.358 | 0.293 to 0.407 | 0.534 | 0.731 / 0.190 / 0.318 / 0.192 |
| Vocal minus duration | 0.105 | 0.039 to 0.189 | | |

Support is 1,144 / 135 / 118 / 211. No event was dropped for a vocal window past the end of
its recording. Confusion, actual rows and predicted columns in the order Pant, Growl, Grunt,
Other: vocal `[[644,49,119,332],[9,76,49,1],[12,30,63,13],[74,10,21,106]]`, background
`[[265,266,244,369],[48,27,30,30],[31,29,29,29],[36,38,36,101]]`.

- The background arm is **not informative**: its macro-F1 is below the label prior, and the
  upper end of its interval (0.244) is level with the prior (0.243). In this setup, the 0.3 s
  before a sound did not predict its type above guessing on new dates. This is an absence of
  evidence: it does not show that the room, microphone or date carry nothing, because the
  vocal window shares them.
- The vocal arm got more events right than the background arm in **all 17 dogs**. Its
  per-dog accuracy ranged from 0.38 to 0.89.
- Annotated length alone carries much of the type: the duration arm beats the prior and
  scores Pant best (0.731). The spectral arm beats the duration-only arm by 0.105 macro-F1
  (0.039 to 0.189). These are two separate models; no model combining spectrum and duration
  was fitted, so this is not the spectrum's gain on top of duration.
- The main vocal error is Pant called Other (332 of 1,144 pants, 29%) or Grunt (119).
  Growl is rarely called Pant (9 of 135). Its recall equals Pant's (76 of 135 and 644 of
  1,144, both 0.563), and its F1 is lower (0.507 against 0.684).

**Prespecified checks** (each refitted on its subset with the same date folds and bootstrap)

| Check | Events / dates | Prior | Vocal | Background | Vocal minus background (95% interval) |
| --- | --- | --- | --- | --- | --- |
| Events touching a human voice dropped | 1,446 / 11 | 0.242 | 0.476 | 0.221 | 0.256 (0.209 to 0.298) |
| Shotgun microphone only (3 cardioid sessions dropped) | 1,414 / 10 | 0.242 | 0.459 | 0.228 | 0.231 (0.166 to 0.313) |

Both checks keep the difference interval above 0 and the background point estimate below the
prior. The background intervals reach just above the prior (upper ends 0.250 and 0.259), so
there, too, the background arm is only not informative.
264 eligible events (16%) are shorter than the 0.3 s window: Pant 97, Growl 21, Grunt 60,
Other 86. For these, the vocal window also holds what follows the sound.

**Self-check, not independent.** After scoring, the same agent rewrote the pipeline from the
plan text in [separate code](../../experiments/s02_sound_type_background_check.py): a 1 ms
grid search for the window, cepstra rebuilt from C01's documented recipe, a scikit-learn
pipeline with `LeaveOneGroupOut`, and `f1_score`. It found 1,607 events (one Growl's window
falls differently on the grid), vocal 0.462, background 0.218 and a difference of 0.244
(0.197 to 0.293, seed 7, 2,000 date draws). This is a replay on the same data by the same
agent. It is not an independent check or a replication.

### Deviations

1. The plan's command used `-m`. Under `-I` the working directory is off the import path, so
   the script is run by path and adds the repository root itself. The code is unchanged.
2. Not a deviation from the plan, which names `04 Annotations.zip`: annotations were read
   from that pinned zip rather than the extracted `SecondLayer` folder the editor's note
   mentioned. The tables are the same.
3. As the plan states, audio was read with `scipy.io.wavfile`. The editor's note to read audio
   in the environment with `soundfile` was not followed, because that environment has no
   scikit-learn. scipy warned twice that it skipped a non-audio chunk; samples are read
   from the data chunk.

### Conclusion

For 17 young dogs from one laboratory, a 0.3 s window from the onset of a play sound
separates the expert's play-sound types on dogs and dates the model never heard. A fixed,
untuned 26-number summary recovers them at macro-F1 0.46 against 0.21 for the background
just before. This is a positive control for dog sound typing, not a step toward meaning. The
reviewer assigned the types by listening to these sounds, so some separability was expected.
What the test adds: the background just before the sound did not predict the type above
guessing, so no shortcut through that background was found, and the spectral arm scores
above a duration-only model. As the plan's rival note says, this does not show that the
sound alone carries the type: for the 16% of events shorter than the window, the vocal
window also holds what follows the sound, and that was not tested separately.

**Limits.** One reviewer's labels, and an earlier run found the first annotation pass
[matched only a quarter of the reviewed pants](2026-12-21-d01-annotation-agreement.md). How
another listener would draw the boundaries is untested. "Other" is a mixed class. The
background comes only from before the sound and may be up to 5 s earlier. C01's features run
at 16 kHz with an 8 kHz filterbank, so the bands are not true mel bands. Eleven dates, one
room, two microphone types and only young dogs. The [protocol](../../docs/protocol.md) asks
for a check for exact and near duplicates; none was run, so audio was not searched for copies
shared between sessions. Each dog sits in one fold, so a leaking copy would have to cross
dogs. The result does not show what a sound means, how dogs perceive it or whether the types
matter to anyone.

**One next discriminating test.** Repeat the comparison on events at least 0.3 s long, so the
vocal window holds only the sound, against duration and background. Freeze the plan before
scoring. If the spectral summary no longer beats duration there, the 0.105 gain came from
what follows short sounds, not from the sounds.

### Reproduce

```sh
# DATA_DIR holds 03, 04 and 05 from Zenodo 10.5281/zenodo.23806945 (checksums above)
python -m unittest tests.test_s02_sound_type_background
python -I experiments/s02_sound_type_background.py DATA_DIR > out.json
python -I experiments/s02_sound_type_background_check.py DATA_DIR   # self-check
```

### Sources and permission

S02, Dog play pant, by Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa
Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and
Claus Lamm, collected at the BARKS Lab, Eötvös Loránd University. Annotated by Louisa
Pillwax, Csenge Reisinger and Liene Kruskopa, reviewed by Paula Pérez-Fraga
([Zenodo record](https://doi.org/10.5281/zenodo.23806945),
[data descriptor](https://www.nature.com/articles/s41597-026-09095-x)). The record and readme
give [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and report caregiver consent
for sharing and reuse. That license allows analysis, adaptation and sharing with credit and a
notice of changes. Subset: all 30 play-session recordings (`03`), the reviewed annotation
layer (`04`) and the metadata (`05`), checksums as above. Actions: audio downloaded once to a
private folder, read locally, resampled, cut into 0.3 s windows, reduced to 26 numbers each
and used to fit local logistic regressions; no listening, no video, no raw recordings
(`02`). Published: aggregate counts, scores and intervals, dogs numbered by event count, and
original code. Not published: audio, features, predictions, models, file names, dog codes,
names and dates. Changes are listed above. No gap was found for this use.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-39, a new track; plan
  `5ff46cf`, harness `c1d8678`;
  [PR #39](https://github.com/lazarevtill/pets2human/pull/39)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill
  as owner, data steward and analyst (roles overlap). Checker: a second Claude agent
  (Opus 5.5) checked head `a3b5096` on 2026-12-22. It was not blind (it read the PR and this
  record) and passed the PR with minor issues
- Output from each role and unresolved responsibility: steward checked terms, checksums,
  counts and the window rule before the plan; analyst wrote the harness, tests and one
  scoring run. The checker confirmed that commits after `5ff46cf` change only the header
  status and command lines and add results, so no frozen plan text changed and the harness
  was not edited after scoring; matched the local files to the pinned checksums; reran
  `python -I experiments/s02_sound_type_background.py DATA_DIR` (87 s) with output
  byte-identical to the committed JSON; reran the self-check script and got the recorded
  values; ran all 21 test modules and the link checker; matched every published number to
  the JSON; and scanned the diff for private identifiers (none). It ran no new rival analysis.
  Fixed in the cleanup after the check, wording only, with no rescoring: the discoveries index
  lower bound (0.43 to 0.42); the background arm described as not informative rather than as
  showing that room, microphone and date carry nothing, including in both subset checks; the
  conclusion no longer says the type is carried by the sound alone, and short sounds typed by
  what follows them are named as an open rival; the duration comparison described as two
  separate models; the unsupported "Growl is the clearest class" removed; the missing
  duplicate check stated against the protocol; deviation 2 marked as not a deviation. Open:
  an independent replay from the plan by someone who has not read the results, and
  maintainer review
- Independent replay or self-check: self-check (same agent, separate code, same data):
  difference 0.244 against 0.249; a second agent's non-blind deterministic rerun of the
  committed script matched the JSON byte for byte. Neither is an independent replay. No
  replication on new dogs
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG](../../LOG.md#contributions), [SOURCES use log](../../SOURCES.md#use-log),
  [DISCOVERY_REVIEWS](../../DISCOVERY_REVIEWS.md). Proposes a bounded positive-control finding

