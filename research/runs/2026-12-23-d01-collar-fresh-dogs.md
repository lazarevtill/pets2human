# Run: is a dog's panting easier to find from its collar microphone, on the 14 dogs not scored before?

- Status: **proposed** (plan only; nothing downloaded or scored yet)
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.6) is track
  owner, data steward and analyst; a separate Claude agent is the blind checker (see the plan)
- Repository base `9c9343b`, date 2026-12-23
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
  release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the readme reports caregiver
  consent for public sharing and reuse. Local, non-commercial analysis with credit; only aggregates published

## Plan

**Question.** [PR #41](2026-12-22-d01-collar-mic-pants.md) asked whether the collar microphone recovers reviewed
pant time better than the room microphone, with D01's unchanged energy rule. It could place only 3 of 13 dogs in
the collar recording, so it did not answer. This run asks the same question on the dogs it did not score, with
one change: the alignment feature.

**Claim under test.** On the same dogs, frames and annotations, collar audio raises the chance-corrected
pant-time score of the unchanged D01 broadband rule by at least 0.10 over room audio.

**Why it matters for the translator.** If distance made the energy rule fail, a dog-worn microphone is the
cheapest fix. If not, the next detector must change its method, and the secondary contrast below says whether the
collar is still the better place to listen.

**Labels and meaning.** The reference is the expert-reviewed SecondLayer `calls`/`Pant` intervals, an observed
sound event. `noise`/`Human` intervals mark human vocal sounds. The reviewer listened to the room microphone. No
situation, intent or meaning is inferred.

### What is reused unchanged and what is new

From #41 unchanged: inputs and checksums, D01's admission (`experiments.d01.inputs.audit`), 20 ms frames, the
detector (`score.masks` first output, `score.intervals`), the per-dog score, the shift control, the paired
date-bootstrap interval, the decision table, the minimum of 6 dogs and 4 dates, the 90% coverage rule, analysis
(a) boundary F1, and analysis (c) without human sounds.

New, all fixed here:

1. **Alignment feature.** The *onset* envelope (`d01_collar_mic.onset`: rises of the log10 20 ms RMS envelope)
   replaces the linear envelope in `d01_collar_mic.align`. The acceptance rule stays: best peak at least 2× the
   best peak more than 1 s away. **This feature was chosen after seeing alignment results on 24 of the 30
   sessions**, though without labels or detector output.
2. **Dogs.** All 17 collar files, not 13.
3. **Breath threshold.** Taken from windows without any *dog* sound, because fully unannotated windows were too rare.
4. **Local contrast**, a new secondary measure that needs no detector.
5. **Two alignment checks** that can fail.

### Dogs

- *Seen dogs:* the dogs among #41's 13 whose sessions all pass #41's linear alignment and coverage rule. The
  script recomputes that rule. They must be 3 dogs, 4 sessions and 218 reviewed pants, or the run stops.
- *Fresh dogs, the primary cohort:* the other 14: ten that #41 dropped and four it never downloaded. Before
  alignment that is 26 sessions, 1,076 reviewed pants and at most 11 recording dates.
- A dog stays if every one of its sessions passes the new alignment and the coverage rule. Drops are reported.
- The ordered 17-dog list has SHA-256 `2b5158e752bd8d9be4f053ae452f94ba46930e1dd05c885037057e59c2b4fa3f`
  (comma-joined `P-xx` codes in #41's order); the script refuses any other list.

### Alignment checks, decided before any label is used

- **Wrong-dog control.** Each of the 30 sessions is also aligned to the collar file of the next dog in the
  ordered list (cyclic) that was recorded on a different date. A sound rule should reject these. **If more than
  1 of 30 is accepted, the primary verdict is "inconclusive (alignment not specific)"** whatever the score says.
- **Half check.** The first and second half of each accepted session are aligned separately against the whole
  collar file. A session is consistent if both best lags are within 2 frames (40 ms) of the whole-session lag.
  The primary is repeated on dogs whose sessions are all consistent.

### Primary metric and decision

Per dog and microphone, frame counts are pooled over sessions. F1 = 2TP / (2TP + FP + FN); F1_shift is the same
detector mask rolled by half the scored stretch. Score = (F1 − F1_shift) / (1 − F1_shift).

**Primary statistic: the mean over fresh dogs of collar score minus room score**, with a 95% percentile interval
from 10,000 resamples of whole recording dates (`default_rng(20261221)`).

| Outcome | Verdict |
| --- | --- |
| Lower bound > 0 **and** mean ≥ 0.10 | **Supported**: rerun D01's rule on collar audio |
| Upper bound < 0.10 (**the falsifier**) | **Contradicted**: distance is not what made this energy rule fail |
| Anything else, fewer than 6 dogs or 4 dates, or a failed wrong-dog control | **Inconclusive** |

My expectation is "contradicted": the three seen dogs gave −0.001, +0.008 and +0.032.

### Secondary analyses (frozen, uncorrected, cannot change the primary verdict)

**(d) Local contrast.** Is a pant louder than the moments beside it, and more so on the collar? Audio is
band-passed at 2–8 kHz (#41's filter) and reduced to 20 ms RMS. For each reviewed pant wholly inside the scored
stretch: *inside* frames have their midpoint in the pant; *flank* frames have their midpoint within 1.0 s before
its start or after its end and in no `calls`-tier interval of any label. A pant counts if it has at least 5 of
each. Its value is the AUC, the probability that an inside frame has more energy than a flank frame, ties one half. Both
microphones use the same pants and frames. Average over pants within a dog (at least 10 eligible pants), then
over dogs, with the same date interval.

| Outcome (d) | Reading |
| --- | --- |
| Mean difference ≥ 0.05 and lower bound > 0 | Pants stand out more on the collar |
| Upper bound < 0.05 | No useful collar gain |
| Anything else | Inconclusive |

If the primary is contradicted but (d) favours the collar, the fault lies in ranking energy over the whole
session, and the next detector should compare each moment with its surroundings on collar audio. If both fail,
the collar microphone is not the fix.

**(b) Single breaths.** #41's method and decision table, except that the reference windows for each dog's 95th
percentile threshold are the 1.5 s grid windows overlapping no `calls`-tier interval. Human speech may remain in
them; it is itself rhythmic, so it can only raise the threshold. The version without windows near human sounds
is reported too.

**(a) Boundary F1 at 100 ms** and **(c) without frames within 1 s of human sounds**, as in #41.

**Sensitivity of the primary**, descriptive: only the reserved dogs among the fresh ones; only half-consistent
dogs; leave one date out; all aligned dogs including the seen ones.

### Rival explanations

| Rival | Prediction | Check |
| --- | --- | --- |
| Misalignment hides a collar gain | Wrong-dog sessions accepted, or halves disagree | The two alignment checks |
| Annotations follow the room microphone | Collar penalized for pants only it hears | Stated limit; (d) uses only annotated pants |
| Rubbing and handling are loud on the collar | Collar worse near people | (c) |
| The rule finds whatever is loudest anywhere | Both microphones near or below the shifted level | Shift control; (d) |

### Data already inspected

- #41: collar audio of 13 dogs was aligned by script; outcomes were read for the 3 seen dogs only. For 4
  sessions of dropped dogs, tallies were computed in memory and discarded. Nobody listened to the audio.
- The room arm is not fresh. [PR #3](2026-12-21-d01-pant-boundaries.md) and [PR #44](2026-12-22-d01-learned-frame-detector.md)
  scored this rule on the room audio of the 12 reserved dogs (−0.077 on a similar scale), and the five explored
  dogs were used in several S02 runs. **The collar arm of the 14 fresh dogs is what is unseen.**
- For this plan: the archive's public directory (17 collar files, 961,567,269 compressed and 2,184,652,772
  decompressed bytes) and counts of sessions, pants and dates. No collar samples of the four new dogs.

### Budget, stop rule, privacy and roles

One scoring pass on CPU, no fitting, no tuning. A crash before output may be fixed and is reported; no setting
changes after output. Anything added later is labelled exploratory. Collar files go to a private folder outside
Git, are checked by CRC-32 and are deleted after the checks. No dog codes, names, dates or per-session values
are published.

**Blind check.** A separate agent gets this plan and the inputs, but not my script, results or PR. It writes its
own scorer and may import only the modules already on main. It reports the cohort, the primary and (d) before
seeing mine. Agreement means the same cohort, the same verdicts, and means and interval ends within 0.001. This
would be an independent implementation on the same data, not a replication on new dogs.
