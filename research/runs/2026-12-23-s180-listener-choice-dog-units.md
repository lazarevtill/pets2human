# Run: do listeners pick a dog's growl at a woman as the "larger dog" when dogs, not answers, are the unit?

- Status: **proposed**. Plan frozen in this commit, before any choice was counted.
- Species and scope: dog growls, judged by human listeners. One published online listening study
  (S180), reanalyzed. No sound is played, fetched or published. This checks how a published claim
  was counted. It says nothing about what a dog means or intends.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An
  independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-s180-listener-choice-dog-units`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1, standard library zip and XML readers;
  2026-12-23. The command is fixed under [Reproduction](#reproduction).
- Dataset source, pinned version and permitted use: see [Source](#source). CC BY 4.0. Already
  S180 in [SOURCES.md](../../SOURCES.md#source-ledger), whose row names "listener choices". No new
  source ID is needed. The IDs reserved for this test (S363 to S365) are not used.
- Creator, collection and annotation credits: Péter Pongrácz, Petra Dobos, Borbála Zsilák, Tamás
  Faragó and Bence Ferdinandy, ['Beware, I am large and dangerous'](https://doi.org/10.1007/s00265-024-03452-9),
  Behavioral Ecology and Sociobiology 78:37, 2024. Growls recorded by Bálint, Faragó, Miklósi and
  Pongrácz for their [2016 study](https://doi.org/10.1007/s10071-016-1019-9). Listener answers
  collected by the 2024 authors. Changes: answers reduced to aggregate shares.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `data` of ESM 1 (trial rows). Sheets `subjects` and `subject final` only to link listener
  numbers for one robustness check. Sheet `acoust` only for the dog weight `w` per sound, used in the
  side-mapping audit. ESM 2 for the published model tables. Non-commercial research. Only original
  code and aggregate numbers go into Git. Never published: dog names (the `pairs` header and
  `name1`/`name2`), listener numbers, ObjectIds and demographics, sound file names, per-listener rows.
  The authors state that participation was anonymous and consented.
- Documented basis: the article's Rights statement (CC BY 4.0: use, adaptation and sharing with
  credit, a licence link and a note of changes). The Data availability statement says all data are
  in the supplement. Gap: none for this use.
- Labels and meaning: *stranger sex* is the sex of the person who threatened the dog in the 2016
  recording test. It is a situation label about the recipient of the growl. *Choice* is a listener's
  forced answer to "which dog is larger?" for two growls. A choice is a human judgement, not dog
  size, dog intent or deception. Neither label is a meaning.

## Question

Pongrácz and coauthors (2024) played 23 dogs' growl pairs, one growl recorded when a man
threatened the dog and one when a woman did, and asked listeners which growl came from the larger
dog. They report that listeners chose the woman-directed growl more often: OR 1.148 (1.069 to
1.232), z = 3.787, p < 0.001; 3,041 answers, 299 listeners (Table S12). That is a share of about
0.534. The model has a listener random intercept only. Each dog's growls were heard by about 120
listeners, so the answers are not independent across dogs. The paper reads the result as
"functionally deceptive" growls.

**When dogs are the units, and listeners a second crossed unit, do listeners still choose the
woman-directed growl more than half the time?**

## Source

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) `265_2024_3452_MOESM1_ESM.xlsx` | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |
| [ESM 2](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM2_ESM.docx) `265_2024_3452_MOESM2_ESM.docx` | 34,631 | `b5014ebf1b18535eec6325084f8cc2a229068788c2e54d1f5a9ca42210e73fc4` |

Both files are in the shared local cache, read-only, and stay outside Git. Both digests were
recomputed on 2026-12-23 and match. The harness checks the ESM 1 digest before reading.

## Data already inspected before this plan

By the cycle 7 scout, with header and design-only scripts: sheet names and header rows of all
sheets; in `data`, 10,202 rows and 284 listener numbers; 6,802 `t` rows (same dog, 56 dogs, 206
growl pairs, one growl from each recording test) and 3,400 `b` rows (two dogs); `demo` is 0
everywhere; within `t`, 4,015 rows same stranger sex with different size code, 1,956 different sex
with the same size code, 831 different in both; code counts of `group`, `s_gender`, `s_size`,
`trial`, `blt` and `order`. The full text of ESM 2. PRs #55 and #97 read `data` column names and
matched `group` and `s_gender` to `acoust`.

By this owner, before writing the plan, with design-only scripts in a private scratch folder:

- Code counts of `start_side`, `demo`, `test`, `blt`, `order`, `group1/2`, `trial1/2`,
  `s_gender1/2`, `s_size1/2` and `count_listen`. The *set* of codes, without counts, of
  `chosen_side` and `first_chosen_side` (left, right), `correct` and `fail` (0, 1, empty), `t_ch`,
  `s_ch` and `g_ch` (1, 2, empty), `p_pref` and `f_pref` (hi, lo) and `count_choices`. Types and
  string lengths of `ID`, `sound1`, `name1` and `g_id1`, not their values.
- `name1` equals `name2` on all `t` rows. The eligible rows (below) hold 23 dogs and 274 listener
  numbers; a listener has 1 to 18 of them.
- Per dog, which test number held the woman: 12 dogs met the woman in test 1, 11 the man.
- Stranger body weight and height means (`s_w1`, `s_h1`) by `s_gender` and `s_size` code.
- The `acoust` dog weight `w` of each sound, crossed with `blt` and `start_side` in `b` rows.
- Linkage counts: all 284 `data` listener numbers appear in `subjects` (`#`); 269 appear in
  `subject final`, 259 of the 274 eligible ones. `Sheet5`: 7,837 rows, `demo` 0 or 1, 215 distinct
  `ObjectId` values (the number of growls, so not a listener key). Not used.
