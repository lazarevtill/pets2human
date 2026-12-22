# Run: B01 · do female but not male cats respond faster to high-arousal kitten calls when each cat counts once?

- Status: **proposed; plan frozen before the data table was opened**
- Species and scope: adult cats as listeners. One published playback study with 17 cats from one
  breeding colony, reanalyzed. This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as the owner's agent, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branched from `49cad9a`, 2026-12-22.
  Python 3.13, standard library only. Command in [Reproduction](#reproduction), filled in after
  the run.
- Dataset source, pinned version and permitted use: Additional file 1 of
  [Konerding and coauthors (2016)](https://doi.org/10.1186/s12862-016-0718-9),
  `12862_2016_718_MOESM1_ESM.xlsx`, 18,914 bytes, MD5 `e852313747004317eaff8fcfba70179a`,
  SHA-256 `16691c2ef895488e94365a2f4c4af9941ccbb73f9477e29eb3301ebe0e837508`
  ([figshare file 7152122](https://ndownloader.figshare.com/files/7152122), item 4425482 v1,
  collection [10.6084/m9.figshare.c.3631580](https://doi.org/10.6084/m9.figshare.c.3631580)).
  Fetched on 2026-12-22 into a local cache outside Git; both digests checked by this run.
- Creator, collection and annotation credits: Wiebke S. Konerding, Elke Zimmermann, Eva Bleich,
  Hans-Jürgen Hedrich and Marina Scheumann. Experiments, video coding and statistics by WSK;
  kitten recordings and acoustic analysis by MS. Cats from the breeding colony of the Central
  Animal Facility, Hannover Medical School. Changes: per-cat summaries and aggregates computed;
  no rows copied.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `Raw data_GEE` (cat, sex, experience, arousal, trial, latency). Sheet
  `Raw data_Acoustic analysis` is opened only for the caller check below, and only its stimulus
  labels and any latency columns are read. Non-commercial research. Public outputs: aggregates,
  per-cat summaries under new labels (F1–F8, M1–M9), and original code. The authors' cat IDs
  are not published.
- Documented basis: the article's Rights statement says the article is
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and that the
  [CC0 waiver](https://creativecommons.org/publicdomain/zero/1.0/) applies to the data made
  available in the article. The figshare item lists CC BY 4.0 and CC0. Either allows analysis and
  publication of derived numbers; credit is given anyway. The
  [T-18 audit](2026-12-21-cat-source-audit.md) listed this file as a table of measurements with
  7 callers and recorded its license as "none found" for the paper PDF; the figshare item corrects
  that. New source ID **S84** (provisional; renumber if another PR takes it first). The kitten
  recordings are not part of the file and are not used.
- Labels and meaning: see [Labels](#labels).

## Question

[Konerding and coauthors (2016)](https://doi.org/10.1186/s12862-016-0718-9) played 14 kitten
isolation calls to each of 17 adult cats (8 female, 9 male) while the cat drank. Seven kittens
each supplied one call recorded in a "Low arousal" condition (left alone on the floor) and one in
a "High arousal" condition (also lifted or turned over by a person). The outcome is the latency to
orient toward the loudspeaker within the first second. A GEE over 238 presentations found a
Sex × Arousal interaction (W = 11.81, p < 0.001). Females oriented faster to High calls
(W = 22.67, p < 0.001); males did not differ (W = 0, p = 0.96).

**When each cat counts once, is the female-minus-male difference in the High-call speed-up above
zero? And does the female speed-up hold across the 7 kitten callers?**

**Why the paper does not settle it.**

1. A significant effect in females and a non-significant one in males does not show that the two
   differ ([Nieuwenhuis and coauthors 2011](https://doi.org/10.1038/nn.2886), S31). The GEE
   interaction does test the difference, but its standard errors rest on only 17 cats, which is
   few for that method, and the Wald statistic comes from a backward-selected model.
2. Every cat heard the same 14 calls from 7 kittens. The GEE treats calls as fixed, so a result
   carried by one or two kittens' call pairs would still look strong
   ([Kroodsma 1990](https://doi.org/10.1016/S0003-3472(05)80180-0), S32).

This run uses one number per cat and exact tests with no model fit.

**This is not a blind test.** The paper's Figure 3b caption says that all eight females responded
faster to High than to Low calls. That fixes the sign of the female-only check in advance. The
male spread, the size of the female-minus-male difference at the cat level, and the caller check
are not printed.

## Labels

From the paper's methods and its "Availability of data and materials" statement, read before the
file was opened.

| Column (as described) | Meaning | Kind |
| --- | --- | --- |
| ID | The listening adult cat. 17 cats, 14 rows each | Group |
| sex | 1 male, 2 female. All intact, aged 1–8 years | Listener metadata |
| experience | 0 naive, 1 has raised kittens. 4 of 8 females experienced | Listener metadata |
| arousal | 1 Low, 2 High: the recording condition of the kitten, defined by what was done to it | Situation of the caller (recording condition) |
| trial | 1–14; the paper models it as presentation order (AR-1) | Order |
| latency | Seconds from stimulus onset to orienting head or body to the loudspeaker, scored in slow motion to 0.04 s within the first second | Recipient behavior |

"High" and "Low" arousal name recording conditions. They are not measured feelings of the kittens
and not something the listening cat is known to perceive. A faster orientation is a recipient
behavior, not an inferred intent. Nothing here translates a call.

## Eligibility and coding, fixed before opening

- All rows of `Raw data_GEE`. A cat needs at least one Low and one High row.
- **Non-responses.** The methods state the scoring window: the first second after stimulus
  onset; later responses were "supposed to be random behaviours". So every presentation without
  an orientation inside 1 s gets latency **1.0 s** (the window end). Concretely:
  - blank, text or negative values, and values above 1.0 s, are set to 1.0 s;
  - if at least 25% of all rows are exactly 0, a 0 is read as a non-response code and set to
    1.0 s; otherwise a 0 is a real latency;
  - if more than half of the positive numbers exceed 5, the column is read as milliseconds and
    divided by 1000 first.
  The harness prints how many rows each rule touched.
- The restricted latency r = min(latency, 1.0 s) is the time to orient, counted up to the window
  end. Its mean is the restricted mean time to orienting.
- **Why a mean and not the median in the test outline.** The paper says cats turned to the
  loudspeaker in only 36% of presentations. With 7 trials per condition, most cats' median would
  then be the window end, so the median difference would be zero for most cats whatever the
  effect. The median version is kept as robustness check R1.

**Per-cat speed-up** d = mean r over Low trials − mean r over High trials, in seconds. Positive
means the cat oriented sooner, or more often within 1 s, after High calls.

**Stop rules.** The harness stops, and nothing is scored, if the sheet does not hold 17 cats with
8 coded female and 9 male, or not 238 rows. It reports, but does not stop for, these differences
from the paper: a cat without 7 Low and 7 High rows, a female experience count other than 4, and
fewer than 40 or more than 120 orientations within 1 s (the paper's 36% of 238 is 86, before the
1 s cut). No coding rule is changed after the results are seen.

## Primary test

- Statistic: **D = mean d of the 8 females − mean d of the 9 males**, in seconds.
- Test: exact permutation of the sex labels over the 17 cats. All C(17, 8) = 24,310 ways of
  choosing 8 cats as "female" are enumerated. Two-sided p = share of labelings with
  |D| ≥ |observed D| (tolerance 1e-12).
- Interval: 95% percentile interval from 10,000 bootstrap resamples of cats with replacement
  within each sex. Seed 20261222.
- Reference: the published Sex × Arousal Wald statistic, W = 11.81, p < 0.001. It is quoted, not
  refitted.

**Decision rule** (one primary test, α = 0.05):

- *Supported at the cat level:* D > 0 and exact p ≤ 0.05.
- *Not supported at the cat level (falsifier met):* exact p > 0.05. Reported as inconclusive if
  D > 0, with the interval.
- *Contradicted in direction:* D ≤ 0. Then "females but not males" is not supported at the cat
  level, whatever the p-value.

**Each sex on its own** (secondary, does not change the verdict): females, exact sign-flip test of
mean d over 2^8 = 256 sign assignments, one-sided (d > 0). Males, the same over 2^9 = 512,
two-sided. Each with a 95% bootstrap interval (same seed). A male p > 0.05 does not show that
males have no effect; the interval says which sizes remain possible.

## Caller check (secondary)

Every cat heard the same 7 call pairs, so the cat-level test cannot see whether one kitten
carries the effect. The caller is the unit here.

- Caller identity is taken only from column labels, in this order:
  1. a column in `Raw data_GEE` whose label names the caller, kitten, sender or stimulus;
  2. otherwise, `Raw data_Acoustic analysis`, if it gives a latency per stimulus for a sex with
     a sender label and an arousal label. Those values are used as the authors computed them; their
     non-response coding may differ from the rule above, and the record will say so;
  3. otherwise the caller check is **blocked** and reported as such. Trial numbers are not assumed
     to map to callers unless a column label says so.
- Per caller c and sex: s_c = mean over that sex's cats of (r to c's Low call − r to c's High
  call), or the sheet's Low − High value under route 2.
- Test: exact sign-flip over 2^7 = 128 assignments, one-sided (s > 0), for females; the same for
  males if available. Also leave one caller out: the mean s over the other 6, for each of the 7.
- *Female effect shown across callers:* one-sided p < 0.05 (the smallest possible p is
  1/128 = 0.008) and the mean stays above 0 when any one caller is left out. Otherwise "not shown
  across callers".

## Competing explanations and robustness checks

All checks are reported whatever they show. None can turn the verdict positive.

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Females speed up to High calls and males do not | D > 0 | Primary test |
| The GEE result rests on one or two cats | Primary p large, or unstable when one cat is dropped | Primary test; R4 |
| One or two kittens' call pairs carry the effect | Caller test fails or a single caller drives the mean | Caller check |
| High calls make cats orient more often, not sooner | Effect in the share of responses (R2), not in latency among responses (R3) | R2, R3 |
| Habituation: High calls happened to come earlier in a cat's series | Effect shrinks after adjusting for trial | R5 |
| The summary choice drives the answer | R1 differs from the primary | R1 |
| Breeding experience, not sex | Experienced females differ from naive ones | R6, descriptive only (4 against 4) |
| Sexes were housed in separate same-sex groups and tested in two different cages | Same as the first row | **Cannot be ruled out**: sex, housing group and cage go together in this design |

- **R1, medians.** d from medians of r instead of means; same exact permutation test.
- **R2, response share.** Per cat, share of High trials with an orientation inside 1 s minus the
  share for Low trials; same exact permutation test.
- **R3, latency among responses.** Per cat, mean latency of oriented Low trials minus that of
  oriented High trials, for cats with at least one orientation in each condition; exact
  permutation over the eligible cats.
- **R4, leave one cat out.** D and its exact p with each of the 17 cats dropped in turn: range of
  p and any sign change.
- **R5, trial order.** Only if trial varies within arousal for at least one cat (that is, trial is
  presentation order). Per cat, least squares of r on an intercept, High (0/1) and trial number;
  the High coefficient with its sign flipped replaces d. Same exact permutation test. Also the
  mean trial number of High minus Low trials, per sex. If arousal is a fixed function of trial in
  every cat, R5 is skipped and reported as not applicable.
- **R6, experience.** Mean d of the 4 experienced and the 4 naive females, descriptive.
- **Printed-fact check.** Number of females whose mean raw latency (as coded in the file) is lower
  for High than for Low calls. Figure 3b says 8 of 8. A difference is reported as a discrepancy.

## Forecast and budget

- Planner's forecast: inconclusive with 8 against 9 cats.
- Owner's forecast after reading the full paper: D > 0; female-only check positive for most or
  all females; primary exact p somewhere between 0.005 and 0.15, with about even odds of
  p ≤ 0.05. Caller check: about even odds of being blocked because the GEE sheet has no caller
  column.
- Budget: seconds of compute. One scoring run. Any code change after the run that alters a number
  is logged below as an amendment, with both numbers.

## Data already inspected

- This run: the full article text (methods, results with the W values above, the Figure 3 and 4
  captions, and the data availability statement). The file's size and digests were checked; its
  contents were not opened before this plan was committed.
- [T-18 (PR #18)](https://github.com/lazarevtill/pets2human/pull/18) listed the file as a table of
  measurements with 7 callers.
- The planner saw the figshare metadata and an article summary (W = 22.67 for females).
- No open PR asks this question (checked on 2026-12-22 with `gh pr list --state open`).

## Independence

This is the first test in the repository with cats as listeners. It comes from a different lab
(Hannover colony), call type and species than [PR #10](https://github.com/lazarevtill/pets2human/pull/10),
which tested dogs. It applies the difference-of-effects check of PR #10 to cats.

## Amendment 0, before scoring (2026-12-22)

Made after `--describe` showed the file's structure and coding counts, and before any per-cat
value or test was computed.

- **Numbers stored as text.** The file stores the 166 non-responses as the number 1.0 and the 72
  orientation latencies as text, such as "0.28". The frozen rule sends "text" to 1.0 s. That was
  meant for non-numeric codes; read literally, it would have erased every orientation. Text that
  reads as a number is now read as a number. Result: 72 orientations inside 1 s (30%) and 166
  non-responses already at the window end. 72 is inside the planned 40–120 range and close to the
  paper's 36% (within 5 s) times 85% (within 1 s), about 31%. No other rule touched any row.
- **Stop rules passed.** 17 cats, 8 coded female, 238 rows, 7 Low and 7 High rows per cat, 4
  experienced females.
- **Caller route.** `raw data_GEE` has no caller column; its labels are animal ID, sex,
  experience, arousal, trial and latency [s]. `raw data_Acoustic analysis` has `Sender (Kitten ID)`,
  `Arousal` (high, low) and `female latency [s]`: 7 senders with one High and one Low call each.
  So route 2 applies for females. There is no male latency column, so **the male caller check is
  blocked**. Added check: each female heard each stimulus once, so the sheet's mean over the 7
  High (and the 7 Low) stimuli must equal the GEE sheet's female mean over High (and Low) trials.
  The record reports both.
- **Seen by accident.** While printing the acoustic sheet's labels, its first two data rows were
  shown: two High-call female latencies (0.805 and 0.775 s) and acoustic values. No rule was
  changed after that.

## Results

Not run yet.

## Reproduction

Filled in after the run.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01; parent
  [PR #10](https://github.com/lazarevtill/pets2human/pull/10); plan commit and PR added after
  publication.
- Track owner / data steward / analyst / checker: @lazarevtill is the accountable owner. Claude
  Code (Opus 5.5) fills the owner's agent, data steward, analyst and first-check roles in one
  session; the first check is a self-check. An independent checker agent reviews the PR afterwards.
- Output from each role and unresolved responsibility: this plan; results pending.
- Independent replay or self-check: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
