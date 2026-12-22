# Run: do DogSpeak and CATVD share recordings? A metadata-only ordered-duration screen

- Status: **proposed**. Plan frozen in this commit, before any duration was compared across the two releases
- Species and scope: dogs; DogSpeak (S01) and the Canine Age Transition Vocalization Dataset (S52,
  "CATVD"); metadata and file sizes only, no audio. Breed is dataset metadata, not situation or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  acts as track owner, data steward and analyst; independent checker not yet assigned
- Date: 2026-12-22. Runtime: Python 3.13, NumPy and the standard library
- Command (fixed before scoring): `python -I -m experiments.s01_s52_overlap S01_DIR S52_DIR` from the repository root

## Question

Do the two releases from the same lab contain the same recordings? The CATVD card says "some
individual dogs may overlap" with DogSpeak and asks users to check, but it removed the original video
IDs, and the [T-19 audit](2026-12-21-dog-source-audit.md) left "overlap with S01 unknown". If clips are
shared, any test that trains on one release and scores dogs of the other leaks dogs across the split.

**Claim under test.** For at least one pair of a DogSpeak dog and a CATVD dog of the same breed, the
two release-ordered sequences of clip durations share a run of consecutive equal durations that is too
long to arise by chance. Such a run is what shared recordings, released in the same order, would leave.

This is a screen of ordered metadata. It cannot show that two dogs are the same animal, and its
evidence is asymmetric: a negative result cannot exclude overlap under different cutting, denoising or
ordering.

## Competing explanations and what each predicts

| Explanation | Same-breed pairs | Different-breed pairs |
| --- | --- | --- |
| Shared recordings in the same order | at least one long run (10 or more) beyond chance | none, unless breed labels differ between releases |
| Shared cutting pipeline, frequent or capped durations | long runs of common values | the same long runs |
| Shared dogs, but recut, denoised or reordered | no long runs (false negative) | none |
| Breed labels differ between releases for shared dogs | fewer runs | long runs |
| No shared recordings | runs of chance length only | runs of chance length only |

## Data and terms

