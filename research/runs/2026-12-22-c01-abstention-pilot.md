# Run: C01 · does abstaining on low-confidence meows raise accuracy in unseen homes? (H3 pilot)

- Status: **proposed** (plan only; nothing scored)
- Species and scope: cats; CatMeows only; three recorded situations (brushing, waiting for food,
  isolation in an unfamiliar place). **A pilot on spent clips**: C01 and its follow-ups have scored these
  439 clips many times, so nothing here can confirm anything about cats or new homes
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; checker pending
- Date: 2026-12-22. Runtime: Python 3.13, [pinned packages](../../experiments/c01_requirements.txt)
- Command (to be written before scoring): `python -m experiments.c01_abstention WAV_DIR`
- Parent: [C01](2026-12-21-c01-household-handle-control.md); protocol [H3](../../docs/protocol.md)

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

## Handoffs and track record

- Track C01; parent [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit: this commit; PR: to be opened as a draft.
- Track owner, data steward and analyst: Claude Code (Opus 5.5) for @lazarevtill, one agent in all three roles.
  Checker: pending.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md) to be updated with the result.
