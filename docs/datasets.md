# Data and provenance

## Automatic reuse checks

For authorized research, proceed without another owner decision when the exact release,
material and use match a documented basis and all conditions hold. Check each input
separately before fetching it. Check the intended output again before publication.
The [source ledger](../SOURCES.md#source-ledger) records the evidence and credits.

Run the offline lookup from the repository root. It prints a JSON decision with
`covered`, credit, links, scope and conditions for a known release. It reads no files
from the dataset. For example, these two commands check local training and then
publication of non-identifying statistics for the same source.

```sh
python3 -m pets2human.reuse S03 1.0.2 audio train
python3 -m pets2human.reuse S03 1.0.2 audio publish-summary
```

| Input | Accepted revision | Materials and scope |
| --- | --- | --- |
| [S01 DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | `34c9047dcff6744700ce772d6acb313884ba8b14` | `audio`, `tables`, `listing`. Local noncommercial analysis and training under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Follow the [S01 conditions](../SOURCES.md#s01-dogspeak-reuse), including the disclosure about undocumented video-owner permission. |
| [S02 Dog play pant](https://doi.org/10.5281/zenodo.23806945) | `10.5281/zenodo.23806945` | `audio` (03), `tables` (04 and 05), `listing`. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Include [collection and annotation credits](../SOURCES.md#s02-dog-play-pant). Video is outside this check. |
| [S03 CatMeows](https://doi.org/10.5281/zenodo.4008297) | `1.0.2` | `audio` (dataset.zip and extras.zip), `listing`. Follow the archive’s [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and noncommercial scientific research terms. Acknowledge the authors and follow the [publication citation requirement](../SOURCES.md#s03-catmeows). |
| [S30 Dog listener reactions](https://doi.org/10.1038/s41598-026-46906-y) | `10.1038/s41598-026-46906-y` | `tables` (supplement 1 with references 3 and 4), `listing`. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Check the [file digests](../research/runs/2026-12-21-dog-call-reactions.md). Keep named rows private. Playback audio is outside this basis. |
| [S45 Feline age prediction](https://github.com/aster-droide/feline-age-prediction) | `3d02295bef1500d2b2500a124596f77010181391` | `listing` only. Public Git tree audit and aggregate counts. The [repository license](https://github.com/aster-droide/feline-age-prediction/blob/3d02295bef1500d2b2500a124596f77010181391/license) states CC BY 4.0. [Unresolved consent and origin terms](../research/runs/2026-12-21-cat-identity-replication.md) block audio reuse. |

- Use `audit`, `analyze`, `train` or `publish-summary` for the intended step. A
  `listing` means a public file catalog only, eligible for `audit` and aggregate
  `publish-summary`. It excludes file contents, headers and embedded tags.
- The default is local noncommercial research. Specify `--commercial` for commercial
  purposes. A noncommercial license cannot supply that basis. For a mixed or uncertain
  purpose, establish the applicable terms before proceeding.
- Exit **0** means a matching project record exists. Confirm the subset and digest,
  consent, privacy, changes and any additional terms. A lookup cannot establish
  ownership or check a local copy. New conflicting evidence takes precedence.
- Exit **1** means the record does not cover the request. Check for a documented
  alternative basis or choose another source. If unresolved, complete a public
  metadata audit or synthetic check and record the precise gap without waiting.
  Exit **2** means invalid command syntax.
- `publish-data`, `publish-features` and `publish-model` are outside this workflow.
  Document [credit and changes](../SOURCES.md#source-use-and-attribution) for summaries.

## Label and grouping limits

- **DogSpeak** contains bark sequences from 156 dogs (77,202 clips) with identity,
  breed and sex labels. It lacks context and intent labels. Merge dog_7a and dog_7b
  as one identity. Hold out whole dogs. Random splits [inflated breed scores](../research/runs/2026-12-21-dogspeak-split-inflation.md).
  One sound is filed under eight dogs. Check hashes, source overlap and near-duplicates.
  CATVD may overlap.
- **Dog play pant** covers 30 sessions with 17 young dogs, all in play. Audio,
  reviewed annotations and contextual video are described in the
  [data descriptor](https://www.nature.com/articles/s41597-026-09095-x).
- **CatMeows** contains 440 sounds from brushing, waiting for food and isolation.
  Contexts and breeds are limited. Use existing records only. Never recreate
  isolation. Group by household across animals and sessions. One
  clip has a mistyped owner code and duplicates another clip, and ten cats share
  one owner ([audit](../research/runs/2026-12-21-c01-household-handle-control.md)).
- **S30** records listener behavior in published trials. **S45** lacks verified
  session dates and documented background audio for the proposed replication.
- [Abzaliev et al.](https://aclanthology.org/2024.lrec-main.1432/) report dog
  benchmarks on identity, metadata and situations. This is a method reference.
  Access and rights to the underlying corpus require separate evidence.

Do not commit sourced audio, video, identifying metadata, private manifests or credentials. Record source URL, license, version, digest, rights and transformation notes privately for approved data. Public results use aggregate counts and reproducible code, not private records. Repository licensing does not change dataset terms.
