# Run: C01 · does abstaining on low-confidence meows raise accuracy in unseen homes? (H3 pilot)

- Status: **inconclusive** (pilot on spent clips). Plan frozen in `b8ebcda`, harness committed in `c4405ec` before scoring, scored once on 2026-12-22; see [Result](#result-scored-once-2026-12-22). Scoring was first [blocked](#blocker-and-exact-missing-input-2026-12-22), then [resumed](#scoring-delay-and-resumption-2026-12-22)
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for food,
  isolation in an unfamiliar place). **A pilot on spent clips**: C01 and its follow-ups have scored these
  439 clips many times, so nothing here can confirm anything about cats or new homes
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; result checked by a second Claude agent, not blind (see handoffs)
- Date: 2026-12-22. Runtime: Python 3.13, [pinned packages](../../experiments/c01_requirements.txt)
- Command (written in `c4405ec`, before scoring): `python -m experiments.c01_abstention WAV_DIR`; [aggregate output](2026-12-22-c01-abstention-pilot.json)
- Parent: [C01](2026-12-21-c01-household-handle-control.md); protocol [H3](../../docs/protocol.md)
- Related H3 work on dogs, opened after this plan: [#56](https://github.com/lazarevtill/pets2human/pull/56)
  (threshold set on random clips; blocked when this result was written, scored later the same day and
  reported a promise gap of +0.089 against whole-dog validation) and [#59](https://github.com/lazarevtill/pets2human/pull/59)
  (confidence for a breed left out, inconclusive). This is the first H3 pilot on cats, not on the project

## Plan, frozen before any confidence or probability was computed on real audio

**Question.** A translator that may say "not sure" could be more useful than one that always answers.
With C01's frozen meow pipeline and households held out, does keeping only the clips the model is most
confident about raise accuracy in the held-out home, compared with answering every clip? Does this work
better for the meow than for the background of the same clips?

**Claim under test (H3, pilot).** *With a confidence threshold chosen only on training homes for 50%
coverage, the meow model's accuracy on the clips it keeps in an unseen home is higher than its accuracy on
all clips of that home, and this gain is larger than the same gain for the background-only model.*

**Why it matters.** H3 says abstention helps under shift. In C01 both arms were less accurate in held-out
homes than always answering "isolation". If the model's confidence still marks its correct answers, a
translator could answer less often but more reliably. If confidence does not transfer to new homes, or
transfers equally from background alone, abstention is no fix for this pipeline.

**Source and terms.** CatMeows 1.0.2 ([S03](../../SOURCES.md#s03-catmeows)), [10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297),
`dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`), by Luca Andrea Ludovico, Giorgio Presti, Simona Cannas,
Monica Battini and Silvana Mattiello. The Zenodo record states CC BY-NC 4.0 for non-commercial scientific
research; this run follows it. Local, non-commercial model fitting; only aggregate counts and scores will be
published. No audio, file name, cat, owner or session code, feature, prediction or model.

**Eligibility.** C01's admission, unchanged and checked by C01's digest: 440 WAVs, the one mis-coded
duplicate dropped, **439 clips, 21 cats, 11 homes** (checked before this plan: the digest passes). Homes are
numbered H01–H11 as in C01 (by size). Per C01's published counts, one home (H08) has a single situation and
three (H03, H07, H11) have two.

**Split.** Outer leave-one-home-out, 11 folds. Inside each outer fold, an inner leave-one-home-out over the
10 training homes (10 inner fits on 9 homes each) gives an out-of-fold confidence for every training clip.
The threshold is set from those inner confidences only. Then the model is refitted on all 10 training homes
and applied once to the held-out home. The held-out home never touches scaling, fitting or the threshold.

**Arms, features and classifier.** Exactly C01's, no tuning.

- *Meow (primary):* C01's vocal core features with log duration (27 values).
- *Handles (control):* C01's outer 0.4 s handles (26 values).
- *Meow with each cat's mean removed (secondary):* as in [#24 Amendment 1](2026-12-21-c01-homes-needed.md):
  each cat's mean over that cat's own clips, label-free, is subtracted from its meow features. Each cat lives in
  one home, so the held-out cat's mean uses only clips of the held-out home.
- *Classifier:* features standardized on the fit's training homes; multinomial logistic regression, L2,
  C = 1, class weights balanced, `tol=1e-8`, `max_iter=20000`.
- *Confidence:* the largest of the three predicted class probabilities. *Forced answer:* the most probable
  class (identical to C01's prediction).

**Threshold.** *t* = the (1 − target) empirical quantile (NumPy's default linear interpolation) of the inner
out-of-fold confidences of the 10 training homes. A held-out clip is kept if its confidence ≥ *t*.
Primary target coverage 50%; secondary 70%.

**Integrity check before any confidence statistic.** The refitted outer models must reproduce C01's published
per-home correct counts for the meow and handles arms, and the centred meow must reproduce #24's pooled macro-F1
0.455 (to three decimals). If not, stop without reporting gains.

**Primary metric.** For each held-out home: gain = selective accuracy (on kept clips) − forced accuracy (on all
clips). A home with no kept clips counts as gain 0 and is reported. Homes count equally: mean gain over 11 homes.
**Uncertainty:** 95% percentile interval from 10,000 bootstrap resamples of the 11 homes, predictions and
thresholds fixed, seed 20261221. The same draws give the paired interval of meow gain − handles gain.

**Decision rule** (primary target 50%)

- *Supported in the pilot:* the meow gain interval lies above 0, **and** the meow − handles interval lies above
  0, **and** the meow arm's mean coverage over homes is within 10 points of 50% (0.40 to 0.60).
- *Contradicted for this pipeline (falsifier):* the meow gain interval's upper end is ≤ 0, **or** the meow −
  handles interval's upper end is < 0.
- *Inconclusive:* anything else.

**Also reported, whatever they show; they cannot change the verdict**

1. The same metrics at 70% target coverage.
2. Achieved coverage against target, per arm: mean over homes, pooled, and per home; homes with no kept clips.
3. Coverage per recorded situation (pooled over homes), to see whether abstention keeps mostly one situation.
4. Selective balanced accuracy (mean recall over situations among kept clips, pooled over homes) beside forced
   balanced accuracy. A situation with no kept clip is named and left out of the mean.
5. Homes with only one situation, and their gains.
6. Gains and intervals for the centred meow, and centred meow − handles.
7. Per-home counts: clips, kept, forced correct, kept correct, per arm and target.
8. The range of thresholds over the 11 outer folds, per arm and target.

**Rival explanations and how they would show**

| Explanation | What it predicts |
| --- | --- |
| Confidence marks correct meow answers in new homes | Meow gain above 0 and above the handles gain |
| Confidence reflects room or recorder, not the meow | Handles gain as large as the meow gain |
| Confidence does not transfer to new homes | Gains near 0 or negative; coverage far from target |
| Abstention just keeps the easiest situation | Per-situation coverage uneven; balanced accuracy not raised |
| Tiny or one-situation homes drive the mean | Gains concentrated in homes with 5 clips or one situation (reported per home) |

**Seed, budget and stop.** No random step except the bootstrap (seed 20261221). 3 arms × 11 outer folds × 11
fits = 363 logistic fits; one process, a few minutes. **Score once.** No other threshold rule, target, feature
or classifier will be tried. Anything decided after seeing results will be labelled exploratory. Stop after the
listed checks.

**Data already inspected before freezing (honest list)**

- C01's published record and aggregate output: pooled macro-F1, confusions, accuracy, and the per-home support
  and forced correct counts for both arms. So **the forced half of each home's gain is already known**; only
  confidences and thresholds are new.
- #24's published per-home counts for the centred version, and the open #28 summary (centred meow 0.455,
  handles 0.407 against a composition null).
- From the local data, before this plan: the admission digest, 439 clips, 21 cats, 11 homes, situation counts
  (127 / 92 / 220) and the number of situations per home. No feature, probability or confidence has been
  computed by this run. As far as I know, no confidence values from this pipeline were ever published.

**Known limits before scoring.** Eleven homes, one with 43% of clips, two with 5 clips. Equal home weights give
tiny homes the same say as large ones. All three situations appear in training, so this pilot does not test
abstention on an unrepresented situation, which H3 and T-18's K2 ask for. A confirmatory test (K2) still needs
**at least 16 new homes** with three or more recorded situations, so one can be kept back.

## Notes added after the plan commit, before any score

The plan above is unchanged. These notes change no arm, metric, threshold or decision rule.

### Blocker and exact missing input (2026-12-22)

*Resolved later the same day; see [Scoring delay and resumption](#scoring-delay-and-resumption-2026-12-22). Kept as written.*

Nothing was scored. No harness is committed, no feature was computed, no model was fitted, and no
confidence or probability exists. Only the plan, the data check and the counts in it exist.

- *What happened:* writing `experiments/c01_abstention.py`, C01's logistic fits and held-out class
  probabilities, was denied by the local ml-pipeline training guard. The git-ignored pipeline file in this
  worktree holds the three gate lines the run's orchestrator supplied, word for word. The guard's negation
  filter matches the word "waiting" in them ("without waiting"), so it reads every gate as not approved.
  On 2026-12-22 the agent fixing the check re-created the file and passed it to the guard's own gate reader. It
  returned no gate and no override approved, and the guard's decision function denies both fitting and
  scoring. Same cause as [#33](https://github.com/lazarevtill/pets2human/pull/33),
  [#37](https://github.com/lazarevtill/pets2human/pull/37) and
  [#56](https://github.com/lazarevtill/pets2human/pull/56). The guard was not switched off, the user's
  words were not reworded, and no fitting call was disguised.
- *Exact missing input:* a training-gate entry for this worktree that the guard accepts (Gates A, B and C,
  or the matching overrides), recorded by the user. Alternatively, the user runs the scoring step.
- *Already satisfied:* CatMeows 1.0.2 passes C01's digest: 440 files, 439 admitted, 1 dropped, 21 cats,
  11 homes, situations 127 / 92 / 220. The CC BY-NC 4.0 record allows this local, non-commercial use with
  credit.
- *Next owner:* @lazarevtill (gate entry). Then the analyst writes the harness and scores once under this
  unchanged plan.

### Corrections to the plan's descriptions (design unchanged)

1. *Secondary centred arm.* #24 Amendment 1 removed each cat's mean in **both** arms, meow and handles.
   This plan centres the meow only and compares it with the **uncentred** handles arm. So "centred meow −
   handles" mixes the effect of centring with the meow-versus-background contrast and does not match its
   precedent. The frozen comparison stays as written. A centred-handles comparison, if ever added, is
   exploratory. The arm is secondary and cannot change the verdict.
2. *Data already inspected.* In "#28 summary (centred meow 0.455, handles 0.407)", 0.407 is the pooled
   macro-F1 of the **centred** handles arm ([#24's output](2026-12-21-c01-cat-mean-removed.json)). The
   uncentred handles arm this plan uses scored 0.394 in C01. Both numbers were seen before the plan.

### Known limit not listed in the plan

The 10,000-draw home bootstrap holds predictions and thresholds fixed. It does not refit the models or
re-pick the thresholds, so its intervals are probably too narrow. C01 noted that its intervals hold fitted
models fixed. On dogs, [#47](https://github.com/lazarevtill/pets2human/pull/47) found that refitting widened
fixed-prediction dog-bootstrap intervals 1.34 to 1.42 times for held-out macro-F1 and 1.60 to 2.08 times for
a gap, depending on which fixed fold draw the refit width is divided by (mean ratio about 1.81). #47 says the
factor is not a bound in either direction. With 11 homes, two of them with 5 clips, an interval just above 0 under this rule is weaker evidence
than it looks. The decision rule stays as frozen. If the plan is scored, this limit is reported beside the
verdict.

*Corrected after the result check (2026-12-22):* this note first gave the gap factor as 1.60 to 1.66 and
said #47 read it as an upper bound. That matched #47 when the note was written (`896ed89`), but #47 withdrew
the "upper bound" reading about 8 minutes later, before this pilot was scored. The text above now follows #47's
current numbers.

### Scoring delay and resumption (2026-12-22)

Scoring was delayed because the training guard refused the orchestrator's first override wording. The word
"waiting" in those gate lines made the guard read every gate as not approved. The plan was not the cause. The
user's decision to run this research automatically was then recorded in the git-ignored pipeline file in
wording the guard accepts. The guard was not switched off or worked around. A second runner agent, Claude
Code (Opus 5.5), resumed the work on 2026-12-22. It first confirmed that nothing had been scored: the branch
held only the plan commit and the record commit, with no harness and no output. It then wrote the harness
exactly as frozen, committed it with synthetic tests in `c4405ec`, and scored once. **The plan text above is
unchanged.**

## Result (scored once, 2026-12-22)

**Verdict under the frozen rule: inconclusive.** At the 50% target, the meow gain interval and the meow −
handles interval both lie above 0. But the meow arm kept on average **38.8%** of each held-out home's clips,
below the rule's floor of 40%. So the result is not "supported". The falsifier did not fire either.

*Integrity check (before any confidence statistic): passed.* The refitted outer models reproduced C01's
published correct counts in all 11 homes for both the meow and the handles arm. The centred meow scored a
pooled macro-F1 of 0.4554 (#24: 0.455).

Target 50%, homes weighted equally. Intervals are 95% home-bootstrap intervals (10,000 draws, seed 20261221)
with predictions and thresholds held fixed, so they are probably too narrow (see the limit above).

| Arm | Mean gain, selective − forced accuracy | Coverage: mean over homes (pooled) | Pooled accuracy, forced → kept | Balanced accuracy, forced → kept | Thresholds over 11 folds |
| --- | --- | --- | --- | --- | --- |
| Meow (primary) | **0.193** (0.085 to 0.311) | **0.388** (0.412) | 0.385 → 0.486 (88 of 181) | 0.390 → 0.482 | 0.703 to 0.790 |
| Handles (control) | 0.018 (−0.076 to 0.113) | 0.446 (0.433) | 0.415 → 0.458 (87 of 190) | 0.407 → 0.425 | 0.596 to 0.657 |
| Centred meow (secondary) | 0.131 (0.050 to 0.217) | 0.429 (0.403) | 0.469 → 0.571 (101 of 177) | 0.471 → 0.583 | 0.605 to 0.683 |

Paired over the same draws: **meow − handles 0.175 (0.019 to 0.340)**; centred meow − handles 0.113 (−0.007
to 0.230). No home lost all its clips in any arm, and no situation lost all its kept clips.

*Target 70% (secondary).* Meow gain 0.066 (−0.003 to 0.137), mean coverage 0.635; handles 0.031 (−0.026 to
0.090), 0.652; centred meow 0.080 (0.026 to 0.135), 0.615. Meow − handles 0.035 (−0.066 to 0.136); centred
meow − handles 0.049 (−0.037 to 0.133). At this target no difference between the meow and the background was
detected; the meow − handles interval includes 0 but is wide, so this is not evidence that they are equal.

**Rival explanations, as planned**

| Explanation | What the run showed |
| --- | --- |
| Confidence marks correct meow answers in new homes | Partly, at 50%: meow gain 0.193, background gain 0.018, paired difference above 0 under the fixed-model bootstrap, but not if #47's dog refit factors carry over (see exploratory notes). Not shown at 70% |
| Confidence reflects room or recorder, not the meow | Not supported at 50%: the background's own abstention gained almost nothing. At 70% no difference was detected (meow − handles −0.066 to 0.136) |
| Confidence does not transfer to new homes | Partly: every arm under-covered at 50% (meow 0.388 of a 0.50 target). Coverage per home ranged from 6 of 54 clips (H02) to 11 of 14 (H09) for the meow, so a training-home threshold does not give a predictable answer rate in a new home |
| Abstention just keeps the easiest situation | Not supported: the meow kept 42% of brushing, 48% of food and 38% of isolation clips, and balanced accuracy rose with accuracy |
| Tiny or one-situation homes drive the mean | Partly: 9 of 11 homes gained for the meow, but the largest home (H01, 43% of clips) gained −0.002. The two 5-clip homes gave 0.6 (1 kept clip) and 0.1 (2 kept). The one-situation home H08 gained 0.136 (meow), 0.217 (handles), 0.105 (centred) |

Per-home counts for every arm and target (clips, kept, forced correct, kept correct, gain) are in the
[JSON](2026-12-22-c01-abstention-pilot.json).

**Exploratory, decided after seeing results; none of this changes the verdict**

- Without the two 5-clip homes, mean gains at 50% are 0.158 (meow) and 0.033 (handles).
- Constant "isolation" answer. On the same kept clips, isolation was 84 of 181, so a constant "isolation"
  answer would score 0.464 there; the meow's selective accuracy (0.486) is 0.022 above it. On all clips that
  constant answer scores 0.501 (220 of 439). The two numbers cover different clips: the meow beats the constant
  answer on the clips it keeps, but answering only those clips is still less accurate than the constant
  answer on every clip.
- Widening by #47's dog refit factors (corrected after the result check). #47 gives no bound: refitting
  widened its gap intervals 1.60 to 2.08 times (mean ratio about 1.81) and its held-out macro-F1 intervals
  1.34 to 1.42 times. Each per-home gain is itself a difference, so the gap factors are the closer analogue.
  Widening each interval's lower half by 1.60 to 2.08 puts the meow − handles lower end at −0.074 to −0.149
  and the meow gain's lower end at 0.021 to −0.031 (−0.002 at 1.81). Even at the held-out factors (1.34 to
  1.42) the meow − handles lower end is −0.034 to −0.046. So under #47's numbers neither interval stays
  clearly above 0. These factors were measured on dogs with another model, not here. An earlier version of this
  bullet used 1.34 to 1.66 as if it were a cap and said the meow gain's lower end stayed above 0; that
  does not hold at #47's current gap factors.

**Conclusion, no stronger than the evidence.** On these spent CatMeows clips, under a bootstrap that holds
models and thresholds fixed, keeping the meow model's most confident answers raised its accuracy in held-out
homes (gain 0.193, 0.085 to 0.311), and more than the same rule on the background (difference 0.175, 0.019 to
0.340). Both intervals are probably too narrow: if #47's dog refit factors for a gap carried over, neither would
stay clearly above 0. So this is a weak hint that confidence marks correct meow answers, not a robust one. A
threshold set on training homes also kept too few clips in new homes, with very uneven coverage between homes.
Exploratory: on the clips it kept, the meow model beat a constant "isolation" answer on those same clips (0.486
against 0.464), but not that constant answer's accuracy on all clips (0.501). Labels are recorded situations,
not intent and not a translation.

**Limits.** Spent clips: C01 and its follow-ups scored them many times. Eleven homes, one with 43% of clips
and two with 5 clips, weighted equally. The bootstrap holds predictions and thresholds fixed. All three
situations appear in training, so abstention on an unrepresented situation is not tested. The secondary
centred comparison uses uncentred handles (see the correction above).

**One next discriminating test.** T-18's K2 on new homes: fit the frozen meow and handles pipelines and this
threshold rule on all 11 CatMeows homes, freeze the thresholds, and apply them once to at least 16 new homes
that each have three recorded situations. Supported only if the meow arm's coverage lands within 10 points
of target and the meow gain beats the handles gain over a bootstrap of the new homes. Under-coverage or a
tie with the background would end this line.

**Reproduce**

```sh
python -m pip install -r experiments/c01_requirements.txt
python -m unittest tests.test_c01_abstention
python -m experiments.c01_abstention WAV_DIR > research/runs/2026-12-22-c01-abstention-pilot.json
```

`WAV_DIR` is the unzipped CatMeows 1.0.2 `dataset.zip`; C01's admission refuses any other content. One
process, 363 logistic fits (3 arms × 11 outer folds × 11 fits), 1 min 50 s on the run machine. The scoring
command was run once, with `-I` and the repository on the path. The tests use synthetic features only.

**Sources and permission.** CatMeows 1.0.2 ([S03](../../SOURCES.md#s03-catmeows)) by Luca Andrea Ludovico,
Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello, [Zenodo record](https://doi.org/10.5281/zenodo.4008297),
`dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`); [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20).
The Zenodo record states [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); the paper mentions
CC BY 4.0, and this run follows the narrower NC terms. Subset: the 439 clips C01 admits; `extras.zip` was not
used. Actions: local, non-commercial reading, cutting into C01's meow and handle segments, feature
extraction and logistic fitting. Published: aggregate counts, scores, thresholds and intervals per numbered
home, and original code. Not published: audio, file names, cat, owner or session codes, features,
per-clip predictions or confidences, and models. Gap: none known for this use.

## Handoffs and track record

- Track C01; parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit `b8ebcda`;
  harness commit `c4405ec`; [PR #34](https://github.com/lazarevtill/pets2human/pull/34).
- Track owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill, one agent in all three roles
  per runner. The first runner froze the plan; a second runner resumed on 2026-12-22 and scored it.
- Steward output: source and terms check, digest and counts (first runner); the same admission rerun before
  scoring by the second runner (439 admitted, 1 dropped, 21 cats, 11 homes, digest passed, 127 / 92 / 220).
  Analyst output (second runner): the harness, five synthetic tests, one scoring run and the
  [aggregate JSON](2026-12-22-c01-abstention-pilot.json). The integrity check reproduced C01's and #24's
  forced results before any confidence statistic. At `aa473bf` this was a self-check; the replay by the result
  checker below came later.
- Checker of the result: a second Claude Code agent checked head `aa473bf` on 2026-12-22. It was not blind:
  it read the record, the PR body and the cross-referenced PRs. It confirmed the commit order (plan alone first,
  harness and tests before scoring, `experiments/` unchanged after `c4405ec`), that the frozen plan body is
  byte-identical, and that the diff and PR body hold none of the 261 local cat, owner and session tokens and no
  file names, paths, features, predictions or models. It checked the design against the plan (thresholds from
  inner folds only, real handles control, C01's classifier, paired bootstrap with the frozen seed, integrity
  check first, all eight "also reported" items). It replayed the scoring with the guard's accepted gate file on
  the local CatMeows copy: the output was byte-identical to the committed JSON and the integrity check passed.
  All 21 test modules passed and the link checker found 0 broken links. The verdict follows the frozen rule.
  It found one major issue: the record cited #47's widening factors as an upper bound after #47 had withdrawn
  that reading, and an exploratory bullet used that cap to say the meow gain's lower end stayed above 0, which
  fails at #47's current gap factors (1.60 to 2.08). Minor: two balanced accuracies rounded twice (0.483 and
  0.426, now 0.482 and 0.425), a constant-"isolation" comparison across different clip sets shown without its
  exploratory label in LOG and the discovery review, "did not differ" and "tied" at 70% where only no
  difference was detected, and #56 described as blocked after it had scored.
- Fix after the result check (2026-12-22, a further agent): corrected the #47 note and the widening bullet, and
  toned down the conclusion, rival table, log and discovery rows to match; fixed the two roundings; labelled the
  "isolation" comparison exploratory and gave both clip sets; reworded the 70% statements; updated the #56
  description. No plan text, code, output or verdict changed, and nothing was refitted or rescored.
- Plan checker: a second Claude Code agent checked head `b8ebcda` on 2026-12-22. It was not blind: it read the
  plan and the PR body. It confirmed that the plan commit is the first commit and is unchanged, that the diff
  and the body publish no private data, and that the design follows H3 and C01's harness. It reran C01's
  admission on the local copy (439 admitted, 1 dropped, 21 cats, 11 homes, digest passed, 127 / 92 / 220)
  and checked the plan's per-home facts against committed records. All matched. It found no result to
  check, missing log, source and discovery rows, a status line that did not name the blocker, the two
  description errors and the bootstrap limit above, and a PR body that called this the first H3 pilot
  without linking #56 and #59. A follow-up commit by a further agent fixed the records, the status and the
  notes above. It did not change the plan, fit anything or score anything.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md)
  rows for this PR, first added as "blocked before scoring", then updated in place with the inconclusive
  result and again after the result check. No discovery changed; the README is unchanged.
