# Run: T-53 · in highly admixed Darwin's Ark dogs, does owner-reported howling rise with ancient-breed ancestry, and more than with scent-hound ancestry?

- Status: **inconclusive** under the frozen rule. Ancient ancestry showed no clear link with
  howling (rho_A +0.027, −0.034 to +0.089). Scent-hound ancestry showed a small one (rho_H +0.090,
  +0.027 to +0.152). Their difference, −0.063 (−0.151 to +0.025), leans toward the rival but
  crosses 0. Plan frozen in `0d04e7e`; harness committed in `09a7cfc` before scoring; the 1,037
  kept dogs scored once on 2026-12-23.
- Species and scope: dogs. One public owner-survey and genotyping release (Darwin's Ark,
  Morrill and coauthors 2022). Genotyped dogs with every breed fraction below 45%. Owner reports of
  how often the dog howls. No audio, no recordings, no new animal data.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as the track owner's agent, data steward, analyst and first self-check. An
  independent checker agent replayed the analysis at `d3f0f15` and reported a [sensitivity check](#independent-check).
- Repository commit, runtime version, date, command: branch `loop-t53-darwins-ark-howl-ancestry`
  from `781ac5b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1 (pandas 3.1.2 for the self-check);
  2026-12-23. `python -I experiments/darwins_ark_howl_ancestry.py DarwinsArk.zip > RESULT.json`
  (see [Reproduce](#reproduce)).
- Dataset source, pinned version and permitted use: S414, `DarwinsArk.zip` from Zenodo record
  6522639, digests pinned in [Source](#source). CC0 1.0. Local analysis; only aggregates and
  original code are published.
- Creator, collection and annotation credits, source and terms links, changes and applicable
  notices: see [Source](#source).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  see [Inputs](#inputs) and [Privacy](#privacy-and-public-outputs).
- Documented basis for each step and any unresolved gap: the Zenodo licence field (`cc-zero`)
  and the Dryad copy (CC0). No gap for this use.
- Labels and meaning: see [Labels and meaning](#labels-and-meaning).
- Hypothesis / competing explanation: see [Question](#question) and [Rivals](#rivals).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule) and
  [Forecast](#forecast).
- Split rule, unique group counts, duplicate and overlap audit: nothing is fitted, so there is no
  train/test split. The dog is the unit. One dog of each related pair is dropped. All kept dogs are
  reserved and scored once. See [Eligibility](#eligibility).
- Baseline, comparison and primary metric: baseline is no link (rho = 0). Primary: Spearman rho
  between the Q17 answer and ancient ancestry. Comparison: the same rho with scent-hound ancestry,
  and their difference.
- Seed, validation procedure, resource budget and stop condition: seed 20261223. 5,000 dog
  bootstrap draws, 10,000 permutations. About 45 s of CPU (10 minutes of wall time on a shared,
  loaded machine). No eligibility check stopped the run.
- Results: 1,071 admixed dogs, 1,044 with a Q17 answer, 8 related pairs, 1,037 kept. rho_A
  **+0.027 (−0.034 to +0.089)**, p = 0.39; rho_H **+0.090 (+0.027 to +0.152)**, p = 0.004; D
  **−0.063 (−0.151 to +0.025)**. Neither the support nor the contradiction condition holds. See
  [Results](#results-2026-12-23).
- Control outcome and plausible remaining confounds: the non-vocal control item showed neither
  link (both intervals include 0), but its rho_A point estimate (+0.047) was larger than Q17's.
  Leaving siberian husky out of the ancient set removes the ancient link (−0.001); leaving chow chow
  out raises it to +0.065 (+0.004 to +0.128), still not above the hound link. Pruning draws and no
  pruning change nothing. See [Control results](#control-results).
- Reproduction artifacts (public, payload-free): [result JSON](2026-12-23-t53-darwins-ark-howl-ancestry.json),
  [exploratory JSON](2026-12-23-t53-darwins-ark-howl-ancestry-explore.json),
  [harness](../../experiments/darwins_ark_howl_ancestry.py),
  [exploratory script](../../experiments/darwins_ark_howl_ancestry_explore.py),
  [self-check](../../experiments/darwins_ark_howl_ancestry_check.py),
  [tests](../../tests/test_darwins_ark_howl_ancestry.py).
- Conclusion, no stronger than the evidence: in 1,037 highly admixed Darwin's Ark dogs after pruning pairs with KING kinship ≥ 0.177,
  owner-reported howling did not rise clearly with ancestry from the frozen ancient set, and rose a
  little with scent-hound ancestry. The [independent check](#independent-check) found much of
  that association among dogs whose owners named a scent hound. The data do not support S75's wolf-likeness account as the
  better account of which mixed dogs howl. They do not formally contradict it either: the
  difference interval reaches +0.025, and the ancient link without chow chow is small but positive.
  These are owner reports of howling frequency; they say nothing about what a howl means.
- One next discriminating test: the same estimator on the genotyped dogs not used here (largest
  breed ancestry 0.45 or more), after removing relatives of the 1,037 dogs, with the contrasts
  and an owner-label control frozen now. See [Next test](#next-test).

## Question

[Lehoczki and coauthors (2023)](https://doi.org/10.1038/s42003-023-04450-9) (S75) played wolf howls
to 68 family dogs. Dogs of breeds genetically closer to the wolf replied more, mainly when older.
[#53](https://github.com/lazarevtill/pets2human/pull/53) could not rebuild the published reply score,
so the track has no answer that does not depend on the authors' missing table.

Darwin's Ark asked owners "DOG howls" (question 17; Never, Rarely, Sometimes, Often, Always) and
genotyped 2,155 dogs. For each genotyped dog the release gives inferred global ancestry from 101
reference breeds.

Take genotyped dogs with no breed ancestry above 45%, with one dog of each related pair removed.

1. **Primary.** Does the Q17 answer rise with the dog's summed ancestry from a frozen set of ancient
   breeds, as S75's wolf-likeness account predicts?
2. **Comparison.** Is that rank correlation larger than the one with summed scent-hound ancestry,
   the rival account?

**Why it matters.** S75 is the repository's only genetic account of a dog vocal behaviour. If
howling in mixed dogs follows scent-hound ancestry as much as or more than ancient ancestry,
wolf-likeness is not needed to explain which dogs howl. If ancient ancestry leads, S75 gains an
independent sample. A translator that uses breed or ancestry as context needs to know which.

## Source

K. Morrill, J. Hekman, X. Li, J. McClure, B. Logan, L. Goodman, M. Gao, Y. Dong, M. Alonso,
E. Carmichael, N. Snyder-Mackler, J. Alonso, H. J. Noh, J. Johnson, M. Koltookian, C. Lieu,
K. Megquier, R. Swofford, J. Turner-Maier, M. E. White, Z. Weng, A. Colubri, D. P. Genereux,
K. A. Lord and E. K. Karlsson, [Ancestry-inclusive dog genomics challenges popular breed
stereotypes](https://doi.org/10.1126/science.abk0639), Science 376:eabk0639, 2022. Data archive:
[Zenodo record 6522639](https://zenodo.org/records/6522639), whose DOI is the Dryad one,
[10.5061/dryad.g4f4qrfr0](https://doi.org/10.5061/dryad.g4f4qrfr0). (doi:10.5281/zenodo.6522639
does not resolve; checked 2026-12-23.) New source ID **S414**. S413 is already used
by open PR [#110](https://github.com/lazarevtill/pets2human/pull/110), so it is not taken here.
S415 stays unused.

| File | Bytes | Digest |
| --- | --- | --- |
| `DarwinsArk.zip` | 44,707,720 | MD5 `e9dc33d2f6134d1d3a2a84bbac959c2d` (matches Zenodo), SHA-256 `560fc0243b34a0454a967ea01f428bc7cc6355db6bf498161f1511470d90e27f` |
| member `DarwinsArk_20191115_answers.csv` | 104,537,423 | SHA-256 `af26b5858dd8e5d6527b3d7ff12fca32ddd417905f0bc938aa7deaa157abb72f` |
| member `DarwinsArk_20191115_questions.csv` | 30,648 | SHA-256 `a9392e8120a1955d9dcdce838c1558d26a21c6ea6bebd83cadfd1b56cb3e1168` |
| member `DarwinsArk_20191115_breedcalls.csv` | 793,747 | SHA-256 `57ef4fba71e7da49f0fe4357f6c47c0eba5a1c5143cc773036a9662e95723fb2` |
| member `DarwinsArk_20191115_kinship.csv` | 46,310,692 | SHA-256 `535293ccc2ea44d705dc776418e68cc6b545f5a6791b87310cda9a49a53818a0` |
| member `DarwinsArk_20191115_dogs.csv` | 4,139,906 | SHA-256 `5902b3f29eaf8e70818f98b6f9e7405172f412096657a5313dfe3cb6b2aa13bd` |

`GeneticData.zip` (6.9 GB) is not fetched. Members are read inside the zip; nothing is extracted.

**Terms.** The Zenodo API licence field reads `cc-zero` (checked 2026-12-23). The Dryad copy is
CC0 1.0 too. CC0 allows analysis and publication of derived aggregates without conditions. Credit
is given anyway. The data are the authors' own owner survey and genotyping; there is no audio or
media, so no third-party recording rights arise. **Changes:** answers coded 0 to 4, ancestry summed
over frozen breed sets, relatives pruned, reduced to rank correlations, counts and intervals.

The ancient set follows the basal breeds of vonHoldt and coauthors,
[Nature 464:898, 2010](https://doi.org/10.1038/nature08837), and Parker and coauthors,
[Cell Reports 19:697, 2017](https://doi.org/10.1016/j.celrep.2017.03.079). Both are cited only.

## Inputs

- `breedcalls.csv`: `dog`, `breed`, `pct` (all rows).
- `questions.csv`: `id`, `string`, `options` for items 17, 18, 19, 20 and 64.
- `answers.csv`: `dog`, `question`, `answer`, `option`, `time`, `age_years`, for items 17, 18, 19,
  20 and 64 only. `ans.norm` is not used.
- `kinship.csv`: `dog1`, `dog2`, `kinship` (KING-robust), for pairs of eligible dogs.
- `dogs.csv`: `id` and `sex` only, for a descriptive count. No other column is read into memory
  beyond the CSV parser's row.

**Not opened before scoring:** `_LMER_models.csv` (the authors' per-breed ancestry effects in
admixed dogs), `_anova.csv`, `_survey_permutations.csv`, `_factor_scores.csv`, `_factors.csv`,
`_heritability.csv`, the website files, the GWAS and MAGMA files, and every other member.

## Labels and meaning

| Item | Text (questions.csv) | Scale | Role |
| --- | --- | --- | --- |
| Q17 | "DOG howls" | Never, Rarely, Sometimes, Often, Always | primary outcome; noted by the authors as the howling motor pattern |
| Q18 | "DOG Woo-woo barks" | same | secondary; also noted as the howling motor pattern |
| Q19 | "DOG whines when alone" | same | secondary, other vocal item |
| Q20 | "DOG whines to get attention, food, or toys" | same | secondary, other vocal item |
| Q64 | "DOG turns in circles before pooping" | same | non-vocal control |

The `answer` column holds the option's position, 0 to 4, and `option` holds its text. A higher
code means the owner reports the behaviour more often. These are **owner reports of how often the
dog does something**. They are not recordings, not replies to howls, not a situation label and not
an inferred intent. Breed ancestry is the authors' supervised admixture estimate against their
101-breed reference panel; it is metadata about the dog's genome, not a behaviour.

## Breed sets (frozen)

Exact panel names, all checked present in `breedcalls.csv`:

- **Ancient (A):** `akita`, `alaskan malamute`, `basenji`, `chow chow`, `shar pei`, `shiba inu`,
  `siberian husky`, `samoyed`, `afghan hound`, `saluki`.
- **Scent hound (H):** `beagle`, `bloodhound`, `basset hound`.

A dog's A is its summed `pct` over the ancient set; H the same over the hound set. A breed with no
row for a dog counts as 0. Coonhounds and foxhounds are not in the panel.

## Eligibility

1. The dog has rows in `breedcalls.csv` and its largest single-breed `pct` is below 0.45 (the
   paper's highly admixed set; 1,071 dogs).
2. The dog has at least one Q17 answer that is not `NA`. If it has several, the one with the
   earliest `time` (Unix seconds) is used; ties go to the first in file order. The same rule picks
   the answer for every other item.
3. **Relatives.** Among dogs that pass 1 and 2, any pair with KING kinship of 0.177 or more is
   related. The sorted dog IDs are put in a random order with `numpy.random.default_rng(20261223)`.
   Walking that order, a dog is kept unless it is related to a dog already kept. This leaves no
   related pair and drops at least one dog of each.

The secondary items and the control use the same kept dogs, restricted to those who answered the
item.

The harness **stops** without scoring if:

- the zip or a used member's SHA-256 differs from the pin, or a used header differs;
- `breedcalls.csv` does not hold 2,155 dogs and 101 breeds, a frozen breed is missing, a `pct` lies
  outside (0, 1], or the admixed set is not 1,071 dogs;
- the text or options of Q17, Q18, Q19, Q20 or Q64 differ from the table above;
- a used answer's code is not 0 to 4, or its `option` text does not match the option at that
  position;
- a kinship value is not numeric;
- fewer than 500 dogs remain after step 3.

## Method

**Primary.** Spearman rho_A between the Q17 code and A over the kept dogs (average ranks for ties,
then the Pearson correlation of the ranks). rho_H the same with H. D = rho_A − rho_H.

**Interval.** Dog bootstrap: 5,000 resamples of the kept dogs with replacement,
`numpy.random.default_rng(20261223)`. Each resample re-ranks and computes rho_A, rho_H and D on the
same dogs (paired). 95% percentile interval.

**Permutation p.** Q17 codes shuffled across dogs, 10,000 shuffles, a fresh generator with the same
seed. Two-sided p = (1 + hits) / (1 + 10,000), where a hit is |rho\*| ≥ |rho| − 1e-12. Computed for
rho_A and rho_H with the same shuffles. The p values are reported; the verdict uses the intervals.

**Reach.** With about 900 to 1,000 dogs the half-width of a rho interval near 0 is about 0.06.
D's half-width depends on how A and H correlate; expect about 0.08 to 0.09. So "supported" needs
rho_A above about 0.06 and D above about 0.09.

## Decision rule

Frozen before scoring. Primary only. Checked in this order:

1. **Contradicted** if the upper end of rho_A's interval is below 0.05 (ancient ancestry has at most
   a negligible positive link), or the upper end of D's interval is below 0 (hound ancestry beats
   ancient ancestry). The record says which condition fired.
2. **Supported** if the lower end of rho_A's interval is above 0 and the lower end of D's interval
   is above 0.
3. **Inconclusive** otherwise.

## Secondaries

They cannot change the verdict. Holm-adjusted over the p values listed here.

1. **Q18 Woo-woo barks:** rho_A, rho_H and D with intervals; permutation p for rho_A and rho_H.
2. **Carrier indicators:** a dog carries a set at A ≥ 0.05 (or H ≥ 0.05). Q17 of carriers against
   non-carriers: Mann-Whitney U (two-sided, scipy asymptotic with tie correction) and the
   probability of superiority P(carrier higher) + 0.5 P(tie), with a dog bootstrap interval. For A
   and for H.
3. **Dogs carrying both sets removed** (A ≥ 0.05 and H ≥ 0.05): rho_A, rho_H and D with intervals.
4. **Ancient set without chow chow:** rho_A′ with A′ = A − chow chow, and D′ = rho_A′ − rho_H, with
   intervals. Added because the exposure counts (below) show that chow chow gives 388 of the 559
   dogs with A ≥ 0.05. No answer had been read.
5. **Age, planned but exploratory** (after S75's age interaction): dogs aged 7 or more against under
   7, by the `age_years` of the scored Q17 answer. rho_A and rho_H within each group with intervals,
   and rho_A(older) − rho_A(younger) with a bootstrap interval stratified by group. Dogs without an
   age are left out of this split only.
6. **Other vocal items Q19 and Q20:** rho_A and rho_H with intervals, reported only, to see whether a
   link is specific to howling.

Same seed, draws and estimator as the primary.

## Controls

1. **Non-vocal control item Q64** ("turns in circles before pooping"), same estimator: rho_A and
   rho_H with intervals and permutation p (in the Holm family above). Expected near 0. If either
   interval excludes 0 with the same sign as the Q17 link, the record says owner response style or a
   broad breed difference may explain part of the Q17 link.
2. **Leave one breed out:** rho_A recomputed with each of the 10 ancient breeds removed from A in
   turn, and rho_H with each of the 3 hound breeds removed. Range, and the breed that moves rho
   most.
3. **Relatives draw:** the pruning repeated with 20 other seeds (20261224 to 20261243). Range of
   rho_A, rho_H and D.
4. **No pruning:** all dogs that pass steps 1 and 2.
5. **Synthetic recovery** in `tests/`: a planted link with A on 1,000 synthetic dogs gives
   "supported"; a planted link with H only gives "contradicted"; the loader stops on a mismatched
   option text and on a missing frozen breed.

**Descriptive.** Q17 counts per level; repeat answers (dogs, and how many changed code); sex counts;
median age; Spearman rho between A and H.

Anything chosen after seeing results goes into a separate exploratory output with that label. One
such step is planned now: after scoring, read the authors' `_LMER_models.csv` rows for Q17 and count
how many of the 13 frozen breeds have the same sign as their own single-breed rank correlation here.
That check is exploratory and is not a replication.

## Forecast

The task outline forecast both correlations small and positive (0.05 to 0.15) with rho_H at least
rho_A, so the falsifier on D, or inconclusive. After seeing that chow chow, a breed not known as a
howler, dominates A, the forecast is: rho_A between −0.05 and +0.10, rho_H between +0.05 and +0.15.
Most likely verdict: inconclusive; next most likely: contradicted.

## Rivals

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Wolf-likeness (S75): ancient ancestry raises howling | rho_A > 0 and rho_A > rho_H | Primary |
| Scent-hound ancestry (baying hounds) explains howling | rho_H ≥ rho_A | Comparison D |
| Owner response style or broad breed differences in answering | similar links on the non-vocal Q64 | Control 1 |
| A single breed (for example siberian husky) carries the link | a large move when that breed is left out | Control 2 |
| Chow chow dilutes or reverses A | rho_A′ differs from rho_A | Secondary 4 |
| Older dogs carry the link, as in S75 | rho_A larger in dogs aged 7 or more | Secondary 5 |
| Relatives inflate the sample | estimates move under other pruning draws or none | Controls 3 and 4 |
| Owners who believe their dog is a husky or hound mix report more howling | not testable here | **Not ruled out** |
| Hound ancestry absent from the panel (coonhounds, foxhounds) is called as beagle, bloodhound or basset | inflates H | **Not ruled out**; favours the rival |

## Privacy and public outputs

`dogs.csv` holds owner-provided, zip-derived region and urbanity and owner breed text. The harness
keeps only `id` and `sex` from it; `region`, `environ`, `origin` and the breed text never enter an
output. Dog IDs, kinship pairs and per-dog rows stay in memory and never reach Git or reports. Public
output: original code, counts, rank correlations, intervals and p values, and breed names from the
reference panel.

## Data already inspected before this commit

- The cycle 12 scout range-read `questions.csv` and `breedcalls.csv`: the item texts above,
  2,155 genotyped dogs, 101 breeds, 1,071 dogs with largest ancestry below 0.45, and carrier counts
  for draft breed lists (554 ancient-like, 565 hound).
- This run, before this commit:
  - the Zenodo metadata, the archive README and the zip member list;
  - `questions.csv` in full (texts, scales, sources, the authors' notes);
  - `breedcalls.csv`: panel names, `pct` range (0.010001 to 0.999), per-dog sums (0.786 to 0.999),
    and exposures of the frozen sets in the 1,071 admixed dogs: A > 0 in 774, A ≥ 0.05 in 559
    (median A 0.059); H > 0 in 826, H ≥ 0.05 in 388 (median H 0.029); both ≥ 0.05 in 213. Dogs with
    ≥ 0.05 of each breed: akita 22, alaskan malamute 38, basenji 10, chow chow 388, shar pei 28,
    shiba inu 13, siberian husky 137, samoyed 12, afghan hound 4, saluki 5, beagle 328,
    bloodhound 11, basset hound 27;
  - `answers.csv`: the header; for question 1 only ("DOG enjoys life", not used), the distinct
    (`answer`, `option`, `ans.norm`) values and five (`time`, `age_years`) values, to learn the
    coding (`answer` 0 to 4 is the option position; `time` is Unix seconds);
  - `kinship.csv` and `dogs.csv`: headers only.
- **Not read:** any answer to Q17, Q18, Q19, Q20 or Q64; any kinship value; any `dogs.csv` value; and
  the files listed under [Inputs](#inputs) as not opened.
- **Published results already known:** the paper and press report that, among purebred dogs, owners
  of beagles, bloodhounds and siberian huskies report more howling and Labrador owners the least,
  and that Q17 has a genome-wide association near SLC38A11 and SCN3A. The agent does not know the
  paper's ancestry results for Q17 in admixed dogs.

## Independence

[#53](https://github.com/lazarevtill/pets2human/pull/53) (T-53) reanalysed S75: 68 lab dogs'
replies to played wolf howls, with breeds resampled. It was inconclusive because the published score
could not be rebuilt. This test uses a different sample (about 1,000 genotyped admixed pet dogs from
an owner survey), measures each dog's genetic ancestry instead of using breed labels, and adds the
scent-hound rival. No PR, branch or earlier cycle uses Darwin's Ark (`git grep` of `origin/main`,
`gh pr list --state all`, `git ls-remote --heads origin`, 2026-12-23). It does not touch D01, #41,
B01, T-110, T-112 or the blocked drafts #26, #33, #52, #54, #60, #74 and #84.

## Limits stated before scoring

- Owner reports of howling frequency, not recordings and not replies to howls. The test says nothing
  about what a howl means.
- No owner or household ID is released. Unrelated dogs of one owner share a respondent.
- Ancestry is inferred against a 101-breed panel with a 1% floor; village-dog or unlisted ancestry
  may be called as a panel breed.
- Nothing is adjusted for age, sex or size, because no model is fitted. Age enters only as the
  exploratory split.

## Results (2026-12-23)

Scored once with the harness at `09a7cfc`. No eligibility check stopped the run.

**Maintainer note after scoring.** The eligibility rule uses a largest breed fraction strictly below 0.45.
Pruning pairs with KING kinship ≥ 0.177 cannot exclude more distant relatives or shared owners.
The original parser counted a synthetic NaN as coverage and retained both dogs. The revised harness
and self-check reject nonfinite kinship before pruning. This is a validation change only. The maintainer
used synthetic inputs and did not inspect the release rows or rescore the study. The [independent checker](#independent-check)
reported finite kinship values in all 2,197,656 rows.

**Counts.** 1,071 admixed dogs; 1,044 answered Q17 (27 did not). All 1,044 appear in the kinship
file. 8 related pairs (KING ≥ 0.177); 7 dogs dropped; **1,037 kept**. No Q17 answer had a missing
time, and no kept dog answered Q17 twice, so the earliest-answer rule never had to choose. Sex:
544 female, 491 male, 2 missing. Median age at the Q17 answer 5.0 years; 60 dogs without an age.
Q17 answers: Never 602, Rarely 221, Sometimes 158, Often 44, Always 12. Ancient carriers
(A ≥ 0.05) 540, hound carriers 377, both 206. Spearman rho between A and H: +0.021.

| Test | Dogs | Spearman rho | 95% interval | Permutation p |
| --- | --- | --- | --- | --- |
| **rho_A: Q17 vs ancient ancestry** | 1,037 | **+0.027** | **−0.034 to +0.089** | 0.39 |
| **rho_H: Q17 vs scent-hound ancestry** | 1,037 | **+0.090** | **+0.027 to +0.152** | 0.004 |
| **D = rho_A − rho_H** | 1,037 | **−0.063** | **−0.151 to +0.025** | — |

**Verdict under the frozen rule: inconclusive.**

- Not contradicted: rho_A's upper end (+0.089) is not below 0.05, and D's upper end (+0.025) is
  not below 0.
- Not supported: rho_A's lower end (−0.034) is not above 0, and D's lower end is negative.

The forecast ("inconclusive", rho_A −0.05 to +0.10, rho_H +0.05 to +0.15) was right on all three
counts. The point estimates lean toward the rival: hound ancestry goes with more reported howling,
ancient ancestry hardly at all.

**Secondaries** (cannot change the verdict; Holm over 6 p values):

| Secondary | Dogs | Result | Holm p |
| --- | --- | --- | --- |
| S1 Q18 Woo-woo barks, rho_A | 1,034 | +0.015 (−0.046 to +0.077), p = 0.63 | 1.0 |
| S1 Q18, rho_H | 1,034 | +0.053 (−0.008 to +0.111), p = 0.091 | 0.45 |
| S1 Q18, D | 1,034 | −0.038 (−0.119 to +0.052) | — |
| S2 ancient carriers vs others, P(carrier higher) | 540 / 497 | 0.506 (0.475 to 0.537), p = 0.73 | 1.0 |
| S2 hound carriers vs others, P(carrier higher) | 377 / 660 | **0.555 (0.522 to 0.589)**, p = 0.0009 | **0.0055** |
| S3 both-set carriers removed: rho_A / rho_H / D | 831 | +0.013 (−0.056 to +0.081) / +0.057 (−0.014 to +0.127) / −0.045 (−0.159 to +0.067) | — |
| S4 ancient without chow chow: rho_A′ / D′ | 1,037 | +0.065 (+0.004 to +0.128), p = 0.041 / −0.025 (−0.113 to +0.063) | — |
| S5 age 7 or more: rho_A / rho_H (exploratory) | 351 | −0.004 (−0.111 to +0.101) / +0.107 (−0.005 to +0.214) | — |
| S5 under 7: rho_A / rho_H (exploratory) | 626 | +0.048 (−0.033 to +0.127) / +0.094 (+0.011 to +0.174) | — |
| S5 rho_A older − younger (exploratory) | 977 | −0.052 (−0.185 to +0.081) | — |
| S6 Q19 whines when alone: rho_A / rho_H | 1,033 | −0.029 (−0.091 to +0.034) / +0.045 (−0.015 to +0.106) | — |
| S6 Q20 whines for attention: rho_A / rho_H | 997 | +0.019 (−0.042 to +0.080) / +0.025 (−0.037 to +0.088) | — |

Readings:

- Hound carriers were reported to howl more than other dogs (0.555; 0.5 means no difference). This
  survives Holm. Ancient carriers were not (0.506).
- Woo-woo barks (Q18) follow the same order as Q17 but more weakly; no interval excludes 0.
- Without chow chow, the ancient set has a small positive link (+0.065). It is still not larger
  than the hound link (D′ −0.025, interval −0.113 to +0.063).
- S75 found the link mainly in older dogs. Here the ancient link was not larger in dogs aged 7 or
  more (difference −0.052, −0.185 to +0.081).
- The whining items show no clear link with either set. The hound link is clearest for howling.

## Control results

1. **Non-vocal control Q64** ("turns in circles before pooping", 1,016 dogs): rho_A +0.047
   (−0.013 to +0.109), p = 0.13, Holm 0.53; rho_H +0.022 (−0.040 to +0.082), p = 0.49, Holm 1.0.
   Neither interval excludes 0, so the planned flag does not fire. But the control's rho_A is larger
   than Q17's (+0.027). The ancient-ancestry link with howling is no larger than with this
   non-vocal item.
2. **Leave one breed out.** rho_A without each ancient breed: siberian husky −0.001, chow chow
   +0.065, the other 8 between +0.022 and +0.026. rho_H without beagle +0.100, without bloodhound
   +0.088, without basset hound +0.074. Siberian husky carries all of the small ancient link;
   chow chow pulls it down. No single hound breed carries the hound link.
3. **Relatives draw.** Over 20 other seeds, 1,037 dogs were kept every time. rho_A +0.024 to
   +0.027, rho_H +0.083 to +0.089, D −0.063 to −0.058.
4. **No pruning** (1,044 dogs): rho_A +0.026 (−0.035 to +0.087), rho_H +0.084 (+0.021 to +0.144),
   D −0.058 (−0.147 to +0.033). Same verdict.
5. **Synthetic recovery.** The 12 tests in `tests/test_darwins_ark_howl_ancestry.py` pass. A planted
   link with A on 1,000 synthetic dogs gives "supported"; a planted link with H only gives
   "contradicted" through D; the loader stops on a mismatched option text, a missing frozen breed
   and a non-numeric kinship value.

## Exploratory checks (chosen after scoring)

From the [exploratory script](../../experiments/darwins_ark_howl_ancestry_explore.py) and
[exploratory JSON](2026-12-23-t53-darwins-ark-howl-ancestry-explore.json). None of these changes
the verdict.

- **Single-breed links** (Q17 vs one breed's ancestry, 1,037 dogs, dog bootstrap): siberian husky
  +0.069 (+0.009 to +0.131), 133 carriers; chow chow −0.049 (−0.108 to +0.011), 377 carriers;
  basset hound +0.115 (+0.051 to +0.178), 27 carriers; beagle +0.072 (+0.010 to +0.135), 321
  carriers; bloodhound +0.069 (+0.005 to +0.132), 11 carriers. The other 8 ancient breeds lie between
  −0.038 and +0.056, all intervals including 0. Rare breeds have few carriers, so their rhos rest on
  few dogs. These are 13 unadjusted looks.
- **Howling minus circling** (same 1,016 dogs, paired bootstrap): for A, rho(Q17) − rho(Q64) =
  −0.013 (−0.103 to +0.077); for H, +0.071 (−0.017 to +0.161). Neither link is shown to be specific
  to howling at this sample size, though the hound one points that way.
- **The authors' model.** After scoring, the authors' `_LMER_models.csv` rows for Q17 were read
  (their linear mixed models of breed ancestry in the same highly admixed dogs). 10 of the 13 frozen
  breeds have a row (shiba inu, afghan hound and saluki do not). For 8 of the 10, the sign of their
  effect matches the sign of the single-breed rank correlation here. Among the 13 frozen breeds, their
  FDR-adjusted p is below 0.05 only for beagle and bloodhound. That fits the direction found here.
  It is the same dogs and answers with a different model, not a replication.

## Self-check

A second route shares no code with the harness: pandas reading of the zip members,
`scipy.stats.spearmanr`, its own earliest-answer and relatives steps, and its own bootstrap (2,000
draws) and permutation (5,000) loops with seed 7. Counts (1,071, 1,044, 8, 1,037) and all three point
estimates matched to 1e-9. Intervals: rho_A −0.033 to +0.087, rho_H +0.025 to +0.153, D −0.154 to
+0.033; permutation p 0.38 and 0.004. Same verdict. Result: **PASS**. A second run of the harness
reproduced the result JSON byte for byte. This is a self-check by the same agent, not an
independent check.

## Independent check

On 2026-12-23 a separate agent replayed the analysis on the same release. The
[checker’s report](https://github.com/lazarevtill/pets2human/pull/115#issuecomment-8012807791)
records byte-for-byte matches for both JSON results at `d3f0f15`. A separate implementation
also recovered the 1,037 dogs, both correlations and the inconclusive verdict.

**Exploratory check after scoring.** The checker used the owner-reported breed fields in
`dogs.csv` in memory and reported aggregates only. Excluding the 88 dogs whose owners
named a scent hound left 949 dogs. The scent-hound correlation fell from +0.090 to
+0.029 (95% interval −0.037 to +0.091). The original harness omitted owner breed text for
privacy. This extra comparison comes from the checker and leaves the frozen analysis unchanged.

## Changes after independent check (2026-12-24)

The [check](https://github.com/lazarevtill/pets2human/pull/115#issuecomment-8012807791) asked for
wording fixes only; the numbers and the verdict stand. No code, number or JSON changed. The maintainer
made most edits in `2f565df`; the track owner's agent added the rest in the next commit.

1. **Limits.** The owner-belief bullet said "The release cannot test this". That was wrong: the
   release has owner breed fields. It now says the rival was not tested here and gives the privacy
   reason. The frozen [Rivals](#rivals) table still says "not testable here"; it stays as frozen
   and this note corrects it.
2. **Evidence strength.** The hound side finding was "weak to moderate" and is now "weak". In the
   checker's exploratory look, most of it sits in owner-named scent-hound mixes. The checker also
   reported that the owner-label flag alone goes with Q17 at rho +0.136, and that at similar H the
   owner-named dogs were reported to howl more (mean code 1.17 for 18 named dogs against 0.66 for
   251 others at H 0.05 to 0.15; 1.17 for 47 against 1.00 for 56 at H 0.15 to 0.45). 35 of the 98
   scent-hound mentions name a coonhound or foxhound, which the panel lacks. So the check cannot
   separate owner belief from hound ancestry the panel misses. The Q17 − Q64 paired difference for
   H also includes 0.
3. **Pending check.** Lines that said the independent check was pending or open now cite it: the
   header, the maintainer note, [Handoffs](#handoffs-and-track-record), and the LOG.md,
   SOURCES.md and DISCOVERY_REVIEWS.md rows.
4. **Next test.** An owner-label control with an exact matching rule is frozen into the
   [proposed plan](#next-test).

**Rerun on 2026-12-24 at `d3f0f15`** (same code as now). The harness and the exploratory script gave
JSON files byte-identical to the committed ones. The self-check printed PASS with the numbers in
[Self-check](#self-check). The 13 harness tests pass (12 at scoring; the maintainer added one for
nonfinite kinship). `python -m unittest discover -s tests` ran 701 tests: OK, 2 skipped.

## Evidence strength

Weak. The primary comparison is inconclusive. The small scent-hound association depends
substantially on dogs whose owners named a scent hound. The paired difference between
howling and the circling control also spans zero for hound ancestry (+0.071, −0.017 to +0.161).
For the ancient set, Siberian husky and chow chow pull in opposite directions.

## Limits

- Owner reports of how often the dog howls. Not recordings, not replies to howls, not a context
  label. Nothing here says what a howl means.
- S75 measured howl replies to played wolf howls in the lab; this measures everyday howling
  frequency. The two may not share a cause.
- Owner belief about the breed mix was not tested here. The release has owner-reported breed
  fields in `dogs.csv` (`breed1`, `breed2`, `owner_breed`), but the plan chose not to read them,
  because they are owner-provided text; the harness reads only `id` and `sex` from that file.
- The [checker’s comparison](#independent-check) cannot establish why owner labels matter.
  An owner may report more howling because they expect it, or may infer a breed from howling.
  Labels may also capture ancestry the genetic panel misses.
- Ancestry is inferred against a 101-breed panel with a 1% floor. Coonhounds and foxhounds are not in
  the panel and may be called as beagle, bloodhound or basset hound; village-dog or Asian ancestry may
  be called as chow chow or shar pei. Either would blur both sets.
- No owner ID is released. Unrelated dogs of one owner share a respondent.
- Nothing is adjusted for age, sex or size. Age enters only as the exploratory split.
- The ancient set is a fixed list of basal breeds; S75 used a continuous genetic distance per breed.
  Different weighting could give a different answer.
- At about 1,000 dogs, D's interval is about ±0.09 wide. A true D between −0.15 and +0.025 is
  compatible with these data.

## Next test

Use the genotyped dogs **not** analysed here: those with largest breed ancestry of 0.45 or more
(about 1,080 dogs), after dropping any dog related (KING ≥ 0.177) to one of the 1,037. Freeze now,
before reading their answers: (1) Spearman rho of Q17 with siberian husky + alaskan malamute
ancestry against rho with beagle + bloodhound + basset hound ancestry, and their difference; (2) the
ancient set without chow chow against the hound set. A hound-over-northern-spitz difference that
excludes 0 there would contradict the wolf-likeness account for everyday howling. Those dogs are
mostly near-purebred, so breed label and owner belief are more confounded.

**Proposed after the independent check.** Before inspecting those answers, specify a sensitivity
analysis excluding dogs whose owners name any of the 13 frozen breeds or any hound, husky
or malamute. Report aggregate counts and the same contrast. This remains a proposal.
Matching rule to freeze with it: a dog is excluded if any of its three owner breed fields
contains, case-insensitively, one of the 13 frozen panel names or "hound", "beagle", "basset",
"husky" or "malamute". Read the fields in memory only and count the remaining dogs before reading
any answer. In near-purebred dogs the owner label and the ancestry go together even more than
here, so without this control the test cannot separate ancestry from what owners believe.

## Reproduce

From a clean worktree of this branch, with the archive downloaded from
[Zenodo](https://zenodo.org/records/6522639/files/DarwinsArk.zip) and checked against the MD5 and
SHA-256 above (the loop's read-only copy is `work/cache/darwinsark/DarwinsArk.zip`):

```
Z=path/to/DarwinsArk.zip
python -I experiments/darwins_ark_howl_ancestry.py "$Z" > RESULT.json            # frozen primary, secondaries, controls
python -I experiments/darwins_ark_howl_ancestry_explore.py "$Z" > EXPLORE.json   # exploratory, after scoring
python -I experiments/darwins_ark_howl_ancestry_check.py "$Z" RESULT.json         # self-check: PASS
python -m unittest tests.test_darwins_ark_howl_ancestry
```

`RESULT.json` and `EXPLORE.json` should equal the two committed JSON files byte for byte (same
seed, Python 3.13.13, numpy 2.4.6, scipy 1.17.1). The self-check needs pandas 3.1.2.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-53; parent
  [#53](https://github.com/lazarevtill/pets2human/pull/53); plan commit `0d04e7e`; harness `09a7cfc`;
  [PR #115](https://github.com/lazarevtill/pets2human/pull/115).
- Track owner / data steward / analyst / checker: @lazarevtill accountable. Claude Code (Opus 5.5)
  is the track owner's agent, data steward, analyst and first self-check (role overlap stated). An
  independent checker agent completed the [replay](#independent-check) on the same release.
- Output from each role and unresolved responsibility: steward: S414 pinned (archive and member
  digests), CC0 basis recorded, the original harness used only `id` and `sex` from `dogs.csv`.
  The checker also examined owner breed labels in memory. No dog ID, kinship pair, owner text
  or per-dog row is published. Analyst: one scoring run at `09a7cfc`, then the
  exploratory script and the self-check. The checker confirmed the primary result and qualified the side finding.
- Independent replay or self-check; separate fresh-data replication if any: self-check PASS (second
  route, same data). The separate replay used the same dogs. Fresh-data replication remains open.
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG.md](../../LOG.md#contributions), [SOURCES.md use log](../../SOURCES.md#use-log) and
  [S414](../../SOURCES.md#source-ledger), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md):
  no discovery changed.
