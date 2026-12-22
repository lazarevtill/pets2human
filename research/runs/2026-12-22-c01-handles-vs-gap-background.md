# Run: C01 background check · do the 0.4 s handles sound like the background of their own uncut recording?

- Status: **supported within scope**: the handles carry the background of their own recording
  (plan frozen in `4821f57`, scored once from `8f43be8`)
- Species and scope: cats; CatMeows 1.0.2 only; the clips that can be found in the 30 uncut
  recordings the authors published beside the dataset
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; checker pending
- Repository commit, runtime version, date, command: this plan commit; Python 3.13 with NumPy
  ([requirements](../../experiments/cat_call_order_requirements.txt)); 2026-12-22;
  `python -m experiments.c01_handles_gap WAV_DIR SEQUENCE_DIR` (written after this commit)
- Dataset source, pinned version and permitted use: CatMeows 1.0.2,
  [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297). `dataset.zip` MD5
  `b5fa911bcd6514e39dfef6876f747df4`; `extras.zip` MD5 `7663bb5e1de2c808beeb202a52dc99ab`, fetched
  again on 2026-12-22 into a new empty folder and checked. The Zenodo record states CC BY-NC 4.0;
  the [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20) says CC BY 4.0. This run follows
  the stricter record ([S03](../../SOURCES.md#s03-catmeows)).
- Creator, collection and annotation credits: Luca Andrea Ludovico, Giorgio Presti, Simona Cannas,
  Monica Battini and Silvana Mattiello (S03). The clips, their cutting, the uncut recordings and the
  situation, cat, owner and session codes are theirs.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  the 439 clips admitted by `c01_handle_control.admit` and the 30 files in the `sequences` folder of
  `extras.zip` (pinned by `cat_call_order.require_sequences`), read locally, reduced to features and
  then to aggregate scores. Non-commercial. No new recordings, no animal contact, no playback. Only
  counts, accuracies, levels, intervals and p-values per numbered home are published; no audio,
  file name, cat or owner code, feature, per-clip output or model.
- Documented basis for each step and any unresolved gap: the CC BY-NC 4.0 record allows this
  non-commercial analysis with credit. The same two archives were used the same way in
  [PR #8](https://github.com/lazarevtill/pets2human/pull/8). No gap known.
- Labels and meaning: no situation label enters the statistic. A **recording** is one uncut file;
  its cat, situation and session come from the authors' file name. A **home** is the cat's majority
  owner code, as in C01. Situation codes are recorded situations, not intents.

## Question

C01 ([PR #1](https://github.com/lazarevtill/pets2human/pull/1)), T-9
([PR #9](https://github.com/lazarevtill/pets2human/pull/9)) and
[PR #26](https://github.com/lazarevtill/pets2human/pull/26) use the outer 0.4 s at each end of a
clip (the *handles*) as the clip's background. C01 noted that the handles sit near the recorder's
codec floor. If they do, a near-chance handles score says little about the room, the recorder or
the home.

**Do the handles of a clip resemble the call-free audio of the uncut recording the clip came
from more than the call-free audio of a recording from another home?**

**Claim under test:** the C01 handle features carry the background of their own recording,
measured against an external reference that the clips do not contain.

**Related work.** [PR #32](https://github.com/lazarevtill/pets2human/pull/32) asks whether the
handles separate the isolation room from home inside a cat, using the clips only. This run uses a
different reference (stretches of the uncut recordings outside every clip) and a different
contrast (recording against recording, across homes). Either can fail while the other passes.

## Eligibility

1. **Clips:** `c01_handle_control.admit`: 440 WAVs, one mis-coded duplicate dropped, 439 clips,
   21 cats, 11 homes, pinned digest.
2. **Recordings:** `cat_call_order.require_sequences`: the 30 uncut files of `extras.zip`, pinned
   digest. Each belongs to one session (cat, situation, session digit) of `cat_call_order.admit`.
3. **Location, as in T-8:** each clip of the recording's session is searched in that recording with
   `cat_call_order.locate` on the clip without its 0.5 s handles. A clip is **located** if the best
   normalized correlation is above **0.999**. Its **span** in the recording is from 0.5 s before
   the located core to 0.5 s after it, i.e. the whole clip. Only located clips enter the test.
4. **Loud frames, frozen:** frame power with `cat_call_order.power` (recording mean removed, 25 ms
   frames every 10 ms). Level = 10·log10(power + 1e-9). A frame is **loud** if its level exceeds the
   recording's 20th-percentile frame level by more than **10 dB**.
5. **Gap background:** a frame is excluded if its 25 ms window lies within **0.5 s** of a loud
   frame's window or of a located clip span. Frame f stands for samples 80f to 80f + 79. Each run
   of consecutive kept frames is cut from its start into non-overlapping **0.4 s** pieces; a
   remainder shorter than 0.4 s is dropped.
6. **Eligible recording:** at least one located clip and at least **3** gap pieces. Recordings
   that fail are dropped and counted.

### Change from the editor's rule, made before any feature was computed

The editor's rule used a 1 s margin and 0.8 s pieces. Counting eligible recordings with that rule
(counts only, see below) left **2 of 30 recordings, in 1 home**: the primary stratum, which needs two
homes, would be empty. The recordings are short (median 11.5 s) and dense with calls (median 34% of
frames loud). The margin and piece length were then counted on the grid {1.0, 0.75, 0.5, 0.25} s ×
{0.8, 0.4} s. The rule frozen here is **the largest margin that keeps at least 5 homes, with pieces
as long as one handle (0.4 s)**: margin 0.5 s. The outer handle lies 0.1 to 0.5 s from the call
core, so every gap sample is at least as far from any loud frame as the farthest handle sample is
from its own call. The detector, threshold and minimum of 3 pieces are the editor's.

**Feasibility count with this rule (frozen; the harness must reproduce it):** 9 recordings, 40
located clips, 7 cats, **5 homes** (1, 1, 1, 3 and 3 recordings), situations 6 isolation, 2 food,
1 brushing. With the editor's rule: 2 recordings, 7 clips, 1 home. Of the 30 recordings, 149 clips
are located (as in T-8), none in two recordings.

## Features

- **Handles:** C01's `summary(x[:0.4 s], x[-0.4 s:])` on the dataset clip: per 25 ms frame, 13
  cepstral coefficients (20 mel bands, 100 to 3800 Hz), then mean and population SD over the
  frames of both handles: 26 values, the mean of coefficient 0 (level) included.
- **Gap:** the same `summary` on each gap piece, averaged over the recording's pieces: 26 values
  per recording.
- **Scaling:** every feature is centred and divided by its SD over the handle vectors of the clips
  that enter the test (40), and the same transform is applied to the gap vectors. A zero SD is
  replaced by 1.

## Statistic

- **Swap, for clips i and j from different recordings A and B:** correct if
  h_i·g_A + h_j·g_B > h_i·g_B + h_j·g_A, i.e. (h_i − h_j)·(g_A − g_B) > 0; a tie counts 0.5.
  Chance is 0.5. Clip pairs inside one recording are never scored.
- **Strata:** **primary**, A and B from different homes; **secondary**, same home, different
  recordings.
- **Averaging:** clip pairs within each recording pair; then, for each recording, its recording
  pairs in the stratum; then recordings within a home; then homes with equal weight.

## Null, interval and seed

- **Null:** the 9 gap vectors are shuffled among the 9 eligible recordings (all homes together),
  handles untouched, and the statistic is recomputed. 20,000 permutations from
  `numpy.random.default_rng(20261221)`. One-sided p = (1 + permutations scoring at least the
  observed value) / 20,001. Accuracy below 0.5 would not be evidence that handles carry background.
- **Interval:** delete-one-home jackknife of the primary accuracy (each home removed with all its
  pairs), standard error sqrt((H − 1)/H · Σ(θ₋ₕ − mean θ₋)²), 95% interval = estimate ± t(0.975, H − 1)
  × SE, clipped to [0, 1]; H = 5, so t = 2.776. Not computed for a stratum with fewer than 3 homes.

## Decision rule (primary, different homes)

- **Handles represent the recording background:** p ≤ 0.05 **and** the interval lies above 0.5.
  The C01, T-9 and PR #26 background arms are then meaningful between homes, for differences at
  least this large.
- **Handles mostly reflect the codec or noise floor:** p > 0.05 **and** the upper bound is below
  0.75. The record must then state that the C01, T-9 and PR #26 background controls are weak.
- **Inconclusive:** anything else.

## Also reported, cannot change the verdict

1. **Same home, different recording** (2 homes with 3 recordings each): estimate and p from the
   same permutations; no interval.
2. **Margin 0.25 s** (feasibility count: 11 recordings, 52 clips, 5 homes): the same statistic,
   scaling, null (same seed) and interval.
3. **Handle copy check:** for each located clip, the correlation of each 0.4 s handle with the
   recording at the position the location implies. Reported: the number of handles inside the
   recording and the number above r = 0.999. This shows whether the handles are cut from the same
   audio at all or were added later.
4. **Level, description only:** handle level minus gap level in dB, per clip
   10·log10(mean square of both handles) − 10·log10(mean square of the recording's gap pieces),
   each segment's mean removed, averaged by recording, home and then over homes, with the same
   jackknife interval.
5. Per numbered home: recordings, clips, gap pieces and both strata's accuracies. The null mean.
6. The eligibility counts of the editor's rule (1 s, 0.8 s).

## Competing explanations

| Explanation | Different homes | Same home | Handle copy check | Handle minus gap level |
| --- | --- | --- | --- | --- |
| Handles carry the recording's background (room, recorder gain, steady noise) | above 0.5 | above 0.5 if recordings differ | copies | near 0 dB |
| Handles sit at a codec or noise floor shared by all recordings | about 0.5 | about 0.5 | copies or not | handles well below gap |
| Handles carry the cat's own call tails or breathing, not the room | above 0.5 | above 0.5 | copies | handles above gap |
| Handles were padded or processed after cutting | about 0.5 or below | about 0.5 | not copies | any |

The third row cannot be fully excluded: gap pieces lie at least 0.5 s from loud frames, the handles
0.1 to 0.5 s from the call core. Recording, cat, session and home are confounded across homes, so a
positive result says the handles carry something specific to the recording or home, not which.

## Data already inspected before freezing

- `extras.zip` file names and counts: 30 recordings, 12 cats, 7 owner codes, 25 sessions,
  20 isolation, 6 brushing, 4 food. WAV headers: mono 16-bit 8 kHz, 3.8 to 30.0 s, median 11.5 s,
  383 s in total.
- With T-8's code: positions of the 149 located clips in the recordings (no features), none located
  twice.
- The loud-frame share (median 34% of frames) and the gap-piece eligibility counts for the eight
  margin and piece settings above, including recordings per home and the situation mix for the
  0.5 s and 0.25 s margins.
- Earlier published results on the same clips: C01, T-8, T-9, #24, #26 and the open plans #28 to #33.
- **No handle or gap feature, similarity or level has been computed.** The harness's `--audit`
  prints the counts without computing one.

## Stop rule and budget

- If the harness's counts differ from the feasibility count above, the difference is reported and
  the harness count is used. If fewer than 3 homes are eligible, nothing is scored and the run is
  reported as blocked.
- One scoring run, at most 2 processes, under 15 minutes. No retuning after scoring; anything
  decided after seeing results is labelled exploratory.

## What this decides for the translator

A translator needs a background control that actually measures background. **If supported**, the
handle arm can stay the control for comparisons between homes. **If the handles mostly reflect the
floor**, it cannot, and a background arm must come from call-free stretches of the recordings
themselves, which only uncut audio provides. **If inconclusive**, neither choice is justified by
this run. None of these outcomes says anything about what a meow means.

## Known limits

- 5 homes, 9 recordings, 40 clips, mostly isolation. The interval from 5 homes is wide.
- Only quiet stretches between calls qualify as gap background. A recording's noisier background
  (people, movement) is excluded from the reference.
- The located clips are the ones T-8 found; the other 290 clips have no uncut recording.
- A new test on spent recordings, not fresh data.

## Results

Scored once on 2026-12-22 from `8f43be8`. [Aggregate output](2026-12-22-c01-handles-vs-gap-background.json).
Everything above this heading is the frozen plan. Only the status line has changed, and the
handoffs section below has been filled in. The plan's role line still reads "checker pending" as
frozen; the check made after scoring is recorded under the handoffs.

**Verdict under the frozen rule: the handles represent the recording background.** Across homes,
a clip's handles picked quiet gaps from their own recording over another home's in almost every
swap.

| Measure | Units | Accuracy | 95% interval (home jackknife) | p (20,000 shuffles) |
| --- | --- | --- | --- | --- |
| **Different homes (primary)** | 5 homes, 9 recordings, 40 clips | **0.985** | 0.938 to 1.000 | 0.00005 |
| Same home, other recording | 2 homes, 3 recordings each | 0.863 | none (2 homes) | 0.0013 |
| Margin 0.25 s, different homes | 5 homes, 11 recordings, 52 clips | 0.984 | 0.926 to 1.000 | 0.00005 |
| Margin 0.25 s, same home | 3 homes | 0.861 | 0.445 to 1.000 | 0.00065 |

- p = 0.00005 is 1/20,001, the smallest value 20,000 shuffles can give. The shuffled accuracy
  averaged 0.499.
- All p-values here shuffle the gap vectors across all eligible recordings, including across
  homes. They test a global null. Treat the same-home accuracy as descriptive. A test that
  kept homes fixed at the 0.5 s margin would have only 36 assignments (3! × 3!), so 0.0013
  cannot be read as the p-value for discrimination conditional on home.
- Leaving out one home moves the primary accuracy between 0.977 and 1.000. Every home scored
  0.97 or higher against the other homes. Within a home, the two homes scored 0.725 and 1.000.
- **Eligibility matched the frozen count exactly:** 149 clips located in the 30 recordings;
  9 recordings, 40 clips, 7 cats, 5 homes (1, 1, 1, 3 and 3 recordings), 57 gap pieces, 6 isolation,
  2 food and 1 brushing recording. The editor's rule would have kept 2 recordings in 1 home.
  Median share of loud frames: 0.34.

**Checks reported whatever they show**

- *Handle copy check:* of 298 handles of located clips, 287 lie inside their recording and 163 of
  these are exact copies (r > 0.999) of the recording at the located position. Among the 40 scored
  clips: 79 of 80 inside, 46 copies. So 43% of the in-recording handles are not exact copies of
  the uncut audio (see the exploratory checks below: most are close, the lowest tenth is not).
- *Level, description only:* handles were 0.45 dB louder than the gap pieces (−0.02 to 0.92;
  0.60, 0.29 to 0.91, with the 0.25 s margin). The handles are closer to the call, so a small
  excess, if real, fits sound near the call. Either way, they do not sit at a floor far below the room.

### Exploratory, decided after scoring

`--exploratory` was added to the harness after scoring. Its numbers do not affect the verdict.

- **Without level (T-9's 25 handle features, the mean of coefficient 0 dropped):** different homes
  0.962 (0.860 to 1.000), p = 0.00005. Same home 0.863, p = 0.0014. Level alone does not carry the
  result.
- **Handles that are not exact copies** (124 of 287 inside a recording) still correlate with the
  recording at the located position: r at the 10th, 50th and 90th percentiles 0.786, 0.988 and 0.993.
  Most are the same audio with small sample-level differences, not padding, but the lowest tenth
  (r below about 0.79) differs more than slightly. The cause, for example re-encoding when the
  clips were saved, is unknown.
- A replay of the frozen command after these additions gave byte-identical output.

### Controls and remaining confounds

- **Codec or noise floor (rival 2): rejected for these homes.** A shared floor gives about 0.5;
  the interval's lower end is 0.938.
- **Padding (rival 4): not supported.** 57% of in-recording handles are exact copies, and about
  90% of the rest still correlate at r ≥ 0.786 (the exploratory 10th percentile) with the audio at
  their position. The median is 0.988; the lower tail is not a slight difference.
- **The cat's own sounds near calls (rival 3): not excluded.** Across homes, recording, cat, session,
  room and device setting all change together. The result shows that the handles carry something
  specific to the recording or home, not which of these it is. The within-home stratum (0.86, two
  homes) shows that something specific to the recording is present inside a home as well, but two
  homes give no interval.

## Conclusion

In 5 CatMeows homes, the 0.4 s handles carry the background of their own uncut recording: they
match that recording's quiet gaps over another home's 98.5% of the time (95% interval 93.8%
to 100%). This holds without the level coefficient. For the earlier work:

- **C01 (#1) and #26:** their background arm does carry recording and home background, so it is a
  meaningful control between homes. C01's handles predicting situation as well as the meows (0.394
  against 0.376) fits a classifier that can use recording background. This run does not show that
  the handles carry *situation*; [PR #32](https://github.com/lazarevtill/pets2human/pull/32) asks that.
- **T-9 (#9):** its handle arm matched cats across sessions at chance (0.505). Here, handles picked
  their own recording over another recording of the same home 86% of the time (2 homes, no
  interval). T-9's near-chance score is compatible with background that changes between recordings.
  We cannot rule out a weak control in T-9 because
  T-9's home and sessions were not tested directly.

**For the translator:** the handle arm can stay as the background control between homes.
Because it is this specific to each recording, any classifier fitted on whole clips can learn the
recording, and recordings must stay grouped in every split. Nothing here says what a meow means.

## Limits

- 5 homes, 9 recordings and 40 clips, mostly isolation. Only 2 homes give a within-home estimate.
- The margin and piece length were changed from the editor's rule before any feature was computed,
  because that rule left one home. The 0.25 s margin gives the same answer.
- The gap rule excludes located clips and loud frames. It does not verify that quiet calls,
  movement or other sounds are absent.
- 43% of in-recording handles are not exact copies, for an unknown reason: median r 0.988, but
  the lowest tenth falls below about 0.79 (exploratory).
- A new question on spent recordings (T-8 used them), not fresh data. No human has checked the code
  or listened to the audio. A second Claude agent replayed the scoring, but it was not blind.

**One next discriminating test.** On the same uncut recordings, ask whether a clip's handles pick
their own recording over another recording **of the same cat in the same situation**. If they do,
the handle background is specific to the recording rather than to the room or cat. A background
control must then come from the same recording, not merely the same home.

## Reproduce

Download `dataset.zip` and `extras.zip` from [Zenodo record 4008297](https://doi.org/10.5281/zenodo.4008297)
under its terms, check the MD5 values above and extract them outside the repository. From the
repository root:

```sh
pip install -r experiments/c01_requirements.txt   # C01's features need scikit-learn installed
python -m unittest tests.test_c01_handles_gap
python -m experiments.c01_handles_gap WAV_DIR SEQUENCE_DIR --audit
python -m experiments.c01_handles_gap WAV_DIR SEQUENCE_DIR > research/runs/2026-12-22-c01-handles-vs-gap-background.json
python -m experiments.c01_handles_gap WAV_DIR SEQUENCE_DIR --exploratory
```

`WAV_DIR` is the extracted `dataset` folder, `SEQUENCE_DIR` the `sequences` folder of `extras.zip`.
The run used Python 3.13.
Commands ran in isolated mode (`python -I -c 'import runpy, sys; sys.path.insert(0, "."); ...
runpy.run_module("experiments.c01_handles_gap", run_name="__main__")' WAV_DIR SEQUENCE_DIR`), so
nothing was imported from the data folders. Scoring took about 20 s in one process.
The first launch, from `969aa6e`, failed at the first feature because that environment lacked
scikit-learn, which C01's module needs before it loads NumPy. It printed nothing. `8f43be8` makes the
harness report the missing package. The plan's runtime line names the T-8 requirements, but the
C01 requirements are needed.

## Sources and permission

CatMeows 1.0.2 by Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana
Mattiello ([S03](../../SOURCES.md#s03-catmeows); [Zenodo](https://doi.org/10.5281/zenodo.4008297);
[paper](https://doi.org/10.1007/978-3-030-67835-7_20)). The Zenodo record's
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) is followed over the paper's CC BY
4.0. Used: the 439 admitted clips of `dataset.zip` and the 30 uncut recordings of `extras.zip`,
both with checked MD5 values. `extras.zip` was fetched again into a new folder outside the
repository. Actions: local reading, waveform matching, cepstral summaries and aggregate statistics,
for non-commercial research. Published: original code, counts, accuracies, levels, intervals and
p-values for numbered homes. Not published: audio, file names, cat or owner codes, features,
per-clip values or positions. No gap in the basis is known. The `other_vocalizations` folder of
`extras.zip` was not used.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); location from
  [PR #8](https://github.com/lazarevtill/pets2human/pull/8). Plan `4821f57`, harness `969aa6e`,
  dependency fix and scoring `8f43be8`; [PR #35](https://github.com/lazarevtill/pets2human/pull/35).
- Track owner / data steward / analyst / checker: @lazarevtill, owner. Claude Code (Opus 5.5) was
  data steward and analyst, one agent in both roles. Checker: a second Claude agent (Opus 5.5)
  checked head `579cf1e` on 2026-12-22, not blind (it read the PR): pass with minor issues.
- Output from each role and unresolved responsibility: steward: checksums, terms and eligibility
  counts, including the count that changed the editor's margin. Analyst: harness, synthetic tests,
  one scoring run and the exploratory checks. Checker: replay, recount and a recomputation of the
  decisive number (below). Its minor issues were wording only and were fixed in a cleanup commit:
  the discovery-review row and the README now carry the T-9 and rival 3 hedges, the near-copy
  wording uses the 0.786 threshold and describes the lower tail, and the checker line is filled
  in. No number, plan text or verdict changed. No human check.
- Independent replay or self-check; separate fresh-data replication if any: the analyst replayed
  the scoring command with byte-identical output. Synthetic tests cover the margins, the swap
  statistic (planted and unrelated backgrounds) and a full run on synthetic recordings. The checker,
  in a scratch worktree at `579cf1e`, confirmed the plan commit precedes the harness and that the
  plan text is unchanged above Results; checked the diff against the local clip, recording, cat and
  owner names (no match); checked the code against the plan; ran all 21 test modules and the link
  check; reran `--audit`, the scoring command (byte-identical JSON, about 51 s) and `--exploratory`
  (every exploratory number matched); and recomputed the primary and same-home accuracies with a
  brute-force loop written from the plan's definition (0.98476 and 0.8625). It did not run the code
  at `8f43be8`, listen to audio, or check whether T-9's home is one of the two within-home homes.
  This is a replay on the same data by a second agent of the same model, not blind; no
  fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: [log](../../LOG.md),
  [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed impact:
  qualifies how the C01 and T-9 background arms are read; no new finding about cats.