- **S01 DogSpeak**, Lekhak, Wang, Dang and Zhu, [authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset),
  revision `34c9047dcff6744700ce772d6acb313884ba8b14`. `metadata.csv` SHA-256
  `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05`; the published file listing
  (`files.csv`: name, SHA-256 and size of all 77,202 clips) must match T-6's pinned digest
  `1de2d72c…` (rows sorted and tab-joined, as in [`dogspeak_split_audit`](../../experiments/dogspeak_split_audit.py)).
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), used under the
  [S01 conditions](../../SOURCES.md#s01-dogspeak-reuse). Paper: [S12](https://doi.org/10.1145/3746027.3758298).
- **S52 CATVD**, Lekhak, Dang, Wang and Zhu, released by ArlingtonCL2,
  [dataset](https://huggingface.co/datasets/ArlingtonCL2/Canine-Age-Transition-Vocalization-Dataset)
  at revision `39195df8ac43a69aa741e8b05d94c1449f5ab325`, paper [10.1145/3746027.3758175](https://doi.org/10.1145/3746027.3758175).
  Only `barkunit_metadata.tsv` (30,919,547 bytes, SHA-256
  `5ca7ff2e0f88a7b4de5c6c6703526a5cdea46b4bdac115520517bfd85a98e4bb`, equal to the published LFS
  object ID) is used. The card states [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
  Columns read: `dog_id`, `breed`, `barkseq_id`, `bark_unit_id`, `barkseq_duration_seconds`,
  `barkunit_duration_seconds`, and `sub_bark_start_seconds` for one order check. No audio shard is fetched.
- **Basis.** Non-commercial local analysis of published metadata, with credit; only aggregate counts and
  original code are published, so no adapted material is shared and ShareAlike is not triggered.
  **Open gap for both releases:** the clips come from web videos, and neither release documents
  permission from the video owners.
- **Privacy.** No dog ID, video ID, file name, duration list or per-pair table is published. A private
  list of flagged pairs (if any) stays outside Git.

## Eligibility and sequences

- **S01.** Every clip of the listing with more than 44 bytes. Duration in samples = (bytes − 44) / 2 at
  16 kHz (mono 16-bit, as T-6 found for every clip it read). One sequence per dog (`dog_7a` and
  `dog_7b` are one dog, as in the metadata), ordered by the file number before the first underscore.
- **S52 barkseqs.** Rows deduplicated by `barkseq_id`; barkseqs without a duration are dropped. One
  sequence per dog, ordered by the barkseq number.
- **S52 bark units.** Every row; one sequence per dog, ordered by barkseq number, then bark-unit number.
- **Units.** Every duration is rounded half up to whole 16 ms units: floor(samples / 256 + 0.5) and
  floor(seconds / 0.016 + 0.5).
- **Breed map, frozen here.** husky = husky; shiba inu = shiba_inu; chihuahua = chihuahua; german
  shepherd = german_shepherd; pitbull = pitbull. CATVD's labrador has no DogSpeak counterpart.
- **Groups.** The unit is a pair (DogSpeak dog, CATVD dog). Same-breed pairs: 3,279
  (shiba inu 40 × 33, German shepherd 32 × 13, husky 31 × 11, pitbull 28 × 9, chihuahua 25 × 38),
  each tested on both CATVD sequences, so the family has **T = 6,558 tests**. No model is fitted and
  nothing is tuned, so there is no training or validation split.

## Grid check (stop rule, run before any comparison)

A CATVD duration is on the 16 ms grid if it lies within 0.5 ms of a multiple of 16 ms (a value spread
evenly would land there 6.25% of the time). If fewer than **90%** of a CATVD sequence's durations are
on the grid, that sequence is not compared and its tests leave the family; if both fail, the screen
stops and is reported as blocked. The DogSpeak share (within 8 samples of a multiple of 256) is reported
but does not stop anything.

## Statistics, frozen

For each same-breed pair and CATVD sequence:

1. **Longest common run L**: the most consecutive equal durations that occur in the same order in both
   sequences. Windows are compared by a 64-bit polynomial hash.
2. **Shared 8-grams**: the number of distinct runs of 8 consecutive durations present in both.
3. **Per-pair p (primary).** Under the null, the CATVD dog's order is a uniform random reordering of its
   own durations. The expected number of matching windows of length L is at most
   (m − L + 1) · Σ_i Π_t c(a_{i+t}) / (m − t), where a is the DogSpeak sequence, m the CATVD length and
   c(v) how often value v occurs in the CATVD dog. By Markov's inequality this bounds the chance of a run
   of at least L, so p = min(1, bound). Family-wise p = min(1, T · p) (Bonferroni).
4. **Monte Carlo null.** 1,000 shuffles of order within each CATVD dog and sequence, from
   `numpy.random.default_rng([20261221, sequence, dog number])`, the same shuffles for every DogSpeak dog
   of the breed. Reported: Monte Carlo p = (1 + shuffles with run ≥ L) / 1,001, and a validity check
   counting tests (k = 1 to 6) where the Monte Carlo tail exceeds the bound by more than three standard errors.

**Deviation from the editor's specification, decided before scoring.** The specification asked for the
per-pair p to come from the 1,000 shuffles. The smallest such p is 1/1,001, so after Bonferroni over 6,558
tests no pair could reach the 0.001 or even the 0.05 family-wise level: "overlap indicated" would be
impossible and "no family-wise pass" automatic. The exact first-moment bound above, under the same
shuffle null, keeps the rule able to go either way. The shuffles are still run and reported.

## Decision rule and falsifier

- **Overlap indicated:** at least one same-breed test has L ≥ 10 and family-wise p < 0.001.
- **No ordered overlap found:** no same-breed test has family-wise p < 0.05, and the longest same-breed
  run is at most 5.
- **Inconclusive:** anything else.

The claim is falsified, within this screen's reach, by "no ordered overlap found". A positive result is
falsified by the different-breed control below showing the same long runs, which would point to the
cutting pipeline rather than shared recordings.

## Also reported (not part of the verdict)

- **Different-breed control.** The same statistics for every pair whose mapped breeds differ, including all
  CATVD labradors (16,221 pairs, family T counted separately). If it also gives runs of 10 or more with
  family-wise p < 0.001, an "overlap indicated" verdict is reported as "not breed-specific", with breed-label
  mismatch and pipeline artifacts named as rivals.
- Counts of same-breed pairs by L, pairs with any shared 8-gram, and the largest number of shared 8-grams.
- DogSpeak and CATVD dogs that appear in at least one test with family-wise p < 0.05, as counts with
  Wilson 95% intervals (the group-level uncertainty), and the distinct values in the longest run.
- CATVD order check: share of consecutive bark units within a barkseq whose number order agrees with
  their start times.
- Exclusions, grid shares and run time.

## Data already inspected, before this commit

- S01: both digests checked; 77,202 rows, 156 dogs, 5 breeds, dogs per breed, clips per dog (1, median
  84, 11,914), file numbers parse and are unique within each dog, five listed files are shorter than a
  WAV header. Earlier, T-6 read 2,520 clips and published aggregate durations and levels.
- S52: the table above was downloaded into a new empty folder and its digest checked; header, ID formats,
  79,142 rows, 125 dogs, 6 breeds, dogs per breed (pitbull 9, German shepherd 13, labrador 21, chihuahua
  38, shiba inu 33, husky 11), 55,718 barkseqs, 9,328 videos, each barkseq belongs to one dog and has one
  duration, 349 barkseqs (561 rows) lack a barkseq duration, bark units per dog (1, median 154, 9,853),
  barkseqs per dog (1, median 119, 7,777). T-19 had counted dogs per breed.
- Not looked at: any duration value, its distribution or grid share, the order check, or any comparison
  across the releases.

## Stop rules and budget

Stop if a digest differs, a duration cannot be parsed, or both CATVD sequences fail the grid check. One
process, under 15 minutes; scored once. Any later analysis is labelled exploratory.

## Results

Not yet scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit and PR: T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6)
  and the [T-19 audit](2026-12-21-dog-source-audit.md); plan commit and PR are recorded when opened
- Track owner / data steward / analyst / checker: @lazarevtill accountable; Claude Code (Opus 5.5) as owner,
  data steward and analyst in one session; checker pending
- Output from each role and unresolved responsibility: plan only; an independent recount is unassigned
- Independent replay or self-check: not yet
- Links to contribution log, source-use row and proposed discovery impact: added with the results
