# Run: are the dog play sounds the reviewer relabelled acoustically intermediate?

- Status: **blocked before scoring** by the local training guard (frozen plan `036d967`; nothing scored,
  no feature computed, no model fitted). See [Blocker](#blocker--2026-12-22). Two dated pre-scoring
  amendments change the WAV reader and the sample scale; see
  [Amendment 2](#amendment-2--2026-12-22-after-the-independent-check-before-scoring)
- Species and scope: dogs; S02 only; young dogs playing with a familiar person in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  is track owner, data steward and analyst
- Date: 2026-12-22. Runtime: Python 3.13, NumPy 2.3.5, SciPy 1.16.3, scikit-learn 1.7.2; soundfile
  as planned, replaced by `scipy.io.wavfile` before scoring (amendment 1)
- Parent: D01 [annotation agreement, PR #16](https://github.com/lazarevtill/pets2human/pull/16)

## Plan

**Question.** In [PR #16](2026-12-21-d01-annotation-agreement.md), the expert reviewer gave 113 of 857 reserved
pants a different dog-sound label from the first annotation pass. When the two passes disagree about what
kind of sound an event is, does the sound itself lie between the classes, or is it a clear member of its
reviewed class that one pass simply labelled differently?

**Claim under test.** *Relabelled events are acoustically intermediate:* a classifier trained only on events
the two passes agree on is less certain about relabelled events than about agreed events from the same dog,
beyond what event length and loudness explain.

**Rival (the account this can support instead).** *Annotator inconsistency:* relabelled events sound like any
other member of their reviewed class, so the classifier is no less certain about them.

**Why it matters.** A translator learns from labels. If relabels mark sounds that sit between categories, soft
or graded labels are the right target. If they are inconsistency, the labels need cleaning, not softening.

**Source.** Cuaya et al. 2026, [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of
2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows analysis and adaptation
with credit. Files, with the MD5 values Zenodo lists:

| File | MD5 |
| --- | --- |
| `03 Play session recordings.zip` | `655f4ea80ebdc1c2cd5ac0c7eee4b5d3` |
| `04 Annotations.zip` (both layers) | `d6905fd9a6db21afa96b91a3d58a311d` |
| `05 Metadata.csv` | `21081dc58e2d158512462b768ec0b2e7` |

The audio copy was fetched earlier by another run on this machine and matches the MD5 above; it is read in
place, unchanged. No video. Nothing from the source enters Git.

**Eligibility and labels.** All 30 sessions, 17 dogs, 11 recording dates. Dog sounds only: first-layer rows
other than letter `L` (human), reviewed-layer rows other than `Human` (the only label in its `noise` tier).
Four classes: *Pant* (`E` / `Pant`), *Growl* (`A` / `Growl`), *Grunt* (`H` / `Grunt`) and *Other*
(every other dog label, including the one blank first-layer label, Shake and Sneeze). The reviewed label is
treated as the truth. These are vocal event labels, not situations or meanings.

**Pairing.** Within each session, overlap in seconds between every reviewed and every first-layer dog
event. Overlaps under 50 ms are set to 0. SciPy's `linear_sum_assignment` maximizes total overlap; pairs
of weight 0 are dropped. A pair is *relabelled* if the two classes differ and *agreed* if they match.
Unpaired events take no part. This is a different matching from PR #16 (all dog sounds, overlap, one-to-one),
so its counts differ.

**Counts, frozen before any audio was read** (labels only)

| Reviewed class | Agreed | Relabelled |
| --- | ---: | ---: |
| Pant | 863 | 163 |
| Other | 245 | 33 |
| Grunt | 72 | 28 |
| Growl | 140 | 10 |
| **All** | **1,320** | **234** |

2,055 reviewed and 2,341 first-layer dog events; 1,554 pairs. Relabelled events per dog, sorted:
47, 33, 24, 24, 17, 17, 16, 11, 8, 8, 8, 7, 5, 4, 2, 2, 1. So **13 dogs on 9 dates** have at least 5
relabelled events and qualify. 8 paired events are shorter than 0.1 s.

**Features.** Session audio read with `soundfile`, channels averaged, 48 kHz checked and resampled to 8 kHz with
`scipy.signal.resample_poly(x, 1, 6)`. Segment: the reviewed event from `tmin` to `tmax`. An event shorter than
0.1 s gets a 0.1 s window centred on it, moved to stay inside the recording. Features: C01's cepstral summary
unchanged (`experiments.c01_handle_control.summary`: mean and SD of 13 cepstra from 20 mel bands over
100–3800 Hz, 26 numbers). *Duration* is the reviewed `tmax − tmin`. *Level* is the RMS in dB of the same
8 kHz segment after removing its mean. *(Pointer added after freezing, text above unchanged: the reader
and the sample scale were amended before scoring; see amendments 1 and 2 below.)*

**Model and split.** Leave one recording date out (every dog is recorded on one date only). For each held-out
date: training set = the *agreed* events of all other dates; z-scored with the training mean and SD;
`LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000)`, as in C01. It predicts every
paired event of the held-out date, agreed and relabelled. Score: normalized posterior entropy
*H = −Σ p log p / log 4*, from 0 (certain) to 1 (uniform). A class missing from a training set gets
probability 0 (not expected: every class has agreed events on many dates). Nothing is tuned.

**Measures.**

- *Within-dog AUC (unmatched, reported):* for each qualifying dog, the chance that a relabelled event has
  higher entropy than an agreed event (ties count 1/2); mean over the 13 dogs.
- ***Matched AUC (decision quantity):*** duration and level quintiles cut over all 1,554 paired events. Strata =
  qualifying dog × duration quintile × level quintile. In each stratum with both kinds of event,
  the AUC, weighted by its number of (relabelled, agreed) pairs: *Σ wins / Σ pairs*.

**Interval.** 10,000 bootstrap draws of the 9 dates that hold a qualifying dog, with replacement, NumPy
`default_rng(20261221)`. Held-out scores stay fixed; models are not refitted. 2.5th and 97.5th percentiles.

**Stop rule for power.** If fewer than 4 dogs qualify, stop and report underpowered. (Frozen count: 13.)

**Decision on the matched AUC**

| Outcome | Verdict |
| --- | --- |
| Interval above 0.5 **and** point estimate ≥ 0.6 | **Supported:** relabels are acoustically intermediate |
| Interval includes 0.5 with upper bound < 0.6, **or** upper bound < 0.5 | **Contradicted:** annotator inconsistency is the better account |
| Anything else | Inconclusive |

**Sensitivity gate (positive control), frozen.** The entropy test is only able to contradict if the model
can tell the classes apart. Balanced accuracy (mean recall over the four classes) on held-out *agreed* events,
with the same date bootstrap over all 11 dates. If its lower bound is at or below 0.25 (chance), a
*contradicted* verdict becomes *inconclusive: insensitive model*. A supported verdict is unaffected.

**Falsifier of the claim.** A matched-AUC interval that includes 0.5 with an upper bound below 0.6, or lies
below 0.5, while the positive control passes.

**Also reported; none changes the verdict**

1. Within-dog AUC with its interval, and the 13 dog AUCs sorted (no dog codes).
2. *Class mix:* AUC within qualifying dog × reviewed class strata, pair-weighted, with interval. Rival:
   relabels come from classes the model finds harder (Grunt and Other).
3. *Human voice:* the matched AUC without events that overlap a reviewed `Human` interval. Rival: a voice under
   the dog sound makes it both hard to label and hard to classify.
4. The matched AUC with each of the 9 dates left out (range).
5. Coverage: pairs that fall in strata with both kinds of event, events padded to 0.1 s, held-out confusion
   matrix on agreed events.

**Rival explanations, and what addresses them**

| Rival | Control |
| --- | --- |
| Annotator inconsistency | The decision rule itself |
| Short or quiet events are both harder to label and harder to classify | Duration × level matching (decision quantity) |
| Relabels come from harder classes | Class-stratified AUC (also reported) |
| Human voice overlapping the dog sound | Matched AUC without those events |
| Dogs or dates differ in recording quality and in relabel rate | AUC within dog; bootstrap over dates |
| The reviewer also moved the edges of relabelled events | Not controlled: features use the reviewed edges. Stated as a limit |

**Seed, budget, stop.** Seed 20261221 for the bootstrap; the fits are deterministic. One process, a few
minutes. Score once. A bug found after scoring is fixed in a separate, disclosed commit; the first output is
kept in the record.

**Already inspected before freezing**

- PR #16's counts: 113 of 857 reserved pants were relabelled under its scheme. Its matched/unmatched counts
  and dog F1s, and every other D01, T-11 and B01 record.
- File names, columns, label counts per layer over all 30 sessions, the metadata columns (sample rate,
  channels, bit depth), the readme and the Zenodo checksums.
- The pairing counts above, per class and per dog, computed from labels only.
- Not inspected: any audio, any feature, any model output, or any other agent's output on file 03
  (draft PRs #39, #40 and #41 use the same recordings for other questions; I have not read their results).

**Known limits before scoring.** The reviewer started from the first layer, so the layers are not independent;
a relabel is one person correcting another, not two independent judgements. *Other* pools seven kinds of dog
sound, so a Bark relabelled as a Whine counts as agreed. C01's features stop at 3.8 kHz, below much pant energy.
Entropy from a linear model on summary cepstra is one operational meaning of "intermediate"; a richer model
could find structure this one misses, and a supported result would not show the sound is a blend of two
categories, only that it is atypical for its reviewed class. One laboratory, young dogs, play only. The dogs
and dates have been used by earlier runs for other questions. Nothing here is about what any sound means.

## Blocker · 2026-12-22

The local ml-pipeline training guard refused to write `experiments/d01_relabel_entropy.py`, because it contains
the leave-one-date-out logistic fit and its held-out probabilities. The git-ignored `ml_pipeline/PIPELINE.md` in
this worktree holds the three gate lines the orchestrator supplied, word for word. The guard still reads Gate C
as not approved, the same refusal as drafts #33, #34 and #37, where the cause was traced to its negation filter
matching "waiting" in "without waiting". Per the run's instructions, the guard was neither switched off nor
worked around, and the gate lines were not reworded.

**Missing input:** a training-gate entry for this worktree that the guard accepts (Gates A, B and C, or the
matching overrides), recorded by the user, or the user running the scoring step. Nothing else is missing:

- Files 03, 04 and 05 match Zenodo's MD5 values; the tables also match the SHA-256 digests pinned in
  `experiments/play_pant_rhythm.py`.
- The label-only counts above were computed, and 13 dogs on 9 dates qualify, so the power stop does not apply.
- CC BY 4.0 allows this analysis with credit.

**One pre-scoring amendment, recorded here before any audio is read.** Read the WAVs with
`scipy.io.wavfile` instead of `soundfile`: the environment with scikit-learn does not have soundfile. All 30
files were checked from their headers only: integer PCM at 48 kHz (26 mono 16-bit, 3 stereo 16-bit, 1 mono
32-bit). Samples are divided by the full-scale integer value. Nothing else changes.

No scoring harness, scoring test, aggregate result, LOG.md, SOURCES.md or DISCOVERY_REVIEWS.md row is committed. Those
come with the result.

## Amendment 2 · 2026-12-22, after the independent check, before scoring

Recorded before any audio is read, any feature is computed or any model is fitted. It follows the
independent check of head `fdd0797` (see the handoffs).

**Sample scale.** The plan says the features are C01's cepstral summary unchanged. C01's `cepstra` takes
log(band power + 1) and was built for raw 16-bit sample counts: C01's `read` turns the int16 samples into
floats without scaling. With samples in [−1, 1], which is what `soundfile` returns and what amendment 1
gives after dividing by full scale, the +1 swamps quiet sounds. The cepstra then follow almost linear band
power, so level drives them. On synthetic white noise (no data read), C01's first cepstrum rises about 10.3
per 10 dB at the 16-bit count scale, as a log should. At the [−1, 1] scale it rises about tenfold per 10 dB
below −30 dBFS. To keep the features C01's, samples are multiplied by 32,768 after amendment 1's division.
So the 16-bit files keep their integer counts, and the 32-bit file is divided by 2¹⁶. Drafts
[#39](https://github.com/lazarevtill/pets2human/pull/39) and
[#40](https://github.com/lazarevtill/pets2human/pull/40) do the same with C01's summary. Channel averaging,
resampling and mean removal are linear, so the order does not matter. *Level* moves by the same +90.3 dB
for every event, so its quintiles do not change. Nothing else changes.

**Pairing code and counts.** The label-only counts in the plan now come from committed code.
`experiments/d01_relabel_pairs.py` reads the metadata and both annotation layers, never audio. It refuses
anything but the pinned release and prints aggregate counts only. Its
[output](2026-12-22-d01-relabel-intermediate-pairs.json) (SHA-256 `fea5df61…89121281`) reproduces every
frozen count above. `tests/test_d01_relabel_pairs.py` checks the one-to-one matching and the 50 ms floor on
synthetic events. With `05` the metadata file and `tables` the unzipped file 04:

```sh
python -I experiments/d01_relabel_pairs.py 05 tables > pairs.json
diff pairs.json research/runs/2026-12-22-d01-relabel-intermediate-pairs.json
```

**Two limits stated, no rule changed.**

- The interval keeps held-out predictions fixed and refits nothing. Open
  [PR #47](https://github.com/lazarevtill/pets2human/pull/47) found on T-6's data that refitting at every
  resample widened such intervals 1.3 to 1.7 times, as an upper bound. This interval may be too narrow, so a
  *supported* verdict whose lower bound only just clears 0.5 is weaker than it looks.
- The plan sets no minimum for how much the matched AUC must cover: 225 relabelled events of the 13
  qualifying dogs, spread over up to 13 × 25 strata. Coverage is reported beside the verdict, but no rule
  acts on it.

A refit interval or a coverage floor would change the frozen decision, so neither was added. A reader
should weigh both.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parent
  [PR #16](https://github.com/lazarevtill/pets2human/pull/16); plan `036d967`; draft
  [PR #42](https://github.com/lazarevtill/pets2human/pull/42)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data
  steward and analyst. Checker: a second Claude Code (Opus 5.5) agent checked head `fdd0797`. The check was
  not blind: it read the plan, this record and the PR body
- Output from each role and unresolved responsibility: plan, data check and label counts; scoring blocked by
  the training guard (above). The checker found one major issue: the [−1, 1] sample scale would change
  C01's features. Amendment 2 fixes it. It also found five minor issues. The pairing code was not
  committed: now committed with its output. The Runtime line and the Features text did not point to the
  amendment: pointers added. The PR body called the decision quantity a bootstrap mean and gave the wrong
  reason for `scipy.io.wavfile`: body corrected. The fixed-prediction interval and the missing coverage
  floor: stated as limits in amendment 2. LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md have no rows yet:
  acceptable for a blocked draft, but this PR must not be marked ready without them
- Independent replay or self-check: the checker rebuilt the label-only pairing with its own code from the
  plan text. Every count matched: 1,554 pairs, agreed and relabelled per class, the per-dog relabel counts,
  13 dogs on 9 dates, and 8 short events. It also confirmed the MD5 values of files 03 to 05, the WAV
  headers (read from the stored zip), privacy of the diff, all test modules and the links. No scoring
  replay exists, because nothing was scored
- Links to contribution log, source-use row and proposed discovery impact: added with the result
