# Run: C01 · does abstaining on low-confidence meows raise accuracy in unseen homes? (H3 pilot)

- Status: **blocked before scoring** (plan frozen in `b8ebcda`; nothing fitted or scored; see [Blocker](#blocker-and-exact-missing-input-2026-12-22))
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for food,
  isolation in an unfamiliar place). **A pilot on spent clips**: C01 and its follow-ups have scored these
  439 clips many times, so nothing here can confirm anything about cats or new homes
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; checker pending
- Date: 2026-12-22. Runtime: Python 3.13, [pinned packages](../../experiments/c01_requirements.txt)
- Command (to be written before scoring): `python -m experiments.c01_abstention WAV_DIR`
- Parent: [C01](2026-12-21-c01-household-handle-control.md); protocol [H3](../../docs/protocol.md)
- Related H3 work on dogs, opened after this plan: [#56](https://github.com/lazarevtill/pets2human/pull/56)
  (threshold set on random clips, blocked) and [#59](https://github.com/lazarevtill/pets2human/pull/59)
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
fixed-prediction dog-bootstrap intervals 1.34 to 1.42 times for held-out macro-F1 and 1.60 to 1.66 times for
a gap, which #47 reads as an upper bound. With 11 homes, two of them with 5 clips, an interval just above 0 under this rule is weaker evidence
than it looks. The decision rule stays as frozen. If the plan is scored, this limit is reported beside the
verdict.

## Handoffs and track record

- Track C01; parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit `b8ebcda`;
  [PR #34](https://github.com/lazarevtill/pets2human/pull/34) (draft).
- Track owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill, one agent in all three roles.
- Steward output: source and terms check, digest and counts. Analyst output: none yet, because scoring is
  blocked.
- Checker: a second Claude Code agent checked head `b8ebcda` on 2026-12-22. It was not blind: it read the
  plan and the PR body. It confirmed that the plan commit is the first commit and is unchanged, that the diff
  and the body publish no private data, and that the design follows H3 and C01's harness. It reran C01's
  admission on the local copy (439 admitted, 1 dropped, 21 cats, 11 homes, digest passed, 127 / 92 / 220)
  and checked the plan's per-home facts against committed records. All matched. It found no result to
  check, missing log, source and discovery rows, a status line that did not name the blocker, the two
  description errors and the bootstrap limit above, and a PR body that called this the first H3 pilot
  without linking #56 and #59. A follow-up commit by a further agent fixed the records, the status and the
  notes above. It did not change the plan, fit anything or score anything.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md)
  rows added with outcome "blocked before scoring"; to be updated in place with the result.
