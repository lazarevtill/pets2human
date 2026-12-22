# Run: do the Barkopedia dog sets reuse DogSpeak clips, and do their test splits hold dogs out?

- Status: **supported within scope** for reuse: 90.0% of breed clips are DogSpeak files. The frozen
  leakage rule says the breed split does not hold dogs out. Only one of 81 held-out dogs is confirmed
  in training (6 of 2,172 clips; 11 dogs and 123 of 2,180 clips if ambiguous sounds count). The effect
  on Barkopedia's score was not measured. The plan was frozen at `0bcf8bb` before any hash was
  compared; scored once. Wording fixed after an independent check (see the dated section below)
- Species and scope: dogs; three Barkopedia challenge sets (breed, age group, individual dog) against
  DogSpeak (S01) as the reference. Published file listings and label tables only, no audio. Breed,
  age group and dog number are dataset labels, not situation, meaning or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first checker. An independent checker agent replayed
  head `06ada74` and asked for wording fixes
- Date: 2026-12-22. Runtime: Python 3.13, standard library only
- Commands (fixed before scoring), from the repository root, with `DIR` outside Git:
  `python -m experiments.barkopedia_hash_audit fetch DIR`, then
  `python -m experiments.barkopedia_hash_audit audit DIR`. Added after scoring:
  `python -m experiments.barkopedia_hash_audit explore DIR` (exploratory) and
  `sh experiments/barkopedia_hash_audit_check.sh DIR` (second-route recount)

## Question

The Barkopedia challenge sets come from the same lab as DogSpeak. The breed card states 156 dogs of 5
breeds, the same counts as DogSpeak ([T-19](2026-12-21-dog-source-audit.md)). T-6 needs dogs from
another source. This audit asks two things, using only published SHA-256 values:

1. How many clips in the breed, age-group and individual sets are byte-identical to DogSpeak clips?
2. Do the breed set's held-out clips (validation and test folders) come from DogSpeak dogs that also
   have training clips? That is the random-split inflation [T-6](2026-12-21-dogspeak-split-inflation.md)
   measured. A split that holds dogs out gives 0.

## Competing explanations

| Explanation | Breed clips matched | Held-out dogs also in training |
| --- | --- | --- |
| The breed set re-releases DogSpeak files, split at random | most | many |
| It re-releases DogSpeak files, split by dog | most | none |
| Training from DogSpeak, held-out clips from new dogs | training only | not answerable |
| The same recordings, re-encoded or re-cut | under 1% | not answerable from hashes |
| Unrelated recordings | none | not answerable |

## Data and terms

