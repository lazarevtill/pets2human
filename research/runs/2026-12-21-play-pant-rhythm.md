# Run: does the timing of a dog's last play sounds say what sound comes next?

- Status: **inconclusive, falsifier met**: a timing effect of the size sought is ruled out (plan frozen in `f40951b`, scored once)
- Species and scope: dogs; S02 only; young dogs playing with a familiar person in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) is data steward and analyst; a separate Claude agent independently rebuilt the test
- Date: 2026-12-21. Runtime: Python 3.13 (tests also pass on 3.11), standard library only
- Command: `python -m experiments.play_pant_rhythm METADATA.csv ANNOTATIONS --score`

## Plan

**Question.** Take three consecutive sounds of one dog. Does speeding up or slowing down
across them tell whether the same dog's next sound will be of another type, beyond that dog's
base rates, the order of the sounds, its overall tempo and the time already elapsed?

**Why not simply "are play pants rhythmic?"** Two reasons, both found before this plan:

1. *It would not help.* Panting is breathing. Heated dogs pant at [5.33 ± 0.7 cycles/s, close to
   the resonance of their airways](https://doi.org/10.1152/jappl.1962.17.2.249). A regular
   breath says nothing about what the dog does next.
2. *These data cannot show it.* The [data paper](https://www.nature.com/articles/s41597-026-09095-x)
   says almost all pants were annotated as bouts. In the five explored dogs the median "Pant" of
   a session lasts 0.6–4.6 s and the longest 35 s. Single breaths would have to come from the
   audio. With a periodicity threshold that 5% of unlabelled windows pass, only 0–13% of 1.5 s
   pant windows passed per session (0–21% for 3 s windows). Keeping only those windows would
   select for regularity and make the answer circular.

So one unit here is one annotated sound, often a whole pant bout, never a breath.

**Prior work**

- Ape and human laughter: [successive bursts are evenly spaced in tickling, less so in
  play](https://doi.org/10.1038/s42003-026-10499-z). The test compares counts of rhythm ratios
  near and away from 0.5.
- [Hidden assumptions of ratio analyses](https://doi.org/10.1111/nyas.70037): a peak near 0.5
  depends on an often unstated null, so the null must be explicit.
- Timing and what follows, in other species: marmoset call intervals [depend on the direction of
  the coming change](https://doi.org/10.1101/2022.08.03.502601); meerkat calls and intervals
  [lengthen toward the end of a bout](https://doi.org/10.1098/rsos.241351).
- Dogs: growl sequences [differ in timing between play and
  aggression](https://doi.org/10.1111/j.1439-0310.2009.01681.x). A 2026
  [preprint from the data group](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7612027)
  links play sounds to behaviour (abstract read only).

No study was found that tests whether timing predicts a dog's next sound, in the data paper or
elsewhere. Most sources above were read as abstracts or excerpts, so an unseen analysis is possible.

*What the search and audit changed:* the unit (bouts, not breaths), the outcome (next sound, not
regularity), and the null (matched moments, not a shuffle of all intervals). In simulation, a
shuffle across the whole session called plain slow drift "rhythm" in 76% of data sets (scratch
simulation for the earlier draft described below, not part of the harness).

**Competing explanations and predictions**

| Explanation | Prediction | Control |
| --- | --- | --- |
| Timing carries information about the next sound | AUC differs from 0.5 | Primary test |
| Base rates or sound order (after pant–pant–pant, a pant is likely) | 0.5 | Compare only moments with the same dog, session and last three sound types |
| Tempo or switching drifts slowly through the session | 0.5: a ratio of neighbours cancels tempo | S1 |
| A switch gets likelier the longer a sound type goes on | 0.5: swapping the two intervals leaves elapsed time unchanged | Exclusion rule 3 |
| A person's voice interrupts and resets the dog | Vanishes away from human sound | S2 |
| Noise made annotators cut one bout into pieces | Vanishes when close pieces are joined | S3 |

**Source.** Cuaya et al. 2026, [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
CC BY 4.0. MD5, equal to the Zenodo listing: `04 Annotations.zip`
`d6905fd9a6db21afa96b91a3d58a311d`; `05 Metadata.csv` `21081dc58e2d158512462b768ec0b2e7`. The
score uses these two files. Session audio (`655f4ea80ebdc1c2cd5ac0c7eee4b5d3`) served only the
breath audit above.

**Grouping.** Allocation shared with [PR #3](https://github.com/lazarevtill/pets2human/pull/3):
sort the unique recording dates, `random.Random(20261221).shuffle`, first four explored (5 dogs,
8 sessions), last seven reserved (12 dogs, 22 sessions). Each dog is in one part only. The dog is
the unit of inference. Sessions of one dog are pooled but never joined.

**Eligibility.** Second (expert-reviewed) layer, all dog sounds, in four types: Pant, Growl,
Grunt, other. Sort by onset. Take every four consecutive sounds *a, b, c, d* in a session, except when

1. any silence between neighbours is over 10 s (the longest silence between neighbouring pants in
   the two development dogs is 7.7 s);
2. two onsets are equal; or
3. *b* and *c* share a type that *a* does not. The run then started at *b*, so the ratio below
   would be tied to how long the run has lasted.

**Statistic**

- *Outcome:* is *d* of another type than *c* (switch) or the same (repeat)?
- *Predictor:* the rhythm ratio r = I₁ / (I₁ + I₂), with I₁ = onset *b* − onset *a* and
  I₂ = onset *c* − onset *b*. Above 0.5 the dog is speeding up. Both intervals are over before
  *c* continues or *d* begins.
- *Stratum:* dog, session, and types of *a, b, c*.
- *Per dog:* in stratum s with m switches and k repeats, Uₛ counts the pairs in which the switch
  has the larger ratio, ties as ½. AUC = Σ Uₛ/(m+k+1) ÷ Σ mk/(m+k+1). The denominator is the
  dog's information w. Dogs with w < 2 are left out. The shares are 0.5 on average if timing says
  nothing inside a stratum, whatever the distribution of intervals.

**Single primary test.** The mean of (AUC − 0.5) over dogs, weighted by w, with an exact two-sided
sign-flip test over all 2ⁿ sign patterns. *Effect size:* the weighted mean AUC. *95% interval:* the
same test inverted (order statistics of the weighted means of all non-empty subsets of dogs).
Two-sided because no direction is known for dogs.

**Multiplicity.** Holm correction across five primary tests at 0.05: dog-call reactions, B01,
rhythm (this one), identity, order. The harness prints the uncorrected p.

**Decision rule**

- *Supported within scope:* p survives Holm, and S1, S2 and S3 all fall on the same side of 0.5.
- *Not separated from a rival:* p survives, but one of S1–S3 does not.
- *Inconclusive:* anything else.
- *Falsifier:* if the result is inconclusive and the 95% interval lies inside 0.40–0.60, an
  effect of the size this test can reliably detect is ruled out for dogs like these, and the
  timing idea is dropped at this scale. In simulation this happens in 55% of data sets with no
  effect and 4% with a true AUC of 0.59.

**Secondary checks**, reported whatever they show:

- S1: stratum also split into 120 s blocks of session time (slow drift).
- S2: only moments with no annotated human sound from the start of *a* to the start of *d*. This
  only excludes data; dog–human timing belongs to B01.
- S3: same-type sounds with silences under 1 s joined first (cut-up bouts).
- S4: the first annotation layer, with its different bout edges.

**Error rates and power.** 2,000 synthetic data sets per row, with the public label counts of
the reserved sessions and the durations and silences of the explored dogs. About 9 dogs and
information 90 qualify. `python -m tests.test_play_pant_rhythm --simulate`, about one minute.

| Simulated truth | Mean AUC | p < 0.05 | p < 0.01 (strictest Holm step) |
| --- | --- | --- | --- |
| Nothing | 0.499 | 4.7% | 1.0% |
| Slow drift of tempo and switching together | 0.497 | 4.1% | 1.0% |
| Switch likelier with elapsed time | 0.498 | 4.7% | 0.6% |
| 30% of pant bouts cut into 2–4 pieces | 0.489 | 5.8% | 1.3% |
| Planted timing effect | 0.564 | 42% | 13% |
| | 0.594 | 71% | 30% |
| | 0.623 | 91% | 54% |
| | 0.651 | 98% | 73% |
| | 0.677 | 99.7% | 86% |

The smallest effect found 80% of the time is an AUC of about **0.61** at 0.05 and **0.67** at
0.01 (interpolated). The 95% interval covers the true value in 95% of data sets; its half-width
is about 0.07.

**Already inspected before freezing**

- Reserved sessions: label counts only (857 pants, 457 other dog sounds). One dog has no sound
  but pants and cannot contribute.
- Explored dogs: bout and silence durations, which type follows which, how often human sound
  intervenes, agreement of the two layers, breath periodicity in the audio, and serial correlation
  of pant-bout intervals (Spearman −0.34 to 0.35 per session, no consistent sign).
- **Not computed on any dog, explored or reserved:** the link between the ratio and the next sound.
- Plan history: an earlier draft tested whether neighbouring pant-bout intervals are more alike
  than those two apart. It was dropped unscored because its answer would not matter for a
  translator. Exclusion 3, no joining in the primary test, and the thresholds were set from
  synthetic data and counts.

**Known limits before scoring**

- Moderate power. A small but real effect would probably come out inconclusive.
- Bout edges depend on the annotator. The layers mark 7 against 21 pant bouts in one explored
  session and 157 against 85 in another; 5–75% of onsets agree within 0.1 s. S4 tests this only
  in part, because the second layer is a revision of the first.
- Annotators heard the whole sequence, so a label may lean on its neighbours. Pants and grunts
  grade into each other.
- I₂ contains the length of sound *b*. "Timing" here includes how long sounds last.
- "Other" mixes several sounds. One room, one age range, play only.

## What this decides for the translator

- *If supported:* the translator must read a dog's sounds as a timed sequence. Timing of the
  previous sounds becomes an input beside sound type, and segmentation must keep onsets accurate.
- *If the falsifier is met:* leave timing between sounds out, interpret each sound
  from its own acoustics and the order of types, and spend annotation effort on labels rather
  than precise onsets.
- *Either way:* this is about which sound comes next, not what any sound means, and not about
  feelings, intent or laughter. A merely inconclusive result decides neither.

## Results

Scored once from a clean export of `f40951b`, on the 12 reserved dogs. [Aggregate output](2026-12-21-play-pant-rhythm.json).
Everything above this heading is the frozen plan; only the status line has changed.

**Verdict under the frozen rule: inconclusive, and the falsifier is met.** Speeding up or slowing
down across three sounds did not predict whether the dog's next sound was of another type. The
whole interval lies inside 0.40–0.60, so the timing idea is dropped at this scale.

| Test | Dogs | AUC (0.5 = chance) | 95% interval | p |
| --- | --- | --- | --- | --- |
| **Primary** | 10 | 0.507 | 0.446 to 0.549 | 0.75 |
| S1 same two minutes | 9 | 0.536 | 0.488 to 0.566 | 0.10 |
| S2 no human sound nearby | 7 | 0.514 | 0.370 to 0.639 | 0.73 |
| S3 close pieces joined | 8 | 0.551 | 0.504 to 0.589 | 0.047 |
| S4 first annotation layer | 10 | 0.515 | 0.457 to 0.597 | 0.63 |

Two of the 12 dogs had too little information to score. S3 is not a hint of an effect: corrected
for four checks its p is 0.19, and it moves between 0.02 and 0.80 as the joining threshold changes.

**Input check added after scoring.** Following the [maintainer's review of PR #1](https://github.com/lazarevtill/pets2human/pull/1),
the runner now stops unless the metadata and both annotation layers match the pinned release exactly. The scoring code and the decision rule are unchanged, and a rerun gives the same output.

### Independent replay

A separate Claude agent rebuilt the test from the plan and saved its numbers before opening the
harness or the result. Every number matches, including 996 decision points. Its
[scripts](../../experiments/play_pant_rhythm_check) are kept as they ran, with fixed container paths.
This is a second implementation on the same annotations by another AI agent, not new dogs. It found
no bug that changes a number, and three things to put right:

- **A correction to the plan.** "Not computed on any dog" should read "not printed". A scratch
  script did run the comparison on the five explored dogs, but printed only how much information
  they held. Nobody saw the link before scoring, and the reserved dogs were not touched.
- The harness does not evaluate the falsifier. It is applied here by hand from the printed interval.
- S1 cuts time blocks at the onset of *c*, which the plan leaves open. Other choices give p from
  0.02 to 0.20.

### Post hoc challenges

- *Could the test see an effect in these dogs?* An AUC of 0.62 planted in the real sequences is
  found 94% of the time at 0.05. If dogs truly differed from each other, that falls to 63%.
- *Do dogs go in opposite directions?* No sign of it (p = 0.79), but only large differences would show.
- *Does exclusion rule 3 hide the effect?* Putting the 177 excluded moments back gives 0.498.

## Conclusion

In 10 scoreable dogs, speeding up or slowing down across the last three sound onsets did not
detectably predict, on average, whether a next sound within 10 s was of another type. The 95%
interval for the average AUC lies within the prespecified 0.40–0.60 margin. This does not cover tempo itself, silences,
sound durations or whether any sound follows; a small average effect, up to about 0.55, and effects
in single dogs remain possible.

**For the translator:** leave this timing cue out for now, and spend annotation effort on sound
labels rather than on precise onsets.

**One next discriminating test.** On new permitted recordings, ask whether sound *type* and order
predict the dog's next observable movement, coded from video with the sound off.

## Handoffs and track record

- Track: T-11; related work [D01 PR #3](https://github.com/lazarevtill/pets2human/pull/3) (same
  recordings, boundary detection). Plan commit `f40951b`;
  [PR #11](https://github.com/lazarevtill/pets2human/pull/11).
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles; a coordinating agent reviewed the plan and ran the score. Checker: a separate agent.
- Unresolved: no human has checked this, and there is no replication on new dogs.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
