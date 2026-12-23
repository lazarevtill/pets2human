# Run: B01 · does the call type a cat hears change whether it meows back?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: cats as listeners. One published playback study in 13 homes (S79), reanalysed from its
  public trial tables. This project plays no sounds to animals and opens no audio or video. No model is fitted
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as
  track owner, data steward, analyst and first self-checker. Roles overlap. An independent checker agent replays
  the PR afterwards
- Repository commit, runtime version, date, command: branch from `781ac5b`. Date 2026-12-23. Python 3.13 with
  numpy 2.4.6 and scipy 1.17.1. Command, fixed now:
  `python -I experiments/cat_meow_reply.py DATA_DIR > research/runs/2026-12-23-b01-cat-meow-reply.json`
  from the repository root, where `DATA_DIR` holds the four CSV files below
- Dataset source, pinned version and permitted use: S79, DataverseNL
  [doi:10.34894/EYN5Y7](https://doi.org/10.34894/EYN5Y7), version 1.0 (2026-04-10),
  [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Local, non-commercial analysis
  is allowed. Adapted material may not be shared
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: Kiki E.
  Spoelstra, Jennifer Vonk, Evy van Berlo, José Kok and Mariska E. Kret collected, coded and released the data.
  Jenna Yeisley second-coded 20% of the videos. Article: [PeerJ, doi:10.7717/peerj.21292](https://doi.org/10.7717/peerj.21292)
  (CC BY 4.0). Changes made here: the tables are reduced to new summary numbers. No table, row, per-cat,
  per-home or per-recording value is published
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: four CSV files
  (below), read locally. Columns read: `Subject`, `Household`, `Stim_valence`, `Stim_category`, `Stim_version`,
  `Stim_order`, `Test_day`, `Meow`, `Purr`, and in the raw files also `Hiss`, `Growl`, `Spit`, `Yowl`, `Trill`,
  `Vocal_other`. The `Name` column is never read into memory, outputs or Git. Non-commercial research. The
  caregivers gave informed consent (article). Outputs: summary numbers and original code only. The S79
  supplement-12 stimulus audio is not used (declined under the owner's licence rule of 2026-12-23)
- Documented basis for each step and any unresolved gap: S79 row in [SOURCES.md](../../SOURCES.md), first used
  by [PR #72](https://github.com/lazarevtill/pets2human/pull/72) under the same terms and limits. No new source.
  Source IDs S406 to S408, reserved for this test, are not needed and stay unused
- Labels and meaning: `Meow` and `Purr` are the authors' 1-0 codes. Each says whether the *listening* cat made
  that sound at least once in the 120 s trial. They are observed recipient behaviours. `Stim_category` is the
  call type played (hiss, yowl, trill, purr). `Stim_valence` is the authors' label for that call type (hiss and
  yowl negative, trill and purr positive), not a measured state. Nothing here is a meaning, a feeling or an intent
- Hypothesis / competing explanation: see [Plan](#plan)
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule)
- Split rule, unique group counts, duplicate and overlap audit: no model and no training, so no train/test split.
  All eligible cats are the reserved set and are scored once. Cats are the unit of the permutation test. Homes are
  the clusters for intervals and the leave-one-out robustness rule. Expected from #72: 24 cats, 13 homes,
  96 auditory trials, 12 recordings. The script reports the real counts
- Baseline, comparison and primary metric: baseline is the within-cat null that call type does not matter. The
  comparison is meowing across the four call types. Primary metric: exact within-cat permutation p of the
  spread statistic *S*, with the negative-minus-positive meow share Δ and its home-bootstrap interval
- Seed, validation procedure, resource budget and stop condition: seed 20261223. One scoring run, under a minute.
  Stop rules below
- Results: not yet scored
- Control outcome and plausible remaining confounds: see [Controls](#secondary-questions-and-controls)
- Reproduction artifacts (public, payload-free): to be added with the results
- Conclusion, no stronger than the evidence: not yet scored
- One next discriminating test: not yet scored

## Plan

**Question.** In the S79 playback trials, [Spoelstra and coauthors (2026)](https://doi.org/10.7717/peerj.21292)
played each cat one conspecific call per trial: a hiss, a yowl, a trill and a purr, from a speaker, at home.
Within cat, does whether the listening cat meows during the 120 s trial differ across the four calls it heard?

**Why it matters for a translator.** B01 asks whether a call predicts the recipient's next observable action.
A vocal reply that depends on the call type heard would be a call-to-response mapping a translator could use.
A null bounds that mapping for these 12 recordings and this coding. Meows are mostly directed at humans
(article, citing Moelk 1944 and Yeon et al. 2011). A meow here may be addressed to the caregiver or the
experimenter, not to the speaker. This test cannot tell who the meow was for.

**Why the paper does not settle it.** The authors coded each behaviour 1-0 per trial. They kept behaviours seen
in at least 10% of trials with a kappa or PABAK above 0.40. They then grouped behaviours into clusters and tested
the clusters. They report no effect of valence or of valence by activity on any auditory cluster (Table S8, read
by #72). They do not test `Meow` or `Purr` alone, by call type, or against the silent visual trials. Which
cluster holds `Meow` (Fig. S9) was not looked up. A cluster null makes a valence null for meowing likely, so the
valence part of the answer is partly foreseeable. The per-call-type and leakage questions are not.

**Source and digests.** The cached archives were checked against #72's record. The four CSV files were unpacked
into a private folder outside Git. The script checks each file's SHA-256 before reading.

| Archive (Dataverse file ID) | SHA-256 of archive | Inner file | SHA-256 of inner file |
| --- | --- | --- | --- |
| `5. PROCESSED DATA.zip` (616703) | `1385575c8eef42e442093700863c25ff07b71ff7892bb00cfa628a016771a61f` | `data_auditory.csv` | `8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb` |
| same | same | `data_visual.csv` | `ba2baf406129cd96c43089315ee074e21b6cb17baf904434018df29e74a8aff0` |
| `3. RAW DATA.zip` (616700) | `db5fa2ecd8faa9ce0311223da1462b3a8bc227d49cbfc300b732549f18f08ee4` | `RAW_auditory.csv` | `87530350908e13ae5c1e2d3f1bb9264eeef46316fe942b57e62505da3f7c6dfc` |
| same | same | `RAW_visual.csv` | `a2ee82c3477ab23de56d157757c9a835abb2c79cf0cf0ca0629bfcdf16abe7b3` |
| `README_data and scripts.txt` (616699) | `fc3da500780fd38eed760f3eb2f46ef2be7d1e52452f5a97b53b4877fc41690e` | column meanings | |

**Design facts from the article.** A session usually held two visual and two auditory trials, so the visual
trials are the same cats on the same days. A session began with two trials of one modality. The next day began
with the other. Visual stimuli were silent photographs. Sounds came from a Bluetooth speaker at about the volume
of a live call. The first author ran the trials and coded all videos in BORIS. A second coder, naïve to the
hypotheses, coded 20%. Coders of sound trials could hear the playback, so they were not blind to the call type.

**Eligibility.**

- Primary: cats in `data_auditory.csv` with exactly one trial of each of the four call types and `Meow` coded
  0 or 1 in all four. A cat that fails is left out and counted. The script stops if a call type's valence label
  disagrees with the article (hiss and yowl `neg`, trill and purr `pos`).
- Visual comparison: rows of `data_visual.csv` with a known posture (arch, crouch, approach, roll) and `Meow` or
  `Purr` coded 0 or 1, for cats eligible in the primary.

**Primary statistic.** For call type *j*, *p_j* is the share of eligible cats with `Meow` = 1 in the trial of
that type. *S* = Σ_j (*p_j* − mean *p*)². With every cat's meow count fixed, *S* ranks the same way as Cochran's Q.

**Null and p-value.** Within each cat the four call-type labels are exchangeable. Each cat with *k* meowed trials
places its *k* ones on the C(4, *k*) subsets of its trials with equal chance. The exact null distribution of the
four counts is built by convolution over cats. p = probability under the null that *S* is at least the observed
value. Cochran's Q and its chi-square (3 df) p are printed as a reference only.

**Effect size.** For each cat, *d_c* = mean `Meow` over its hiss and yowl trials − mean over its trill and purr
trials. Δ = mean of *d_c* over cats. Interval: household cluster bootstrap. Draw the homes with replacement and
keep all their cats. 2,000 draws, numpy `default_rng(20261223)`, percentile 2.5% to 97.5%. Also printed: the
number of cats meowing to each call type, and the exact within-cat two-sided p for Δ.

### Decision rule

Applied in this order, fixed now:

1. **Stop rule.** If fewer than 6 eligible cats meow in any auditory trial, report descriptive counts only. The
   primary verdict is then **inconclusive (too few meowing cats)**. Secondaries (b), (c) and (d) still run;
   (a) and (e) are reported as descriptive only.
2. **Supported: call type changes meowing**, if p ≤ 0.05 and p stays ≤ 0.05 in each of the leave-one-home-out
   sets (drop all cats of one home, rerun the exact test).
   - *Yowl qualifier.* A yowl is a long, meow-like call. A coder could mark the played yowl as the listener's
     meow. If the primary is supported, yowl has the highest meow share, and the exact test on hiss, trill and
     purr alone gives p > 0.05, the verdict reads **supported, but not separable from the played yowl being
     coded as a meow**.
3. **Contradicted within scope**, if p > 0.05 and the 95% interval of Δ lies strictly inside −0.15 to +0.15.
   Scope: no call-type effect detected and no negative-minus-positive difference in meow share of 0.15 or more,
   for these 12 recordings and this coding.
4. Otherwise **inconclusive**.

**Forecast.** Inconclusive, because meows are likely sparse. The forecast does not change the rule.

### Secondary questions and controls

All fixed now and reported whatever they show. No correction for multiple tests. None changes the primary verdict
except the yowl qualifier above.

- **(a) Sound trials against silent picture trials.** Per cat, *a_c* = share of its auditory trials with `Meow`
  − share of its visual trials with `Meow`. Report the mean over cats and its household bootstrap interval
  (2,000 draws, fresh `default_rng(20261223)`). Test: exact household sign flip. All cats of a home share a sign;
  all 2^H sign patterns; two-sided p on the cat-weighted mean. The rival: the two trial types differ in more than
  sound (speaker against photograph, order within the day).
- **(b) Purr leakage audit.** The listener's coded `Purr` is the same sound as one played call. If the coder
  marked the played purr as the cat's purr, `Purr` = 1 gathers in purr-playback trials.
  - (b1) *D* = share of cats with `Purr` = 1 in the purr-playback trial − mean share over the hiss, yowl and
    trill trials. Exact within-cat permutation p, one-sided (larger in purr trials).
  - (b2) Per cat, `Purr` in the purr-playback trial − share of its visual trials with `Purr`. Mean, household
    bootstrap interval and exact household sign-flip p, one-sided.
  - (b3) Share of visual trials with `Purr` and share of non-purr auditory trials with `Purr`, descriptive.
  - Reading: **leakage pattern present** if (b1) p ≤ 0.05 with *D* > 0 and the (b2) mean is above 0. Otherwise
    **not detected**. A present pattern is also what a real purr-to-purr reply would give. These tables cannot
    separate the two. Either way, the code would not be usable as a listener response without coding that
    separates the playback.
  - (b4) The same check on the raw listener codes the authors dropped (`Hiss`, `Yowl`, `Trill`, `Purr` in
    `RAW_auditory.csv`, counted as present if above 0): trials with the code by call type played, and the exact
    one-sided within-cat p that the code gathers in trials of the same call type. Descriptive, no verdict, because
    these codes failed the authors' occurrence or reliability filter.
- **(c) Balance.** Counts of auditory trials of each call type at each `Stim_order` position and on each
  `Test_day`. Meow share by `Stim_order` and by `Test_day`. Number of cat-days with both sound and picture
  trials. Descriptive only.
- **(d) Raw against processed.** For the same cat and recording, processed `Meow` against raw `Meow` > 0, and the
  same for `Purr`, in both modalities. Report matched trials and mismatches. The processed file is used whatever
  this shows.
- **(e) One recording left out.** For each of the 12 recordings, drop its trials and rerun the exact test. Cats
  keep their other three trials, and the labels are permuted over the trials each cat has left. Report the range
  of p, how many of the 12 give p ≤ 0.05 and the range of Δ. No per-recording value is printed.
- **Self-check route.** The primary p is recomputed by 100,000 Monte Carlo within-cat permutations (fresh
  `default_rng(20261223)`). It must agree with the exact p within Monte Carlo error.

**Competing explanations.**

| Explanation | What it predicts | Handled by |
| --- | --- | --- |
| Call type changes whether a cat meows | small p, holds without any one home | Primary |
| Call type does not matter | large p, narrow Δ interval around 0 | Primary falsifier |
| Too few meows to tell | stop rule, or wide interval | Stop rule, Δ interval |
| One home's cats carry the effect | p rises above 0.05 when that home is left out | Leave-one-home-out |
| One recording carries the effect | p rises when that recording is left out | (e) |
| The played yowl is coded as a meow | meows gather in yowl trials and vanish without them | Yowl qualifier |
| Any cat sound, not a type, prompts meowing | no type effect, but more meows in sound than picture trials | (a) |
| The played purr is coded as the cat's purr | `Purr` gathers in purr-playback trials | (b) |
| Order or day drives meowing | meow share differs by order or day | (c), descriptive only |
| The processed table does not match the raw coding | mismatches | (d) |

**Budget and stop condition.** One scoring run, under a minute. The script stops on a digest mismatch, a label
mismatch, or a `Meow` or `Purr` value other than 0 or 1 in an eligible row. Bugs found later are fixed in the open
with the first output kept.

**Data already inspected before this commit.** The S79 README. The header lines (column names only) of
`data_auditory.csv`, `data_visual.csv`, `RAW_auditory.csv` and `RAW_visual.csv`, their line counts (97, 99, 97
and 99) and their SHA-256. From the headers: `Meow` and `Purr` survived the authors' filter in both modalities,
`Vocal_other` only in visual, and `Hiss`, `Growl`, `Yowl` and `Trill` were dropped. That implies each kept code
occurred in at least 10% of trials overall, but says nothing by call type. The article text (methods, cluster
results) and #72's published aggregates (24 cats, 13 homes, 96 trials, 7 to 9 cats per recording). No `Meow`,
`Purr` or other outcome value was opened.

**Independence.** #72 analysed gaze time. #74 (open, blocked) analyses approach and needs a fitted model. #84
(open) analyses gaze against call length and needs the declined audio. #85 scored YAMNet on stimulus audio and
withdrew its S79 arm. None uses the listener's own sounds. No PR or branch asks about vocal replies in S79.

## Amendment 1 · before any statistic (2026-12-23)

**What happened.** The first scoring run (code `e6cadaa`) stopped while reading `data_auditory.csv`, as the
frozen stop rule requires. A `Meow` cell held the value `4`, not 0 or 1. The README calls these columns 1-0
occurrence codes. The error message showed only that one value. No count, share, p-value or other output was
produced. I then checked the file structure only: every row has as many fields as its header (46, 49, 84 and 84
fields), so the columns are aligned and the `4` really sits in the `Meow` column.

**Change, decided before any statistic.** The plan's label section defines `Meow` and `Purr` as whether the
listening cat made that sound at least once in the trial. The outcome now follows that meaning: a trial counts
as 1 if the processed value is above 0, else 0. Values must still be non-negative whole numbers; anything else,
or an empty cell, is handled as before (stop, or cat left out).

**Added outputs, fixed now.**

- For `Meow` and `Purr` in both processed files: how many cells are above 1, and the distinct values.
- In check (d): how many processed cells equal the raw count exactly, besides the presence agreement.
- A sensitivity line: the primary test and Δ with presence taken from the raw file (`RAW_auditory.csv`
  `Meow` > 0) for the same cats. The verdict stays on the processed file.

Nothing else changes: question, eligibility, statistic, tests, seeds, thresholds and decision rule stay as
frozen. This amendment is committed before the second run.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01. Parents: [#72](https://github.com/lazarevtill/pets2human/pull/72)
  (same trials, gaze) and [#10](https://github.com/lazarevtill/pets2human/pull/10) (dog listeners). Plan commit and
  PR to be filled in after the draft opens
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill performs the track
  owner, data steward, analyst and first self-check roles; roles overlap. Independent checker: a separate agent
  after the PR is opened
- Output from each role and unresolved responsibility: data steward, digests and terms above; analyst and
  self-check, to follow
- Independent replay or self-check; separate fresh-data replication if any: self-check route above; independent
  replay pending; no new-data replication
- Links to contribution log, source-use row and proposed discovery impact: to be added with the results
