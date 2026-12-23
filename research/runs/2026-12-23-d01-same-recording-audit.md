# Run: D01 · do the collar and room files of S02 hold different recordings, and does #81 stand without those that do not?

> **The release does not establish an isolated collar channel.** For 14 of 17 dogs, both comparison tracks are
> available. The checker reports that `M1` typically matches `M2` + 1.4125 × `M3` to rounding precision.
> Two more dogs have only `M3` beside `M1`. The remaining dog has only `M2`. None of those three cases
> permits a direct two-track reconstruction. The collar interpretation of #41 and #81 remains withdrawn. Which microphone `M3` is remains open. The readme calls it the ceiling cardioid, but its input, its fixed clipping level and its bumps fit the
> clip-on microphone on the dog better. [Results](#results-2026-12-23) · [Independent check](#independent-check-2026-12-23).

- Status: **the independent check supports a mix where both inputs are available. #81's verdict holds without the three dogs with copied sessions, but it answers a different question than
  its title.** An earlier version of this record said that `M1` holds no collar microphone. The check showed that this went too far. Plan frozen in `7087665`
- Species and scope: dogs; S02 only; a file check and a recomputation of two merged runs. No new claim about animals
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data
  steward and analyst. A separate Claude agent checked it. The first hint came from the blind checker of
  [PR #104](https://github.com/lazarevtill/pets2human/pull/104)
- Repository: branch from `781ac5b`, 2026-12-23. Python 3.13, NumPy, SciPy, SoundFile
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
  release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Local analysis with credit; only totals are published

## Question

[#41](2026-12-22-d01-collar-mic-pants.md) and [#81](2026-12-23-d01-collar-fresh-dogs.md) compared a room microphone with a
clip-on microphone on the dog's collar, on the same moments. The release calls the collar files `M1` and says that the session files come
from a shotgun or a ceiling cardioid microphone. **Are the two files really two recordings in all 30 sessions? If not, does #81's
verdict, "contradicted", hold for the dogs where they are?**

**Why it matters.** Where both files hold one recording, the difference between microphones is zero by construction. Such dogs pull
#81's average toward zero, which is the direction of its verdict.

## Data already inspected

- **The file check has been run once**, with the rule below, and its result is known: three sessions of two dogs are the same sound
  in 96% or more of their pieces, a fourth session of a third dog in 59%, from about four minutes in to the end, and a fifth
  session of that third dog in 7%. No other session had one such piece. The rule was chosen before that scan and was not changed.
- Published numbers of #41 and #81, including #81's reserved-only and all-dog versions.
- #104's checker reported, for a different detector, that its result changes when two of these dogs are left out.
- **Not seen:** #81's score for any single dog, and any recomputed #81 number. One published clue exists: #81 names one explored dog
  with a difference of −0.169.

## Rules

1. **Same recording.** Align each session to the collar file with #81's onset method. Average the session's channels, take the first
   collar channel, and high-pass both at 300 Hz. Cut the overlap into 2 s pieces. A piece is *the same recording* if the largest
   absolute correlation within ±10 ms is above 0.99. Two microphones some metres apart cannot agree that closely above 300 Hz: gain
   may differ, but echoes and distance would not match.
2. **Affected session:** at least half of its pieces are the same recording. **A dog is left out if any of its sessions is
   affected.** This gives three dogs.
3. **Recomputation.** #81's own scorer, unchanged, on the remaining dogs of each cohort. Same dates, same bootstrap (10,000 draws,
   `default_rng(20261221)`), same tables.

| #81's table on the remaining fresh dogs | Reading |
| --- | --- |
| Upper bound still below 0.10 | #81's verdict **holds** without the affected dogs |
| Upper bound at or above 0.10, or lower bound above 0 with mean ≥ 0.10 | #81's verdict **does not hold**; the corrected reading is what the table gives |
| Fewer than 6 dogs or 4 dates | not answerable |

   Also recomputed, as descriptions: the local contrast (d), the reserved-only and all-dog versions, and the primary with only the two
   fully identical dogs left out.
4. **#41.** Count how many of its three scored dogs are affected. Its verdict was already "inconclusive".
5. **Which file is wrong?** For the three dogs, fetch the raw file of the microphone that the session name states, and run rule 1 between
   it and the session, and between it and the collar file.
   - Session matches the raw room file and the collar file matches both: the release's collar file holds the room recording.
   - Session matches the collar file but not the raw room file: the session was cut from the collar recording, and "room" results for that dog
     are collar results. Other S02 runs would then need a note.
   - Anything else is reported as found.

**Forecast.** #81's average difference grows by a few thousandths and its interval widens. The reserved-only version already reached 0.112. I expect
"does not hold" to be about as likely as "holds".

## Limits known in advance

- Leaving dogs out after the fact makes the recomputed number exploratory. The rule uses only the sound files, no labels and no scores.
- A collar file can be a different recording and still be a poor collar recording. This check cannot see that.
- Rule 2 keeps a dog with a session that is 7% identical only if none of its sessions reaches half. Here that dog is out anyway.

## Seed, budget, stop rule

One recomputation, no fitting. About 160 MB of downloads. Collar and raw files stay outside Git and are deleted after the check.

## Handoffs and track record

- Track D01, parents [#41](https://github.com/lazarevtill/pets2human/pull/41) and [#81](https://github.com/lazarevtill/pets2human/pull/81). Plan
  commit: the first commit of this branch
- Log, source and discovery rows: added with the results

---

## Results (2026-12-23)

Code: [`experiments/d01_same_recording.py`](../../experiments/d01_same_recording.py). Numbers: [aggregate JSON](2026-12-23-d01-same-recording-audit.json).

### The planned questions

**Which sessions are the same recording?** The script repeats the scan known when the plan was written. Of 30 sessions, four are affected (0.969, 0.963, 0.959 and 0.593 of their
pieces), from three dogs. A fifth session, of the third dog, has 0.067. The other 25 have none.

**Which file is wrong?** In all six sessions of those three dogs the session file matches the raw file of the microphone in its name (0.985 to 1.000 of pieces).
So the session files are true cuts of the raw files, and `M1` holds the same recording. Both of its channels do. For the two dogs whose session names carry a G, that
recording is `M3`, whose own label is in doubt (see below).

**Does #81 stand without the three dogs?** Its scorer was replayed unchanged and gave the published numbers. Then the same table was read without them:

| Dogs | Published | Without the three dogs | #81's table then says |
| --- | --- | --- | --- |
| Fresh, #81's primary | +0.025 (−0.019 to +0.073), 14 dogs | **+0.013 (−0.036 to +0.049)**, 12 dogs, 7 dates, 22 sessions | **Contradicted: the verdict holds** |
| Fresh, without only the two fully identical dogs | | +0.027 (−0.021 to +0.078), 13 dogs | Contradicted |
| Reserved dogs only | +0.046 (+0.011 to +0.112), 10 dogs | +0.030 (+0.009 to +0.073), 9 dogs | Contradicted; published: inconclusive |
| All dogs | +0.023 (−0.013 to +0.060), 17 dogs | +0.014 (−0.027 to +0.046), 14 dogs | Contradicted |
| Local contrast, fresh dogs | +0.013 (+0.005 to +0.021) | +0.016 (+0.007 to +0.024) | No useful gain |

Two of the three dogs are among #81's 14 fresh dogs, and one is among the three that #41 scored. The forecast was wrong: the difference got smaller, not larger.
Leaving dogs out after the fact is exploratory. **The next section makes this table less important.**

### Not planned: what the `M1` files are

**Why this was looked at.** The maintainer asked for evidence that separates copies from clipping, silence and two microphones hearing one loud sound. That comparison showed
something odd. In the sessions *without* copies, the two files also line up at one shift, the same −24 samples as the copies, in 89% of 2,944 pieces. Sound
from a moving dog reaches two microphones with a changing delay. A constant one means the signals were added electrically or in software.

| Pieces of 2 s | Number | Correlation, median | Shift in samples, lowest to highest | Level, 5% to 95% | Clipped |
| --- | ---: | ---: | --- | --- | ---: |
| Same recording, affected sessions | 641 | 0.9995 | −24 to −24 | −72 to −45 dB | 0 |
| Same recording, other sessions | 6 | 0.9967 | −24 to −24 | −70 to −29 dB | 0 |
| Not the same, other sessions | 2,944 | 0.615 (highest 0.990) | −474 to 465, median −24 | −73 to −41 dB | 45 |

The six all come from the session with 0.067. So the copies are neither silence nor clipping.

**The test.** For each dog, `M1` was compared with the available raw tracks (`M2`, `M3` or both), sample by sample, above 300 Hz. In each 2 s piece the best
gains were fitted, and the level of what they leave was measured. This rule was written after seeing the shifts above, and the cut at −85 dB after seeing one dog.

| | 16 dogs | One dog |
| --- | --- | --- |
| Files released besides `M1` | both (14 dogs), cardioid only (2 dogs) | shotgun only |
| Gains | shotgun 1.00, cardioid 1.41 | shotgun 1.00 |
| Left over, median piece | **−92.7 to −93.5 dB**, the level of 16-bit rounding | −52 dB, as loud as the shotgun |
| Left over with gains from the first half, tried on the second | −92.6 to −93.5 dB | −54 dB |
| Pieces with anything above −85 dB | 62 of 5,304 | 191 of 191 |

- **Of the 62 pieces,** 45 clip and 13 are the first piece of a file. Four were unexplained at first. The independent check traced such stretches to overloads, see below.
- **In the one dog,** the available shotgun track leaves a substantial residual in `M1`. Its `M3` file is missing. The residual has the same channel balance and ceiling as `M3` in the other dogs, but its source is uncertain.
- **The copies** are consistent with stretches in which a single track dominates.

**What this is, most likely.** The [recorder's manual](https://zoomcorp.com/manuals/h4essential-en) says that at 48 kHz it saves each track and also "a stereo mix of all tracks". `M1` is a
stereo 48 kHz file. The release's readme calls `M1` the "Clip-on wireless microphone", and the [paper](https://doi.org/10.1038/s41597-026-09095-x) says
that microphone was on the dog's collar. The mix was probably released under that name by mistake. The file headers agree, see the next section. Only the authors can confirm it. Whether to contact them is the
maintainer's decision.

### What changes in this project

| Run | Uses `M1`? | Consequence |
| --- | --- | --- |
| [#41](2026-12-22-d01-collar-mic-pants.md), [#81](2026-12-23-d01-collar-fresh-dogs.md) | yes | Correct as arithmetic. They compare session files with the released `M1` files. Neither run isolates the contribution of `M3` or establishes microphone placement. Both records now open with a correction |
| [#104](https://github.com/lazarevtill/pets2human/pull/104) (draft) | yes | Same consequence for a learned detector |
| [#13](https://github.com/lazarevtill/pets2human/pull/13), [#21](https://github.com/lazarevtill/pets2human/pull/21), [#25](https://github.com/lazarevtill/pets2human/pull/25), [#3](2026-12-21-d01-pant-boundaries.md), [#39](2026-12-22-s02-sound-type-vs-background.md), [#40](2026-12-22-s02-pant-identity-sessions.md), [#42](2026-12-22-d01-relabel-intermediate.md), [#43](2026-12-22-s02-event-split-inflation.md), [#44](2026-12-22-d01-learned-frame-detector.md), [#45](https://github.com/lazarevtill/pets2human/pull/45), [#61](https://github.com/lazarevtill/pets2human/pull/61), [#90](https://github.com/lazarevtill/pets2human/pull/90), [#105](https://github.com/lazarevtill/pets2human/pull/105) | no, session files only | Not affected by the `M1` fault. Not a full check of where their sound came from: for two dogs (three sessions) the session files are cuts of `M3`, so their microphone label is in doubt too |

In #81 the energy rule scored 0.025 higher on the released `M1` files than on the session files
(interval −0.019 to +0.073). Those 14 fresh dogs were selected by prior testing history. They need
not be the same 14 dogs with both raw inputs. Labelled pants hardly stand out from the adjacent
second in either file.

## Independent check (2026-12-23)

**Scope of the check.** The table below records the checker's report. The inventory above gives
14 pairs, two additional `M3` files and one additional `M2` file (31 files in all). The report groups the
14 paired and two single-input fits together. The latter can test agreement with the available track only.
The low residuals describe typical pieces. The overload exceptions preclude a claim of equality everywhere.
The reported gain of 1.4125 is approximately +3 dB. Physical microphone placement remains unresolved.

A separate Claude agent fetched all 31 raw `M2` and `M3` files itself, matched their size and CRC-32 to the archive, and wrote its own code. It deleted the sound afterwards.

| Question | Its answer |
| --- | --- |
| Is `M1` a fixed mix? | The checker reported a typical remainder of −92.0 to −92.6 dB for 16 dogs using fixed gains in both channels over the full band. The two-input formula can be checked only in the 14 dogs with both tracks |
| Could something be hidden in it? | The remainder does not change with loudness and shows nothing in any band |
| Could `M2` or `M3` be made from `M1`? | No. In two dogs `M1` clips where the other two do not |
| What are the stretches that do not fit? | In nine dogs every one lies next to an overload; the longest other stretch is 0.3 s. In the one dog looked at closely, the 16-bit export had turned the gain down around overloads |
| Are the session files cuts of the raw files? | Yes, all 30: 29 within 3 rounding steps, one at exactly twice the level |
| The three dogs with copies | Same four sessions, by a stricter rule: 1.00, 1.00, 1.00 and 0.61 of the seconds; the fifth session 0.07 |
| #81 without the three dogs, rebuilt from its plan | +0.013 (−0.037 to +0.049), 12 dogs; and its published 14-dog result again |

**The headers say what `M1` is.** In 16 dogs the recorder's own tag puts `M1` on track 5, `M2` on track 3 and `M3` on track 1. The first agent read the
tags of the files it still had (16 `M1`, 3 `M2`, 5 `M3`) and found the same. This fits the [manual](https://zoomcorp.com/manuals/h4essential-en), which names a built-in microphone
channel, inputs 1 and 2, and a stereo mix.

### Is `M3` the clip-on microphone?

The readme says no: `M3` is the cardioid, which the paper hangs from the ceiling. The files point the other way.

1. **Input.** `M3` is tagged with the recorder's built-in microphone channel. An external source gets there only through the 3.5 mm jack, which suits the clip-on's receiver.
   It holds one mono source on two channels with nearly the same balance (0.99) in every dog. The shotgun is a mono file on input 1. A cardioid on input 2 should be a mono file too.
2. **Ceiling.** Its peaks stop near −11 dB on different days, while the shotgun goes far above that. Something before the recorder clips.
3. **Bumps.** 0.5 to 20 a minute that the shotgun barely hears. In one dog this track held the recorder's built-in microphones for the first minutes, and there were none in six minutes.
4. **Dog over voice.** Against the shotgun, `M3` favours pants over human voice in 10 of 12 dogs, typically by about 5 dB.

This is strong but indirect evidence. Only the authors can settle it. Whether to ask them is the maintainer's decision.

## Limits

- The third and fourth points above, and the overload explanation, were found by the checker only. Nobody has repeated them.
- The mix was found after the plan, and what `M3` is was looked at only in the check. Point 4 used labels of the first annotation pass. No detector was run on `M3`.
- The local contrast and the row without only the two fully identical dogs were not rebuilt.

## Deviations from the plan

- About 1.4 GB was downloaded instead of 160 MB, because the raw room files of all dogs were needed.
- `evidence` and `mix` were added after the plan, for the reasons given above.

## One next discriminating test

Score #81's unchanged energy rule once on `M3` against `M2`, in the 14 dogs that have both files. That comparison needs no mix and no new alignment, because both come from one
recorder. Its plan must first fix a test of whether `M3` was worn by the dog, and say that levels and some arrival times at labelled sounds were seen in this check.

The first version of this record proposed the sound of the composite videos instead. [#113](https://github.com/lazarevtill/pets2human/pull/113) tried it and is blocked, with 3 usable dogs.

## Reproduction

```sh
python -m unittest tests.test_d01_same_recording
python -m experiments.d01_collar_fresh fetch INPUTS M1DIR
for step in scan evidence mix raw rescore; do python -m experiments.d01_same_recording $step INPUTS M1DIR PRIVATE OUT.json; done
```

INPUTS holds S02's files 03, 04, 05 and 07 under those names. Python 3.13.13, NumPy, SciPy and SoundFile as in #81.

## Roles in this run

- Plan, data and analysis: Claude Code (Opus 5.6). The first hint came from the blind checker of #104, a separate Claude agent.
- Independent check: a separate Claude agent, not the one that found the first hint. It was given the claims to test, so it was not blind to them.
- Maintainer: @lazarevtill
