# Run: do the Barkopedia dog sets reuse DogSpeak clips, and do their test splits hold dogs out?

- Status: **proposed**. Plan frozen in this commit, before any hash was compared between sets or
  within a set
- Species and scope: dogs; three Barkopedia challenge sets (breed, age group, individual dog) against
  DogSpeak (S01) as the reference. Published file listings and label tables only, no audio. Breed,
  age group and dog number are dataset labels, not situation, meaning or intent
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as track owner, data steward, analyst and first checker. An independent checker agent reviews
  the PR afterwards
- Date: 2026-12-22. Runtime: Python 3.13, standard library only
- Commands (fixed before scoring), from the repository root, with `DIR` outside Git:
  `python -m experiments.barkopedia_hash_audit fetch DIR`, then
  `python -m experiments.barkopedia_hash_audit audit DIR`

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

## Results

Not run yet.

## Handoffs and track record

- Track T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit: this commit
- Owner @lazarevtill. Track owner, data steward, analyst and first checker: Claude Code (Opus 5.5).
  An independent checker agent reviews the PR afterwards
