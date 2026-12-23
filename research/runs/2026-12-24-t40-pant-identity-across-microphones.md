# Run: T-40 · does a dog's pant profile from one microphone fit its later pants on another?

**Short answer: yes, within one day in one room, with some loss.** With the profile built on one microphone and tested on the other, a dog's later pants matched its own profile rather than another dog's in 0.64 of comparisons (0.57 to 0.70; chance 0.5). Background sound
did not (0.44). On the same microphone it was 0.72, so about 0.08 was lost.

**Two reasons for caution, found by the independent check.** The lead over background rests on one recording date with three dogs: without it, five dogs remain and the lead is 0.05 (−0.03 to 0.15). And the caregiver's sounds matched about as well as the pants. Each dog has its own caregiver,
so that can be the person's voice; it shows that a match of this size does not need the dog.

- Status: **supported within scope.** Plan `3694023`, scored once at `1a9393b`. [Rebuilt blind: same verdict, but fragile](#independent-check-2026-12-24)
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

---

## Results

Scored once at `1a9393b`, exit 0. [Output](2026-12-24-t40-pant-identity-across-microphones.json). 8 dogs, 28 pairs of dogs, 5 dates.

| Pairwise accuracy, chance 0.5 | Pants | Background | Pants minus background |
| --- | ---: | ---: | ---: |
| **Profile and test on different tracks (primary)** | **0.639 (0.565 to 0.702)** | 0.437 (0.356 to 0.556) | **+0.202 (+0.074 to +0.314), p = 0.0001** |
| Same track, mean of both | 0.717 (0.667 to 0.768) | 0.521 (0.436 to 0.650) | +0.196 (+0.076 to +0.289) |
| Shotgun to shotgun, as in T-40 | 0.670 (0.614 to 0.737) | 0.546 (0.437 to 0.673) | +0.125 (+0.006 to +0.234) |
| Shotgun to second track | 0.665 (0.580 to 0.741) | 0.448 (0.333 to 0.603) | +0.216 (+0.028 to +0.385) |
| Second track to shotgun | 0.614 (0.532 to 0.689) | 0.427 (0.304 to 0.566) | +0.188 (+0.062 to +0.315) |
| Second track to second track | 0.763 (0.707 to 0.825) | 0.496 (0.380 to 0.646) | +0.267 (+0.126 to +0.378) |

- **Verdict by the frozen table: supported.** The forecast, "inconclusive", was wrong.
- **Read the pants, not the difference.** Background across the tracks came out below 0.5. Its interval includes 0.5, so this is probably chance, but it makes the difference look larger than the pants alone justify. The pants are
  0.139 above chance, with a lower end of 0.565; without the three-dog date they are 0.585 (0.490 to 0.663).
- **Loss from changing the microphone: 0.077 (0.028 to 0.146).** The loss comes from the second track, which matches itself well (0.763). On the shotgun, T-40's microphone, it is only 0.032 (−0.046 to 0.124), so this does not show that
  the recording path explains part of T-40's result.
- **The shotgun number comes near T-40's** (0.670 for these 8 dogs, 0.693 for T-40's ten), so harness and cohort behave as before.
- **Same-date pairs: 0.628 across the tracks.** There are only four, from few dates, so this is a weak sign against the recording day as the whole explanation.

### What this adds

T-40 could not rule out that the *recording path*, not the pant, was recognized. Two microphones at different places heard the same pants, and a profile from one still worked on the other. So one microphone's path is unlikely to be the whole story for these
dogs. What remains is what both microphones share: the dog's voice, but also the room, the day, the caregiver and the dog's way of moving. This result cannot be put down to the voice alone, and the check below makes that concrete: human sounds match about as well.

**For the translator:** a match between sessions of one day must not be read as recognizing the animal. It needs a control with other sounds of the same session, not only quiet background.

### Limits

- 8 dogs, one laboratory, one day per dog. This is not identity across days. The lead depends on one date.
- The code reads only the left channel of `M3`; T-40's rule averages the channels. The plan did not say so. The effect is at most 0.003.
- The background arm is thin: 602 pants share 314 background windows.
- Both tracks ran in one recorder at the same time. If `M3` hangs from the ceiling, the change of microphone is smaller than from a room microphone to one on the dog.
- Body size, age and sex can carry the match.
- The pant windows can hold the caregiver's sounds and movement noise.

### Independent check (2026-12-24)

A separate Claude agent (Opus 5.6) rebuilt the test from the plan before it opened the harness, the score or the PR. It works for the same owner, so this is a second build, not outside review. It knew T-40's published numbers.

| | Harness | Blind |
| --- | ---: | ---: |
| Pants, across microphones | 0.639 (0.565 to 0.702) | 0.638 (0.565 to 0.702) |
| Background, across | 0.437 (0.356 to 0.556) | 0.439 (0.358 to 0.554) |
| Difference | +0.202 (+0.074 to +0.314) | +0.200 (+0.074 to +0.312) |
| Loss from changing the microphone | 0.077 (0.028 to 0.146) | 0.078 (0.029 to 0.147) |

Same dogs, sessions, pairs and events. The small gap is the channel choice named under Limits; with the same choice its code agrees to five decimals. It also placed the second track in time by its own method and found the pants about 3 ms later there, with no sign of
one microphone leaking into the other.

Its further checks are exploratory:

- **One date carries the lead.** Without the date that holds three dogs (5 dogs, 10 pairs left), the difference is +0.049 (−0.034 to 0.148) and the pants 0.585 (0.490 to 0.663). This is the lowest of all 56 ways to leave out three dogs. No single dog matters (0.167 to 0.235).
- **More background shrinks the lead.** With all clean background windows, background is 0.505 and the difference +0.133 (0.026 to 0.255). Without the three-dog date as well, it is +0.012 (−0.027 to 0.067).
- **Other sounds match too.** Annotated human sounds away from the dog's calls: 0.654 against 0.639 for pants in 4 dogs, and 0.600 against 0.633 in 6 dogs. The intervals are wide. Each dog plays with its own caregiver, so this can be the person's voice and is
  not proof against the pants. It does show that a match of this size does not need the dog.
- **Not the reason:** loudness alone (0.510), human sounds overlapping pants (difference 0.208 without them), a leak between profile and test (none found).

**What stands:** by the frozen rule the test is supported, and that verdict is kept. Read as evidence, it is weak: it depends on one date, and other sounds of the same sessions match too.

**One next test.** The same comparison with each dog recorded on two days and at least four dogs per day, to separate the dog from the day. No open data set with that design is known here.

### Reproduce

From the repository root, with [#81's inputs and environment](2026-12-23-d01-collar-fresh-dogs.md#reproduce) in `$work`:

```sh
"$work/env/bin/python" -m unittest tests.test_s02_pant_identity_tracks
"$work/env/bin/python" -m experiments.d01_second_track fetch "$work" "$work/raw"      # 2 GB, private
"$work/env/bin/python" -m experiments.s02_pant_identity_tracks inspect "$work" "$work/raw"
"$work/env/bin/python" -m experiments.s02_pant_identity_tracks score "$work" "$work/raw"
```

### Sources and permission

S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant*,
[Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), with the [data paper](https://doi.org/10.1038/s41597-026-09095-x), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
**Used:** files 03, 04 (both annotation layers), 05 and 07 (MD5), and the raw `M2` and `M3` recordings of the dogs that have both (size and CRC-32). **Changes:** cut, resampled, reduced to cepstral values, distances and totals.
**Published:** code and totals only.
