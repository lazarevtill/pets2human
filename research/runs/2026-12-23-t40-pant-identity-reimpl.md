# Run: does an independent reimplementation reproduce the T-40 play-pant identity score without the original code?

Current status: **supported within scope: reproduced** ([results](#results-scored-once-on-2026-12-23)).
The plan below is kept as frozen in `cca84af`. An [independent check](https://github.com/lazarevtill/pets2human/pull/90#issuecomment-7979495732) reproduced the run;
text fixes after it are listed in [Changes after independent check](#changes-after-independent-check-on-2026-12-23).

## Frozen plan · 2026-12-23

- Status: **proposed** (frozen plan; nothing scored)
- Species and scope: dogs; S02 only; the 10 young dogs that T-40 scored, in play with a person in
  one laboratory, each dog recorded on one day. A check of T-40's computation on the same
  recordings. Not a replication on new dogs. No claim about meaning, affect or intent.
- Contributor GitHub handle and agent's role: @lazarevtill is the accountable owner. Claude Code
  (Opus 5.5), one agent of loop cycle 3, is track owner for this test, data steward, analyst and
  first self-check. An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: base `9c9343b9d8288508bc0a05d5d735f003b34a85bf`
  (origin/main). Python 3.13.13, NumPy 2.4.6, SciPy 1.17.1, SoundFile 0.14.0 (the shared loop
  venv), CPU. 2026-12-23. Command, once the harness exists:
  `python -I experiments/t40_pant_identity_reimpl.py AUDIO_ZIP ANNOTATIONS_ZIP METADATA_CSV --out OUT.json`
- Dataset source, pinned version and permitted use: S02, Dog play pant, Cuaya and coauthors,
  Zenodo [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (Zenodo record licence `cc-by-4.0`,
  checked through the records API on 2026-12-23). The readme reports caregiver consent for public
  sharing and reuse. The licence permits local analysis and adaptation with credit.
- Creator, collection and annotation credits, source and terms links, changes and applicable
  notices: see the [S02 ledger entry](../../SOURCES.md#s02-dog-play-pant). BARKS Lab, Eötvös Loránd
  University; annotation by Louisa Pillwax, Csenge Reisinger and Liene Kruskopa; review by Paula
  Pérez-Fraga. Changes: audio decoded, averaged, resampled, cut into windows and reduced to
  cepstral summaries in memory. No source file is redistributed.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  release files below, fetched with `curl -fL` from the Zenodo records API on 2026-12-23. The
  publisher MD5 matched before any read.

  | Release file | Bytes | MD5 (publisher) | SHA-256 |
  | --- | --- | --- | --- |
  | `03 Play session recordings.zip` | 376,734,434 | `655f4ea80ebdc1c2cd5ac0c7eee4b5d3` | `339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389` |
  | `04 Annotations.zip` | 123,181 | `d6905fd9a6db21afa96b91a3d58a311d` | `01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5` |
  | `05 Metadata.csv` | 7,555 | `21081dc58e2d158512462b768ec0b2e7` | `20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e` |
  | `07 Readme.txt` | 7,855 | `6b4e5ef1655379419db3ac5448d61687` | `221f4f8a3450d553a0f439e453766ac852feaa2d3371a6d4fe2edec4fe5472b3` |

  Not fetched: `02 Raw recordings.zip` (43 GB), video, file 06 and the participant image.
  Non-commercial research. Public outputs are counts, accuracies, intervals and p-values only, with
  dogs numbered by rank. No audio, file names, dog codes, names, dates, features, distances or
  per-event outputs.
- Documented basis for each step and any unresolved gap: the Zenodo licence and readme above; the
  S02 ledger. No new source ID. No gap for this use.
- Labels and meaning: a `calls`-tier `Pant` interval of the reviewed layer (`SecondLayer`) is an
  observed vocal event chosen by ear. A `noise`-tier `Human` interval marks a human sound. Dog
  identity comes from the metadata. Session number and recording date are metadata. None of these
  is a situation or intent label.

### Question

T-40 ([PR #40](https://github.com/lazarevtill/pets2human/pull/40)) found that play pants matched
each dog's own first-session profile in later sessions with pairwise accuracy 0.693 (0.619 to 0.776),
against 0.582 for same-session background; Δ 0.110 (0.026 to 0.199); same-date pairs 0.534.
A checker replayed the same code with identical output. Nobody has rebuilt it.

Rebuilt only from T-40's frozen plan text, without its code or outputs, does the S02 play-pant swap
score again show vocal pairwise accuracy near 0.69 and a lead over same-session background whose
interval stays above 0?

A match removes implementation error as an explanation for this result. It does not remove the
recording-day confound that T-40 itself reports. A mismatch would correct or withdraw the README
finding "Matching dogs across play sessions of one day".

### Blinding and independence

- The only T-40 text used is the plan as frozen in `876be69`:
  `git show 876be69:research/runs/2026-12-22-s02-pant-identity-sessions.md` (176 lines, SHA-256
  `8351b0bd128b4cb27341d09e1bd83f5ad0074a7e7c2fe627174643b7293a6501`). That commit adds only the plan.
- Not opened before scoring: `experiments/s02_pant_identity.py`, `tests/test_s02_pant_identity.py`,
  T-40's JSON, the #40 diff, the current version of T-40's run record and its checker notes.
  I also did not open any other S02 experiment code or the C01 cepstral code that the T-40 plan
  names as its feature source. The features are written from the plan text alone. I read the
  header and constants of `experiments/d01_blind_replay.py` (a D01 module) for repository
  conventions only.
- Known before scoring: the headline numbers above (README and task text), and the SOURCES.md use
  row of #40 ("pant and background windows were cut, summarized as cepstra and compared by dog").
  So the rebuild is blind to code, not to the result.
- Not the D01 collar-microphone work (#41, #81, and the other loop agent's follow-up on #41's ten
  dogs). This test uses the room-microphone session files (03) and reviewed pant annotations.

### Eligibility and groups (T-40's rules)

- Event: a reviewed `calls` / `Pant` interval lasting at least 0.2 s.
- Session 1: the dog's lowest session number. Later sessions: all others.
- Eligible dog: two or more sessions, at least 5 events in session 1 and at least 5 in later
  sessions together, counted after background pairing.
- Groups are dogs. Profiles come from session 1; later sessions are held out for testing. Every
  pair of eligible dogs is scored.
- Stop without a score if a checksum fails, a session cannot be decoded, or fewer than 3 dogs are
  eligible.

### Measurement (T-40's rules)

Decode each session from file 03, average channels, scale to the 16-bit range, resample 48 kHz to
16 kHz with `resample_poly` (up 1, down 3). Vocal window: 0.5 s from the pant onset, cut at the
pant's end if shorter. Background window: a clean 0.5 s window on a 10 ms grid in the same session,
with no annotation of either layer (any tier, any label) within 0.5 s; each event takes the clean
window whose centre is nearest its onset, ties to the earlier one; if a session has no clean 0.5 s
window, 0.3 s windows; an event without any clean window is dropped from both arms. Features: 25
cepstral values per window (below). Scaling: z-score per arm on all eligible dogs' session-1 rows.
Profile: mean of a dog's scaled session-1 rows. Distance: squared Euclidean.

### Ambiguities resolved before scoring

My reading of the T-40 plan text, fixed here. A1 to A17 apply to the primary run.

1. **A1 Event label.** `tier` equals `calls` and `text` equals `Pant` after stripping spaces,
   case-sensitive. Duration `tmax − tmin ≥ 0.2` s, no tolerance.
2. **A2 Keys.** Files are matched to metadata rows by the stem of `Audio_file`. Dog is `ID_dog`;
   session order is the integer `Session`; recording date is the `Recording_date` string.
   SecondLayer table `<stem>.Table`, FirstLayer table `<stem>.Table.1.selections.txt`.
3. **A3 Audio.** SoundFile float64 samples, channel mean, times 32768. `scipy.signal.resample_poly(x, 1, 3)`
   with its default window, on the whole session once.
4. **A4 Time to sample.** Index = `floor(t × 16000 + 0.5)`. Vocal window covers samples
   `[index(onset), index(min(onset + 0.5, tmax)))`, clipped to the signal. Fewer than 400 samples
   after clipping drops the event (not expected).
5. **A5 Background candidates.** Starts at `k × 0.01` s (sample `k × 160`) with the whole window
   inside the resampled signal. Clean if every annotation interval `[a, b]` of either layer
   (SecondLayer `tmin`/`tmax`; FirstLayer `Begin Time (s)`/`End Time (s)`, every row) has
   `b ≤ s − 0.5` or `a ≥ s + L + 0.5`. A gap of exactly 0.5 s counts as clean. The 0.3 s fallback
   keeps the 0.5 s guard and applies per session.
6. **A6 Pairing.** Window centre `s + L/2`; minimise `|centre − onset|`; ties to the smaller `s`.
   An event's paired window is used once per event, so a shared window can appear more than once
   in the background arm, and both arms have the same events.
7. **A7 Features.** Per window: subtract the mean; frames of 400 samples at starts `0, 160, …` while
   the frame fits, no padding; periodic Hann (`scipy.signal.get_window("hann", 400)`); power
   `|rfft(frame, 512)|²`, not normalised; 20 triangular filters with peak 1 and no area
   normalisation, on 22 points equally spaced in HTK mel (`2595 log10(1 + f/700)`) from 100 to
   7600 Hz, weights evaluated at bin frequencies `k × 16000 / 512`; `log(E + 1)`; DCT-II
   `norm="ortho"` over the 20 bands, coefficients 0–12. Output: mean over frames of 1–12, then
   population SD of 0–12 (25 values).
8. **A8 Scaling.** Mean and population SD over session-1 rows of all eligible dogs, per arm.
   An SD of 0 becomes 1. (ddof scales every feature alike, so it cannot change a comparison.)
9. **A9 Eligibility order.** Events are cut and paired first, then dogs are judged eligible, then
   scaling uses eligible dogs only.
10. **A10 Pair accuracy.** For dogs a and b, a's share is the mean over a's later-session events of
    1 if the distance to a's profile is smaller than to b's, 0.5 if exactly equal, else 0. Pair
    accuracy = (share a + share b) / 2. Pairwise accuracy = the plain mean over all pairs.
11. **A11 Random numbers.** One `numpy.random.default_rng(20261221)` stream: first the bootstrap
    draws as `integers(0, n, size=(10000, n))`, then 10,000 calls of `permutation(n)`.
12. **A12 Bootstrap.** In each draw, average the fixed pair accuracies over all position pairs
    `p < q` of the draw whose dogs differ, repeats counted. Δ per draw = vocal − background on the
    same draw. Interval: `numpy.percentile` (linear) at 2.5 and 97.5. A draw with one distinct dog
    is skipped (not expected).
13. **A13 Permutation.** Under permutation π, dog a's profile is the session-1 profile of dog π(a);
    test events and scaling stay. The same π serves both arms. p = (1 + count of statistics ≥
    observed − 1e-12) / 10,001, for vocal, background and Δ.
14. **A14 Subsets.** Same-date pairs share the `Recording_date` string. The stereo dog is the
    eligible dog whose metadata `Channels` is 2. Subset numbers are plain means of the fixed pair
    accuracies, without intervals.
15. **A15 No human overlap.** A test event is kept if its vocal window `[onset, end)` overlaps no
    SecondLayer `noise` / `Human` interval (`a < end` and `b > onset`). Profiles unchanged. Pairs
    where a dog keeps no test event are skipped and counted.
16. **A16 1-of-N.** Each test event goes to the nearest of all profiles (first on ties). Balanced
    accuracy = mean over dogs of the share named correctly. Chance 1/n.
17. **A17 Counts.** Events per session group (session 1, later), events dropped and why, distinct
    background windows used, how many 0.3 s.

### Primary quantities and decision rule (fixed before scoring)

Primary: reimplemented vocal pairwise accuracy V and Δ = vocal − background, with the 95% dog
bootstrap interval of Δ. Published reference: V = 0.693, Δ = 0.110.

- **Reproduced:** |V − 0.693| ≤ 0.02, |Δ − 0.110| ≤ 0.03 and the Δ interval's lower end > 0.
- **Not reproduced (falsifier):** the Δ interval's lower end ≤ 0 (the interval includes 0 or lies
  below it), or |V − 0.693| > 0.05.
- **Partly reproduced:** anything else.

T-40's own decision rule is also applied to these numbers and reported: supported within scope
(same day) if the Δ lower end > 0, p(Δ) ≤ 0.05 and same-date vocal > 0.5; recording-day confounding
if the first two hold but same-date vocal ≤ 0.5; contradicted if the Δ upper end ≤ 0; else
inconclusive.

Forecast: reproduced, with V and Δ each within 0.01 of the published values.

### Also reported (cannot change the verdict)

T-40's frozen checks, recomputed: eligibility counts (expected 10 dogs, 45 pairs, 4 same-date
pairs); 1 same-date pairs, 2 different-date pairs (vocal, background, Δ); 3 no human overlap
(vocal, events kept); 4 without the stereo-microphone dog (36 pairs); 5 1-of-N naming, both arms;
6 counts (A17). For checks 1, 2 and 4 the published numbers known to me are same-date vocal 0.534;
the others are unknown to me.

Robustness checks named now:

- **R1 Largest group.** Δ and V with each dog's pairs removed in turn (scaling and profiles kept),
  minimum and maximum, and the value without the dog with the most test events.
- **R2 Reading sensitivity.** Point estimates of V and Δ with a symmetric Hann window
  (`numpy.hanning`) instead of A7's periodic one; and the Δ interval with the bootstrap averaged
  over distinct drawn dogs only instead of A12's repeats. These show whether my readings, not the
  data, could explain a gap to the published numbers.

Exploratory, only after the primary run is committed: open T-40's code and JSON, list every
difference from my readings, and if numbers differ, rerun with T-40's choices to locate the gap.

### Data already inspected (before this commit)

- Zenodo record metadata (file list, sizes, MD5, licence). The readme in full.
- Metadata: column names; the pre-plan recount below. Annotation tables: column names and the first
  rows of one table in each layer.
- Pre-plan recount from metadata, annotations and WAV headers (no audio samples decoded, no feature
  computed): 30 sessions, 17 dogs, 10 with two or more sessions; all 10 eligible, 45 pairs,
  7 recording dates; two dates hold 2 and 3 eligible dogs, so 4 same-date pairs; one eligible dog
  is stereo; one date per dog; all sessions 48 kHz; every eligible session has at least 2 clean
  0.5 s stretches, so no 0.3 s fallback; 287 pants of at least 0.2 s in session 1 and 513 later
  (823 pants in the 23 eligible sessions before the 0.2 s rule). This matches T-40's metadata
  recount.
- This agent has computed no acoustic feature on S02 and has not seen T-40's code or outputs.

### Stop rule and budget

Score once from the commit that adds the harness. Two threads, `nice -n 10`, under 10 minutes.
Results go to a payload-free JSON next to this record. Any deviation from this plan is reported
as such.

### Known limits before scoring

- Same recordings and same accountable owner as T-40; only the code is new. A match cannot test
  whether the identity result generalises.
- The rebuild knows T-40's headline. My readings A1–A17 were fixed without seeing T-40's code,
  but not without knowing what number the code gave.
- T-40's own limits stay: 10 dogs, 4 same-date pairs, one day per dog, background outside the pant.

## Additions after the plan commit, before scoring

Found while writing the harness, fixed in the harness commit, before any real-data score:

- **A18 Dog order for the random draws.** The plan did not say which dog gets which index in the
  bootstrap and permutation draws. Indices follow the sorted `ID_dog` strings. The order changes
  the exact draws, not their distribution.
- **A9, wording.** "Two or more sessions" and "session 1" come from the metadata rows of the dog,
  not from the sessions that keep events. This is T-40's text; the first draft of the harness
  counted sessions from kept events.

A synthetic end-to-end test (planted identity on 4 fake dogs) ran before scoring. No real-data
score had been computed when these were fixed.

## Results, scored once on 2026-12-23

Scored once from harness commit `c2e60a8` (script SHA-256
`b078acbc3b2ec9c9ffd14e814ae152b72639337956ae4f6c4c8504762d9e2a53`, unchanged since), 30 s on two
threads. Output: [2026-12-23-t40-pant-identity-reimpl.json](2026-12-23-t40-pant-identity-reimpl.json)
(SHA-256 `25c87be706db6e58ac403d22c2410de73ea89b35c0df80913229b7042c15b422`), committed in `72425e5`
before T-40's code or JSON was opened.

**Counts.** 30 sessions read; 10 eligible dogs, 23 sessions, 45 pairs, 7 dates, 4 same-date pairs,
1 stereo dog. 287 session-1 events and 513 test events (12 to 108 per dog). No event dropped; no
0.3 s background; 403 distinct background windows. All as planned.

**Primary** (10,000 dog draws, 10,000 profile permutations, seed 20261221):

| Arm | Pairwise accuracy | 95% dog interval | One-sided p | T-40 published |
| --- | --- | --- | --- | --- |
| Vocal | 0.6928 | 0.6191 to 0.7760 | 0.0001 | 0.693 (0.619 to 0.776) |
| Background | 0.5823 | 0.4710 to 0.6873 | 0.055 | 0.582 |
| Δ = vocal − background | 0.1105 | 0.0250 to 0.1993 | 0.0225 | 0.110 (0.026 to 0.199) |

**Decision (frozen rule): reproduced.** |V − 0.693| = 0.0002 ≤ 0.02; |Δ − 0.110| = 0.0005 ≤ 0.03;
the Δ interval's lower end is 0.025 > 0. The forecast (both within 0.01) was met. T-40's own rule
applied to these numbers gives the same verdict as T-40: supported within scope (same day), with
same-date vocal 0.534 just above 0.5.

**T-40's frozen checks, recomputed** (cannot change the verdict):

| Check | Pairs | Vocal | Background | Δ |
| --- | --- | --- | --- | --- |
| 1 Same-date pairs | 4 | 0.534 | 0.442 | 0.092 |
| 2 Different-date pairs | 41 | 0.708 | 0.596 | 0.112 |
| 3 No human overlap (474 of 513 test events kept) | 45 | 0.706 | – | – |
| 4 Without the stereo-microphone dog | 36 | 0.659 | 0.536 | 0.123 |
| 5 1-of-10 naming, balanced accuracy (chance 0.10) | – | 0.307 | 0.170 | – |

**Robustness checks named in the plan:**

- R1 largest group: removing one dog's pairs at a time keeps vocal at 0.659 to 0.714 and Δ at
  0.090 to 0.130. Without the dog with the most test events: vocal 0.705, Δ 0.110.
- R2 reading sensitivity: a symmetric Hann window gives vocal 0.6929, background 0.5825, Δ 0.1105.
  A bootstrap over distinct drawn dogs gives a narrower Δ interval, 0.034 to 0.178. Neither
  changes the decision.

### Exploratory, after scoring: diff against T-40's code

After `72425e5` I read `experiments/s02_pant_identity.py` and T-40's JSON. The two codes agree on
every rule I listed, with two differences:

1. **Window shape.** T-40 uses a symmetric Hann window (`numpy.hanning`); A7 chose a periodic one.
   This moves the point estimates by at most 0.0002.
2. **Permutation draws.** T-40 draws all permutations at once as `argsort` of `rng.random`, with the
   identity as row 0; A11 called `rng.permutation` 10,000 times. Same p formula, different draws.
   This moves the background p from 0.052 to 0.055 and the Δ p from 0.024 to 0.022.

The bootstrap draws were already identical (same generator, same call, same dog order). Smaller
readings that gave the same counts here: T-40 treats any `Human` text as human (A15 required the
`noise` tier), uses Python `round` for sample indices, and defines the odd microphone from the
`Microphone` column, not `Channels`. With both choices switched to T-40's
(`experiments/t40_pant_identity_reimpl_explore.py`, output
[exploratory JSON](2026-12-23-t40-pant-identity-reimpl-exploratory.json), SHA-256
`8e4081555e8f6150cf6d181386f8a854b3db5f3870aae22da78a012df2817faa`), this code gives every published
primary number to 5 decimals: vocal 0.69293 (0.61902 to 0.77632), background 0.58246 (0.47120 to
0.68732, p 0.05219), Δ 0.11048 (0.02554 to 0.19908, p 0.024). The checks also match T-40's JSON to
the precision shown above. One wording slip in T-40's plan: it calls the `S`/`G` file-name letter a
"partner letter"; the readme says it codes the microphone. Its check 4 used the metadata, so no
number changes.

### Interpretation

- Control outcome and plausible remaining confounds: the background arm and the frozen checks behave
  as in T-40. Background alone nearly identifies dogs (0.58, p 0.055). Recording day stays a
  plausible confound: the only 4 same-date pairs, from 2 dates, score 0.534 against 0.708 for
  different-date pairs. This rebuild cannot test that; it reuses the same recordings.
- Conclusion, no stronger than the evidence: a coding error in T-40's script is unlikely. A
  second implementation written from the plan text alone gives the same result within 0.0005, and
  the remaining gap comes from two documented readings. The scientific claim is unchanged: in these
  ten dogs, later-session pants match the dog's own first-session profile more often than
  same-session background does, within one day, with a weak day control. Nothing here says what a
  pant means.
- Evidence strength: strong for computational reproducibility on the same data; adds no new
  biological evidence. Not blind to the headline.
- Limits: same recordings, same accountable handle and the same agent family as T-40, so this is a
  replay by new code, not a replication. 10 dogs; 4 same-date pairs. My readings were fixed before
  seeing the code but after knowing the published numbers. Both codes follow the same plan text, so
  an error shared with the plan would not show. The checker's exploratory pre-onset window (below)
  leaves unannotated sound near the pant open as a source of the identity signal.
- One next discriminating test: run this harness, unchanged, on new permitted play recordings in
  which each dog is recorded on two or more days and each day has two or more dogs. The decisive
  number is vocal minus background on same-day pairs scored across days. If it stays above 0, a
  dog-specific pant survives the recording day; if it falls to 0, T-40's lead is the day. Add the
  unannotated 0.5 s before each pant as a third arm, so sound near the pant is controlled.

### Reproduction

From a clean worktree at this PR's head, with S02 files 03, 04 and 05 from the Zenodo record in a
private folder `$D` outside Git (MD5 above):

```sh
python3.13 -m venv env && env/bin/pip install numpy==2.4.6 scipy==1.17.1 soundfile==0.14.0
env/bin/python -m unittest tests.test_t40_pant_identity_reimpl -v
OMP_NUM_THREADS=2 env/bin/python -I experiments/t40_pant_identity_reimpl.py \
  "$D/03 Play session recordings.zip" "$D/04 Annotations.zip" "$D/05 Metadata.csv" --out primary.json
OMP_NUM_THREADS=2 env/bin/python -I experiments/t40_pant_identity_reimpl_explore.py \
  "$D/03 Play session recordings.zip" "$D/04 Annotations.zip" "$D/05 Metadata.csv" --out explore.json
```

`primary.json` should equal the committed JSON apart from `runtime.seconds`.

## Changes after independent check on 2026-12-23

A separate checker agent replayed head `d9dfbe5`
([check](https://github.com/lazarevtill/pets2human/pull/90#issuecomment-7979495732)). It wrote down
its own numbers first, got JSON identical to the committed files and passed the full suite. It
found no problem with the numbers, the verdict or the process. It asked for three text fixes and
reported one exploratory rival. Earlier sections changed only in the status line, Interpretation
(conclusion, limits, next test) and Handoffs. No number, script, test or JSON changed.

1. **SOURCES.md use row was inaccurate.** It said the 23 sessions of the 10 eligible dogs were
   decoded and cut into 800 pant and 800 background windows. The harness decodes all 30 sessions
   and summarises all 1,260 pants of at least 0.2 s plus 1,260 paired background windows. 800 of
   each enter the score (JSON `sessions_read` 30, `pants_at_least_0_2_s_all_sessions` 1260). The row
   now says this. The use stays within CC BY 4.0.
2. **Overclaim.** The PR body, README and DISCOVERY_REVIEWS.md said the rebuild "rules out a coding
   error". Both codes follow the same plan text and come from the same agent family, so an error
   shared with the plan would not show. They now say it "makes a coding error in T-40's script
   unlikely". The same change was made in [Interpretation](#interpretation), which said "T-40's
   numbers are not an artefact of its code", and in the proposed discovery impact, which said
   "independently reimplemented". The frozen plan sentence "A match removes implementation error as
   an explanation" stays as written; read it with this limit.
3. **"Independent check pending"** in LOG.md, DISCOVERY_REVIEWS.md, the run record and the PR body
   now links to the check.
4. **Exploratory rival, the checker's own analysis** (not rerun by me; numbers from the check). Where
   the 0.5 s right before a pant has no annotation (246 events, 6 dogs), that window matched dogs at
   0.631, between background 0.554 and pants 0.730. Pant minus pre-onset was 0.098 (−0.064 to
   0.229). The subset is too small to decide. So unannotated sound near a pant may carry part of
   the identity signal. This fits T-40's existing "other loud dog-specific sound" limit. It is now
   in the limits, and the next test adds this window as a third arm. The checker's other rivals did
   not explain the lead: length-matched background Δ 0.123 (0.037 to 0.215), unit-RMS windows Δ
   0.114 (0.029 to 0.200), and single cues (pant duration, window length, window level) 0.530 to
   0.551, all below background. The verdict stands.

Rerun after the fixes, from `d9dfbe5` code (shared venv, same versions as above): the primary
script gave JSON equal to the committed file apart from `runtime.seconds`. The exploratory script
gave a byte-identical file (SHA-256 `8e408155…`). `python -m unittest discover -s tests`: 496 tests,
OK, 1 skipped.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-40. Parent: PR #40, plan
  `876be69`. This test: plan `cca84af`, harness `c2e60a8`, primary result `72425e5`, draft
  [PR #90](https://github.com/lazarevtill/pets2human/pull/90).
- Track owner / data steward / analyst / checker: track owner, data steward, analyst and first
  self-check are one agent, Claude Code (Opus 5.5) in loop cycle 3. Accountable handle
  @lazarevtill. The independent checker was a separate agent ([check](https://github.com/lazarevtill/pets2human/pull/90#issuecomment-7979495732)).
- Output from each role and unresolved responsibility: steward: source pinned, licence checked,
  four MD5s matched, eligibility recounted from WAV headers and annotations before the plan.
  Analyst: harness, synthetic tests, one primary score, R1 and R2, the exploratory diff. Checker:
  replay, process and privacy review, exploratory rival checks. Unresolved: maintainer review.
- Independent replay or self-check; separate fresh-data replication if any: the [independent
  check](https://github.com/lazarevtill/pets2human/pull/90#issuecomment-7979495732) reran the PR's commands to identical JSON and passed the suite. The pre-plan recount (separate scratch code) and the harness gave the same counts; the
  exploratory run recomputed the primary reading through a second code path and matched. No
  fresh-data replication.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
  Proposed impact: the README T-40 finding is qualified (now reimplemented from its plan text); no
  number changes.
