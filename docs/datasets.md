# Data and provenance

## Offline source inventory

Look up a source ID and the exact release in the table. The command reads no
dataset files and makes no network requests. It prints credits, terms, prior
subsets, purposes and links to the work that used them.

```sh
python3 -m pets2human.reuse S30 10.1038/s41598-026-46906-y
python3 -m pets2human.reuse S03 1.0.2
```

The JSON field `found` refers only to a catalog entry. Exit **0** means the
record exists, **1** means no match, and **2** means invalid syntax. The old
material and action arguments are rejected. **No exit code grants permission.**
For example, S30 lists a reanalysis of a published table. That record says
nothing about using it for model training.

For every input and output, follow the [source policy](../SOURCES.md#source-use-and-attribution).
Verify the exact files and digests, purpose, applicable terms, consent, privacy,
credits and changes. An existing decision applies only within its stated scope.
For example, [the DogSpeak decision](../SOURCES.md#s01-dogspeak-reuse) already
covers local noncommercial work under its conditions. Check primary terms for
other uses. Where permission is unclear, keep that use on hold and continue
with a permitted alternative, a source audit or a synthetic check.

| Input | Recorded revision | Examples and limits |
| --- | --- | --- |
| [S01 DogSpeak](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | `34c9047dcff6744700ce772d6acb313884ba8b14` | Metadata and bark clips. Local noncommercial analysis and training under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Follow the [S01 conditions](../SOURCES.md#s01-dogspeak-reuse), including the disclosure about undocumented video-owner permission. |
| [S02 Dog play pant](https://doi.org/10.5281/zenodo.23806945) | `10.5281/zenodo.23806945` | Session audio (03), annotations (04), metadata (05) and readme (07). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Include [collection and annotation credits](../SOURCES.md#s02-dog-play-pant). Video is outside this check. |
| [S03 CatMeows](https://doi.org/10.5281/zenodo.4008297) | `1.0.2` | Audio (dataset.zip and extras.zip). Follow the archive’s [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and noncommercial scientific research terms. Acknowledge the authors and follow the [publication citation requirement](../SOURCES.md#s03-catmeows). |
| [S30 Dog listener reactions](https://doi.org/10.1038/s41598-026-46906-y) | `10.1038/s41598-026-46906-y` | Trial counts from supplementary table 1 with references 3 and 4. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Check the [file digests](https://github.com/lazarevtill/pets2human/blob/809518fb1ce29d5b9797b9083c7c6a55a2a807e6f03bd5e9e68393924371b4fb/research/runs/2026-12-21-dog-call-reactions.md). Keep named rows private. Playback audio is outside this basis. |
| [S45 Feline age prediction](https://github.com/aster-droide/feline-age-prediction) | `3d02295bef1500d2b2500a124596f77010181391` | Public Git tree recount for the replication audit. The [repository license](https://github.com/aster-droide/feline-age-prediction/blob/3d02295bef1500d2b2500a124596f77010181391/license) states CC BY 4.0. [Unresolved consent and origin terms](https://github.com/lazarevtill/pets2human/blob/809518fb1ce29d5b9797b9083c7c6a55a2a807e6f03bd5e9e68393924371b4fb/research/runs/2026-12-21-cat-identity-replication.md) block audio reuse. |

## Label and grouping limits

- **DogSpeak** contains bark sequences from 156 dogs (77,202 clips) with identity,
  breed and sex labels. It lacks context and intent labels. Merge dog_7a and dog_7b
  as one identity. Hold out whole dogs. Random splits [inflated breed scores](https://github.com/lazarevtill/pets2human/blob/809518fb1ce29d5b9797b9083c7c6a55a2a807e6f03bd5e9e68393924371b4fb/research/runs/2026-12-21-dogspeak-split-inflation.md).
  One sound is filed under eight dogs. Check hashes, source overlap and near-duplicates.
  CATVD may overlap.
- **Dog play pant** covers 30 sessions with 17 young dogs, all in play. Audio,
  reviewed annotations and contextual video are described in the
  [data descriptor](https://www.nature.com/articles/s41597-026-09095-x).
- **CatMeows** contains 440 sounds from brushing, waiting for food and isolation.
  Contexts and breeds are limited. Use existing records only. Never recreate
  isolation. Group by household across animals and sessions. One
  clip has a mistyped owner code and duplicates another clip, and ten cats share
  one owner ([audit](https://github.com/lazarevtill/pets2human/blob/809518fb1ce29d5b9797b9083c7c6a55a2a807e6f03bd5e9e68393924371b4fb/research/runs/2026-12-21-c01-household-handle-control.md)).
- **S30** records listener behavior in published trials. **S45** lacks verified
  session dates and documented background audio for the proposed replication.
- [Abzaliev et al.](https://aclanthology.org/2024.lrec-main.1432/) report dog
  benchmarks on identity, metadata and situations. This is a method reference.
  Access and rights to the underlying corpus require separate evidence.

Do not commit sourced audio, video, identifying metadata, private manifests or credentials. Record source URL, license, version, digest, rights and transformation notes privately for approved data. Public results use aggregate counts and reproducible code, not private records. Repository licensing does not change dataset terms.

The reviewed annotations of Cuaya et al. are an edited copy of their first pass. Under a rule of 100 ms at both edges, the two [agree on 221 of 857 pants](../research/runs/2026-12-21-d01-annotation-agreement.md) from 12 dogs. Treat pant edges and pant counts as approximate. In one session the reviewed layer stops 142 s before the recording ends although the first pass continues, so compare the last reviewed time with the session length before reading silence as "no dog sound".