- **S84 Barkopedia**, ArlingtonCL2, the Hugging Face organization that also publishes DogSpeak, [Barkopedia challenge](https://uta-acl2.github.io/barkopedia.html).
  Read on the Hugging Face API at pinned revisions. Each card states [MIT](https://opensource.org/license/mit).
  Listing digest: SHA-256 of the sorted rows (path, object ID, size), tab-joined with LF endings, as in
  [`dogspeak_split_audit`](../../experiments/dogspeak_split_audit.py).
  - [Breed](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia_DOG_BREED_CLASSIFICATION_DATASET/tree/34eccdb67e05f8499065d0ed19df78d1d0f3f696),
    revision `34eccdb67e05f8499065d0ed19df78d1d0f3f696`, 29,349 files, listing digest
    `9a9c484283854a85a246d0f5e17d5e09160482b730d002b69b5d6524b69df5ec`.
  - [Age group](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia_DOG_AGE_GROUP_CLASSIFICATION_DATASET/tree/091bac65fe8530e64b76cf5fa89890bd28360da7),
    revision `091bac65fe8530e64b76cf5fa89890bd28360da7`, 22,812 files, listing digest
    `3c90191119569c0f6fb8ce672d04751d5811de73163a86a27b4572d4daf33cc4`.
  - [Individual dog](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia_Individual_Dog_Recognition_Dataset/tree/b6682b12d582c3741907368a5c3ec46c1dee37d6),
    revision `b6682b12d582c3741907368a5c3ec46c1dee37d6`, 8,928 files, listing digest
    `189a99654ec40f017024158d5a9ef3062ebd0bcaec5650a3560fc766057d3747`.
  - `train_labels.csv` and `validation_labels.csv` of each set, checked against the Git object IDs in
    the pinned listings.
- **S01 DogSpeak**, Lekhak, Wang, Dang and Zhu, [authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset)
  at revision `34c9047dcff6744700ce772d6acb313884ba8b14`, paper [S12](https://doi.org/10.1145/3746027.3758298).
  `metadata.csv` SHA-256 `558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05` and the
  listing of all 77,202 clips, digest `1de2d72c…` pinned by T-6. Both matched on 2026-12-22. Card:
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Used under the
  [S01 conditions](../../SOURCES.md#s01-dogspeak-reuse). **Open gap:** the clips come from YouTube and
  TikTok channels, and the published sources do not document permission from the video owners.
- **Basis.** MIT allows this use of the Barkopedia listings and tables. S01 metadata and checksums are
  read as in T-6's release audit, non-commercially. No audio is fetched. Only counts and original code
  are published: no file name, hash, dog ID or per-dog table.
- **Possible conflict, to be reported.** If Barkopedia files are DogSpeak files, the same bytes carry
  MIT on one card and CC BY-NC-SA 4.0 on the other. Attribution is not permission. Any later audio use
  would then follow the stricter terms and the video-owner gap.

## Units and definitions

- **Clip.** A `.wav` under `train/`, `validation/` or `test/` in a pinned listing. Its split is the top
  folder. Its label is the subfolder name (train and validation only; test clips are unlabelled).
- **Held out.** The validation and test folders. Their counts match the card's public and private
  test parts (breed: 979 of 980 and 1,471 of 1,472).
- **Eligible.** The clip has a published LFS SHA-256 and at least 6,444 bytes: 0.2 s of 16 kHz, 16-bit
  mono after a 44-byte header, T-6's minimum. Shorter clips could match by chance, for example silence.
- **Reference.** Every DogSpeak clip with an LFS SHA-256, any size. Its dog, breed and sex come from the
  metadata by file name (`dog_7a` and `dog_7b` are `dog_7`, as in the metadata).
- **Matched.** An eligible clip whose SHA-256 equals that of at least one DogSpeak clip.
  **Uniquely mapped:** all DogSpeak clips with that SHA-256 belong to one dog. T-6 found a few sounds
  filed under several dogs; those are **ambiguous**.
- **Shared dog.** A DogSpeak dog with at least one uniquely mapped training clip and at least one
  uniquely mapped held-out clip in the same Barkopedia set.

## Primary counts (breed set)

- **M:** matched eligible breed clips, as a share of eligible breed clips, overall and by split.
- **D:** shared dogs. **H:** uniquely mapped held-out clips whose dog is a shared dog, as a number and
  as a share of uniquely mapped held-out clips. Reported for validation, test and both together.

No model is fitted and nothing is tuned, so there is no seed and no validation set. The held-out
folders are the reserved groups. Their DogSpeak mapping is computed once.

## Decision rule, fixed now

1. **M below 1%:** the breed set is byte-distinct from DogSpeak. Leakage is not answerable from
   hashes. Re-encoded copies are not excluded, so independence stays unresolved.
2. **M at least 1%, but under 1% of eligible held-out clips matched:** the breed set reuses DogSpeak,
   so it is not an independent second source. Leakage is not answerable for the held-out part.
3. **M at least 1% and D at least 1 (falsifier of a dog-held-out benchmark):** the breed benchmark
   does not hold dogs out. T-6's inflation applies, and Barkopedia cannot be an independent second
   source for T-6.
4. **M at least 1% and D = 0:** matched held-out clips come from dogs without matched training clips.
   The benchmark holds dogs out on the matched part. It still reuses DogSpeak, so it is not an
   independent second source.

**Control C1, which can downgrade the verdict.** Among uniquely mapped breed training and validation
clips, the share whose Barkopedia breed equals the DogSpeak breed. Genuine copies predict at least 99%.
Below 90%, either the matches or one set's labels are wrong, and rules 3 and 4 become **inconclusive**.

**Forecast.** Most breed clips match (90% or more), and many held-out dogs also have training clips.

## Secondary counts, reported whatever they show

- **Age group.** M, D and H as above, for each split. The card states "No overlap in users between
  training and test sets"; the matched part tests that claim. Its card also lists Labrador and other
  breeds that DogSpeak lacks, so a partial match is expected.
- **Individual dog.** M by split. Dog recognition keeps the same 60 dogs in every split by design, so
  shared dogs are expected and say nothing about leakage. **Control C2:** Barkopedia dog numbers whose
  uniquely mapped clips span more than one DogSpeak dog, and DogSpeak dogs spread over more than one
  Barkopedia number.
- **Control C3, inside each Barkopedia set, without DogSpeak.** SHA-256 values stored more than once;
  values filed under two or more labels (training and validation); values in both training and a
  held-out folder. Also eligible clips shared between the three Barkopedia sets.
- **Robustness C4,** which cannot change the verdict: (a) ambiguous clips counted under each of their
  dogs; (b) every non-empty clip, without the 0.2 s minimum; (c) shared dogs with at least 5 uniquely
  mapped clips on each side; (d) D and H by breed.
- **Not tested here.** Whether unmatched clips are re-encoded DogSpeak clips or come from S52 (CATVD).
  Batch work on S01 and S52 is in [PR #67](https://github.com/lazarevtill/pets2human/pull/67).

## Budget and stop

One audit run, seconds of CPU, about 300 API requests for the listings (already made). Then one recount
of the decisive numbers by a second route, shell tools on the saved listings, importing nothing from the
harness. The same agent writes it, so it is a self-check.

## Already inspected before freezing

- The three cards and commit histories at the pinned revisions. The age-group card claims no user
  overlap between training and test. The breed card names 156 dogs and 5 breeds and says labels were
  "manually verified". The individual card says test clips come from the same 60 dog numbers as training.
- The listings: files per folder, label subfolders, the 13 breed, 4 age and 4 individual files without
  LFS (9 of the breed ones are empty `.wav` files), and min, median and max file size. The breed set's
  sizes (0, 32,812 and 3,254,316 bytes) equal S01's. Files under 6,444 bytes: breed 1,240, age 1,422,
  individual 433.
- The label tables: columns, row counts, label counts. Every row matches a file in the subfolder of the
  same label. The breed validation table names its breed column `pred_dog_id`.
- The S01 metadata and listing digests (both matched T-6's pins). T-6's release audit.
- No hash was compared between sets or within a set, and no file name was joined across sets.

## Results, 2026-12-22

Scored once with the harness committed at `210cb22`, before scoring. 13 s on a shared laptop, Python
3.13.13, standard library only. Output: [aggregate JSON](2026-12-22-ext-barkopedia-hash-audit.json),
SHA-256 `4d82151a84db6e8046871d3f7a4b3582f9840f5c5c4212a734f78dd3ad3e9a5c`. After the exploratory
step was added, a rerun gave the same digest. That checks the code edit, not the data.

**Most Barkopedia breed clips are DogSpeak files.** 25,303 of 28,105 eligible breed clips (90.0%) have
the SHA-256 of a DogSpeak clip. All 23,987 labelled, uniquely mapped clips carry DogSpeak's breed (C1).
The held-out clips come from 81 DogSpeak dogs. One of them, a pitbull, also has training clips: 6 of
2,172 mapped held-out clips (0.28%).

Eligible clips that match DogSpeak, by split:

| Set | Train | Validation | Test | All |
| --- | --- | --- | --- | --- |
| Breed | 23,123 of 25,785 (89.7%) | 870 of 927 (93.9%) | 1,310 of 1,393 (94.0%) | 25,303 of 28,105 (90.0%) |
| Age group | 3,229 of 16,712 (19.3%) | 360 of 1,875 (19.2%) | 552 of 2,799 (19.7%) | 4,141 of 21,386 (19.4%) |
| Individual dog | 6,785 of 6,794 (99.9%) | 671 of 672 (99.9%) | 1,021 of 1,025 (99.6%) | 8,477 of 8,491 (99.8%) |

DogSpeak dogs behind the uniquely mapped clips (validation and test together as "held out"):

| Set | Dogs in training | Dogs held out | Shared dogs | Held-out clips of shared dogs |
| --- | --- | --- | --- | --- |
| Breed | 72 | 81 (validation 77, test 81) | 1 (validation 0, test 1) | 6 of 2,172 (0.28%) |
| Age group | 31 | 7 | 0 | 0 of 912 |
| Individual dog | 59 | 59 | 59 | 1,692 of 1,692, by design |

**Verdict under the frozen rule.** Breed: **rule 3**. M is 90.0%, D is 1 and C1 is 100%. By the letter,
the breed benchmark does not hold dogs out, and Barkopedia cannot be an independent second source for
T-6. The forecast was half wrong: most clips matched, but almost no held-out dog had matched training
clips.

**Reading, decided after seeing the counts.** Rule 3 was written with a random split in mind. On the
uniquely mapped part, this split is nearly dog-held-out: 80 of 81 held-out dogs have no training clip.
Counting ambiguous sounds under each of their dogs gives 11 shared dogs and 123 of 2,180 held-out clips
(C4a). There is too little confirmed overlap to assume T-6's effect transfers; impact on Barkopedia's
score was not measured. The reuse finding does not depend on this reading.

**Secondary sets.** Age group: rule 4. Its 19.4% matched part holds dogs out, as the card claims; the
other 80.6% cannot be checked here. Individual dog: 99.8% are DogSpeak files. The same 59 dogs are in
every split, as a closed-set identity task requires, so its rule-3 output is expected, not a fault.

### Controls

- **C1, breed labels.** 23,987 of 23,987 (100%) agree. Equal SHA-256 values already mean equal bytes,
  so C1 shows only that Barkopedia's breed labels follow DogSpeak's: its "manually verified" labels
  changed no DogSpeak breed on these clips. The verdict is not downgraded.
- **C2, dog numbers.** The 60 Barkopedia numbers map to 59 DogSpeak dogs. No number spans two DogSpeak
  dogs. One DogSpeak dog is split over two numbers (126 and 130 labelled clips). Either DogSpeak's ID
  joins two dogs, or Barkopedia splits one; hashes cannot tell which.
- **C3, inside each set.** Breed: 48 values stored more than once (117 clips), 1 under two labels, 2 in
  both training and a held-out folder. Age group: 19 (42 clips), 1, 0. Individual: 10 (21 clips), 0, 3.
  Between sets, eligible values shared: breed and age 2,025; breed and individual 4,064; age and
  individual 914.
- **C4, robustness** (cannot change the verdict):
  - (a) Ambiguous clips counted under each of their dogs: 11 shared dogs, 123 of 2,180 held-out clips
    (5.6%). The rise comes from 12 clips of 3 sounds that DogSpeak files under several dogs (see E2).
  - (b) Every non-empty clip: 26,523 of 29,334 match (90.4%); 1 shared dog, 7 of 2,302 clips.
  - (c) At least 5 clips on each side: still 1 shared dog.
  - (d) By breed: the shared dog is a pitbull; 0 shared dogs in the other four breeds.

### Exploratory, chosen after the audit

- **E1.** The shared pitbull has 230 training and 6 test clips in the breed set, of its 473 DogSpeak
  clips. In all, 152 of DogSpeak's 156 dogs appear: 71 only in training, 80 only held out.
- **E2.** The 12 ambiguous breed clips are 3 sounds. One is the sound T-6 found under 8 dogs of all 5
  breeds. It is stored 8 times here, across training, validation and test.
- **E3.** Dogs by breed, training and held out: chihuahua 12 and 12, German shepherd 11 and 21, husky 18
  and 12, pitbull 9 and 19, shiba inu 22 and 17.
- **E4.** Unmatched eligible breed clips: 2,662 in training, 57 in validation, 83 in test.
- **E5.** Across tasks: 468 individual-set test clips and 190 age-set test clips are byte-identical to
  breed training clips. A model trained on the breed set has heard them.

### Second-route check

`experiments/barkopedia_hash_audit_check.sh` recounts the decisive numbers with awk from the saved
listings, importing nothing from the harness. It agreed exactly: breed 25,303 of 28,105; dogs 72, 81
and 1 shared; 6 of 2,172 clips; 23,987 of 23,987 labels. Age group 4,141 of 21,386; dogs 31, 7, 0.
Individual 8,477 of 8,491; 59 shared dogs. The same agent wrote both, so this is a self-check.

## Evidence strength and limits

- **Strong** for byte identity: published SHA-256, a deterministic count, recounted by a second route.
- **Moderate** for "nearly dog-held-out": it covers the 94% of held-out breed clips that match. The gap
  goes both ways. The 140 unmatched held-out clips could come from training dogs. The larger side:
  2,662 unmatched eligible training clips (10.3% of training) could come from held-out dogs. Either
  would add shared dogs. The independent checker's own exploratory probe by byte size agreed with the
  nearly dog-held-out reading: of the unmatched clips whose byte size only one DogSpeak dog has, 17 of
  17 training clips point to training-only dogs and 3 of 3 held-out clips to held-out-only dogs. Byte
  size is weak evidence, and that probe is not part of this harness.
- The effect of the shared dogs on Barkopedia's score was not measured.
- The hashes are the Hub's published LFS object IDs. They were not recomputed from downloaded audio.
- Re-encoded, trimmed or rescaled copies do not match. 10.0% of breed clips and 80.6% of age clips are
  unmatched, and their origin is unknown.
- A dog here is a DogSpeak dog ID, which is one channel. DogSpeak's IDs have known errors (T-6's
  release audit), and the individual set splits one of them.
- The frozen rule treated any shared dog as a failure. The reading of its size is post hoc.
- **Terms conflict.** The same bytes are published as MIT (Barkopedia cards) and CC BY-NC-SA 4.0
  (DogSpeak card). The published sources document no permission from the video owners. Any later audio
  use should follow S01's terms and gap, not the MIT card.
- Breed, age group and dog number are labels. Nothing here concerns situation, meaning or feeling.

**What it means for T-6 and the translator goal.** The Barkopedia breed and individual sets are not a
second source: they are mostly DogSpeak files under new names (90.0% and 99.8% of eligible clips).
Barkopedia's breed leaderboard is scored mostly on clips of DogSpeak dogs with no matched training clips.
There is too little confirmed overlap to assume T-6's effect transfers; impact on Barkopedia's score
was not measured. Either way, the scores say nothing about dogs from other channels or sources.

**Next discriminating test.** Compare the age set's 17,245 unmatched eligible clips with S52 (CATVD),
whose card also lists Labrador. Use clip durations from byte sizes and the ordered-run screen of
[PR #67](https://github.com/lazarevtill/pets2human/pull/67). If they match, the age set is also a
re-release, and Barkopedia holds no new dogs for T-6.

## Changes after independent check, 2026-12-22

An independent checker replayed head `06ada74`
([comment](https://github.com/lazarevtill/pets2human/pull/69#issuecomment-7938134553)). Every count
reproduced, and the audit output was byte-identical. The maintainer had asked for one rewording
([comment](https://github.com/lazarevtill/pets2human/pull/69#issuecomment-7936224162)). No reserved
group was used for tuning. The plan, code, aggregate JSON, counts and verdicts are unchanged. Only
wording changed:

1. **Overclaim.** The reading said "One dog with 6 test clips cannot produce the 0.068 macro-F1
   inflation T-6 measured. So 'T-6's inflation applies' overstates this case." The meaning section said
   "Barkopedia breed leaderboard scores come from almost entirely unheard DogSpeak dogs." Neither was
   measured, and C4(a) gives 11 shared dogs and 123 of 2,180 held-out clips. Both now say: too little
   confirmed overlap to assume T-6's effect transfers; impact on Barkopedia's score was not measured.
2. **Missing limit.** Added the larger side of the gap: 2,662 unmatched eligible training clips (10.3%
   of training) could come from held-out dogs. The checker's byte-size probe is cited as theirs.
3. **Wording.** C1 said "The matches are real copies". Equal SHA-256 values already mean equal bytes,
   so C1 now says only that Barkopedia's breed labels follow DogSpeak's. "DogSpeak files under new
   names" now says "mostly", because 10.0% of breed clips are unmatched.
4. **Source ID.** Open [PR #71](https://github.com/lazarevtill/pets2human/pull/71) also adds a ledger
   row S84, for another source. This PR used S84 first (plan commit 03:19 UTC, #71's at 03:25 UTC).
   Whichever PR merges second renumbers its row.

Rerun after the edits, from a new data folder outside Git: `fetch` passed every pin; `audit` gave
SHA-256 `4d82151a…` again; `explore` and the awk recount gave the same numbers; the 9 synthetic tests
and the full suite (158 tests) passed.

## Reproduction

```
python -m experiments.barkopedia_hash_audit fetch DIR    # about 300 API requests, no audio
python -m experiments.barkopedia_hash_audit audit DIR    # expect SHA-256 4d82151a… of the output
python -m experiments.barkopedia_hash_audit explore DIR  # exploratory numbers above
sh experiments/barkopedia_hash_audit_check.sh DIR        # second-route recount
python -m unittest tests.test_barkopedia_hash_audit       # synthetic tests
```

`fetch` checks each listing against its pinned digest, each label table against its Git object ID, and
S01 against T-6's pins. `DIR` holds file names and hashes; keep it outside Git.

## Handoffs and track record

- Track T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit `0bcf8bb`;
  harness `210cb22`; [PR #69](https://github.com/lazarevtill/pets2human/pull/69)
- Owner @lazarevtill. Track owner, data steward, analyst and first checker: Claude Code (Opus 5.5).
  An independent checker agent replayed `06ada74`, reproduced every count and asked for the wording
  fixes listed above
- Outputs: the aggregate JSON, the run record, the harness, its tests and the awk recount. Unresolved:
  the origin of unmatched clips, and the terms conflict
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S01, S12 and S84,
  [discovery review](../../DISCOVERY_REVIEWS.md) (no new finding about dogs)
