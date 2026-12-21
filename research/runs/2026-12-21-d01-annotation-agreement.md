# Run: do two annotation passes agree on where a dog's pants start and end?

- Status: **contradicted within scope**: the first annotation pass does not reproduce the reviewed pants under
  D01's 100 ms rule
  (plan frozen in `303c410`, Amendment 1 in `ad7cf37`, reserved dogs scored once)
- Species and scope: dogs; S02 only; young dogs playing with a familiar person in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; a separate Claude agent independently rebuilt the test
- Date: 2026-12-21. Runtime: standard library only; identical output on Python 3.13 and 3.15.2
- [Aggregate output](2026-12-21-d01-annotation-agreement.json), SHA-256
  `420c31c7e2a38a0da492abeecdf76e604d6add7e21633034bd7c37a98209a8ad`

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

## Results · 2026-12-21

**The first annotation pass did not reproduce the expert-reviewed pants under D01's rule: it matched 221 of 857,
mean dog F1 0.25 (95% interval 0.18 to 0.31).** Most of the gap is not fine timing: 379 pants (44%) were cut or
joined differently, labelled as another sound, or missing from the first pass, and 257 (30%) had an edge moved by
more than 100 ms. This does not show how precise people *can* be (see Limits). The value stays between 0.23 and 0.27
whichever date is left out. By dog it runs from 0.00 to 0.41, so no dog reached 1/2.

**Disagreement alone does not explain D01's result.** The lower bound, 0.18, is far above the planned 0.04.
D01's better detector scored 0.004 on the same dogs, about 2% of what the first pass reached. The first pass has
a head start, because the reviewer left both edges untouched in 83 of the 221 matches. Without those, 138 of 857
pants (16%) still match, against 17 (2%) for the detector.

| Scoring rule (12 dogs, 22 sessions) | Mean dog F1 (95% interval) | Shifted copy |
| --- | --- | --- |
| **Both edges within 100 ms (primary)** | **0.25 (0.18 to 0.31)** | 0.00 |
| Start within 100 ms | 0.42 (0.32 to 0.50) | 0.03 |
| Both edges within 200 ms | 0.33 (0.24 to 0.42) | 0.01 |
| Start within 200 ms | 0.48 (0.37 to 0.57) | 0.06 |
| Both edges within 500 ms | 0.43 (0.33 to 0.52) | 0.04 |
| Start within 500 ms | 0.57 (0.45 to 0.66) | 0.16 |
| Both edges within 1 s | 0.51 (0.38 to 0.60) | 0.11 |
| Overlap at least half | 0.46 (0.34 to 0.52) | 0.06 |
| Shared pant time | 0.74 (0.70 to 0.79) | 0.40 |
| Shared time above the shifted copy (Amendment 1) | 0.56 (0.47 to 0.64) | 0 by definition |

**No scoring rule passed.** None of the nine reached 2/3 with a low shifted score, and the measure added in
Amendment 1 was **not confirmed** (0.56, needs 0.67).

**The rivals do not rescue agreement.** The best single clock offset per session gives 0.26 (0.19 to 0.32).
Joining pants less than 1 s apart gives 0.22 (0.16 to 0.28).

**What the reviewer changed** (reviewed pants, 857)

| Change | Pants | Share |
| --- | ---: | ---: |
| Same at 100 ms | 221 | 26% |
| One-to-one, but an edge moved more than 100 ms | 257 | 30% |
| Cut or joined differently | 169 | 20% |
| The first pass had another dog sound there | 113 | 13% |
| The first pass had no dog sound there | 97 | 11% |

- Edges are the smaller problem. Where the two passes marked the same single pant, 67% of starts and
  68% of ends were within 100 ms. The larger problem is what counts as one pant, and whether it is a pant.
- The unit differs most in one dog, where the first pass marked far more, shorter pants than the reviewer. That
  dog scores 0 at 100 ms, although the shared pant time is 0.84.
- In 83 pants the reviewer left both edges untouched. They make up 38% of the 221 matches.

### Checks

- **Self-check, second route.** A separate script read the archive with pandas, matched with SciPy's
  assignment solver, measured time on a 10 ms grid and resampled dates with NumPy. It gives the same
  221 of 857 matches, the same means (0.2496 at 100 ms, 0.5065 at 1 s, 0.736 and 0.556 for time) and an
  interval of 0.18 to 0.31. Same data and same agent, so this checks the arithmetic, not the finding.
