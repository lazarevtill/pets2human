# Researchers and sources

Read the primary dataset terms before obtaining files. [Known dataset boundaries](docs/datasets.md)
apply to every run. Paper access and dataset reuse are different permissions.

## Use log

| Date | Accountable owner and PR | Track or result | Source IDs and actual use |
| --- | --- | --- | --- |
| 2026-12-21 | Repository setup | Track scoping only | S01–S05 cited for feasibility; no recordings fetched or tested. S06 informed repository workflow. |

## Source ledger

| ID | Original credit and stable link | Material and terms |
| --- | --- | --- |
| S01 | Zhu and coauthors, [DogSpeak authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | Web bark sequences with identity and metadata, not situation labels. Dataset card CC BY-NC-SA 4.0; pin exact revision. |
| S02 | Cuaya and coauthors, [annotated dog–human play recordings](https://www.nature.com/articles/s41597-026-09095-x) | Audio, video and labels from play; paper describes CC BY 4.0. Confirm archive-specific terms and exact version before use. |
| S03 | Ludovico, Ntalampiras and coauthors, [CatMeows](https://doi.org/10.5281/zenodo.4008297) | Cat/owner/session metadata and recorded situations. Verify the release terms before downloading; no new recording interventions. |
| S04 | Schötz, van de Weijer and Eklund, [context and cat meow prosody](https://doi.org/10.1016/j.applanim.2023.106146) | Research reference, not a reuse license for underlying audio. |
| S05 | Abzaliev, Pérez-Espinosa and Mihalcea, [dog-bark classification](https://aclanthology.org/2024.lrec-main.1432/) | Prior method and tasks, not permission to obtain its corpus. |
| S06 | DenisSergeevitch and contributors, [whales2human](https://github.com/DenisSergeevitch/whales2human) | Reference for the task queue, source and discovery records, and contributor/maintainer sequence. No whale recordings or results reused. |

For a new use, record the exact version/checksum, auditable subset identifier, relevant
terms, collection and annotation credits, transform and role in the test. Link reused
entries and note explicitly if no external material was used. Keep source files outside Git.
