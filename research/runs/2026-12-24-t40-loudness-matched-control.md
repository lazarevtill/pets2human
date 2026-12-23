# Run: T-40 · does a dog's pant identify it better than other sound of the same loudness from the same session?

- Status: **plan frozen, not scored**
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory, each dog recorded on one day
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data steward and analyst. A separate Claude agent that has not seen the score will rebuild the result from this plan
- Repository: branch from `781ac5b`, 2026-12-24. Python 3.13, NumPy, SciPy, SoundFile. No model is trained or loaded; only means and standard deviations are estimated, as in T-40
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): files 03, 04 (both annotation layers) and 05, the same files and use as
  [T-40](2026-12-22-s02-pant-identity-sessions.md). Only code and totals are published

## Question

[T-40](2026-12-22-s02-pant-identity-sessions.md) is one of the project's listed discoveries: a dog's play pants match its own earlier session (0.69) better than background sound from the same sessions does (0.58), a lead of 0.11 (0.03 to 0.20). Its record names one rival as
"not tested": something specific to a dog's sessions that shows only in *loud* sound, such as distance to the microphone, a collar, movement or toys. T-40's background was taken at least 0.5 s away from every annotation, and is mostly quieter.

**Does the lead hold against unannotated sound of the same loudness and length from the same sessions?** If other sound of equal loudness tells the dogs apart as well, the match is about the session, not about the pant.

**Why it matters for the translator.** A profile that follows the session instead of the animal would fail with the next recording.

## Data already inspected

- T-40's and #90's published results. #90's checker tried the 0.5 s just before a pant in 6 dogs: 0.631 against 0.730 for pants, undecided.
- [#118](https://github.com/lazarevtill/pets2human/pull/118): in 8 of these dogs, across two microphones, the lead over T-40's background falls from +0.20 to +0.05 without the one date that holds three dogs. So the secondary check by date is partly foreseeable here.
- For this plan: annotations, loudness values and counts. With the rule below 699 of 800 pants get a match (median difference 0.01 dB), from 632 different windows. 9 of 10 dogs keep enough pants: 36 pairs, 6 dates, 254 first-session and 445 later pants, 4 pairs on the same date.
  The tenth dog's first session has almost no unannotated sound.
- **Not seen:** any comparison between dogs that uses a matched window.

## Method

1. **Pants** as in T-40: reviewed pants of at least 0.2 s, first 0.5 s, session 1 for the profile and later sessions for the test.
2. **Matched window.** In the same session, all half-seconds on a 50 ms grid with no annotation of either layer within 0.2 s. Each is cut to the pant's length. The one closest in level (RMS in dB) is taken; the earlier one on a tie. A pant without a match within 3 dB is left out of both arms.
   Dogs need 5 pants in session 1 and 5 later.
3. **Everything else is T-40's code, unchanged:** 25 cepstral features without level, scaling and profiles from session 1, pairwise accuracy over pairs of dogs, 10,000 draws of dogs, 10,000 shuffles of profiles.
4. **Primary number.** Pants minus matched sound, pairwise accuracy.

| Outcome | Verdict |
| --- | --- |
| Lower end of the interval above 0 and p ≤ 0.05 | **Supported**: pants identify a dog better than equally loud other sound |
| Otherwise, upper end below 0.110, T-40's own lead (**the falsifier**) | **Contradicted**: a lead as large as T-40's is excluded under the stricter control |
| Anything else | **Inconclusive**: T-40's lead is not confirmed under the stricter control |

**Forecast: inconclusive (50%), supported (35%), contradicted (15%).** With 9 dogs the interval will be about ±0.09.

## Secondary, frozen, cannot change the verdict

- T-40's own background on the same 699 pants, so the two controls can be compared directly.
- **Without each recording date in turn**, for both controls: does one date carry the lead?
- Matched windows at least 0.5 s from any annotation instead of 0.2 s.
- Only pants without annotated human sound.
- The 4 pairs of dogs recorded on the same date.

## Rivals

| Rival | Check |
| --- | --- |
| Unannotated sound still holds faint pants of the same dog | 0.5 s distance as a second setting. If it does, the control is too strict and the lead looks smaller than it is |
| Matched sound is just background again | Loudness and length are equal by design; reported next to T-40's background |
| Human sound in the pants | Pants without it |
| One date | Left out in turn |

## Limits known in advance

9 dogs, one laboratory, one day per dog. What the unannotated sound is (steps, toys, breath, cloth) is not known; nobody listened to it. A lead over it would still not show that the dog's *voice* is recognized, nor that it lasts to another day.

## Seed, budget, stop rule

T-40's seed, 20261221. One scoring pass. Comments on the PR are read before scoring; a hold stops it.

## Handoffs and track record

- Track T-40. Parents: [#40](https://github.com/lazarevtill/pets2human/pull/40), [#90](https://github.com/lazarevtill/pets2human/pull/90), [#118](https://github.com/lazarevtill/pets2human/pull/118). Plan commit: the first commit of this branch
- Log, source and discovery rows: added with the results
