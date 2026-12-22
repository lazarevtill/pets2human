# Run: on uncut home recordings, does meow length follow elapsed time or the number of calls?

- Status: **proposed**. This commit freezes the plan. Nothing has been scored.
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

## Reproduce (planned)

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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-8, parent
  [PR #8](https://github.com/lazarevtill/pets2human/pull/8). Plan commit and PR are added after pushing.
- Track owner / data steward / analyst / checker: @lazarevtill is accountable. One Claude Code agent
  (Opus 5.5) holds the steward, analyst and first-check roles. An independent checker agent reviews later.
- Independent replay or self-check: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the result.
- Related work: [PR #51](https://github.com/lazarevtill/pets2human/pull/51) tests call order on S40's Berlin
  cats, without clock times. This test is the only one that separates time from count, on independent uploads.
