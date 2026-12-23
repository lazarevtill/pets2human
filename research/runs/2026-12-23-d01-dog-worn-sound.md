# Run: is a dog's panting easier to find in the recording that the composite videos carry, and is that recording worn by the dog?

**Short answer: blocked at step 1. Too few dogs could be used to tell if this recording was made on the dog, so the pant question stays open.** Only 3 of the 8 dogs could be used, and 6 were needed. In those
3, human voices gained more from the room microphone to the video than the dog's voice did (W = −4.0 dB). That is not the direction the plan asked for, but three dogs
are too few to conclude anything about where the microphone was. As planned, the pant comparison was not run.

- Status: **blocked at step 1 (3 usable dogs, 6 needed). Under the frozen rule: not shown to be worn by the dog; step 2 not computed.** Plan `29ee297`, scored once at `c38522b`. An independent check rebuilt the same numbers
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory. Observable sounds only
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and did the sound-only
  search below. A second Claude agent will be analyst, a third the checker
- Repository: branch from `781ac5b`, 2026-12-23
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); caregivers consented to public sharing. Local analysis with credit; only totals are published

> **Update after #111's independent check, 2026-12-23.** The plan below calls `M1` a mix of the two *room* microphones. The [file audit](https://github.com/lazarevtill/pets2human/pull/111)
> found evidence of a mix in the 14 dogs with both comparison tracks. Three dogs lack one of those tracks.
> "Room mix" below refers to the released `M1` file. The physical source of `M3` remains uncertain.
> Cohort, scores and verdict do not change.

## Question

