# Run: T-6 · does a blind rebuild from the frozen plan alone reproduce DogSpeak's split inflation?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: dogs; an independent replay of [T-6](2026-12-21-dogspeak-split-inflation.md) on the same
  recordings, rebuilt from its written plan. **Not a replication:** no new dogs, channels or clips.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) is track owner,
  data steward and analyst. Checker pending.
- Repository commit, runtime version, date, command: base `49cad9a`, Python 3.13, numpy 2.3.5, scipy 1.16.3,
  scikit-learn 1.7.2; 2026-12-22; command added with the code commit.
- Dataset source, pinned version and permitted use: [DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset)
  (S01) at revision `34c9047dcff6744700ce772d6acb313884ba8b14`, `metadata.csv` SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`,
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Local, non-commercial analysis and training
  under the [S01 reuse decision](../../SOURCES.md#s01-dogspeak-reuse).
- Creator, collection and annotation credits: Lekhak, Wang, Dang and Zhu, DogSpeak release (S01) and paper
  ([S12](https://doi.org/10.1145/3746027.3758298), ACM Multimedia 2025). Changes: clips read locally, reduced to
  features and aggregate scores. **The published sources do not document permission from the video owners**
  (YouTube and TikTok channels); see [SOURCES.md](../../SOURCES.md#s01-dogspeak-reuse).
- Exact input subset and limits on public outputs: the 3,344 clips already downloaded for T-6 (all clips of the
  130 dogs with at least 20 clips in `metadata.csv`, up to 26 per dog), checked against the release's published
  SHA-256 list. Published here: counts, scores, intervals and original code. Not published: clips, features,
  predictions, models, file names or dog IDs.

## How the plan was read (blinding)

The analyst read **only** the sections *Plan, frozen before any model was fitted* and *Amendment 1* of the T-6
record, extracted from base `49cad9a` with:

```sh
grep -n '^#' research/runs/2026-12-21-dogspeak-split-inflation.md       # headings only: plan 12, Amendment 1 94, next 113
sed -n '12,112p' research/runs/2026-12-21-dogspeak-split-inflation.md > "$SCRATCH/frozen_plan_extract.md"
shasum -a 256 "$SCRATCH/frozen_plan_extract.md"   # 0754d235a2353fbbfda16d474eac9ab99c8a78b9d429dd419ec437cc3718d1f5
```

`$SCRATCH` is a private folder outside the repository. Not read before scoring: the rest of that record, the T-6
rows of `LOG.md` and `DISCOVERY_REVIEWS.md`, the README discoveries, `experiments/dogspeak_split_audit.py`, its test,
and a script in the private data folder. The new code does not import or open the T-6 harness.

**The analyst is not blind to the headline.** The task text named the published numbers: random split 0.499,
dog held out 0.431, gap 0.068 (0.056 to 0.082), held-out permutation p = 0.005, and 33% of the random-split
score above chance kept with meaningless labels. The PR #6 title ("yes, by 0.07 macro-F1") and the T-6 row of the
SOURCES.md use log (3,344 clips downloaded, 2,520 measured) were also seen. The blinding is to the original code and
results, not to the target.

## Plan, frozen before any model was fitted

**Question.** Rebuilt independently from T-6's written plan, do the random-split and dog-held-out scores, their gap,
the gap's interval and the shuffled-label control come out as T-6 published them? This tests whether T-6's result
depends on undocumented implementation choices.

**Claim under test.** *T-6's gap of 0.068 macro-F1 (random split minus dog held out) is a property of the plan and the
recordings, not of one implementation.*

**Eligibility, as written in T-6 and interpreted here.** Candidates are the downloaded clips of each dog (up to 26).
A candidate is *usable* if it lasts at least 0.2 s, is not silent, and is not byte-identical to another candidate.
Interpretations, chosen before any clip is read:

- *silent* = every sample has the same value;
- *byte-identical* = same SHA-256 as any other candidate, of any dog; **every** copy is excluded, none is kept;
- dogs with at least 20 usable candidates are eligible; for each, in order of `dog_id`, 20 clips are drawn without
  replacement from its usable candidates sorted by file name, with one `numpy.random.default_rng(20261221)` shared
  across dogs. Expected: 126 dogs, 2,520 clips. A different count is reported, not fixed.

Every clip is checked against the release's SHA-256 list before use; any mismatch stops the run.

**Features (41 per clip).** Integer samples at 16 kHz as floats; subtract the clip mean. Frames of 400 samples
(25 ms) every 160 (10 ms), full frames only, periodic Hann window. Power spectrum = |512-point real FFT|^2. 40
triangular mel bands (HTK mel scale, 42 edges equally spaced in mel from 100 to 7600 Hz, peak weight 1, evaluated at
FFT bin frequencies). ln(band + 1). DCT-II (orthonormal), first 20 coefficients including c0. Mean and SD (ddof 0)
over frames, plus ln(duration in s).

**Classifier.** `StandardScaler` fitted on the training folds, then `LogisticRegression(C=1, class_weight="balanced",
max_iter=5000)` (multinomial, L2, lbfgs). Nothing tuned, no validation set; each clip scored once per arm and draw.

**Splits.** Five folds, 20 draws with seeds 20261221 to 20261240.

- *Random:* each dog's 20 clips are dealt in a random order, four per fold.
- *Dog held out:* within each of the ten breed × sex cells (sorted), dogs are shuffled and dealt to folds round-robin,
  the next cell continuing where the previous one stopped (fold sizes 26, 25, 25, 25, 25).
- Draw *s* uses `default_rng([s, 0])` for the random arm and `default_rng([s, 1])` for the held-out arm.

**Primary metric.** Macro-F1 over the five breeds, pooled over the 2,520 clips, per arm and draw. Gap = mean over the
20 draws of (random − held out). 95% percentile interval from 10,000 resamples of dogs with replacement within breed
(seed 20261221), the same resampled dogs in every draw and arm, predictions fixed.

**Shuffled-label control.** Breed is permuted between whole dogs of the same sex (a plain permutation; a dog may keep
its own breed). Each permutation redraws both arms' folds over 20 draws (balanced on the permuted breed × sex) and
refits. Chance = mean shuffled held-out score. Held-out p = (1 + permutations with held-out score ≥ the real one) /
(1 + permutations). Kept share = (mean shuffled random-split score − chance) / (real random-split score − chance).
Permutation *k* uses `default_rng([20261221, k])`.

**Budget, declared before running.** At most two processes. Each permutation needs 200 fits (20 draws × 2 arms × 5
folds). A synthetic fit of the same shape took 12 ms of CPU in 10 iterations; real features need more iterations, so
25 ms is a low estimate. 200 permutations would need at least 40,200 × 25 ms ≈ 17 min of CPU, above the 15-minute
limit. **The control is therefore cut to 100 permutations** (smallest attainable p = 1/101 ≈ 0.0099, against T-6's
1/201 ≈ 0.005).

**T-6's own decision rule (Amendment 1), applied to the replay.**

- *Supported within scope:* the interval lies above 0, the mean gap is at least 0.05, and the gap is above 0 in all
  20 draws.
- *Contradicted:* the interval's upper end is below 0.05.
- *Inconclusive:* anything else.
- Read separately: breed transfers to unheard dogs if held-out p < 0.05; the random split mostly measures dog or
  channel recognition if meaningless labels keep at least half of its score above chance.

**Frozen agreement rule (this run's verdict).** Compared only after scoring with T-6's published values (Supported;
random 0.499; held out 0.431; gap 0.068).

| Outcome | Condition |
| --- | --- |
| **Not reproduced** (falsifier) | replay mean gap < 0.05, **or** the gap interval includes 0, **or** any draw has a gap ≤ 0, **or** held-out p ≥ 0.05 |
| **Reproduced** | same verdict category as T-6, each arm within ±0.02 of T-6 and the gap within ±0.015 of 0.068 |
| **Verdict reproduced, numerical discrepancy** | neither of the above; a post-scoring diff against the original code is labelled exploratory |

**Also reported, whatever they show; they cannot change the verdict.** Per-class F1, support and the confusion matrix
of each arm (summed over draws); spread of both arms and of the gap over the 20 draws; eligibility counts by reason;
the kept share and the side of 50% it falls on (T-6: 33%). T-6's secondary checks (sex labels, SVM, consecutive file
numbers) are **not** replayed.

**Rival explanations of agreement or disagreement.**

1. *Shared inputs, not independent evidence:* both runs use the same 3,344 downloaded candidates and the same metadata.
   Agreement shows robustness to implementation, not to sampling new dogs or channels.
2. *Undocumented choices:* the silence test, duplicate handling, clip draw, mel and window details and fold dealing are
   the replay's own. A disagreement may come from any of them; that is what the exploratory diff is for.
3. *Knowledge of the target:* the analyst knew the headline numbers. Every choice above is fixed before any clip is
   read, and none is changed after scoring.

**Already inspected before freezing.** Row counts of `metadata.csv` (77,202 clips, 156 dogs, breed and sex totals); 130
dogs with at least 20 clips; downloaded clips per dog (122 dogs with 26, 4 with 20, 2 with 21, 2 with 25); WAV headers
of the 3,344 clips (all 16 kHz, mono, 16-bit). No sample values, durations, hashes of clips or features were read, and
no model was fitted.

**Stop.** One scoring run, no reruns with changed settings. If the run fails for a technical reason (crash, not a
score), the fix and the rerun are recorded. Then the comparison with T-6, and only then the rest of the T-6 record and code.