- The paper's methods and results text and ESM 2 in full. So the published ORs below are known.

No choice column was crossed with any design column. No share or count of choices was computed.
The `data` header also has a column named `ownergender`; its values were not read and it is not
used here.

**Design facts from that inspection.**

- `s_gender` 1 is a man and 2 a woman: every row of the two-men group (`m`) has 1, every row of the
  two-women group (`f`) has 2.
- `s_size` 1 is the larger stranger: within each sex, code 1 has the higher mean body weight and
  height (men 92.7 kg, 186.4 cm against 64.2 kg, 166.0 cm; women 66.4 kg, 174.1 cm against 52.6 kg,
  161.6 cm).
- `sound1` is the growl played first, on `start_side`. In all 3,311 `b` rows whose two dogs differ
  in `acoust` weight, `blt` (the larger dog's side) equals `start_side` exactly when `sound1`'s dog
  is the heavier one. The rule "sound1 is the left growl" fits only 1,681 of 3,311. 89 `b` rows
  have two dogs of equal weight.
- `order` is not the playback side or start; its meaning is unknown. It is not used.

## Eligibility

Primary set: `data` rows with `test` = `t` and `s_gender1` ≠ `s_gender2`. Expected: 2,787 answers,
23 dogs, 274 listeners. Dog key: `name1`, used in memory only and replaced by an index. Each dog
belongs to one recording-order stratum: woman-first (woman in test 1; expected 12 dogs) or
man-first (expected 11 dogs). The harness stops if the digest fails, if `name1` ≠ `name2` on any
`t` row, if a dog falls in both strata, or if the dog, stratum or row counts differ from those
above.

**Gap to the paper.** The paper reports 3,041 answers from 299 listeners for this comparison, and
11,166 answers from 311 listeners overall. The released `data` sheet has 2,787 and 10,202. The
harness reports the gap for each published subset by counts only (all answers, control, test,
same-sex, mixed). Nothing is imputed. The released sheet is the frozen listener set.

**Outcome.** For each answer, the chosen growl is `sound1` if `chosen_side` = `start_side`, else
`sound2` (design fact above). The answer is a woman-growl choice if the chosen growl's `s_gender`
is 2. Before scoring, the harness requires that this derived code equals `g_ch` on every eligible
row, that the derived test number equals `t_ch` and the derived size code equals `s_ch` on every `t`
row, and that `correct` equals (`chosen_side` = `blt`) on every `b` row with a `correct` value.
If any check fails, the harness stops without printing a share. An amendment would then be
committed before any share is read.

## Rival explanations

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Listeners judge woman-directed growls as from a larger dog, across dogs | dog-level share above 0.5, interval excludes 0.5 | Primary |
| A few dogs carry the pooled effect (pseudoreplication) | pooled share near 0.534, dog-level interval includes 0.5; leave-one-dog-out swings | Primary, check 4 |
| Recording order: the first-recorded growl is preferred (Table S6, OR 0.939 for the second) and 12 of 23 dogs met the woman first | woman-first and man-first dogs differ | Strata weighted equally |
| Playback order: the second-played growl is preferred (Table S15, OR 1.163) | woman growl played second more often than first | Check 5 |
| The released sheet is not the analysed sample | pooled share far from 0.534 | Check 3 |
| The dogs-as-units method is too weak to show anything | the known dog-size effect also loses its interval | Check 1 (positive control) |

## Metrics

Write p_d for dog d's share of its eligible answers that chose the woman-directed growl.

**Primary metric P**, dog-level share: P = ½ × mean of p_d over woman-first dogs + ½ × mean of p_d
over man-first dogs. Equal stratum weights cancel an additive recording-order preference.

**Baselines.** Chance 0.5. The published answer-level effect, 1.148 / 2.148 = 0.534.

**Test.** Exact sign-flip test over dogs. Statistic T = P − 0.5 = Σ c_d (p_d − 0.5), with c_d =
½ / (dogs in d's stratum). All 2^23 sign patterns are enumerated. Two-sided p = share of patterns
with |S| ≥ |T|. This test assumes each dog's p_d − 0.5 is symmetric around 0. A recording-order
effect makes it conservative.

**Interval.** Two-way bootstrap, 10,000 draws, numpy `default_rng(20261223)`, one new generator
per analysis. In each draw, listeners are resampled with replacement from all eligible listeners,
then dogs with replacement within each stratum. p_d* uses the listener weights; P* uses the dog
weights. A dog with no answer left in a draw is dropped from its stratum mean for that draw. The
95% interval is the 2.5th to 97.5th percentile of P*. Answer-level and dog-only and listener-only
intervals are also reported, to show which unit widens it.

## Decision rule and falsifier

- **Supported**: p < 0.05 and the interval's lower end > 0.5. If the upper end is below 0.534,
  add "smaller than the published effect".
- **Contradicted**: the whole interval lies inside 0.466 to 0.534 (0.5 ± 0.034, the published
  effect size), so no effect as large as published. Also contradicted, in the reverse direction, if
  p < 0.05 and the upper end < 0.5.
- **Inconclusive**: anything else.

Falsifier of the published claim at the dog level: the contradicted outcome. Reachable outcomes:
with only binomial noise (about 120 answers per dog), the interval half-width is near 0.02, so all
three outcomes can occur. If dogs differ with a standard deviation of 0.08 in true share, the
half-width is near 0.04 and "contradicted" is out of reach.

**Forecast (owner, before scoring):** inconclusive, an interval that includes 0.5 and is wider
than 0.068 (about 50%); supported (about 35%); contradicted (about 15%).

## Split

No model is fitted, tuned or trained. Nothing is learned from the data, so there is no train or
test split. All 23 eligible dogs are the reserved groups. They are scored once, with this plan.
Units for inference are dogs (grouped by stratum) and listeners (crossed).

## Planned controls and checks

1. **Positive control, dog size.** `b` rows with a `correct` value (two dogs of different weight):
   share choosing the heavier dog (published OR 1.496, about 0.599). Interval: multiway bootstrap,
   10,000 draws, same seed; each draw gives each of the 56 dogs a multinomial weight, a trial gets
   the product of its two dogs' weights times its listener's weight. Passes if the lower end > 0.5.
   If it fails, a null primary result says little about the published effect.
2. **Secondary, stranger size.** `t` rows with the same stranger sex and different size codes:
   P for choosing the growl at the larger stranger (`s_size` 1), the same estimator with strata
   larger-first and smaller-first. Reported against 0.5 and the published OR 0.948 (about 0.487,
   p = 0.078). The paper's text calls this a trend toward the larger stranger's growl; the OR points
   the other way. The direct count settles the direction in the released sheet. Report only.
3. **Answer-level share.** Pooled woman-growl share over all eligible answers, with a binomial
   interval that treats answers as independent. Shows whether the released sheet reproduces about
   0.534.
4. **Leave-one-dog-out.** P with each dog dropped in turn (stratum means recomputed): range.
5. **Side and playback-order balance.** Share of eligible answers where the woman growl was played
   first, and where it was on the left; share of eligible answers that chose the second-played growl,
   and the right side. P computed separately for woman-played-first and woman-played-second
   answers.
6. **Listener set.** P and its interval restricted to the 259 eligible listeners found in
   `subject final`.

Anything else is labelled exploratory.

## Reproduction

```
python -I experiments/s180_listener_choice.py \
  /path/to/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-listener-choice-dog-units.json
```

Budget: seconds of CPU. Stop condition: one scoring run. A bug fix after scoring is reported with
both results.

## Amendment 1 (2026-12-23, before any share was read)

The harness from `d810ce0` stopped at the mapping checks, as the plan requires, and printed no
share. It reported 4,015 `g_ch` and 2,787 `s_ch` mismatches. Those equal the same-sex and the
mixed row counts. A diagnostic that printed only agreement counts, never a share of choices, showed:

| Column | Mixed rows (2,787) | Same-sex rows (4,015) |
| --- | --- | --- |
| `g_ch` | 2,787 agree | 4,015 empty |
| `s_ch` | 2,787 empty | 4,015 agree |
| `t_ch` | 2,787 agree | 4,015 agree |

So the authors filled `g_ch` only where the strangers differ in sex and `s_ch` only where they share
it. No filled cell disagrees with the derived choice. The plan's wording ("equals `s_ch` on every
`t` row") did not allow for empty cells. Change: each authors' code is compared only where it is
filled. The harness stops if any filled cell disagrees, if `g_ch` is empty on any mixed row, or if
`s_ch` is empty on any same-sex row. `t_ch` and `correct` stay as planned (`correct` is filled on all
3,400 `b` rows and agreed on all of them). Nothing else changes. This amendment and the code change
are committed before the scoring run.

## Results

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: NEW track until GitHub assigns
  the PR number. Method parent T-66 ([PR #66](https://github.com/lazarevtill/pets2human/pull/66)).
  Same growls as [PR #97](https://github.com/lazarevtill/pets2human/pull/97) (production, sheet
  `acoust`) and [PR #52](https://github.com/lazarevtill/pets2human/pull/52); different question.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill in the
  first three roles and as first self-checker. An independent checker agent replays afterwards.
- Independence: no PR or branch analyses S180 listener choices (checked 2026-12-23 with
  `gh pr list --state all --limit 300` and `git ls-remote --heads origin`).
