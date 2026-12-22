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

## Result · 2026-12-22

- Status: **supported within scope: reproduced.** The blind rebuild reproduced PR #3 on the
  same recordings. D01's own comparison stays **inconclusive**.
- Commands ran once at code commit `d35678a2b49df40389cbb5ff36bafea6604e9eef46cb9dd50a5a7d3418734e19`.
  The scored output was committed as `944d378d229a4d9e572f0aab02fa2aa3c29de9ed73155988f53114289800fb5c`
  before I opened the parent's result. Python 3.13.13, NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1,
  one process, 120 s wall clock and 18 s CPU.

**Replay verdict under the frozen rule: reproduced.** Every criterion held:

| Criterion | Published (PR #3) | This replay |
| --- | --- | --- |
| Allocation, dogs (development / validation / test) | 2 / 3 / 12 | 2 / 3 / 12 |
| Allocation, Pant references | 141 / 296 / 857 | 141 / 296 / 857 |
| Test matches, 2–8 kHz band | 17 of 857 | 17 of 857 |
| Test matches, broadband | 12 of 857 | 12 of 857 |
| Mean paired F1 gain (band − broadband), 12 dogs | +0.000227 | +0.000227 |
| Descriptive 95 % interval, 10,000 date resamples | −0.001752 to +0.003213 | −0.001752 to +0.003213 |
| Parent verdict | inconclusive | inconclusive |

Test results, pooled over 22 sessions of 12 dogs on 7 dates. Mean dog F1 weights dogs equally.

| Condition | Rule | TP | FP | FN | Precision | Recall | F1 | Mean dog F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | Broadband | 12 | 4,465 | 845 | 0.002680 | 0.014002 | 0.004499 | 0.003757 |
| Primary | 2–8 kHz | 17 | 5,331 | 840 | 0.003179 | 0.019837 | 0.005479 | 0.003985 |
| Half-session shift | Broadband | 11 | 4,466 | 846 | 0.002457 | 0.012835 | 0.004124 | 0.003873 |
| Half-session shift | 2–8 kHz | 6 | 5,343 | 851 | 0.001122 | 0.007001 | 0.001934 | 0.001476 |
| Human overlap removed | Broadband | 11 | 3,867 | 741 | 0.002837 | 0.014628 | 0.004752 | 0.004310 |
| Human overlap removed | 2–8 kHz | 16 | 4,679 | 736 | 0.003408 | 0.021277 | 0.005875 | 0.004521 |

- **Decision rule (parent):** the interval spans 0. The gain after human exclusion was +0.000211.
  Dropping the largest date gave +0.000792. Dropping the two dogs tied for most references (122
  each) together gave −0.000349, so the gain criteria fail. Band mean F1 (0.003985) was above its
  shifted control (0.001476). Verdict: inconclusive.
- **Per dog:** the band rule had higher F1 for 3 dogs, equal for 5 (all with zero matches under both
  rules) and lower for 4. One dog accounted for 9 of the 17 band matches. All 12 anonymous dog rows
  are in the [JSON](2026-12-22-d01-blind-replay.json).
- **Admission:** 30 sessions, 17 dogs, 11 dates, all 48 kHz. There were no duplicate rows, no
  out-of-bounds times and no repeated decoded audio. The reuse screen flagged 0 of the pairs among
  7,361 envelope windows. All 22 test sessions used one microphone type. The development and
  validation sessions used both types.
- **Time bound (disclosed after the check):** the scored code accepts `tmax` up to the decoded
  duration + 1e-6 s (a margin for six-decimal tables). The frozen plan says `tmax <=` decoded
  duration, and this record did not mention the margin until the cleanup after the check. The
  margin admitted nothing: rerunning with the plan's strict bound gives the committed JSON
  unchanged except `cpu_seconds` (command under Reproduce).
- **Recount:** the SciPy Hopcroft–Karp and the plain augmenting-path counts agreed on all 180
  session × rule × condition counts.
- **Development and validation (integrity only, nothing chosen):** band 0 of 141 and 2 of 296,
  broadband 0 of 141 and 7 of 296.

### Post-scoring diff against the parent (exploratory)

I read `experiments/d01/result.json` and the parent's result section only after the commit above.
Every published test number matches to six decimals: pooled counts and ratios in all six
conditions, mean dog F1, the interval, the human-exclusion gain (+0.000211, 105 references
and 599 / 653 proposals removed, which agree with my counts) and the largest-date omission.
The sorted per-dog TP and F1 also match, as do the 7,361 screen windows. The only difference is
how **ties** in the largest-dog omission are handled. The parent's code drops each tied dog
separately ("Include each tied maximum as a separate omission", `experiments/d01/score.py`),
giving −0.000317 and +0.000248. My reading of "(all ties)" drops both together, giving −0.000349.
My per-dog values reproduce the parent's two figures when dropped one at a time. Under either
reading, at least one omission is negative, so the decision does not change. The parent's
text does not settle this point. Its other choices (rounding, tie order, band edges, bridging
order, padding, draw layout) produced identical numbers, so my readings of them agreed.

### Controls and remaining confounds

The half-session shift lowered band F1 (0.0040 to 0.0015) but not broadband (0.0038 to 0.0039).
That is one timing check, not a chance distribution. Human overlap removal barely moved the
gain. Handling, movement and equipment noise remain uncontrolled, as in the parent. With
recall below 2.2 % for both rules, neither rule detects pant boundaries usefully.

### Limits

- This is the same computation on the same recordings and annotations. It shows that PR #3's
  numbers follow from its written plan. It does not test whether energy rules find pants on
  other dogs, rooms or microphones, and it does not validate the annotations.
- The replay was blind to the parent's code and result files. It was not blind to the headline
  numbers: the editor's spec stated the published match counts and the PR title stated the
  verdict before I wrote the code. The code was committed before the single scoring pass. There
  was no second pass.
- Both implementations may share a misreading of the same text. Where the text was ambiguous
  (ties in the omission), the implementations differed.
- Same accountable contributor, different agent (Codex then Claude Code). This is not an
  independent person.

### Next discriminating test

The computation is now settled, so another replay on these recordings adds nothing. The next
test that could change D01's conclusion is the parent's: on fresh, authorized play sessions,
compare the two rules at the same 100 ms tolerance with **equal numbers of proposed events per
session**, fixed before scoring. That tests whether the band rule's few extra matches persist
without its larger proposal count (5,348 versus 4,477 here).

### Reproduce

Check the release terms first and keep the downloads outside Git.

```sh
set -eu
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
for name in 07%20Readme.txt 05%20Metadata.csv 04%20Annotations.zip 03%20Play%20session%20recordings.zip
do
  curl -fsSL "$base/$name/content" -o "$work/${name%%\%*}"
done
python3.13 -m venv "$work/env"
"$work/env/bin/python" -m pip install -r experiments/d01_blind_replay_requirements.txt
"$work/env/bin/python" -m unittest tests.test_d01_blind_replay -v
"$work/env/bin/python" -I experiments/d01_blind_replay.py "$work/03" "$work/04" "$work/05" "$work/07" --out "$work/replay.json"
# Optional: the same run with the plan's strict time bound (no 1e-6 s margin)
strict=$(mktemp -d)/strict.py
sed 's/b <= dur + 1e-6)/b <= dur)/' experiments/d01_blind_replay.py > "$strict"
"$work/env/bin/python" -I "$strict" "$work/03" "$work/04" "$work/05" "$work/07" --out "$work/strict.json"
```

The script checks all four MD5 values and stops on a mismatch or failed admission. Both outputs
should equal [the committed JSON](2026-12-22-d01-blind-replay.json) except `cpu_seconds`. The
11 synthetic tests check the software only. The end-to-end test needs SoundFile. The blinding
extract is reproduced by the `awk` command in the plan, at the base commit.

### Sources and permission

S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines Waldecker,
Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm, *Dog play pant: An
annotated dataset of dog vocalizations during dog-human social play*, Zenodo,
[10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30
([dataset paper](https://www.nature.com/articles/s41597-026-09095-x)). Collection was at the
BARKS Lab, Eötvös Loránd University. Louisa Pillwax, Csenge Reisinger and Liene Kruskopa
annotated, and Paula Pérez-Fraga reviewed. The terms are
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the readme reports caregiver
consent for sharing and reuse. That permits this analysis and adaptation with credit and a notice
of changes. **Subset:** files 03, 04 (SecondLayer tables only), 05 and 07, all 30 sessions.
**Actions:** read locally from the archives, channels averaged, audio reduced to frame energies
and RMS envelopes in memory, proposals matched to the reviewed intervals. Nothing was fitted,
stored or redistributed. **Published:** only aggregate counts, scores, intervals and anonymous
per-dog rows numbered by reference count, plus original code. **Not published:** audio, file
names, dog codes or names, dates, features, proposals or per-event matches. No video was used.
No other external input was used. The parent record and code (PR #3) are project material.
No gap.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: D01; parent
  [PR #3](https://github.com/lazarevtill/pets2human/pull/3); plan commit
  `8b8e493c0f0f73db0f6f88fac79eb8ce8f843f27905604e576010d13f46e81c8`; this
  [PR #61](https://github.com/lazarevtill/pets2human/pull/61).
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward and analyst; one agent filled these three roles in sequence. Checker: a
  second Claude agent (Opus 5.5) checked head `803415c` on 2026-12-22. It was not blind (it
  read the PR). Result: pass with minor issues.
- Output from each role and unresolved responsibility: the steward verified the four MD5 values,
  rights and admission (in the script). The analyst wrote the code from the extracted plan,
  committed it, scored once and then diffed against the parent. The checker reran the replay on
  the local S02 archives with the pinned versions; the output was byte-identical to the committed
  JSON except `cpu_seconds`. It compared every number in the record, PR, LOG and
  DISCOVERY_REVIEWS with the JSON and with `experiments/d01/result.json`, confirmed the commit
  order, the unchanged frozen plan and the blinding-extract SHA-256, and ran the tests and link
  checker. Its two minor issues were fixed in the cleanup that followed: the handoff notes that
  still said the checker was pending, and the undisclosed 1e-6 s margin in the admission time
  bound (now stated under Result, with a strict-bound rerun that gives the same JSON).
  Unresolved: the parent's next test on fresh sessions.
- Independent replay or self-check: this is a blind re-implementation of PR #3 on the same
  recordings by a different agent, with the same accountable contributor. It reproduced every
  published number. The two-matcher recount inside it is a self-check. The check above is by
  another agent for the same contributor, not an independent person. There is no fresh-data
  replication.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md#contributions),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md):
  no discovery changed. PR #3's computation is confirmed, and its inconclusive verdict stands.
