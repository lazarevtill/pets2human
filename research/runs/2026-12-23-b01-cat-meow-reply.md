# Run: B01 · does the call type a cat hears change whether it meows back?

- Status: **inconclusive** for the primary under the frozen rule, as forecast. The test detected no difference by call
  type (5, 4, 5 and 5 of 24 cats; exact p = 1.0), but the interval of the valence difference (−0.225 to +0.140)
  is too wide to rule out 0.15. The test had little power, so a call-dependent reply is not excluded. Plan frozen
  in `afbea17`, amendment 1 in `f7436fa` before any statistic, scorer `01dbf8a`, scored once. The corrected raw
  trial matching (`d99d6f6`) was replayed by the track owner and gives the same output byte for byte.
  [Independent check](https://github.com/lazarevtill/pets2human/pull/106#issuecomment-8005699423): numbers
  reproduced, three wording fixes. [Changes after independent check](#changes-after-independent-check--2026-12-23).
  [Results](#results--2026-12-23)
- Species and scope: cats as listeners. One published playback study in 13 homes (S79), reanalysed from its
  public trial tables. This project plays no sounds to animals and opens no audio or video. No model is fitted
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5) acts as
  track owner, data steward, analyst and first self-checker. Roles overlap. A separate agent checked the earlier scorer
  at `7943a85` ([check](https://github.com/lazarevtill/pets2human/pull/106#issuecomment-8005699423)). The track owner
  replayed the revised raw matching (`d99d6f6`) with identical output; a separate replay of it is still open.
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
  (CC BY 4.0). Changes made here: the tables are reduced to new summary numbers. Only summary counts and statistics
  are published. Pooled totals may still reveal rare frequencies.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: four CSV files
  (below), read locally. The scorer loads and decodes each CSV before selecting columns. It retains
  `Subject`, `Household`, `Stim_valence`, `Stim_category`, `Stim_version`, `Stim_order`, `Test_day`,
  `Meow`, `Purr` and, where present, `Hiss`, `Yowl` and `Trill`. The parser discards `Name` and other
  unused fields before analysis. No names appear in the results or Git. Non-commercial research. The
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
- Results: [below](#results--2026-12-23). Per-type support: 24 cats per call type; 19 of 96 sound trials and
  23 of 96 picture trials had a meow
- Control outcome and plausible remaining confounds: the sound-minus-picture interval includes zero.
  All tests omitting one home or recording remained nonsignificant. These checks
  did not recompute the bootstrap interval. The exploratory picture comparison was inconclusive.
  Cats that meowed in one modality mostly meowed in the other, but cats of a home mostly share that status,
  so this overlap cannot separate a cat habit from a home or session effect (X2, X4). See [Controls](#secondary-questions-and-controls)
  and [Results](#results--2026-12-23)
- Reproduction artifacts (public, payload-free): [scored output](2026-12-23-b01-cat-meow-reply.json) (SHA-256
  `b29e6d48838d834591e106eae520f5195342fabae28a167d0d3d7e39b0c9ddb1`) and
  [exploratory output](2026-12-23-b01-cat-meow-reply-exploratory.json) (SHA-256
  `de6acb2d3325cba9e8a454da2bff82ed28c39d74e1c77fc953f7ba0b6376446b`), and, after the independent check,
  [exploratory homes output](2026-12-23-b01-cat-meow-reply-exploratory-homes.json) (SHA-256
  `90c6f201d8c454a5d04b1e335c6464b3445eb906119d4aa9f6b62e7e7299d93a`). Code: `experiments/cat_meow_reply.py`,
  `experiments/cat_meow_reply_check.py`, `experiments/cat_meow_reply_explore.py`,
  `experiments/cat_meow_reply_explore_homes.py`; tests:
  `tests/test_cat_meow_reply.py` (synthetic data only)
- The trial tables record whether a meow occurred in 120 seconds. There was no sign that call type changed
  meowing. The test had little power, so a call-dependent reply is not excluded: the comparison is inconclusive.
  Timing, direction and intended recipient are unknown. The raw-trial checks were replayed with the corrected
  matching rule and did not change.
- One next discriminating test: [below](#results--2026-12-23)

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

## Results · 2026-12-23

### Maintainer check · 2026-12-23

The published JSON files retain the original run. Its raw comparisons matched only subject and
stimulus category. A synthetic row with a different recording or household still matched. The
original code also treated missing raw observations as zero in two checks. **Hold the raw-code
check (b4), raw agreement (d) and raw presence sensitivity** pending an authorized replay. This
finding concerns how the scorer matches trials. It does not show that the source rows differ.

Within each modality the corrected scorer requires a unique match on subject, household, stimulus
category, stimulus version, test day and order. It counts unmatched observations in (d) and
withholds any raw comparison that lacks a required observation. Synthetic tests covered duplicate,
missing and changed keys and missing values. Neither private tables nor stimulus audio were accessed
for this check. The primary uses processed observations. Its original counts of 5, 4, 5 and 5 give
a contrast of −1/48. With 19 positives across four equally sized groups this is the most even split
possible, so the exact upper-tail p-value for spread is 1.

### Changes after independent check · 2026-12-23

A separate checker agent replayed `7943a85`
([comment](https://github.com/lazarevtill/pets2human/pull/106#issuecomment-8005699423)). Both JSON files matched
byte for byte, and its own pandas code gave the same counts, p-values, Δ and intervals. It found no process or
rights problem and asked for three wording fixes. The frozen plan, amendment 1 and every published number of the
original run are unchanged. The maintainer made first wording fixes in `d99d6f6` and `8172151`. The track owner
then completed them and added X4:

1. **Overclaim removed.** Earlier text said meowing looked like "a habit of the cat or the session ... not a reply
   to the call". The frozen rule gives inconclusive, not a null. The checker simulated each cat's meow total fixed,
   with meows twice as likely in trill or purr trials; the frozen test reached p ≤ 0.05 in only about 16% of 200
   runs. The record and PR now say: no sign that call type changed meowing; the test had little power, so a
   call-dependent reply is not excluded.
2. **X2 qualified for homes.** X2 (Fisher p = 0.013) treated cats as independent. New exploratory X4
   (`experiments/cat_meow_reply_explore_homes.py`, decided after the check) repeats it with homes as units. Of 7
   multi-cat homes, only 2 are mixed for sound meowing and 3 for picture meowing. With homes as units the table is
   8 both, 0 sound only, 3 picture only, 2 neither: Fisher p = 0.13. An exact within-home permutation (sound status
   shuffled among the cats of each home) gives 9 cats meowing in both against a null mean of 9.25, p = 1.0. So X2
   cannot separate a cat habit from a home or session effect. These numbers match the checker's.
3. **Pooling claim softened.** The scored output pools cats that meowed in 3 or 4 trials, but the bins
   `[14, 4, 4, 2]` and the total of 19 still let a reader work out one cat with 3 and one with 4. X2 also has a
   cell of one cat. The record and SOURCES.md no longer say that no single cat's outcome is shown. They say that
   rare frequencies can be inferred from pooled totals and that no row or identifier is published. No output was
   changed for this.

**Replay of the corrected raw matching.** The maintainer's correction (`d99d6f6`) requires a unique match on
subject, household, stimulus category, version, day and order before any raw comparison. I replayed that scorer on
the same four local CSV files (digests checked). Its output is byte-identical to the archived scored JSON
(`b29e6d48…c9ddb1`): every trial matched uniquely, none was unmatched, and the (b4), (d) and raw-presence
numbers stand. The self-check and exploratory scripts also reproduced (`de6acb2d…76446b`). So the archived
outputs remain the published result, and head reproduces them. This replay is by the track owner, not
independent; a separate replay of the revised scorer is still open.

**Tests after the check.** `tests/test_cat_meow_reply.py` now has 16 synthetic tests (11 original, 3 from the
matching fix, 2 for X4). The whole suite passed on the code of `3ea65c7`: 704 tests, 2 skipped, run as three module
lists in parallel because of machine load. The two modules that read the records (`test_licensing`,
`test_s01_s52_overlap`) were rerun on the final records and pass.

### Original result

Scored once with code `01dbf8a` on the frozen plan and amendment 1. Runtime about one minute on a loaded machine.
Shares are out of 24 cats unless stated.

**Table checks.** 96 sound trials, all eligible: 24 cats, 13 homes, 12 recordings, one trial of each call type
per cat, each recording played to 7 to 9 cats. No cat was left out. 10 cats meowed in at least one sound trial,
in 19 trials in all. That passes the stop rule (6 cats).

**Primary.**

| Call type heard | Cats that meowed |
| --- | --- |
| hiss | 5 |
| yowl | 4 |
| trill | 5 |
| purr | 5 |

- Spread *S* = 0.0013. Exact within-cat p = **1.0**. With 19 trials containing a meow, 5-5-5-4 is the most even split possible, so no
  arrangement can be more even. Cochran's Q = 0.29 (chi-square p = 0.96), for reference.
- Δ, negative minus positive meow share = **−0.021**, 95% home-bootstrap interval **−0.225 to +0.140**. Exact p = 1.0.
- Leave one home out: p from 0.84 to 1.0 over the 13 sets. Yowl did not have the highest share, so the yowl
  qualifier does not apply (p without yowl = 1.0).
- Self-check, Monte Carlo (100,000 within-cat permutations): p = 1.0.
- **Verdict: inconclusive under the frozen rule.** Not supported, because p > 0.05. Not contradicted, because the
  interval's lower end (−0.225) reaches past −0.15. The interval leaves room for up to about 0.2 more meowing after
  trill and purr than after hiss and yowl. The forecast (inconclusive) was right.

**(a) Sound against silent pictures.** 19 of 96 sound trials and 23 of 96 picture trials had a meow. Mean per cat,
sound minus picture: −0.042 (−0.132 to +0.060), exact home sign-flip p = 0.53. Cats did not meow more when they
heard a cat call than when they saw a silent photograph.

**(b) Purr leakage audit: not detected.**

| Trials with the listener's coded purr | Count |
| --- | --- |
| hiss played | 3 of 24 |
| yowl played | 3 of 24 |
| trill played | 3 of 24 |
| purr played | **1 of 24** |
| silent pictures | 10 of 96 |

- (b1) Purr-playback share minus the other sound trials: −0.083, one-sided exact p = 1.0.
- (b2) Purr-playback trial minus the cat's picture trials: −0.063 (−0.121 to 0.000), one-sided p = 0.97.
- The listener's purr was *rarest* in purr-playback trials. That is the opposite of what leakage predicts.
- (b4) Raw-code check. Replayed with the corrected matching, same numbers. The listener's `Hiss` and `Yowl` never appear in any sound trial. `Trill`
  appears in 6 trials (3 hiss, 1 yowl, 2 trill, 0 purr), one-sided p = 0.48 for gathering in trill trials. So the
  coder did not mark played hisses or yowls as the cat's own, as far as these tables show.

**(c) Balance, descriptive.** Trill and purr were played six times at each position 1 to 4. Hiss and yowl were not
balanced by position (hiss 7, 3, 8 and 6 at positions 1, 2, 3 and 4 or later; yowl 5, 9, 3 and 7). One hiss trial
is coded at position 5, outside the README's 1 to 4; it is pooled with position 4 in the output. Meow share by
position: 3 of 24, 4 of 24, 6 of 23, 6 of 25. By test day: 6 of 45, 12 of 47, 1 of 4. Of the cat-days with sound
trials (48), 46 also had picture trials.

**(d) Raw comparison, replayed with the corrected matching, same numbers.** In `data_auditory.csv`, `Meow` and `Purr` equal the raw counts in all 96 trials. They
are counts, not the 1-0 codes the README describes: 12 `Meow` and 5 `Purr` cells are above 1, up to 5 and 4. In
`data_visual.csv` both columns are 1-0, and presence agrees with the raw file in all 96 trials (13 raw `Meow` and
4 raw `Purr` counts above 1 were reduced to 1). Presence from the raw file gives the same primary result (0 trials
differ). Whether the authors' cluster counts used these auditory counts was not checked.

**(e) One recording left out.** Over the 12 sets, p ranged from 0.36 to 1.0 and Δ from −0.063 to +0.021. All
twelve omission tests had p above 0.05.

**Self-check by a second route (same agent, not independent).** `experiments/cat_meow_reply_check.py` reads the
tables with pandas and computes the exact p by a dictionary convolution. It gives the same counts by call type, the
same purr counts, Δ −0.0208, p 1.0, sound-minus-picture −0.0417 over 24 cats and 10 of 96 picture trials with purr.

**Output change after scoring, disclosure only.** The first output (SHA-256 `450d77f1…ac714`, kept privately) showed
one position-5 trial on its own and the number of cats that meowed in 3 and in 4 trials, cells of one. The script
now pools position 5 with 4 and 3 with 4 meowed trials. Pooling changed no test statistic. As the independent check
noted, the pooled bins and the total of 19 still let a reader work out that one cat meowed in 3 trials and one in 4.
No individual rows or identifiers are included in the report.

**Exploratory, decided after scoring.** Script `experiments/cat_meow_reply_explore.py`.

- X1. Within cat, second test day minus first, sound and picture trials together: +0.040 (−0.036 to +0.125),
  home sign-flip p = 0.47. No clear day effect.
- X2. Of the 10 cats that meowed in a sound trial, 9 also meowed in a picture trial. Of the 14 that did not, 5 did.
  Fisher exact p = 0.013 (odds ratio 16.2), cats as units, homes ignored. The [independent check](https://github.com/lazarevtill/pets2human/pull/106#issuecomment-8005699423)
  also grouped by home. Cats of a home mostly share this status, so X2 cannot separate a cat habit from a home or
  session effect. See X4 below.
- X3. Picture type, within cat, with the frozen test: back arch 7, crouch 5, approach 5, roll 6 cats meowed.
  Exact p = 0.94. Δ (arch and crouch minus approach and roll) +0.021 (−0.100 to +0.109). Meowing did not track
  the picture either. In this protocol meowing showed no detectable dependence on any stimulus type, so the sound
  null says little about calls in particular.
- X4, added after the independent check. X2 with homes as units: 8 homes with meowing in both modalities, 0 in
  sound only, 3 in picture only, 2 in neither, Fisher p = 0.13. Within-home permutation p = 1.0 (9 cats meowing
  in both, null mean 9.25). Only 2 of 7 multi-cat homes are mixed for sound meowing and 3 for picture meowing.

**Clarifications.** Parsing reads complete rows locally. The scorer discards `Name` and the unused
raw columns `Growl`, `Spit` and `Vocal_other` before analysis.

**Conclusion.** In these 96 trials, 4 or 5 of 24 cats meowed during trials of each call type.
There was no sign that call type changed meowing. The interval allows differences of about 0.2 in
meow share, and the test had little power, so a call-dependent reply is not excluded. The comparison
is inconclusive. Among the ten cats that meowed during sound trials, nine also meowed during picture
trials. That exploratory overlap follows homes as much as cats (X4), so it cannot identify a cat habit,
a home or session effect, a reply or an intended recipient. The processed table shows no concentration
of coded purring during purr playback.

**Evidence strength.** Weak for the primary: 19 meow trials in 10 cats, 13 homes, one study, a reanalysis that was
partly foreseeable from the cluster null. Moderate for the leakage audit within these tables: the direction is
opposite to leakage, but purr counts are small (1 to 10 per cell). A [separate checker](https://github.com/lazarevtill/pets2human/pull/106#issuecomment-8005699423)
reproduced both JSON outputs at `7943a85` and independently obtained the primary counts and interval.
The checker also reported low power in an exploratory simulation: about 16% for a twofold call-type effect. That
replay preceded the trial matching correction in `d99d6f6`. The track owner then replayed the corrected scorer on the
same tables; its output is byte-identical to the archived JSON. That replay is not independent.

**Limits.**

- A reanalysis of the same trials as #72, not a replication. 24 cats, 13 homes, 12 recordings.
- The outcome is "meowed at least once in 120 s". A meow 100 s after the call counts like one 1 s after it. The
  tables have no timestamps, so a short-latency reply cannot be separated from background meowing.
- The coder ran the trials and heard the playback. A second coder checked 20% of videos; the agreement for `Meow`
  and `Purr` (article Tables S6B and S6C) was not read here.
- Who the meow was for is unknown. Caregivers and the experimenter were around the sessions.
- The picture comparison differs in more than sound: a photograph instead of a speaker, and its own order in the day.
- The leakage audit can only see leakage that gathers by call type. Leakage spread evenly would not show.
- Amendment 1 was made after seeing one cell value (4). It follows the plan's stated label meaning. The raw
  comparison was replayed with the corrected matching rule and did not change.
- Low power: with these 19 meow trials, a twofold call-type effect would be detected in only about 16% of
  simulated runs (independent check).
- Valence is the authors' label for each call type, not a measured state.

**One next discriminating test.** In the same S79 tables, test whether meowing and coded interaction
with the caregiver occur in the same trial more often than expected within cat. Freeze the comparison
across sound and picture trials before testing. Co-occurrence alone cannot establish whom a meow addresses.

**Reproduce.** The archived outputs came from `14d6779`. Keep them intact and compare the current
scorer in a private working directory. Unpack `data_auditory.csv` and `data_visual.csv` from `5. PROCESSED DATA.zip` and `RAW_auditory.csv`
and `RAW_visual.csv` from `3. RAW DATA.zip` into one private folder `DATA_DIR`, then, from the repository root:

```
python -I experiments/cat_meow_reply.py DATA_DIR > DATA_DIR/meow-audit.json
python -I experiments/cat_meow_reply_check.py DATA_DIR
python -I experiments/cat_meow_reply_explore.py DATA_DIR > DATA_DIR/meow-exploratory.json
python -I experiments/cat_meow_reply_explore_homes.py DATA_DIR > DATA_DIR/meow-exploratory-homes.json
python -m unittest tests.test_cat_meow_reply
```

Python 3.13, numpy 2.4.6, scipy 1.17.1, pandas 3.1.2 for the self-check only. The scorer checks each file's SHA-256 first.
At the head after the independent check, the first and third outputs are byte-identical to the archived JSON files
(`b29e6d48…c9ddb1`, `de6acb2d…76446b`), and the fourth matches the published homes output (`90c6f201…99d93a`).

The whole suite (`python -m unittest discover -s tests`) passed at `14d6779`: 699 tests, 2 skipped. On a heavily
loaded machine it was run as two module lists in parallel (66 and 633 tests). After the independent check the
module has 16 synthetic tests (11 original, 3 from the maintainer's matching fix, 2 for X4); the whole-suite
result at the new head is in [Changes after independent check](#changes-after-independent-check--2026-12-23).

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01. Parents: [#72](https://github.com/lazarevtill/pets2human/pull/72)
  (same trials, gaze) and [#10](https://github.com/lazarevtill/pets2human/pull/10) (dog listeners). Plan commit
  `afbea17`; amendment 1 `f7436fa`; scorer `01dbf8a`; [PR #106](https://github.com/lazarevtill/pets2human/pull/106),
  opened as a draft right after the plan commit
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill performs the track
  owner, data steward, analyst and first self-check roles; roles overlap. A separate agent checked `7943a85`
  ([check](https://github.com/lazarevtill/pets2human/pull/106#issuecomment-8005699423)). The maintainer corrected
  the raw trial matching in `d99d6f6`
- Output from each role and unresolved responsibility: data steward, digests, terms and the raw-against-processed
  audit (d); analyst, the JSON outputs; first self-check, the pandas script and the Monte Carlo p; independent
  checker, the replay and the power and home checks. The track owner replayed the revised raw comparisons with
  identical output; a separate replay of them is still open. Open: the caregiver-interaction test above
- Independent replay or self-check; separate fresh-data replication if any: self-check by a second route, same
  agent, followed by the independent replay of the original outputs and the track owner's replay of the corrected
  matching. No new sample was tested.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md](../../SOURCES.md) (S79 use row), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md). Proposed
  impact: no discovery changed; adds a bounded inconclusive result to B01 and a data note on the S79 tables
- Credits: Kiki E. Spoelstra, Jennifer Vonk, Evy van Berlo, José Kok and Mariska E. Kret collected, coded and
  released the data; Jenna Yeisley second-coded 20% of the videos. Changes made here: the tables were reduced to
  the summary numbers above. Rare frequencies may be inferred from pooled totals.
