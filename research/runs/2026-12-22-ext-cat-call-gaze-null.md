# Run: B01 · is the cats' null gaze response to negative cat calls an informative null?

- Status: **supported within scope** (reanalysis, answer partly foreseeable): the gaze null excludes a
  visual-sized increase after negative calls, for these 12 recordings and this measure. A valence effect beyond
  the recordings is **not shown**. Plan frozen in `59529ac`, code in `07f08dd`, scored once.
  [Results](#results--2026-12-22)
- Species and scope: cats as listeners. One published playback study in 13 homes, reanalysed from its
  public tables. This project plays no sounds to animals and opens no audio or video
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first checker. An independent checker agent reviews the PR afterwards
- Date: 2026-12-22. Python 3.13 with numpy 2.4.6 and scipy 1.17.1 (`experiments/cat_call_gaze_null_requirements.txt`)
- Command: `python -m experiments.cat_call_gaze_null DATA_DIR > research/runs/2026-12-22-ext-cat-call-gaze-null.json`,
  where `DATA_DIR` holds the three CSV files listed below. The script checks their SHA-256 first
- [Output](2026-12-22-ext-cat-call-gaze-null.json), aggregates only, SHA-256
  `5b3c2fdc76fda9e94c41326e4856504d97c496f0515e8525f3a935c86111eee1`

> **This is not a blind test.** The article's results table (supplement 10, "Table S8") was read while
> planning. It prints the valence effect on auditory gaze separately for each activity level, with intervals
> whose upper ends are 1.35 and 0.95. Those intervals come from a model that may not group cats by home and
> that treats the 12 recordings as fixed. This run can give the household-clustered number nobody printed,
> show how much the 12 recordings matter, and limit the claim. Its main answer is partly foreseeable.

## Plan

**Question.** [Spoelstra, Vonk, van Berlo, Kok and Kret (2026)](https://doi.org/10.7717/peerj.21292) played
one cat call to a cat at home in each of four trials: hiss and yowl (negative), trill and purr (positive). They
report that call valence did not change how long cats gazed at the speaker. With households as clusters, does the
95% interval for the negative-to-positive gaze ratio exclude an effect as large as the paper's visual one? Does
any valence effect go beyond the 12 recordings played?

**Why it matters for a translator.** A cat-to-cat "meaning" check needs a listener response that differs by call.
If gaze cannot even show a visual-sized difference, it is a weak outcome for testing what calls carry. If it can,
the null says more than "not significant". Gaze is a recipient behaviour. It says nothing about the caller's
feeling or intent, and valence here is a label the authors gave each call type.

**Why the paper does not settle it.**

1. A non-significant result is not evidence of no effect. The paper states no smallest effect of interest.
2. The model is printed as `y = x ~ Valence * Activity + (1|Subject/Household)`. In lme4 syntax this nests the
   home inside the cat, which adds no grouping by home, because each cat has one home. We did not open the
   authors' script, so we do not know what was run. Cats from one home are not independent.
3. The paper reports valence within each activity level, not the preregistered negative-against-positive
   comparison over all four calls ([AsPredicted #173519](https://aspredicted.org/9YH_THT), H1).
4. Each call type is three recordings, and each recording was heard by several cats. The model treats the
   recordings as fixed, so its intervals describe these 12 sounds only
   ([Kroodsma 1990](https://doi.org/10.1016/S0003-3472(05)80180-0)).
5. Table S8 shows cats gazed *shorter* after hiss than after purr (ratio 0.624, 95% CI 0.411 to 0.948,
   p = 0.032). The text says valence had no effect on gaze. That reverse effect could belong to one or two
   recordings.

**Source.** DataverseNL [doi:10.34894/EYN5Y7](https://doi.org/10.34894/EYN5Y7), version 1.0, released
2026-04-10. Files fetched by the batch data steward into a read-only cache. The run unpacks three CSV files into a
private folder outside Git.

| Archive (Dataverse file ID) | SHA-256 of archive | Inner file used | SHA-256 of inner file |
| --- | --- | --- | --- |
| `5. PROCESSED DATA.zip` (616703) | `1385575c8eef42e442093700863c25ff07b71ff7892bb00cfa628a016771a61f` | `data_auditory.csv` | `8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb` |
| same | same | `data_visual.csv` (control C1 only) | `ba2baf406129cd96c43089315ee074e21b6cb17baf904434018df29e74a8aff0` |
| `3. RAW DATA.zip` (616700) | `db5fa2ecd8faa9ce0311223da1462b3a8bc227d49cbfc300b732549f18f08ee4` | `RAW_auditory.csv` (check C6 only) | `87530350908e13ae5c1e2d3f1bb9264eeef46316fe942b57e62505da3f7c6dfc` |
| `README_data and scripts.txt` (616699) | `fc3da500780fd38eed760f3eb2f46ef2be7d1e52452f5a97b53b4877fc41690e` | column meanings | |
| `6. PREREGISTRATION.zip` (616702) | `a72b8754a06c4d76b7ba77cfb7905e88f5dabe4443b50d8c52e2e5e10e8f9e1b` | preregistration and deviations (PDF) | |

The article and its supplement were read from [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC13218337/)
and [Europe PMC](https://europepmc.org/article/MED/42222494). Supplement 10 SHA-256
`4827bfd6cd62bf9a7f7de9a8b59b7212795bca7e987623d96dd5fff570a40243`; supplement 4 (presentation order)
`2176a51376a328d1c91e6a4ccd36447800920aefbe89f0c369d5a6c58ca24ce6`. The audio supplement (12) was not unpacked.

**Terms.** The dataset is [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/): non-commercial
use, credit, and no sharing of adapted material. This run analyses the tables locally for non-commercial research.
It publishes only new summary numbers and original code. No table, row, per-cat, per-home or per-recording value
is shared. The cat-name column is never read. Cats' and homes' study numbers stay private. The article is
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Proposed source ID: S79, to be shared with the sibling
test on the same data (Q15) and with any later use.

**Labels.** `Time_att`: total seconds the cat gazed toward the speaker in the 120 s after one call was played.
`Stim_valence` and `Stim_context` are the authors' labels per call type, not measured states. Expected mapping, from
the article: hiss negative/passive, yowl negative/active, trill positive/active, purr positive/passive. The script
stops if the table says otherwise. `Stim_version` names the recording (category plus 1, 2 or 3).

**Eligibility.** All auditory trials of `data_auditory.csv` with a numeric `Time_att` between 0 and 120. A cat
enters the primary estimate if it has at least one negative and one positive eligible trial. Expected from the
article: 24 cats, 13 homes, 96 trials, one trial per call type per cat, 12 recordings. Differences are reported,
not fixed. The preregistered exclusion is a robustness check (C4).

**Primary measure.** For each cat *c*: *r_c* = ln((mean gaze to hiss and yowl + 1 s) / (mean gaze to trill and
purr + 1 s)). The 1 s offset is fixed now. It matches the authors' log(x + 1) scale. Estimate: *R* = exp(mean of
*r_c* over eligible cats).

**Grouped interval.** Household cluster bootstrap: draw the 13 homes with replacement, keep all their cats, and
recompute *R*. 10,000 draws, numpy `default_rng(20261222)`, percentile interval 2.5% to 97.5%.

**Reference.** The paper's visual gaze effect: with active stimuli, cats gazed longer at negative than positive
postures, ratio **1.90** (95% CI 1.36 to 2.65; Table S8 1.898). It is on the same log(x + 1) scale. It is the
largest valence effect on gaze the paper reports. It was read from the article before any data value was opened.
No value of 1.5 is needed, because the paper gives a ratio.

**Decision rule for the primary claim.** The claim under test: *the auditory null rules out an effect as large
as the visual one.*

| Upper 95% bound of *R* | Verdict |
| --- | --- |
| below 1.90 | **Supported within scope**: an effect as large as the visual one is excluded, for these recordings and this measure |
| at or above 1.90 | **Contradicted (falsifier met)**: the null is uninformative at the visual size |

Also reported: whether the interval contains 1, and whether its lower end is below 1/1.90 = 0.526 (a reverse
effect of visual size).

**Secondary questions, fixed now, reported whatever they show (no correction for multiple tests).**

- **S1. One activity level at a time.** The same per-cat ratio and household bootstrap for yowl against trill
  (active pair, the like-for-like match of the visual 1.90) and for hiss against purr (passive pair).
- **S2. Does valence go beyond the 12 recordings?** Exemplar level. For each trial, *z* = ln(gaze + 1) minus the
  cat's mean ln(gaze + 1) over its auditory trials. Score each recording by the mean *z* of the trials that played
  it. *D* = mean score of the 6 negative recordings − mean score of the 6 positive ones. Exact test over all 924
  ways to call 6 of the 12 recordings negative. Two-sided p = share of splits with |*D*| at least the observed.
  The smallest possible p is 2/924. Within each pair (3 against 3, 20 splits, smallest p 0.10) the same is
  reported for hiss against purr and yowl against trill. Verdict: a valence effect beyond these recordings is
  **shown** if p < 0.05 for all 12, **not shown** otherwise.
- **S3. Interval that also treats recordings as a sample.** Two-way bootstrap: draw the 13 homes with
  replacement, and draw 3 recordings with replacement within each call type. A trial counts as often as its home
  and its recording were drawn. Per-cat means use those counts; a cat without a counted trial of each valence
  drops out of that draw. 10,000 draws, same seed. If its upper bound is at or above 1.90, the primary claim is
  limited to these 12 recordings.

**Controls and robustness checks, fixed now.**

- **C1. Positive control on the same measure.** The same per-cat ratio and household bootstrap on the visual
  trials: back arch against approach (active pair) and back arch plus crouch against approach plus roll. The
  measure passes if the active-pair lower bound is above 1. If it fails, the measure may be too coarse to see even
  the visual effect, and the primary verdict is reported with that warning. The active-pair point estimate is also
  reported as a same-measure reference beside 1.90. If the two references give different verdicts, both are given.
- **C2. Few clusters.** A household *t* interval: average *r_c* within each home, then a *t* interval over the 13
  home means (12 degrees of freedom), exponentiated. Homes count equally here, cats count equally in the primary.
- **C3. One recording per call type left out.** For each of the 81 ways to drop one recording of each call type,
  recompute *R* and its household-bootstrap upper bound (2,000 draws, same seed). Report the range of *R*, the
  largest upper bound and how many of the 81 reach 1.90.
- **C4. Preregistered exclusion.** Drop cats that never gazed at the speaker in any auditory trial (AsPredicted
  question 6), then repeat the primary.
- **C5. Clustering ignored.** Resample cats instead of homes (10,000 draws, same seed) to show how much the
  home grouping widens the interval.
- **C6. Table checks.** Counts of cats, homes, trials and recordings against the article; one trial per call type
  per cat; `Time_att` in `data_auditory.csv` equal to `RAW_auditory.csv` for the same cat and recording (number of
  mismatches reported; the processed file is used).

**Preregistered auditory hypotheses against the report** (from the documents, filled in at planning):

| Preregistered (AsPredicted #173519, 2024-05-03) | What the article reports for sounds |
| --- | --- |
| H1. Longer attention to the negative than the positive stimulus | Not tested as written. Valence tested within each activity level: hiss vs purr 0.624 (p = 0.032, opposite direction); yowl vs trill 0.889 (p = 0.59). Text: no main effect |
| H2. Shorter approach latency to positive stimuli | No effect (Table S8) |
| H3. More stress-related facial units to negative stimuli | Only 3 units coded reliably; folded into behaviour clusters; no effect |
| H4. Cats with more stress behaviour attend more to negative stimuli | Not reported |
| Analysis: repeated-measures ANOVA, positive vs negative, then per call type; sex, age and fearfulness as exploratory fixed effects; random effects for cat and home | Replaced by a mixed model with valence × activity and log(x + 1). Sex, age and fearfulness dropped (no convergence). Deviations file says the change came during data collection, after cats "reacted differently to stimuli within the same valence" |
| Exclusion: keep cats that attended to at least one stimulus in the experiment | Not stated in the article; all 96 trials appear to be analysed (C4) |
| Olfactory pilot | Dropped (documented deviation) |

**Competing explanations.**

| Explanation | What it predicts | Handled by |
| --- | --- | --- |
| Valence of a call barely changes gaze | *R* near 1, narrow interval | Primary |
| Valence matters, but 24 cats in 13 homes cannot show it | wide interval reaching 1.90 | Primary falsifier |
| A visual-sized effect exists only for the active pair | S1 active pair reaches 1.90 while the pooled ratio does not | S1 |
| The reverse hiss-purr effect belongs to particular recordings | S2 within-pair test far from significant; C3 range wide | S2, C3 |
| The measure cannot see effects of this size at all | C1 fails | C1 |
| Call length drives gaze (purr and yowl are longer than trill and hiss) | yowl above trill and hiss below purr in S1 | Pooled ratio is balanced for length (one short and one long call on each side). Within each pair length and valence are confounded. No length measures in the tables, so not tested further |
| Order or test day effects | not tested; the authors counterbalanced order | Not tested |

**Forecast.** The proposal forecast an uninformative null with 13 homes. After reading Table S8 at planning, the
owner's forecast is: *R* below 1 and its upper bound below 1.90 (informative at the visual size); S2 not
significant; S3 upper bound uncertain. Both forecasts are recorded and neither changes the rule.

**Budget and stop condition.** One scoring run. All bootstraps together take under a minute. The script stops on a
digest mismatch or a label mismatch. Bugs found later are fixed in the open with the original output kept.

**Data already inspected before this commit.** README text and the header line of each CSV (column names only).
Dataverse metadata, the article text, supplements 4 and 10, the preregistration and its deviations file. The
three CSV files were unpacked to compute their SHA-256. No data value, row or count beyond the line count was
read.

## Results · 2026-12-22

Scored once with code `07f08dd` on the frozen plan. Ratios are negative over positive, gaze + 1 s. Below 1
means cats gazed *less* after hiss and yowl than after trill and purr.

**Table checks (C6).** 96 of 96 rows eligible: 24 cats, 13 homes, 12 recordings, one trial per call type for
every cat. Each recording was played to 7 to 9 cats. Gaze in the processed table equals the raw table in all 96
trials. 4 trials (4%) had no gaze at all. Mean gaze per call: hiss 4.93 s, yowl 6.13 s, trill 7.55 s, purr 7.98 s,
out of 120 s.

**Primary.** *R* = **0.73, 95% interval 0.54 to 1.00** (household bootstrap; upper end 1.004). The upper end is
far below the visual 1.90. **Verdict: supported within scope.** An increase in gaze after negative calls as large
as the visual one is excluded, for these recordings and this measure. The interval just includes 1. It does not
reach the reverse visual size (lower end 0.54 against 0.526).

| Check | Ratio | 95% interval | Reading |
| --- | --- | --- | --- |
| Primary, homes resampled | 0.73 | 0.54 to 1.00 | excludes 1.90 |
| S1 active pair, yowl / trill | 0.89 | 0.55 to 1.45 | excludes 1.90; like-for-like with the visual pair |
| S1 passive pair, hiss / purr | 0.62 | 0.43 to 0.91 | excludes 1 and 1.90: less gaze after hiss, for these recordings |
| S3 homes and recordings resampled | 0.73 | 0.45 to 1.22 | still excludes 1.90; now also allows a reverse effect of visual size |
| C1 visual control, back arch / approach | **1.90** | 1.36 to 2.64 | passes: the same measure sees the visual effect |
| C1 visual, both negative / both positive | 1.63 | 1.24 to 2.12 | the pooled visual effect is also outside the primary interval |
| C2 home means, *t* interval | 0.75 | 0.52 to 1.08 | same conclusion |
| C4 preregistered exclusion | 0.73 | 0.54 to 1.00 | no cat excluded: every cat gazed at least once |
| C5 cats resampled, homes ignored | 0.73 | 0.55 to 0.99 | ignoring homes would call the reverse effect significant |

**S2: beyond the 12 recordings.** With recordings as the unit, valence gives 0.74, exact p = **0.063** over 924
splits (smallest possible 0.002). **Not shown.** Within the passive pair, hiss against purr gives 0.62, p = 0.20
(20 splits; smallest possible 0.10). Within the active pair, yowl against trill gives 0.89, p = 0.60. The reverse
hiss–purr effect holds for these six recordings but this design cannot show it for hiss and purr in general.

**C3: one recording per call type left out.** Over all 81 sets, *R* ranged from 0.51 to 1.05. One set of 81 had
*R* above 1. The largest upper bound was 1.69, so no set reached 1.90. At least 16 cats stayed in every set.

**Forecasts.** The proposal's forecast (uninformative null) was wrong. The owner's forecast after reading Table
S8 (*R* below 1, upper end below 1.90, S2 not significant) was right. S3 was marked uncertain; its upper end is
1.22.

**Self-check, second route (same agent, not independent).** `experiments/cat_call_gaze_null_check/selfcheck.py`
uses pandas and its own bootstrap loop with another seed. It gives 0.7343 (0.539 to 1.004), 0.8894, 0.6244 and
visual 1.8969, matching the harness. The two activity-pair ratios equal the article's Table S8 estimates
(0.889 and 0.624), and the visual control equals its 1.898 (article interval 1.355 to 2.653), because every cat saw or heard each
stimulus type once.

**Exploratory, decided after scoring.** In the same script: the first sound of a test day drew more gaze than
the later one (cat-centred ln(gaze + 1) +0.21), consistent with habituation. Negative calls were 23 of the
48 first sounds (48%). This near balance does not rule out effects of order within cats or homes.

**Conclusion.** For gaze toward the speaker, the published auditory null is informative. With homes as clusters,
the upper end of the 95% interval for the geometric mean of the within-cat ratios (gaze + 1 s)
was 1.004 for these recordings and 1.22 when the recordings were resampled. Both fall below 1.90. If anything,
cats looked less after negative calls, mostly after hiss compared with purr. That reverse effect was not mentioned
in the article's text, and it is not shown beyond the six recordings involved. This says how long cats looked. It
does not say what the calls mean to them or what the callers felt.

**Evidence strength.** Moderate, within scope. One study, 24 cats in 13 homes, 12 recordings, a published table
reanalysed. The positive control shows the measure is sensitive enough. Not blind. Self-checked; independent check
pending.

**Limits.**

- A reanalysis of the same trials, not a replication. Answer partly foreseeable from Table S8.
- 13 clusters are few; percentile bootstrap intervals can be too narrow. The *t* interval over homes agrees.
- Gaze over 120 s after one short call is a coarse outcome. The authors saw cats scan the room or sniff the floor
  after playback, which was not coded. Another outcome could respond to valence.
- Valence is the authors' label, rated by six human experts, not a measured state of the caller or listener.
- Call length is confounded with valence inside each pair (purr longer than hiss, yowl longer than trill). The
  pooled ratio balances it; the hiss–purr reverse effect could be a length effect.
- The 1.90 reference is a visual effect used as a yardstick. Nothing says a sound should move gaze as much as a
  life-size picture.

**One next discriminating test.** Measure the length of each of the 12 played recordings from the article's
audio supplement 12 (CC BY 4.0), without playing them to any animal, and test across recordings whether gaze
follows call length within each valence. An association would make length a plausible explanation for the hiss–purr difference.

**Reproduce.** Unpack `data_auditory.csv` and `data_visual.csv` from `5. PROCESSED DATA.zip` and `RAW_auditory.csv`
from `3. RAW DATA.zip` into one private folder, then run
`python -m experiments.cat_call_gaze_null DATA_DIR` and
`python experiments/cat_call_gaze_null_check/selfcheck.py DATA_DIR`. Tests:
`python -m unittest tests.test_cat_call_gaze_null` (synthetic data only). Runtime about 5 s.

## Handoffs and track record

- Track: B01 (recipient response). Parent: [PR #10](https://github.com/lazarevtill/pets2human/pull/10)
  applied a recording-set check to dog listeners; this applies it to cat listeners hearing cat calls. Merges the
  earlier candidate idea "cats gaze longer at negative calls", whose premise conflicts with the published null
- Independence: no repository work uses cat listeners or this dataset. The sibling Q15 test uses the same tables
  for approach, not gaze
- Track owner / data steward / analyst / first checker: Claude Code (Opus 5.5) for @lazarevtill, roles overlap.
  Independent checker: a separate agent after the PR is opened
- Plan commit `59529ac`; code `07f08dd`; [PR #72](https://github.com/lazarevtill/pets2human/pull/72), opened as a
  draft right after the plan commit
- Outputs: data steward, digests and terms above; analyst, the JSON output; first checker, the self-check script.
  Open: independent replay and the strongest rival (call length)
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md) (S79), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
  Proposed impact: qualifies a published finding; no new discovery
- Credits: Kiki E. Spoelstra, Jennifer Vonk, Evy van Berlo, José Kok and Mariska E. Kret collected, coded and
  released the data; Jenna Yeisley second-coded 20% of the videos. The caregivers gave informed consent, and the
  study had Leiden University animal-welfare and ethics approval (article). Changes made here: the tables were
  reduced to per-cat ratios and the summary numbers above. No table, row or per-cat value is shared
