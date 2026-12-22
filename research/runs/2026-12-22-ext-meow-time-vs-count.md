# Run: on uncut home recordings, does meow length follow elapsed time or the number of calls?

- Status: **on hold for an eligibility correction**. Original result withdrawn from consideration. Neither count nor elapsed time carries a 25% change in call length.
  Plan frozen in `995f8c9`; harness `f133679`; scored once. An independent check reproduced every number;
  its wording fixes are listed under "Changes after independent check (2026-12-22)".
- Species and scope: domestic cats. Recordings uploaded to Freesound and Wikimedia Commons (the S11 "wild"
  list) and to iNaturalist (S88, provisional ID). Each upload is taken as one uncut recording. CatMeows (S03)
  is used only to validate the call detector.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as
  the owner's agent, data steward, analyst and first checker. An independent checker agent reviews afterwards.
- Repository commit, runtime version, date, command: branched from `49cad9a`; Python 3.13 with
  `experiments/meow_time_vs_count_requirements.txt`; 2026-12-22; commands under "Reproduce".

## Question

[T-8](2026-12-21-cat-call-order.md) found no shared change in meow length with call order in 10 CatMeows
homes (tau −0.042, −0.159 to 0.131). Its next step was to ask, on recordings with clock times, whether a
trend follows elapsed time or the number of calls already made.

Here: in recordings with 4 or more detected calls, does a call's count in the series predict its duration
once the time since the first call is held fixed? And does elapsed time predict duration once the count is
held fixed?

This is about call length only. It says nothing about what a call means.

## Change from the planner's outline (decided before any audio was opened)

The outline asked for a partial Kendall tau. In every recording, call index and elapsed time rise together.
Their ranks are identical, so their Kendall tau is exactly 1, and the partial tau divides by zero. It is
undefined, not merely wide.

Only the spacing of calls separates count from time: uneven gaps inside a recording, and different call
rates between recordings. So the primary test uses values, not ranks. It is one least-squares fit of log
duration on index and elapsed time, within recordings, pooled over uploaders. Under collinearity this fit
stays unbiased and its intervals widen. A rank method on residuals would instead shrink both partials toward
zero, and could fake "inside the margin".

The margin stays T-8's: a 25% change from the first to the last call. T-8 used tau ±0.25 as a stand-in for
that change. On the log scale the margin is ±log 1.25 = ±0.223, that is −20% to +25%.

## Competing explanations

| Explanation | What the data would show |
| --- | --- |
| Duration follows the number of calls | Count effect beyond the margin; time effect near zero |
| Duration follows elapsed time | Time effect beyond the margin; count effect near zero |
| No strong trend (T-8 extends to new recordings) | Both effects inside the margin |
| Level or distance drifts during the recording | Background control has a trend; threshold duration moves, duration within 15 dB of peak does not |
| The detector counts speech or other sounds | The result changes when only YAMNet cat-scored calls are kept |
| Count and time are too collinear here | Both intervals wide: inconclusive |

## Data

