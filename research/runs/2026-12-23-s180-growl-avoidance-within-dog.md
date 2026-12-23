# Run: within the same dog, does the change in the authors' avoidance score go with a change in growl formant spacing?

- Status: **proposed**. This commit freezes the plan. Nothing has been scored.
- Species and scope: dogs. One published workbook (S180). All 56 dogs, each with two
  Threatening Stranger Test encounters. Reanalysis of the authors' measurements and codes; no audio.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first self-check. An
  independent checker agent will replay the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-s180-growl-avoidance-within-dog`
  from `9c9343b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1; 2026-12-23. The command is fixed in
  [Reproduce](#reproduce) once the harness exists.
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
- Results: not yet run.
- Control outcome and plausible remaining confounds: not yet run. Planned controls in [Controls](#controls).
- Reproduction artifacts (public, payload-free): to be added with the harness.
- Conclusion, no stronger than the evidence: not yet run.
- One next discriminating test: to be written after the result.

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

- Sheet `data` (10,202 rows; each row names two growls). Columns read: `sound1`, `sound2`,
  `name1`, `name2`, `trial1`, `trial2`, `s_gender1`, `s_gender2`, `avoid_1`, `avoid_2`,
  `stand_wag_1`, `stand_wag_2`, `stress_1`, `stress_2`, `ocont_1`, `ocont_2`. Used only to give
  each growl its behaviour scores and to cross-check its dog, encounter and stranger sex. No
  listener choice or listener column is read.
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

## Reproduce

To be fixed with the harness commit.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-97 (parent
  [#97](https://github.com/lazarevtill/pets2human/pull/97); method parents #99 and #101). Plan
  commit: this commit. PR: opened as a draft right after it.
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5)
  as owner's agent, data steward, analyst and first self-check. Independent checker: a separate
  agent, after the PR is ready.
- Output from each role and unresolved responsibility: steward, source and column audit above;
  analyst, to follow.
- Independent replay or self-check; separate fresh-data replication if any: to follow. No fresh
  data exist.
- Links to contribution log, source-use row and proposed discovery impact: added with the result.
