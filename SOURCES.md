# Researchers and sources

Read the primary dataset terms before obtaining files. [Known dataset boundaries](docs/datasets.md)
apply to every run. Paper access and dataset reuse are different permissions.

## Use log

| Date | Accountable owner and PR | Track or result | Source IDs and actual use |
| --- | --- | --- | --- |
| 2026-12-21 | Repository setup | Track scoping only | S01–S05 cited for feasibility; no recordings fetched or tested. S06 informed repository workflow. |
| 2026-12-21 | @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) | [D01 pant boundaries](research/runs/2026-12-21-d01-pant-boundaries.md) | [S02](#s02-dog-play-pant) · Local energy analysis of 30 play sessions with reviewed Pant and Human intervals. Published aggregate counts and metrics. |

## Source ledger

| ID | Original credit and stable link | Material and terms |
| --- | --- | --- |
| S01 | Zhu and coauthors, [DogSpeak authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | Web bark sequences with identity and metadata, not situation labels. Dataset card CC BY-NC-SA 4.0; pin exact revision. |
| S02 | Cuaya and coauthors, [dataset paper](https://www.nature.com/articles/s41597-026-09095-x) and [Zenodo release](https://doi.org/10.5281/zenodo.23806945) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) confirmed for the 2026-10-30 release. [D01 use and credit](#s02-dog-play-pant). |
| S03 | Ludovico, Ntalampiras and coauthors, [CatMeows](https://doi.org/10.5281/zenodo.4008297) | Cat/owner/session metadata and recorded situations. Verify the release terms before downloading; no new recording interventions. |
| S04 | Schötz, van de Weijer and Eklund, [context and cat meow prosody](https://doi.org/10.1016/j.applanim.2023.106146) | Research reference, not a reuse license for underlying audio. |
| S05 | Abzaliev, Pérez-Espinosa and Mihalcea, [dog-bark classification](https://aclanthology.org/2024.lrec-main.1432/) | Prior method and tasks, not permission to obtain its corpus. |
| S06 | DenisSergeevitch and contributors, [whales2human](https://github.com/DenisSergeevitch/whales2human) | Reference for the task queue, source and discovery records, and contributor/maintainer sequence. No whale recordings or results reused. |

For a new use, record the exact version/checksum, auditable subset identifier, relevant
terms, collection and annotation credits, transform and role in the test. Link reused
entries and note explicitly if no external material was used. Keep source files outside Git.

### S02 Dog play pant

Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa Pillwax, Ines
Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus
Lamm. [Dog play pant: An annotated dataset of dog vocalizations during dog-human
social play](https://doi.org/10.5281/zenodo.23806945), Zenodo, 2026-10-30.
Collection at BARKS Lab, Eötvös Loránd University, Budapest. Session metadata
credits Louisa Pillwax, Csenge Reisinger and Liene Kruskopa for annotation
and Paula Pérez-Fraga for review.

The record and readme specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
and report caregiver consent for sharing and reuse. The license permits analysis,
adaptation and sharing with credit and a notice of changes. [D01](research/runs/2026-12-21-d01-pant-boundaries.md)
used files 03, 04, 05 and 07 (digests in the plan). We averaged channels, ranked
frame energies, matched proposals to reviewed intervals and summarized errors
by dog and recording date. No fitting, video use, source-file redistribution
or release of identifying fields. The source retains its own license.
