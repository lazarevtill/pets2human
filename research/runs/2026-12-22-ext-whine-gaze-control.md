# Run: B01 · do dogs look longer toward the hidden speaker after whines than after a control sound, dog by dog?

- Status: **inconclusive; falsifier met**. Under the frozen rule the whine-over-control gaze effect
  is not reproduced dog by dog (Holm-adjusted p = 0.069), and the interval still allows the
  published size. Plan frozen in `20c546b`, scored once on 2026-12-22.
- Species and scope: dogs as listeners. One published playback study with 16 dogs, reanalyzed.
  This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branched from `49cad9a`, 2026-12-22.
  Python 3.13, numpy 2.4.6. Commands in [Reproduction](#reproduction).
- Dataset source, pinned version and permitted use: S1 Data of
  [Quervel-Chaumette and coauthors (2016)](https://doi.org/10.1371/journal.pone.0152920),
  `journal.pone.0152920.s001.xlsx`, 46,443 bytes, SHA-256
  `e748b9e3261a9a9332ce536c265b84ccd5bfa5671583995c0277f66c1e36acd7`
  ([file](https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0152920.s001)).
  Fetched on 2026-12-22 into a local cache outside Git. The article and its supporting
  information are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows analysis
  and adaptation with credit.
- Creator, collection and annotation credits: Mylène Quervel-Chaumette, Viola Faerber, Tamás Faragó,
  Sarah Marshall-Pescini and Friederike Range, Clever Dog Lab, Messerli Research Institute, Vienna.
  Experiments by VF and MQC; video coding by VF and MQC, blind to the stimulus. Changes: per-dog
  differences and aggregates computed; no values or rows copied.
- Exact input subset: sheet `Behavior` only, columns `ID`, `Conditions`, `Type`, `Session`,
  `Look_Speaker`, `Prox_fence` and `Stress_B`. Sheet `Cortisol` and the other behavior columns are
  not used. Non-commercial research. Public outputs: aggregates and original code only. The `ID`
  column holds 16 text labels; they are not published.
- Documented basis: CC BY 4.0 article license statement. The
  [T-19 audit](2026-12-21-dog-source-audit.md) marked this source's license criterion met and
  called it a near miss for a waiting test, because no behavior was recorded before the call.
  New source ID S77 (provisional; renumber if another PR takes it first).
- Labels and meaning: see [Labels](#labels). Situation labels are the stimulus the experimenters
  played. Outcomes are recipient behavior coded from video. Nothing here is an inferred intent.

## Question

In this study 16 dogs each heard three sounds, on three days at least two weeks apart: a whine
of their housemate dog ("familiar"), a whine of a size-matched other dog ("stranger"), and an
artificial control sound. Within each dog, is gaze toward the hidden speaker longer after whines
than after the control?

**Why the paper does not settle it.** The paper fit linear mixed models with session as a fixed
factor and reported F(1, 29) = 10.08, p = 0.003, β = 7.84 s (SE 2.47) for gaze. A mixed model
with 48 rows and model selection by AIC is not a dog-level test. This run uses one number per
dog and an exact test with no model fit, frozen before the values are opened.

**This is not a blind test.** The published model already points to the answer. The run can
check whether the effect holds dog by dog, how many dogs carry it, and whether it survives
session order and correction for three outcomes.

## Labels

From the paper's methods and Table 2, read before any value was opened.

| Column | Meaning | Kind |
| --- | --- | --- |
| `ID` | The subject dog. 16 dogs, one row per dog and condition | Group |
| `Conditions` | `Familiar`: whine of the subject's housemate, recorded weeks earlier during a 3-minute separation from its owner. `Stranger`: whine of another dog matched in size to the housemate. `Control`: computer-made harmonic tones, 0.7 ± 0.3 s each, with a pitch between the two whines and similar gaps | Situation (stimulus) |
| `Type` | `Whines` or `Artificial control sounds`; must agree with `Conditions` | Situation (stimulus) |
| `Session` | Order of that condition for that dog, 1 to 3. Orders were counterbalanced and randomly assigned | Design |
| `Look_Speaker` | Gaze toward the speaker during the playback phase: "the head of the dog is orientated towards the speaker hidden behind the center of the opaque fence". The paper calls it the mean duration of gazing to the speaker; units taken as seconds | Recipient behavior |
| `Prox_fence` | Time less than one body length from the opaque fence | Recipient behavior |
| `Stress_B` | Duration of lip licking, low posture with tail between the legs, yawning, scratching, shaking and whining | Recipient behavior |

Coders did not know the stimulus. Cohen's kappa was above 0.86 on 20% of videos. Each whine
stimulus was 30 s, cut from the recording to hold as many whine bouts as possible. Each dog's
control was made for that dog from the pitch of its two whines.

**Callers.** Each dog's familiar whine comes from its own housemate, so the 16 familiar callers
are distinct. Stranger whines came from the other housemates or from 3 dogs living alone. Neither
S1 Data nor Table 1 says which stranger each dog heard (Table 1 gives only the breed). So the
stranger callers cannot be dropped one at a time.

## Plan

**Unit and eligibility.** The dog. All 16 dogs, each with one row per condition and sessions
1, 2 and 3. The harness stops if any dog lacks a condition or a session, if `Type` and
`Conditions` disagree, or if the file digest differs. No exclusions.

**Split.** No model is trained or tuned, so nothing is held out for fitting. All 16 dogs are
scored once. A dog is the unit throughout; no dog contributes more than one difference to a test.

**Comparison and baseline.** For each dog, d = mean(familiar, stranger) − control. The baseline
is the same dog's response to its control sound. The control matches pitch range and timing but
is not a dog sound.

**Primary test.** For `Look_Speaker`, `Prox_fence` and `Stress_B`, on raw values:

- Estimate: mean d across dogs, with a dog bootstrap 95% interval (percentile, 10,000 resamples,
  seed 20261222). Also the median, the count of dogs above zero, and dz = mean d / SD of d.
- Test: exact two-sided sign-flip over all 2^16 = 65,536 patterns.
- Holm correction across the three outcomes at 0.05. Gaze is the primary outcome.

**Minimum detectable effect, set before scoring** (`--simulate`, synthetic data only, 2,000
studies per point, seed 20261222). The SD of d is taken from the paper: 2.47 × √16 ≈ 9.9 s.

| Differences | Level | False positives at dz = 0 | 80% power at dz | In seconds |
| --- | --- | --- | --- | --- |
| Normal | 0.05 | 4.8% | 0.75 | 7.4 |
| Normal | 0.05 / 3 (strictest Holm step) | 1.4% | **0.95** | **9.4** |
| t, 3 df | 0.05 | 6.0% | 0.70 | 6.9 |
| t, 3 df | 0.05 / 3 | 2.0% | 0.80 | 7.9 |

The published gaze effect is about dz = 7.84 / 9.9 ≈ 0.79. At the strictest Holm step this test
finds an effect that size about 68% of the time with normal differences. So a null result would
not contradict the paper by itself. The frozen detectable size is **9.4 s** (dz 0.95).

**Decision rule for gaze.**

- *Supported (reproduced dog by dog):* mean d > 0 and Holm-adjusted p ≤ 0.05.
- *Contradicted, reversed:* mean d < 0 and Holm-adjusted p ≤ 0.05.
- *Falsifier:* Holm-adjusted p > 0.05 means the whine-over-control gaze effect is **not
  reproduced** at the dog level. Then:
  - if the upper bootstrap limit is below 9.4 s: effects at or above the detectable size are
    excluded;
  - otherwise: inconclusive.
- Scope: "for these 16 dogs and these stimuli". The whine and the control differ in many ways
  besides distress (a real dog voice, harmonics, noise, natural pitch contour). A supported result
  says dogs look more toward a dog whine than toward this artificial sound. It does not say why.

**Forecast.** Gaze survives Holm. Fence proximity and stress behavior do not (the paper reports
p = 0.026 and p = 0.03, on transformed scales, with session in the model).

**Competing explanations and named checks**, reported whatever they show; none can turn the
verdict positive:

| Explanation | Prediction | Check |
| --- | --- | --- |
| Dogs look more toward a dog voice than toward the control | mean d > 0 | Primary test |
| Session order: dogs looked more in the last session, whatever they heard (paper: F(2, 29) = 6.42) | d shrinks after removing session means | 1. Session-centred: subtract each session's mean over all 48 rows from each value, then recompute d and its sign-flip p |
| The sign-flip test assumes d is symmetric under the null; with two whines against one control it need not be | design-based p differs | 2. Control slot: keep each dog's three session values fixed and let the control fall in any of the three sessions with probability 1/3. Exact two-sided p over 3^16 arrangements. This follows the random order assignment, though counterbalancing makes it approximate |
| Carry-over: a control heard first is novel; later ones are not | d differs by control position | 3. Split by control in session 1 or later: mean d, interval and exact p in each part |

Design counts read before freezing: the control was in session 1 for 6 dogs, session 2 for 4,
session 3 for 6. If the last session draws more gaze, this slightly favors the control.

**Exploratory, labelled as such:**

- familiar − stranger gaze, and each whine against control (sign-flip, interval);
- leave one dog out: range of mean d and the largest p. Dropping a familiar caller is dropping one
  dog; stranger callers cannot be identified;
- the detectable size again with the observed SD of d instead of the paper's.

**Seed, budget and stop.** Seed 20261222. One scoring run, under 10 minutes. No rerun to change a
result. The harness refuses a different file.

## Data already inspected

- The paper's text and Table 2 (behavior definitions), and Table 1's headings.
- Proposal stage: header rows only. Planner: license and file size.
- Before this commit: sheet names; the `Behavior` header; 48 rows; 16 distinct `ID`s; the levels
  and counts of `Conditions`, `Type` and `Session`; that each dog has each condition and session
  once; the condition-by-session counts and order counts; 8 male and 8 female dogs. For each
  outcome column: that all 48 cells are numbers and the count of distinct values (`Look_Speaker`
  38, `Prox_fence` 23, `Stress_B` 17). No outcome value, mean or difference was looked at.
- Sheet `Cortisol` has not been opened.

## Prior work

- The source paper reports the gaze, fence and stress effects above, and no familiarity effect
  on gaze (all p > 0.1).
- [Huber and coauthors (2017)](https://doi.org/10.1007/s10071-017-1092-8) (S33) played emotional
  dog and human sounds and non-emotional sounds to 53 dogs.
- [Kawaguchi and coauthors (2024)](https://doi.org/10.1037/com0000385) (S53) report longer looking
  after puppy whines than after adult dog sounds in an eye-tracking experiment.
- [Faragó and coauthors (2026)](https://doi.org/10.1007/s10071-026-02074-0) (S51) report stronger
  dishabituation to dog sounds than to human or chimpanzee sounds.

**Independence.** A different lab (Vienna, not Budapest; Faragó coauthored all three), call type
(whines) and outcome (gaze duration) from the project's S30 and S51 work. No earlier run in this project uses this source. Batch A and B work on
S01, S02 and S03; this run uses none of them.

## Reproduction

Python 3.13 with [numpy 2.4.6](../../experiments/whine_gaze_control_requirements.txt). Download
S1 Data from the link above and check its SHA-256; the script refuses any other file.

```
python -m experiments.whine_gaze_control --simulate        # power table above, about 3 minutes
python -m experiments.whine_gaze_control PATH/TO/journal.pone.0152920.s001.xlsx \
  > research/runs/2026-12-22-ext-whine-gaze-control.json  # scoring, under 2 seconds
python -m unittest tests.test_whine_gaze_control           # synthetic tests, no data
```

## Results

Scored once on 2026-12-22. All 16 dogs entered; none excluded. Aggregates are in
[the JSON](2026-12-22-ext-whine-gaze-control.json). d = mean of the two whines minus the control,
in seconds of the published column.

**Primary test** (exact sign-flip, 65,536 patterns; dog bootstrap 95% interval; Holm over three):

| Outcome | Mean d | Interval | Median d | Dogs above zero | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- |
| Gaze toward speaker (primary) | **+7.0 s** | **+1.4 to +12.9** | +5.7 | 11 of 16 | 0.035 | **0.069** |
| Near the fence | +5.6 s | +0.8 to +10.1 | +7.0 | 10 of 16 (4 at zero) | 0.043 | 0.069 |
| Stress behavior | +2.2 s | +0.8 to +3.8 | +0.35 | 10 of 16 (4 at zero) | 0.010 | 0.029 |

Condition means for gaze: familiar 26.3 s, stranger 23.5 s, control 18.0 s. Session means:
21.3, 18.7 and 27.8 s for sessions 1, 2 and 3.

**Verdict for gaze.** The falsifier is met: Holm-adjusted p = 0.069 > 0.05, so the effect is not
reproduced at the dog level under the frozen rule. The interval's upper limit, 12.9 s, is above
the frozen detectable size of 9.4 s, so the result is **inconclusive**, not contradicted. The
estimate, +7.0 s, is close to the published β of 7.8 s.

**Forecast.** Wrong in two of three places. Gaze did not survive Holm. Stress behavior did
(Holm p = 0.029). Fence proximity did not, as forecast.

**Named checks** (gaze; reported whatever they show; none changes the verdict):

| Check | Mean d | Interval | Dogs above zero | p |
| --- | --- | --- | --- | --- |
| 1. Session-centred | +7.7 s | +3.1 to +12.6 | 14 of 16 | 0.006 |
| 2. Control slot, exact over 3^16 | +7.0 s | | | 0.020 |
| 3a. Control in session 1 (6 dogs) | +10.6 s | +5.0 to +19.5 | 6 of 6 | 0.031 |
| 3b. Control in session 2 or 3 (10 dogs) | +4.8 s | −2.7 to +12.4 | 5 of 10 | 0.28 |

1. Removing the session means makes the effect clearer, not weaker. The control fell in
   session 3, the session with the most gaze, for 6 dogs. The SD of the session-centred d is
   9.9 s, the same as the SD derived from the paper's standard error. So the paper's model and
   this test agree once session is removed; the frozen primary did not remove it.
2. The design-based test gives p = 0.020 before correction, close to the sign-flip p. The
   sign-flip symmetry assumption does not drive the result.
3. The effect sits mostly in the 6 dogs that heard the control first. This split is tied to the
   session effect itself: a control in session 1 is compared with whines that include
   session 3. Session means alone predict about +2 s for the first group and −2 s for the
   second, so most of the gap between them is the session effect. The plan did not test the
   difference between the two parts, and 6 against 10 dogs is too few to separate novelty from
   session.

Fence proximity and stress, same checks: session-centred p = 0.062 and 0.006; control slot
p = 0.058 and 0.078 (all before correction).

**Exploratory** (decided in the plan, not tested for the verdict):

- Familiar minus stranger gaze: +2.8 s (−3.2 to +8.7), 9 of 16 above zero, p = 0.38.
- Familiar minus control: +8.4 s (+1.7 to +14.9), p = 0.033. Stranger minus control: +5.6 s
  (−0.5 to +12.1), p = 0.11.
- Leave one dog out: mean d from +5.3 to +8.4 s; the largest p is 0.069. No single dog carries
  the result. Stranger callers could not be dropped: the data do not say who they were.
- With the observed SD of d (12.1 s) instead of the paper's, the detectable size would be 11.5 s.
  The upper limit, 12.9 s, is above that too, so the verdict would not change.

**Self-check.** A second implementation in the same session (pure Python, its own XML reader,
brute-force sign flips, kept outside Git) reproduced the three primary means, sign-flip p values,
Holm p values and the session-centred p values exactly. This is a self-check by the same agent,
not an independent replay.

**Deviations from the plan.** None in the analysis. One correction to "Data already inspected":
the structure check before freezing also printed, for `Sex` and the five unused behavior columns,
the count of numeric cells and of distinct values. No values were shown.

## Evidence strength, limits and next test

**Evidence strength: weak.** One published study, 16 dogs, an answer partly foreseeable from
the paper. The direction agrees with the paper on all three outcomes. Whether gaze passes
depends on a choice made before scoring: raw values with Holm across three outcomes fail at
0.069; session-centred values pass (exploratory: Holm p = 0.017 if all three outcomes are
centred). The frozen rule keeps the verdict at inconclusive.

**Limits.**

- The control is an artificial tone sequence, not a dog sound. A gaze difference says dogs look
  more toward a dog whine than toward this tone. It does not say they hear distress.
- The stress column includes the subject's own whining, so part of the stress effect may be the
  dogs calling back. The column cannot be split.
- Stranger whines were shared between some dogs, and S1 Data does not say how. Shared stimuli
  make those dogs less than independent for the stranger condition.
- No behavior before the call was recorded. The control sound in the same dog is the only
  baseline.
- Units are taken as seconds from the paper's wording; the column is not labelled.
- Counterbalancing makes the control-slot test approximate.
- A reanalysis of the same table is not a replication on new dogs.

**One next discriminating test.** Run this frozen dog-level test, with session-centred values as
the primary, on a second published table in which other dogs heard a dog whine and a non-dog
control in a recorded order. [Huber and coauthors (2017)](https://doi.org/10.1007/s10071-017-1092-8)
is a candidate if its data are released under open terms. A session-centred p ≤ 0.05 there would
turn this into a repeated result; an interval below the detectable size would count against it.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01. Parent: the
  [listener reactions reanalysis](2026-12-21-dog-call-reactions.md). Plan commit `20c546b`,
  [PR #64](https://github.com/lazarevtill/pets2human/pull/64).
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  in all four roles for this pass, with role overlap. An independent checker agent reviews next.
- Output from each role and unresolved responsibility: steward: source, terms, digest, labels and
  the caller limit; analyst: [code](../../experiments/whine_gaze_control.py),
  [test](../../tests/test_whine_gaze_control.py) and [aggregates](2026-12-22-ext-whine-gaze-control.json);
  first checker: the self-check above. Unresolved: independent replay by the checker agent.
- Independent replay or self-check: self-check only, same agent, same table. No fresh-data
  replication.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md) (S77), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md):
  qualifies a published finding; no project discovery changed.
