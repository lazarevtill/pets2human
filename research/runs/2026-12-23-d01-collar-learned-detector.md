# Run: does a learned pant detector work better on the dog's collar microphone than on the room microphone?

- Status: **proposed** (plan only; nothing downloaded, fitted or scored)
- Species and scope: dogs; S02 only; 17 young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan
  as track owner's agent. A second Claude agent will be data steward and analyst, a third the blind checker
- Repository commit, runtime version, date, command: from `main` at `781ac5b`, 2026-12-23; the pinned environment of
  [`experiments/d01_learned_frames_requirements.txt`](../../experiments/d01_learned_frames_requirements.txt).
  Command, fixed now: `python -m experiments.d01_collar_learned score INPUTS COLLAR_DIR > result.json`
- Dataset source, pinned version and permitted use: S02, Cuaya and coauthors,
  [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945) (2026-10-30),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); local analysis and model fitting with credit
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: as in the
  [collar run](2026-12-23-d01-collar-fresh-dogs.md#sources-and-permission) and the
  [S02 entry](../../SOURCES.md#s02-dog-play-pant). Changes: audio reduced in memory to log-mel frames and probabilities
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: files 03, 04, 05 and
  07 and the 17 `M1` collar files of file 02. Non-commercial. The readme reports caregiver consent to public sharing
  and reuse. Published: code and aggregates only. No dog code, name, date, session value, feature, probability or model
- Documented basis for each step and any unresolved gap: CC BY 4.0 covers analysis, adaptation and publishing
  aggregates with credit. The MD5 of the 43 GB file 02 is not checked; its members are checked by CRC-32
- Labels and meaning: a frame is *pant* when its midpoint lies in an expert-reviewed `Pant` interval. This is an
  observed sound event. No situation, intent or meaning is predicted
- One next discriminating test: decided by the outcome, see [What each outcome means](#what-each-outcome-means)

## Plan

**Question.** Across recording dates the model has not heard, does [PR #44](2026-12-22-d01-learned-frame-detector.md)'s
spectral frame detector rank pant frames above other frames better on collar audio than on room audio of the same
moments?

**Why it matters.** A translator must first find the sound. On room audio the learned detector barely does
(frame AUC 0.563 on 12 dogs; 0.5 is chance), and energy rules do not. [PR #81](2026-12-23-d01-collar-fresh-dogs.md)
showed that the collar does not rescue the *energy* rule, and named this test as the one that could close the
microphone question. If a detector that uses spectral shape gains nothing from a microphone on the dog, D01 should
stop considering microphones and turn to the pant labels.

**What is unseen.** No learned detector has been run on any collar audio. The room arm is partly spent: #44 scored
the same detector on room audio of the 12 reserved dogs. The collar *energy* scores and the local contrast of all 17
dogs were read in #81.

### Data and alignment, unchanged from #81

D01's admission (`experiments.d01.inputs.audit`), the ordered 17-dog list and its SHA-256, the onset alignment, its
acceptance rule and the 90% coverage rule. All 30 sessions were accepted there, so 17 dogs, 11 recording dates and 30
sessions are expected; the run stops if the count differs. Both microphones are scored on the same room frames, those
covered by both recordings. Collar frame = room frame + lag. Collar files are fetched again by `d01_collar_fresh fetch`
and deleted after the checks.

### Detector, unchanged from #44

40 log-mel values per 20 ms frame plus their mean over ±5 frames (80 features, computed on the common stretch of each
microphone), `StandardScaler`, `LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000)`. **Leave one
recording date out over all 11 dates.** Each microphone has its own detector, trained and tested on that microphone.
Scaler and model see training dates only. Nothing is tuned.

### Primary metric and decision

**Within-session frame AUC**: the probability that a random pant frame of a session gets a higher score than a random
other frame of the same session (ties one half). A dog's value is the mean over its sessions. This replaces #44's
top-20% score because pants fill about 45% of the time, so a rule that may mark only 20% of the frames cannot score
much above 0.47 even if it is right every time ([#81](2026-12-23-d01-collar-fresh-dogs.md#primary-pant-time-score-on-the-14-fresh-dogs)).
Ranking inside a session also ignores a constant gain or equalization difference between dogs' collar recorders,
because the detector is linear in log-mel values.

**Primary statistic D: the mean over all 17 dogs of collar AUC minus room AUC**, with a 95% percentile interval from
10,000 resamples of whole recording dates (`numpy.random.default_rng(20261221)`).

Two conditions guard against an empty "no difference":

- **C1, positive control.** The same pipeline is trained to find *voiced* sounds (reviewer's Growl, Grunt, Bark/yelp,
  Whine, Moan, Cough/woof) instead of pants. Mean AUC over the dogs with at least 10 such events must be at least 0.70
  on **both** microphones. Otherwise the detector or the alignment is too weak to read a null.
- **C2, gain differences in training.** Different collar gains could blur training across dogs. The primary is
  repeated with each session's mean subtracted from every feature (no labels used), for both microphones. Call it Dc.

| Outcome | Verdict |
| --- | --- |
| D has lower bound > 0 **and** mean ≥ 0.05, and C1 passes | **Supported**: the collar helps a spectral detector |
| D **and** Dc both have upper bounds < 0.05, and C1 passes (**the falsifier**) | **Contradicted**: no useful collar gain for this detector |
| Anything else | **Inconclusive** |

The 0.05 margin is the one #81 used for its AUC contrast. A gain of 0.05 would lift the detector from about 0.56 to
0.61, still far from useful, so a smaller gain would not change what D01 does next. My expectation is "contradicted".

### Secondary analyses (frozen, uncorrected, cannot change the verdict)

1. **Both microphones together:** the 160 features side by side, minus room alone. Does the collar add anything?
2. **A stronger model:** `HistGradientBoostingClassifier(max_iter=200, class_weight="balanced", early_stopping=False,
   random_state=20261221)`, other settings default, on each microphone's 80 session-centred features. If its room AUC
   exceeds the linear one by 0.05 or more, the linear detector was a limit, and its collar minus room difference is
   the more informative one. This is reported next to the verdict.
3. **A human yardstick in the same units:** the AUC of the *first annotation pass* used as a yes/no detector of the
   reviewed pant frames. That pass was later edited into the reviewed layer, so it is an upper reference, not a rival.
4. **#44's own score:** top 20% of frames, shared time above shifted copies, collar minus room, for continuity.
5. **Cohorts:** only the 12 reserved dogs; only the 14 dogs that #81 scored first; leaving one date out. #81's verdict
   changed with the cohort, so all are shown beside the primary, with what the same table would say.
6. **Pants against quiet:** AUC using only non-pant frames in no `calls` interval and more than 1 s from a human sound.
   If this is much higher than the primary, the errors come from confusing pants with other sounds.
7. **Annotation end:** the primary without frames after the last `calls` interval of a session. One session's reviewed
   layer stops 142 s before its audio does.

### Controls

- **Shifted labels.** Each session's labels are rolled by half its length and the AUCs recomputed from the same
  probabilities. The mean must be near 0.5. Reported for both microphones.
- **Wrong-dog collar.** The collar detector's probabilities are scored against the labels of the session placed on the
  *next* dog's collar file, as in #81's list. If this is above the shifted level, something other than the dog's own
  sound carries the score.

### Rival explanations

| Rival | What it predicts | Check |
| --- | --- | --- |
| The pipeline cannot detect anything on the collar | both pant and voiced AUC low | C1 |
| Collar gain settings blur training | Dc above D | C2 |
| The linear model is the limit | gradient boosting much better | Secondary 2 |
| Labels are the limit | every detector low, first pass far higher | Secondary 3 |
| Reviewers heard the room recording, so labels favour it | room better than collar | Stated limit; cannot be separated here |
| Movement and handling noise coincide with panting | wrong-dog and shifted AUC stay near 0.5, collar still ahead | Not separable from breath sound; stated if the collar wins |

### What each outcome means

- *Contradicted:* D01 drops microphones. Next test: independent pant labels on the same sessions, blind to the first.
- *Supported:* D01 moves to collar audio. Next test: the same detector on dogs from another laboratory.
- *Inconclusive because C1 failed:* the detector is too weak, and the microphone question stays open.

### Data already inspected

Everything listed in [#81](2026-12-23-d01-collar-fresh-dogs.md#data-already-inspected) and
[#44](2026-12-22-d01-learned-frame-detector.md), including both runs' results. No feature, probability or AUC of a
learned detector on collar audio has been computed.

### Budget, stop rule and approval

One scoring pass on CPU, at most two threads, about an hour. A crash before output may be fixed and is reported. No
setting changes after output; anything added later is labelled exploratory. Model fitting in this run was approved by
the repository owner's standing direction of 2026-12-23. The owner has not reviewed this plan's inputs or figures.

**Blind check.** A separate agent gets this plan and the inputs, not the harness, the results or the PR. It may import
modules already on `main`. It scores D, Dc, C1 and secondary 3 before seeing any result. Agreement means the same
verdict, and means and interval ends within 0.002 (the solver may differ in the last digits).

## Amendment 1 · 2026-12-23, written before anything was fitted or scored

The plan left the points below open. They are fixed here by the analyst, after reading code and synthetic tests only.
Nothing in the plan above is changed.

**All scores.** Frame labels use the frame midpoint, on the frames both microphones cover. A session whose scored frames
are all of one kind has no AUC. It is left out of its dog's mean but stays in training. A dog with no defined session is
left out of that analysis, and the number of dogs is printed.

**C1.**
- An event is one reviewed `calls` interval with one of the six voiced labels, of any length. A dog's events are
  counted over all its sessions.
- Frames in any such interval are positive. All other frames, pants included, are negative.
- Sessions without a voiced frame stay in training as negatives.
- All 17 dogs train the detector; only dogs with 10 or more events enter the mean.
- "At least 0.70" is read on the mean, not on its interval.

**C2.** Each session is centred with its own mean over the scored frames, in training and in testing.

**Shifted labels.** The roll is `n // 2` frames of the `n` scored ones. "Near 0.5" means within 0.05. A miss is reported
as a failed control. It cannot change the verdict, because the plan's table does not name it.

**Wrong-dog collar.**
- The partner is `d01_collar_fresh.wrong_dog`: the next dog in the ordered list recorded on another date.
- Each session is placed on the partner's collar file at the best onset lag. That lag would be rejected as an
  alignment, which is the point.
- Features are computed on that stretch. The probabilities come from the collar model that left out the *partner's*
  date, so no model scores audio it was trained on.
- The session's own pant labels are the reference. Sessions with less than 90% of their frames inside the partner's
  file are left out, and the number used is printed.

**Secondary 2.** "The linear one" is the primary room detector. The gap to the session-centred linear detector, which
shares the boosted model's input, is printed beside it.

**Secondary 3.** The first pass is the FirstLayer `E` intervals, read as in #16. A frame scores 1 inside one and 0
elsewhere.

**Secondary 4.** Pants are clipped to the scored stretch, and the shifted copies wrap around that stretch.

**Secondary 5.** No model is refitted. Dogs are removed from the average, and the table is read on that group's D and
Dc with the full cohort's C1. The 14 dogs of #81 are recomputed with #81's rule and must leave 3 dogs, 4 sessions and 218
pants. For the left-out dates only ranges and verdict counts are printed.

**Secondary 6.** Every pant frame is kept. Only the negatives are restricted.

**Secondary 7.** Frames with a midpoint at or after the end of the last `calls` interval are not scored. The models are
the primary ones, which did train on those frames.

**Command.** The fixed command is unchanged. The scoring pass adds `--keep DIR`, which saves each fold's probabilities
in a private folder outside Git so that a crash does not cost the whole run. It does not change any number.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parents
  [#81](https://github.com/lazarevtill/pets2human/pull/81) and [#44](https://github.com/lazarevtill/pets2human/pull/44);
  plan commit: the first commit of this branch
- Track owner / data steward / analyst / checker: see above; roles are updated when the work is done
