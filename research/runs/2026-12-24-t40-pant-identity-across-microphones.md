# Run: T-40 · does a dog's pant profile from one microphone fit its later pants on another?

- Status: **plan frozen, nothing scored**
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory, each dog recorded on one day
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data steward and analyst. A
  separate Claude agent that has not seen the score will rebuild the primary result from this plan
- Repository: branch on top of [#117](https://github.com/lazarevtill/pets2human/pull/117), whose reader for the raw tracks it uses. Python 3.13, NumPy, SciPy, SoundFile.
  No model is trained or loaded. Means and standard deviations are the only things estimated
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Local analysis with credit; only totals are published

## Question

[T-40](2026-12-22-s02-pant-identity-sessions.md) found that a dog's pants in later play sessions of a day match its own first session better than another dog's (pairwise accuracy 0.693, chance 0.5), and better than
background sound does (by 0.110, 0.026 to 0.199). One rival was left untested: something that belongs to the dog's *recording* and colours only loud sound, such as its distance to the microphone or its place in the room.

The recorder ran two microphones at once: the shotgun (`M2`) and a second track (`M3`, possibly the clip-on microphone on the dog, see [#111](https://github.com/lazarevtill/pets2human/pull/111)). **If the profile is built on one track and tested
on the other, does it still find the right dog, and still better than background?**

| Explanation | Same track | Other track |
| --- | --- | --- |
| The dog's pant itself is recognizable | above 0.5 | above 0.5, and above background |
| The path from dog to that microphone colours the pants | above 0.5 | near 0.5 |
| Room or recording day | above 0.5, background too | background as high as pants |

**Why it matters for the translator.** A profile of one animal is only useful if it survives a change of microphone.

## Data already inspected

- T-40 and its [rebuild](2026-12-23-t40-pant-identity-reimpl.md) scored these dogs' pants on the session files, which are cuts of the shotgun for these dogs. The shotgun-to-shotgun number is therefore not new.
- #111 and #117 compared levels and energy on both tracks. Neither compared dogs.
- For this plan: the `inspect` command, which counts events and computes no sound feature.
- **Not seen:** any pant or background profile on `M3`, or across the tracks.

## Method

1. **Dogs.** #117's sound-only quality rule decides which sessions are usable on both tracks. Then T-40's rule: at least 5 kept pants in the dog's first usable session and at least 5 in its later ones.
   **Counted before freezing: 8 dogs, 28 pairs of dogs, 5 dates, 261 first-session and 341 later pants; the smallest group has 12.** Four pairs share a date.
2. **Windows.** T-40's, unchanged: the first 0.5 s of a reviewed pant of at least 0.2 s, and the nearest clean background window of the same session. Both tracks use the same moments, sample for sample.
3. **Features.** T-40's 25 cepstral values, unchanged. Level is left out.
4. **Scaling.** Each track is centred and scaled with the first-session events of all eligible dogs on that track, separately for pants and background. A constant difference between the microphones is removed this way.
5. **Profiles and distance.** T-40's. The profile is the mean of a dog's first-session events on one track. The test events are its later-session events on the **other** track. Both directions are averaged.
6. **Numbers.** T-40's pairwise accuracy, its interval from 10,000 resamples of dogs and its permutation of profiles, seed 20261221.

**Primary number:** Δ across = pant accuracy minus background accuracy, both with profile and test on different tracks.

| Outcome | Verdict |
| --- | --- |
| Interval of Δ above 0 **and** one-sided p ≤ 0.05 | **Supported**: the profile carries over to another microphone, beyond background |
| Upper end of Δ at or below 0 (**the falsifier**) | **Contradicted** |
| Anything else | **Inconclusive** |

**Forecast: inconclusive.** I expect pants across tracks near 0.62 and Δ near 0.07. With 8 dogs, an interval of about ±0.1 is likely, so a real but smaller effect would be missed.

## Secondary, frozen, uncorrected, cannot change the verdict

- Pants across tracks against 0.5, without background.
- **Loss from changing the microphone:** pant accuracy within a track (mean of both) minus across tracks, with its interval. If it is clearly above 0, part of T-40's score belongs to the recording path.
- Each of the four combinations of tracks. Shotgun to shotgun should come near T-40's number for these dogs. If it is not above 0.5, this harness or cohort is at fault and the primary says nothing.
- The four pairs that share a date.

## Limits known in advance

- Both microphones were in one room, at the same moments, on the same day. A profile that carries over can still be a mark of the day or of the caregiver. T-40's check on this was weak, and this run cannot improve it.
- Body size, age and sex are part of what makes a dog recognizable here.
- If `M3` is a ceiling microphone, the change of microphone is smaller than from a room microphone to one on the dog.
- 8 dogs from one laboratory.

## Seed, budget, stop rule

One scoring pass, no tuning. No new download. PR comments are read before scoring. Raw files stay outside Git and are deleted when the PR is settled.

## Handoffs and track record

- Track T-40. Parents: [#40](https://github.com/lazarevtill/pets2human/pull/40), [#90](https://github.com/lazarevtill/pets2human/pull/90), [#117](https://github.com/lazarevtill/pets2human/pull/117). Plan commit: the first commit after #117's
- Log, source and discovery rows: added with the results
