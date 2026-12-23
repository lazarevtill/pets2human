# Run: does a learned pant detector work better on the dog's collar microphone than on the room microphone?

**Not answered: the "collar" file is a mix, not a clean collar recording.** After the score was read,
[#111](https://github.com/lazarevtill/pets2human/pull/111) found that S02's `M1` files, released as the collar microphone,
match a mix of the shotgun microphone (`M2`) and a second track (`M3`) in the 14 dogs that have both files. An independent
check found the same. `M3` is released as a ceiling microphone but may itself be the one on the dog. So this run compared the
released session recordings with a mix that contains the shotgun microphone. The plan below is kept as it was frozen; see
[Note 1](#note-1--2026-12-23-written-after-the-score-was-read) and [Note 2](#note-2--2026-12-23-after-111s-independent-check).

**What the frozen table reads: inconclusive.** The linear detector's AUC was 0.618 on the mix (file `M1`) and 0.591 on the
session file, a difference of +0.027 (95% interval −0.000 to +0.0514, 17 dogs, 11 dates). A stronger model scored 0.68 on both.

- Status: **question not answered (file is a mix); frozen table reads inconclusive** (plan frozen in `308a947`, scored
  once at `e7077ca`)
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
- One next discriminating test: decided by the outcome, see [What each outcome means](#what-each-outcome-means).
  After Note 1: the same comparison on a real recording from the dog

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

## Note 1 · 2026-12-23, written after the score was read

**File `M1` appears not to be a recording from the dog's collar** (provisional, see below). The release names it as the collar microphone, and this plan, #41
and #81 took it as such. [PR #111](https://github.com/lazarevtill/pets2human/pull/111) compared the raw files. It found
that `M1` equals 1.00 times the raw shotgun file plus 1.41 times the raw cardioid file, and that about −93 dB full scale
is left over, which is 16-bit rounding noise. For the two dogs without a shotgun file, `M1` equals the cardioid file.
Both are room microphones. That covered 15 of the 17 dogs when this was written. The likely reason is that the recorder also saves a stereo mix of all its tracks. Only the
authors can confirm that, and #111's own independent check is still open.

So this run compared one detector on a room recording with the same detector on a mix of the room microphones. **The
question about a microphone on the dog is not answered.**

- *When this was learned.* The first hint came from this run's blind checker. #111 published the finding while the scoring
  pass was still running. The analyst read it only after reading the score. No code, rule or plan text was changed for it.
- *What stays.* The plan, amendment 1, the scored output and the table's reading are kept as they came out. In the JSON,
  the key `collar` means file `M1`. Below, that file is called **the mix (file M1)**.

**Approval wording.** The plan says that model fitting "was approved by the repository owner's standing direction of
2026-12-23". The owner's words that day were general: "Cotninue all for next 36h and do all needed investigation and
research in automode" and "All what allowed and clear licence - allowed - dont wait for me on anything". They name neither
this plan nor a model. The owner can confirm or overrule this in the PR.

## Note 2 · 2026-12-23, after #111's independent check

Note 1 is kept as written, but two of its statements were too strong.

- **Confirmed for the 14 dogs with both files:** `M1` typically matches `M2` + 1.4125 × `M3` to rounding precision, in both
  channels and over the full band. Two more dogs have only `M3` to compare and one has only `M2`, so the formula cannot be
  tested there.
- **Corrected:** Note 1 calls both parts room microphones. That holds for `M2`. The recorder's tags, the level at which
  `M3` clips and the sounds it favours fit a clip-on microphone on the dog better than a ceiling microphone. This is
  strong but indirect, and only the authors can settle it.
- **What it means here:** if `M3` is on the dog, this run tested the dog's microphone diluted with the shotgun. A small or
  absent gain on such a mix does not show that the dog's own microphone would add nothing.

- **The other arm is the released session recording, not a proven room microphone for every dog.** #111 found that 27 of the 30
  session files are cuts of the shotgun and three, from two dogs, are cuts of `M3`. Below, that arm is called *session file*.
  The plan and Note 1 say "room".

No code, score or table changed. Below, "mix (file M1)" keeps its meaning.

## Results · 2026-12-23

**Reading of the frozen table: inconclusive.** Scored once, at `e7077ca`, exit 0. The table was written for a collar
microphone. Its reading now only describes the session files against a mix that contains the shotgun microphone.

### Primary

| 17 dogs, 11 dates | Mix (file M1) AUC | Session file AUC | Mix minus session | Dogs higher on the mix |
| --- | ---: | ---: | ---: | ---: |
| **As planned (D)** | 0.618 (0.574 to 0.667) | 0.591 (0.564 to 0.624) | **+0.027 (−0.00003 to +0.0514)** | 12 of 17 |
| Each session centred (Dc) | 0.622 (0.589 to 0.660) | 0.614 (0.588 to 0.643) | +0.008 (−0.018 to +0.031) | 8 of 17 |

- *Supported* needed a mean of 0.05 and a lower end above 0. Both fail, the second by almost nothing.
- *Contradicted* needed both upper ends below 0.05. Dc passes. D misses by 0.0014.
- The plan's forecast was "contradicted". It was not met.

### Planned next to the verdict: the stronger model

| 17 dogs | Mix (file M1) AUC | Session file AUC | Mix minus session |
| --- | ---: | ---: | ---: |
| Gradient boosting, sessions centred | 0.677 (0.651 to 0.704) | 0.678 (0.654 to 0.700) | −0.000 (−0.019 to +0.014) |

On the session file alone, boosting beats the primary linear detector by 0.087, and the centred linear one, which has the
same input, by 0.063. The plan's bar was 0.05, so **the linear model was a limit on the session files**. This does not depend on
`M1`. It is a secondary result on dogs whose session files had been used before.

### Controls

| Control | Session file | Mix (file M1) | Reading |
| --- | ---: | ---: | --- |
| C1: voiced sounds, 9 dogs, 7 dates, 448 events | 0.924 (0.904 to 0.942) | 0.914 (0.884 to 0.937) | passed, 0.70 needed on both |
| Pant labels rolled by half a session | 0.505 (0.490 to 0.518) | 0.494 (0.479 to 0.506) | near 0.5, as needed |
| `M1` file of another date's dog, 24 sessions, 14 dogs | not applicable | 0.512 (0.503 to 0.522) | slightly above chance |

- **C1** shows that the detector finds barks, growls and similar sounds in both files. The weak pant scores are therefore
  not a broken pipeline. No planned control could notice that `M1` holds the shotgun's sound: a mix with the shotgun aligns
  well, passes C1 and fails the wrong-dog test, just as a clean collar recording would.
- **The wrong-dog score is above the rolled level by about 0.02.** The plan said this would mean that something other than
  the dog's own sound carries part of the score. The two controls cover different dogs (14 and 17), and the cause was not
  looked for. The excess is small beside the 0.118 above chance of the matching file. Six sessions had no placement with
  90% coverage and were left out.

### Other secondary analyses (frozen, uncorrected)

| Analysis | Mix (file M1), or as named | Session file | Difference |
| --- | ---: | ---: | ---: |
| Both files together, minus session file alone | 0.636 (both) | 0.591 | +0.045 (+0.018 to +0.065) |
| Pants against quiet frames only | 0.643 | 0.604 | +0.039 (+0.018 to +0.061) |
| Without frames after the last annotated sound | 0.618 | 0.591 | +0.027 (+0.0004 to +0.051) |
| #44's score: top 20%, pant time above shifted copies | 0.064 | 0.059 | +0.006 (−0.032 to +0.030) |

- **First annotation pass** as a yes/no detector: 0.784 (0.745 to 0.822). Every detector stays below it. It is an upper
  reference: the reviewed layer was edited from it, and a yes/no answer is not a ranking.
- **Pants against quiet** is only slightly higher than the primary. Confusion with other sounds explains little of the error.

**Cohorts, with what the same table would say:**

| Dogs | D | Dc | Table |
| --- | ---: | ---: | --- |
| **All 17 (primary)** | +0.027 (−0.000 to +0.051) | +0.008 (−0.018 to +0.031) | **inconclusive** |
| 12 reserved dogs | +0.018 (−0.020 to +0.042) | −0.001 (−0.034 to +0.018) | contradicted |
| 14 dogs first scored in #81 | +0.026 (+0.005 to +0.043) | +0.008 (−0.011 to +0.027) | contradicted |
| One date left out, 11 versions | mean +0.021 to +0.035 | not listed | inconclusive 8 times, contradicted 3 times |

**Exploratory, chosen after scoring:** #111's sound-only rule names three dogs (four of their six sessions) whose `M1`
file repeats the session file. Without them D is +0.021 (−0.012 to +0.043) and Dc is +0.003 (−0.026 to +0.024), 14 dogs, 9
dates, from the saved probabilities with nothing refitted. The table would then read "contradicted". That still compares
the session files with a mix.

### What this run still shows

- **No clean answer about a microphone on the dog**, in either direction.
- For the *session files*: a model that can combine features ranks pant frames better than #44's linear one, 0.678
  against 0.591 (0.614 with centring). It still puts about a third of the pairs of one pant frame and one other frame in
  the wrong order, and stays below the first annotation pass (0.784).
- Whether labels or detector set that remaining gap is open.

The plan's section "What each outcome means" does not apply, because all its branches assume a clean collar recording.

**Next discriminating test.** `M3` on its own against `M2`, in the 14 dogs with both files, after a frozen test of whether the
dog wore `M3`. #81's energy rule can do this without fitting a model. More dogs with `M1` would not help.

### Limits

- One laboratory, 17 young dogs, 11 dates. Seven of the dates have one dog, so the interval is approximate.
- The table's reading turns on 0.0014 at one interval end.
- The session-file arm of 12 dogs was already scored in #44. All 17 dogs are now spent for these detectors on the session files.
- One session's reviewed layer stops 142 s before its audio. Those frames trained the models as non-pant.
- Many secondary numbers are shown without correction. Read them as descriptions.

### Order of events, deviations and checks

- Plan `308a947`; harness, synthetic tests and amendment 1 in `e7077ca`, pushed before any fit; then one scoring pass.
  Later commits change only the script's opening note, not its code.
- Before that commit two things failed, with nothing fitted on real data. The synthetic end-to-end signal could not be
  aligned and was replaced. A private count of the inputs stopped because first-pass files have a longer name ending
  than I assumed; the reader was corrected.
- Inputs were profiled first, without relating any feature to a label: 373,732 frames, 47.1% pant, 3.6% voiced, no
  missing or duplicated rows, no dog on two dates. I did not compare the two files' waveforms, which would have shown
  the repeated recordings before scoring.
- **The pass took 3 h 49 min, not about an hour**, on an overloaded machine, with two BLAS threads and one OpenMP thread.
  It did not crash or resume. No convergence warning in 77 linear fits.
- The 17 `M1` files were fetched by the track owner's agent with #81's `fetch`, which checks CRC-32. I checked their
  number and total size (2,184,652,772 bytes, as in #81). MD5s of files 03, 04, 05 and 07 were checked by the script.
- The analyst had not seen the blind checker's numbers when writing this record. The analyst did see, in #111's plan and
  after the score, one remark: that result changes when two of the affected dogs are left out.
- No person has checked the result.

### Independent check

A third agent had the plan only. It wrote its own code, with its own solver for the logistic regression, and stored that
code's hash before it scored. The track owner compared the two results after both were final.

| Quantity | This run | Blind rebuild |
| --- | ---: | ---: |
| Mix minus session file, as planned (D) | +0.0272 (−0.00003 to +0.0514) | +0.0273 (+0.0003 to +0.0516) |
| Mix minus session file, sessions centred (Dc) | +0.0076 (−0.0176 to +0.0313) | +0.0078 (−0.0172 to +0.0313) |
| Voiced control, session file and mix | 0.924 and 0.914 | 0.923 and 0.914 |
| First annotation pass | 0.784 (0.745 to 0.822) | 0.784 (0.745 to 0.822) |
| Reading of the frozen table | inconclusive | inconclusive |

- **The sign of D's lower end is not stable.** It is just below 0 here and just above 0 in the rebuild. The reading does
  not turn on it: the mean is below 0.05 in both, so "supported" fails either way.
- A second rebuild with the library solver named in the plan gives +0.0273 (+0.0001 to +0.0516).
- The checker found, before scoring, that two dogs' `M1` files repeat the session recording. Refitted without those two
  dogs, D is +0.012 (−0.028 to +0.043) and Dc −0.006 (−0.040 to +0.017), 15 dogs, 10 dates.
- The check covers the table above. Boosting, both files together, the shifted-label and wrong-dog controls and the other
  secondary numbers were not rebuilt.

### Reproduce

From the repository root. Check the release terms before fetching. Keep everything outside Git.

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
for name in 07%20Readme.txt 05%20Metadata.csv 04%20Annotations.zip 03%20Play%20session%20recordings.zip
do
  curl -fsSL "$base/$name/content" -o "$work/${name%%\%*}"
done
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/d01_learned_frames_requirements.txt
"$work/env/bin/python" -m unittest tests.test_d01_collar_learned
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=1
"$work/env/bin/python" -m experiments.d01_collar_fresh fetch "$work" "$work/m1"   # ~962 MB; rerun to resume
"$work/env/bin/python" -m experiments.d01_collar_learned score "$work" "$work/m1" > "$work/result.json"
shasum -a 256 "$work/result.json"
rm -r "$work/m1" "$work/03"
```

SHA-256 of the scored [output](2026-12-23-d01-collar-learned-detector.json):
`460831dca1311e460c893e656f7da9e8883a541b046afd8ab9bd37eb3369eb8b`. Another machine may differ in the last digits.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parents
  [#81](https://github.com/lazarevtill/pets2human/pull/81) and [#44](https://github.com/lazarevtill/pets2human/pull/44);
  plan commit: the first commit of this branch
- [PR #104](https://github.com/lazarevtill/pets2human/pull/104); plan
  `308a947d07ee5e0ba736fe8c31a1fa1d9d93615497018e3e3c95ffca49d93027`; scored commit
  `e7077cae0f7af727a4bda3a39d851704abe7eb5d1fcb80402caeb42a7a01d75e`
- Track owner / data steward / analyst / checker: @lazarevtill, accountable owner; one Claude Code agent (Opus 5.6)
  wrote the plan; a second was data steward and analyst; a third, the blind checker, rebuilt the primary from the plan. The
  track owner compared the two results
- Output from each role and unresolved responsibility: the analyst returned the script, tests, amendment 1, one scoring
  pass and this record. The `M1` copies are deleted. Open: the owner's answer on the model fit;
  deletion of the saved fold probabilities
- Independent replay or self-check; separate fresh-data replication if any: the summary was recomputed from
  the saved probabilities with identical figures (self-check, no refit); [the blind rebuild](#independent-check) agrees
  within 0.001 on every quantity it covers; no new dogs
- Links: [contribution log](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log), proposed discovery
  impact [no change](../../DISCOVERY_REVIEWS.md)
