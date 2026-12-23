# Run: within the same dog, does the change in the authors' avoidance score go with a change in growl formant spacing?

- Status: **contradicted within scope, narrowly**: under the frozen rule, no within-dog link of
  |rho| ≥ 0.4 between the change in `avoid` and the change in growl dF. The forecast said
  "inconclusive". Plan frozen in `3166302`; harness committed in `3b098a5` before scoring; the 56
  dogs scored once on 2026-12-23.
- Species and scope: dogs. One published workbook (S180). All 56 dogs, each with two
  Threatening Stranger Test encounters. Reanalysis of the authors' measurements and codes; no audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first self-check. A separate
  checker agent replayed the PR at `a359772` and passed it ([check](https://github.com/lazarevtill/pets2human/pull/102#issuecomment-7989364325)); see
  [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Repository commit, runtime version, date, command: branch `loop-s180-growl-avoidance-within-dog`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1 (pandas 3.1.2 for the self-check);
  2026-12-23. `python -I experiments/s180_growl_avoidance.py WORKBOOK > RESULT.json` (see
  [Reproduce](#reproduce)).
- Dataset source, pinned version and permitted use: S180 ESM 1, SHA-256 pinned below. CC BY 4.0.
  Local analysis; only aggregate numbers and original code are published.
- Creator, collection and annotation credits, source and terms links, changes and applicable
  notices: see [Source](#source).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  see [Inputs](#inputs). Non-commercial research. No row, dog name, dog code, file name or
  per-dog value is published. No model is trained or tuned.
- Documented basis for each step and any unresolved gap: the article's CC BY 4.0 statement and
  its data statement. The meaning and sign of the four behaviour columns are not documented in
  the release (see [Labels](#labels-and-meaning)). No new animal data.
- Labels and meaning: see [Labels and meaning](#labels-and-meaning).
- Hypothesis / competing explanation: see [Question](#question) and [Rivals](#rivals).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule) and
  [Forecast](#forecast).
- Split rule, unique group counts, duplicate and overlap audit: no train/test split, because
  nothing is fitted. Dogs are the unit, the permuted unit and the resampled unit. All 56 dogs are
  reserved and scored once. Groups: two men 15, two women 18, one of each 23.
- Baseline, comparison and primary metric: baseline is no link (rho = 0). Primary metric:
  Spearman rho between the dogs' change in `avoid` and their change in mean growl dF, encounter 2
  minus encounter 1.
- Seed, validation procedure, resource budget and stop condition: seed 20261224. 100,000
  permutations, 10,000 bootstrap draws. Seconds of CPU. Stops on any check in [Eligibility](#eligibility).
- Results: Spearman rho **−0.155 (95% interval −0.379 to +0.083)**, permutation p = 0.27, 56
  dogs. The interval lies inside (−0.4, 0.4), so the frozen verdict is "no link of |rho| ≥ 0.4".
  The margin is thin: the lower end is 0.021 from the bound, and an exploratory Fisher-z interval
  reaches −0.408. No secondary survives Holm. See [Results](#results-2026-12-23).
- Control outcome and plausible remaining confounds: for the 47 dogs with two growls per encounter,
  the mean squared difference in encounter-average dF was 8.97 times the estimated
  within-encounter variance (3.8 to 29.9). On average, encounter 2 had a higher `avoid` score (+0.27)
  and lower dF (−62 Hz). Exploratory: both subgroup means were negative, with both
  intervals spanning zero. Order, stranger and behaviour stay confounded. See [Control results](#control-results).
- Reproduction artifacts (public, payload-free): [result JSON](2026-12-23-s180-growl-avoidance-within-dog.json),
  [exploratory JSON](2026-12-23-s180-growl-avoidance-within-dog-explore.json),
  [harness](../../experiments/s180_growl_avoidance.py), [self-check](../../experiments/s180_growl_avoidance_check.py),
  [tests](../../tests/test_s180_growl_avoidance.py).
- Conclusion, no stronger than the evidence: in these 56 dogs, the between-encounter change in the
  authors' `avoid` component does not track the change in growl dF at |rho| ≥ 0.4. A weaker link,
  in either direction, is not excluded. The point estimate (−0.155) has the sign the fear-to-size
  reading predicts if a higher score means more avoidance, which the release does not say.
- One next discriminating test: the same frozen estimator within female-owner and mixed-gender
  households of the 2016 study. See [Next test](#next-test).

## Question

S180 releases four per-encounter dog behaviour scores from the Threatening Stranger Test of
Bálint and coauthors (2016), next to the growls: `avoid`, `stand_wag`, `stress` and `ocont`. No
repository PR has read them.

Within each of the 56 dogs, does the change in the dog's `avoid` score between its two encounters
go with a change in the mean formant dispersion (dF) of its growls? Dogs are the units. The
statistic is a two-sided Spearman rho of the paired differences.

This links a growl's acoustics to the growler's own coded behaviour in the same encounter. It is
not a situation label, a listener response or inferred intent. It claims no meaning.

**Prior reading checked.** [Bálint, Faragó, Miklósi and Pongrácz (2016)](https://doi.org/10.1007/s10071-016-1019-9),
abstract: dogs "reacted with growls of lower values of the Pitch-Formant component (including
deeper fundamental frequency and lower formant dispersion) to threatening men", in dogs with a
female owner or from mixed-gender households. They read this as "dynamic alteration of acoustic
parameters related to their individual indexical features (body size), depending on the level of
threat". [Pongrácz and coauthors (2024)](https://doi.org/10.1007/s00265-024-03452-9) build on it a
claim of "functionally deceptive vocalizations". The implied mechanism: under more threat or fear,
dogs lower f0 and dF and so sound larger. Both papers use the stranger as the threat proxy. This
test uses the authors' own behaviour codes instead.

**Why it matters.** A translator needs a step between "this growl" and "the dog's observable
state", without inferring intent. This is the repository's first test of whether a vocal event's
acoustics track the vocalizer's own concurrently coded behaviour within an individual. A clear
link would qualify the stranger-sex readings of [#97](https://github.com/lazarevtill/pets2human/pull/97)
and [#99](https://github.com/lazarevtill/pets2human/pull/99). A bounded null (|rho| under 0.4)
would say these behaviour components do not carry the claimed fear-to-size change at the dog level.

## Source

Péter Pongrácz, Petra Dobos, Borbála Zsilák, Tamás Faragó and Bence Ferdinandy, ['Beware, I am large
and dangerous' – human listeners can be deceived by dynamic manipulation of the indexical content of
agonistic dog growls](https://doi.org/10.1007/s00265-024-03452-9), Behavioral Ecology and
Sociobiology 78:37, 2024. Growls and behaviour recorded by Bálint, Faragó, Miklósi and Pongrácz for
their [2016 study](https://doi.org/10.1007/s10071-016-1019-9). Source ID **S180** (already in the
ledger). No new source ID is used; the reserved IDs S380 to S382 stay unused.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1, data workbook](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |

ESM 2 (`b5014ebf…73fc4`, 34,631 bytes) was read for table captions only. It is not a data input.

**Terms.** The article is open access under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Its data statement puts all data in the supplement. CC BY 4.0 allows analysis and adaptation with
credit, a license link and a note of changes. The four behaviour columns are part of the same
supplement. **Changes:** behaviour scores and growl measures taken per dog and encounter,
differenced within dog, reduced to rank correlations and other aggregates. The workbook stays
outside Git. Dog names, dog codes, sound file names and listener records are never published.

## Inputs

- Sheet `data` (10,202 rows; each row names two growls). Columns used: `sound1`, `sound2`,
  `name1`, `name2`, `trial1`, `trial2`, `s_gender1`, `s_gender2`, `avoid_1`, `avoid_2`,
  `stand_wag_1`, `stand_wag_2`, `stress_1`, `stress_2`, `ocont_1`, `ocont_2`. Used only to give
  each growl its behaviour scores and to cross-check its dog, encounter and stranger sex. The
  shared reader parses the workbook locally, including listener columns. Neither route
  analyzes listener choices or listener attributes.
- Sheet `acoust` (215 growls): `sound`, `pitchm`, `dF`, `cl`, `dog`, both `g`, `t`.
- Join key: the growl's sound name. It never leaves memory.

## Labels and meaning

| Column | Meaning used here |
| --- | --- |
| `dF`, `pitchm`, `cl` | the authors' formant dispersion (Hz), mean f0 (Hz) and length (s) of each growl |
| `dog` (`acoust`), `name1`/`name2` (`data`) | the dog key; must map one to one |
| `t` (`acoust`), `trial1`/`trial2` (`data`) | encounter 1 or 2 (tests at least 3 days apart, per #97) |
| first `g` | stranger pairing: `m` two men, `f` two women, `g` one of each |
| second `g`, `s_gender1`/`s_gender2` | stranger sex in that encounter: 1 man, 2 woman (equal for all 215 growls, PR #55) |
| `avoid`, `stand_wag`, `stress`, `ocont` | **the authors' behaviour components** for the dog in that encounter. Names suggest avoidance, standing and tail wagging, stress, and contact with the owner. The release documents neither their construction nor their sign. The 2016 full text, which would, is not open. |

The behaviour scores are **coded behaviour of the vocalizer** in the same encounter. They are not
a situation label (the stranger is), not a listener response and not an inferred feeling. Higher
`avoid` is read as "scored higher on the authors' avoid component", nothing more.

## Eligibility

All 56 dogs are eligible. The harness **stops** without scoring if:

- the workbook SHA-256 differs from the pin;
- the `acoust` header differs from `sound, pitchm, dF, cl, dog, w, g, t, s, g, id`, or a `data`
  column named in [Inputs](#inputs) is missing;
- `acoust` does not hold 215 growls of 56 dogs (rows with an empty `dog` are footer totals and are
  dropped), or the pairing groups are not 15 `m`, 18 `f`, 23 `g`;
- a used acoustic or behaviour value is missing or not numeric;
- an `acoust` growl is absent from `data`, or a growl's behaviour scores, dog name, trial or
  stranger sex differ between the `data` rows that name it;
- dog names and `acoust` dog codes do not map one to one, `trial` differs from `t`, or
  `s_gender` differs from the second `g`;
- a dog lacks either encounter, has more than 2 growls in one, or a behaviour score varies
  within one encounter.

Ties in a difference are allowed and get average ranks.

## Method

Per dog: `D_X = X(encounter 2) − X(encounter 1)` for each behaviour score X (one value per
encounter), and `D_Y = mean(Y over encounter-2 growls) − mean(Y over encounter-1 growls)` for
Y in dF, pitch, length.

**Primary.** Spearman rho between `D_avoid` and `D_dF` over the 56 dogs (average ranks, then the
Pearson correlation of the ranks). The orientation is fixed: encounter 2 minus encounter 1 for
every dog. Flipping all dogs together leaves rho unchanged; flipping single dogs does not, so the
orientation is part of the plan.

**Null.** Monte Carlo permutation: `D_dF` is shuffled across dogs within each pairing group
(`m`, `f`, `g`), 100,000 draws, `numpy.random.default_rng(20261224)`. Two-sided
p = (1 + hits) / (1 + draws), where a hit is |rho\*| ≥ |rho| − 1e-12.

**Interval.** Percentile bootstrap over dogs, resampled with replacement within each pairing
group, 10,000 draws, a fresh generator with the same seed. Each draw re-ranks its sample. Report
the 2.5 and 97.5 percentiles.

**Reach.** At rho = 0 and 56 dogs the half-width is about 0.27 (Fisher approximation). So "no
link" below needs an observed |rho| of about 0.12 or less. It is reachable but not likely.

## Decision rule

Frozen before scoring. Primary only.

1. **Link**: permutation p < 0.05 and the 95% interval excludes 0. Report the sign: a negative
   rho means a higher `avoid` score went with lower dF. If the interval also lies inside
   (−0.4, 0.4), call it "link, smaller than 0.4".
2. **No link of |rho| ≥ 0.4**: otherwise, if the whole interval lies inside (−0.4, 0.4).
3. **Inconclusive**: anything else.

The sign of `avoid` is undocumented. A link would not say whether more avoidance meant lower dF.

## Secondaries

Holm-corrected over the six permutation p values. They cannot change the verdict.

1. `D_pitch` against `D_avoid`.
2. `D_length` against `D_avoid`.
3. `D_dF` against `D_stress`.
4. `D_dF` against `D_stand_wag`.
5. `D_dF` against `D_ocont`.
6. The 23 one-man-one-woman dogs only, with every difference oriented woman minus man:
   `D_dF` against `D_avoid`. Permutation within this group; plain bootstrap over these dogs.

Same estimator, seed and draws as the primary.

## Controls

Planned now. Each is reported whatever it shows.

1. **Encounter-level signal.** On dogs with 2 growls in both encounters: within-encounter variance
   s² = mean of (g1 − g2)² / 2 over those encounters; ratio R = mean(D_dF²) / s². With no
   encounter-level change, R is about 1 (each encounter mean of 2 growls has variance s²/2).
   Dog bootstrap 95% interval, stratified by pairing group. If its lower bound is not above 1,
   the record says there is no encounter-level dF signal beyond growl-to-growl variation to
   explain. Same for pitch and length, reported only.
2. **Synthetic recovery** in `tests/`: a planted rank correlation of about 0.6 over 56 dogs must
   give "link" with the right sign; independent values over many dogs must give "no link"; the
   loader must stop on a behaviour score that varies within an encounter.
3. **Leave one dog out**: range of rho over the 56 deletions and the number that flip its sign.
4. **Dogs with 2 growls in both encounters only**: rho, permutation p and interval.
5. **Order.** Mean `D_avoid` and mean `D_dF` (encounter 2 minus 1), over all dogs and per
   pairing group, with bootstrap intervals. This checks for habituation or sensitization.
   [#97](https://github.com/lazarevtill/pets2human/pull/97) found same-sex dogs' dF fell 118 Hz from
   test 1 to test 2.
6. **Within-group rho.** The dog-count-weighted mean of the three within-group Spearman rhos,
   with the same permutation and bootstrap. This removes any rho that comes only from different
   order shifts between pairing groups.

**Column audit, no acoustics.** Over the 112 encounters: mean and SD of each behaviour score, and
the pairwise Pearson and Spearman correlations among the four. Component scores from a PCA on
these encounters would have mean near 0 and small pairwise correlations. This is descriptive and
only informs the label reading.

A weight–dF positive control is not used: [#52](https://github.com/lazarevtill/pets2human/pull/52)
already reports it (rho 0.49 between dogs).

Anything chosen after seeing the result goes in a separate exploratory output with that label.

## Forecast

Inconclusive, with |rho| under 0.25. Reasons: Bálint and coauthors (2016) found the
Pitch–Formant shift only in owner-gender subgroups, and #97's man–woman dF gap was
inconclusive.

## Rivals

- **Order.** Behaviour, stranger and encounter order are confounded within each dog. A shared
  order trend moves both means but not rho; group-specific trends are handled by the
  within-group permutation and control 6.
- **Stranger.** Each encounter had a different stranger. A stranger effect on both behaviour and
  growls would show up as a link without the behaviour causing anything.
- **Growl selection.** The growls are the authors' choice of at most 2 per encounter. They may not
  represent all growling in that encounter.
- **Noise floor.** If dF varies as much between two growls of one encounter as between
  encounters, there is little to explain (control 1).

## Data already inspected before this commit

- Cycle 7 and 8 scouts: header rows of every sheet and design-only counts (10,202 `data` rows,
  6,802 `t` and 3,400 `b`, 507 dog pairs, 56 dogs).
- [#97](https://github.com/lazarevtill/pets2human/pull/97), [#101](https://github.com/lazarevtill/pets2human/pull/101)
  and [#52](https://github.com/lazarevtill/pets2human/pull/52) read the per-growl dF, pitch,
  length, weight, test and stranger-sex columns and published within-dog man–woman and weight
  results. [#99](https://github.com/lazarevtill/pets2human/pull/99) and #101 read the listener
  choice columns.
- The cycle-9 scout read the four behaviour columns for eligibility only, with a private script.
  Findings: each score is constant within a growl and within an encounter; all 56 dogs have 2
  encounters with different scores; groups are 15 `m`, 18 `f`, 23 `g`; 215 growls, 106 in
  encounter 1 and 109 in encounter 2. The 12 lowest-sorting raw score strings per column were
  printed. They look like continuous component scores. No behaviour value was joined to any
  acoustic or choice column.
- This run: the header rows of `data` and `acoust` only. The ESM 2 table captions (no table
  analyses behaviour). The 2016 and 2024 abstracts.

## Independence

No PR or remote branch reads `avoid`, `stand_wag`, `stress` or `ocont` (grep of all remote
branches, 2026-12-23). #97 asks about stranger sex in 23 dogs. #99 and #101 study listener
choices. #52 is the between-dog weight–dF draft. This test does not touch D01, #41 or the blocked
drafts #26, #33, #52, #54, #60 and #74.

## Results (2026-12-23)

Scored once with the harness at `3b098a5`. No eligibility check stopped the run.

**Counts.** 56 dogs, 215 growls (106 in encounter 1, 109 in encounter 2). Groups: two men 15,
two women 18, one of each 23. Growls per encounter: 2 and 2 for 47 dogs, 1 and 2 for 6, 2 and 1
for 3. Every dog's four scores differ between its encounters. No difference is tied.

| Test | Dogs | Spearman rho | 95% interval | Permutation p | Holm p (6) |
| --- | --- | --- | --- | --- | --- |
| **Primary: `D_avoid` vs `D_dF`** | 56 | **−0.155** | **−0.379 to +0.083** | 0.27 | — |
| S1: `D_avoid` vs `D_pitch` | 56 | −0.221 | −0.452 to +0.030 | 0.10 | 0.62 |
| S2: `D_avoid` vs `D_length` | 56 | −0.077 | −0.347 to +0.195 | 0.57 | 1.0 |
| S3: `D_stress` vs `D_dF` | 56 | −0.070 | −0.312 to +0.177 | 0.64 | 1.0 |
| S4: `D_stand_wag` vs `D_dF` | 56 | +0.021 | −0.246 to +0.278 | 0.88 | 1.0 |
| S5: `D_ocont` vs `D_dF` | 56 | −0.009 | −0.278 to +0.260 | 0.95 | 1.0 |
| S6: one-man-one-woman dogs, woman − man | 23 | −0.192 | −0.499 to +0.191 | 0.38 | 1.0 |

**Verdict under the frozen rule: no link of |rho| ≥ 0.4.** p is not below 0.05, and the whole
interval lies inside (−0.4, 0.4). The forecast ("inconclusive", |rho| under 0.25) was right on the
size and wrong on the verdict.

The margin is thin. The lower end, −0.379, is 0.021 inside the bound. The plan's reach note used a
Fisher half-width of about 0.27; the frozen bootstrap interval was narrower (half-width 0.23). See
the exploratory interval checks below.

In S6, the 23 one-man-one-woman dogs scored +0.19 higher on `avoid` toward the woman and growled
58.0 Hz lower in dF toward the woman (plain means; #97's order-balanced estimate was +57.3 Hz man
minus woman).

## Control results

1. **Encounter-level signal.** On the 47 dogs with 2 growls in both encounters, the between-encounter
   mean squared change in encounter-average dF is 8.97 times the estimated within-encounter
   variance (3.79 to 29.92). Root mean square differences are 194.6 Hz between encounter means
   and 91.9 Hz between two growls of one encounter. The ratio is 194.6² / (91.9² / 2) before
   rounding. This ratio includes any order
   shift. Pitch 2.39 (0.88 to 4.59) and length 1.46 (0.83 to 2.59): not shown for those.
2. **Synthetic recovery.** The 12 tests in `tests/test_s180_growl_avoidance.py` pass: a planted
   correlation of about 0.78 (the plan said about 0.6) over 56 dogs gives "link" with the right sign, both ways; independent
   values over 1,500 dogs give "no link"; the loader stops on varying scores, a growl with two
   score sets, and a trial mismatch. After the independent check, a 13th test plants the planned
   0.6 and also gives "link" with the right sign, both ways (see
   [Changes after independent check](#changes-after-independent-check-2026-12-23)).
3. **Leave one dog out.** rho stays between −0.195 and −0.113. No deletion flips its sign.
4. **Dogs with 2 growls in both encounters.** rho −0.189 (−0.430 to +0.078), p = 0.23, 47 dogs.
   This interval crosses −0.4, so the bound does not hold in this subset.
5. **Order.** Encounter 2 minus encounter 1:

   | Group | Dogs | Mean `D_avoid` (95% interval) | Mean `D_dF`, Hz (95% interval) |
   | --- | --- | --- | --- |
   | All | 56 | +0.275 (+0.042 to +0.520) | −62.1 (−112.1 to −8.3) |
   | Two men | 15 | +0.375 (−0.079 to +0.903) | −80.4 (−161.7 to −3.8) |
   | Two women | 18 | +0.433 (+0.143 to +0.744) | −148.6 (−237.7 to −74.7) |
   | One of each | 23 | +0.086 (−0.330 to +0.488) | +17.6 (−71.9 to +126.2) |

   On average, dogs scored higher on `avoid` and growled with lower dF in their second
   encounter. The groups with the larger score rise had the larger dF drop. That is three groups,
   and order, stranger pairing and session are confounded with it. The same-sex dF drop repeats
   #97's control (−118 Hz on the same dogs, test 1 to test 2).
6. **Within-group rho.** −0.077 (−0.318 to +0.178), p = 0.58. Per group: two men −0.43 (15 dogs),
   two women +0.34 (18), one of each −0.17 (23). The signs disagree. Part of the pooled −0.155
   comes from the groups' different order shifts.

**Column audit (no acoustics, 112 encounters).** Means: `avoid` −0.18, `stand_wag` +0.10,
`stress` −0.46, `ocont` −0.02. SDs: 1.01, 0.99, 0.73, 0.86. Pairwise Pearson r from −0.17 to
+0.24; Spearman from −0.28 to +0.27. This fits standardized component scores computed on a larger
or different set of encounters (the 2016 study had 64 dogs). It does not prove it, and it says
nothing about the sign.

## Exploratory checks (chosen after scoring)

From `--explore`, [exploratory JSON](2026-12-23-s180-growl-avoidance-within-dog-explore.json).
None of these changes the verdict.

- **Interval method.** Fisher-z interval for rho (SE √(1.06 / 53)): −0.408 to +0.121. It crosses
  −0.4. Unstratified dog bootstrap: −0.379 to +0.092. The bound holds under both bootstraps but not
  under the Fisher approximation. Read the bounded null as marginal.
- **Rank transform.** Pearson r of the raw differences: −0.162, permutation p = 0.25. Its
  stratified bootstrap interval, −0.333 to −0.012, excludes 0 while the permutation test does not.
  Percentile intervals for r can be too narrow with long-tailed differences. This is not evidence
  of a link.
- **Is the dF drop tied to the score change?** Dogs whose `avoid` score rose (35): dF change
  −66.8 Hz (−134.4 to +6.8). Dogs whose score fell (21): −54.1 Hz (−130.3 to +25.2). Both means
  are negative. Both intervals include zero, and no equivalence test compared the groups.
  An order effect and an association with the score both remain possible.

## Self-check

A second route shares only the workbook reader: a pandas long-format join of `data` to `acoust`,
`scipy.stats.spearmanr`, and its own permutation and bootstrap loops (seed 7, 20,000 permutations,
4,000 draws). Every rho, mean and ratio matched to 4 decimals. Primary p 0.2665 against 0.2659;
interval −0.376 to +0.079 against −0.379 to +0.083. Result: PASS. This is a self-check by the same
agent, not an independent check. The independent check is described under
[Changes after independent check](#changes-after-independent-check-2026-12-23).

## Evidence strength

Weak to moderate for the bounded null. One dataset of 56 dogs, a thin margin that depends on the
interval method, and undocumented column meaning and sign. The second route checked the primary
estimate and dF variance ratio. The exploratory subgroup means are descriptive. The independent
check also simulated data at rho −0.4. Under its assumptions the frozen interval rule excluded
that boundary in 2.55% of simulations (nominal 2.5%).

## Limits

- The four columns' construction and sign are not documented in the release. The 2016 full text is
  not open. They are named as the authors' components only.
- "No link of |rho| ≥ 0.4" is not "no link". A rho of −0.3 lies inside the interval.
- Behaviour, stranger and encounter order are confounded within each dog. Nothing here is causal.
- The growls are the authors' selection of at most 2 per encounter. The scores presumably cover the
  whole encounter; the release does not say.
- The release lacks a documented owner gender per dog. The `ownergender` header in
  `data` has no documented linkage to either dog in a two-dog trial.
- These are the same 56 dogs as #52, #97, #99 and #101. This is a new question on the same data,
  not a replication.
- rho of differences depends on the per-dog orientation (encounter 2 minus 1). The woman − man
  orientation in S6 gave a similar value (−0.19).

## Next test

Score the same frozen estimator (Spearman rho of the change in `avoid` against the change in dF,
within-group permutation, same bound) separately in the 2016 study's female-owner and mixed-gender
households and in male-owner households. That is where Bálint and coauthors (2016) report the
lower formants toward men. If the behaviour carries the size change, |rho| should reach 0.4 in the
first subgroup and not in the second. **Missing input:** per-dog owner gender (and the 8 dogs not
in S180). Only the authors hold it; there is no released table, and this loop contacts no one.

## Reproduce

From a clean worktree at this branch's head. Python 3.13 with numpy 2.4.6, scipy 1.17.1 and, for
the self-check, pandas 3.1.2. About 6 seconds per command.

```
mkdir -p cache/pongracz2024
curl -fL --retry 3 -o cache/pongracz2024/265_2024_3452_MOESM1_ESM.xlsx \
  'https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx'
WB=cache/pongracz2024/265_2024_3452_MOESM1_ESM.xlsx   # SHA-256 6c270d82…914585, checked by the harness
python -I experiments/s180_growl_avoidance.py "$WB" > research/runs/2026-12-23-s180-growl-avoidance-within-dog.json
python -I experiments/s180_growl_avoidance.py "$WB" --explore > research/runs/2026-12-23-s180-growl-avoidance-within-dog-explore.json
python -I experiments/s180_growl_avoidance_check.py "$WB" research/runs/2026-12-23-s180-growl-avoidance-within-dog.json
python -m unittest tests.test_s180_growl_avoidance
```

Both JSON files reproduce byte for byte. SHA-256: result `580709ed…4ce2d0`, exploratory
`ff7aba56…21ab75`.

## Changes after independent check (2026-12-23)

The plan, harness, results and verdict above are unchanged. This section records the check and
what changed after it.

**The check.** A separate checker agent replayed the PR at `a359772` and posted its decision:
[pass](https://github.com/lazarevtill/pets2human/pull/102#issuecomment-7989364325). It reran all four commands from a clean worktree and got both JSON files byte
for byte. With its own xlsx reader, join, permutation and bootstrap (seed 99) it got rho −0.1549,
p 0.2665 and interval −0.375 to +0.082: the same verdict. Every number in this record, the PR,
LOG.md and DISCOVERY_REVIEWS.md matched. Its rival checks (its numbers, not rerun here):

- At a true rho of −0.4, simulated with the observed marginals, a Gaussian copula, the 15/18/23
  layout and the harness's own stratified bootstrap, the interval fell inside (−0.4, 0.4) in 2.55%
  of 2,000 datasets, against a nominal 2.5%. At −0.45 it was 0.35%. The frozen rule holds its
  level. The bounded null stays marginal.
- Growl-to-growl noise in dF does not hide a link. The reliability of `D_dF` is about 0.90;
  corrected for it, rho would be about −0.163.
- The exploratory rose-versus-fell split is not group mix. Within groups, rose minus fell is
  −13.7 Hz, against −12.7 Hz raw.

**Findings and changes.** All three findings were minor.

1. *Synthetic recovery strength.* Control 2 of the frozen plan names a planted rank correlation of
   about 0.6. The pre-scoring test in `3b098a5` used noise 0.8, a population correlation of about
   0.78. That test stays as it was. A new test,
   `test_planned_strength_of_about_0_6_is_recovered_with_its_sign`, uses noise 4/3 (population
   correlation 0.6), seed 5 (the first seed tried), 56 dogs in the 15/18/23 layout. Sample
   Spearman rho was +0.66 and −0.59. Both gave "link" with the right sign. The harness did not
   change, so the result cannot change.
2. *Wording on the fear-to-size reading.* The DISCOVERY_REVIEWS row said the result "qualifies
   the fear-to-size reading". Bálint and coauthors (2016) used the stranger as the threat proxy,
   not the `avoid` component, and the sign of `avoid` is undocumented. The row now says this test
   does not test that reading directly. It shows only that the authors' `avoid` score does not
   track the between-encounter dF change at |rho| ≥ 0.4. The frozen "Why it matters" sentence in
   [Question](#question) stays as written; read it in this narrow sense.
3. *"Independent check pending".* The status lines in this record, the LOG.md and
   DISCOVERY_REVIEWS.md rows and the PR body now cite the check.

**Rerun after the changes.** All four reproduction commands ran again. Both JSON files are byte
for byte the same (result `580709ed…4ce2d0`, exploratory `ff7aba56…21ab75`). This is a replay, not a
new score. The self-check printed PASS. The 13 tests in `tests/test_s180_growl_avoidance.py` pass.
The full suite passes: 501 tests, 1 skipped.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-97 (parent
  [#97](https://github.com/lazarevtill/pets2human/pull/97); method parents #99 and #101). Plan
  commit `3166302`; harness commit `3b098a5`, before scoring; PR
  [#102](https://github.com/lazarevtill/pets2human/pull/102).
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  as owner's agent, data steward, analyst and first self-check, all in sequence. Independent
  checker: a separate agent, after the PR was marked ready; decision pass at `a359772`
  ([check](https://github.com/lazarevtill/pets2human/pull/102#issuecomment-7989364325)).
- Output from each role and unresolved responsibility: steward, the source, terms and column audit
  above, and the loader's join checks; analyst, the result and controls; self-check, the second
  route above; independent checker, the replay and rival checks summarized under
  [Changes after independent check](#changes-after-independent-check-2026-12-23). Unresolved: the
  meaning and sign of the four columns.
- Independent replay or self-check; separate fresh-data replication if any: self-check, then an
  independent replay that passed. No fresh data exist.
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
  Proposed impact: no discovery changed.