- **Independent count.** A separate Claude agent got only the frozen plan and the two raw files, and wrote
  [its own code](../../experiments/pant_boundary_agreement_check/blind_check.py). It found the same 221 of 857 pairs, mean
  dog F1 0.2496 (0.1847 to 0.3064) and verdict, and the same scores for all nine rules. It saw no numbers, but recent commit
  titles in its session gave away the direction. This is a second implementation on the same tables, not new dogs.
  It counts 118 relabelled and 92 added pants instead of 113 and 97: five pants share a border with another sound and
  overlap it by less than a microsecond, which this harness treats as touching.
- **One incomplete session, found by that agent after scoring.** In one reserved session the reviewed layer stops 142 s before
  the recording ends, while the first pass goes on with 23 more pants. They count as unmatched here. Without them the mean is 0.26
  (0.19 to 0.32), and without the whole session 0.23 (0.17 to 0.29). The verdict holds. Whether the stop is
  deliberate is not documented.
- **After scoring, exploratory.** The two lowest dogs (0.00 and 0.02) were inspected for a file mix-up. The
  first is the dog with a different unit, above. In the second, 45 of 57 pants were cut, joined, relabelled or
  marked only by the reviewer. Without
  them the mean is 0.30, still far below 1/2.
- Eleven synthetic tests cover the matching, controls, change labels and verdict.

### Limits

- **A draft against its correction, not two judges.** The plan called low agreement informative because the
  reviewer started from the first pass, which pulls agreement up. It overlooked that mistakes in the draft pull it
  down. So this cannot tell a hard task from a weak draft, and two careful experts working separately could agree
  more or less than this.
- **The reviewed layer is not complete everywhere** (one session, above). Any run that reads silence there as "no dog sound" is
  affected in that session, including earlier runs in this repository. They were not recomputed.
- **Few people.** One reviewer and three first-pass annotators, one of whom made 15 of the 22 reserved sessions.
  Another team with a stricter definition of a bout could do better.
- The low result was expected from five explored dogs. The reserved dogs had been used by D01 and T-11 for
  other questions.
- One laboratory, young dogs, play only. Nothing here is about what a pant means.

### What this changes

- **For the next D01 test:** report the first pass on the same sessions beside any detector (the table above). It is
  a reference point, not a ceiling. Subtract a shifted copy when scoring by time.
- **Before that:** decide whether the unit is a single pant or a bout. The passes disagree on this more than on edges.
- **For the translator:** pant *time* is something these annotators roughly share. Exact pant *events* are not, so a
  feature that depends on counting pants or timing their edges inherits this disagreement.

**One next discriminating test.** The paper describes a second expert who annotated 20% of the recordings
independently, but those files are not in the release. If the authors share them, run this harness on
them against the reviewed layer. Agreement above 1/2 at 100 ms would show that
trained experts can meet the rule. Contacting the authors is the maintainer's decision.

## Reproduce

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
curl -fsSL --retry 5 --retry-all-errors "$base/04%20Annotations.zip/content" -o "$work/04"
curl -fsSL --retry 5 --retry-all-errors "$base/05%20Metadata.csv/content" -o "$work/05"
unzip -q "$work/04" -x '__MACOSX/*' '*.DS_Store' -d "$work/tables"
python3 -m unittest tests.test_pant_boundary_agreement
python3 -m experiments.pant_boundary_agreement "$work/05" "$work/tables" --score > "$work/result.json"
diff -u research/runs/2026-12-21-d01-annotation-agreement.json "$work/result.json"
```

Zenodo refuses some requests. If the retries fail, the same files are under
`https://zenodo.org/records/23806945/files/04%20Annotations.zip?download=1` and `.../05%20Metadata.csv?download=1`. The
MD5 values in the plan identify them, wherever they come from.

The independent count needs NumPy and SciPy and takes about a minute:

```sh
mkdir "$work/check" && cp "$work/04" "$work/check/annotations.zip" && cp "$work/05" "$work/check/metadata.csv"
python3 -I experiments/pant_boundary_agreement_check/blind_check.py "$work/check"
```

The main run takes a few seconds. The runner stops unless the tables match the pinned release. Hidden macOS files
from the archive count as a mismatch, hence the `-x`.

## Handoffs and track record

- **Track and PR:** D01, [PR #16](https://github.com/lazarevtill/pets2human/pull/16). Parent:
  [PR #3](https://github.com/lazarevtill/pets2human/pull/3). Plan `303c410`, draft opened after it, Amendment 1
  and harness `ad7cf37`, then one scoring pass.
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill was owner, data steward and analyst. Checker: a separate Claude agent
  that saw the plan and the raw tables, not the code or the numbers.
- **Open:** whether independent experts agree more or less, and which unit the project should use.
- **Records:** [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
