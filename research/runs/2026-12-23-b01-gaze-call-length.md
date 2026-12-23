# Run: B01 · does cats' gaze at a played call follow the call's length?

- Status: **blocked; this PR is now a rights audit.** On 2026-12-23 the owner declined the use
  of the S79 supplement 12 audio ([decision below](#owner-decision-on-stimulus-audio-2026-12-23)).
  The original agent measured the stimuli before settling permission from the third-party
  creators. Its earlier clearance judgment in the frozen plan is superseded. Both sets of
  estimates are withdrawn.
- Scope: publicly released measurements of playback trials with cats in 13 homes.
  This project did not play sounds to animals or collect new recordings.
- Owner: @lazarevtill, [PR #84](https://github.com/lazarevtill/pets2human/pull/84).
  Parent [PR #72](https://github.com/lazarevtill/pets2human/pull/72) used the trial tables only.
  The new question requires the stimulus audio as well.
- Record of attempts: plan `65b7173`, code `80586a0`, original analysis `2e501e8`,
  input digest checks `49ae260`. The previous results remain in history. The
  [primary](2026-12-23-b01-gaze-call-length.json) and
  [exploratory](2026-12-23-b01-gaze-call-length-exploratory.json) files now report only the
  withdrawal and the owner's decision.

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

## Source review and handoff · 2026-12-23

The [article](https://doi.org/10.7717/peerj.21292) is CC BY 4.0. The original videos used to
prepare the MP3 stimuli came from internet sources and caregivers. The available notice
does not establish permission for the exact use of that material. The data steward's earlier
conclusion in the frozen plan is withdrawn. [PR #85](https://github.com/lazarevtill/pets2human/pull/85)
also withdrew its use of this audio.

Claude Code (Opus 5.5) handled data, analysis and first checks for @lazarevtill. The
[independent checker](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7976202753)
replayed the earlier calculation on the same inputs and flagged the rights gap. The
maintainer review withdrew the primary and exploratory estimates and disabled their
audio entry points. The next step is a documented source decision covering the specific
third-party material, followed by a review of eligibility before any new audio work.

### Reproduce the synthetic checks

Use Python 3.13 and the [pinned dependencies](../../experiments/cat_gaze_call_length_requirements.txt).
No audio or study tables are needed. These tests check the method only.

```sh
python -m unittest tests.test_cat_gaze_call_length -v
python -m experiments.cat_gaze_call_length --power
```

### Credits

Kiki E. Spoelstra, Jennifer Vonk, Evy van Berlo, José Kok and Mariska E. Kret prepared
the stimuli and collected and released the trial data. Jenna Yeisley second-coded 20% of
the videos. Six animal behaviour experts rated the stimuli. The original makers of the
third-party footage were not named.

## Owner decision on stimulus audio (2026-12-23)

**Decision.** On 2026-12-23 at about 16:00 CET the repository owner gave the coordinating agent
this rule, outside GitHub: "All what allowed and clear licence - allowed - dont wait for me on
anything". It is read as a general rule. A use with a clear licence goes ahead. A use with
missing, conflicting or unclear rights is declined.

**Applied to supplement 12.** The archive carries the article's CC BY 4.0 label. But the article
says the 12 stimuli came from internet videos and from caregivers, and it documents no permission
from those makers. The rights chain for the 12 files is unclear, so this use is **declined**. This
is the second branch of the [question put to the owner](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7978545137).

**What stays blocked.** Every length and level measure in the frozen plan comes from decoding
the audio. So the primary, S1, S2, S4, C1 to C5 and the exploratory match stay blocked, and their
earlier estimates stay withdrawn. The scripts still stop before any audio is read.
[PR #85](https://github.com/lazarevtill/pets2human/pull/85)'s S79 arm stays withdrawn for the same reason.

**Can the trial tables alone answer the question? No.**

- The tables hold gaze time per trial, with cat, home, valence, call type and recording labels,
  and the experts' intensity ratings per stimulus. The records name no call length in either
  table. The plan measures length only from the audio.
- S3 is the only planned arm that needs no audio. It tests rated intensity, not length, so it
  cannot answer this question. Its earlier value came from the same withdrawn run and stays
  withdrawn. It is not rescored here.
- PR #72's gaze means per call type, plus the article's sentence that trill and hiss were
  shorter than purr and yowl, give only the foreseeable direction noted at the top. That is not
  a test. There are no lengths per recording, and across call types, length cannot be told
  apart from call type.

**What this PR delivers.** A rights audit: the frozen plan, the source review, the synthetic
checks of the method and this decision. No estimate about cats is published. Nothing was played
to an animal.

**Input that would unblock it.** A documented, purpose-specific permission that covers all 12
stimulus files, including the third-party recordings (the internet videos and the caregivers'
recordings), for local measurement of length and level in non-commercial research. The article's
CC BY label alone is not that permission. With it, recheck eligibility before any audio work.
The earlier scores have been seen, so a rerun on these files would be a replay, not a blind test.

**One next discriminating test.** Run the frozen design on another released cat playback study
with per-trial gaze, whose stimulus files have a clear licence covering the original recordings.
Prefer one with several recordings of different lengths per call type, so that length can be
separated from call type.

**Roles.** @lazarevtill is accountable. Claude Code (Opus 5.5) recorded the decision and this
audit. No new number was computed, so there is nothing new to replay. The decisive fact, the
missing permission, was flagged by the [independent checker](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7976202753)
and confirmed by the [maintainer review](https://github.com/lazarevtill/pets2human/pull/84#issuecomment-7976985313).
The decision is the owner's.

[Log](../../LOG.md) · [Sources](../../SOURCES.md) · [Discovery review](../../DISCOVERY_REVIEWS.md)
