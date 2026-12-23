# Run: do features from a web-audio tagger find dog pants better than log-mel features over the same second?

- Status: **on hold, plan only.** Nothing is scored. The fits wait until the repository owner approves this exact scope; see
  [Note 1](#note-1--2026-12-23-hold-before-any-score)
- Species and scope: dogs; S02 only; 17 young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) is track owner's
  agent, data steward and analyst. A second Claude agent will rebuild the primary from this plan without seeing the code
- Repository commit, runtime version, date, command: from `main` at `781ac5b`, 2026-12-23; Python 3.13, the pins of
  [`experiments/d01_learned_frames_requirements.txt`](../../experiments/d01_learned_frames_requirements.txt) and
  `ai-edge-litert==2.5.0`. Command, fixed now: `python -m experiments.d01_tagger_features score INPUTS MODEL_DIR > result.json`
- Dataset source, pinned version and permitted use: S02, Cuaya and coauthors,
  [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945) (2026-10-30),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); local analysis and model fitting with credit.
  Tagger: S65, YAMNet `yamnet.tflite`, SHA-256 `4d8b4a53…`, Apache 2.0, run unchanged
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: as in the
  [S02 entry](../../SOURCES.md#s02-dog-play-pant) and the S65 row. Changes: room audio reduced in memory to features
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: files 03, 04, 05 and
  07. The readme reports caregiver consent to public sharing and reuse. Published: code and aggregates only. No dog
  code, name, date, session value, feature, probability or model
- Documented basis for each step and any unresolved gap: CC BY 4.0 covers analysis, adaptation and publishing
  aggregates with credit; Apache 2.0 covers running the tagger
- Labels and meaning: a moment is *pant* when it lies in an expert-reviewed `Pant` interval. This is an observed sound
  event. No situation, intent or meaning is predicted
- One next discriminating test: decided by the outcome, see [What each outcome means](#what-each-outcome-means)

## Plan

**Question.** On recording dates the detector has not heard, do features from YAMNet, a network trained on web audio, rank
pant moments above other moments better than log-mel features of the same second of sound?

**Why it matters.** A translator must first find the sound. Every D01 detector so far was built from S02's own spectra.
The best one, gradient boosting in [#104](https://github.com/lazarevtill/pets2human/pull/104), reached a within-session
AUC of 0.678 on the room recording. The first annotation pass, an upper reference, reaches 0.784. Two things could hold the
detectors back: poor features, or labels that a detector cannot follow. This test changes only the features. YAMNet has
classes for *Pant*, *Dog* and *Growling*, so its internal features had a reason to learn such sounds, and
[#112](https://github.com/lazarevtill/pets2human/pull/112) found that it tells dog barks from growls on web clips.

**What is unseen.** No YAMNet value has been compared with a dog label in S02. [#21](2026-12-21-s02-speech-detectors.md)
used its speech classes on five dogs. **All 17 dogs' room audio has been scored by other detectors.** The two arms here are
new, but the choice to try them follows from those results. This is a test on used dogs, not a fresh replication.

### Data

D01's admission (`experiments.d01.inputs.audit`): 17 dogs, 11 recording dates, 30 sessions, 1,294 reviewed pants. The run
stops if a count differs. The session recording only; file `M1` is not used.

**Moments.** One every 100 ms. Moment *k* starts at 0.1·*k* s. Its label is read at 0.1·*k* + 0.49 s: *pant* if that time lies in
a reviewed `Pant` interval. Moments whose window does not fit in the session are dropped.

**Both arms use the same second.**

| Arm | Sound used | Features |
| --- | --- | --- |
| **Tagger** | 0.975 s from 0.1·*k*, resampled to 16 kHz | YAMNet's 1,024 embedding values (the layer before its class scores) |
| **Log-mel** | 0.96 s from 0.1·*k*, 48 frames of 20 ms, 48 kHz | #44's 40 log-mel bands: mean, standard deviation, mean absolute change between neighbouring frames, and mean of the 11 middle frames (160 values) |

- Before tagging, each session is scaled so that the 99.99th percentile of its absolute samples is 0.9 and clipped to ±1. This
  is #21's rule. YAMNet has a fixed floor for quiet sound; under this rule at most 4% of any session's cells fall below it, and
  none in the median session (checked without labels, first two minutes of each session).
- YAMNet's own class scores are not used as features. In this file they are rounded to steps of 1/256, and most are 0.
- In both arms, each session's mean is subtracted from every feature (no labels used), as in #104's boosted arm.

### Detector

`HistGradientBoostingClassifier(max_iter=200, class_weight="balanced", early_stopping=False, random_state=20261221)`, the rest
default: #104's stronger model, unchanged. The same settings for both arms. **Leave one recording date out over all 11
dates.** Nothing is tuned.

### Primary metric and decision

**Within-session AUC**: the probability that a random pant moment of a session gets a higher score than a random other moment of
the same session (ties one half). A dog's value is the mean over its sessions.

**D: the mean over 17 dogs of tagger AUC minus log-mel AUC**, with a 95% percentile interval from 10,000 resamples of
whole recording dates (`numpy.random.default_rng(20261221)`).

Two conditions guard against an empty "no difference":

- **C1, positive control.** Both arms are also trained to find *voiced* sounds (reviewer's Growl, Grunt, Bark/yelp, Whine,
  Moan, Cough/woof). Mean AUC over dogs with at least 10 such events must be at least 0.70 in **both** arms.
- **C2, the usual way to use such features.** Boosting may handle 1,024 embedding values badly. The tagger arm is repeated
  with standardized features and `LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000)`. D2 is that AUC minus the
  *boosted* log-mel AUC.

| Outcome | Verdict |
| --- | --- |
| D has lower bound > 0 **and** mean ≥ 0.05, and C1 passes | **Supported**: features were a limit |
| D **and** D2 both have upper bounds < 0.05, and C1 passes (**the falsifier**) | **Contradicted**: no useful gain from these features |
| Anything else | **Inconclusive** |

The 0.05 margin is #104's and #81's. It is about half of the gap between #104's best detector and the first pass.

**Forecast:** contradicted. I expect about 0.70 for both arms, because one second of context should help log-mel features and
the tagger was trained on louder, closer sounds.

### Secondary analyses (frozen, uncorrected, cannot change the verdict)

1. **Linear model in both arms:** tagger minus log-mel.
2. **No training at all:** YAMNet's own *Pant* class as the detector. Its raw score is recomputed from the embedding with the
   file's released weights, which avoids the rounding. AUC against 0.5.
3. **Growls, no training:** YAMNet's raw *Growling* score, AUC of moments in reviewed `Growl` intervals against moments in
   `Pant` intervals of the same session; dogs with at least 3 growls (8 dogs). A small look at #112's result on another source.
4. **Both feature sets side by side**, boosted, minus log-mel alone.
5. **What one second of context adds:** the log-mel arm minus the same model on #44's 80 short-context features at the
   window's middle frame.
6. **Human yardstick:** the first annotation pass as a yes/no detector on the same moments, and its lead over each arm.
7. **Cohorts:** D01's 12 reserved dogs; leaving one date out.

### Controls

- **Shifted labels.** Each session's labels are rolled by half its length and the AUCs recomputed. Both arms must be within
  0.05 of 0.5. A miss is reported as a failed control.
- **Away from people.** D recomputed on moments more than 1 s from any annotated human sound. The tagger knows speech and
  laughter well. If its lead exists only near human sound, it may be using the person, not the pant.

### Rival explanations

| Rival | What it predicts | Check |
| --- | --- | --- |
| A longer window, not better features | log-mel gains as much from the window | Same window in both arms; secondary 5 |
| Boosting cannot use 1,024 values | linear tagger above boosted tagger | C2 |
| The tagger uses the person's voice | lead vanishes away from human sound | Control 2 |
| The pipeline cannot detect anything | voiced AUC low | C1 |
| Labels are the limit | both arms far below the first pass | Secondary 6 |
| The room recording is the limit | same as above | Not separable here; [#113](https://github.com/lazarevtill/pets2human/pull/113) |

### What each outcome means

- *Supported:* D01 moves to pretrained features. Next test: the same frozen detector on dogs from another source.
- *Contradicted:* generic web-audio features do not close the gap. Next test: independent pant labels on the same sessions,
  blind to the first.
- *Inconclusive because C1 failed:* the tagger is unusable on this recording, and the question stays open.

### Data already inspected

Everything listed in #44, #81 and #104, including their results. For this plan: session length, sound levels and the
share of quiet cells per scaling rule (no labels); the number of events and dogs per label; the tagger's output format on
synthetic noise. No tagger or log-mel value of an S02 recording was related to a dog label for this plan.

### Budget, stop rule and approval

One scoring pass on CPU with two threads, a few hours on a busy machine. A crash before output may be fixed and is reported.
No setting changes after output; anything added later is labelled exploratory.

Model fitting rests on two general messages the repository owner sent on 2026-12-23: "Cotninue all for next 36h and do all needed
investigation and research in automode" and "All what allowed and clear licence - allowed - dont wait for me on anything". They
name neither this plan nor a model. The owner has not reviewed the plan and can overrule it in the PR.

**Blind check.** A separate agent gets this plan and the inputs, not the harness, the results or the PR. It may import modules
already on `main`. It scores D, D2, C1 and secondaries 2 and 6. Agreement means the same verdict, and means and interval ends
within 0.005.

## Note 1 · 2026-12-23, hold before any score

At 22:52 CET the maintainer asked to keep this plan-only until the owner approves the exact model fits. The two general
messages quoted above do not name them. The plan is unchanged.

**What had already run when the hold was read, a minute later:**

- The analyst's label-free pass had just ended: the tagger's features were computed for the 30 sessions, and counts were printed. Its private
  copy is deleted.
- The blind checker's own feature pass was finished and it had started its first two fits. They were stopped in under a
  minute. No fit finished, and no score exists on either side.

**Counts from that pass, no feature related to a label:** 74,549 moments, 47.1% pant, 3.6% voiced, 40.0% in the first pass,
76.5% more than 1 s from human sound; no missing values. 272 of the 1,024 tagger values are always 0 and carry nothing. 6 of 30 sessions have no voiced
moment.

**Input.** Only the session recordings in file 03 are used, never `M1`. [#111](https://github.com/lazarevtill/pets2human/pull/111) found the fault in
`M1`; its independent check is still open. It compared the session files with the raw room files for three dogs only, so this run does not claim to know
which raw file each session came from.

**Update after #111's independent check, still before any score.** All 30 session files are exact cuts of raw files: 27 of the shotgun `M2`, and three, from
two dogs, of `M3`. `M3` is released as a ceiling microphone but may be the one on the dog. So those two dogs may have been recorded by a different kind of microphone. The plan keeps all 17 dogs. If
it is approved, the result without these two dogs is reported next to it, as a description.

**Saved steps.** The harness can save features and fold scores in a private folder. Each file now carries a SHA-256 over the data, the model file's
pinned hash, the settings, the package versions, the harness itself and the fold. A file that does not match is refused. Files hold arrays only.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parents
  [#104](https://github.com/lazarevtill/pets2human/pull/104) and [#44](https://github.com/lazarevtill/pets2human/pull/44);
  plan commit: the first commit of this branch
- Track owner / data steward / analyst / checker: @lazarevtill, accountable owner; one Claude Code agent (Opus 5.6) is
  steward and analyst; a second will be the blind checker
- Output from each role and unresolved responsibility: pending
- Independent replay or self-check; separate fresh-data replication if any: pending; no new dogs
- Links: [contribution log](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log), discovery impact pending