- **S11 wild list.** ATHARV-IIT-BOMBAY, meow-decoder, commit `ca63738bd8dfe36bd1c9ab1ebca8ee4976a0889d`,
  [`benchmark/wild_labels.csv`](https://raw.githubusercontent.com/ATHARV-IIT-BOMBAY/meow-decoder/ca63738bd8dfe36bd1c9ab1ebca8ee4976a0889d/benchmark/wild_labels.csv),
  SHA-256 `eb3af882c63cabd1c5f25c91a164d3524523456934906ed9cb86b7817771bc84`, MIT. 179 rows from 135 uploader
  names: 123 Freesound previews (MP3) and 56 Wikimedia Commons originals. Each clip keeps its uploader's licence.
- **iNaturalist (S88, provisional).** Observations of *Felis catus* (taxon 118552) with sounds, created up to
  2026-12-22: `https://api.inaturalist.org/v1/observations?taxon_id=118552&sounds=true&created_d2=2026-12-22&sound_license=cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa&order_by=id&order=asc`.
  This is the query Q20 uses. Fetched once by this batch's data steward: 419 sound files from 343
  observations (cc0 72, cc-by 33, cc-by-sa 3, cc-by-nc 304, cc-by-nc-sa 7). No-derivative and unlicensed
  sounds were left out by the query. Private manifest SHA-256 `01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e`;
  observation pages `7e98b724…` and `da9cbe4c…`. Each file's SHA-256 is checked against the manifest.
- **S03 CatMeows 1.0.2**, detector validation only: `dataset.zip` MD5 `b5fa911bcd6514e39dfef6876f747df4`,
  `extras.zip` MD5 `7663bb5e1de2c808beeb202a52dc99ab`, both checked. The harness also checks the pinned file
  sets, reusing T-8's checks.
- **S65 YAMNet** for check 4, SHA-256 `4d8b4a53…`, Apache 2.0, run unchanged.

## Licence basis

- Wild list: MIT. Clips: CC0, public domain, CC BY, CC BY-SA or CC BY-NC, each as its uploader states. Local,
  non-commercial analysis with credit is allowed under each. Clips under any other licence are left out.
- Freesound previews are fetched only from the listed URLs, served without login, at most 1 request per
  second. If any answers with HTTP 401 or 403, all Freesound clips are dropped and the counts reported.
  Commons originals: the listed URLs, same rate, a generic client name.
- iNaturalist: each sound's own CC licence, as above. Non-commercial research, with credit.
- S03: CC BY-NC 4.0 (Zenodo record), non-commercial research, detector validation only.
- Published: aggregate numbers and original code only. No audio, file names, titles, uploader names, logins,
  places or descriptions. Credits per clip stay in a private manifest outside Git; the run record credits the
  sources and platforms in aggregate.

## Eligibility (frozen)

S11 rows:

1. Drop label `human` (people imitating cats), `purr` and `hiss` (not meow series).
2. Drop licences outside CC0, public domain, CC BY, CC BY-SA and CC BY-NC (any version). This drops one GFDL row.
3. Drop rows whose title or evidence text names more than one cat (rule below).

iNaturalist sounds:

1. All 419 sounds of the frozen query.
2. Drop sounds whose observation description names more than one cat (rule below).

Both:

- **More than one cat**: a case-insensitive whole-word match of any of: cats, kittens, kitties, two, three,
  four, both, pair, fight, fighting, fights, each other, another cat, other cat, mother, mom, litter.
- Exact byte duplicates (same SHA-256) are dropped after the first.
- Decoded length at least 10 s.
- At least 4 complete detected calls. A call that touches the first or last frame is cut by the recording
  edge. It counts for index and time, but its duration is not an outcome.
- Uploader = platform plus uploader name or login. The uploader is the unit of resampling.
- **Blocked** if fewer than 20 eligible uploaders, with counts reported.

## Call detector (frozen, not tuned)

1. Decode with PyAV to mono (mean of channels) at 16 kHz.
2. Frames of 25 ms every 10 ms, Hann window. Power from 300 to 4000 Hz, in dB.
3. Floor: the 10th percentile of frame dB in the recording. Active frames: at least floor + 10 dB.
4. Join active runs separated by less than 0.1 s. Drop runs shorter than 0.15 s.
5. Onset: centre of the first frame. Duration: number of frames from first to last, times 10 ms.

## Gate 1: detector validation on S03, before any wild audio is opened

- Truth: the clip positions in the 30 uncut S03 recordings found by T-8's waveform matching (r > 0.98; T-8
  found 149). T-8's code is reused. Onset = start of the clip without its 0.5 s handles. Duration = clip
  length minus 1 s.
- Recall: share of true onsets with a detected onset within 100 ms. **Pass: at least 0.70.**
- Duration agreement: Kendall tau-b between detected and clip durations for matched calls. **Pass: at least
  0.50.** This is added to the outline: the test measures duration, so the detector must track it.
