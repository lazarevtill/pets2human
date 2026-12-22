# Run: DogSpeak · does classifier confidence flag dogs of a breed left out of training?

- Status: **inconclusive**, scored once ([results](#results-2026-12-22)). Plan frozen at `1dac339`
  before any model was fitted
- Species and scope: dogs; DogSpeak only, the 2,520 clips and 126 dogs of
  [T-6](2026-12-21-dogspeak-split-inflation.md). Breed is dataset metadata, used here as a
  stand-in for a category the model never saw. It is not a situation, a meaning or an intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; checker: a second Claude agent
  (Opus 5.5), after scoring and not blind ([check](#independent-check-2026-12-22))
- Repository commit, runtime version, date, command: this plan commit; Python 3.13, numpy
  2.3.5, scikit-learn 1.7.2; 2026-12-22;
  `python -I experiments/h3_unseen_breed.py DIR` (to be written after this commit)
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

**Question.** A translator will meet animals, and kinds of sound, that its training data did
not cover. If its classifier's own confidence drops on such cases, it could say "not sure"
instead of giving a wrong answer. On DogSpeak, with one breed left out of training entirely,
are the left-out breed's dogs less confidently classified than unheard dogs of the trained
breeds? This tests the "unrepresented contexts" clause of protocol [H3](../../docs/protocol.md).

**Claim under test.** Confidence flags an unrepresented class: dog-level novelty scores
separate left-out-breed dogs from unheard dogs of trained breeds with AUROC of at least 0.6.

**Competing explanations and predictions**

| Explanation | Primary AUROC | Pseudo-novel control | Breed difficulty check |
| --- | --- | --- | --- |
| The model is less sure about sound from a class it never learned | lower bound ≥ 0.6 | near 0.5 | novel minus trained score above 0 |
| The model is about as sure about any unheard dog, whatever its breed | near 0.5, upper bound < 0.6 | near 0.5 | near 0 |
| Some breeds are simply harder: their dogs get low confidence even when trained | may be high in some rounds | near 0.5 | near 0 although AUROC is high |

**Eligibility.** T-6's admission, unchanged (`dogspeak_split_audit.admit`): dogs with at least
20 usable clips, 20 clips per dog. Recounted on 2026-12-22 before this plan: 126 dogs, 2,520
clips; dogs (female / male): chihuahua 9 / 11, German shepherd 9 / 17, husky 16 / 8, pitbull
13 / 12, shiba inu 14 / 17. This matches T-6.

**Features and classifier.** T-6's, unchanged: `dogspeak_split_audit.features` (mean and SD of
20 mel cepstra plus log duration, 41 numbers); standardize on the fitting clips; multinomial
logistic regression, L2, C = 1, balanced class weights, `max_iter = 5000`. Every model has four
classes, the trained breeds.

**Rounds and folds.** Five rounds, one per breed in sorted order (chihuahua, German shepherd,
husky, pitbull, shiba inu); round *r* (0–4) leaves breed *r* out entirely. Round *r* uses
`numpy.random.default_rng(20261221 + r)`, drawn in this order:

1. The trained-breed dogs are split into five dog folds balanced over breed × sex cells
   (`dogspeak_split_audit.dog_folds`).
2. For folds 0 to 4 in order: the threshold validation dogs (below).
3. For folds 0 to 4 in order: the pseudo-novel halves (below).

For fold *k*, the **main model** is fitted on all clips of the trained-breed dogs in the other
four folds. It scores the held-out fold's dogs (**known**: unheard dogs of trained breeds) and
every dog of the left-out breed (**novel**). Each novel dog is therefore scored by five models
per round; each known dog by one model per round. No model sees a dog it scores.

**Novelty score.** Per clip: 1 − the largest class probability. Per dog and model: the mean
over its 20 clips. Secondary score: mean clip entropy of the class probabilities (natural log).

**Primary metric.** Pooled dog-level AUROC, novel versus known. Only dogs scored by the *same*
model are compared: for each round *r* and fold *k*, every (novel dog, known dog) pair counts 1
if the novel dog's score is higher, 0.5 if tied, 0 otherwise. AUROC = the sum over all 25
models of these counts divided by the number of pairs. Rounds with more novel dogs weigh more.
Comparing within a model means differences in calibration between fold models cannot create
separation.

**Uncertainty.** 95% percentile interval from 10,000 resamples of the 126 dogs within breed
(multinomial counts, `numpy.random.default_rng(20261221)`, breeds in sorted order, as in
T-6). A dog drawn *m* times gets weight *m* wherever it appears, as known or as novel, and a
pair counts with weight *w_i × w_j*. Fitted models stay fixed; only dogs are resampled.

**Pseudo-novel control.** Within each round *r* and fold *k*, the known dogs of each trained
breed are put in random order and the first half (rounded down) is relabelled "novel". The
pooled AUROC of these pseudo-novel dogs against the rest of the same fold, scored by the same
model, uses the same pairing and the same dog resamples. Every dog in it is an unheard dog of
a trained breed, so it should be near 0.5. *Operationalization note:* the editor's draft said
"relabel one held-out fold's dogs as novel and compare with the remaining held-out dogs". The
remaining held-out dogs of a round are scored by other models, but the primary metric only
compares dogs scored by the same model. The control therefore splits each held-out fold in two,
within breed, so it mirrors the primary metric's pairing exactly.

**Decision rule**

- *Invalid:* the control's 95% interval excludes 0.5. The record then reports why; no verdict
  on the question.
- *Supported within scope (confidence flags an unrepresented class):* the primary interval's
  lower end is ≥ 0.6 and the control interval contains 0.5.
- *Contradicted (falsifier):* the primary interval's upper end is < 0.6 and the control
  interval contains 0.5.
- *Inconclusive:* anything else.

**Also reported, whatever they show; none changes the verdict**

1. **Rejection at 50% coverage.** For each round and fold, within each trained breed in sorted
   order, `round(0.2 × n)` of that breed's *n* training dogs are drawn as validation dogs. A
   **threshold model** with the same settings is fitted on the remaining training dogs. Its
   threshold is the median largest class probability over the validation dogs' clips, so it
   answers 50% of validation clips. The same threshold model and threshold are applied to the
   novel and known clips. Reported: the share of novel clips rejected (largest probability below
   the threshold) and the share of known clips rejected, pooled over all 25 models, with dog
   intervals.
2. **Entropy:** the primary AUROC with mean clip entropy instead, with its interval.
3. **Per round:** AUROC pooled over that round's five folds, with its interval; novel and known
   dog counts; mean novelty score of novel and known dogs; four-class accuracy of the main
   models on the known clips.
4. **Breed difficulty check.** For each dog: its mean novelty score in the round that leaves its
   breed out (five models) minus its mean novelty score in the four rounds where its breed is
   trained and its fold is held out (four models). Mean over dogs, with the dog interval, and
   the mean per breed. If high AUROC comes only from hard breeds, this is near 0.
5. **Self-check inside the run:** with unit weights, the pooled AUROC must equal the
   pair-weighted mean of `sklearn.metrics.roc_auc_score` over the 25 models.

**Rival explanations kept open.** (a) Breed difficulty, as in the table: check 4. (b) One dog
is one channel (T-6), so the left-out breed's channels may share recording habits; low
confidence may flag an unfamiliar channel style, not unfamiliar barks. (c) Body size: a breed at
the edge of the size range (chihuahua) may sit outside the trained feature range, so
separation may hold for that breed only; per-round AUROC shows this. (d) Confusable breeds:
T-6's published confusion matrix shows chihuahua and shiba inu often confused, so leaving one
out may give confident answers of the other. (e) Some labels are wrong (T-6 release audit).
(f) Intervals hold the fitted models fixed and omit variation from training on other dogs.

**Data already inspected before freezing.** T-6's published results: macro-F1 per arm,
per-class F1, the confusion matrix and the release audit. This run's eligibility recount above
(counts by breed and sex, durations 0.21 / 1.02 / 20.99 s, drops: 164 too short, 12 repeated
PCM, 4 dogs left short), identical to T-6. The frozen plan of draft
[#56](https://github.com/lazarevtill/pets2human/pull/56), which sets abstention thresholds on
the same clips but has reported no score. No class probability, confidence or threshold from
any model on these clips has been seen by this run or reported by T-6.

**Known limits before scoring.** One dataset, five breeds, dogs with at least 20 clips, so
only five "unseen" categories, each a whole breed. Four-class models; a translator with more
classes may behave differently. The 50% coverage target is fixed, not swept. Breed is weakly
recognized on unheard dogs (T-6: macro-F1 0.431 over five classes), so confidence is low
overall and separation may be compressed.

**Budget and stop.** One scoring run: 50 fits, at most 2 processes, about 15 minutes. A crash
before any score is printed may be fixed and rerun, and the fix recorded. Nothing is changed
after scores are seen; anything decided later is labelled exploratory.

## Results, 2026-12-22

**Inconclusive under the frozen rule. With one breed left out of training, the classifier's
confidence separated the left-out breed's dogs from unheard dogs of trained breeds with pooled
AUROC 0.561 (95% interval 0.519 to 0.602).** The lower end is below 0.6, so the claim is not
supported. The upper end is 0.002 above 0.6, so the falsifier was narrowly missed. The control
behaved as planned, so the run is valid.

Scored once at commit `479f469`, in 69 s of computing (87 s wall clock) with one process.
Python 3.13.13, numpy 2.3.5, scikit-learn 1.7.2. 126 dogs, 2,520 clips, 25 main models and 25
threshold models. [Aggregate output](2026-12-22-h3-dogspeak-unseen-breed.json), SHA-256
`4eaa3967b980ac77580ab966909799a2c25debad2ea7339bdc4d67fced5756e2`. Only its `seconds` field
should change on a rerun.

| Measure (pooled over 25 models; 95% interval, dogs resampled within breed) | Value |
| --- | --- |
| **Primary:** novelty AUROC, left-out breed against unheard dogs of trained breeds | **0.561 (0.519–0.602)** |
| Pseudo-novel control, half of each held-out fold against the other half | 0.517 (0.456–0.577), contains 0.5 |
| Entropy instead of 1 − largest probability | 0.568 (0.531–0.605) |
| Left-out-breed clips rejected at the threshold that answers 50% of validation clips | 52.6% (50.6–54.7) |
| Clips of unheard dogs of trained breeds rejected at the same threshold | 49.0% (46.8–51.2) |
| Breed difficulty: a dog's novelty score with its breed left out, minus with it trained | +0.014 (+0.004 to +0.024) |

Validation coverage averaged 0.5000 over the 25 thresholds. The output records only this mean,
not each threshold's coverage. Each threshold is the median of an even number of validation
clips, so it answers exactly half of them unless probabilities tie at the median. Thresholds on
the largest class probability ranged from 0.503 to 0.591 (mean 0.540).

**Per round** (left-out breed; dogs novel / known; mean novelty score novel / known; four-class
accuracy of the main models on known clips; AUROC with interval):

| Left out | Dogs | Mean novelty | Accuracy, known clips | AUROC (95% interval) |
| --- | --- | --- | --- | --- |
| Chihuahua | 20 / 106 | 0.464 / 0.445 | 0.499 | 0.555 (0.439–0.668) |
| German shepherd | 26 / 100 | 0.456 / 0.429 | 0.496 | 0.622 (0.517–0.720) |
| Husky | 24 / 102 | 0.466 / 0.459 | 0.456 | 0.565 (0.440–0.686) |
| Pitbull | 25 / 101 | 0.455 / 0.425 | 0.496 | 0.621 (0.501–0.737) |
| Shiba inu | 31 / 95 | 0.430 / 0.434 | 0.492 | 0.457 (0.346–0.567) |

Breed difficulty by breed (point values; the plan set no per-breed intervals): husky +0.067,
German shepherd +0.025, chihuahua +0.013, pitbull −0.011, shiba inu −0.015.

**What the numbers say.** Every answer a four-class model gives for a left-out-breed clip is
wrong, because that breed is not among its classes. At a threshold that answers half of the
validation clips, the models still answered 47% of left-out-breed clips, against 51% of clips
from unheard dogs of trained breeds. Confidence was only slightly lower on the unseen breed.

**Rival explanations, read from the planned outputs (descriptive; none changes the verdict).**

- *Breed difficulty.* Leaving a breed out raised its own dogs' novelty score by only 0.014 on
  average. For pitbull the change was negative (−0.011), yet its round reached AUROC 0.62.
  Pitbull dogs seem to get low confidence even when their breed is trained, so much of that
  round's separation may reflect a hard breed, not an unseen one. Husky shows the reverse: its
  dogs are confidently classified when trained (+0.067 when left out), but only reach the
  level of other breeds' unheard dogs (AUROC 0.565).
- *Confusable breeds.* The shiba inu round was the only one below 0.5 (0.457), and leaving
  shiba out made its dogs slightly *more* confident (−0.015). This fits T-6's
  chihuahua–shiba confusion, known before scoring: the model can confidently call an unseen
  breed by a similar trained one. The plan did not test this directly.
- *Channel style and body size* remain untested; no per-channel or size data were used.

**Self-checks.** Inside the run, the pooled AUROC with unit weights equalled the pair-weighted
mean of scikit-learn's AUROC over the 25 models. After the run, the pair-weighted mean of the five
published per-round AUROCs (12,638 pairs) gave 0.5608, the published primary. A second-route
script that refits the models from the plan text was written, but the training guard
blocked saving it ([below](#problems-and-deviations)). It was not run. Both checks are by the same agent on the same
clips. A second agent's replay came later ([below](#independent-check-2026-12-22)); there is no
replication on other dogs.

**Synthetic validation (separate from the animal evidence).**
[`tests/test_h3_unseen_breed.py`](../../tests/test_h3_unseen_breed.py) checks the weighted
pair counting by hand, every branch of the decision rule, a planted breed placed between four
others (round AUROC above 0.9, control containing 0.5) and five identical breeds (primary near 0.5).

## Problems and deviations

- **Training guard.** The run's `ml_pipeline/PIPELINE.md` (git-ignored) holds the override
  lines that record the owner's 2026-12-22 instruction to run fully automatically. The guard
  treats a line containing "waiting" as negated, and the instruction reads "without waiting", so it
  counts no gate as approved. The harness was written before that file existed and the guard did
  not flag it, and the scoring command contains no fit call, so the guard did not stop the scoring
  run. The guard then denied writing the second-route recount script. As instructed, that denial
  was not worked around: the script was not saved or run, and the guard was not switched off. The
  owner's message authorizes model fitting on these clips for this run; the guard's parsing is a
  tooling issue for the maintainer.
- `runtests.sh` expects a virtual environment one folder above the repository, which does not
  exist next to this worktree. Its loop was run with the same Python by absolute path.
- No other deviation: one scoring run, no crash, nothing changed after scores were seen.

## Independent check, 2026-12-22

A second Claude agent (Opus 5.5) checked head `6f1aad5` on 2026-12-22. It was not blind: it
read the PR and this record. Outcome: **pass with three minor issues**, all about wording.

- **Reran:** commit order and the diff of the plan text (only the Status line and Handoffs
  changed after `1dac339`); the diff for private data (aggregates and breed names only); the
  code against the plan; the S01 conditions; all 21 test modules and the link checker; and the
  committed reproduction command, whose output matched the committed JSON except `seconds`
  (38 against 69).
- **Second route:** its own script, written from the plan text and sharing only `admit`,
  `features` and `dog_folds` with the harness, refitted all 50 models. It reproduced every
  published number: primary 0.5608 (0.5193 to 0.6018), control 0.5171 (0.4559 to 0.5773),
  entropy 0.5677 (0.5312 to 0.6053), all five per-round AUROCs and intervals, both rejection
  shares with intervals, and breed difficulty 0.0141 (0.0043 to 0.0241) with its per-breed
  values. That script was not committed, so this replay cannot be rerun from the repository;
  only the harness rerun can.
- **Not checked:** the wall-clock time and the account of the guard denial, which left no
  committed trace.
- **Seed margin:** the upper end misses 0.6 by 0.0018 under the frozen bootstrap seed. Another
  seed could put it below 0.6 and give "contradicted". This was not tried, because the seed is
  part of the frozen plan.
- **Fixed in the cleanup on 2026-12-22, wording only, no refit or rescoring:** the
  [discovery review](../../DISCOVERY_REVIEWS.md) row no longer says the run qualifies protocol
  H3, since the verdict is inconclusive and selective risk against a forced-prediction baseline
  was not reported. The threshold sentence in the results now says the output records only the
  mean coverage. The checker status in this record, the PR body, [LOG](../../LOG.md) and the
  discovery review row now describes this check instead of "pending".

## Limits

- The intervals hold the 50 fitted models fixed; variation from training on other dogs is left out.
- One dataset, five breeds, dogs with at least 20 clips. Each "unseen category" is a whole breed,
  and there are only five. Four-class models; a translator with more classes may behave differently.
- One dog is one channel (T-6). An unseen breed is also a set of unseen channels, so recording
  style and voice cannot be separated.
- Only the classifier's own probabilities were tested. Distance or density in feature space, or other
  novelty scores, were not.
- Scores are dog averages over 20 clips; single clips, which a translator would face, were not
  scored for separation.
- Some labels are wrong (T-6 release audit). Breed is metadata: nothing here concerns situation,
  meaning or feeling.

**What it means for the translator goal.** On these features and this model, low confidence did
not reliably flag sound from a category the model never learned. It passed about as many unseen
breed clips as clips of known breeds. A translator's "not sure" built on such confidence should
not be read as "outside what I know".

**Next discriminating test.** On the same rounds, folds and dogs, compare this confidence score
with a feature-space distance score (Mahalanobis distance from each clip to the nearest
trained-breed mean, with the training covariance). If distance reaches a lower bound of at least
0.6 while confidence does not, the features carry novelty information that the classifier's
confidence discards. If both stay below 0.6, these features carry little breed novelty.

## Reproduce

```sh
python -m experiments.dogspeak_split_audit fetch DIR    # T-6's 3,344 clips, if not already present
python -I experiments/h3_unseen_breed.py DIR > research/runs/2026-12-22-h3-dogspeak-unseen-breed.json
python -m unittest tests.test_h3_unseen_breed           # synthetic checks only
```

DIR stays outside Git. The scorer checks T-6's pinned metadata and candidate digests before
reading audio. It needs [these packages](../../experiments/dogspeak_requirements.txt). It takes about
a minute and a half on one process.

## Sources and permission

S01, the DogSpeak release by Lekhak, Wang, Dang and Zhu
([dataset](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset), revision
`34c9047`), described in their ACM Multimedia 2025 [paper](https://doi.org/10.1145/3746027.3758298)
(S12), licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Subset:
the 2,520 clips of 126 dogs that T-6's admission rule keeps from the 3,344 clips it downloaded.
Actions: local reading, reduction to T-6's 41 summary numbers per clip and local,
non-commercial fitting of 50 logistic regressions. The basis is the
[S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse), whose conditions this run meets. Published:
original code, synthetic tests, and aggregate counts, scores and intervals, with breed names.
Not published: audio, features, probabilities, predictions, models, file names or dog IDs.
Changed: clips reduced to summary features; nothing from the release is redistributed. **Gap:** the
clips were cut from other people's YouTube and TikTok videos, and the published sources do not
document permission from the video owners. This gap stays open. No other external material
was used.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-59 (new), parent
  [T-6](https://github.com/lazarevtill/pets2human/pull/6) and protocol H3; plan commit `1dac339`,
  harness `479f469`; [PR #59](https://github.com/lazarevtill/pets2human/pull/59)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst; checker: a second Claude agent (Opus 5.5), not blind, which
  checked head `6f1aad5` on 2026-12-22 ([check](#independent-check-2026-12-22))
- Output from each role and unresolved responsibility: steward recounted eligibility and checked
  the S01 basis; analyst wrote the harness, tests and this record and scored once; checker passed
  the head with three minor wording issues, fixed in the 2026-12-22 cleanup. Open: the maintainer
  should decide how the training guard should read the owner's automatic-run instruction
- Independent replay or self-check: the analyst's self-checks (in-run equality and the per-round
  recount; its own second-route refit was blocked by the training guard and not run), then the
  checker's rerun of the committed harness and its own uncommitted second-route refit, which
  reproduced every published number. No replication on other dogs
- Links to contribution log, source-use row and proposed discovery impact:
  [log](../../LOG.md), [sources](../../SOURCES.md) S01 and S12,
  [discovery review](../../DISCOVERY_REVIEWS.md) (methods result; no new finding about dogs)
