# Run: C01 positive control · do the 0.4 s handles tell the isolation room from home within a cat?

- Status: **contradicted within scope**: under the frozen rule the handles are *insensitive to place*
  (plan frozen in `a9d568a`, code and power table in `d7e3f58`, scored once)
- Species and scope: cats; CatMeows 1.0.2 only; isolation in an unfamiliar place against the two
  situations recorded at home (brushing, waiting for food)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker: a second Claude agent, see the handoffs
- Repository commit, runtime version, date, command: plan `a9d568a`, scored at `d7e3f58`; Python 3.13 with
  [pinned packages](../../experiments/c01_requirements.txt); 2026-12-22;
  `python -m experiments.c01_handles_room_control WAV_DIR` (written after the plan commit)
- Dataset source, pinned version and permitted use: CatMeows 1.0.2,
  [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), `dataset.zip`, MD5
  `b5fa911bcd6514e39dfef6876f747df4`. The Zenodo record states CC BY-NC 4.0 for non-commercial
  scientific research; the [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20) says
  CC BY 4.0. This run follows the stricter record ([S03](../../SOURCES.md#s03-catmeows)).
- Creator, collection and annotation credits: Luca Andrea Ludovico, Giorgio Presti, Simona Cannas,
  Monica Battini and Silvana Mattiello (S03). Situation, cat, owner and session codes are theirs.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  the 439 clips admitted by `c01_handle_control.admit`, read locally, reduced to features and then
  to aggregate scores. Non-commercial. No new recordings, no animal contact, no playback. Only
  counts, accuracies, intervals and p-values per numbered home are published; no audio, file
  name, cat or owner code, feature, per-clip output or model.
- Documented basis for each step and any unresolved gap: the CC BY-NC 4.0 record allows this
  non-commercial analysis with credit; same subset and kind of use as [PR #1](https://github.com/lazarevtill/pets2human/pull/1)
  and [PR #9](https://github.com/lazarevtill/pets2human/pull/9). No gap known.
- Labels and meaning: situation codes are recorded situations, not intents. **Place** is derived
  from them: isolation (I) was recorded where the cat was taken to an unfamiliar environment;
  brushing (B) and food (F) at home. The session digit is the repetition number of a situation.

## Question

C01, T-9 and [PR #26](https://github.com/lazarevtill/pets2human/pull/26) use the outer 0.4 s of
each clip (the *handles*) as a background control, and two of them read a near-chance handles
score as "background does not explain this". That reading is only meaningful if the handles can
see a difference we know exists. The isolation room is one: within a cat, I clips were recorded in
a different place from B and F clips.

**Within a cat, across different session numbers, do the handles alone match isolation blocks to
isolation blocks rather than to home blocks?** The meow core is a secondary arm.

**Claim under test:** the C01 handle features are sensitive to a known change of recording place
inside one cat's recordings.

## Eligibility and grouping

- Admit with `c01_handle_control.admit`: 440 WAVs, one mis-coded duplicate dropped, 439 clips,
  21 cats, 11 homes, pinned digest.
- **Place:** I = isolation; home = B or F, pooled.
- **Block:** one cat, one place, one session digit. A home block pools that cat's B and F clips
  with the same session digit. The one block with session digit 4 is its own session.
- **Triplet:** for a cat, a session v that has both an I block and a home block, plus an
  **anchor**, which is any block of the same cat (I or home) at a session u ≠ v. Every such
  triplet is scored. Anchor and comparison blocks never share a session digit.
- **Recount from file names (frozen):** 15 cats in 8 homes qualify (8 cats in one home, 1 in each
  of the other 7), 78 triplets (per cat 12, 12, 12, 12, 6, 6, 4, 4, 3, 2, 1, 1, 1, 1, 1),
  66 blocks, 357 clips. 27 cat × session units hold both places. The editor's estimate was about
  13 cats in 7 homes; the recount above is what the code must reproduce.
- **Stop rule:** if fewer than 4 homes qualify, stop as underpowered. 8 qualify, so the run proceeds.

## Features and metric

- **Handles (primary):** C01's `read()["handles"]`: first and last 0.4 s, C01 cepstral summary
  (mean and population SD over frames of 13 DCT coefficients, 26 values, including the mean of
  coefficient 0, i.e. level).
- **Meow core (secondary):** C01's `read()["vocal"]`: samples from 0.5 s to 0.5 s before the end,
  same 26 values plus log duration.
- **Whitening, as in T-9, leave-home-out:** for each scored home, T-9's `whitener` (within-cat
  covariance, correlations shrunk halfway to zero, symmetric inverse root) is estimated from all
  admitted clips of the **other 10 homes**, separately per arm, and applied to the scored home's
  clips. A block vector is the mean of its whitened clips.
- **Distance:** D(a, b) = ‖a − b‖² − t / n_b, where n_b is block b's clip count and t is the mean
  squared distance of a whitened clip from its block mean in the other 10 homes (summed over
  features; divisor clips minus blocks; same leave-home-out whitening). The second term removes
  the expected share of clip noise in b. Without it, a block with fewer clips is farther from
  everything, and unequal clip counts between I and home blocks could pass for place.
- **Triplet outcome:** correct if the anchor is nearer (smaller D) to the block of its own place
  than to the other block at session v; a tie counts 0.5.

## Primary statistic, null and interval

- **Accuracy:** triplet outcomes averaged within a cat, then cats within a home, then homes with
  equal weight. Chance 0.5.
- **Null:** within each of the 27 cat × session units that hold both places, swap the two place
  labels with probability 1/2, independently between units. Blocks keep their clips, and the
  anchor's own label swaps with its unit. 2^27 labelings are too many to enumerate, so 20,000 are
  drawn, row 0 being the true labeling, seed 20261221, the same labelings for every arm.
  One-sided p = share of labelings scoring at least the observed accuracy. Accuracy below 0.5
  would not be evidence that the handles see place.
- **Interval:** delete-one-home jackknife, t with H − 1 = 7 degrees of freedom, 95%, clipped to
  [0, 1], as T-9 did with cats. Also reported: the range of the estimate when each home is left out.

## Decision rule (handles arm only)

- **Handles see place:** p ≤ 0.05 **and** the interval lies above 0.5. Then the earlier
  "background did not identify X" statements stand as meaningful, for differences at least as
  large as this one.
- **Handles insensitive to place:** p > 0.05 **and** the upper bound is below 0.75. The record must
  then state that the C01, T-9 and PR #26 background arms are weak controls, and the README and
  [theory](../../theories/current/cat-context.md) text are qualified.
- **Inconclusive:** anything else.

The meow arm gets the same estimate, interval and p, and no verdict.

## Also reported, cannot change the verdict

1. **T-9's handle features:** the same 26 values without the mean of coefficient 0 (25 values), as
   in T-9's background arm. Shows whether level alone carries a positive result.
2. **Plain distance:** D without the clip-count term.
3. **Home = F only** (B dropped): separates the room from brushing noise. Recount: 9 cats in 5 homes,
   38 triplets, 14 swappable units.
4. **Home = B only** (F dropped): 13 cats in 7 homes, 68 triplets, 24 swappable units.
5. **Descriptive:** handle peak level (`c01_handle_control.peak_db` over the two handles, loudest
   25 ms frame), mean over I clips minus mean over home clips, per numbered home, scored cats only.
6. Per-home triplet counts and accuracies for both arms, and the null mean.

Checks 3 and 4 use their own labelings from the same seed. Their p-values are uncorrected.

## Power, frozen before scoring

Synthetic studies at the real block structure (clip counts per cat × place × session and per
home, from file names; no audio): 26 features; each cat an offset (SD 1), each block an offset
(SD 0.7), each clip noise (SD 1); each home its own random isolation-room vector of a chosen
strength added to its I clips in every session; features then randomly scaled and rotated so that
whitening matters. Each study runs the same code with 2,000 labelings. Rows: strength 0 (null,
including unequal clip counts) and a range of strengths, reported by mean accuracy with the share
of studies ending in each verdict, and the null rate of the plain distance. The table is added to
this record in the code commit, before the real score, and does not change the rule.

**Table added in the code commit, before scoring.** Synthetic only, no audio; 2,000 studies per row:
`python -m experiments.c01_handles_room_control WAV_DIR --simulate 2000` (3.5 min, 2 processes).

| Room strength | Mean accuracy | Handles see place | Insensitive | Inconclusive | p ≤ 0.05 | Plain distance: accuracy, p ≤ 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 (no room) | 0.499 | 2.3% | 38% | 59% | 3.8% | 0.528, 5.1% |
| 0.3 | 0.551 | 7.4% | 25% | 68% | 11% | 0.574, 12% |
| 0.45 | 0.607 | 17% | 12% | 72% | 23% | 0.625, 23% |
| 0.6 | 0.678 | 28% | 2.4% | 69% | 41% | 0.688, 44% |
| 0.75 | 0.752 | 48% | 0.4% | 52% | 68% | 0.753, 69% |
| 0.9 | 0.816 | 65% | 0.05% | 35% | 85% | 0.814, 87% |
| 1.2 | 0.912 | 93% | 0% | 7.5% | 98% | 0.904, 97% |
| 1.8 | 0.983 | 100% | 0% | 0.2% | 100% | 0.978, 100% |

Read it as follows. With no room effect the rule calls "see place" 2.3% of the time. The plain
distance drifts to 0.528 from unequal clip counts alone; the clip-count term removes that drift.
The rule finds a room effect 80% of the time only at a true accuracy near 0.87. When the true
accuracy is 0.68 or more, it calls the handles insensitive in at most 2.4% of studies, so an
"insensitive" verdict means the effect is probably smaller than that. Between about 0.55 and 0.8 an
inconclusive result is the most likely outcome.

## Rival explanations

| Explanation | Handles | Handles without level | F-only check | Meow |
| --- | --- | --- | --- | --- |
| Handles carry room acoustics or room noise | above 0.5 | above 0.5 | above 0.5 | any |
| Only recording gain differs by place | above 0.5 | near 0.5 | above 0.5 | any |
| Handling noise of brushing, not the room | above 0.5 | any | near 0.5 | any |
| Meow leaking into the handles, voice differs by situation | above 0.5 | any | any | above 0.5 |
| Unequal clip counts | removed by the clip-count term; plain distance shows its size | | | |
| Handles at the codec floor see nothing | near 0.5 | near 0.5 | near 0.5 | any |

## Data already inspected

- By this agent: file-name counts only (cats, homes, situations, sessions, clips per block, the
  recounts above). No audio, feature or score of this comparison has been computed.
- Published results on the same clips, read before freezing: C01's handles predicted situation on
  held-out homes at macro-F1 0.394 (prior 0.325, interval reaching below it); its post hoc checks
  had the handles at 0.442 with random session blocks (p ≈ 0.024 against shuffled blocks) and
  0.446 with cats held out; handles sit near the codec floor (median −68 dBFS against −34 dBFS in
  the core). T-9's handles matched cats at 0.505 across sessions and 0.77–0.79 within one recording.
  PR #24's refit with each cat's mean removed gave handles 0.407. These pool situations and do not
  compare places within a cat, but they make a positive result foreseeable rather than surprising.

## Known limits before scoring

- 8 homes, 7 of them with one cat and 1 to 12 triplets, so home scores are coarse and the interval
  will be wide. The power table says how wide.
- Place is tied to situation: a positive result shows that the handles see place **or** what goes
  on there. Checks 1, 3 and 4 narrow this; none removes it.
- Home pools B and F, whose sessions with the same digit may be different days.
- The jackknife treats homes as independent samples of homes.
- A positive result shows sensitivity to a whole-room change, which is larger than most
  differences the earlier controls had to catch. A negative one is decisive for weak controls.

## Results

Scored once from `d7e3f58`, in 9 seconds. [Aggregate output](2026-12-22-c01-handles-room-positive-control.json).
Everything above this heading is the frozen plan; since freezing, only the status line, the commit
and command notes and the power table (added before scoring, as the plan said) have changed. In a
cleanup after the check (2026-12-22), the checker note in the role line was changed from "checker pending".

**Verdict under the frozen rule: handles insensitive to place.** Within a cat, across sessions, the
0.4 s handles did not match isolation blocks to isolation blocks. The estimate was below chance,
the p-value far above 0.05 and the upper bound below 0.75.

| Triplet accuracy, chance 0.50; 8 homes, 15 cats, 78 triplets | Estimate | 95% interval (home jackknife) | p (one-sided) | Leaving one home out |
| --- | --- | --- | --- | --- |
| **Handles (primary)** | **0.309** | **0.072 to 0.545** | **0.95** | 0.257 to 0.353 |
| Meow core (secondary) | 0.518 | 0.217 to 0.819 | 0.48 | 0.449 to 0.592 |

Over 20,000 labelings the null averaged 0.502 for the handles and 0.500 for the meow. According to the power table,
a true accuracy of 0.68 or more leads to this verdict in at most 2.4% of synthetic studies.

| Also reported (frozen; uncorrected) | Homes / cats / triplets | Handles | Meow |
| --- | --- | --- | --- |
| T-9's handle features, without mean level | 8 / 15 / 78 | 0.306 (0.073 to 0.539), p = 0.95 | – |
| Plain distance, no clip-count term | 8 / 15 / 78 | 0.320 (0.069 to 0.571), p = 0.93 | – |
| Home = food only | 5 / 9 / 38 | 0.540 (0.201 to 0.879), p = 0.42 | 0.787 (0.502 to 1.000), p = 0.025 |
| Home = brushing only | 7 / 13 / 68 | 0.543 (0.265 to 0.820), p = 0.34 | 0.480 (0.140 to 0.820), p = 0.53 |

| Home | Cats | Triplets | Handles | Meow | Handle peak level, isolation minus home |
| --- | --- | --- | --- | --- | --- |
| H1 | 8 | 41 | 0.635 | 0.646 | −4.1 dB |
| H2 | 1 | 12 | 0.667 | 0.667 | −4.7 dB |
| H3 | 1 | 3 | 0.333 | 1.000 | +2.4 dB |
| H4 | 1 | 12 | 0.333 | 0.833 | −1.4 dB |
| H5 | 1 | 6 | 0.500 | 0.500 | −6.0 dB |
| H6 | 1 | 2 | 0.000 | 0.500 | −6.6 dB |
| H7 | 1 | 1 | 0.000 | 0.000 | −3.6 dB |
| H8 | 1 | 1 | 0.000 | 0.000 | −14.4 dB |

Homes are numbered by scored clips. Isolation handles peaked lower than home handles in 7 of 8
homes (median −4.4 dB). The handles therefore differ by place in a simple way, but this difference
did not let blocks be matched across sessions.

**Reading the result.** The two largest homes, holding 9 of the 15 cats and 53 of the 78
triplets, scored 0.64 and 0.67. The other six homes scored 0 to 0.5 and pulled the home-weighted
estimate below 0.5; five of them have 6 or fewer triplets, so their scores are close to coin flips. The
frozen weighting counts every home equally, and that is what the verdict uses. The meow's 0.787 with
food at home is one of seven uncorrected secondary results and is not evidence that the meow tracks
place or situation.

### Self-check

The same agent recounted the primary handles estimate with a separate loop-based script
(dictionaries of blocks, explicit whitening per home, no shared scoring code). It found 8 homes,
15 cats, 78 triplets, 0.30859 and 0.07243 to 0.54476, which match the run exactly. A unit test
confirms that the fast shuffle (flipping outcomes) gives the same score as relabelling the clips
and scoring again. Rerunning the scoring command after adding the exploratory code gave
byte-identical output. A second Claude agent later replayed the run, not blind (see the handoffs);
no human has checked it.

### Exploratory, after scoring

Chosen after the result was known (`--exploratory`). These checks cannot change the verdict.

| Handles variant | Homes equal (frozen weighting) | Cats equal | Triplets equal | Share of labelings at or below |
| --- | --- | --- | --- | --- |
| C01 handles, 26 values | 0.309 | 0.461 | 0.500 | 5.7% |
| Mean level only (1 value) | 0.526 | 0.533 | 0.513 | 60% |
| Handle peak level only (1 value) | 0.427 | 0.500 | 0.462 | 27% |

- Weighting cats or triplets equally puts the handles at chance (0.46, 0.50), so the below-chance
  frozen estimate reflects the one-cat homes that scored below 0.5 (H3, H4 and H6 to H8), not a
  consistent reversed room signal. Below chance is not significant: 5.7% of
  labelings score as low.
- Level alone does not match place across sessions either, although isolation is quieter in 7 of 8
  homes. A likely reason, not measured here, is that level changes about as much between sessions
  of the same place as between places.

## Control outcome and remaining confounds

- **This was the control, and it failed.** The C01 handle features, compared as in T-9, did not detect
  a change of place that is known to exist. As the frozen rule requires: **the background arms of
  C01, T-9 and PR #26 are weak controls.** A near-chance handles score there cannot be read as
  "background does not explain this". In C01, the handles still scored as high as the meow; a
  weak control does not make that tie meaningful in either direction.
- What the result does not separate: (a) the 0.8 s of handles carries too little room information
  at 8 kHz near the codec floor; (b) session-to-session changes in the handles (headset fit,
  gain, day) outweigh the room within a cat; (c) a session digit may not mark the same day for
  isolation and home, so v pairs blocks from different days. All three make the handles a weak
  control for differences across sessions, which is what T-9 and C01 needed.
- A modest room effect is not excluded. The two largest homes scored 0.64 and 0.67, and under the
  power table a true accuracy near 0.6 ends in this verdict 12% of the time. What the result rules
  out, with the usual caveats, is a room signal strong enough to make these handles a dependable control.
- The positive control is narrower than C01's classifier: a learner trained across homes could
  weight level more than this distance does. A level difference exists (median 4.4 dB), but level
  alone did not match place here either.

## Conclusion

On CatMeows, the 0.4 s handles around each meow did not tell an unfamiliar isolation room from
home within the same cat across sessions (0.31, interval 0.07 to 0.54, 8 homes). As used in C01,
T-9 and PR #26, they are therefore a weak control. The earlier near-chance background scores do not
show that background is harmless. This qualifies the T-9 finding (the meow beat a weak background
control) and adds nothing about meows or meaning.

**For the translator:** the background check used so far is too weak, so a stronger one is needed
before any "beats its background" claim is trusted: longer stretches of background, or recordings
whose background is known to differ.

## One next discriminating test

Repeat the frozen triplet test with background taken from longer meow-free stretches of the uncut
CatMeows recordings (`extras.zip`, already used by T-8), cut by a rule fixed in advance. An interval
above 0.5 would place the weakness in the 0.8 s handles. A result that is again insensitive would
mean that CatMeows background holds no usable room signature across sessions, so no background control
built from it can be trusted.

## Reproduce

Download `dataset.zip` from [Zenodo](https://doi.org/10.5281/zenodo.4008297) under its terms, check
the MD5 and extract the WAVs outside the repository. From the repository root, with Python 3.13:

```sh
pip install -r experiments/c01_requirements.txt
python -m unittest tests.test_c01_handles_room_control
python -m experiments.c01_handles_room_control WAV_DIR                  # frozen score, 9 s
python -m experiments.c01_handles_room_control WAV_DIR --simulate 2000  # power table, 3.5 min, 2 processes
python -m experiments.c01_handles_room_control WAV_DIR --exploratory    # post hoc checks
```

The runner stops unless all 440 clips match the pinned release. Output is aggregate only.

## Sources and permission

CatMeows 1.0.2 ([S03](../../SOURCES.md#s03-catmeows)) by Luca Andrea Ludovico, Giorgio Presti,
Simona Cannas, Monica Battini and Silvana Mattiello, [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297);
dataset paper [10.1007/978-3-030-67835-7_20](https://doi.org/10.1007/978-3-030-67835-7_20). The
Zenodo record specifies [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and
non-commercial scientific research, and this run follows that stricter term. Subset: the 439 clips of `dataset.zip` admitted by
the C01 rule, 357 of them scored and all 439 used for leave-home-out scaling; `extras.zip` not used.
Actions: clips read locally, cut into handles and core, and reduced to cepstral summaries, block means and
counts. Published: code, counts, accuracies, intervals, p-values and level differences per numbered
home. Not published: audio, file names, cat, owner or session codes, features, per-clip outputs or
models. No external input other than S03 was used. No gap known.

## Handoffs and track record

- Track C01, parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); related
  [T-9](https://github.com/lazarevtill/pets2human/pull/9) and
  [PR #26](https://github.com/lazarevtill/pets2human/pull/26). Plan commit `a9d568a`; code and power
  table `d7e3f58`; [PR #32](https://github.com/lazarevtill/pets2human/pull/32).
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles. Checker: a second Claude agent (Opus 5.5) checked head `7b61a50` on 2026-12-22, not blind (it read the PR): pass with minor issues. It reran the frozen score at the
  head and from a git archive of `d7e3f58` (both equal to the committed JSON), `--exploratory` and
  `--simulate 2000` (equal to the committed rows), all test modules and the link checker, and checked
  commit order, privacy and the numbers in every record. Fixed in a cleanup the same day: the README's
  C01 sentence (the control tested the same handle features with a within-cat distance, not C01's
  classifier), the null means (0.502 and 0.500, not 0.502 for both), the PR body's account of which
  homes pull the estimate below 0.5, and this checker note. Not checked by anyone: that the real data
  were scored only once (this rests on the commit history).
- Steward output: terms, pinned input, file-name recount. Analyst output: plan, harness, synthetic
  tests, power table, one score, exploratory checks, aggregate JSON.
- Self-check by the same agent (above) and the non-blind replay by a second Claude agent; no blind or
  human check. No fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
  Proposed discovery impact: qualifies the T-9 finding's background comparison; README and theory text qualified.