[PR #111](https://github.com/lazarevtill/pets2human/pull/111) found that the release's "collar microphone" files (`M1`) hold a mix of the two room microphones. So
[#41](2026-12-22-d01-collar-mic-pants.md) and [#81](2026-12-23-d01-collar-fresh-dogs.md) did not test a collar microphone. The release also has one composite video per dog,
with sound. For some dogs that sound is a different recording. The [data paper](https://doi.org/10.1038/s41597-026-09095-x) says a wireless microphone on the dog's collar was "the
main source of the recordings".

1. **Is this other recording made by a microphone on the dog?**
2. **If so, does D01's unchanged energy rule find reviewed pant time better in it than in the room microphone?**

**Why it matters.** If distance made the rule fail, a microphone on the dog is the cheapest fix. That is still untested.

## Data already inspected

- **Sound of all 17 composite videos, without labels.** Each was compared with the dog's `M1` file. This fixed the cohort (next section). Levels and correlations were seen.
  The videos were deleted without looking at a picture.
- #81's published numbers on `M1`, and the room microphone's scores for these dogs, which several runs have used.
- The metadata: the cohort has 8 dogs, 13 sessions and 5 recording dates.
- **Not seen:** any label joined to the video sound, for any dog.

## Which dogs (from sound only, already known)

The video sound is aligned to `M1` with #81's onset rule. Then both are cut into 2 s pieces, band-passed at 300 to 8000 Hz, and the shift of the best absolute correlation
within ±20 ms is found. **A dog qualifies if the alignment is accepted and fewer than half of its pieces share one shift** (±1 sample). A fixed shift means the video carries the room mix.

| Result | Dogs | Pieces at one shift |
| --- | ---: | --- |
| Own recording: **the cohort** | 8 | 2% to 3% |
| Room mix | 7 | 92% to 99% |
| Not aligned: left out | 2 | |

No other dog may enter. A dog of the cohort leaves if one of its sessions fails #81's alignment or 90% coverage rule against the video sound.

## Step 1: is it worn by the dog?

For each annotated sound, the level (mean power at 300 to 8000 Hz, in dB) is taken in both recordings, and the value is **video minus room**. Two kinds are compared: the dog's voiced
sounds (#81's list: Growl, Grunt, Bark/yelp, Whine, Moan, Cough/woof) and human vocal sounds (`noise`/`Human`). Sounds that overlap one of the other kind are left out. A dog needs at least 5 of each.

**W = mean over dogs of (video − room for the dog's sounds) − (video − room for human sounds)**, with #81's bootstrap over recording dates.

- A microphone on the dog is much nearer to the dog's mouth than to the caregiver's, so W should be large. A fixed microphone, such as one in a camera, should give about 0.
- **Rule: worn by the dog if W ≥ 3 dB and the lower end is above 0**, with at least 6 dogs and 4 dates.
- If not, stop. Report that the recording is not shown to be worn by the dog. Step 2 is then not computed.

## Step 2: primary

Everything is #81's, unchanged: 20 ms frames, detector, chance-corrected pant-time score, onset alignment of each session, 10,000 resamples of whole dates with
`default_rng(20261221)`. The video sound takes the place of the `M1` file.

**Primary statistic: the mean over dogs of (video score − room score).**

| Outcome | Verdict |
| --- | --- |
| Lower end above 0 **and** mean ≥ 0.10 | **Supported**: a microphone on the dog helps this rule |
| Upper end below 0.10 (**the falsifier**) | **Contradicted**: distance is not what made this rule fail |
| Anything else, fewer than 6 dogs or 4 dates, or more than 1 session accepted against another dog's video sound | **Inconclusive** |

**Precision.** With the spread between dogs seen in #81, eight dogs give about ±0.05. So a true gain between about 0.05 and 0.15 will probably come out as "inconclusive".

**Forecast.** Step 1 passes clearly. The mean difference is about +0.05 and the verdict "inconclusive".

## Secondary, which cannot change the verdict

1. **Local contrast**, #81's analysis (d) and its table: is a pant louder than the second beside it, and more so in the video sound (bar 0.05)?
2. The same contrast for the dog's voiced sounds. A microphone on the dog should raise it.
3. The primary without frames within 1 s of human sounds, and with one date left out.
4. The same primary on `M1` for the same 8 dogs, to show what #81's file gave them.
5. Half check of the alignment, as in #81.

## Rival explanations

| Rival | Check |
| --- | --- |
| The video sound comes from a camera, not the dog | Step 1 |
| It was cut or edited, so time slips | #81's coverage rule and half check |
| It is compressed (AAC), which removes quiet detail | Stated limit; the format is reported. It can only hide a gain |
| Annotators listened to the room recording | Pants that only the dog's microphone hears count as false. Stated limit; local contrast uses labelled pants only |
| Rubbing, steps and the tag are loud on the dog | Secondary 3 covers people nearby, not the dog's own noise. Stated limit |

## Seed, budget, stop rule, privacy

One scoring pass per step, on pushed code, no fitting. Step 1 is pushed before step 2 is run. About 3.4 GB of video is fetched by range requests, checked by CRC-32, reduced to sound with macOS `afconvert` and deleted at
once, unwatched. The sound is deleted after the check. No dog code, name, date or per-dog value is published in a way that names the dog.

## Amendment before scoring · 2026-12-23

Written with the harness, before any label was joined to this sound. It changes no rule. It fixes what the plan left unsaid:

- **Video sound** is the mean of the file's two channels, as in the search that fixed the cohort. In the cohort's files one channel holds the recording and the other is
  silent (below −100 dB), so the mean is that recording at half its size. A fixed factor cancels in W and changes no ranking.
- **Step 1** uses sounds that lie wholly in the stretch both recordings cover. A dog's value is the mean over its sounds, with its sessions pooled.
- **Wrong-dog control:** each session is also aligned to the video sound of the next dog of the cohort that was recorded on another date.

## Results · 2026-12-23

**Cohort.** The sound-only rule gave the plan's split again: 8 dogs with their own recording (2% to 3% of pieces at one shift), 7 with the room mix (92% to 99%), 2 not aligned.

### Step 1, scored once: not shown to be worn by the dog

| Measure | Result | Needed |
| --- | ---: | ---: |
| Dogs, dates | 3, 3 | 6, 4 |
| Voiced dog sounds, human sounds | 126, 104 | 5 of each per dog |
| Video minus room, dog's voiced sounds | +1.5 dB | |
| Video minus room, human sounds | +5.5 dB | |
| **W** | **−4.0 dB (−9.9 to −0.1)** | at least +3, lower end above 0 |

- **Why so few dogs.** Four had fewer than 5 of one kind of sound. One left because its video covers only 69% of a session.
- **All 3 dogs are below zero.** With 3 dogs on 3 dates, the interval says little.
- **The plan had a flaw.** At most 4 of the 8 dogs have 5 usable sounds of each kind, even without the coverage rule. So this step could not have passed, whatever the sound was. The label
  counts should have been checked first.
- **The forecast was wrong.** It said step 1 would pass clearly.

**Step 2 was not computed.** Its code ran on synthetic sound only. No pant label has been joined to this sound, so a later plan can still use it.

### Challenge, exploratory and after scoring

A private second script measured W by another route: its own parsing, alignment and band power, and every possible resample of the dates. It gave −4.3 dB for the same 3 dogs. It has no
coverage rule, so it also keeps the dog that left.

| Which sounds | Dogs, dates | W |
| --- | --- | ---: |
| All | 4, 3 | −4.6 dB (−8.2 to −1.5) |
| Without sounds close to clipping in the video | 4, 3 | −4.5 dB (−8.2 to −1.4) |
| At least 6 dB above the background in both recordings | 4, 3 | −4.1 dB (−8.4 to −0.1) |
| Human sounds against dog sounds equally loud in the room (±3 dB) | 4, 3 | −1.9 dB (−3.7 to −0.2) |

The independent check found that the last row included one dog with fewer than five voiced sounds.
The [superseded output](https://github.com/lazarevtill/pets2human/blob/0c021a374ed1eea944c0916f7a53bbf3a398dd517a179ae907f5926e471605fb/research/runs/2026-12-23-d01-dog-worn-sound.json)
gave −3.16 dB (−6.288 to −0.636) for five dogs on four dates. The aggregate JSON now follows the
corrected table above, at its published precision of one decimal place. This was a transcription
from the independent check. The maintainer used no recordings. Step 1 and the stop decision are unchanged.

**The dog's voice also stands out less in the video.** It is 26 dB above the background in the room and 19 dB in the video (5 dogs). Human sounds: 15 and 11 dB (7 dogs). A microphone on the
dog should do better than the room, unless its own rubbing noise fills the gaps.

### Rival explanations left

| Rival | What we know |
| --- | --- |
| **Automatic gain or compression turned down the loudest sounds**, and the microphone is on the dog after all | Strongest rival. Within each kind, the louder half gained about 3 dB less than the quieter half when split by room level. Split by video level there is no difference (0.1 to 0.2 dB), so this is weak evidence for it. The video's quiet background does not dip after loud moments either. Matching on room loudness left W negative, but does not remove this, because a sound can be much louder at the dog than in the room |
| The microphone was on or near the caregiver, or in a camera | Fits the sign. Not tested |
| The caregiver's mouth was close to the dog's collar in play | Would shrink W, not turn it negative |
| Chance | 3 to 5 dogs. Not excluded |

### Independent check, 2026-12-23

A separate Claude agent rebuilt step 1 from the plan with its own code before reading the result.

- **Same numbers:** W −4.0 dB (−9.9 to −0.1), 3 dogs, 3 dates, the same 8/7/2 split, decision "stop".
- **Alignment is not the cause.** W stays between −3.9 and −4.3 dB for shifts up to 100 ms. All 13 sessions match their own dog's video best, and none of 91 wrong pairs was accepted.
- **The eligibility flaw is real:** it holds on the raw label counts.
- **Step 2 did not run.** The private second script has a mode for it. The session logs show one run of that script, in its step 1 mode.
- **Not checked:** the download step, the deleted videos and very fast compression (under 0.2 s).

### Limits

- Nothing here says where the microphone was.
- One laboratory, young dogs, play. Three of the 8 dogs have fewer than 5 voiced sounds. The video sound is compressed (AAC). Its pictures were not watched.
- The exploratory numbers come from a script that is not in the repository.

**One next test.** The raw track `M3` on its own against the shotgun `M2`, with #81's unchanged rule, in the 14 dogs that have both. #111's check found signs that `M3` is the
microphone on the dog, and both tracks come from one recorder, so nothing has to be aligned.

**Arrival times in the video sound are parked.** A dog's own sound should reach a microphone on the dog earlier than a human voice does, and this should depend much less on loudness or
gain. The checker counted usable sounds, without measuring any delay at a label: 6 dogs have 5 pants and 5 human sounds, 4 dogs have 10 of each. Only about a third of loud moments give a
clear delay, so at most 4 dogs would be left. That is again too few.

### Reproduce

From the repository root on macOS, with [#81's four inputs and environment](2026-12-23-d01-collar-fresh-dogs.md#reproduce) in `$work` and an empty private folder outside Git for the sound:

```sh
"$work/env/bin/python" -m unittest tests.test_d01_dog_worn_sound
"$work/env/bin/python" -m experiments.d01_collar_fresh fetch "$work" "$work/m1"
"$work/env/bin/python" -m experiments.d01_dog_worn_sound fetch "$work" "$work/m1" "$work/video"     # 3.7 GB, deleted as it goes
"$work/env/bin/python" -m experiments.d01_dog_worn_sound eligible "$work" "$work/m1" "$work/video"
"$work/env/bin/python" -m experiments.d01_dog_worn_sound worn "$work" "$work/m1" "$work/video"
"$work/env/bin/python" -m experiments.d01_dog_worn_sound score "$work" "$work/m1" "$work/video"    # refuses: step 1 did not pass
```

[Aggregate output](2026-12-23-d01-dog-worn-sound.json). Python 3.13.13, NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1. The sound used here was taken from the videos with the same download
and conversion before this script existed. A fresh `fetch` of one video gave an identical sound file.

### Sources and permission

S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant*,
[Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), with the [data paper](https://doi.org/10.1038/s41597-026-09095-x), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The readme reports the caregivers' explicit consent to
"public sharing and reuse of identifiable audio and video recordings and associated annotations", which covers the composite videos and their sound.
**Used:** files 03, 04 (SecondLayer), 05 and 07, and from file 02 the 17 `M1` files and the sound of the 17 composite videos, checked by CRC-32. **Changes:** sound aligned, band-passed and
reduced to levels and the totals above. **Published:** code and totals only. The videos are deleted. The sound was kept privately for the independent check and is deleted.

## Handoffs and track record

- Track D01. Parents: [#41](https://github.com/lazarevtill/pets2human/pull/41), [#81](https://github.com/lazarevtill/pets2human/pull/81), [#111](https://github.com/lazarevtill/pets2human/pull/111)
- [PR #113](https://github.com/lazarevtill/pets2human/pull/113), plan `29ee297`, harness `c38522b`, step 1 result `5a288d0`
- One Claude agent (Opus 5.6) for @lazarevtill wrote the plan and searched the sound. A second was data steward and analyst: harness, scoring, self-check. A third was the independent checker
- Links: [log](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log), [discovery review](../../DISCOVERY_REVIEWS.md): no change
