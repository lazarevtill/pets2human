# Researchers and sources

Read the primary dataset terms before obtaining files. [Known dataset boundaries](docs/datasets.md)
apply to every run. Paper access and dataset reuse are different permissions.

## Use log

| Date | Accountable owner and PR | Track or result | Source IDs and actual use |
| --- | --- | --- | --- |
| 2026-12-21 | Repository setup | Track scoping only | S01–S05 cited for feasibility; no recordings fetched or tested. S06 informed repository workflow. |
| 2026-12-21 | @lazarevtill, [PR #1](https://github.com/lazarevtill/pets2human/pull/1) | C01, household-held-out background control | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 439 of 440 clips scored, `extras.zip` not fetched. S07, S09 and S10 supplied prior results; S08 supplied the background-only control. No audio or source identifier is published. |

## Source ledger

| ID | Original credit and stable link | Material and terms |
| --- | --- | --- |
| S01 | Zhu and coauthors, [DogSpeak authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | Web bark sequences with identity and metadata, not situation labels. Dataset card CC BY-NC-SA 4.0; pin exact revision. |
| S02 | Cuaya and coauthors, [annotated dog–human play recordings](https://www.nature.com/articles/s41597-026-09095-x) | Audio, video and labels from play; paper describes CC BY 4.0. Confirm archive-specific terms and exact version before use. |
| S03 | Ludovico, Ntalampiras and coauthors, [CatMeows](https://doi.org/10.5281/zenodo.4008297) | Cat/owner/session metadata and recorded situations. Terms checked 2026-12-21: the Zenodo record says CC BY-NC 4.0, the [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20) says CC BY 4.0; follow the stricter record and cite the authors. No new recording interventions. |
| S04 | Schötz, van de Weijer and Eklund, [context and cat meow prosody](https://doi.org/10.1016/j.applanim.2023.106146) | Research reference, not a reuse license for underlying audio. |
| S05 | Abzaliev, Pérez-Espinosa and Mihalcea, [dog-bark classification](https://aclanthology.org/2024.lrec-main.1432/) | Prior method and tasks, not permission to obtain its corpus. |
| S06 | DenisSergeevitch and contributors, [whales2human](https://github.com/DenisSergeevitch/whales2human) | Reference for the task queue, source and discovery records, and contributor/maintainer sequence. No whale recordings or results reused. |
| S07 | Ntalampiras and coauthors, [context classification of cat vocalizations](https://doi.org/10.3390/ani9080543) | Prior result on the S03 recordings. Read as abstract and result excerpts, not in full. |
| S08 | Stowell, Petrusková, Šálek and Linhart, [identification across recording conditions](https://doi.org/10.1098/rsif.2018.0940) | Method reference: test background-only audio to expose recording confounds. No data reused. |
| S09 | sbor3937, [MeowSense](https://github.com/sbor3937/MeowSense) | Cat-held-out scores on S03, cited as reported. No code or data reused. |
| S10 | ATHARV-IIT-BOMBAY, [meow-decoder](https://github.com/ATHARV-IIT-BOMBAY/meow-decoder) | Cat-held-out scores on S03, including a quietest-20% control, cited as reported. No code or data reused. |

For a new use, record the exact version/checksum, auditable subset identifier, relevant
terms, collection and annotation credits, transform and role in the test. Link reused
entries and note explicitly if no external material was used. Keep source files outside Git.
