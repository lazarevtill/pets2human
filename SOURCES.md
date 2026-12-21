# Researchers and sources

Read the primary dataset terms before obtaining files. [Known dataset boundaries](docs/datasets.md)
apply to every run. Paper access and dataset reuse are different permissions.

## Source use and attribution

Use material only when the particular use is permitted under applicable law and any binding terms. Record the basis for each use: a compatible license or permission, public-domain status for the intended use, or a specific applicable legal exception. Access, analysis, model training and public redistribution are different uses; clearance for one is not clearance for all. Publicly accessible does not mean openly licensed. Attribution does not cure an unauthorized use.

For each source, record the title, original authors or rights holders, and collection and annotation credit where relevant; a link to the primary source (DOI or canonical record); the release/version and the link to the license or terms; the exact subset and purpose; and any modifications. Cite the source next to the claim as well as in the ledger. Respect restrictions such as non-commercial, no-derivatives and share-alike where applicable. The project’s MIT license applies to original project work, not to third-party material.

Check consent, privacy and animal-welfare requirements separately. Keep raw recordings, private identifiers and restricted artifacts out of the repository even if local analysis is permitted. If the basis for the intended use is unclear, document the gap, link to the original when appropriate and do not ingest, train on, or republish the material until the scope is resolved. See [Creative Commons’ attribution guidance](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution) for CC-licensed material.

## Use log

| Date | Accountable owner and PR | Track or result | Source IDs and actual use |
| --- | --- | --- | --- |
| 2026-12-21 | Repository setup | Track scoping only | S01–S05 cited for feasibility; no recordings fetched or tested. S06 informed repository workflow. |

| 2026-12-21 | @lazarevtill · [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | Source-use policy | S07 informs attribution fields; no new animal recordings used. |
| 2026-12-21 | @lazarevtill, [PR #6](https://github.com/lazarevtill/pets2human/pull/6) | T-6, split inflation and release audit | S01 at `34c9047`, by use. **Release audit:** metadata and published checksums of all 77,202 clips, no audio; basis: the authors' CC BY-NC-SA 4.0. **Audio:** 3,344 clips were downloaded and 2,520 measured locally (duration, level, near-copies) before the permission gap in S01 was treated as blocking. **Training:** allowed by @lazarevtill on 2026-12-21 for local, non-commercial use only; basis: the authors' CC BY-NC-SA 4.0. No model or features are published. Changes: counts only; no audio, file name or dog ID published. S12 cited for methods. |

## Source ledger

| ID | Original credit and stable link | Material and terms |
| --- | --- | --- |
| S01 | Zhu and coauthors, [DogSpeak authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | Web bark sequences with identity and metadata, not situation labels. Dataset card CC BY-NC-SA 4.0; pin exact revision. Used in T-6 at revision `34c9047dcff6744700ce772d6acb313884ba8b14`. **Open gap:** the clips come from YouTube and TikTok channels. On 2026-12-21 the pinned card, the [authors' repository README](https://github.com/Lekhak123/DogSpeak-A-Canine-Vocalization-Classification-Dataset) (`75b4373`) and the full text of S12 were searched. They state the license and that a web crawler collected the videos, but say nothing about the channel owners' permission or platform terms. The authors were not asked. On 2026-12-21 the project owner, told of this gap, allowed local, non-commercial analysis and training for T-6 on the basis of the authors' license. The gap itself stays open: no audio, features or models may be republished, and any other use needs its own decision. |
| S02 | Cuaya and coauthors, [annotated dog–human play recordings](https://www.nature.com/articles/s41597-026-09095-x) | Audio, video and labels from play; paper describes CC BY 4.0. Confirm archive-specific terms and exact version before use. |
| S03 | Ludovico, Ntalampiras and coauthors, [CatMeows](https://doi.org/10.5281/zenodo.4008297) | Cat/owner/session metadata and recorded situations. Verify the release terms before downloading; no new recording interventions. |
| S04 | Schötz, van de Weijer and Eklund, [context and cat meow prosody](https://doi.org/10.1016/j.applanim.2023.106146) | Research reference, not a reuse license for underlying audio. |
| S05 | Abzaliev, Pérez-Espinosa and Mihalcea, [dog-bark classification](https://aclanthology.org/2024.lrec-main.1432/) | Prior method and tasks, not permission to obtain its corpus. |
| S06 | DenisSergeevitch and contributors, [whales2human](https://github.com/DenisSergeevitch/whales2human) | Reference for the task queue, source and discovery records, and contributor/maintainer sequence. No whale recordings or results reused. |

| S07 | Creative Commons community, [Creative Commons attribution guidance](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution) | Reference for source, creator, license and modification notices; no text or media republished. |
| S12 | Lekhak, Wang, Dang and Zhu, [DogSpeak paper](https://doi.org/10.1145/3746027.3758298), ACM Multimedia 2025 | How S01 was collected, denoised and split. [Author copy](https://kenzhu2000.github.io/papers/acmmm25-dogspeak.pdf): collection sections read in full, the rest by keyword search and excerpts, results tables not read. Cited only. |

For a new use, record the exact version/checksum, auditable subset identifier, relevant
terms, collection and annotation credits, transform and role in the test. Link reused
entries and note explicitly if no external material was used. Keep source files outside Git.

### 2026-12-21 · Goal clarification

[PR #5](https://github.com/lazarevtill/pets2human/pull/5), @lazarevtill: original project wording; no external material used.
