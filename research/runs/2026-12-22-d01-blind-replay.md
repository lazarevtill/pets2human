# D01 · Does a blind rebuild from the frozen plan alone reproduce the pant-boundary result?

## Frozen plan · 2026-12-22

Proposed at base `49cad9a7882c3c2ee8ba4e6ee66ad416f85c23daa8c9d1be866125520f946be7`.
Parent: [D01 pant boundaries](2026-12-21-d01-pant-boundaries.md), [PR #3](https://github.com/lazarevtill/pets2human/pull/3).
That run was implemented and then self-checked by the same agent (Codex). This is a
second implementation by a different agent, built from the original frozen plan text
alone. It is an **independent replay on the same recordings**, not a replication on new
dogs, and it has the same accountable contributor (@lazarevtill).

- Status: proposed
- Species and scope: dog; offline detection of the reviewed **Pant** label in 30 S02
  dog-human play sessions. No meaning, affect, intent or translation claim.
- Contributor GitHub handle and agent's role: @lazarevtill; Claude Code (Opus 5.5) is
  track owner, data steward and analyst. Checker pending.
- Repository commit, runtime version, date, command: base above; Python 3.13.13, NumPy
  2.2.6, SciPy 1.15.3, SoundFile 0.13.1 (the versions the parent plan targets), CPU;
  2026-12-22; commands are added with the result.
- Dataset source, pinned version and permitted use: S02, Cuaya et al.,
  [Zenodo 10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of
  2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with caregiver
  consent for reuse (readme). Local analysis and adaptation with credit are permitted.
- Creator, collection and annotation credits: see [the S02 ledger entry](../../SOURCES.md#s02-dog-play-pant)
  (BARKS Lab, Eötvös Loránd University; annotation by Louisa Pillwax, Csenge Reisinger and
  Liene Kruskopa, review by Paula Pérez-Fraga).
- Exact input subset, intended actions, commercial status and output limits: release files
  `03 Play session recordings.zip` (MD5 `655f4ea80ebdc1c2cd5ac0c7eee4b5d3`; a copy already
  on this machine, verified before use), `04 Annotations.zip` (`d6905fd9a6db21afa96b91a3d58a311d`,
  SecondLayer tables read from inside the archive), `05 Metadata.csv`
  (`21081dc58e2d158512462b768ec0b2e7`) and `07 Readme.txt` (`6b4e5ef1655379419db3ac5448d61687`).
  Non-commercial research. Audio is decoded in memory and reduced to frame energies; nothing
  is fitted. Public outputs are aggregate counts, scores and intervals, with dogs numbered
  only by rank. No file names, dog codes, names, dates, audio, features or per-event outputs.
- Documented basis: the readme and record license above; [S02 ledger](../../SOURCES.md#s02-dog-play-pant).
  No gap for this use.
- Labels and meaning: a calls-tier `Pant` interval is the annotators' reviewed observed sound
  event (second layer). A noise-tier `Human` interval marks a human sound. Neither is a
  situation or intent label.

### Question and claim under test

D01 asked whether ranking 20 ms frames by 2–8 kHz energy finds reviewed pant boundaries
better than ranking by broadband energy, and was published as inconclusive. The claim under
test here is the **reproducibility of that published result**: does a second implementation,
written only from the frozen plan text, obtain the same allocation, near-identical match counts
and the same verdict?

Blinding. Only the frozen plan section of the parent record was extracted, with
`awk '/^## Frozen plan/{p=1} /^## Result/{p=0} p' research/runs/2026-12-21-d01-pant-boundaries.md > <scratch outside Git>/frozen_plan.md`
at the base commit above (SHA-256 of the extract
`7b61341c6d893192da127130a94557a42c1e093aa830e6f05b1b7f7d641c9563`, 92 lines). The new code
is `experiments/d01_blind_replay.py`. Before scoring it may not read or import
`experiments/d01/`, the parent's result file or result section, the D01 rows of LOG.md,
the D01 theory file or other D01 run records.

### Eligibility, split and groups (from the parent plan)

All 30 metadata rows; exactly one WAV in archive 03 and one SecondLayer table in archive 04
per row, matched by file stem. Sort the unique `Recording_date` strings, shuffle them with
`random.Random(20261221).shuffle`, take the first two for development, the next two for
validation and the last seven as the reserved test. All sessions of a dog-day stay together.
Admission: unique session keys, one recording date per dog, the same sample rate (48 kHz) for
all, `0 <= tmin < tmax <=` decoded duration for every row, no duplicate rows
(same tier, text, tmin, tmax) within a table, no exact decoded-audio repeat across sessions
(SHA-256 of the decoded samples), and a reuse screen: 20 ms RMS envelopes of the
channel-averaged signal, 5 s windows (250 frames) started every 1 s (50 frames), Pearson r
between every pair of windows from **different** sessions, flag r ≥ 0.995 (windows with zero
variance skipped). Any admission failure or flag stops the run before the test is scored and
is reported. I also count microphone types in each split (the parent states that all test dogs
use one type).

### Fixed rules (my reading of the parent text, fixed before scoring)

1. Average channels; frames of 960 samples (20 ms at 48 kHz), non-overlapping, incomplete
   final frame dropped. Subtract each frame's mean, multiply by a symmetric Hann window
   (`scipy.signal.windows.hann(960, sym=True)`), real FFT, sum squared magnitudes over all
   bins (**broadband**, the baseline) or over bins whose frequency is 2000–8000 Hz inclusive,
   i.e. bins 40–160 at 50 Hz spacing (**band**, the comparison).
2. Per session select the top `ceil(0.2 × frames)` frames by energy, ties resolved earlier
   first (stable sort). Then bridge gaps of ≤2 unselected frames between selected runs, then
   drop runs shorter than 3 frames. A run's onset is its first frame's start, offset the end of
   its last frame.
3. Matching per session: maximum one-to-one matching (Hopcroft–Karp,
   `scipy.sparse.csgraph.maximum_bipartite_matching`) where a proposal and a reference may match
   only if |onset difference| ≤ 100 ms **and** |offset difference| ≤ 100 ms (inclusive; a
   1e-9 s float tolerance). TP = matches, FP = unmatched proposals, FN = unmatched references.
   Precision, recall and F1 from pooled counts; undefined ratios are 0. Recount: a separate
   pure-Python augmenting-path (Kuhn) matcher on the same proposals; counts must agree.
4. Per-dog F1 pools the dog's sessions. Primary effect: mean over test dogs of
   (band F1 − broadband F1). Interval: 10,000 resamples of the seven test dates with
   replacement, test dates in sorted order, `np.random.default_rng(20261221).integers(0, 7, size=(10000, 7))`;
   each resample's statistic is the mean paired difference over all dogs on the drawn dates
   (with multiplicity); 2.5 % and 97.5 % percentiles, linear interpolation. Descriptive only
   with seven dates.
5. Sensitivity: the mean gain after dropping the test dog(s) with the most Pant references
   (all ties), and separately after dropping the test date(s) with the most Pant references.
6. Shifted control: each session's selected-frame mask is circularly shifted by
   `frames // 2` (`np.roll`) before bridging and filtering, then rescored, for both rules.
7. Human control: drop proposals and references that intersect any noise-tier `Human`
   interval padded by 100 ms on each side (closed intervals), rematch, all dogs kept.
8. Parent decision rule: a **gain** requires the primary interval strictly above zero, a
   positive mean gain after human exclusion and after both largest-group omissions, and band
   dog-mean F1 above its shifted control. An interval strictly below zero **contradicts** the
   predicted gain. Otherwise **inconclusive**.

Development and validation are scored once each as implementation and file-integrity checks;
nothing is chosen from them. The test is scored once.

### Replay agreement rule and falsifier (frozen)

The editor's spec gives the published reference values: allocation 2 / 3 / 12 dogs and
141 / 296 / 857 pants (also stated in the parent plan), test matches 17 of 857 for the band rule
and 12 of 857 for broadband, and an inconclusive verdict.

- **Reproduced** if the allocation is identical (2 / 3 / 12 dogs and 141 / 296 / 857 pants), the
  test matches are each within ±2 of the published counts (band 15–19, broadband 10–14), the
  paired F1 gain interval spans 0 and the verdict is inconclusive.
- **Not reproduced** (the falsifier) if the allocation differs, either test match count differs
  from the published one by more than 2, or the gain interval excludes 0.
- Only after this verdict is recorded will I read `experiments/d01/result.json` and the parent
  result and diff them against my numbers. Any discrepancy gets an exploratory, post-scoring
  diff of the code, labelled as such. That diff cannot change the verdict above.

### Also reported

Pooled precision, recall, F1 and TP / FP / FN per rule and split; anonymous per-dog results
(numbered by reference count); both matcher counts; shifted and human controls; sensitivity;
microphone types per split; admission and reuse-screen counts; runtime.

### Rival explanations

- Ambiguity in the parent's text (rounding, tie order, band edges, bridging order, padding
  boundaries, bootstrap draw layout) could shift counts by a few matches without any error on
  either side. The ±2 margin allows for that; larger gaps point to a real implementation
  difference.
- Both implementations could share a misreading of the same text, so agreement does not
  validate the detector or the annotations, only the computation.
- Reading tables from inside archive 04 versus an extracted copy, or a different decoder, could
  change parsing (CRLF line ends, whitespace in labels).

### Data already inspected (honest)

Before writing this plan I read: the extracted frozen plan above; the editor's spec, which
states the published test match counts (17 and 12 of 857) and that the verdict was
inconclusive; the GitHub PR list, whose titles show PR #3 as "(inconclusive)" and other D01
titles (PR #16 "no: mean F1 0.25", PR #41 "3 of 13 dogs aligned"); the S02 ledger paragraph in
SOURCES.md, which summarizes D01's steps without numbers; the S02 readme; the metadata header,
its first two rows and counts (30 sessions, 17 dogs, 11 dates, 7,482 s, all 48 kHz, 27 sessions
on one microphone type and 3 on another); the file listings of archives 03 and 04; the header
and first four rows of one SecondLayer table; and the MD5 values of all four files. No audio
was decoded, no frame energies or matches were computed, and the allocation was not run. I did
not read `experiments/d01/`, its result file, the parent's result section, D01 rows in LOG.md,
the D01 theory file, other D01 run records or `experiments/pant_boundary_agreement.py`.

### Stop rule and budget

At most two processes, under 5 minutes of CPU. Stop after the single test pass, the recount
and the post-scoring diff, or at the first admission failure with the exact blocker. Failed
attempts are preserved here. No tuning on any split.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parent PR #3; plan
  commit and PR added after publication.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst; checker pending.
- Output from each role and unresolved responsibility: plan only.
- Independent replay or self-check: this is itself a blind replay of PR #3 on the same
  recordings by a different agent; no fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: added with the result.
