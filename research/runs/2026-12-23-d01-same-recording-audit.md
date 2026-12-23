# Run: D01 · do the collar and room files of S02 hold different recordings, and does #81 stand without those that do not?

> **Result: the files that S02 releases as the dog's collar microphone hold no collar microphone in 16 of 17 dogs.** They are a fixed mix of the two room
> microphones: 1.00 × shotgun + 1.41 × cardioid, exact down to 16-bit rounding. So #41 and #81 compared a room microphone with a mix of room microphones, and whether
> a microphone on the dog helps is **not tested**. Session files are not affected. [Results](#results-2026-12-23).

- Status: **the planned check is done and #81's verdict holds without the three dogs, but a wider fault found on the way makes that verdict answer a different
  question.** Provisional until the independent check. Plan frozen in `7087665`
- Species and scope: dogs; S02 only; a file check and a recomputation of two merged runs. No new claim about animals
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data
  steward and analyst. A separate Claude agent will check. The first hint came from the blind checker of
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

**Which file is wrong?** In all six sessions of those three dogs the session file matches the raw file of the room microphone in its name (0.985 to 1.000 of pieces).
So the session files are right, and the file named `M1` holds the room recording. Both of its channels do.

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

**The test.** For all 17 dogs, `M1` was compared with the raw shotgun file (`M2`) and the raw cardioid file (`M3`), sample by sample, above 300 Hz. In each 2 s piece the best
gains were fitted, and the level of what they leave was measured. This rule was written after seeing the shifts above, and the cut at −85 dB after seeing one dog.

| | 16 dogs | One dog |
| --- | --- | --- |
| Files released besides `M1` | both (14 dogs), cardioid only (2 dogs) | shotgun only |
| Gains | shotgun 1.00, cardioid 1.41 | shotgun 1.00 |
| Left over, median piece | **−92.7 to −93.5 dB**, the level of 16-bit rounding | −52 dB, as loud as the shotgun |
| Left over with gains from the first half, tried on the second | −92.6 to −93.5 dB | −54 dB |
| Pieces with anything above −85 dB | 62 of 5,304 | 191 of 191 |

- **Of the 62 pieces,** 45 clip and 13 are the first piece of a file. Four are unexplained.
- **In the one dog,** `M1` is the shotgun plus a second microphone. Its cardioid file is not in the release, so that second microphone may be the cardioid or the collar. This audit cannot tell.
- **The copies** are the stretches in which only one room microphone was in the mix.

**What this is, most likely.** The [recorder's manual](https://zoomcorp.com/manuals/h4essential-en) says that at 48 kHz it saves each track and also "a stereo mix of all tracks". `M1` is a
stereo 48 kHz file. The release's readme calls `M1` the "Clip-on wireless microphone", and the [paper](https://doi.org/10.1038/s41597-026-09095-x) says
that microphone was on the dog's collar. The mix was probably released under that name by mistake. Only the authors can confirm it. Whether to contact them is the
maintainer's decision.

### What changes in this project

| Run | Uses `M1`? | Consequence |
| --- | --- | --- |
| [#41](2026-12-22-d01-collar-mic-pants.md), [#81](2026-12-23-d01-collar-fresh-dogs.md) | yes | Correct as arithmetic. They compare one room microphone with a mix of room microphones and say nothing about a collar microphone. Both records now open with a correction |
| [#104](https://github.com/lazarevtill/pets2human/pull/104) (draft) | yes | Same consequence for a learned detector |
| [#13](https://github.com/lazarevtill/pets2human/pull/13), [#21](https://github.com/lazarevtill/pets2human/pull/21), [#25](https://github.com/lazarevtill/pets2human/pull/25), [#3](2026-12-21-d01-pant-boundaries.md), [#39](2026-12-22-s02-sound-type-vs-background.md), [#40](2026-12-22-s02-pant-identity-sessions.md), [#42](2026-12-22-d01-relabel-intermediate.md), [#43](2026-12-22-s02-event-split-inflation.md), [#44](2026-12-22-d01-learned-frame-detector.md), [#45](https://github.com/lazarevtill/pets2human/pull/45), [#61](https://github.com/lazarevtill/pets2human/pull/61), [#90](https://github.com/lazarevtill/pets2human/pull/90), [#105](https://github.com/lazarevtill/pets2human/pull/105) | no, session files only | Not affected by this fault. Nothing here tests anything else about them |

What #81 still shows: adding the second room microphone did not make D01's energy rule clearly better, and labelled pants hardly stand out from the
second beside them in either file.

## Limits

- The raw room files were compared with the session files only for three dogs. In the other dogs the session signal sits inside `M1` at one constant shift, which
  fits, but the files themselves were not compared.
- The mix was measured above 300 Hz and in the first channel of `M1`.
- "No collar microphone" means no other sound above the rounding noise. A collar signal more than about 30 dB below the room sound would be missed, but would also be useless.
- The new part was not planned. It uses only sound, no labels and no scores.

## Deviations from the plan

- About 1.4 GB was downloaded instead of 160 MB, because the raw room files of all dogs were needed.
- `evidence` and `mix` were added after the plan, for the reasons given above.

## One next discriminating test

The release's composite videos have a sound track. In at least eight dogs it is not the mix: its delay to the room microphones keeps changing, as a microphone on a moving dog
would show. A new plan should first fix a sound-only rule for which videos qualify. Then it should score #81's unchanged rule once on that sound against the room microphone. A useful collar must
also make voiced sounds stand out more than the room does. If it does not, it is not a microphone on the dog, or it does not help.

## Reproduction

```sh
python -m unittest tests.test_d01_same_recording
python -m experiments.d01_collar_fresh fetch INPUTS M1DIR
for step in scan evidence mix raw rescore; do python -m experiments.d01_same_recording $step INPUTS M1DIR PRIVATE OUT.json; done
```

INPUTS holds S02's files 03, 04, 05 and 07 under those names. Python 3.13.13, NumPy, SciPy and SoundFile as in #81.

## Roles in this run

- Plan, data and analysis: Claude Code (Opus 5.6). The first hint came from the blind checker of #104, a separate Claude agent.
- Independent check: pending.
- Maintainer: @lazarevtill
