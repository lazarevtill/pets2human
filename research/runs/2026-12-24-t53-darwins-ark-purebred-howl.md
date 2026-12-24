# Run: T-53 · in near-purebred Darwin's Ark dogs, does owner-reported howling follow northern-spitz ancestry more than scent-hound ancestry?

- Status: **proposed**. Plan frozen in this commit, before any answer of the dogs below was read.
- Species and scope: dogs. One public owner-survey and genotyping release (Darwin's Ark,
  Morrill and coauthors 2022). Genotyped dogs whose largest single-breed ancestry is 0.45 or more,
  the half that [#115](https://github.com/lazarevtill/pets2human/pull/115) did not use. Owner reports
  of how often the dog howls. No audio, no recordings, no new animal data.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as the track owner's agent, data steward, analyst and first self-check. An
  independent checker agent will replay the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t53-darwins-ark-purebred-howl`
  from `781ac5b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1 (pandas 3.1.2 for the self-check);
  2026-12-24. Command in [Reproduce](#reproduce) once the harness is committed.
- Dataset source, pinned version and permitted use: S414, `DarwinsArk.zip` from Zenodo record
  6522639, digests pinned in [Source](#source). CC0 1.0. Local analysis; only aggregates and
  original code are published.
- Creator, collection and annotation credits, source and terms links, changes and applicable
  notices: see [Source](#source).
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  see [Inputs](#inputs) and [Privacy](#privacy-and-public-outputs). Non-commercial research.
- Documented basis for each step and any unresolved gap: the Zenodo licence field (`cc-zero`)
  and the Dryad copy (CC0), as recorded for #115. No gap for this use.
- Labels and meaning: see [Labels and meaning](#labels-and-meaning).
- Hypothesis / competing explanation: see [Question](#question) and [Rivals](#rivals).
- Predictions and falsifier fixed before testing: see [Decision rule](#decision-rule) and
  [Forecast](#forecast).
- Split rule, unique group counts, duplicate and overlap audit: nothing is fitted, so there is no
  train/test split. The dog is the unit. All kept dogs are reserved and scored once. The sample is
  disjoint from #115's by ancestry, and relatives of #115's dogs (KING ≥ 0.177, first-degree or closer) are removed. See
  [Eligibility](#eligibility).
- Baseline, comparison and primary metric: baseline is no difference (D = 0). Primary: D = rho_S −
  rho_H, the Spearman rho of the Q17 answer with northern-spitz ancestry minus the rho with
  scent-hound ancestry.
- Seed, validation procedure, resource budget and stop condition: seed 20261224. 10,000 dog
  bootstrap draws, 10,000 permutations. A few minutes of CPU. Stop rules under
  [Eligibility](#eligibility).
- Results: not yet scored.
- Control outcome and plausible remaining confounds: not yet scored. See [Controls](#controls).
- Reproduction artifacts (public, payload-free): to be added with the harness.
- Conclusion, no stronger than the evidence: none yet.
- One next discriminating test: to be written after scoring.

## Question

[Lehoczki and coauthors (2023)](https://doi.org/10.1038/s42003-023-04450-9) (S75) played wolf howls
to 68 family dogs. Dogs of breeds genetically closer to the wolf replied more, mainly when older.
[#53](https://github.com/lazarevtill/pets2human/pull/53) could not rebuild the published reply score.
[#115](https://github.com/lazarevtill/pets2human/pull/115) asked Darwin's Ark owners' howling reports
in 1,037 highly admixed dogs. It was inconclusive: ancient ancestry +0.027, scent-hound ancestry
+0.090, difference −0.063 (−0.151 to +0.025). The hound side sat mostly in dogs whose owners named
a hound.

#115's record froze a next test before anyone read these dogs' answers. This run carries it out:

Take the genotyped Darwin's Ark dogs that #115 did not use (largest single-breed ancestry 0.45 or
more), without first-degree relatives of #115's dogs.

1. **Primary.** Does the owner's answer to Q17 "DOG howls" rise more with siberian husky + alaskan
   malamute ancestry (S, the wolf-like northern spitz that S75's account favours) than with beagle +
   bloodhound + basset hound ancestry (H)?
2. **Owner-label control.** Does any difference survive #115's frozen owner-label exclusion?

**Why it matters.** S75 is the repository's only genetic account of a dog vocal behaviour. A
hound-over-spitz contrast in new, near-purebred dogs would show that the wolf-likeness account is not
needed for everyday howling. A spitz lead would give S75's direction a second sample. Either way it
tells a translator whether breed or ancestry is a usable prior for how often a dog howls. It cannot
say what a howl means.

## Source

K. Morrill, J. Hekman, X. Li, J. McClure, B. Logan, L. Goodman, M. Gao, Y. Dong, M. Alonso,
E. Carmichael, N. Snyder-Mackler, J. Alonso, H. J. Noh, J. Johnson, M. Koltookian, C. Lieu,
K. Megquier, R. Swofford, J. Turner-Maier, M. E. White, Z. Weng, A. Colubri, D. P. Genereux,
K. A. Lord and E. K. Karlsson, [Ancestry-inclusive dog genomics challenges popular breed
stereotypes](https://doi.org/10.1126/science.abk0639), Science 376:eabk0639, 2022. Data archive:
[Zenodo record 6522639](https://zenodo.org/records/6522639), DOI
[10.5061/dryad.g4f4qrfr0](https://doi.org/10.5061/dryad.g4f4qrfr0). Source ID **S414**, first
entered by open PR #115. If #115 is not merged first, this PR repeats S414's ledger row word for word;
the maintainer keeps one copy. No new source ID; the reserved S423 to S425 stay unused.

| File | Bytes | Digest |
| --- | --- | --- |
| `DarwinsArk.zip` | 44,707,720 | MD5 `e9dc33d2f6134d1d3a2a84bbac959c2d` (matches Zenodo), SHA-256 `560fc0243b34a0454a967ea01f428bc7cc6355db6bf498161f1511470d90e27f` |
| member `DarwinsArk_20191115_answers.csv` | 104,537,423 | SHA-256 `af26b5858dd8e5d6527b3d7ff12fca32ddd417905f0bc938aa7deaa157abb72f` |
| member `DarwinsArk_20191115_questions.csv` | 30,648 | SHA-256 `a9392e8120a1955d9dcdce838c1558d26a21c6ea6bebd83cadfd1b56cb3e1168` |
| member `DarwinsArk_20191115_breedcalls.csv` | 793,747 | SHA-256 `57ef4fba71e7da49f0fe4357f6c47c0eba5a1c5143cc773036a9662e95723fb2` |
| member `DarwinsArk_20191115_kinship.csv` | 46,310,692 | SHA-256 `535293ccc2ea44d705dc776418e68cc6b545f5a6791b87310cda9a49a53818a0` |
| member `DarwinsArk_20191115_dogs.csv` | 4,139,906 | SHA-256 `5902b3f29eaf8e70818f98b6f9e7405172f412096657a5313dfe3cb6b2aa13bd` |

Digests as pinned by #115; the harness checks them before reading. Members are read inside the zip;
nothing is extracted. `GeneticData.zip` is not fetched.

**Terms.** The Zenodo API licence field reads `cc-zero` (checked 2026-12-23 for #115); the Dryad copy
is CC0 1.0. CC0 allows analysis and publication of derived aggregates without conditions. Credit is
given anyway. The data are the authors' own owner survey and genotyping, with no audio or media.
**Changes:** answers coded 0 to 4, ancestry summed over frozen breed sets, relatives removed, reduced
to rank correlations, shares, counts and intervals.

## Inputs

- `breedcalls.csv`: `dog`, `breed`, `pct` (all rows).
- `questions.csv`: `id`, `string`, `options` for items 17 and 64.
- `answers.csv`: `dog`, `question`, `answer`, `option`, `time`, `age_years`, for items 17 and 64
  only. Q17 is kept for every genotyped dog: the admixed dogs' Q17 rows (already read by #115) are
  needed only to rebuild #115's 1,037 kept dogs. Q64 is kept for near-purebred dogs only. `ans.norm`
  is not used.
- `kinship.csv`: `dog1`, `dog2`, `kinship` (KING-robust), for pairs of genotyped dogs with a Q17
  answer.
- `dogs.csv`: `id`, `sex`, and, for the owner-label control only, `breed1`, `breed2` and
  `owner_breed`, reduced in memory to one yes/no flag per dog.

**Not opened:** `_LMER_models.csv`, `_anova.csv`, `_survey_permutations.csv`, `_factor_scores.csv`,
`_factors.csv`, `_heritability.csv`, the website files, the GWAS and MAGMA files, and every other
member. No other `dogs.csv` column is used.

## Labels and meaning

| Item | Text (questions.csv) | Scale | Role |
| --- | --- | --- | --- |
| Q17 | "DOG howls" | Never, Rarely, Sometimes, Often, Always | primary outcome |
| Q64 | "DOG turns in circles before pooping" | same | non-vocal control |

The `answer` column holds the option's position, 0 to 4; `option` holds its text. A higher code means
the owner reports the behaviour more often. These are **owner reports of how often the dog does
something**. They are not recordings, not replies to howls, not a situation label and not an inferred
intent. Breed ancestry is the authors' supervised admixture estimate against their 101-breed reference
panel; it is metadata about the dog's genome, not a behaviour. The owner breed fields are what the
owner believes or was told about the dog; they are not ancestry.

## Breed sets (frozen)

Exact panel names, all checked present in `breedcalls.csv` by #115:

- **Northern spitz (S):** `siberian husky`, `alaskan malamute`.
- **Scent hound (H):** `beagle`, `bloodhound`, `basset hound`.
- **Ancient without chow chow (A′),** for the secondary: `akita`, `alaskan malamute`, `basenji`,
  `shar pei`, `shiba inu`, `siberian husky`, `samoyed`, `afghan hound`, `saluki` (#115's ancient set
  minus `chow chow`).

A dog's S is its summed `pct` over the spitz set; H and A′ the same over theirs. A breed with no row for
a dog counts as 0. A **carrier** of a set has a sum of 0.05 or more (#115's cut).

## Eligibility

1. **Near-purebred.** The dog has rows in `breedcalls.csv` and its largest single-breed `pct` is 0.45
   or more. The scout counted 1,084 such dogs (2,155 − 1,071).
2. **Answer.** The dog has at least one Q17 answer that is not `NA`. If it has several, the one with
   the earliest `time` (Unix seconds) is used; ties go to the first in file order (#115's rule). The
   same rule picks the Q64 answer.
3. **Relatives of #115's dogs.** #115's 1,037 kept dogs are rebuilt with #115's rule: largest `pct`
   below 0.45, a Q17 answer, pairs with KING ≥ 0.177 among those dogs, seeded greedy pruning with
   `numpy.random.default_rng(20261223)`. A dog from step 2 is dropped if its KING kinship with any of
   those 1,037 dogs is 0.177 or more.
4. **Relatives inside the set.** Among the dogs left, any pair with KING ≥ 0.177 is related. The
   sorted dog IDs are put in a random order with `numpy.random.default_rng(20261224)`. Walking that
   order, a dog is kept unless it is related to a dog already kept (#115's rule). Dogs absent from
   the kinship file cannot be checked; they are kept and counted.

Q64 uses the same kept dogs, restricted to those who answered it.

The harness **stops** without scoring if:

- the zip or a used member's SHA-256 differs from the pin, or a used header differs;
- `breedcalls.csv` does not hold 2,155 dogs and 101 breeds, a frozen breed is missing, a `pct` lies
  outside (0, 1], the admixed set is not 1,071 dogs or the near-purebred set is not 1,084 dogs;
- the text or options of Q17 or Q64 differ from the table above;
- a used answer's code is not 0 to 4, or its `option` text does not match the option at that
  position;
- a kinship value is not numeric or not finite;
- the rebuilt #115 set is not 1,037 dogs;
- fewer than 500 dogs are kept after step 4, or fewer than 15 kept dogs carry S or fewer than 15
  carry H. (Then the question is not testable here, and the record says so.)

## Method

**Primary.** Spearman rho_S between the Q17 code and S over the kept dogs (average ranks for ties,
then the Pearson correlation of the ranks). rho_H the same with H. D = rho_S − rho_H.

**Interval.** Dog bootstrap: 10,000 resamples of the kept dogs with replacement,
`numpy.random.default_rng(20261224)`. Each resample re-ranks and computes rho_S, rho_H and D on the
same dogs (paired). 95% percentile interval.

**Permutation p.** Q17 codes shuffled across dogs, 10,000 shuffles, a fresh generator with the same
seed. Two-sided p = (1 + hits) / (1 + 10,000), where a hit is |rho\*| ≥ |rho| − 1e-12. For rho_S and
rho_H with the same shuffles. The p values are reported; the verdict uses the intervals.

**Reach.** With about 1,000 dogs the half-width of a rho interval near 0 is about 0.06, and D's about
0.08 to 0.09. Most dogs carry neither set, so both rhos are capped well below 1.

**Known weakness of D, stated before scoring.** With a mostly-zero exposure, a Spearman rho scales
with how many dogs carry the set as well as with how much carriers differ. The scout counted about 43
S carriers and 92 H carriers before the relatives and answer steps. At the same per-dog difference,
rho_H can then be larger than rho_S. D is kept as the primary because #115 froze it. A secondary
head-to-head comparison of carriers (below) does not depend on how many dogs carry each set, and the
[decision rule](#decision-rule) uses it to qualify a decisive D.

## Decision rule

Frozen before scoring. Primary only. Checked in this order:

1. **Contradicted** (hound over spitz) if the upper end of D's interval is below 0. This would
   contradict the wolf-likeness account as an account of everyday howling in near-purebred dogs.
2. **Consistent with S75's direction** (supported within scope) if the lower end of D's interval is
   above 0 **and** the lower end of rho_S's interval is above 0. (The spitz link must itself be
   positive; this narrows the outline's rule, which used D alone.)
3. **Inconclusive** otherwise.

Qualifiers, frozen now; they do not change the verdict word but must be stated with it:

- **Carrier share.** If the verdict is 1 or 2 but the head-to-head share (Secondary 2) has an interval
  that includes 0.5, the record says the D result may reflect how many dogs carry each set rather than
  how much more carriers howl.
- **Response style.** If Q64's interval for rho_S, rho_H or D excludes 0 with the same sign as Q17's
  point estimate, the record flags owner response style or a broad breed difference as a rival for
  that part of the Q17 result.
- **Owner label.** See Control 2. If D's interval excludes 0, the difference "survives the owner-label
  exclusion" only if that control is testable and its D interval excludes 0 with the same sign.
  Otherwise the record says it does not survive or could not be tested.

## Secondaries

They cannot change the verdict. Holm-adjusted together with the control p values listed under
[Controls](#controls).

1. **Ancient set without chow chow (frozen in #115):** rho_A′ with intervals and permutation p, and
   D′ = rho_A′ − rho_H with intervals.
2. **Carriers head to head.** S-only carriers (S ≥ 0.05 and H < 0.05) against H-only carriers
   (H ≥ 0.05 and S < 0.05): the share P(S-only dog has the higher Q17 code) + 0.5 P(tie), with a 95%
   bootstrap interval that resamples each group separately (10,000 draws, same seed), and a two-sided
   Mann-Whitney U p (scipy, asymptotic with tie correction). Also each group against dogs that carry
   neither set (both sums below 0.05): the same share and p. Dogs carrying both sets are counted and
   left out of this secondary.

## Controls

1. **Non-vocal item Q64** ("turns in circles before pooping"), same estimator: rho_S, rho_H, D with
   intervals; permutation p for rho_S and rho_H (in the Holm family). Also, on dogs that answered both
   items, the paired differences rho_S(Q17) − rho_S(Q64) and rho_H(Q17) − rho_H(Q64), with one
   bootstrap over dogs shared by both items.
2. **Owner-label exclusion (frozen in #115's record).** A kept dog is excluded if any of `breed1`,
   `breed2` or `owner_breed` contains, case-insensitively, one of the 13 frozen panel names (`akita`,
   `alaskan malamute`, `basenji`, `chow chow`, `shar pei`, `shiba inu`, `siberian husky`, `samoyed`,
   `afghan hound`, `saluki`, `beagle`, `bloodhound`, `basset hound`) or `hound`, `beagle`, `basset`,
   `husky` or `malamute`. Fields are read in memory only. Before any answer is read, the harness's
   count mode reports, for the 1,084 near-purebred dogs, how many S and H carriers remain after the
   exclusion; that count is committed with the harness. The control is a **test** only if at least
   15 S carriers and at least 15 H carriers remain among the kept dogs after the exclusion. Then
   rho_S, rho_H and D with intervals and permutation p (in the Holm family). Otherwise the record says
   "not testable" and gives the counts; the estimates are printed under a descriptive key and not
   interpreted.
3. **Leave one breed out:** rho_S with only husky and with only malamute; rho_H without each hound
   breed in turn.
4. **Relatives draws:** step 4 repeated with 20 other seeds (20261225 to 20261244). Range of kept
   count, rho_S, rho_H and D.
5. **No pruning inside the set:** all dogs after step 3, with intervals.
6. **Dogs absent from the kinship file removed:** the primary on kept dogs that appear in the kinship
   file, with intervals.
7. **Synthetic recovery** in `tests/`: a planted S link gives "consistent with S75's direction", a
   planted H link gives "contradicted", no link gives "inconclusive"; the head-to-head share matches a
   brute-force count; the owner-label matcher follows the frozen rule; the loader stops on a
   mismatched option text.

**Descriptive.** Q17 counts per level; repeat answers; sex counts; median age at the Q17 answer;
Spearman rho between S and H; carriers of S and H at 0.05 and at 0.45; dogs dropped as relatives of
#115's dogs and related pairs inside the set; kept dogs whose largest breed is each of the five S and
H breeds; mean Q17 code of S-only, H-only, both and neither dogs.

Anything chosen after seeing results goes into a separate exploratory output with that label.

## Forecast

From the paper's breed-level report (below), both links should be positive. Forecast: rho_S between
+0.05 and +0.20, rho_H between +0.10 and +0.25, D between −0.15 and +0.05. Most likely verdict:
inconclusive; next most likely: contradicted, through carrier share as much as per-dog howling. The
head-to-head share should lie near 0.5 (0.40 to 0.60). Q64 near 0. The owner-label control is probably
not testable, because owners name the breeds of near-purebred dogs.

## Rivals

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Wolf-likeness (S75): northern spitz ancestry raises howling | D > 0, rho_S > 0 | Primary |
| Scent-hound ancestry (baying hounds) explains howling | D < 0 | Primary |
| More dogs carry H than S, so rho_H wins on prevalence | D < 0 but head-to-head share near 0.5 | Secondary 2, carrier-share qualifier |
| Owner response style or broad breed differences in answering | similar links on Q64 | Control 1 |
| Owners who know their dog is a husky or hound report more howling | links vanish after owner-label exclusion | Control 2, if testable |
| One breed carries the link | a large move when it is left out | Control 3 |
| Relatives inflate the sample | estimates move under other pruning draws, none, or without dogs missing from kinship | Controls 4 to 6 |
| Hound ancestry absent from the panel (coonhounds, foxhounds) is called as beagle, bloodhound or basset | blurs H | **Not ruled out** |
| Breed is confounded with owner type, region and household | any link | **Not ruled out**; no model is fitted |

## Privacy and public outputs

`dogs.csv` holds owner-provided, zip-derived region and urbanity and owner breed text. The harness
keeps only `id`, `sex` and one owner-label flag per dog in memory; `region`, `environ`, `origin` and
the breed text never enter an output. Dog IDs, kinship pairs and per-dog rows stay in memory and never
reach Git or reports. Public output: original code, counts, rank correlations, shares, intervals and p
values, and breed names from the reference panel.

## Pre-scoring count (harness commit, before any answer was read)

Added with the harness; the plan above is unchanged. `--count` mode read only `breedcalls.csv` and
the owner-label flag from `dogs.csv`; it opened no answer and no kinship value. Output:
[count JSON](2026-12-24-t53-darwins-ark-purebred-howl-count.json).

- 1,084 near-purebred dogs; 134 have an owner breed field that matches the frozen rule.
- Before the exclusion: S carriers 43 (28 at 0.45 or more), H carriers 92 (46 at 0.45 or more), as
  the scout counted.
- After the exclusion: 950 dogs; S carriers **16** (2 at 0.45 or more), H carriers 42 (3 at 0.45 or
  more).

So the owner-label control is at the edge of the frozen 15-carrier bar before relatives and dogs
without a Q17 answer are removed. It may well end up not testable. The bar stays at 15.

## Data already inspected before this commit

- **This agent** opened no member of the zip before this commit. It read #115's run record and
  harness on branch `loop-t53-darwins-ark-howl-ancestry` (results for the 1,037 admixed dogs only).
- **The cycle 13 scout** read only `breedcalls.csv`: 2,155 genotyped dogs, 1,084 with largest
  ancestry 0.45 or more. Among those, S carriers number 43 at 0.05 or more (28 at 0.45 or more) and H
  carriers 92 at 0.05 or more (46 at 0.45 or more), before removing relatives and dogs without a Q17
  answer. The scout read no answers, no owner fields and no kinship values.
- **#115** read Q17, Q18, Q19, Q20 and Q64 answers and ancestry for its admixed dogs only (largest
  ancestry under 0.45). By its record its harness did not read `dogs.csv` breed fields; its
  independent checker read them in memory for an exploratory look at those admixed dogs only.
- **Not read by anyone in this loop, by the records:** any Q17 or Q64 answer of the near-purebred
  dogs, their owner breed fields, and their kinship values.
- **Published results already known, so part of the answer is foreseeable:** the paper and press
  report that, among purebred dogs, owners of beagles, bloodhounds and siberian huskies report more
  howling, and Labrador owners the least. That breed-level analysis used owner-reported breeds of
  many more dogs and likely overlaps these genotyped dogs. It does not give the spitz-versus-hound
  difference tested here, nor the owner-label control.

## Independence

These are new dogs: the near-purebred half that #115 excluded, under a design #115 froze before
their answers were read. It is not a reanalysis of #115's admixed dogs; relatives (KING ≥ 0.177) of
those dogs are removed. A Q18 woo-woo bark test on these dogs was rejected because #115 already
read Q18 in its own dogs. #53's S75 table stays blocked. No other PR or branch uses Darwin's Ark
(`gh pr list --state all --limit 300` and `git ls-remote --heads origin`, 2026-12-24). It does not
touch D01, #41, B01, T-110, T-112 or the blocked drafts #26, #33, #52, #54, #60, #74 and #84.

## Limits stated before scoring

- Owner reports of howling frequency, not recordings and not replies to howls. Nothing here says what
  a howl means.
- In near-purebred dogs, ancestry, breed label and owner belief go together. Without a testable
  owner-label control, the test cannot separate them.
- S75 measured howl replies to played wolf howls in the lab; this measures everyday howling frequency.
- No owner or household ID is released. Unrelated dogs of one owner share a respondent.
- Ancestry is inferred against a 101-breed panel with a 1% floor.
- Nothing is adjusted for age, sex or size, because no model is fitted.
- Evidence strength is capped at weak to moderate for any verdict: owner reports, and breed and owner
  belief are confounded.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-53; parent
  [#115](https://github.com/lazarevtill/pets2human/pull/115) (its frozen next test) and
  [#53](https://github.com/lazarevtill/pets2human/pull/53); plan commit: this commit; PR to follow.
- Track owner / data steward / analyst / checker: @lazarevtill accountable. Claude Code (Opus 5.5) is
  the track owner's agent, data steward, analyst and first self-check (role overlap stated). An
  independent checker agent replays afterwards.
- Output from each role and unresolved responsibility: steward: S414 pins reused from #115, CC0 basis
  recorded, owner fields used only as an in-memory flag. Analyst: pending.
- Independent replay or self-check; separate fresh-data replication if any: pending.
- Links to contribution log, source-use row and proposed discovery impact: added with the result.