- If either fails: **blocked**. No wild audio is opened and nothing is scored.

## Primary test

For each eligible recording and each complete call: y = log duration; i = number of detected calls before
it; t = seconds since the first detected onset.

1. Centre y, i and t within each recording (recording fixed effects).
2. Weighted least squares without intercept: y = b·i + c·t. Each call weighs 1/√N, where N is the number of
   complete calls of its uploader. An uploader's total weight then grows as √N, as in T-8.
3. Effects as the change from the first to the last call of a typical recording: count effect B = b·K, time
   effect C = c·T. K is the median of (calls − 1) and T the median span from first to last onset, over
   eligible recordings. K and T come from detection alone.
4. 95% interval: percentile bootstrap over uploaders, 10,000 resamples, seed 20261222.

## Decision rule (frozen)

M = log 1.25 = 0.223. *Inside*: the interval lies within (−M, M). *Beyond*: the interval lies wholly above M
or wholly below −M.

- Both inside: **contradicted**. Neither count nor time carries a strong trend; T-8's bound extends to these
  recordings.
- Only B beyond: the number of calls carries the trend. Only C beyond: elapsed time carries it. Both beyond:
  both do.
- Anything else: **inconclusive**.
- A "carries the trend" outcome counts as supported within scope only if check 2 gives the same variable an
  interval on the same side of zero. Otherwise it is inconclusive, detector artefact not excluded.

Forecast (planner): blocked, or both inside.

## Checks, reported whatever they show

1. **Marginal trend, T-8 on new recordings.** Kendall tau-a of duration with call order in each recording;
   per uploader the mean weighted by calls − 1; across uploaders the mean weighted by √(total calls − 1);
   uploader bootstrap 95% interval. Inside ±0.25 repeats T-8's bound.
2. **Time within 15 dB of the call's own peak.** First to last frame of the call at or above its peak
   minus 15 dB. It does not depend on the recording threshold. Same fit and same rule.
3. **Negative control, background level.** Median dB of the frames below the threshold within 2 s of each
   call's centre. Same fit; effects in dB. A trend means level or distance changed, and threshold durations
   can follow it.
