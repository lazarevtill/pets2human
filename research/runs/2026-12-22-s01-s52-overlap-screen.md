# Run: do DogSpeak and CATVD share recordings? A metadata-only ordered-duration screen

- Status: **inconclusive** under the frozen rule (plan frozen in `a454259`, scored once at `2f51536`):
  no same-breed pair was flagged, but the longest same-breed run, 7, is above the rule's limit of 5
- Species and scope: dogs; DogSpeak (S01) and the Canine Age Transition Vocalization Dataset (S52,
  "CATVD"); metadata and file sizes only, no audio. Breed is dataset metadata, not situation or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
  acts as track owner, data steward and analyst; independent checker not yet assigned (after scoring, a
  second Claude agent checked the head, not blind; see [Handoffs](#handoffs-and-track-record))
- Date: 2026-12-22. Runtime: Python 3.13, NumPy and the standard library
- Command (fixed before scoring): `python -I -m experiments.s01_s52_overlap S01_DIR S52_DIR` from the repository root
  (note added with the results, after scoring: it cannot import the repository under `-I`; the run used
  `python -I experiments/s01_s52_overlap.py`, see [Deviations](#deviations))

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

## Results, 2026-12-22 (scored once at `2f51536`)

**Verdict: inconclusive under the frozen rule.** No same-breed test came near the threshold. The smallest
family-wise p was 0.79, and no pair shared even one run of 8 durations. But the longest same-breed run
was 7 durations, and "no ordered overlap found" required at most 5. **0 of 104** CATVD dogs (Wilson 95%
interval 0% to 3.6%) and **0 of 156** DogSpeak dogs (0% to 2.4%) appeared in a flagged test.

**Grid check.** CATVD barkseq durations: 99.77% on the 16 ms grid, compared. CATVD bark units: 27.05%,
**not compared** under the stop rule. DogSpeak: 99.47% (descriptive). Only one CATVD sequence was
compared, so under the frozen rule the family is T = 3,279 tests, not 6,558.

| Barkseq durations, release order | Same breed (decides) | Different-breed control |
| --- | --- | --- |
| Tests (pairs) | 3,279 | 16,221 |
| Longest run | 7 (4 tests) | 9 (3 tests) |
| Distinct values in one longest run | 3 | 2 |
| Tests with a run of 6 or more | 26 (0.79%) | 143 (0.88%) |
| Tests with a run of 5 or more | 163 (5.0%) | 708 (4.4%) |
| Tests sharing an 8-gram | 0 | 8 (at most 3 in one test) |
| Tests with family-wise p < 0.05 | 0 | 0 |
| Smallest family-wise p | 0.79 | 0.065 |
| DogSpeak dogs in a flagged test | 0 of 156 (0% to 2.4%) | 0 of 156 (0% to 2.4%) |
| CATVD dogs in a flagged test | 0 of 104 (0% to 3.6%) | 0 of 125 (0% to 3.0%) |

Same-breed tests by run length (0 to 7): 65, 519, 1,080, 986, 466, 137, 22, 4. By breed, the longest
run was 7 for chihuahua, German shepherd and shiba inu, and 6 for husky and pitbull. No breed had a
flagged test. All numbers are in the [JSON record](2026-12-22-s01-s52-overlap-screen.json).

**Controls and checks.**

- *Monte Carlo null.* Five tests had the floor p of 1/1,001 because none of the 1,000 shuffles reached
  their run. As the deviation note predicted, Bonferroni over 3,279 tests cannot take such a p below 1.
- *Null bound validity, summed.* The harness ran this version, not the plan's per-test count (see
  [Deviation 4](#deviations)). For k = 1 to 6, the shuffles that reached a run of k, summed over tests,
  never exceeded the summed bound. Examples: k = 5, 53,404 against 78,812; k = 6, 3,765 against 5,669.
- *Null bound validity, per test, as the plan froze it (added after scoring, 2026-12-22 cleanup).* On the
  same seeded shuffles, the tests whose Monte Carlo tail exceeds the bound by more than three standard
  errors (sqrt(bound × (1 − bound) / 1,000)) number 0, 0, 1, 6, 18 and 18 of 3,279 for k = 1 to 6. Shuffle
  noise alone would give about 0, 0.5, 3.3, 11.2, 25.6 and 30.6 if the bound were exact, so neither version
  shows the bound below the shuffles. Neither enters the verdict.
- *Different-breed control.* These pairs should share no recordings if breed labels agree. Their observed
  rate of runs of 6 or more was similar to that of same-breed pairs (0.88% against 0.79%), and their
  longest run (9) was longer.
- *Order check.* Within a barkseq, bark-unit numbers follow start times in 97.0% of consecutive steps.
  Nothing in either release shows whether barkseq numbers or DogSpeak file numbers follow recording time.

**Exploratory, after the verdict was known** (not part of the rule; numbers in the JSON record):

- *More long runs than shuffles in same-breed pairs, and similar observed rates between breeds.*
  Same-breed tests with a run of 6 or more: 26 observed, 3.8 expected under the shuffles. With a run of 5
  or more: 163 against 53.4. With 4 or more: 629 against 427. Shuffle expectations were computed only for
  same-breed pairs. Different-breed pairs show similar observed rates (6 or more: 0.88% against 0.79%;
  5 or more: 4.4% against 5.0%), so the excess is not breed-specific, but its size in that family is not
  known. A likely explanation is order structure that both releases have, such as neighbouring clips of
  similar length; shared same-breed recordings would not explain similar rates between breeds. So the
  shuffle null understates chance runs. Nothing was flagged, so the verdict does not change, but a
  positive result would have had to beat this control. These two blocks of the JSON are arithmetic on
  frozen fields (cumulative run histograms, and summed shuffles divided by 1,000); a unit test checks them.
- *Reach.* [`s01_s52_overlap_reach.py`](../../experiments/s01_s52_overlap_reach.py) asks how long a shared
  ordered stretch must be to be flagged under the frozen bound. In 2,471 of 3,279 same-breed pairs, a
  stretch of 10 barkseqs would have been flagged; among the flaggable pairs, the longest needed was 15.
  732 pairs could not be flagged at any length, 730 of them because one dog has fewer than 10 clips or barkseqs.

**What this shows.** No DogSpeak dog shares an ordered stretch of 8 or more barkseq durations with a
CATVD dog of the same breed. Shorter shared runs (up to 7 within breeds, up to 9 between breeds) occur at
similar observed rates within and between breeds, so they are not breed-specific. Same-breed runs are
more common than the shuffle null predicts (see the exploratory note), so they do not fit that null. Both
releases place nearly all clip lengths on a 256-sample grid (99.5% and 99.8%), consistent with a cutting
step the two releases share. Bark units are not on that grid.

**What it does not show.** It does not show that the releases share no dogs or recordings, and
the evidence is asymmetric. Overlap would be missed in these cases:

- either release's numbering does not follow recording order;
- clips were recut, trimmed or padded differently, since a 16 ms change breaks a run;
- the shared dogs are among those with fewer than 10 clips or barkseqs;
- DogSpeak clips correspond to CATVD bark units, which were not compared;
- breed labels differ between the releases.

The CATVD card's warning still stands, so do not pool the two releases in one evaluation without an
audio-level check.

### Deviations

1. *Invocation, before scoring.* `python -I -m experiments.s01_s52_overlap` cannot import the repository,
   because isolated mode leaves the working directory off the import path. The run used
   `python -I experiments/s01_s52_overlap.py`, which runs the same code (commit `2f51536`, before scoring).
2. *One CATVD sequence.* The frozen grid rule removed the bark-unit sequence. The rule says what happens
   then, so this is reported here, not changed.
3. *After scoring.* The reach script and the comparisons with shuffles and between families are exploratory.
4. *Null-validity check, found by the checker after scoring (2026-12-22).* The plan froze a per-test count:
   tests (k = 1 to 6) where the Monte Carlo tail exceeds the bound by more than three standard errors. The
   scored harness instead summed shuffle hits and bounds over tests, and the first records said only that
   "the null bound held". The per-test count was added after scoring by
   [`s01_s52_overlap_nullcheck.py`](../../experiments/s01_s52_overlap_nullcheck.py), which replays the same
   seeded shuffles and asserts that their sums match the committed JSON. The plan names no standard error;
   the script uses the one an exact bound implies. Both results are under Controls and checks. Neither
   enters the verdict, which did not change.

### Reproduce

```sh
# S01: metadata.csv and files.csv (the published listing), as in T-6; reads no audio
python3 -m experiments.dogspeak_split_audit copies S01_DIR
# S52: the metadata table only, into a new empty folder
mkdir S52_DIR && curl -L -o S52_DIR/barkunit_metadata.tsv \
  https://huggingface.co/datasets/ArlingtonCL2/Canine-Age-Transition-Vocalization-Dataset/resolve/39195df8ac43a69aa741e8b05d94c1449f5ab325/barkunit_metadata.tsv
shasum -a 256 S52_DIR/barkunit_metadata.tsv   # 5ca7ff2e0f88a7b4de5c6c6703526a5cdea46b4bdac115520517bfd85a98e4bb
python -I experiments/s01_s52_overlap.py S01_DIR S52_DIR PRIVATE_DIR   # frozen screen
python -I experiments/s01_s52_overlap_reach.py S01_DIR S52_DIR         # exploratory reach
python -I experiments/s01_s52_overlap_nullcheck.py S01_DIR S52_DIR     # per-test null check, after scoring (needs SciPy)
python -m unittest tests.test_s01_s52_overlap                          # synthetic checks
```

Python 3.13.13, NumPy 2.3.5, one process: 82 CPU seconds (about 3 minutes of wall time on a shared
machine). The harness exits if a digest differs. `PRIVATE_DIR` receives the list of flagged tests,
which here holds only its header.

### Sources and permission

- **S01 DogSpeak**, by Hridayesh Lekhak, Theron S. Wang, Tuan M. Dang and Kenny Q. Zhu. [Release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset)
  at `34c9047`, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), paper [S12](https://doi.org/10.1145/3746027.3758298).
  Used under the [S01 conditions](../../SOURCES.md#s01-dogspeak-reuse): `metadata.csv` and the published file
  listing (names, sizes and checksums of all 77,202 clips). No audio was opened. Changes: file sizes
  were turned into durations and compared in release order.
- **S52 CATVD**, by Hridayesh Lekhak, Tuan M. Dang, Theron S. Wang and Kenny Q. Zhu, released by ArlingtonCL2.
  [Release](https://huggingface.co/datasets/ArlingtonCL2/Canine-Age-Transition-Vocalization-Dataset) at
  `39195df8ac43a69aa741e8b05d94c1449f5ab325`, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
  as the card states, paper [10.1145/3746027.3758175](https://doi.org/10.1145/3746027.3758175). Only
  `barkunit_metadata.tsv` was downloaded, into a new folder outside Git. Columns used: dog, breed, barkseq
  and bark-unit numbers, the two durations, and unit start times for the order check. No audio shard was
  fetched. Changes: durations were rounded to 16 ms and compared in release order.
- **Basis and actions.** Both licenses allow this non-commercial analysis with credit. Only aggregate counts
  and original code are published, so no adapted material is shared and ShareAlike does not apply.
- **Not published.** No dog ID, video ID, file name, duration list or per-pair table. The private list of
  flagged tests, which is empty, stays outside Git.
- **Open gap.** Both releases come from web videos (YouTube and TikTok for DogSpeak, YouTube for CATVD).
  Neither documents permission from the video owners. This run used no audio from either.

### One next discriminating test

Run an order-free audio match. Fetch CATVD's barkseq shard (2.45 GB), which would first need an owner
decision on S52 audio like [the S01 one](../../SOURCES.md#s01-dogspeak-reuse). Hash the PCM and compare
spectral fingerprints with the 3,344 DogSpeak clips already downloaded, using same-breed pairs as the test
and different-breed pairs as the control. A match there would show that this screen missed overlap
because of order or cutting. No match across the sampled dogs would bound the overlap among them.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit and PR: T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6)
  and the [T-19 audit](2026-12-21-dog-source-audit.md). Plan commit `a454259`; harness `2f51536`, scored once;
  [PR #67](https://github.com/lazarevtill/pets2human/pull/67)
- Track owner / data steward / analyst / checker: @lazarevtill is accountable. Claude Code (Opus 5.5) filled
  the owner, data steward and analyst roles in one session. Checker: a second Claude agent (Opus 5.5)
  checked head `e9aefd2` on 2026-12-22, not blind (it read the PR): pass with minor issues
- Output from each role and unresolved responsibility: steward, source terms, digests, eligibility and
  privacy; analyst, the harness, one scoring run and the exploratory reach; checker, the replay and recount
  below. Unresolved: a blind recount by someone who has not read the PR, and the audio-level test, which
  needs an owner decision
- Independent replay or self-check: synthetic tests check hashed runs against a direct search, the bound
  against shuffled frequencies, and the bitmask null against the direct search; a planted 30-duration
  overlap is flagged and random data is not. On the real data, the summed shuffles stayed under the summed
  bound for k = 1 to 6. The checker reran the frozen screen at `e9aefd2` (every field matched the committed
  result except CPU time, 84.0 against 81.9 s) and the reach script (exact match), and wrote its own recount
  with separate loaders, exact window matching and a pure-Python bound. The recount reproduced the grid
  shares, both run histograms, the longest runs (7 and 9), the smallest family-wise p (0.79 and 0.065), no
  flagged test in either family, and the 8-gram counts. It also ran the plan's per-test null check, which
  the harness had skipped, and found minor wording issues. Fixed in the 2026-12-22 cleanup: Deviation 4 and
  the per-test check, now reproduced by a committed script; "the same excess at the same rates" and "fits
  chance" corrected to similar observed rates that are not breed-specific; the T-6 open-track row now links
  this PR; a unit test reproduces the JSON's two derived exploratory blocks; the plan's invocation note is
  marked as added after scoring. Not checked: whether scoring happened only once (commit times only), and
  whether the S52 card still states CC BY-NC-SA 4.0
- Links: [LOG.md](../../LOG.md) row, [SOURCES.md](../../SOURCES.md#use-log) use row, and [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md)
  (no discovery changed)
