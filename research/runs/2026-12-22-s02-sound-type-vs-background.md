# Run: do dog play-sound types beat their own background on dogs from held-out dates?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dogs; S02 Dog play pant only; reviewed sound-type labels during
  dog–human social play in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; checker pending
- Repository commit, runtime version, date, command: this plan commit; Python 3.13, numpy
  2.3.5, scipy 1.16.3, scikit-learn 1.7.2; 2026-12-22;
  `python -I -m experiments.s02_sound_type_background DATA_DIR` (to be written after this commit)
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: NEW; plan in this
  commit; PR to follow
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill
  as owner, data steward and analyst; checker pending
- Output from each role and unresolved responsibility: plan only
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with results
