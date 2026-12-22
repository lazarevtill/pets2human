# Run: DogSpeak · does an abstention threshold picked on a random clip split overpromise on unheard dogs?

- Status: **scored once on 2026-12-22, supported within scope**;
  [plan](#plan-frozen-before-any-model-was-fitted) frozen at `8b81ce6`; scoring first blocked
  ([blocker](#blocker-2026-12-22-the-training-guard-refused-the-scoring-code)), then resumed and
  scored at `7ef2b31` ([result](#result-2026-12-22-scored-once-after-the-resume)); replayed
  byte-identically by a second Claude agent, not blind ([check](#independent-check-2026-12-22))
- Species and scope: dogs; DogSpeak only, the 2,520 clips and 126 dogs of
  [T-6](2026-12-21-dogspeak-split-inflation.md). Breed is dataset metadata used as a stand-in
  label for a translator's output. It is not a situation, a meaning or an intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; checker pending
- Repository commit, runtime version, date, command: this plan commit; Python 3.13, numpy
  2.3.5, scikit-learn 1.7.2; 2026-12-22;
  `python -I experiments/h3_threshold_promise.py DIR` (to be written after this commit)
- Note added 2026-12-22, after scoring: since `7ef2b31` the command takes a step. The scored
  command is `python -I experiments/h3_threshold_promise.py score DIR`; see
  [Reproduce](#result-2026-12-22-scored-once-after-the-resume)
- Dataset source, pinned version and permitted use: S01
  [DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset), revision
  `34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`,
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Local, non-commercial
  analysis and training under the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse)
- Creator, collection and annotation credits: Lekhak, Wang, Dang and Zhu, the DogSpeak
  authors, and their [paper](https://doi.org/10.1145/3746027.3758298) (S12). The clips
  were cut from other people's YouTube and TikTok videos. **The published sources do not document
  permission from the video owners**; this gap stays open
- Exact input subset, intended actions, commercial status, consent and limits on public
  outputs: the 3,344 clips T-6 downloaded, checked against T-6's pinned candidate digest, of
  which T-6's admission rule keeps 2,520. Audio is read locally, reduced to T-6's 41 summary
  numbers per clip and used to fit local, non-commercial classifiers. Only aggregate counts,
  scores and intervals are published: no audio, features, predictions, models, file names or
  dog IDs
- Labels and meaning: breed as listed in the authors' metadata, one label per dog

## Plan, frozen before any model was fitted

**Question.** A translator that may say "not sure" needs a confidence threshold, and its
builder will promise users an accuracy for the answers it does give. If that threshold and
promise are set on validation clips drawn at random from the training dogs, do they overstate
the accuracy delivered on dogs the model never heard, compared with a threshold and promise set
on validation dogs held out whole?

**Why this matters for the translator goal.** [T-6](2026-12-21-dogspeak-split-inflation.md)
showed that a random clip split overstates breed recognition on unheard dogs. Protocol
[H3](../../docs/protocol.md) asks that abstention thresholds be set on a held-out validation
set. This tests whether *how* that validation set is held out matters for the promise a
system makes. Nothing here measures what a bark means.

**Competing explanations and predictions**

| Explanation | Promise gap, random validation (R) | Promise gap, dog validation (D) | R minus D |
| --- | --- | --- | --- |
| Clips from heard dogs make the model overconfident and overaccurate, so a random validation set overpromises | well above 0 | near 0 | ≥ 0.05 |
| Confidence ranks clips equally well on heard and unheard dogs; the validation design does not matter | near 0 or equal to D | near 0 | near 0 |

**Eligibility.** T-6's admission, unchanged (`dogspeak_split_audit.admit`): dogs with at
least 20 usable clips, 20 clips per dog. Recounted on 2026-12-22 before this plan: 126 dogs,
2,520 clips; dogs (female / male): chihuahua 9 / 11, German shepherd 9 / 17, husky 16 / 8,
pitbull 13 / 12, shiba inu 14 / 17. This matches T-6.

**Features and classifier.** T-6's, unchanged: `dogspeak_split_audit.features` (mean and SD of
20 mel cepstra plus log duration, 41 numbers); standardize on the fitting clips; multinomial
logistic regression, L2, C = 1, balanced class weights, `max_iter = 5000`. Confidence of a clip
= its largest class probability; its answer = the class with that probability.

**Outer split (test dogs).** Five dog folds balanced over the ten breed × sex cells
(`dogspeak_split_audit.dog_folds`), 20 draws. Draw *k* (0–19) uses
`numpy.random.default_rng(20261221 + k)`: first the outer folds, then, for outer folds 0 to 4
in order, arm R's and then arm D's validation set. Every dog is a test dog once per draw.

**Inner validation arms**, built inside each outer training set (about 101 dogs):

- **R, random clips.** Four of each training dog's 20 clips, chosen at random, are validation
  clips (20%). The model is fitted on the other 16 clips of every training dog.
- **D, whole dogs.** Within each breed, in sorted breed order, `round(0.2 × n)` of that breed's
  n training dogs are drawn at random as validation dogs (about 20 dogs). The model is fitted
  on all 20 clips of the remaining training dogs.

Both arms fit on about 1,600 clips. Neither arm ever sees a test dog.

**Threshold and promise.** Threshold = median confidence of the arm's validation clips
(target coverage 50%). A clip is answered when its confidence is at or above the threshold.
Promise = accuracy over the answered validation clips. The fitted model and the threshold are
then applied unchanged to all clips of the outer test dogs.

**Metrics on test dogs, per draw, fold and arm.** Realized coverage (share answered);
realized selective accuracy (accuracy over answered clips); promise gap = promise − realized
selective accuracy; forced accuracy (accuracy over all clips, no abstention). Each is averaged
over the 100 draw × fold pairs. A fold that answers no test clip has no selective accuracy and
is left out of that mean; the number of such cases is reported.

**Primary metric.** Δ = mean gap(R) − mean gap(D). Uncertainty: 95% percentile interval from
10,000 resamples of the 126 test dogs within breed (multinomial, seed 20261221, as in T-6).
A dog drawn *m* times counts *m* times in its fold, with the same dog weights in every draw,
fold and arm. Fitted models, thresholds and promises stay fixed; only the test dogs are
resampled.

**Decision rule**

- *Supported within scope:* Δ ≥ 0.05 **and** the interval's lower end is above 0.
- *Contradicted (falsifier):* the interval's upper end is below 0.03.
- *Inconclusive:* anything else.

**Also reported, whatever they show; none changes the verdict**

1. **H3 proper:** realized selective accuracy of D minus forced accuracy of the same D models on
   the same test dogs, with the dog interval. The same for R.
2. **Coverage error:** mean |realized coverage − 0.5| per arm, and mean signed realized
   coverage, with dog intervals.
3. Per arm: promise, realized selective accuracy, gap, forced accuracy, validation forced
   accuracy and threshold; means and the range of per-draw means over the 20 draws.
4. Δ per draw (mean over folds): its range and the number of draws with Δ > 0.
5. A self-check inside the run: the resampling code with unit weights must reproduce the
   directly computed fold metrics.

**Rival explanations kept open.** (a) The arms fit on different dogs: R on all ~101 training
dogs with 16 clips each, D on ~81 dogs with 20 clips each. If their realized accuracies differ,
part of Δ comes from the models, not the validation design; check 3 shows this. (b) D's promise
rests on about 20 validation dogs per fold, 3 to 5 per breed, so it is noisy; the dog interval
holds promises fixed and omits that variation (the question PR
[#47](https://github.com/lazarevtill/pets2human/pull/47) asks for T-6). (c) One dog is one
channel (T-6), so overconfidence on heard dogs may be channel recognition, not voice. (d) Some
labels are wrong (T-6 release audit). (e) Breed is weak on unheard dogs (T-6: macro-F1 0.431),
so all accuracies are low and gaps may be compressed.

**Data already inspected before freezing.** T-6's published results: macro-F1 per arm,
per-class F1, the confusion matrix and the release audit. This run's eligibility recount
above (counts by breed and sex, durations 0.21 / 1.02 / 20.99 s, drops: 164 too short, 12
repeated PCM, 4 dogs left short), identical to T-6. No class probability, confidence or
threshold from any model on these clips has been seen by this run or reported by T-6. Titles
of other open DogSpeak drafts (#47, #48, #49, #52, #55) and the cat abstention plan
[#34](https://github.com/lazarevtill/pets2human/pull/34) are known; none reports confidences.

**Known limits before scoring.** One dataset, five breeds, dogs with at least 20 clips. The
50% coverage target is fixed, not swept. Accuracy, not macro-F1, is the selective metric, so
class balance among answered clips is not controlled.

**Budget and stop.** One scoring run: 200 fits, at most 2 processes, about 15 minutes. A
crash before any score is printed may be fixed and rerun, and the fix recorded. Nothing is
changed after scores are seen; anything decided later is labelled exploratory.

## Blocker, 2026-12-22: the training guard refused the scoring code

The plan above is unchanged. The analyst wrote the git-ignored `ml_pipeline/PIPELINE.md` with
the three gate overrides worded exactly as the run's instructions gave them. That wording
paraphrased the user's instruction as "without waiting" and quoted the user's own words,
"withou waiting for me". The training guard is not part of this repository: it is a hook of the
locally installed ml-pipeline Claude Code plugin (`hooks/guard_training.py`), which checks
model-fitting code before an agent saves or runs it. It reads the word "waiting" as a negation,
so it treated Gates A, B and C as not approved. It then refused to save the scoring module, because the module fits a
scaler and a classifier. The analyst did not switch the guard off, reword the user's decision
or disguise the fitting calls. **No model was fitted and no confidence, threshold or accuracy
was computed.** The same block stopped [#48](https://github.com/lazarevtill/pets2human/pull/48)
and other drafts in this run.

**What did run (fits nothing, reads no outcome).** Code at `d91d36b`:
[`experiments/h3_threshold_promise.py`](../../experiments/h3_threshold_promise.py) holds the
frozen split order, both validation arms, the median threshold and promise, the dog
resampling, the in-run self-check and the decision rule. The arm scorer is an argument of
`run`, so T-6's classifier can be added without touching the rest.
[Synthetic tests](../../tests/test_h3_threshold_promise.py) use no model: each clip has a
fixed confidence, calibrated on dogs in the fitting set and overconfident by 0.2 on all
others. There the primary gap is 0.17 and the verdict is supported. With no shift it is
−0.01, verdict contradicted. These are checks of the code, not evidence about dogs.

The split design was counted once on the real clips
([output at `3dc30c6`](https://github.com/lazarevtill/pets2human/blob/3dc30c6cfcd3fcb1f1229297c5c60aad60837a1c6b536510807ede61445b6fac/research/runs/2026-12-22-h3-dogspeak-threshold-promise.json);
the scoring output later replaced that file, so the same bytes are kept as
[a separate file](2026-12-22-h3-dogspeak-threshold-promise-audit.json); SHA-256
`27de0b0fa5fa029b02d1278d2334026dbd1ebc776c5912f377289de6e17cd9ad`). It is the same for any
model, because the random draws do not depend on the fit:

| Per outer fold, over 20 draws × 5 folds | Random clips (R) | Whole dogs (D) |
| --- | --- | --- |
| Test dogs | 25–26 | 25–26 |
| Fitting clips, mean | 1,612.8 | 1,616.0 |
| Validation clips, mean | 403.2 | 400.0 |
| Validation dogs per breed (chihuahua, German shepherd, husky, pitbull, shiba inu) | every training dog contributes 4 clips | 3, 4, 4, 4, 5 |

Asserted on every draw and fold: no validation clip comes from a test dog, and arm R never
holds out a whole dog. Eligibility again: 126 dogs, 2,520 clips, as frozen.

**Exact missing input** (resolved later on 2026-12-22; see the
[result](#result-2026-12-22-scored-once-after-the-resume)). A gate record in `ml_pipeline/PIPELINE.md` that the guard accepts
for training and held-out scoring, written or confirmed by the user. Its wording must avoid
the guard's negation words, which include "waiting". Alternatively, a fix to the guard's
negation test. Then the next step is unchanged: add T-6's classifier as the arm scorer
(`make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced",
max_iter=5000))`, confidence = largest class probability), commit, and score once.

**Reproduce what ran.**

```sh
python -I experiments/h3_threshold_promise.py DIR   # at d91d36b; since 7ef2b31: ... audit DIR
python -m unittest tests.test_h3_threshold_promise  # synthetic, no model
```

## Result, 2026-12-22: scored once after the resume

**Delay note, 2026-12-22.** Scoring was delayed because the training guard refused the
orchestrator's first override wording: it contained "waiting", which the guard reads as "not
approved". The mistake was in that wording, not in the plan. The plan text above is unchanged.
A second runner agent, Claude Code (Opus 5.5), resumed this draft on 2026-12-22. It wrote the
git-ignored gate record with the orchestrator's corrected override lines, which record the
user's approval of fully automatic research for Gates A, B and C. It confirmed with the guard's
own parser that the three gates read as approved, and reran the audit step (byte-identical
counts, SHA-256 `27de0b0f…cd9ad`) before writing any fitting code.

**Code changes before scoring** (`7ef2b31`, committed before the run):
(1) the arm scorer the plan names: standardize on the fitting clips, then T-6's balanced
logistic regression (`max_iter = 5000`); confidence = largest class probability.
(2) Δ is now computed as the plan defines it, mean gap(R) − mean gap(D), with empty folds left
out per arm. The earlier code took a paired mean, which differs only when a fold answers no test
clip (the checker's note). (3) The command now takes a step, `audit` or `score`. Synthetic
tests: 7, including one for the scorer. The planted 0.2 shift still gives 0.17 (supported) and
no shift gives −0.01 (contradicted).

**Run.** `python -I experiments/h3_threshold_promise.py score DIR` once at `7ef2b31`,
2026-12-22 05:01 to 05:02 UTC, one process, 42 s; Python 3.13.13, numpy 2.3.5, scikit-learn
1.7.2. 200 fits, 10,000 dog resamples. [Output](2026-12-22-h3-dogspeak-threshold-promise.json),
aggregates only, SHA-256 `89160ba92c0eca87d2cc38e0d92ae6898493c006f21702d4921d56d303f2c4ac`.
The in-run self-check passed. No fold in either arm answered zero test clips (0 of 100), so the
paired and per-arm definitions of Δ give the same number here.

**Primary result.** Δ = gap(R) − gap(D) = **0.089**, 95% interval from resampling test dogs
within breed **0.083 to 0.095**. Per-draw Δ ranged from 0.038 to 0.135; all 20 draws were above
0. Under the frozen rule (Δ ≥ 0.05 and lower end above 0) the verdict is **supported within
scope**.

Per arm: means over the 100 draw × fold pairs. Square brackets give the 95% dog interval where
the plan asks for one; parentheses give the range of the 20 per-draw means.

| On 126 DogSpeak dogs, breed label | Random-clip validation (R) | Whole-dog validation (D) |
| --- | --- | --- |
| Threshold, median validation confidence | 0.487 (0.477–0.494) | 0.483 (0.472–0.494) |
| Validation accuracy, all clips | 0.493 (0.478–0.509) | 0.420 (0.390–0.452) |
| **Promise**: accuracy on answered validation clips | **0.608** (0.585–0.639) | **0.507** (0.478–0.546) |
| **Delivered**: accuracy on answered test-dog clips | **0.519** [0.470, 0.565] (0.496–0.536) | **0.506** [0.460, 0.549] (0.482–0.524) |
| Promise gap | 0.089 [0.044, 0.138] (0.066–0.132) | 0.000 [−0.043, 0.046] (−0.032 to 0.042) |
| Test-dog accuracy, no abstention | 0.428 [0.395, 0.462] (0.414–0.441) | 0.419 [0.387, 0.452] (0.406–0.434) |
| Answered minus all clips (H3 proper) | 0.091 [0.072, 0.108] | 0.087 [0.070, 0.102] |
| Share of test clips answered (target 0.5) | 0.477 [0.454, 0.500] | 0.496 [0.473, 0.518] |
| Coverage error, mean \|answered share − 0.5\| | 0.040 [0.038, 0.058] | 0.036 [0.038, 0.052] |

Five breeds; the largest holds 31 of the 126 dogs (25%).

**Controls and rival explanations.**

- *Rival (a), the arms fit on different dogs.* The R models did slightly better on test dogs
  (0.428 against 0.419 without abstention; 0.519 against 0.506 on answered clips). That would
  shrink Δ, not create it. Δ comes from the promise: R promised 0.10 more than D, while the
  accuracy each delivered differed by 0.013.
- *Where the promise goes wrong.* R's validation clips come from heard dogs. Their accuracy
  (0.493) exceeds R's accuracy on unheard dogs (0.428) by 0.065, the heard-dog advantage T-6
  found. D's validation accuracy (0.420) matches its test accuracy (0.419).
- *H3 proper.* Answering only the more confident half raised accuracy on unheard dogs by about
  0.09 in both arms, with intervals above 0. Confidence does rank clips on unheard dogs; only
  the stated promise depends on how the validation set was held out.
- *Coverage.* R's threshold answered 47.7% of test clips (interval up to 0.500); D's answered
  49.6%.
- *Checks.* Every draw and fold asserted that no validation clip came from a test dog and that
  arm R held out no whole dog. The unit-weight resampling route reproduced every directly
  computed fold metric.

**Exploratory notes, written after seeing the results.** None changes the verdict.

1. The dog interval is narrow (width 0.012) because it holds the fitted models, thresholds and
   promises fixed (rival b). The per-draw Δ ranged from 0.038 to 0.135, so the variation from
   which dogs fit and validate the model is much larger than the interval shows. All 20 draws
   still stayed above 0.
2. The coverage-error intervals lie mostly above their own point estimates; for D the point
   (0.036) is below the whole interval (0.038 to 0.052). Resampling adds noise to each fold's answered share, and an absolute value
   turns that noise into upward bias. The signed coverage row is the better guide.
3. R answering fewer than half the test clips fits the same story: a threshold set on heard
   dogs' clips is slightly too high for unheard dogs. The plan made no prediction about this.

**What this shows and what it does not.** On DogSpeak breed labels, a builder who sets the
"not sure" threshold and the accuracy promise on random clips of the training dogs would promise
about 61% accuracy for answered clips. On unheard dogs the system delivers about 52%. A threshold
and promise set on whole held-out dogs promised 51% and delivered 51%. This concerns how an
abstention rule is checked, not what any bark means. Breed is a stand-in label, not a situation
or intent.

**Limits.** One dataset, five breeds, dogs with at least 20 usable clips, one classifier, one
coverage target (50%). The arms fit on different dogs (a). The interval leaves out variation
from the fit and the validation draw (b, note 1). Dog and recording channel are the same thing
in DogSpeak, so heard-dog overconfidence may be channel recognition, not voice (c). Some labels
are wrong (d). Breed is fixed for each dog, so a model that recognizes a heard dog also knows its
label. Labels that change within an animal may show a smaller or larger gap. Accuracy, not
macro-F1, is the selective metric. The [check](#independent-check-2026-12-22) replayed the
computation on the same data; there is no fresh-data replication.

**One next discriminating test.** Run the same frozen design on S03 CatMeows, with the recording
situation (brushing, isolation, food) as the label and cats held out whole. This tests whether a
random-clip threshold still overpromises when the label is a situation that changes within one
animal, the kind of output a translator would give. If heard animals generally inflate the
promise, Δ ≥ 0.05 again. If the DogSpeak gap comes from a dog's fixed label, the interval's
upper end falls below 0.03.

**Reproduce.** From the repository root, with DIR the T-6 data folder (`metadata.csv` at the
pinned SHA-256 and the 3,344 clips under `clips/`):

```sh
python -I experiments/h3_threshold_promise.py audit DIR   # split design counts, ~5 s, SHA-256 27de0b0f…
python -I experiments/h3_threshold_promise.py score DIR   # the frozen comparison, ~45 s, SHA-256 89160ba9…
python -m unittest tests.test_h3_threshold_promise        # 7 synthetic tests
```

**Sources and permission.** S01 DogSpeak, by Lekhak, Wang, Dang and Zhu
([release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) at `34c9047`,
[paper](https://doi.org/10.1145/3746027.3758298), S12), licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Subset: the 3,344 clips
already downloaded for T-6, checked against T-6's pinned digest, of which T-6's admission rule
keeps 2,520 from 126 dogs. Actions: the audio was read locally, reduced in memory to T-6's 41
summary numbers per clip, and used to fit 200 local, non-commercial logistic models. Features,
predictions and models were not saved. Basis: the [S01 reuse
conditions](../../SOURCES.md#s01-dogspeak-reuse). Changes: summary features, fitted models and
aggregate scores. Published: this record, the aggregate JSON (counts, means and intervals),
original code and synthetic tests. Not published: audio, features, file names, dog IDs,
predictions or models. **Gap:** the published sources do not document permission from the owners
of the YouTube and TikTok videos the clips were cut from.

## Independent check, 2026-12-22

A second Claude agent (Claude Code, Opus 5.5), separate from both runners, checked head
`17d867b2c4d25789d105f5d2eee2d140790fe4f6e44113a45ddb0882fd145058` on 2026-12-22 in a scratch worktree, since removed, and deleted its temporary
outputs. It was **not blind**: it saw the committed results before replaying them.

- *Order.* The plan commit `8b81ce6` adds only this record. Then come the no-model code
  (`d91d36b`), the audit counts and blocker (`3dc30c6`), the scorer and per-arm Δ (`7ef2b31`,
  committed 05:01:01 UTC, before the stated run) and the results (`17d867b`). Between the plan
  commit and that head, the only change inside the plan is the Status line. Code and tests at
  `7ef2b31` and at `17d867b` are identical.
- *Privacy.* The 7 changed files hold code, synthetic tests, this record, aggregate JSON and
  three ledger rows: no file names, dog IDs, audio, features, predictions or models.
- *Design.* The code follows the frozen plan: fold seeds, R drawn before D in each fold, 4 of
  20 clips per training dog for R, `round(0.2n)` dogs per breed for D, the median threshold
  answered at or above, T-6's classifier and 10,000 within-breed dog resamples with the same
  weights in every draw, fold and arm. The verdict function follows the frozen rule.
- *Replay.* Python 3.13.13, numpy 2.3.5, scikit-learn 1.7.2, `metadata.csv` at the pinned
  SHA-256, 3,344 clips. `audit` (8 s) gave output byte-identical to `3dc30c6` (SHA-256
  `27de0b0f…cd9ad`); `score` (41 s) gave output byte-identical to the committed JSON (SHA-256
  `89160ba9…c4ac`). The 7 synthetic tests again gave 0.17 (supported) and −0.01
  (contradicted). Every number in this record, the PR body, LOG and DISCOVERY_REVIEWS matched
  the JSON, and the verdict follows from the rule (0.0888 ≥ 0.05; lower end 0.0829 > 0).
- *Found.* No blocker. Four minor issues, fixed on 2026-12-22 without rescoring or changing
  code: per-draw ranges added to the result table for delivered accuracy, gap and forced
  accuracy (plan item 3); a dated note under the header's stale command; the audit output kept
  as a separate file; and this check recorded.
- *Not checked.* Whether only one scoring run took place on the second runner's machine. This
  rests on the record and the commit times.

The checker is the same model as the analysts and was not blind. This is a replay of the
computation and a review of the record, not a replication on new dogs.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-56, parent
  [T-6](https://github.com/lazarevtill/pets2human/pull/6) and protocol H3; plan `8b81ce6`;
  [PR #56](https://github.com/lazarevtill/pets2human/pull/56)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst; checker: a second Claude agent (Opus 5.5), separate from both
  runners, which checked head `17d867b2c4d25789d105f5d2eee2d140790fe4f6e44113a45ddb0882fd145058` on 2026-12-22, not blind
- Output from each role and unresolved responsibility: steward checked data presence, counts
  and terms; analyst froze the plan and wrote and tested the code that fits nothing. Scoring was
  blocked by the gate record. On 2026-12-22 a second runner agent, Claude Code (Opus 5.5) for
  @lazarevtill, acted as owner, data steward and analyst. It rechecked the data, added the scorer
  (`7ef2b31`) and scored once. The checker replayed `audit` and `score` and reviewed the record
  ([check](#independent-check-2026-12-22)); its four minor record issues were fixed without
  rescoring. Open: maintainer review and a fresh-data replication
- Independent replay or self-check: the in-run self-check and split assertions passed. A second
  Claude agent (Opus 5.5) checked head `17d867b2c4d25789d105f5d2eee2d140790fe4f6e44113a45ddb0882fd145058` on 2026-12-22, not blind. It replayed `audit` and
  `score` with byte-identical output, reran the 7 synthetic tests, matched every reported number
  to the JSON and found no blocker. No fresh-data replication
- Links to contribution log, source-use row and proposed discovery impact:
  [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md)
  (no discovery about dogs; a methods result for protocol H3)
