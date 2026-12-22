# Run: are the dog play sounds the reviewer relabelled acoustically intermediate?

- Status: **inconclusive** under the frozen rule; see [Result](#result--2026-12-22). Matched AUC 0.592
  (0.479 to 0.642), positive control passed. Frozen plan `036d967`, scored once at harness commit
  `fba2720`. Scoring was first blocked by the local training guard ([Blocker](#blocker--2026-12-22)).
  Two dated pre-scoring amendments change the WAV reader and the sample scale; see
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

## Delay note · 2026-12-22

Scoring was delayed because the local ml-pipeline training guard refused the orchestrator's first override
wording (its negation filter read "waiting" in "without waiting" as "not approved"). That was an error in the
wording supplied to the first runner, not in this plan. The plan text above is unchanged. A second runner
agent resumed the PR on 2026-12-22 with override lines the guard accepts, as the user decided for this
fully automatic run. It wrote the harness, committed it (`fba2720`) and only then scored, once.

## Result · 2026-12-22

**Verdict: inconclusive** under the frozen rule. The matched AUC interval includes 0.5, and its upper bound
is above 0.6. So the test neither supports the claim that relabelled sounds are acoustically intermediate
nor favours annotator inconsistency. The positive control passed, so this is not an insensitive model.

Harness `experiments/d01_relabel_entropy.py` at commit `fba2720`, one run, 2 processes, 66 s wall time.
The frozen budget said one process; the harness splits the per-session feature work over two, and this
was not amended before scoring. It cannot change the numbers: that work is deterministic, `Pool.map` keeps
session order, and the result checker's replay was byte-identical.
Aggregate output: [2026-12-22-d01-relabel-intermediate.json](2026-12-22-d01-relabel-intermediate.json)
(SHA-256 `b12ea8e0…dc2ac2b7`). Its pairing counts equal the frozen ones (1,554 pairs, 234 relabelled,
13 qualifying dogs on 9 dates, 225 of their relabels); the harness refuses to score otherwise.

| Quantity (relabelled vs agreed entropy) | Point | 95% date-bootstrap interval |
| --- | ---: | --- |
| **Matched AUC (decision)**: dog × duration quintile × level quintile | **0.592** | **0.479 to 0.642** |
| Within-dog AUC, unmatched, mean of 13 dogs | 0.537 | 0.485 to 0.600 |
| Class-stratified AUC: dog × reviewed class | 0.542 | 0.458 to 0.599 |
| Matched AUC without events touching a human voice | 0.601 | 0.490 to 0.658 |
| Matched AUC, each of the 9 dates left out | 0.555 to 0.616 (range) | |

- **Positive control (frozen):** held-out balanced accuracy on agreed events 0.545 (0.481 to 0.595) over
  11 dates; chance 0.25. Recall: Pant 0.72, Growl 0.70, Grunt 0.39, Other 0.37. Confusion on held-out
  agreed events (rows true, columns predicted; Pant, Growl, Grunt, Other): Pant 622, 10, 23, 208;
  Growl 2, 98, 31, 9; Grunt 6, 24, 28, 14; Other 100, 29, 25, 91.
- **Dogs:** the 13 unmatched dog AUCs, sorted, without codes: 0.398, 0.400, 0.402, 0.440, 0.462, 0.535,
  0.544, 0.557, 0.605, 0.634, 0.654, 0.664, 0.682. Five of 13 are below 0.5.
- **Coverage of the decision quantity:** 103 strata hold both kinds of event. They cover 211 of the 225
  relabelled events of qualifying dogs and 618 agreed events, 1,728 (relabelled, agreed) pairs. No bootstrap
  draw was undefined.
- **Other counts:** 8 events padded to 0.1 s; none runs past the end of its recording. Of the qualifying
  dogs' events, 13 relabelled and 141 agreed touch a reviewed human voice.
- **Reading note:** SciPy warned that two of the 30 WAVs hold a non-data chunk it skipped. The sample data
  were read; the 30 headers had been checked before scoring (amendment 1).

**Rivals.** Duration and level are handled by the decision quantity itself. The estimate does not depend on the
13 relabelled and 141 agreed events that touch a human voice: without them it is 0.601 instead of 0.592. Leaving out any one date
keeps the estimate between 0.555 and 0.616.

**Exploratory, decided after seeing the results (no test, no rule).** Stratifying by reviewed class instead of
duration and level gives a lower estimate (0.542) than the matched AUC (0.592). Grunt is both poorly
recalled (0.39) and the most often relabelled class: 28 of 100 Grunts, against 163 of 1,026 Pants, 33 of
278 Others and 10 of 150 Growls. Part of any entropy difference may therefore come from which classes the
reviewer relabels, not from relabelled events within a class. The two intervals overlap widely, and no
frozen measure matched on class, duration and level together.

**Limits.**

- The interval keeps held-out predictions fixed and refits nothing; it is probably too narrow (PR #47).
  A wider interval would leave the verdict inconclusive.
- 13 dogs on 9 dates. The point estimate is just under the 0.6 bar and the interval is wide.
- The layers are not independent: the reviewer corrected the first pass. A relabel is one person correcting
  another, not two independent judgements.
- *Other* pools seven sounds; C01's features stop at 3.8 kHz; the reviewer's edges are used for relabelled
  events. One laboratory, young dogs, play only.
- Entropy from a linear model is one operational meaning of "intermediate". These are vocal event labels:
  nothing here says what any sound means or what a dog intends.

**Conclusion.** On these 13 dogs, a classifier trained on agreed events is not clearly less certain about
the events the reviewer relabelled than about agreed events matched on dog, length and loudness. Nor is it
clearly no less certain. The question stays open; neither soft labels nor label cleaning is indicated by this
test.

**One next discriminating test.** Run this harness unchanged, except that reviewed class is added to the
matching strata (dog × class × duration × level), on labels made independently of each other. Those could
be the second expert's independent annotations named in PR #16's next step, if the authors share them,
or new dogs. Freeze it before any audio is read. A matched AUC that stays near 0.59 with class held fixed
would favour the intermediate account. One that falls to 0.5 would point to class mix and inconsistency.

**Reproduce.** With `05` the metadata file, `tables` the unzipped file 04 and `03` the session-audio zip
(SHA-256 pinned in the harness), all outside Git:

```sh
python -I experiments/d01_relabel_entropy.py 05 tables 03 > result.json
diff result.json research/runs/2026-12-22-d01-relabel-intermediate.json
python -I experiments/d01_relabel_pairs.py 05 tables > pairs.json
diff pairs.json research/runs/2026-12-22-d01-relabel-intermediate-pairs.json
python -m unittest tests.test_d01_relabel_entropy tests.test_d01_relabel_pairs
```

Needs NumPy, SciPy and scikit-learn (versions in the JSON). Synthetic tests check the entropy, the tie
rule, the 0.1 s padding, the sample scale for 16-bit, 32-bit and stereo WAVs, the zero probability for a
class missing from training, balanced accuracy and every branch of the frozen verdict. They check software,
not dogs.

**Sources and permission.** S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax,
Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant:
An annotated dataset of dog vocalizations during dog-human social play*, Zenodo, 2026-10-30,
[10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), collected at the BARKS Lab, Eötvös
Loránd University, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). That license permits
analysis and adaptation with credit and a notice of changes; the record reports caregiver consent for
sharing and reuse. Subset: files 03 (session audio), 04 (both annotation layers) and 05 (metadata), all
30 sessions, checksums above. Actions, all local: the annotations were paired; the audio was read, channels
averaged, scaled to 16-bit counts and resampled to 8 kHz. The 1,554 paired events were cut and summarized
with C01's cepstra, and logistic models were fitted in memory. Changes are described in this record.
Published: code, aggregate counts, scores, intervals, the confusion matrix and the sorted per-dog AUCs
without codes. Not published: audio, features, predictions, models, file names, dog codes or names, and
recording dates. No new recordings, animal interventions or playback. No gap remains for this use.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parent
  [PR #16](https://github.com/lazarevtill/pets2human/pull/16); plan `036d967`; harness `fba2720`;
  [PR #42](https://github.com/lazarevtill/pets2human/pull/42)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data
  steward and analyst. Checker of the plan: a second Claude Code (Opus 5.5) agent checked head `fdd0797`.
  The check was not blind: it read the plan, this record and the PR body. Checker of the result: a second Claude Code (Opus 5.5) agent checked head
  `218485085999a25852147529810fd05a1525db15e7d9b97fb80f4e13c00295f2` on 2026-12-22. The check was not blind:
  it read the plan, this record and the PR body. Findings below
- Resumed scoring, 2026-12-22: a second runner agent, Claude Code (Opus 5.5) for @lazarevtill as owner,
  data steward and analyst, verified that nothing had been scored, rechecked the MD5 values and the
  label-only counts, wrote and committed the harness and its tests (`fba2720`), scored once, and added the
  result, the delay note and the log rows. The same agent filled all three roles; the score was later
  replayed by the result checker (below)
- Output from each role and unresolved responsibility: plan, data check and label counts; scoring blocked by
  the training guard (above). The checker found one major issue: the [−1, 1] sample scale would change
  C01's features. Amendment 2 fixes it. It also found five minor issues. The pairing code was not
  committed: now committed with its output. The Runtime line and the Features text did not point to the
  amendment: pointers added. The PR body called the decision quantity a bootstrap mean and gave the wrong
  reason for `scipy.io.wavfile`: body corrected. The fixed-prediction interval and the missing coverage
  floor: stated as limits in amendment 2. LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md have no rows yet:
  acceptable for a blocked draft, but this PR must not be marked ready without them (added with the
  result on 2026-12-22)
- Independent replay or self-check: the checker rebuilt the label-only pairing with its own code from the
  plan text. Every count matched: 1,554 pairs, agreed and relabelled per class, the per-dog relabel counts,
  13 dogs on 9 dates, and 8 short events. It also confirmed the MD5 values of files 03 to 05, the WAV
  headers (read from the stored zip), privacy of the diff, all test modules and the links. The result
  checker confirmed the commit order (plan `036d967` holds only the record; amendments, harness and result
  follow, and the plan body is unchanged), searched the added lines for all session stems, dog codes and
  dates (no hits), checked the design against the plan and every published number against the JSON, and
  ran all 22 test modules and the link checker (0 broken). It replayed both reproduce commands on the
  local S02 files: the pairs and result JSONs were byte-identical to the committed ones. It found four
  minor issues: wording in LOG.md and DISCOVERY_REVIEWS.md that implied an effect, a Rivals sentence that
  explained an effect not shown, the 2-process deviation from the budget (disclosed but not labelled),
  and these pending notes. All were fixed in wording only; nothing was rescored. It could not verify, beyond the git timing,
  that the scorer ran only once
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log) and [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md),
  one row each for PR #42; proposed impact: no discovery changed