4. **Cat-scored calls only.** YAMNet on each eligible recording, 0.975 s windows every 0.1 s, after scaling
   as in [PR #21](2026-12-21-s02-speech-detectors.md). A call stays if, over windows centred inside it, the
   highest Cat, Meow or Caterwaul score exceeds the highest speech score (classes 0–18 and 24, as in PR #21).
   Re-index, reapply the 4-call and 10 s rules, refit.
5. **By source.** S11 clips and iNaturalist separately. Description only.
6. **Collinearity.** Median within-recording Pearson r of index and time, and the share of the pooled
   within-recording variance of each that the other does not explain.

## Calibration, in the same single run, before the primary fit

Durations are shuffled within each recording, which removes any link with order. Then a 25% first-to-last
change is planted along count (b = M/K) or along time (c = M/T), or nothing is planted. 200 data sets per
world, 1,000 bootstrap resamples each, seed 20261222. The share of each outcome is reported. It changes no rule.

## Already inspected before freezing

- T-8's record, code and results; T-18's audit of the wild list and iNaturalist; PR #21's YAMNet wrapper.
- Wild list: header, digest, and counts of labels, clarity, evidence texts (top 15), licences, hosts, file
  types and uploader names. One Freesound and one Commons URL answered a HEAD request without login.
- iNaturalist: the cache manifest totals and licence counts, the manifest header and the JSON field names.
  No description was read.
- No wild audio has been fetched, decoded or measured. The detector has not been run on S03.

## Known limits

- An uploader is not a cat or a home. Two uploaders could share a cat; one may record several cats.
- Uploads may be trimmed. "Count" is the count within the upload, not since the cat began calling.
- Detected calls are loud sound events. Speech and other sounds can enter; check 4 tests that.
- Freesound previews are lossy MP3. Situations are not controlled, and many recordings will be short.
- The detector is validated on one collar-microphone set, not on these recordings.

## Reproduce

From the repository root, with the S03 archives extracted outside Git:

```sh
pip install -r experiments/meow_time_vs_count_requirements.txt
python -m unittest discover -s tests
python -m experiments.meow_time_vs_count gate WAV_DIR SEQUENCE_DIR
python -m experiments.meow_time_vs_count fetch WILD_CSV WILD_DIR
python -m experiments.meow_time_vs_count audit WILD_CSV WILD_DIR INAT_DIR
python -m experiments.meow_time_vs_count score WILD_CSV WILD_DIR INAT_DIR WAV_DIR SEQUENCE_DIR YAMNET_DIR
```

`audit` prints counts only. `score` reruns the gate and stops if it fails. One scoring run.
WILD_CSV is the pinned wild list. INAT_DIR holds the frozen query's `sounds_manifest.tsv`, its
`observations/page_*.json` and `sounds/`; the harness checks each sound's SHA-256 against the manifest.
YAMNET_DIR holds S65's `yamnet.tflite`. The score run took about 10 minutes on two cores.
The [self-check](../../experiments/meow_time_vs_count_check/self_check.py) takes the first three paths
(about 5 minutes on two cores with the calibration added after the independent check).

## Results

Scored once, from `f133679`. [Aggregate output](2026-12-22-ext-meow-time-vs-count.json).
Everything above this heading is the frozen plan; only the status line and the reproduction notes changed.

**Verdict under the frozen rule: contradicted.** Over a typical recording (11 complete calls in 21 s), the
count effect and the time effect both lie inside the frozen margin (−20% to +25%). Neither carries a change
of 25% or more. The planner forecast this outcome.

**Gate 1, detector on S03.** 127 of the 149 located clips had a detected onset within 100 ms: recall 0.85
(pass at 0.70). Detected and clip durations agreed with Kendall tau-b 0.62 (pass at 0.50). The median detected
duration was 0.96 of the clip's. Of 164 detected calls, 77% lay within 100 ms of a located clip.

**Eligible recordings.** S11: 179 rows; 55 dropped by label (12 imitations, 30 purrs, 13 hisses), 1 by
licence (GFDL) and 30 as more than one cat; 93 fetched (74 Freesound, 19 Commons). iNaturalist: 419 sounds;
27 dropped as more than one cat. Of the 485 files, 4 were byte duplicates, 2 did not decode, 158 were under
10 s and 58 had fewer than 4 complete calls. **Kept: 263 recordings from 150 uploaders** (S11 50 recordings,
41 uploaders; iNaturalist 213, 109), 4,512 complete calls. The largest uploader holds 13% of the calls.

**Primary test.** K = 10 calls, T = 20.8 s.

| Measure | Uploaders | Count effect, first to last | Time effect, first to last | Outcome |
| --- | --- | --- | --- | --- |
| **Call length (primary)** | 150 | **+7.8% (+1.7% to +18.9%)** | **−6.1% (−17.1% to −0.5%)** | **both inside** |
| Check 2: time within 15 dB of peak | 150 | +8.8% (+2.2% to +19.6%) | −7.4% (−16.9% to −1.5%) | both inside |
| Check 4: YAMNet cat-scored calls | 99 | −0.3% (−5.7% to +16.8%) | +1.2% (−6.9% to +6.2%) | both inside |
| Check 5: S11 only (description) | 41 | +4.1% (−3.4% to +26.8%) | −2.8% (−25.6% to +3.9%) | not inside |
| Check 5: iNaturalist only (description) | 109 | +9.6% (+0.9% to +27.1%) | −7.6% (−22.3% to +1.2%) | not inside |

The margin is −20% to +25%, that is ±log 1.25.

**Other checks.**

- Check 1, T-8's statistic on these recordings: Kendall tau 0.017 (−0.018 to 0.050), 150 uploaders. Inside
  ±0.25 and much narrower than T-8's −0.159 to 0.131. Later calls are not longer or shorter overall.
- Check 3, background level near each call: count effect +0.015 dB (−0.29 to +0.34), time effect −0.002 dB
  (−0.43 to +0.33). The background did not get louder or quieter as calls went on.
- Check 4 kept 1,943 of the 4,512 calls (43%), in 142 recordings from 99 uploaders. The other calls scored
  higher for speech than for cat, or their recording fell under 4 cat-scored calls.
- Check 2 measures inside the call that the threshold found, so it can only shorten that call. The plan says
  it does not depend on the threshold; that is not fully true. (Added after the independent check.)
- Check 6, collinearity: within a recording, index and time correlate with median r 0.99; pooled within
  recordings r 0.97. Each explains all but 6% of the other's within-recording variance.

**Calibration** (durations shuffled within recordings, 200 data sets per world):

| Planted | Neither | Count | Time | Inconclusive |
| --- | --- | --- | --- | --- |
| Nothing | 100% | 0% | 0% | 0% |
| 25% along count | 5% | 3% | 0% | 92% |
| 25% along time | 4% | 0% | 5% | 91% |

A false "neither" at exactly 25% happened 4% to 5% of the time. The 3% to 5% of correct names says nothing
about collinearity. At exactly the margin, no rule of this kind can name the variable: a trend is called
"beyond" only when its whole 95% interval lies above the margin, and for an unbiased estimate that happens
about 2.5% of the time, whatever the collinearity. (Corrected after the independent check. The first version
read this as collinearity blocking attribution. An exploratory calibration with larger trends is under
"Changes after independent check".)

## Deviations

- T is the median span between the first and last complete call. The plan says "first to last onset". The two
  differ only where an edge call was cut.
- Four Commons files answered HTTP 429 on the first pass. The fetch was rerun a minute later for the missing
  files only; all four arrived. This happened before any wild audio was decoded.
- The harness was committed (`f133679`) while the scoring run was already reading it. The file was not
  edited between the start of the run and the commit.
- Checks 4 and 5 reuse the primary K and T, so all effects share one scale. The plan did not say.
- Noted after the independent check: the frozen licence basis lists CC0, public domain, CC BY, CC BY-SA and
  CC BY-NC, and says clips under any other licence are left out. But the frozen iNaturalist query also asks for
  CC BY-NC-SA, and its 7 CC BY-NC-SA sounds were used. That licence allows this local, non-commercial analysis
  with credit, and the SOURCES.md row lists it, so the use is permitted. The plan text was inconsistent.

## Self-check and exploratory checks (decided after scoring)

[Self-check output](2026-12-22-ext-meow-time-vs-count-selfcheck.json), from
[`self_check.py`](../../experiments/meow_time_vs_count_check/self_check.py). Same agent, so a self-check, not
an independent replay.

- A second route, weighted least squares on all calls stacked, gives the same effects: 0.0753 and −0.0626 on
  the log scale.
- *Exploratory.* The two effects are tied: their bootstrap correlation is −0.92. Their sum, the net change over
  a typical recording, is +1.3% (−4.1% to +2.9%). This agrees with check 1.
- *Exploratory.* Without the largest uploader: count +7.6% (+1.0% to +19.4%), time −5.9% (−17.4% to +0.2%).
  Both stay inside the margin; the time interval now includes zero.

**The small opposite effects are not a finding.** The primary intervals exclude zero in opposite directions:
a call is a little longer when more calls fit into the same time. But the effects are tied by collinearity,
vanish when only cat-scored calls are kept, and lose the time side without one uploader. Non-cat sounds,
or how the detector splits dense call runs, could produce them. The plan did not test this.

## Conclusion

In 263 uploaded recordings from 150 uploaders, neither the number of calls nor the time since the first call
carries a 25% change in call length over a typical recording of 11 calls and 21 seconds. The intervals stay
within about −17% to +19%. T-8's null extends to these independent recordings, with a narrower interval.

This does not show that no cat changes or that smaller changes are absent. At exactly the margin, no rule of
this kind can name the variable behind a trend. In an exploratory calibration added after the independent
check, trends of about 40% or more were named correctly 88.5% to 100% of the time, trends of 32% about half the
time, and the wrong variable was never named. It says nothing about pitch, situations or what a call means.

**For the translator:** a single call stays the input unit for duration. In these uploads, call length does
not change by 25% or more with count or with time over about 11 calls and 21 s. Smaller changes are not ruled
out: both primary intervals exclude zero.

**Evidence strength:** moderate for the bound (150 uploaders, a detector validated on S03, four checks
agree, and an independent checker reproduced every number). This result needs no attribution: neither
effect came near the margin. Collinearity (r 0.97) widens the intervals (half-widths 0.078 and 0.091 log
units). In the exploratory calibration it still let the fit name the variable behind a trend of about 40% or
more in 88.5% to 100% of data sets.

## Known limits after scoring

- Uploaders stand in for cats. Uploads may be trimmed, so the count starts at the upload.
- The detector was validated on 8 kHz collar recordings, not on these uploads. After the YAMNet cat filter
  and the 4-call rule, check 4 kept 43% of the calls. The verdict is the same with and without that filter.
- Check 2 is not fully independent of the threshold: it measures inside the call the threshold found.
- Freesound previews are lossy. Situations differ between recordings and are not modelled.
- Many uploads were short: 158 of 479 decodable files ran under 10 s.

## One next discriminating test

Use silent pauses for a direct contrast between count and time. Here the two share 94% of their
within-recording variance, and in the exploratory calibration trends of 32% were named only about half the
time. A pause moves time without adding calls. In recordings where a cat stops calling for 10 s or more and then
resumes, compare the calls just before and after the pause. If length follows elapsed time, it shifts by the
time effect of the pause. If it follows count, it does not shift. This could also test the small opposite
effects. Count such recordings first; this set may hold too few.

## Changes after independent check (2026-12-22)

An independent checker agent reran head `808dd6a`
([comment](https://github.com/lazarevtill/pets2human/pull/78#issuecomment-7939567073)). Every number
reproduced, and the verdict follows the frozen rule. It asked for six fixes; none changes the verdict. The frozen plan above is
unchanged. Earlier wording is quoted here; Git history keeps the rest.

1. **The calibration was read wrongly (major).** The first version said a planted 25% trend "was named
   correctly only 3% to 5% of the time". It read this as "Collinearity is the limit", "the data cannot
   separate them at that size" and "weak for telling count from time". That was wrong. At exactly the margin,
   a trend is called "beyond" only when its whole 95% interval lies above the margin. For an unbiased estimate
   that happens about 2.5% of the time, whatever the collinearity. The calibration paragraph, the conclusion,
   the evidence strength and the next test are reworded. An exploratory calibration with larger trends was
   added (below). It was decided after scoring and changes no rule.
2. **"Inside ±25%"** now reads "inside the frozen margin (−20% to +25%)" in the results, LOG.md and
   DISCOVERY_REVIEWS.md. Every interval lies inside it.
3. **The translator sentence** "A model need not track how many calls came before, or for how long, to read
   call length" went beyond the bound. It now states the bound only, and that smaller changes are not ruled out.
4. **CC BY-NC-SA.** The use is permitted, but the plan text was inconsistent. Noted under Deviations.
5. **Check 2** measures inside the call the threshold found, so it is not fully independent of the threshold.
   Noted under Other checks and Known limits after scoring.
6. **43%** is what remained after the cat filter and the 4-call rule. The PR body is fixed; this record had
   it right.

**Rerun after the fixes.** I fetched the 93 S11 clips again. Four answered HTTP 429 and arrived on a retry a
minute later; all 93 SHA-256 digests match the first fetch. I extracted S03 again (MD5s checked) and reran
`score` from the unchanged harness. Its output is byte-identical to the committed JSON. The self-check
reproduces every earlier field and adds the calibration below. Tests: 155 pass (29 skipped with the run venv,
49 without numpy).

**Exploratory calibration by planted size.** The frozen calibration's shuffling, with trends of 1, 1.25, 1.5
and 2 times the margin (on the log scale) planted along count or along time. 200 data sets per world, 1,000
resamples each, seed 20261222. [Output](2026-12-22-ext-meow-time-vs-count-selfcheck.json), key
`exploratory_after_check_calibration_by_planted_size`.

| Planted first-to-last change | Along count: count named | Along time: time named | Wrong variable named |
| --- | --- | --- | --- |
| +25% (the margin) | 2.5% | 4.5% | 0% |
| +32% (1.25 × margin) | 47% | 43% | 0% |
| +40% (1.5 × margin) | 98.5% | 88.5% | 0% |
| +56% (2 × margin) | 100% | 100% | 0% |

The rest were inconclusive, or "neither" at the margin (2% and 5%). The margin row repeats the frozen
calibration with a different random stream (3% and 5% there). The design names the variable behind a trend
of about 40% or more in most data sets and never named the wrong one. Collinearity widens the intervals but
does not block attribution at that size. The checker's own exploratory run, with 100 data sets per world,
gave 47% and 44%, 100% and 85%, and 100% and 100%.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-8, parent
  [PR #8](https://github.com/lazarevtill/pets2human/pull/8). Plan commit `995f8c9`; harness `f133679`;
  [PR #78](https://github.com/lazarevtill/pets2human/pull/78).
- Track owner / data steward / analyst / checker: @lazarevtill is accountable. One Claude Code agent
  (Opus 5.5) holds the steward, analyst and first-check roles. An independent checker agent reviewed head
  `808dd6a`.
- Output from each role: steward, eligibility counts, terms, fetch and private credit manifest (outside
  Git); analyst, harness, tests, score and calibration; first check, the self-check above.
- Independent replay or self-check: an independent checker agent reran head `808dd6a` from a fresh worktree
  ([comment](https://github.com/lazarevtill/pets2human/pull/78#issuecomment-7939567073)). Every number reproduced. Its wording fixes are listed above. No human has listened to the
  audio or checked the code. There is no fresh-data replication.
- Links: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
  Proposed discovery impact: none; this extends a negative result.
- Related work: [PR #51](https://github.com/lazarevtill/pets2human/pull/51) tests call order on S40's Berlin
  cats, without clock times. This test is the only one that separates time from count, on independent uploads.


## Maintainer correction frozen before rerun, 2026-12-22

The original analysis checked the sound licence but also used observation notes to exclude
multiple cats. Those are separate inputs. Of 343 observation records, 22 have no licence code,
including 18 with a nonempty description field. The review checked field presence and licence
counts against the two pinned page hashes. No text or identifiers are published. Withdraw the
original estimates from consideration. The history above records what was attempted.

Keep the question, rivals, validation gates, detector, deduplication, minimum counts, time
and count regressions, controls, seed, uploader resampling, ±log(1.25) margin and decision
rule above. Before the multiple-cat check, require both the observation and the sound to carry
one of CC0, CC BY, CC BY-SA, CC BY-NC or CC BY-NC-SA. Exclude a whole observation without
an eligible licence before using any note. Stop if a sound cannot be matched to the pinned
observation set. Local noncommercial use only under the respective licences, with credit
retained privately per item. See [iNaturalist terms](https://www.inaturalist.org/pages/terms)
and the [source ledger](../../SOURCES.md). Reuse the original S03 and S65 validation inputs.
Apply the unchanged S11 eligibility and retrieval rules to the pinned list, recording any
missing files. Publish only code and non-identifying aggregates.

The original score, original checks and the metadata counts above are known. Run the
correction once and rerun the independent calculation and planted controls on the same
eligible sample. Report attrition and any change in verdict. This is a retrospective
correction on overlapping data. It cannot serve as an independent test on new animals.
