# Run: do two annotation passes agree on where a dog's pants start and end?

- Status: **proposed** (plan only, nothing compared yet)
- Species and scope: dogs; S02 only; young dogs playing with a familiar person in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward, analyst and self-checker
- Date: 2026-12-21. Runtime: Python 3.13, standard library only

## Plan

**Question.** [D01](2026-12-21-d01-pant-boundaries.md) gave a detector credit only when both edges of a
pant fell within 100 ms of the reviewed annotation, and it matched 17 of 857. It could not say whether
that came from the detector or from "disagreement about event boundaries". So: under the same rule, how
well does the *first human annotation pass* reproduce the reviewed pants?

**Why it matters.** A translator must first find a sound. If trained people do not place the edges
within 100 ms, a detector scored that way is being graded on annotation style, and the next D01 test
needs another rule. If they do, the rule stands and the detectors are simply poor.

**Prior work.** The [data paper](https://doi.org/10.1038/s41597-026-09095-x) reports agreement between two
experts on the *number* of sounds (ICC 0.855) and on their *labels* (Gwet coefficient 0.786 ± 0.112). It
reports none on start and end times, and the second expert's annotations are not in the release.
T-11 noted that the layers differ (see "Already inspected"). No other repository run measured it.

**Source.** Cuaya et al. 2026, [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
CC BY 4.0, which allows analysis and adaptation with credit. `04 Annotations.zip` (MD5
`d6905fd9a6db21afa96b91a3d58a311d`) and `05 Metadata.csv` (`21081dc58e2d158512462b768ec0b2e7`). No audio
or video.

**What the two layers are.** *First:* three annotators, Raven Lite. *Second:* one expert started from the
first layer, "first checked and corrected the sound boundaries", then the labels. They are therefore
**not independent**. Starting from someone's edges should pull the expert toward them, so this agreement
is probably higher than two people working separately would reach. That makes low agreement informative
and high agreement weak evidence.

**Labels.** An event is one annotated `Pant` interval, usually a bout of several breaths. It is not a breath.

**Grouping.** The allocation of D01 and T-11: sorted unique recording dates, `random.Random(20261221).shuffle`,
first four explored (5 dogs, 8 sessions), last seven reserved (12 dogs, 22 sessions, 857 reviewed pants).
Each dog is in one part only. Sessions of a dog are pooled and never matched across each other.

**Measure.** The largest number of one-to-one pairs a scoring rule allows, found within each session. F1
treats the first layer as the proposals and the reviewed layer as the reference. The headline is the
mean of the dogs' F1, as in D01.

**Primary test, once, on the 12 reserved dogs.** Mean dog F1 with both edges within 100 ms (inclusive).
95% interval: 10,000 resamples of whole recording dates, percentile method, seed 20261221. Seven dates are
few, so each verdict must also hold when any single date is left out.

| Outcome | Verdict on "annotators can meet D01's rule" |
| --- | --- |
| Upper bound below 1/2 | **Contradicted**: more than two unmatched pants for each matched pair, even with a shared starting point |
| Lower bound at or above 1/2 | **Not ruled out** (the layers are not independent, so this cannot prove it) |
| Anything else | Inconclusive |

The falsifier of my expectation, that 100 ms is too strict, is a lower bound at or above 1/2.

*Can disagreement alone explain D01's result?* D01's detectors had a mean dog F1 of 0.004. If the lower
bound here is above 0.04, ten times that, then no: people got far more of these edges than the detectors.

**Second question: which rule could a fair test use?** Rules, from most to least demanding about time:

1. both edges within 100 ms; 2. start within 100 ms; 3. both within 200 ms; 4. start within 200 ms;
5. both within 500 ms; 6. start within 500 ms; 7. both within 1 s; 8. overlap of at least half the
combined length (intersection over union ≥ 0.5); 9. shared pant time (F1 over time, no events).

A rule is *usable* when mean dog F1 is at least 2/3 (no more than one unmatched pant per matched pair)
and the time-shifted control is at most 1/3. The **first** usable rule on the five *explored* dogs is
written here as an amendment before the reserved dogs are read. It is *confirmed* if it is also usable
on the reserved dogs and stays so when any single date is left out. If none is usable, that is the result.

**Rival explanations and controls** (reserved dogs, all reported)

| Rival | Control |
| --- | --- |
| Pants fill so much of a session that any two lists match | *Shift:* move the first layer around the session by 1/20 to 19/20 of its length, average the 19 scores |
| The two programs ran on slightly different clocks | *Clock:* give each session the single offset within ±1 s (20 ms steps) that suits the 100 ms rule best. This favours agreement |
| People agree on the edges but cut bouts differently | *Bouts:* join neighbouring pants separated by less than 1 s with no other dog sound between, in both layers |

**What changed, descriptive.** Each reviewed pant gets the first label that applies: *same* (matched at
100 ms); *moved edge* (overlaps exactly one first-layer pant, which overlaps no other reviewed pant); *cut or
joined* (overlaps pants otherwise); *relabelled* (overlaps only another dog sound); *added* (overlaps no dog
sound). First-layer pants are labelled the same way in reverse. For the *same* and *moved edge* pairs: median and
quartiles of the start and end shifts.

**Stop.** One pass on the reserved dogs, then a second implementation as a self-check. No detector is
scored and no model is fitted. Budget: minutes on one CPU core.

**Already inspected before freezing**

- Per layer, never compared with each other: file names, columns, counts per label over all 30 sessions
  (1,400 first-layer and 1,294 reviewed pants), overlaps inside a layer (10 and 0), no duplicates or
  invalid times. The paper prints counts per session for both layers; I did not read that table.
- From [T-11](2026-12-21-play-pant-rhythm.md), on the *explored* dogs: 7 against 21 pant bouts in one session, 157
  against 85 in another, and 5–75% of starts within 0.1 s. **So low agreement at 100 ms is foreseeable.**
  Its size on the reserved dogs, the usable rule and the kind of change are not known.
- The first layer of the reserved dogs entered sensitivity checks of T-11 and B01. Neither compared the layers.

**Known limits before scoring.** One laboratory, one kind of play and one reviewer. Few first-pass annotators,
so this measures these people's habits, not annotators in general. Sessions of one date share a set-up.
Nothing here says what a pant means.

## Amendment 1 · 2026-12-21, before the reserved dogs were read

**No rule qualified.** On the five explored dogs none of the nine rules met the usability bar. The closest
were start within 500 ms (mean dog F1 0.65, needs 0.67) and shared pant time (0.85, but the shifted copy
already scores 0.54, because these dogs pant for much of the session). By the plan, that is the
answer to the second question, and no rule is carried forward. All nine are still reported for the reserved
dogs, as description only.

**One measure added, chosen after seeing the explored dogs.** Shared pant time fails only because chance is
high, so the shifted score is subtracted: *(F1 − shifted F1) ÷ (1 − shifted F1)* for each dog. A shifted copy
scores 0 and identical layers score 1. The bar stays the plan's 2/3. Explored dogs: mean 0.68, and 0.65
with one date left out, so it is borderline. It is *confirmed* on the reserved dogs only if the mean is at
least 2/3 there and stays so when any single date is left out. The primary test is unchanged.

**One count added.** Reviewed pants with both edges within 1 ms of the first pass, meaning the reviewer
left them as they were: 46 of 437 on the explored dogs. These agree without a second judgement.

**One fix.** For shared time, a shifted pant that runs past the end of the session now continues at its
start. Before, it was cut, which made unrelated synthetic layers score 0.04 instead of about 0.02.

**Explored dogs, primary measure:** mean dog F1 0.28 (0.20 to 0.39), and 0.002 when shifted. The primary
verdict is therefore expected to be "contradicted".
