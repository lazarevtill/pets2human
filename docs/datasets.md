# Data and provenance

| Source | Usable labels | Boundary |
| --- | --- | --- |
| [DogSpeak, authors' dataset card](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | Bark sequences, identity, breed and sex. The release reports 77,202 sequences from 156 dogs. | CC BY-NC-SA 4.0 per dataset card; no context or intent labels. Merge dog_7a and dog_7b as one identity. Check original source and near-duplicate overlaps before splitting; do not assume CATVD is independent. |
| [Cuaya et al., Scientific Data](https://www.nature.com/articles/s41597-026-09095-x) | Annotated vocalizations in 30 dog–human play sessions from 17 young dogs; audio and contextual video. | Play only; limited cohort. Paper describes CC BY 4.0 for archived resources. Verify archive-specific rights and release before reuse or redistribution. |
| [Abzaliev et al., LREC-COLING 2024](https://aclanthology.org/2024.lrec-main.1432/) | Published benchmarks for dog vocalizations, identity, metadata and situation classification. | The paper is evidence for a method; it does not establish reusable access or rights to the full underlying corpus. |
| [CatMeows, authors’ Zenodo record](https://doi.org/10.5281/zenodo.4008297) | 440 sounds; brushing, waiting for food and isolation labels, with animal, owner and session identifiers. | Small, limited contexts and breeds. Verify the pinned source terms before fetching or redistributing. Use existing records only; do not recreate isolation for this project. |

Do not commit sourced audio, video, identifying metadata, private manifests or credentials. Record source URL, license, version, digest, rights and transformation notes privately for approved data. Public results use aggregate counts and reproducible code, not private records. Repository licensing does not change dataset terms.
