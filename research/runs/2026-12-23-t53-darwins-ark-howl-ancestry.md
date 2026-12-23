# Run: T-53 · in highly admixed Darwin's Ark dogs, does owner-reported howling rise with ancient-breed ancestry, and more than with scent-hound ancestry?

- Status: **proposed** (plan frozen in this commit, before any planned answer was read).
- Species and scope: dogs. One public owner-survey and genotyping release (Darwin's Ark,
  Morrill and coauthors 2022). Genotyped dogs with no breed ancestry above 45%. Owner reports of
  how often the dog howls. No audio, no recordings, no new animal data.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as the track owner's agent, data steward, analyst and first self-check. An
  independent checker agent will replay the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t53-darwins-ark-howl-ancestry`
  from `781ac5b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1; 2026-12-23. The harness and the exact
  command are added in a later commit, before scoring.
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
  bootstrap draws, 10,000 permutations. Seconds of CPU. Stops on any check in
  [Eligibility](#eligibility).
- Results: not yet run.
- Control outcome and plausible remaining confounds: planned in [Controls](#controls).
- Reproduction artifacts (public, payload-free): added with the harness.
- Conclusion, no stronger than the evidence: not yet run.
- One next discriminating test: not yet run.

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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-53; parent
  [#53](https://github.com/lazarevtill/pets2human/pull/53); plan commit is this commit; PR added after
  it is opened.
- Track owner / data steward / analyst / checker: @lazarevtill accountable. Claude Code (Opus 5.5)
  is the track owner's agent, data steward, analyst and first self-check (role overlap stated). An
  independent checker agent replays afterwards.
- Output from each role and unresolved responsibility: steward: S414 pinned and privacy rule set;
  analyst: harness to follow; checker: open.
- Independent replay or self-check; separate fresh-data replication if any: to follow.
- Links to contribution log, source-use row and proposed discovery impact: added with the results.
