# Does detected call length follow elapsed time or call count in uploaded cat recordings?

- **Large trend contradicted within the pooled sample.** See the [corrected analysis](#corrected-analysis-on-2026-12-22).
- Domestic cats, T-8, [PR #78](https://github.com/lazarevtill/pets2human/pull/78).
  @lazarevtill is accountable. Original plan `995f8c9`, first harness `f133679`,
  [eligibility correction](https://github.com/lazarevtill/pets2human/commit/d8f38e077320f3803579f36e262539b9202ad941b4c97cbda78afba2170a94c0) before the rerun. Python 3.13, 2026-12-22.
- The [original run, deviations, checks and handoff](https://github.com/lazarevtill/pets2human/blob/868fcae68c7dd3ff99f93be8afbdd0756ac8760cd209e51b283cf70e46fe8d67/research/runs/2026-12-22-ext-meow-time-vs-count.md#results)
  remain in history. The prior score is withdrawn. That run used observation notes
  after checking the sound licences alone. Its independent replay tested the earlier
  implementation. The current aggregate files cover only the corrected eligibility rule.
- The original plan below is retained for comparison. The [amendment](#maintainer-correction-frozen-before-rerun-2026-12-22)
  supersedes the observation and sound eligibility wording, including CC BY-NC-SA.
  S88 and S121 describe overlapping uses of the same archive.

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
- **iNaturalist (S88).** Observations of *Felis catus* (taxon 118552) with sounds, created up to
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

Use the pinned query and the pinned S11 list. Keep all inputs and the private fetch manifest
outside Git. From the repository root, run the gate first and stop unless it passes.
Fetch into a fresh WILD_DIR only after passing the gate. Run the last two commands once on the same eligible inputs.

```sh
pip install -r experiments/meow_time_vs_count_requirements.txt
python -m unittest tests.test_meow_time_vs_count -v
python -m experiments.meow_time_vs_count gate WAV_DIR SEQUENCE_DIR
python -m experiments.meow_time_vs_count fetch WILD_CSV WILD_DIR
python -m experiments.meow_time_vs_count audit WILD_CSV WILD_DIR INAT_DIR
python -m experiments.meow_time_vs_count score WILD_CSV WILD_DIR INAT_DIR WAV_DIR SEQUENCE_DIR YAMNET_DIR
python -m experiments.meow_time_vs_count_check.self_check WILD_CSV WILD_DIR INAT_DIR
```

`audit` prints counts only. `score` reruns the gate and stops if it fails. One scoring run.
WILD_CSV is the pinned wild list. INAT_DIR holds the frozen query's `sounds_manifest.tsv`, its
`observations/page_*.json` and `sounds/`; the harness checks each licence-eligible sound's SHA-256 against the manifest.
YAMNET_DIR holds S65's `yamnet.tflite`. Retrieval on another date may change the S11 subset.
The [self-check](../../experiments/meow_time_vs_count_check/self_check.py) takes the first three paths.
Use the page and manifest digests above to identify the same inputs. A fresh
query can differ from the frozen pages and will stop on a hash mismatch.

## Maintainer correction frozen before rerun, 2026-12-22

The original analysis checked the sound licence but also used observation notes to exclude
multiple cats. Those are separate inputs. Of 343 observation records, 22 have no licence code,
including 18 with a nonempty description field. The review checked field presence and licence
counts against the two pinned page hashes. No text or identifiers are published. Withdraw the
original estimates from consideration. The prior run is linked above.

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

## Corrected analysis on 2026-12-22

**Large trend contradicted within the pooled sample.** 237 uploads from 149 uploader accounts, 3,914 complete detections. Count +6.8% (+0.9% to +17.4%), time −5.5% (−16.1% to −0.1%). The frozen limits are −20% and +25%, using 95% intervals over
uploaders. The median span is 9 index steps and 19.28 seconds. We used 10,000 resamples
with seed 20261222. The correction uses overlapping data and was planned after the first
result was known.

[Aggregate output](2026-12-22-ext-meow-time-vs-count.json) · [Calculation check and simulations](2026-12-22-ext-meow-time-vs-count-selfcheck.json)

### Eligibility and timing

- S03 validation matched 127 of 149 located clips within 100 ms (recall 0.852, duration
  tau-b 0.617). This passed both cutoffs. Downloads and byte checks began before the
  standalone gate returned. That departed from the planned order. Validation finished before
  decoding or measuring any field recording. The updated score command also runs validation
  before opening those files.
- S11 contributed 93 eligible rows from 179. All 74 Freesound previews and 19 Commons
  files were retrieved. Eight Commons requests returned HTTP 429 on the first pass. Only
  those missing files were retried after a delay. The private manifest covered all 93 rows
  with verified digests (manifest SHA-256
  `0db5568dc8d281d280ffabb81308eb80e32dd13f42a344c4e626534168654f11`).
- Of the 419 iNaturalist sounds, 31 belonged to 22 observations without a licence code.
  The harness checks both the manifest and observation page hashes, requires matching sound
  records and defers reading descriptions until the observation and every sound qualify.
  No mixed-licence observation required a further exclusion. The multiple-cat filter
  removed 27 more sounds, leaving 361 before deduplication.
- Across sources, 3 byte duplicates, 2 decode failures, 158 uploads under 10 seconds and
  54 with too few complete calls were removed. The largest uploader supplied
  10.9% of all complete detections. Counts use uploads and uploader accounts. One account
  can cover several cats or places, and separate accounts may share an animal.

### Controls and challenge

The same scale is used across arms. Time spans the first to the last complete detected call.
The frozen plan overstates the independence of the 15 dB check. The detector first chooses
call boundaries using the recording threshold. The peak-relative measure searches only
inside those boundaries, so it can miss the same quiet beginnings and endings.
A threshold crossing can come from speech or another sound. The tagger comparison retains
detections scored higher for cat than speech. It does not certify a call's source.

| Arm | Accounts | Count effect | Time effect |
| --- | ---: | --- | --- |
| All | 149 | +6.8% (+0.9% to +17.4%) | −5.5% (−16.1% to −0.1%) |
| Within 15 dB of peak | 149 | +7.8% (+1.6% to +18.3%) | −6.8% (−16.3% to −1.1%) |
| Cat score above speech | 98 | −1.4% (−5.9% to +16.9%) | +1.5% (−7.1% to +5.9%) |
| S11 only | 41 | +3.7% (−3.1% to +24.1%) | −2.5% (−24.3% to +3.6%) |
| iNaturalist only | 108 | +8.4% (+0.5% to +26.7%) | −7.0% (−22.1% to +1.4%) |
| Exploratory, largest uploader removed | 148 | +6.8% (+0.8% to +17.6%) | −5.5% (−16.4% to +0.0%) |

- Call order alone gave Kendall tau-a 0.013 (−0.021 to 0.048). The background control, in dB,
  gave −0.011 (−0.291 to 0.283) for count and 0.020 (−0.386 to 0.326) for time.
  The tagger subset retained 1,686 detections in 133 uploads.
- The within-recording correlation of time and index was 0.972 pooled. Only
  5.6% of their variance remained after accounting for the other variable.
  The bootstrap estimates correlated at -0.918. The exploratory net
  change when both advanced together was +0.9% (−4.1% to +2.5%).
- In 200 simulations per condition, shuffling with no trend put both intervals
  inside the margin in 100% of runs. Planting a trend exactly at the boundary
  identified count in 2.5% or time in 4.5% of the corresponding runs.
  The self-check reports larger planted effects separately as exploratory calibration.
- The second calculation stacked the weighted observations and solved least squares directly.
  It agreed with both log effects within 0.00002. It shares detection and eligibility with the
  primary analysis. The alternative calculation is a check on the regression.

The corrected sample has 237 uploads (previously 263), with 50 from S11 and 187 from
iNaturalist. The frozen verdict did not change. Both pooled intervals lie inside the limits.
The smaller estimates point in opposite directions and their signs reverse in the tagger
subset, where both intervals include zero. Neither source alone puts both intervals inside
the limits. These data cannot distinguish the causes of small changes or establish that
duration stays constant. The primary calculation took 168 seconds and the second route
took 53 seconds, running concurrently. No primary bootstrap resamples failed.

### Roles and next test

@lazarevtill is accountable. The maintainer agent froze the correction and verified inputs,
aggregate counts and decision rules. A separate analysis agent retrieved eligible inputs,
implemented the licence gate and ran the revised primary and second calculation. A checker
tested licence combinations and JSON parsing, independently calculated weighted estimates and
bootstrap intervals on synthetic fixtures, and challenged the decision rule. The checker also
verified the corrected counts and percentage intervals from the aggregate files. No independent
sample of animals was collected. No translated words or meanings were tested.

Look for existing recordings with a pause of at least ten seconds followed by more calls.
Compare the calls just before and after the pause with pairs spaced closely together.
A pause adds time without adding intervening calls. Count eligible uploaders before planning a test.

[Log](../../LOG.md) · [Sources](../../SOURCES.md) · [Discovery review](../../DISCOVERY_REVIEWS.md)
