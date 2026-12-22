# Run: does a trained spectral frame classifier find pant time better than D01's energy rule?

- Status: **blocked before scoring** (plan frozen in `9eb03c0`, before any feature was computed or any model fitted;
  see [Blocker](#blocker-2026-12-22))
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory, room microphone
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst; checker pending
- Repository base `49cad9a7882c3c2ee8ba4e6ee66ad416f85c23daa8c9d1be866125520f946be7`, date 2026-12-22.
  Code (`experiments/d01_learned_frames.py`) follows in a separate commit before scoring
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
  release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the readme reports caregiver
  consent for public sharing and reuse. Local analysis and model fitting with credit; only aggregates published

## Plan

**Question.** D01's energy rules found almost no reviewed pants at 100 ms ([12 and 17 of 857](2026-12-21-d01-pant-boundaries.md)),
while the first annotation pass shares a good part of the reviewed pant *time* ([0.56 above a shifted copy](2026-12-21-d01-annotation-agreement.md)).
D01 never tried a detector that learns what a pant sounds like. **On D01's reserved dogs, does a frame classifier
trained on log-mel spectra of other recording dates find reviewed pant time better than D01's broadband energy rule,
with the same 20 ms frames, the same per-session frame budget and the same bridging?**

**Why it matters for the translator.** A translator has to find a sound before it can say anything about it. If a
simple learned detector beats energy by a wide margin on unseen dogs, D01 should move to learned detectors and argue
about the unit (pant or bout) next. If it does not, the bottleneck is the label or the recording, not the method, and
more modelling on these files is unlikely to help.

**Claim under test.** The learned detector raises the chance-corrected pant-time score by at least 0.15 over the
broadband energy rule on the same dogs, frames and annotations.

**Labels and meaning.** Reference: the expert-reviewed SecondLayer `calls`/`Pant` intervals, read by D01's unchanged
`experiments.d01.inputs.events` (an observed sound event, usually a bout of breaths). Everything else is non-target,
including other dog sounds and human sounds. No situation, intent or meaning is inferred.

### Inputs (all outside Git)

| Release file | Use | MD5 (verified on the local copy) |
| --- | --- | --- |
| `03 Play session recordings.zip` | Session audio, 48 kHz | `655f4ea80ebdc1c2cd5ac0c7eee4b5d3` |
| `04 Annotations.zip` | SecondLayer tables (labels and reference); the archive also holds the FirstLayer, not used here | `d6905fd9a6db21afa96b91a3d58a311d` |
| `05 Metadata.csv` | Dog, session and date keys | `21081dc58e2d158512462b768ec0b2e7` |
| `07 Readme.txt` | Terms | `6b4e5ef1655379419db3ac5448d61687` |

Admission uses D01's unchanged `experiments.d01.inputs.audit`: checksums, session keys, one date per dog, valid times,
no duplicate events, exact-repeat and reused-audio screen, expected split counts. It passed before this plan:
30 sessions, maximum cross-session envelope correlation 0.981755.

### Split and groups

D01's allocation, unchanged: sorted unique recording dates, `random.Random(20261221).shuffle`, last seven dates reserved.
Verified counts: reserved **7 dates, 12 dogs, 22 sessions, 857 reviewed pants**; the other four dates hold 5 dogs,
8 sessions and 437 pants. Each dog was recorded on one date, so dogs and sessions are nested in dates.

**Leave one date out.** For each of the 7 reserved dates, fit on all sessions of the other 10 dates (the 4 unreserved
dates and the other 6 reserved dates) and score only the sessions of the held-out date. No dog, session or date is
ever in its own training set. The reserved dogs were scored before by D01, B01, T-11 and later D01 work (below);
no fitted detector has been scored on them.

### Detector (frozen)

1. **Frames.** As D01: channels averaged, non-overlapping 20 ms frames (960 samples), incomplete final frame dropped,
   frame mean subtracted, symmetric Hann window, power = squared magnitude of the real FFT (481 bins, 50 Hz apart).
2. **Log-mel.** 40 triangular filters on the HTK mel scale (2595 log10(1 + f/700)), 42 edges equally spaced in mel
   from 0 Hz to 24 kHz, unnormalized, built with NumPy. Feature = natural log of (filter energy + 1e-12).
   Every filter must have a nonzero weight on at least one bin, or the run stops.
3. **Context.** For each frame, the mean of the 40 log-mel values over frames t−5 to t+5 in the same session,
   truncated at the session edges. Features: the 40 frame values plus the 40 context means (80).
4. **Training labels.** A frame is positive when its midpoint (start + 10 ms) lies in a reviewed Pant interval
   [start, end), negative otherwise.
5. **Model.** Per fold: scikit-learn `StandardScaler` fit on the training frames only, then
   `LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000)` with the default lbfgs solver.
   No other setting, no feature selection, no early stopping, no validation-based choice. The output is the
   positive-class probability for each held-out frame.
6. **Proposals (primary).** Per session, the top 20% of frames by probability (`(n + 4) // 5`, stable sort, earlier
   first for ties), the same frame budget as D01's energy rule, then D01's unchanged `intervals`
   (bridge gaps of at most two frames, drop runs shorter than three frames).
7. **Proposals (secondary).** Frames with probability ≥ 0.5, the same `intervals`.

**Baseline.** D01's broadband rule, unchanged: the first output of `experiments.d01.score.masks`, then `intervals`.

### Primary metric, comparison and uncertainty

- **Shared pant time score**, exactly as [D01 Amendment 1](2026-12-21-d01-annotation-agreement.md#amendment-1--2026-12-21-before-the-reserved-dogs-were-read),
  computed by its unchanged code `experiments.pant_boundary_agreement.above_shift`. Per dog, pool the sessions:
  F1 = 2 × shared time / (reviewed pant time + proposed time), using interval unions in microseconds.
  F1_shift = the mean F1 over 19 copies of the proposals moved circularly by k/20 of the session length
  (k = 1…19, wrapping round). Score = (F1 − F1_shift) / (1 − F1_shift). Session length = decoded samples in µs.
- **Primary statistic: mean over the 12 reserved dogs of (learned top-20% score − broadband score).** Dogs are
  weighted equally. 95% percentile interval (2.5 and 97.5, linear) from **10,000** resamples of the 7 whole dates
  with replacement, NumPy `default_rng(20261221)`, mean over all dogs of the drawn dates, as in D01. Seven dates make
  the interval descriptive.
- **Reference beside it:** the first annotation pass scored 0.56 (0.47 to 0.64) on the same 12 dogs with the same
  measure ([#16](https://github.com/lazarevtill/pets2human/pull/16)). It is a reference, not a ceiling.

### Decision rule and falsifier (primary)

| Outcome | Verdict |
| --- | --- |
| Lower bound > 0 **and** mean ≥ 0.15 | **Supported**: a learned frame classifier finds pant time clearly better than energy |
| Interval includes 0 and upper bound < 0.15, or upper bound < 0 | **Contradicted** |
| Anything else | **Inconclusive** |

"Includes 0" means lower bound ≤ 0 ≤ upper bound. An interval wholly between 0 and 0.15 is inconclusive under
this rule (a gain smaller than the margin), and so is an interval that includes 0 and reaches 0.15.
My forecast is "supported". The falsifier is an interval that includes 0 with an upper bound below 0.15, or one below 0.

### Also reported (frozen; not part of the verdict)

- Mean score, F1 and F1_shift per rule (broadband, learned top 20%, learned p ≥ 0.5), each with the date interval.
- **Secondary threshold rule:** the paired difference (learned p ≥ 0.5 − broadband) with its interval.
- **D01 100 ms boundary F1:** per rule, D01's unchanged `counts` (one-to-one, both edges within 100 ms inclusive,
  with its recount), pooled per dog; mean dog F1 and the paired difference (learned − broadband) with its interval.
  The first pass scored 0.25 (0.18 to 0.31) at 100 ms on these dogs.
- Leave-one-date-out range of the primary mean; number of dogs where the learned rule scored higher; per-dog paired
  differences in sorted order, without identifiers.
- Frame-level ROC AUC per dog of the learned probability and of broadband frame energy against the frame labels,
  averaged over dogs (descriptive ranking check).
- Proposal counts and proposed time per rule; training frames and positive share per fold (totals only);
  lbfgs iterations per fold and any convergence warning.

### Rival explanations

| Rival | What it predicts | Check |
| --- | --- | --- |
| Pants fill much of a session, so any rule that marks busy stretches shares time | Both rules near their shifted copies | Score subtracts the shifted copy |
| The classifier learns a recording-day, room or microphone signature | Gain vanishes on an unseen date | Leave one date out; no held-out session in training |
| The 20% budget is far from the real pant share and caps both rules | Threshold rule differs from the budget rule | Secondary p ≥ 0.5 rule |
| The classifier learns "not a human voice" rather than "pant" | Gain near human sounds only | Not controlled; stated as a limit |
| The reviewer's notion of a pant is learned, not the sound | Good time score, poor boundaries | Boundary F1 and first-pass references reported beside it |
| One long or noisy dog drives the mean | Mean moves when one date is left out | Leave-one-date-out range, per-dog differences |

### Data already inspected (honest list)

- Admission counts by split (dates, dogs, sessions, pants) from D01's `audit`; the member listing of `04` (30 tables per
  layer). No audio feature, probability or detector output of this run has been computed.
- Earlier results on these 12 dogs: D01's energy rules at 100 ms (broadband 12 of 857 matched, mean dog F1 0.004,
  per-dog counts published), the first-pass agreement ([#16](https://github.com/lazarevtill/pets2human/pull/16):
  0.25 at 100 ms, shared time 0.74, 0.40 shifted, 0.56 above the shift), T-11's timing tests, B01's human-response
  tests, and the open pant-seconds run ([#27](https://github.com/lazarevtill/pets2human/pull/27)). The plan of
  [#41](https://github.com/lazarevtill/pets2human/pull/41) (collar microphone) was read; it has no result.
  The broadband rule's shared-time score on these dogs has not been computed by anyone that I know of.
- The annotation-agreement run found one reserved session whose reviewed layer stops 142 s before the recording ends.
  Frames there are labelled negative for every rule and in training folds; not corrected here.

### Stop rule and budget

One scoring pass over the 7 folds on CPU, at most 2 threads, about 15 minutes, nothing tuned. If the run stops on a
technical error before any score is printed, fix the bug, record the attempt and run again with the same settings.
No change to features, model, labels, budget or metric after any score is seen. Exploratory analyses after scoring,
if any, are labelled as such. Models, features and probabilities stay in memory and are not saved.

## Blocker (2026-12-22)

Nothing was scored. No harness was committed, no feature was computed and no model was fitted.
Only the plan above, the admission check and the counts in it exist.

- *What happened:* writing `experiments/d01_learned_frames.py`, the frozen pipeline with its
  `StandardScaler` and `LogisticRegression` fits, was denied by the local ml-pipeline training guard.
  The git-ignored pipeline file in this worktree holds the three gate lines the run's orchestrator
  supplied, word for word. The guard's negation filter matches the word "waiting" in them
  ("without waiting"), so it reads every gate as not approved. Same cause as
  [#33](https://github.com/lazarevtill/pets2human/pull/33), [#34](https://github.com/lazarevtill/pets2human/pull/34)
  and [#37](https://github.com/lazarevtill/pets2human/pull/37). Per the run's instructions the guard
  was neither switched off nor worked around.
- *Exact missing input:* a training-gate entry for this worktree that the guard accepts (Gates A,
  B and C, or the matching overrides), recorded by the user. Alternatively, the user runs the
  scoring step under this unchanged plan.
- *Already satisfied:* files 03, 04, 05 and 07 match the frozen MD5 values; D01's unchanged
  `audit` passed (30 sessions, maximum cross-session envelope correlation 0.981755) with the
  planned split (reserved 7 dates, 12 dogs, 22 sessions, 857 pants); `04` holds both layers
  (30 tables each). CC BY 4.0 allows this local analysis and model fitting with credit. A private
  Python 3.13.13 environment with NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1 and scikit-learn 1.7.2
  is ready outside Git.
- *Next owner:* @lazarevtill (gate entry), then the analyst implements and scores once under this
  unchanged plan.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01, parents [#3](https://github.com/lazarevtill/pets2human/pull/3)
  and [#16](https://github.com/lazarevtill/pets2human/pull/16); plan commit `9eb03c0`;
  [PR #44](https://github.com/lazarevtill/pets2human/pull/44) (draft)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data steward and
  analyst; checker pending
- Output from each role and unresolved responsibility: steward: source and terms check, digests,
  admission and split recount. Analyst: none yet (blocked)
- Independent replay or self-check; separate fresh-data replication if any: none yet
- Links to contribution log, source-use row and proposed discovery impact: LOG.md, SOURCES.md and
  DISCOVERY_REVIEWS.md rows will be added with the result
