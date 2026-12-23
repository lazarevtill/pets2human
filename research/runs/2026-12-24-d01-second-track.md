# Run: D01 · does the recorder's second track, probably the dog's own microphone, make the pant rule work better than the shotgun does?

**Short answer: no, not by enough.** The rule scored 0.044 higher on `M3` than on the shotgun (−0.011 to +0.099). The plan needed 0.10. On both tracks it stays close to chance. The
upper end misses the bar by only 0.001, so the verdict is a narrow one. Barks, growls and similar sounds stand out clearly on both tracks, so the recordings work.

- Status: **contradicted within scope, narrowly.** Plan `ae4b01b`, scored once at `d04f998`. Blind check pending
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data
  steward and analyst. A separate Claude agent that has not seen the score will rebuild the primary result from this plan
- Repository: branch from `781ac5b`, 2026-12-24. Python 3.13, NumPy, SciPy, SoundFile. No model is trained or loaded
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
  release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Local analysis with credit; only totals are published

## Question

[#81](2026-12-23-d01-collar-fresh-dogs.md) asked whether D01's energy rule finds a dog's pants better on the collar microphone than on the
shotgun microphone. It could not answer, because the file released as the collar recording (`M1`) is a mix of the shotgun (`M2`) and a second
track (`M3`) ([#111](https://github.com/lazarevtill/pets2human/pull/111)). `M3` on its own has never been scored.

**On the same dogs, moments and annotations, does the unchanged rule recover reviewed pant time better on `M3` than on `M2`?**

**Why it matters for the translator.** Every later step needs the dog's sounds to be found first. If a second, probably closer, microphone fixes the
simple rule, the next recordings should use one. If not, distance is not the problem and the method has to change.

**What `M3` is stays open.** The release calls it the ceiling cardioid. #111's independent check found strong but indirect signs that it is the clip-on
microphone on the dog: its recorder input, its fixed clipping level, bumps that the shotgun barely hears, and pants favoured over human voice. This run
tests the *track*. It does not test where the microphone was.

## Data already inspected

- #41, #81 and #104 scored the mix `M1` = `M2` + 1.4125 × `M3` against the session files. #81's difference was +0.025 (−0.019 to +0.073). Since the
  mix contains `M3`, this result is partly foreseeable.
- #111's checker compared the levels of `M3` and `M2` at labels of the *first* annotation pass in these 14 dogs. Around pants, `M3` was between 7 dB
  quieter and 8 dB louder than `M2`, and its distance to the background was larger in 11 of 14 dogs, typically by about 3 dB. I have read those numbers.
- The energy rule has been scored on the session files of all these dogs, which are cuts of `M2`. The shotgun arm is therefore not new.
- For this plan: loudness and left-right similarity of `M3` in three dogs, without labels, to set the quality rule. Then the script's `inspect`
  command on all 14, which reports sound quality and label counts and compares no label with any sound.
- **Not seen:** any pant score, detector output or local contrast on `M3` alone, by anyone.

## Method

1. **Dogs.** The 14 with both raw files, fetched by range request with a size and CRC-32 check.
2. **Alignment.** Each session file is a cut of the shotgun file. Its place is found to the sample. Both tracks come from one recorder, so the same samples are
   cut from `M3`. A session needs a correlation of at least 0.999 with its place in `M2`.
3. **Quality rule, sound only.** A session is used if `M3` holds any signal (above −100 dB full scale) in at least 90% of its 2 s pieces, and if the left and right
   channels of `M3` agree (median correlation of at least 0.99 in pieces above −65 dB). #111's check found one dog whose `M3` held the recorder's own two
   microphones at first, and later nothing. A dog stays with its usable sessions.
4. **Detector and score.** #81's, unchanged: the 20% of 20 ms frames with the most energy, joined into intervals; frame counts pooled over a dog's sessions;
   F1 against reviewed pants, corrected for chance with the same detector output rolled by half a session.
5. **Primary number.** The mean over dogs of `M3` score minus `M2` score, with a 95% interval from 10,000 resamples of whole recording dates (`default_rng(20261221)`).

| Outcome | Verdict |
| --- | --- |
| Lower end above 0 **and** mean at least 0.10 | **Supported**: this track makes the rule work better |
| Upper end below 0.10 (**the falsifier**) | **Contradicted**: this track does not rescue the rule |
| Anything else, or fewer than 6 dogs or 4 dates | **Inconclusive** |

**Forecast: contradicted**, with a mean between 0 and 0.08.

**Eligibility, counted before freezing.** 24 of 26 sessions are usable: **14 dogs, 9 recording dates, 896 reviewed pants** (6 dogs and 4 dates needed). Six dogs have at least 10
voiced sounds for the positive control. The quality rule separates the sessions widely: the channels agree at 0.999 or more in 25 sessions and at 0.02 in one, and `M3` holds
signal in at least 94% of 25 sessions and in 39% of one. All 26 match their place in `M2` at 1.0000.

## Secondary, frozen, uncorrected, cannot change the verdict

- **High band.** The same rule on energy at 2 to 8 kHz only. Bumps against a worn microphone are mostly low, so a gain could hide in the primary.
- **Local contrast**, #81's (d): the probability that a frame inside a pant is louder at 2 to 8 kHz than a frame in the second beside it. A mean difference of at
  least 0.05 with a lower end above 0 means that pants stand out more on `M3`. An upper end below 0.05 means no useful gain.
- **Positive control.** The same contrast for barks, growls, whines and similar voiced sounds, in dogs with at least 10. If their mean on `M3` is not above 0.60, the
  track, its placement or the labels are at fault, and the primary says nothing about pants.
- Without frames within 1 s of human sounds; and the reserved dogs of D01 only.

## Rival explanations

| Rival | What it predicts | Check |
| --- | --- | --- |
| Bumps and rubbing win the loudest 20% | `M3` loses in the primary, not at 2 to 8 kHz | High band |
| Labels were made on the session files, cuts of `M2` | Pants heard only on `M3` count as errors | Local contrast uses labelled pants only |
| `M3` is a ceiling microphone after all | No gain in either measure | Cannot be separated here from a worn microphone that does not help |

## Seed, budget, stop rule

One scoring pass, no fitting, no tuning. About 2 GB of downloads. Raw files stay outside Git and are deleted when the PR is settled. PR comments are read
before scoring.

## Handoffs and track record

- Track D01. Parents: [#81](https://github.com/lazarevtill/pets2human/pull/81), [#111](https://github.com/lazarevtill/pets2human/pull/111). Plan commit: the first commit of this branch
- Log, source and discovery rows: added with the results

---

## Results

Scored once at `d04f998`, exit 0, on 2026-12-23 at 23:39 CET. (The plan was frozen the same evening and carries the next day's date.) [Aggregate output](2026-12-24-d01-second-track.json).

### Primary

| 14 dogs, 9 dates, 24 sessions | `M3` | Shotgun `M2` | `M3` minus shotgun | Dogs higher on `M3` |
| --- | ---: | ---: | ---: | ---: |
| **Chance-corrected pant-time score** | 0.023 (−0.037 to +0.096) | −0.021 (−0.104 to +0.064) | **+0.044 (−0.011 to +0.0989)** | 11 of 14 |

- **Verdict by the frozen table: contradicted**, because the upper end is below 0.10. It is below by 0.0011. The forecast was right.
- **Zero means chance.** On neither track does the rule find pant time better than the same detections shifted by half a session.
- Leaving out any one date gives a mean of +0.022 to +0.062.

### Secondary, uncorrected

| | `M3` | Shotgun | Difference | What the table would say |
| --- | ---: | ---: | ---: | --- |
| 2 to 8 kHz only | 0.036 | 0.012 | +0.025 (+0.002 to +0.052) | contradicted |
| Without frames near human sounds | 0.028 | −0.018 | +0.046 (−0.012 to +0.104) | inconclusive |
| Reserved dogs only, 11 dogs, 6 dates | 0.039 | −0.027 | +0.066 (+0.027 to +0.129) | inconclusive |
| Local contrast of pants, AUC, 865 pants | 0.579 | 0.559 | +0.020 (−0.005 to +0.037) | no useful gain |
| **Positive control:** local contrast of voiced sounds, 5 dogs, 216 sounds | **0.838** | 0.804 | +0.034 (+0.003 to +0.054) | passed: above 0.60 needed |

- **Bumps are not the reason.** At 2 to 8 kHz the gain is smaller, not larger.
- **`M3` leans better in every row.** The gain is small, and in two rows its interval reaches past 0.10. So a small advantage of this track is likely, and a useful one for this rule is not shown.
- **Pants hardly stand out on either track.** A frame inside a labelled pant is louder than one beside it 58% of the time on `M3` and 56% on the shotgun. For voiced sounds it is 84% and 80%.

### What this adds

#81 could not separate the two microphones, because its "collar" file contained both. With the tracks apart, the answer is the same: changing the track does not rescue
the energy rule. The simplest reading is that a labelled pant is hardly louder than the second beside it, on either track. The next detector should use something other than loudness.

This holds for the track. If `M3` is the microphone on the dog, it also holds for that microphone. If it is a ceiling microphone, a dog-worn one stays untested.

### Limits

- The verdict turns on 0.0011 at one interval end, with 9 dates.
- One laboratory, young dogs, play. The shotgun arm had been scored before.
- Labels were made on the session files, mostly cuts of the shotgun, and their edges are approximate.
- Only 5 dogs have enough voiced sounds for the control.

**One next test:** a pant detector that uses the sound's shape in time or frequency, on `M3` and the shotgun side by side. That needs a model fit and so the owner's approval.

### Reproduce

From the repository root, with [#81's four inputs and environment](2026-12-23-d01-collar-fresh-dogs.md#reproduce) in `$work`:

```sh
"$work/env/bin/python" -m unittest tests.test_d01_second_track
"$work/env/bin/python" -m experiments.d01_second_track fetch "$work" "$work/raw"      # 2 GB, private
"$work/env/bin/python" -m experiments.d01_second_track inspect "$work" "$work/raw"
"$work/env/bin/python" -m experiments.d01_second_track score "$work" "$work/raw"
```

### Sources and permission

S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant*,
[Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), with the [data paper](https://doi.org/10.1038/s41597-026-09095-x), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
**Used:** files 03, 04 (SecondLayer), 05 and 07 (MD5), and from file 02 the raw `M2` and `M3` recordings of 14 dogs (size and CRC-32). **Changes:** cut to the sessions, reduced to frame energy and
totals. **Published:** code and totals only.
