# Run: DogSpeak · does classifier confidence flag dogs of a breed left out of training?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dogs; DogSpeak only, the 2,520 clips and 126 dogs of
  [T-6](2026-12-21-dogspeak-split-inflation.md). Breed is dataset metadata, used here as a
  stand-in for a category the model never saw. It is not a situation, a meaning or an intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward and analyst; checker pending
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: NEW, parent
  [T-6](https://github.com/lazarevtill/pets2human/pull/6) and protocol H3; plan in this commit;
  PR to follow
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst; checker pending
- Output from each role and unresolved responsibility: plan only
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with results
