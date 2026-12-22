# Run: C01 positive control · do the 0.4 s handles tell the isolation room from home within a cat?

- Status: **proposed** (this commit freezes the plan; nothing has been scored)
- Species and scope: cats; CatMeows 1.0.2 only; isolation in an unfamiliar place against the two
  situations recorded at home (brushing, waiting for food)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker pending
- Repository commit, runtime version, date, command: this plan commit; Python 3.13 with
  [pinned packages](../../experiments/c01_requirements.txt); 2026-12-22;
  `python -m experiments.c01_handles_room_control WAV_DIR` (written after this commit)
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

Not scored yet.

## Handoffs and track record

- Track C01, parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); related
  [T-9](https://github.com/lazarevtill/pets2human/pull/9) and
  [PR #26](https://github.com/lazarevtill/pets2human/pull/26). Plan commit: this commit. PR: pending.
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles. Checker: pending.
