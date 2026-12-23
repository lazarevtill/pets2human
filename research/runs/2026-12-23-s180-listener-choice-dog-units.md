# Run: do listeners pick a dog's growl at a woman as the "larger dog" when dogs, not answers, are the unit?

- Status: **inconclusive**, as forecast. Plan frozen in `76273ae`, harness committed in `d810ce0`,
  Amendment 1 (mapping check, no share read) in `dc79d15`, then scored once. Dog-level share 0.527
  (0.463 to 0.589), exact p = 0.40. The positive control passed. Self-checked by a second route
  and [independently checked](https://github.com/lazarevtill/pets2human/pull/99#issuecomment-7986405205): every number replayed. A flaky
  test fixture, a next-test procedure and one sentence were fixed after that check
  ([changes](#changes-after-independent-check-2026-12-23)). Reanalysis of one study, not a new sample.
- Species and scope: dog growls, judged by human listeners. One published online listening study
  (S180), reanalyzed. No sound is played, fetched or published. This checks how a published claim
  was counted. It says nothing about what a dog means or intends.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence. An
  independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-s180-listener-choice-dog-units`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1, standard library zip and XML readers;
  the self-check also uses pandas 3.1.2; 2026-12-23. Commands under [Reproduction](#reproduction).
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

Planned command (frozen with the plan):

```
python -I experiments/s180_listener_choice.py \
  /path/to/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-listener-choice-dog-units.json
```

Budget: seconds of CPU. Stop condition: one scoring run. A bug fix after scoring is reported with
both results.

Commands as run, from the repository root, with `$S180` the folder holding ESM 1 (download link
under [Source](#source)):

```
python -I experiments/s180_listener_choice.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-listener-choice-dog-units.json
python -I experiments/s180_listener_choice_check.py $S180/265_2024_3452_MOESM1_ESM.xlsx \
  --out research/runs/2026-12-23-s180-listener-choice-dog-units-check.json
python -m unittest tests.test_s180_listener_choice
```

Each script takes about 4 seconds and 1 GB of memory. A second run of each gave byte-identical JSON:

| Output | SHA-256 |
| --- | --- |
| [`2026-12-23-s180-listener-choice-dog-units.json`](2026-12-23-s180-listener-choice-dog-units.json) (planned analysis) | `039d029c081f57b3ec2fbb2d425408b3b310462f3488b4909650afc4c5d25c21` |
| [`2026-12-23-s180-listener-choice-dog-units-check.json`](2026-12-23-s180-listener-choice-dog-units-check.json) (self-check and exploratory) | `f8255cd9febd4bd6dce8c679a5c91520fb8fadfa38ca22e75129bae869309649` |

Both files hold aggregates only: counts, shares, intervals and the sorted per-dog shares without
any dog key.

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

## Results (2026-12-23)

Scored once with `dc79d15`. All mapping checks passed with zero disagreements. The eligible set
matched the plan: 2,787 answers, 23 dogs (12 woman-first, 11 man-first), 274 listeners, 81 to 142
answers per dog.

| Measure | Value | 95% interval |
| --- | --- | --- |
| **P, dog level, strata weighted equally (primary)** | **0.527** | **0.463 to 0.589** (dogs and listeners) |
| Exact sign-flip p over 2^23 patterns | 0.40 | |
| Same P, dogs resampled only | | 0.468 to 0.584 |
| Same P, listeners resampled only | | 0.510 to 0.544 |
| Answer level, 1,475 of 2,787 (check 3) | 0.529 | 0.511 to 0.548, binomial p = 0.002 |
| Woman-first dogs (12) | 0.572 | |
| Man-first dogs (11) | 0.483 | |
| Leave-one-dog-out (check 4) | 0.513 to 0.542 | |
| Per-dog shares | 0.21 to 0.89; 17 dogs above 0.5, 6 below | |

**Verdict: inconclusive**, as forecast. Not supported: p = 0.40 and the lower end, 0.463, is below
0.5. Not contradicted: the interval is 0.126 wide, much wider than the 0.466 to 0.534 band, and its
upper end allows an effect larger than the published one.

What this shows. The released answers reproduce the published direction and size when answers or
listeners are the unit (0.529, against 0.534 published). That interval excludes 0.5, as does the
listener-only one. The per-dog shares have a standard
deviation of 0.155, against 0.044 estimated under independent binomial answer noise. Once dogs are resampled, the
interval is 3.6 times as wide and includes 0.5. Leaving out any one dog moves P only between 0.513
and 0.542, so no single dog carries the mean; the spread among dogs does. The paper's p < 0.001
summarizes evidence for an average preference conditional on the recorded growls. It does not show that the
preference holds for dogs' growls in general.

### Planned controls and checks

1. **Positive control, dog size: passed.** Choosing the side designated larger in 3,400 two-dog answers (56
   dogs, 269 listeners): 0.597 (0.531 to 0.665) with the multiway dog and listener bootstrap; 0.581
   to 0.614 at the answer level. Published: about 0.599.
   The frozen rule used every filled `correct` value. The plan assumed unequal weights,
   but 89 of these answers paired dogs with equal recorded weights. On the other 3,311
   answers the designated side always matched the heavier dog. The recorded control thus
   measures agreement with the study key across all 3,400 answers.
   No draw lost all pairs. So the dog-level
   estimator can detect an effect of about 0.1 across 56 dogs. That does not show it has power for
   a 0.034 effect across 23 dogs (see [Limits](#limits)).
2. **Larger-stranger growl (33 dogs each facing two strangers of the same sex, 4,015 answers):** P = 0.516 (0.465 to 0.571); exact
   sign-flip p = 0.53 (computed by the shared code, not planned for this control). Answer level
   0.514 (0.499 to 0.530), binomial p = 0.072. Inconclusive. Direction: the released sheet leans
   *toward* the larger stranger's growl, as the paper's text says. ESM 2 Table S10 labels OR 0.948
   as "choosing the growl evoked by the larger stranger", which would be 0.487. Its inverse, 1/0.948,
   gives 0.513, close to the 0.514 here. So the table's label or coding is likely inverted. This
   reading rests on `s_size` 1 being the larger stranger (design facts above).
3. **Answer level: reproduces.** 0.529 here, 0.534 published. The released sheet lacks 254 of the
   3,041 published answers and 25 of 299 listeners. The share missing is the same in every subset:

   | Subset | Released answers | Paper answers | Released listeners | Paper listeners |
   | --- | --- | --- | --- | --- |
   | All | 10,202 | 11,166 | 284 | 311 |
   | Two dogs (control) | 3,400 | 3,724 | 269 | 296 |
   | Same dog (test) | 6,802 | 7,442 | 283 | 310 |
   | Same-sex strangers | 4,015 | 4,401 | 278 | 305 |
   | Man and woman | 2,787 | 3,041 | 274 | 299 |

   That fits about 27 listeners' answers missing from the released sheet. Their effect on P is unknown.
4. **Leave-one-dog-out:** 0.513 to 0.542. No single dog carries the mean.
5. **Side and playback order:** the woman growl was played first in 50.8% of answers and was on the
   left in 48.4%. Listeners chose the second-played growl in 55.9% (published overall OR 1.163, about
   0.538) and the right side in 48.2%. Playback order matters: the woman growl was chosen 0.477
   (0.409 to 0.546; 1,415 answers) when played first, 0.580 (0.503 to 0.657; 1,372 answers) when
   played second. It is balanced, so it does not make the pooled effect, but it adds noise.
6. **Listener set:** with only the 259 listeners in `subject final` (2,674 answers): 0.530 (0.464 to
   0.595). Same conclusion.

### Self-check (second route, same data)

[`s180_listener_choice_check.py`](../../experiments/s180_listener_choice_check.py) uses its own
streaming sheet reader, takes the outcome from the authors' `g_ch` instead of the side mapping, groups
with pandas, enumerates all 2^23 sign patterns directly, and runs separate bootstrap code with
seed 20261224. It gives P = 0.5273, strata 0.5716 and 0.4830, answer share 0.5292, sign-flip p =
0.4044 and agreement with the size key 0.5974, all identical. Its interval, 0.465 to 0.591, differs from the
planned one by under 0.003, as expected from another seed. This is a replay on the same data by the
same agent, not an independent check and not a replication.

### Exploratory (decided after scoring)

- **Recording order across dogs.** Woman-first minus man-first dog means: 0.089, exact p = 0.18
  over all 1,352,078 splits of the 23 dogs. This fits the paper's preference for the first-recorded
  growl (Table S6), but the dogs cannot show it apart from dog differences. The equal stratum
  weights in P cancel an additive recording-order effect shared across dogs.
- **Direction count (post hoc).** I looked at this after seeing 17 of 23 per-dog shares above 0.5.
  Above half: 10 of 12 woman-first dogs and 7 of 11 man-first dogs. Two-sided sign test p = 0.035.
  Median dog share 0.552 (woman-first 0.573, man-first 0.528). Most dogs lean slightly toward the
  woman-directed growl. Five dogs lean strongly the other way (0.21 to 0.36). The planned mean-based
  test counts how far those five dogs lean; the sign count ignores it. This was chosen after seeing
  the data and does not change the verdict. It is a hypothesis for new dogs, not a result.
- **Dogs needed.** At the observed P = 0.527 and per-dog SD 0.155, a lower bound above 0.5 needs
  about 124 man-and-woman dogs for a 50% chance and 253 for 80% (normal approximation, listener term
  ignored). The paper's design had 23.

## Conclusion

In the released S180 answers, listeners chose a dog's growl at a woman as from the "larger dog" in
0.529 of answers, close to the published 0.534. With the 23 dogs as units the share is 0.527, and the
95% interval (0.463 to 0.589) includes 0.5. The woman-growl preference is not shown to hold beyond
these 23 dogs, and it is not ruled out either. The published claim of "functionally deceptive"
growls toward women draws on many answers per dog with listeners judging multiple dogs. Nothing here is about a
dog's intent, real size or meaning; the outcome is a human size judgement.

**Evidence strength:** moderate for the counting point. Dog-level uncertainty is 3.6 times the
listener-level one, the positive control passed, and the numbers replay exactly by a second route.
Weak about the effect itself: inconclusive.

## Limits

- One study and one released subset: 2,787 of 3,041 published answers. The missing listeners are
  not identified.
- 23 dogs. At the observed spread and effect, a retrospective approximation suggests over 100
  such dogs for a 50% chance of a lower bound above half. The observed interval is too wide
  for the equivalence band.
- Only 8 women and 8 men served as strangers in 2016. Stranger identity was not used as a unit. A
  stranger-level effect could pass for a sex effect. The interval may understate uncertainty
  when generalizing to new strangers.
- Owner gender moderated growl acoustics in the 2016 study. It is not used here. The `data` sheet
  has a column named `ownergender`; its values were not analyzed, and its meaning is not documented.
- Exact enumeration gives a calibrated sign-flip test only if the null distribution is invariant
  to independent sign reversals by dog. Recording-order effects or shared listeners could violate
  that assumption. The two-way bootstrap also leaves the result inconclusive.
- The outcome is the final click (`chosen_side`). Listeners could change their answer;
  `first_chosen_side` was not used.
- The direction-count result is post hoc.

## One next discriminating test

Across the 23 man-and-woman dogs, does each dog's woman-growl share follow its woman − man
difference in growl length (sheet `acoust`, `cl`)? The paper reports that length difference drove
choices toward the woman's growl. If the dog spread follows the length difference, listeners track
a length cue that varies by dog, not stranger sex as such. If it does not, the spread needs another
explanation. Freeze a Spearman rank correlation, and pitch and dF as secondary cues, before reading
`acoust` against these shares. Test it with a Monte Carlo permutation: shuffle the shares across dogs
within the two recording-order strata, 100,000 draws with a fixed seed, p = (1 + hits) / (1 + draws).
Permuting labels within the two groups gives 12! × 11! orderings, too many to enumerate. No model is needed.

## Changes after independent check (2026-12-23)

An independent checker agent replayed `0ed18db` ([check](https://github.com/lazarevtill/pets2human/pull/99#issuecomment-7986405205)). It
got byte-identical JSON from both scripts and matched every number with its own reader and code. Its
decision was "fix needed" for the points below; the first two were also raised in an earlier
[review comment](https://github.com/lazarevtill/pets2human/pull/99#issuecomment-7986235604). The frozen plan, the scoring code, the
results and the verdict did not change.

1. **Flaky synthetic test (major).** `sheets()` in
   [`tests/test_s180_listener_choice.py`](../../tests/test_s180_listener_choice.py) gave each sound
   its `acoust` weight in the iteration order of a set. That order depends on `PYTHONHASHSEED`. But
   `mixed()` set the heavier side of the two-dog rows from fixed weights (`s0-1` 10, `s1-1` 20). In the
   check, for 9 of 20 seeds the fixture contradicted itself, and two end-to-end tests stopped at
   `blt_vs_acoust_weight`. So the earlier claim that the full suite passes was not reliable. One
   earlier full-suite run had shown 2 errors that I did not trace and called probably flaky under
   load; this bug most likely caused them. Fix: one explicit weight map (`WEIGHTS`) used by both
   helpers. A new test reverses the map and expects the run to stop, so the mapping check stays
   strict. After the fix, the test module passed under `PYTHONHASHSEED` 0 to 19 (20 of 20); the old
   fixture still fails under seed 2. The full suite passed under seeds 0 and 2: 499 tests, 1 skipped.
2. **Next test procedure.** The next test asked for an "exact permutation over dogs". Unrestricted
   permutations would involve 23! orderings. Restricting by recording order leaves 12! × 11!. It now names a fixed-seed Monte Carlo permutation with 100,000 draws.
3. **Wording.** Planned control 1 said "So dogs as units can still show an effect of this size. The
   method is not simply too weak." That overstated it. The control shows the estimator can detect
   about 0.1 across 56 dogs, not that it has power for 0.034 across 23 dogs. The sentence now says
   so.
4. **Records.** The status line, the handoffs below, LOG.md and DISCOVERY_REVIEWS.md now cite the
   independent check instead of "pending". The SOURCES.md row is unchanged: no new data was read.

Rerun after the fix: both scripts gave the same SHA-256 as under [Reproduction](#reproduction).
The checker's own exploratory checks, for the record: averaging each dog's share over the two
playback orders leaves P at 0.529 and the per-dog SD at 0.155, so playback order does not explain
the dog spread; on same-sex rows, `s_size` code 1 is the heavier stranger on 93% of rows and the
taller on 97%, which supports the reading of Table S10 above.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-99 (opened as NEW; GitHub
  assigned [PR #99](https://github.com/lazarevtill/pets2human/pull/99)). Plan commit `76273ae`,
  harness `d810ce0`, Amendment 1 `dc79d15`. Method parent T-66
  ([PR #66](https://github.com/lazarevtill/pets2human/pull/66)). Same growls as
  [PR #97](https://github.com/lazarevtill/pets2human/pull/97) (production, sheet `acoust`) and
  [PR #52](https://github.com/lazarevtill/pets2human/pull/52); different question.
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill in the
  first three roles and as first self-checker. The roles overlap: one agent did all four in sequence.
  A separate checker agent replayed the PR ([check](https://github.com/lazarevtill/pets2human/pull/99#issuecomment-7986405205)).
- Output from each role and unresolved responsibility: steward, source terms, design facts, code
  meanings and the gap audit above; analyst, the planned run and its JSON; self-checker, the second
  route and its JSON. Open: the 25 missing listeners (only the authors can supply them).
- Independent replay or self-check; separate fresh-data replication if any: self-check by a second
  route on the same data, identical numbers. Independent replay by a separate checker agent at
  `0ed18db`: byte-identical JSON and matching numbers by its own code; fixes in
  [Changes after independent check](#changes-after-independent-check-2026-12-23). No fresh-data replication.
- Independence: no PR or branch analyses S180 listener choices (checked 2026-12-23 with
  `gh pr list --state all --limit 300` and `git ls-remote --heads origin`, before the plan commit).
- Links: [LOG.md](../../LOG.md) T-99 rows, [SOURCES.md](../../SOURCES.md#use-log) use-log row for
  PR #99, [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) row for PR #99: no discovery changed.
