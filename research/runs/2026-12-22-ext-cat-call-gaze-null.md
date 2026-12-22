# Run: B01 · is the cats' null gaze response to negative cat calls an informative null?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: cats as listeners. One published playback study in 13 homes, reanalysed from its
  public tables. This project plays no sounds to animals and opens no audio or video
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first checker. An independent checker agent reviews the PR afterwards
- Date: 2026-12-22. Python 3.13 with numpy 2.4.6 (`experiments/cat_call_gaze_null_requirements.txt`)
- Planned command: `python -m experiments.cat_call_gaze_null DATA_DIR`, where `DATA_DIR` holds the three CSV
  files listed below. The script checks their SHA-256 first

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

## Handoffs and track record

- Track: B01 (recipient response). Parent: [PR #10](https://github.com/lazarevtill/pets2human/pull/10)
  applied a recording-set check to dog listeners; this applies it to cat listeners hearing cat calls. Merges the
  earlier candidate idea "cats gaze longer at negative calls", whose premise conflicts with the published null
- Independence: no repository work uses cat listeners or this dataset. The sibling Q15 test uses the same tables
  for approach, not gaze
- Track owner / data steward / analyst / first checker: Claude Code (Opus 5.5) for @lazarevtill, roles overlap.
  Independent checker: a separate agent after the PR is opened
- Plan commit: this commit. PR: opened as a draft right after it
