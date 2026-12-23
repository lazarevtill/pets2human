# Run: is a dog's panting easier to find from its collar microphone, on the 14 dogs not scored before?

> **Correction, 2026-12-23 ([PR #111](https://github.com/lazarevtill/pets2human/pull/111)): this run was not a clean test of a collar microphone.** The release names
> the `M1` files as the collar recordings. The [audit](2026-12-23-d01-same-recording-audit.md) found evidence of a mix in the 14 dogs with both comparison tracks.
> For three dogs only one comparison track is available. Read "collar" as the released `M1` file. The physical source of `M3` remains uncertain. The numbers below are correct as
> calculations. They do not cleanly test a collar microphone, and the verdict "contradicted" does not settle that question.

**Short answer: not with this energy rule.** On 14 dogs whose collar audio had not been scored, moving D01's rule
from the room microphone to the collar changed the chance-corrected pant-time score by +0.025 (95% interval −0.019
to +0.073), below the planned 0.10. The interval of the ten reserved dogs alone does reach past 0.10, so the
verdict leans on the full cohort. The likelier problem is the energy cue or the pant labels: labelled pants are
hardly louder than the second beside them on either microphone. In an exploratory check on 8 dogs, voiced sounds
such as barks and growls clearly were.

- Status: **contradicted within scope** (plan frozen in `e4d4fb1`, scored once at `7ed1a79`, rebuilt blind by a
  second agent with the same numbers)
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.6) is track
  owner, data steward and analyst; a separate Claude agent is the blind checker (see the plan)
- Repository base `9c9343b`, date 2026-12-23. Python 3.13.13, NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1.
  [Aggregate output](2026-12-23-d01-collar-fresh-dogs.json)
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

## Results · 2026-12-23

### Alignment: all 30 sessions placed, both checks passed

| Check | Result |
| --- | ---: |
| Sessions accepted | 30 of 30 |
| Peak ratio, lowest and median (2 needed) | 4.41 and 16.6 |
| Lowest coverage (90% needed) | 98.1% |
| Sessions accepted against another dog's collar file | 0 of 30, highest ratio 1.40 |
| Sessions whose two halves land within 40 ms of the whole | 30 of 30 |

No fresh dog was dropped: 14 dogs, 26 sessions, 1,076 reviewed pants, 8 recording dates (the plan said at most 11).
The recomputed #41 rule returned its 3 dogs, 4 sessions and 218 pants.

### Primary: pant-time score on the 14 fresh dogs

| Microphone | Mean dog F1 | Mean dog F1, shifted | Mean score | Frames TP / FP / FN |
| --- | ---: | ---: | ---: | --- |
| Room | 0.234 | 0.267 | −0.049 | 22,065 / 40,267 / 102,999 |
| Collar | 0.253 | 0.270 | −0.025 | 24,038 / 38,256 / 101,026 |

**Collar minus room: +0.025 (−0.019 to +0.073)**, collar higher for 10 of 14 dogs, one date left out +0.012 to
+0.040. The upper end is below 0.10, so the frozen verdict is **contradicted**. Both mean scores are below zero: on
either microphone the loudest fifth of the frames was, on average, no better at finding pant time than the same
frames shifted by half a session.

**How firm this is.** The verdict depends on who is counted.

| Cohort | Dogs, dates | Collar minus room | The same table would say |
| --- | --- | --- | --- |
| **Fresh dogs (primary)** | 14, 8 | +0.025 (−0.019 to +0.073) | contradicted |
| Without frames near human sounds | 14, 8 | +0.034 (−0.015 to +0.098) | contradicted, barely |
| Reserved dogs only | 10, 5 | +0.046 (+0.011 to +0.112) | inconclusive |
| All aligned dogs, with the 3 seen | 17, 11 | +0.023 (−0.013 to +0.060) | contradicted |

One of the four explored dogs has the lowest difference, −0.169. The reserved dogs alone suggest a small collar gain
and do not rule out 0.10. The planned cohort was all 14, so the verdict stays, but a gain near 0.10 is unlikely
rather than excluded. The scale is also compressed: the rule marks 20% of frames while pants fill 45%, so a rule
that marked only pant frames would score about 0.47, not 1 (a rough calculation from the averages, made after
scoring). The 0.10 bar is about a fifth of what this rule could reach.

### Secondary analyses

- **(d) Local contrast: no useful collar gain.** Over 1,030 pants the AUC was 0.542 (0.525 to 0.559) in the room and
  0.555 (0.537 to 0.574) on the collar, difference +0.013 (+0.005 to +0.021), collar higher for 11 of 14 dogs. The
  gain is above zero but far below the planned 0.05.
- **(b) Single breaths: not recoverable** by this method. On average 6.2% (2.4% to 10.2%) of pant windows passed on
  the collar and 4.2% (2.0% to 5.9%) in the room, over 13 dogs. By construction, 5% of windows without a dog sound
  pass. Without windows near human sounds: 5.0% and 4.5%, 8 dogs.
- **(a) Boundaries at 100 ms:** 20 of 1,076 pants matched on the collar and 19 in the room, mean dog F1 0.005 for both.

### Challenge, exploratory and added after scoring

**Can the local contrast see anything?** An AUC near 0.55 could mean that the measure is blind or the two recordings
are misaligned. The same code was run on the reviewer's Growl, Grunt, Bark/yelp, Whine, Moan and Cough/woof
intervals of all 17 dogs. Eight dogs have at least ten of these and ten pants.

| Same 8 dogs, 6 dates | Events | Room AUC | Collar AUC |
| --- | ---: | ---: | ---: |
| Voiced sounds | 372 | 0.801 (0.776 to 0.830) | 0.819 (0.791 to 0.845) |
| Pants | 769 | 0.527 (0.499 to 0.559) | 0.544 (0.525 to 0.568) |

So the measure and the session alignment work for voiced sounds on both microphones. This says nothing about how well
the *pant* labels are placed. Four explanations for the weak pant contrast were not separated: quiet gaps between
breaths inside a labelled bout; imprecise pant edges (the first annotation pass matched only
[221 of 857](2026-12-21-d01-annotation-agreement.md) reviewed pants within 100 ms); unlabelled panting in the second
beside a pant; and masking by movement and play.

### Checks

- **Blind reimplementation, same data.** A separate Claude agent wrote its [scorer](../../experiments/d01_collar_fresh_check/blind_check.py)
  from the plan. It started before any result existed, was shown none, and scored once. It returned the same cohort, alignment counts, primary, local
  contrast and reserved-only figures to all six published decimals. It imported D01's admission, decoder and
  detector and #41's onset function, filter, dog order and checksum helpers, so an error in those would be shared.
  It tried two other readings of the shift control and an equal weight per date: every full-cohort verdict stayed.
  It also raised the reserved-only caveat and the compressed scale above. This is not a replication on new dogs.
- **Parent unchanged.** `session_parts` in #41's script gained one optional argument. Its `score` command still gives
  #41's published SHA-256, `b62fc39d…1920d`.
- **Replay.** `score` was run again at the final code and gave the same SHA-256 as the scored run.
- **Order of events.** Plan `e4d4fb1`, then the first code commit, then the download, then one scoring pass. Three small
  commits came before scoring: a shorter route to #41's cohort (`1d5ba0e`, pushed with its new test failing), the
  corrected test signal (`d76b3ec`), and a network timeout after one download hung (`7ed1a79`). None changes a planned setting, and nothing had been scored.
- Scoring took 1 min 51 s and the control 3 min 9 s on CPU.

### What this means for D01

A dog-worn microphone does not rescue a detector that looks for loud frames, over the whole session or, by the local
contrast, within a second. Against these labels, pants hardly stand out in energy from the second beside them. That is evidence about this rule and these labels, not proof
that the collar signal is no better for a detector that uses spectral shape. The scores for the energy rule on
collar audio are now spent for all 17 dogs.

**Next discriminating test.** Run [PR #44](2026-12-22-d01-learned-frame-detector.md)'s frozen spectral frame detector
on collar and room audio of the same dogs, with its date folds and this alignment. If the collar gains nothing
there either, D01 can stop considering microphones and turn to the pant labels.

### Reproduce

From the repository root. Check the release terms before fetching. Keep everything outside Git.

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
for name in 07%20Readme.txt 05%20Metadata.csv 04%20Annotations.zip 03%20Play%20session%20recordings.zip
do
  curl -fsSL "$base/$name/content" -o "$work/${name%%\%*}"
done
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/d01/requirements.txt
"$work/env/bin/python" -m unittest tests.test_d01_collar_fresh tests.test_d01_collar_mic
"$work/env/bin/python" -m experiments.d01_collar_fresh fetch "$work" "$work/m1"   # ~962 MB; rerun to resume
"$work/env/bin/python" -m experiments.d01_collar_fresh score "$work" "$work/m1" > "$work/result.json"
"$work/env/bin/python" -m experiments.d01_collar_fresh control "$work" "$work/m1" > "$work/control.json"
"$work/env/bin/python" experiments/d01_collar_fresh_check/blind_check.py score "$work" "$work/m1" > "$work/check.json"
shasum -a 256 "$work/result.json"
rm -r "$work/m1" "$work/03"
```

Expected SHA-256 of `result.json`: `f86be8bd8108451551e23c80edcc30053057e3f423d24ae4beaf0fe68586384c`. The public
[JSON](2026-12-23-d01-collar-fresh-dogs.json) holds it under `scored_once`, with the control and most of the blind
check's output beside it.

### Sources and permission

S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge Reisinger,
Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant*, [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945)
(2026-10-30), with the [data paper](https://doi.org/10.1038/s41597-026-09095-x). The record states
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and the readme reports caregiver consent to public sharing
and reuse, which covers this analysis and its summaries with credit and a notice of changes. **Used:** files 03, 04
(SecondLayer), 05 and 07, checked by MD5, and the 17 `M1` collar files of file 02, fetched by range requests and checked by CRC-32.
**Changes:** collar channel aligned to the session audio, both reduced to frame energies, autocorrelations and the
aggregates above. **Published:** code and aggregates only. **Deleted:** the collar copies, after the checks.
**Gap:** the MD5 of the 43 GB file 02 was not checked.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01, parents
  [#41](https://github.com/lazarevtill/pets2human/pull/41), [#3](https://github.com/lazarevtill/pets2human/pull/3) and
  [#16](https://github.com/lazarevtill/pets2human/pull/16); plan `e4d4fb149c6454b31458bb73e0db86b5c8d4deee08326d139e28638ca32485f7`;
  [PR #81](https://github.com/lazarevtill/pets2human/pull/81)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.6) for @lazarevtill filled the first three roles in
  sequence; a separate Claude agent was the blind checker
- Output from each role and unresolved responsibility: the steward checked terms, MD5s and CRC-32s; the analyst
  scored once and added the exploratory control; the checker returned its script, output and the caveats above.
  Open: no human check, no new dogs, and labels made from the room microphone only
- Independent replay or self-check; separate fresh-data replication if any: independent blind implementation on the
  same data by an agent of the same model family; no replication on new dogs
- Links: [contribution log](../../LOG.md#contributions), [source use](../../SOURCES.md#use-log), proposed discovery
  impact [no change](../../DISCOVERY_REVIEWS.md)
