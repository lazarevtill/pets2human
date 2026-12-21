# Run: do a cat's meows change in length as calls accumulate in one session?

- Status: **contradicted** within scope: the shared trend lies inside the ±0.25 Kendall tau margin (plan frozen in `e625bb8`, scored once)
- Species and scope: cats; CatMeows only; successive meows inside one recorded session
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; an independent check is still to be assigned
- Date: 2026-12-21. Runtime: Python 3.13, [NumPy](../../experiments/cat_call_order_requirements.txt)
- Command: `python -m experiments.cat_call_order WAV_DIR SEQUENCE_DIR`

## Question

Within one session (same cat, room, collar microphone and situation), do later meows tend to be
longer or shorter than earlier ones, in a direction that households share?

Situation and place are tied together in CatMeows, which left [C01](https://github.com/lazarevtill/pets2human/pull/1)
inconclusive. Here every comparison stays inside one session, so place cannot produce the result.

## What is known, and what the search changed

| Source | Within-session result |
| --- | --- |
| Kittens, [Szenczi et al. 2023](https://pubmed.ncbi.nlm.nih.gov/37805083) (43 kittens; abstract and excerpts read) | During a short separation calls became longer, louder and lower. How time was modelled was not checked. |
| Kittens, [Scheumann et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3551667) (18 kittens) | Not a time course: handled kittens gave longer calls than undisturbed ones, 707 against 566 ms. |
| Puppies, [Massenet et al. 2025](https://doi.org/10.1098/rstb.2024.0022) (32 puppies) | Predicted longer and higher whines late in separation; found no change in either. |
| Dwarf goats, [Siebert et al. 2011](https://doi.org/10.1016/j.applanim.2011.01.003) (48 goats) | Longest calls at the start of isolation. |
| Infants, [Green et al. 1998](https://doi.org/10.1111/j.1467-8624.1998.tb06187.x) (abstract; direction as [reported later](https://doi.org/10.1002/icd.344)) | Late cries had shorter expirations. |
| Meerkats, [2024 study](https://doi.org/10.1098/rsos.241351) (89 animals) | Calls longer toward the end of a bout. |

No study was found that tests call order in adult cats, or on CatMeows. That is what is new here.
The search changed three things: the test is two-sided, because published directions conflict;
duration is the measure, because it is the one most often reported to change and needs no pitch
tracker; and the size worth ruling out is taken from the kitten study, not chosen by hand.

## Competing explanations

| Explanation | Duration (file length) | Time within 15 dB of own peak | Background in the handles |
| --- | --- | --- | --- |
| Meows change with call order | shared trend | same direction | no trend needed |
| Background or recorder level drifts, which moves the cut edges | shared trend | none | shared trend |
| Late numbers went to overlooked, shorter calls | shorter late | shorter late | none; no trend where uncut audio fixes the order |
| Each home has its own routine | trends that differ by home | same | either |
| No shared change | none | none | none |

## Data

- CatMeows 1.0.2, Ludovico et al., [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297).
  `dataset.zip` MD5 `b5fa911bcd6514e39dfef6876f747df4`; `extras.zip` MD5
  `7663bb5e1de2c808beeb202a52dc99ab`. Both checked.
- Terms: the Zenodo record says CC BY-NC 4.0, the paper CC BY 4.0. This run follows the stricter
  record. No audio, file name, cat or owner code is published.
- Eligible: all 440 clips minus one with a mistyped owner code (it duplicates another clip), then
  sessions with at least **3** calls: 395 calls, 70 sessions (23 brushing, 21 food, 26 isolation),
  20 cats, **10 households**. The minimum was set from counts and synthetic data.

**Is the counter time?** The [paper](https://doi.org/10.1007/978-3-030-67835-7_20) calls it only a
"vocalization counter". Two checks, neither using duration:

- All 10 gaps in the kept numbers match removed non-meow sounds, so numbers were given before removal.
- `extras.zip` has 30 uncut recordings from 25 sessions. By waveform matching, 149 clips were found in them
  (r > 0.999; every other candidate stayed below 0.7). Counter order matched recorded order
  everywhere except one session, where the last four numbers belong to earlier calls.

That session is the only isolation session with 20 kept clips and last number 21. Its numbers 18,
19, 20 and 21 are placed after 7, 15, 16 and 17. With this fix all 119 checked steps agree; the
harness stops if they do not. For the sessions without uncut audio, order is an assumption.

## Primary test

1. Duration = samples / 8000 − 1.0 s, the documented handles removed.
2. For each session, Kendall tau-a between duration and call order: (pairs with the later call
   longer − pairs with it shorter) / all pairs. Ties count as zero.
3. For each household, the mean tau of its sessions, weighted by calls − 1.
4. Statistic: the mean over households, weighted by the square root of the household's total of
   calls − 1. The largest household gets 22% of the weight although it has 40% of that total.
5. Null: household values are symmetric around zero, so no direction is shared. Two-sided exact
   p = share of all 2^10 sign patterns whose absolute weighted sum is at least the observed one.
6. Effect size: that mean tau. (1 + tau) / 2 is the chance that the later of two calls is longer.
   The 95% interval holds every value the same sign-flip test does not reject at 0.05.

**Why households and not cats.** Ten of the 20 cats with eligible sessions share one home and owner. In
simulation, trends shared within a home made the cat-level test fire in 19% of data sets without
any overall change; the household test stayed at 5%.

## Decision rule

**Holm correction across five primary tests at 0.05:** dog-call reactions, dog–human contingency,
play rhythm, cat identity and this one. A p of 0.01 or less always survives; one above 0.05 never does.

- *Supported within scope:* the primary p survives Holm, **and** time within 15 dB of the call's own
  peak has the same direction with its own p ≤ 0.05, **and** the estimate from order-verified audio
  does not point the other way. If only the primary passes: inconclusive, artefact not excluded.
- *Contradicted (falsifier):* p > 0.05 and the whole interval lies inside tau ±0.25. In the
  simulation that is a change of about 25% from first to last call, the kitten difference above.
- *Inconclusive:* anything else.
- An interval above zero counts against general shortening, one below zero against lengthening.

**Negative control.** The same statistic on the background level: median frame power of the outer
0.4 s at both ends, in dB. A trend there means the recording itself changed, and is reported beside
any result.

**Checks, reported whatever they show**

1. Time within 15 dB of peak: first to last 25 ms frame (10 ms steps) of the core at or above peak
   −15 dB. It ignores volume and cut position. Calls peaking less than 20 dB above their loudest
   handle frame are left out, and sessions still need 3 calls.
2. Order-verified audio only: each uncut file with at least 3 located clips is one session
   (26 files, 141 calls, 10 cats, 6 households).
3. Isolation minus home situations inside households with both. Only 6 qualify, so p cannot be
   below 0.031. This is a direction, not a test with useful power.
4. Cats instead of households as units, for comparison with the usual approach.

The harness also prints the average percent change from first to last call, as description only.

## Simulated error rates and power

Real session counts, with spread matched to order-free measurements of the real clips; 1,000 data
sets per row (`python -m tests.test_cat_call_order simulate`). "Full rule" adds the two gates.

| Simulated world | Primary p ≤ 0.05 | p ≤ 0.01 | Full rule at 0.05 | Full rule at 0.01 | Called "contradicted" |
| --- | --- | --- | --- | --- | --- |
| No change | 4.4% | 1.0% | 0.6% | 0.4% | 71% |
| Strong trends that differ by cat and home | 6.6% | 1.9% | 4.0% | 1.8% | 13% |
| Background rises 10 dB per session, no change in calls | 40% | 17% | 2.1% | 1.8% | 24% |
| Background rises 20 dB per session | 90% | 62% | 1.9% | 1.7% | 1% |
| Every unchecked session over 4 calls ends in overlooked short calls | 10% | 2.9% | 3.7% | 1.4% | 54% |
| Calls lengthen 16% first to last (tau 0.18) | 63% | 29% | 32% | 20% | 11% |
| 25% (tau 0.26) | 90% | 61% | 62% | 48% | 1% |
| 35% (tau 0.34) | 99% | 87% | 85% | 78% | 0% |

With 6,000 more data sets, the first two rows gave 4.8% and 5.0% at 0.05, and 1.0% and 1.1% at 0.01.
The smallest change found with 80% power is about 21% for the primary test at 0.05, and about
36% for the full rule at the strictest Holm step. The interval reaches about 0.16 either side.
The background control saw the simulated drift every time.

## What this decides for the translator

- **If supported:** the input unit becomes a call plus its place in the session. Models take the
  sequence, and a lone clip gets the answer "earlier calls needed". A change inside one room is
  also a vocal signal that place cannot explain.
- **If contradicted:** a single clip stays the input unit for duration, and no history model is built
  for it, because a shared change of 25% or more is unlikely in these homes. Smaller changes, and
  changes in pitch or voice quality, stay open.
- **If inconclusive:** neither choice is justified by this run.

None of these outcomes says what a change would mean to the cat or to a listener.

## Already inspected before freezing

- File names and counts, and the C01 results on the same clips.
- The position of clips in the uncut audio, including the gaps between calls (median 2.4 s from
  onset to onset).
- Order-free pooled measurements: median duration 0.81 s; spread of log duration 0.27 within and 0.46
  between sessions; correlation of duration with time within 15 dB of peak 0.80 within sessions;
  background spread 1.9 dB; 7.5% of clips under the 20 dB gap.
- Household flips, weights, the 3-call minimum and the ±0.25 margin were chosen on synthetic data,
  counts and the kitten paper.
- **No measure has been related to call order on real clips.** `--audit` prints counts and the order
  check without computing one.

## Known limits

- Ten households, one with 10 of the 20 cats. A change under about 20% will probably be missed.
- Call order is not clock time. Sessions lasted at most 5 minutes, and gaps between calls vary.
- Who cut the clips, and by what rule, is undocumented. Check 1 covers cut position, not judgement.
- People were present for brushing and food. A shared trend could follow what they did as the
  session went on; this run cannot separate that from the number of calls already made.
- Duration only. Pitch would need a validated tracker on 8 kHz A-law audio and is left for a new plan.
- These clips were already used in C01. This is a new question on spent recordings, not fresh data.

**One next discriminating test.** On new permitted recordings of cats left alone, with clock times, ask whether
the trend follows elapsed time or the number of calls already made.

## Reproduce

Download both archives from Zenodo under their terms, check the MD5 values and extract them outside
the repository. From the repository root:

```sh
pip install -r experiments/cat_call_order_requirements.txt
python -m unittest discover -s tests
python -m experiments.cat_call_order WAV_DIR SEQUENCE_DIR --audit
python -m experiments.cat_call_order WAV_DIR SEQUENCE_DIR
```

`SEQUENCE_DIR` is the `sequences` folder of `extras.zip`. One scoring run, no retuning. The
[checker's scripts](../../experiments/cat_call_order_check) are kept as they ran, with fixed container paths.

## Results

Scored once from a clean export of `e625bb8`. [Aggregate output](2026-12-21-cat-call-order.json).
Everything above this heading is the frozen plan; only the
status line and the pointer to the checker's scripts have changed.

**Verdict under the frozen rule: contradicted.** Later meows were not longer or shorter in any
direction the ten households shared, and the interval stays inside the ±0.25 margin. The harness
prints this outcome as "no shared change of 25%". This historical label uses a simulation
to interpret the rank margin. The direct duration interval still includes a 25% increase.

| Measure | Units | Tau | 95% interval | p |
| --- | --- | --- | --- | --- |
| **Call length (primary)** | 10 households | −0.042 | −0.159 to 0.131 | 0.51 |
| Background level (control) | 10 households | 0.096 | 0.018 to 0.188 | 0.025 |
| Time within 15 dB of peak | 10 households | 0.076 | −0.040 to 0.277 | 0.21 |
| Order-verified audio only | 6 households | −0.002 | −0.333 to 0.204 | 1.0 |
| Isolation minus home | 6 households | 0.026 | −0.392 to 0.657 | 0.84 |
| Cats as units | 20 cats | −0.016 | −0.127 to 0.130 | 0.80 |

Average change from first to last call, as description: +5.7%, interval −4.5% to 26.7%.

- The primary p is above 0.05, so the test cannot pass Holm correction in the family of five.
- **The background rises within sessions**, by about 0.7 dB. That is not the outcome, and its p is
  not corrected for the other checks. It does warn against reading loudness trends in these clips.

**Input check added after scoring.** Following the [maintainer's review of PR #1](https://github.com/lazarevtill/pets2human/pull/1),
the runner now stops unless the clips and the uncut recordings match the pinned release exactly. The scoring code and the decision rule are unchanged, and a rerun gives the same output.

### Independent replay

A separate Claude agent rebuilt the test from the plan and saved its numbers before opening the
harness or the result. The primary test, every other call-length measure and the verdict match. It
located 149 clips in the uncut audio and confirmed the order correction: 116 of 119 steps agree
before it, 119 after. This is a second implementation on the same recordings by another AI agent,
not a replication on new cats.

It found four places where the harness departs from the plan's wording. None changes the verdict:

- Each segment's mean is subtracted before power is measured. Without that the background control
  is 0.108 (p = 0.016) instead of 0.096.
- Isolation minus home uses weights the plan does not state. Square-root weights give 0.027, p = 0.81.
- Clips count as located above r = 0.98; the plan reports that all exceeded 0.999.
- The outcome is printed as "no shared change of 25%" instead of "contradicted".

### Post hoc challenges

- *Can the test see 25%?* A 25% lengthening planted in the real durations gives tau 0.28 to 0.29.
  It is found in at least 98% of runs at p ≤ 0.05 and is never called "no change".
- *Is 25% excluded on every scale?* No. The percent interval reaches +26.7%. Without the smallest
  household, which has one 3-call session, it is −6.3% to 20.2%.
- *Do opposite trends cancel?* Households do not differ more than shuffling allows (p = 0.23), but ten
  give little power. Sessions do (p ≈ 0.007), mostly in isolation; without two of them p = 0.04,
  and the 15 dB measure shows nothing (p = 0.75). Similar neighbouring calls could also cause this.
- *Does the rising background explain the null?* Adjusting for it leaves tau at −0.040.

## Conclusion

In these ten homes the data contradict a shared trend of absolute Kendall tau ≥ 0.25.
The direct estimate of duration change was +5.7% (interval −4.5% to +26.7%). This does not show
that no cat or home changes, that smaller changes are absent, or anything about pitch, elapsed
time or meaning.

**For the translator:** nothing here justifies a history model for call length. A single clip stays
the input unit for duration.

## Handoffs and track record

- Track: T-8, call order. Parent: [cat context transfer](../../theories/current/cat-context.md).
  Plan commit
  `e625bb8`; [PR #8](https://github.com/lazarevtill/pets2human/pull/8).
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles; a coordinating agent reviewed the plan and ran the score. Checker: a separate agent.
- Steward output: checksums, terms, eligibility and the time-order audit. Analyst output: harness, tests and
  simulation. Checker output: blind replay, code review and challenges below. No human has checked
  the audio or the code, and there is no fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
