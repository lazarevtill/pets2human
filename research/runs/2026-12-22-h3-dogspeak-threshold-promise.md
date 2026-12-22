# Run: DogSpeak · does an abstention threshold picked on a random clip split overpromise on unheard dogs?

- Status: **blocked** by the project's training guard; [plan](#plan-frozen-before-any-model-was-fitted)
  frozen at `8b81ce6`; no model fitted, nothing scored ([blocker](#blocker-2026-12-22-the-training-guard-refused-the-scoring-code))
- Species and scope: dogs; DogSpeak only, the 2,520 clips and 126 dogs of
  [T-6](2026-12-21-dogspeak-split-inflation.md). Breed is dataset metadata used as a stand-in
  label for a translator's output. It is not a situation, a meaning or an intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; checker pending
- Repository commit, runtime version, date, command: this plan commit; Python 3.13, numpy
  2.3.5, scikit-learn 1.7.2; 2026-12-22;
  `python -I experiments/h3_threshold_promise.py DIR` (to be written after this commit)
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
the three gate overrides worded exactly as the run's instructions gave them. Each quotes the
user's instruction, "fully automatic research without waiting" and "withou waiting for me".
The project's training guard reads the word "waiting" as a negation, so it treats Gates A, B
and C as not approved. It then refused to save the scoring module, because the module fits a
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
([output](2026-12-22-h3-dogspeak-threshold-promise.json), SHA-256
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

**Exact missing input.** A gate record in `ml_pipeline/PIPELINE.md` that the guard accepts
for training and held-out scoring, written or confirmed by the user. Its wording must avoid
the guard's negation words, which include "waiting". Alternatively, a fix to the guard's
negation test. Then the next step is unchanged: add T-6's classifier as the arm scorer
(`make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced",
max_iter=5000))`, confidence = largest class probability), commit, and score once.

**Reproduce what ran.**

```sh
python -I experiments/h3_threshold_promise.py DIR   # DIR as for dogspeak_split_audit; ~20 s, counts only
python -m unittest tests.test_h3_threshold_promise  # synthetic, no model
```

**Sources and permission.** S01 DogSpeak, by Lekhak, Wang, Dang and Zhu
([release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) at `34c9047`,
[paper](https://doi.org/10.1145/3746027.3758298), S12), licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Use here: the 3,344
clips already downloaded for T-6 were checked against T-6's pinned digest; T-6's admission
rule read 2,520 of them locally to decide eligibility. Only breed and sex labels entered the
split design. Basis: the [S01 reuse conditions](../../SOURCES.md#s01-dogspeak-reuse), local and
non-commercial. Changes: counts only. Published: this record, the counts file and original
code. Not published: audio, features, file names, dog IDs, predictions or models. **Gap:** the
published sources do not document permission from the owners of the YouTube and TikTok videos
the clips were cut from.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-56, parent
  [T-6](https://github.com/lazarevtill/pets2human/pull/6) and protocol H3; plan `8b81ce6`;
  [PR #56](https://github.com/lazarevtill/pets2human/pull/56)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst; checker pending
- Output from each role and unresolved responsibility: steward checked data presence, counts
  and terms; analyst froze the plan and wrote and tested the code that fits nothing. Scoring is
  blocked on the gate record above; the checker has nothing to replay yet
- Independent replay or self-check: none on animal data. The design counts and assertions are
  a self-check of the split only
- Links to contribution log, source-use row and proposed discovery impact:
  [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md)
  (no discovery changed)
