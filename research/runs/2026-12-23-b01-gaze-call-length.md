# Run: B01 · does cats' gaze at a played call follow the call's length?

- Status: **inconclusive: a length link is not shown** (reanalysis, low power). Within valence, the
  rank link between call length and gaze was 0.17 (exact p = 0.60; home interval −0.36 to 0.65). Plan frozen in
  `65b7173`, code in `80586a0`, scored once. [Results](#results--2026-12-23)
- Species and scope: cats as listeners. One published playback study in 13 homes, reanalysed from its
  public tables and its published stimulus files. This project plays no sounds to animals. The 12 stimulus
  files are decoded locally only to measure their length and level
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as
  track owner, data steward, analyst and first self-checker. An independent checker agent replays the PR afterwards
- Date: 2026-12-23. Python 3.13.13 with numpy 2.4.6, scipy 1.17.1 and soundfile 0.14.0 (libsndfile 1.2.2)
- Command: `python -I experiments/cat_gaze_call_length.py TABLE_DIR AUDIO_DIR > research/runs/2026-12-23-b01-gaze-call-length.json`.
  `TABLE_DIR` holds `data_auditory.csv` and `validation_auditory.csv`; `AUDIO_DIR` holds the 12 MP3 files of
  supplement 12. Both stay outside Git. [Reproduce](#reproduce)
- [Output](2026-12-23-b01-gaze-call-length.json), aggregates only, SHA-256
  `71f2c3cab79c0e3f36a29276a044bfb89a0647109121db8ce8dd52ce155425e0`.
  [Exploratory output](2026-12-23-b01-gaze-call-length-exploratory.json), SHA-256
  `7121bda0ab5004848362ab76da8c44912bad91b18c79c95a4186c664ecb12e87`

> **This is a reanalysis, and part of the answer is foreseeable.** [PR #72](https://github.com/lazarevtill/pets2human/pull/72)
> published the mean gaze per call type (hiss 4.93 s, yowl 6.13 s, trill 7.55 s, purr 7.98 s) and the article says
> trill and hiss stimuli were shorter than purr and yowl. Within each valence, the longer call type drew more gaze.
> So the call-type part of the primary answer leans positive before any file is measured. What is not known is
> the size, whether it is clear of chance with 12 recordings, and whether length tracks gaze within a call type.

## Plan

**Question.** In [Spoelstra, Vonk, van Berlo, Kok and Kret (2026)](https://doi.org/10.7717/peerj.21292), 24 cats in
13 homes each heard one recording of each call type: hiss and yowl (negative), trill and purr (positive). There
were three recordings per type, 12 in all. Within each valence, does a recording's gaze score rise with the
measured length of the played call?

**Why it matters.** PR #72 found that cats gazed less after hiss than after purr (ratio 0.62, 0.43 to 0.91) for
these recordings. The README cites this gaze result as the cat recipient-response finding. If gaze follows the
length of the sound, differences in listener response between call types can be artefacts of how long the
stimulus played. That changes how B01 designs and reads playback outcomes. Gaze is a recipient behaviour.
Length is a property of the stimulus file. Neither is a meaning, and this test claims no translation.

**What this design can and cannot separate.** Within each valence, call type and length go together (hiss short,
yowl long; trill short, purr long). A positive primary result therefore makes length a *plausible* explanation;
it does not separate length from call type. Only the within-call-type secondary (S1) does that, and it has very
little power (below).

**Sources.**

| Input | Where | SHA-256 | Use |
| --- | --- | --- | --- |
| `5. PROCESSED DATA.zip` | S79, DataverseNL [doi:10.34894/EYN5Y7](https://doi.org/10.34894/EYN5Y7) v1.0, file 616703 | `1385575c8eef42e442093700863c25ff07b71ff7892bb00cfa628a016771a61f` | archive |
| `data_auditory.csv` | inside the archive above | `8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb` | gaze per trial (outcome) |
| `validation_auditory.csv` | inside the archive above | `c0c792783fbb5e82be6098211d65005113e155cd971e11edc1e202ac38789a2b` | expert intensity ratings (S3 only) |
| `peerj-14-21292-s012.zip` | Supplemental Information 12 of the article ("All auditory stimuli used in the present study"), from the [PMC open-data bucket](https://pmc-oa-opendata.s3.amazonaws.com/PMC13218337.1/PMC13218337.1.json) (published MD5 `20dc07720ba49154e13c749ce910b4dc` matches) | `ddec4debb1a91da6140b705484ec452c6cf4f4c9303a0e5e5b680be9f6bb7044` | 286,491 bytes, 12 MP3 files |
| the 12 MP3 files | inside the archive above | 12 distinct digests; SHA-256 of their sorted hex digests concatenated: `914f2ed880bdb0fc5fe7753d22722caf74aa887824fcbec265b96b9e4cc3a41d` | length and level only |

The Europe PMC `supplementaryFiles` endpoint was tried first. Its stream broke three times (HTTP/2 stream errors)
and then returned an upstream HTTP 429, so the same file was taken from NCBI's public PMC open-data bucket. peerj.com
and the PMC article page were not used (browser challenges).

**Terms.** The trial tables are [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/): local,
non-commercial analysis with credit; adapted material is not shared. As in #72, no table, row, per-cat, per-home or
per-recording value is published, only rho, p, counts, intervals and call-type means. The cat-name column is never
read. The article and its supplements are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (licence
statement in the PMC and Europe PMC full text; PMC open-data metadata `license_code` "CC BY"). **Known gap,
disclosed like the S01 note:** the article says both visual and auditory stimuli "were derived from freely
available photographs on the Internet, good quality videos on YouTube, or collected from caregivers" who filmed
their cats. It documents no permission from the owners of those videos. This run's use of the audio is limited to
local measurement of length and level for non-commercial research. Nothing is played to any animal. No audio,
spectrogram, file name or per-file value is published, and the unpacked and decoded copies are deleted after the
run. Acting as data steward, this agent judged the CC BY 4.0 licence a clear enough basis for that narrow use,
with the gap disclosed. The owner has not made a separate decision. A wider use (publishing audio or features)
would need its own decision. Recorded as a new S79 use-log row; no new source ID.

**Labels.** `Time_att`: seconds the cat gazed toward the speaker in the 120 s after one call was played.
`Stim_category` and `Stim_valence` are the authors' labels. `Stim_version` names the recording: category plus 1,
2 or 3. Expert ratings: six raters (`rater1` to `rater6`) scored each of 12 stimuli on a 7-point intensity scale;
the stimulus ID is the category's first letter plus 1, 2 or 3 (`H1` to `Y3`). The supplement's files are named
the same way (`Hiss1.mp3` to `Yowl3.mp3`). **Assumption:** the number means the same recording in the trial table,
the ratings and the files. Nothing in the tables can verify it. A wrong match within a call type would blur S1 the
most; the primary is partly protected because call types differ in length.

**Eligibility.** All auditory trials with a numeric `Time_att` from 0 to 120 (as #72; expected 96 trials, 24 cats,
13 homes, 7 to 9 trials per recording). All 12 recordings. The audio files must map one-to-one onto the 12
`Stim_version` labels by name, or the audio arm stops at an audit (S3 is then still scored if its own map holds).

**Measures, fixed before any audio is decoded.** Each MP3 is decoded with soundfile at its own sample rate. Stereo
is averaged to mono.

- *File length*: number of samples divided by the sample rate.
- *Frame level*: consecutive 10 ms frames (`round(rate × 0.01)` samples; a last partial frame is dropped),
  20·log10 of the frame RMS (floor 1e-12).
- *Active length*: 10 ms times the number of frames within 30 dB of the file's loudest frame. Frames need not be
  contiguous, so pauses inside a call that fall more than 30 dB below its peak do not count.
- *Level*: power mean of the active frames, in dBFS.

**Outcome per recording.** PR #72's S2 score, reused from `experiments/cat_call_gaze_null.py` (`read_rows`,
`trials`, `exemplar_scores`): for each trial, *z* = ln(gaze + 1) minus the cat's mean ln(gaze + 1) over its four
auditory trials; a recording's score is the mean *z* of the trials that played it.

**Primary statistic.** *ρ_w*, the within-valence Spearman correlation between log active length and recording
score: compute Spearman's rho inside each valence (6 recordings each) and average the two. With two equal strata
this equals the Pearson correlation of within-valence ranks over all 12 recordings. (The log does not change
ranks; it is kept to match the outline.) **Exact test:** every arrangement of the lengths within valence,
720 × 720 = 518,400. Two-sided p = share of arrangements with |*ρ*| at least the observed |*ρ_w*|. The smallest
possible p is 2/518,400. Baseline: *ρ_w* = 0, no link between length and gaze.

**Decision rule.**

| Result | Verdict |
| --- | --- |
| *ρ_w* > 0 and exact p ≤ 0.05 | **Supported**: within valence, gaze rises with call length, so length is a plausible explanation for call-type differences in gaze (not separated from call type) |
| *ρ_w* < 0 and exact p ≤ 0.05 | **Counts against** the length explanation |
| p > 0.05 | **Not shown**, stated with the power figures below |

**Power, simulated before any audio or gaze value was used in this run** (`python -m experiments.cat_gaze_call_length --power`,
synthetic bivariate normal data, 4,000 sets per value, seed 20261223). The test needs |*ρ_w*| ≥ 0.629 for
p ≤ 0.05. If the true within-valence correlation between length and the observed score were 0.3, 0.5, 0.7 or 0.9,
the test would reach p ≤ 0.05 in 11%, 26%, 54% or 93% of studies. For S1 (four strata of 3) the bar is
|*ρ*| ≥ 0.875 and the power is 2.5%, 6.3%, 18% or 48%. A null here is weak evidence of no length link.

**Secondary questions, fixed now, reported whatever they show (no multiplicity correction).**

- **S1. Within call type.** The same statistic with the four call types as strata (3 recordings each):
  6⁴ = 1,296 arrangements, smallest p 2/1,296. Only length differences among recordings of the same type remain.
- **S2. File length** instead of active length, within valence.
- **S3. Expert intensity** (mean of the six raters) as the predictor, within valence. No audio. Run only if the
  rating IDs map one-to-one onto the 12 versions by the rule above.
- **S4. Home-cluster interval for *ρ_w*.** Draw the 13 homes with replacement and keep all their trials. Each
  cat's centre stays fixed. Each trial counts as often as its home was drawn, and recording scores are recomputed
  from those weights. Lengths stay fixed. 10,000 draws, numpy `default_rng(20261223)`, percentile 2.5% to 97.5%.
  Draws in which a recording has no trial are dropped and counted.

**Controls and robustness checks, fixed now.**

- **C1. Does the measure reproduce the article?** The article says trill and hiss were shorter than purr and
  yowl. Report mean active length per call type, the number of the 36 (hiss or trill, purr or yowl) file pairs in
  which the first is shorter, and whether mean log active length of hiss and trill is below that of purr and
  yowl. If not, the measure or the file map is suspect, and the verdict carries that warning. Also check that no
  active length exceeds the file length.
- **C2. Threshold.** Active length at 20 dB and at 40 dB below the loudest frame, same exact test.
- **C3. Level.** Level as the predictor (same exact test), its within-valence rho with active length, and its
  range across files. The authors say they homogenised volume, so a small range is expected.
- **C4. Outcome without cat centring.** Mean ln(gaze + 1) per recording, same exact test.
- **C5. One home left out.** For each of the 13 homes, recompute *ρ_w* without it; report the range and how
  many stay above 0.

**Exploratory, fixed in outline but labelled exploratory because the matching is post hoc and tiny.** Whether
the hiss–purr gap of 0.62 shrinks among length-matched recordings: count hiss files at least as long as the
shortest purr file and purr files no longer than the longest hiss file. If both counts are above 0, report
exp(mean score of those hiss files − mean score of those purr files) beside the all-file ratio. If not, report
that length and call type do not overlap for this pair. Also reported, without a p-value: the plain Spearman
rho over all 12 recordings.

**Grouping and split.** Nothing is trained or tuned, so there is no training or test split. The unit is the
recording (12). Homes (13) are the clusters in S4 and C5. Each cat heard one recording of each type. Duplicate
audit: the 12 MP3 files have 12 distinct SHA-256 digests; the script reports the count again.

**Competing explanations.**

| Explanation | What it predicts | Handled by |
| --- | --- | --- |
| Gaze follows call length | *ρ_w* > 0 and S1 > 0 | Primary, S1 |
| Gaze follows call type, not length | *ρ_w* may still be > 0 (type and length go together); S1 near 0 | S1 (weak) |
| Gaze follows loudness | C3 level link, level tied to length | C3 |
| Gaze follows how intense people judge the call | S3 link | S3 |
| One home drives the link | C5 range crosses 0; S4 wide | S4, C5 |
| The 30 dB threshold makes the link | C2 differs | C2 |
| The file numbering does not match the table | C1 fails; S1 blurred | C1, stated assumption |

**Forecast.** *ρ_w* positive, about 0.4, with p > 0.05: not shown. S1 near 0. S3 unknown. The forecast does not
change the rule.

**Seed, budget and stop condition.** Seed 20261223. One scoring run of a few seconds. The script stops on a digest
mismatch, a label mismatch, or a file map that is not one-to-one. Bugs found later are fixed in the open, with the
original output kept.

**Data already inspected before this commit.**

- PR #72's record and JSON: call-type mean gaze, the hiss–purr and yowl–trill ratios, and its S2 exemplar tests.
  #72's per-recording scores were never published, and this agent has not seen them.
- The article's full text (Europe PMC XML): methods on stimuli, the supplement list and the licence statement.
- Dataverse metadata (file list, licence) and the two README files.
- `data_auditory.csv`: unpacked to compute its SHA-256; header line; the distinct `Stim_category` and
  `Stim_version` labels (12 versions). No gaze value was read in this run.
- `validation_auditory.csv`: unpacked to compute its SHA-256; header line; the `ID`, `category` and `rater`
  columns (12 IDs, six raters each). No valence or intensity value was read.
- Supplement 12: downloaded, MD5 and SHA-256 computed, unpacked and each MP3's SHA-256 computed. The archive
  listing shows each file's size in bytes. At a fixed bit rate size tracks length, so the rough length order
  (trill and hiss files small, purr files large, one yowl file small) was seen. No audio was decoded.
- PMC open-data JSON for the article (licence code and file checksums).

## Results · 2026-12-23

Scored once with code `80586a0` on the frozen plan. A positive rho means recordings with longer calls drew more
gaze than other recordings of the same valence.

**Checks.** 96 of 96 trials eligible: 24 cats, 13 homes, 12 recordings. The 12 MP3 files mapped one-to-one onto
the 12 recordings by name, and the 12 rating IDs did too. All files are stereo at 44.1 kHz with 12 distinct
digests. No active length exceeded its file length.

**C1, the measure against the article.** Mean active length per call type: trill 0.42 s, hiss 0.87 s, yowl 0.90 s,
purr 3.10 s. By active length (not file length; the JSON key says "file"), hiss and trill calls were shorter than
purr and yowl calls in 30 of 36 pairs, and the planned check holds. C1 cannot catch a numbering swap within one call
type; that stays an assumption (see the limits). But by active length yowl was no longer than hiss: the article's order rests on purr, and on yowl only
when file length is used (exploratory E2 below).

**Primary.** Within valence, the rank correlation between log active length and the recording score was
***ρ_w* = 0.17, exact p = 0.60** over 518,400 arrangements. Two negative-valence files have the same active length
(10 ms steps), so the smallest possible p is 4/518,400, not the 2/518,400 the plan stated. **Verdict: not shown.** The test needed |*ρ_w*| ≥ 0.629
and had about 26% power for a true correlation of 0.5. So this null is only weak evidence against a length link.

| Test | rho | Exact p | Reading |
| --- | --- | --- | --- |
| Primary: active length, within valence | 0.17 | 0.60 | not shown |
| S1 within call type (1,296 arrangements) | 0.25 | 0.61 | not shown; power at most 48% even at 0.9 |
| S2 file length, within valence | 0.49 | 0.14 | not shown; larger than with active length |
| S3 expert intensity (mean of 6 raters), within valence | 0.16 | 0.64 | not shown |
| C2 threshold 20 dB below the peak | 0.13 | 0.69 | same reading |
| C2 threshold 40 dB below the peak | 0.37 | 0.27 | same reading |
| C3 level as the predictor | −0.03 | 0.96 | no level link; level and active length rho 0.14; level range 6.8 dB |
| C4 outcome without cat centring | 0.07 | 0.82 | same reading |

**S4, homes resampled.** 95% interval for *ρ_w*: **−0.36 to 0.65** (10,000 draws; 62 dropped because a recording
had no trial). 75% of draws were above 0. **C5:** leaving one home out gave *ρ_w* from −0.001 to 0.43; 12 of 13 sets
stayed above 0. The descriptive rho over all 12 recordings, ignoring valence, was 0.14.

**Exploratory, planned in outline: no length overlap between hiss and purr.** Every purr file was longer than every
hiss file (0 hiss files reached the shortest purr). In these recordings length and call type cannot be separated
for the hiss–purr pair. The hiss–purr ratio over all six recordings is 0.62, as in #72.

**Forecast.** *ρ_w* about 0.4 with p > 0.05 was forecast. The sign and the "not shown" reading were right; the size
was smaller (0.17). S1 was forecast near 0 and came out 0.25, not significant.

**Self-check, second route (same agent, not independent).** `experiments/cat_gaze_call_length_check.py` decodes the
MP3 files with macOS CoreAudio (`afconvert` to 16-bit WAV, read with the standard `wave` module), uses its own frame
code, computes the scores with pandas, and tests by 20,000 random within-valence shuffles (another seed) and by
brute-force enumeration for S1. It gives *ρ_w* 0.1729 (Monte Carlo p 0.608) and S1 0.25 (exact p 0.613), matching
the harness. File and active lengths agree between the two decoders to 0.000 s, and the length order within each
valence is the same.

**Exploratory, decided after scoring** (`experiments/cat_gaze_call_length_explore.py`; same household bootstrap as
#72, 10,000 draws, seed 20261223). The script was run twice: the second run only added the call-type file lengths
in E2.

- **E1. Negative against positive with length reversed.** Hiss calls were about twice as long as trills (active
  length ratio 2.06), yet cats gazed less after hiss than after trill: ratio **0.68 (0.44 to 1.07)**. Purr was
  about 3.4 times as long as yowl; yowl against purr gave 0.82 (0.54 to 1.20). In the hiss–trill pair the longer
  call drew less gaze, so length cannot produce that gap. The interval includes equal gaze, valence still differs
  between the two calls, and the comparison was chosen after seeing the results. It leans against length as the
  explanation of less gaze after hiss; it does not show it.
- **E2. File against active length.** Within valence they correlate at 0.47. Trill and yowl files are about 75%
  active; hiss and purr files about 98%. Mean file length: trill 0.67 s, hiss 0.89 s, yowl 1.19 s, purr 3.18 s.
  So "yowl longer than hiss" holds for whole files but not for the sounding part. S2's larger rho (0.49) likely
  reflects this quieter part of trill and yowl files.

**Conclusion.** In these 12 recordings, a link between how long a call sounded and how long cats then gazed toward
the speaker was **not shown** within valence (0.17, p = 0.60) or within call type (0.25, p = 0.61). The test was
small and could miss a moderate link. Length therefore stays possible as an explanation of less gaze after hiss
than after purr, but these data cannot separate it from call type: every purr was longer than every hiss. An
exploratory comparison points the other way (less gaze after hiss than after the shorter trill). Gaze is a
listener's behaviour; this says nothing about what the calls mean or what the callers felt.

**Evidence strength.** Weak. One study, 12 recordings, 24 cats in 13 homes, a reanalysis of trials already used in
#72. Low power for the primary (26% at 0.5) and very low for S1. Self-checked by a second route, and an
[independent check](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7976202753) by a separate agent reproduced every number. That check replayed the same data; it is
not a replication on new cats.

**Limits.**

- A reanalysis of #72's trials with a new predictor, not a replication. The call-type part was foreseeable.
- 12 recordings. Within valence, length and call type go together, so the primary does not isolate length.
- The file numbering is assumed to match `Stim_version` and the rating IDs. Nothing verifies it; S1 depends on it most.
- Active length measures the sounding part of the file. What a cat hears also depends on the speaker (a JBL Go),
  the room and distance. The playback level in each home was not recorded.
- The S2 (file length) result is larger than the primary. File length includes quiet parts, mainly in trill and
  yowl. Which length matters to a cat is not known.
- Gaze over 120 s is coarse. Other outcomes (approach, first look) were not tested here.

**One next discriminating test.** Repeat the within-call-type test (S1) on a published playback study with many
recordings per call type, per-trial listener responses, and stimulus files or listed durations. Here, with 3
recordings per type, it needed rho ≥ 0.875 and had at most 48% power even if the true link were 0.9. If gaze rises
with length among recordings of one call type, length is a real confound for B01 playback outcomes. If a test with
enough power finds no such link, length becomes an unlikely explanation of call-type differences in response.

## Reproduce

1. Unpack `data_auditory.csv` and `validation_auditory.csv` from `5. PROCESSED DATA.zip` (S79, digests above)
   into a private `TABLE_DIR`.
2. Fetch `https://pmc-oa-opendata.s3.amazonaws.com/PMC13218337.1/peerj-14-21292-s012.zip` (SHA-256
   `ddec4debb1a91da6140b705484ec452c6cf4f4c9303a0e5e5b680be9f6bb7044`) and unpack its 12 MP3 files into a private
   `AUDIO_DIR`.
3. With numpy 2.4.6, scipy 1.17.1 and soundfile 0.14.0 (`experiments/cat_gaze_call_length_requirements.txt`), run
   from the repository root:
   - `python -I experiments/cat_gaze_call_length.py TABLE_DIR AUDIO_DIR` (scored output, about 5 s)
   - `python -m experiments.cat_gaze_call_length --power` (synthetic power figures for the primary and S1, about 20 s).
     Before the fix after the independent check it printed only the primary figures, and the plan's S1 figures
     needed `power(per_stratum=3, strata=4)`
   - `python -I experiments/cat_gaze_call_length_check.py TABLE_DIR AUDIO_DIR` (self-check; macOS, pandas)
   - `python -I experiments/cat_gaze_call_length_explore.py TABLE_DIR AUDIO_DIR` (exploratory output)
   - `python -m unittest tests.test_cat_gaze_call_length` (synthetic data only)
4. Delete the unpacked tables and audio afterwards.

## Changes after independent check (2026-12-23)

The [independent check](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7976202753) of `2e501e8` passed. It was a same-data replay by a separate agent: byte-identical
output, and its own script matched every number to 4 decimals. It is not a replication on new cats. Its notes
were handled as follows; the plan text above is unchanged.

- *Digests.* The plan says the script stops on a digest mismatch, but the harness pinned only `data_auditory.csv`.
  It now also stops unless `validation_auditory.csv` and the sorted audio-file digest match the values in the
  sources table. The scoring command was rerun on the same inputs: the output is byte-identical (SHA-256
  `71f2c3ca…25e0`), so no number changed. A synthetic test covers both stops.
- *Power command.* `--power` now prints the S1 figures (four strata of 3) next to the primary ones. Rerun: bar
  0.629, power 11%, 26%, 54%, 93%; S1 bar 0.875, power 2.5%, 6.3%, 18%, 48%, as in the plan.
- *C1 wording.* The 30 of 36 pairs count active length, not file length. C1 cannot catch a numbering swap within
  one call type.
- *Records.* The run record, LOG and DISCOVERY_REVIEWS rows now cite the check instead of "pending".
- *Not fixed here: audio source basis.* The checker asks the maintainer to confirm this narrow use of the
  supplement-12 audio (local measurement of length and level; only call-type means published) or to record it as
  the data steward's decision, as was done for S01 in PR #17. That decision belongs to the owner and is still open.

## Handoffs and track record

- Track: B01 (recipient response). Parent: [PR #72](https://github.com/lazarevtill/pets2human/pull/72), whose
  stated next test this is. It is unclaimed: no open or closed PR or branch asks it
  (`gh pr list --state all` and `git ls-remote --heads origin` checked on 2026-12-23)
- Independence: #72 tested valence and never measured stimulus length or used the expert ratings.
  [#74](https://github.com/lazarevtill/pets2human/pull/74) (draft) tests approach within 50 cm by call type, a
  different outcome. Same trials as #72, so this is a reanalysis, not a replication
- Track owner / data steward / analyst / first self-check: Claude Code (Opus 5.5) for @lazarevtill; the roles
  overlap. Independent checker: a separate agent, [check of `2e501e8`](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7976202753): pass, a same-data replay
- Plan commit `65b7173`; code `80586a0`; [PR #84](https://github.com/lazarevtill/pets2human/pull/84), opened
  as a draft right after the plan commit
- Outputs: data steward, the digests, terms and gap above and the cache entry for supplement 12; analyst, the
  scored and exploratory JSON; first self-check, the second-route script. Open: the owner's decision on the narrow
S79 audio use (see the changes below); maintainer review. The unpacked
  tables and audio in the run's private scratch were deleted after the run
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md) (S79 use row), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
  Proposed impact: no discovery changed
- Credits: Kiki E. Spoelstra, Jennifer Vonk, Evy van Berlo, José Kok and Mariska E. Kret designed the study,
  prepared the stimuli, collected, coded and released the data; Jenna Yeisley second-coded 20% of the videos;
  six animal behaviour experts rated the stimuli. The stimuli came from Internet photographs, YouTube videos and
  caregivers' videos, whose makers are not named in the article
