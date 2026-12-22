# Researchers and sources

Read the primary dataset terms before obtaining files. [Known dataset boundaries](docs/datasets.md)
apply to every run. Paper access and dataset reuse are different permissions.

## Source use and attribution

Use material only when the particular use is permitted under applicable law and any binding terms. Record the basis for each use: a compatible license or permission, public-domain status for the intended use, or a specific applicable legal exception. Access, analysis, model training and public redistribution are different uses; clearance for one is not clearance for all. Publicly accessible does not mean openly licensed. Attribution does not cure an unauthorized use.

For each source, record the title, original authors or rights holders, and collection and annotation credit where relevant; a link to the primary source (DOI or canonical record); the release/version and the link to the license or terms; the exact subset and purpose; and any modifications. Cite the source next to the claim as well as in the ledger. Respect restrictions such as non-commercial, no-derivatives and share-alike where applicable. The project’s MIT license applies to original project work, not to third-party material.

Check consent, privacy and animal-welfare requirements separately. Keep raw recordings, private identifiers and restricted artifacts out of the repository even if local analysis is permitted. If the basis for the intended use is unclear, document the gap, link to the original when appropriate and do not ingest, train on, or republish the material until the scope is resolved. See [Creative Commons’ attribution guidance](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution) for CC-licensed material.

### Source inventory

The [offline inventory](docs/datasets.md#offline-source-inventory) lists prior
examples from the use log. Finding an entry grants no permission for a new use.
Check each exact input and intended output against the policy above. The
[existing S01 decision](#s01-dogspeak-reuse) retains its original limits.

Retain supplied credit, copyright, license and disclaimer notices, link to the source
and terms, and identify modifications. For CC material, check [attribution](https://creativecommons.org/licenses/by/4.0/),
[noncommercial use](https://creativecommons.org/licenses/by-nc/4.0/) and
[ShareAlike](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en) as applicable.
Project publication is limited to original work and permitted non-identifying summaries.
Keep private inputs and outputs outside Git. The [MIT notice](LICENSE) travels with
copies or substantial portions of the software.

The source distribution omits the research directory. For the evidence linked
below, open the [run records at the audited revision](https://github.com/lazarevtill/pets2human/tree/809518fb1ce29d5b9797b9083c7c6a55a2a807e6f03bd5e9e68393924371b4fb/research/runs)
or the [PR #20 review amendment](https://github.com/lazarevtill/pets2human/blob/e3fe2455bebac641517d19e4e1248a9c9ac1cb570d3057f17d466ea8cdbd25e1/research/runs/2026-12-21-license-alignment.md#review-amendment--2026-12-21).

## Use log

| Date | Accountable owner and PR | Track or result | Source IDs and actual use |
| --- | --- | --- | --- |
| 2026-12-21 | @lazarevtill, [PR #20](https://github.com/lazarevtill/pets2human/pull/20) | [Software and reuse audit](research/runs/2026-12-21-license-alignment.md) | Checked the public release and license metadata for S01, S02, S03, S30 and S45 against the versions below. S07, S12, S50, the [MIT text](https://opensource.org/license/mit) and [PyPA packaging guidance](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#license) informed credit and packaging. Recorded prior subsets and purposes. Withdrew the broad use decisions after the S30 counterexample. The inventory grants no new permissions. No media, third-party software or datasets copied. |
| 2026-12-21 | Repository setup | Track scoping only | S01–S05 cited for feasibility; no recordings fetched or tested. S06 informed repository workflow. |
| 2026-12-21 | @lazarevtill, [PR #1](https://github.com/lazarevtill/pets2human/pull/1) | C01, household-held-out background control | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 439 of 440 clips scored, `extras.zip` not fetched. S08, S10 and S11 supplied prior results; S09 supplied the background-only control. Basis: both stated licenses allow this non-commercial research use with credit. Clips were read, cut and reduced to aggregate counts; no audio or source identifier is published. |
| 2026-12-21 | @lazarevtill · [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | Source-use policy | S07 informs attribution fields; no new animal recordings used. |
| 2026-12-21 | @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) | [D01 pant boundaries](research/runs/2026-12-21-d01-pant-boundaries.md) | [S02](#s02-dog-play-pant) · Local energy analysis of 30 play sessions with reviewed Pant and Human intervals. Published aggregate counts and metrics. |
| 2026-12-21 | @lazarevtill, [PR #6](https://github.com/lazarevtill/pets2human/pull/6) | T-6, split inflation and release audit | S01 at `34c9047`, by use. **Release audit:** metadata and published checksums of all 77,202 clips, no audio; basis: the authors' CC BY-NC-SA 4.0. **Audio:** 3,344 clips were downloaded and 2,520 measured locally (duration, level, near-copies) before the permission gap in S01 was treated as blocking. **Training:** 2,520 clips used to fit local models in one scoring run, one recount and one timing check; allowed by @lazarevtill on 2026-12-21 for local, non-commercial use only; basis: the authors' CC BY-NC-SA 4.0. No model or features are published. Changes: counts only; no audio, file name or dog ID published. S12 cited for methods. |
| 2026-12-21 | @lazarevtill, [PR #8](https://github.com/lazarevtill/pets2human/pull/8) | T-8, meow length and call order | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`) and `extras.zip` (MD5 `7663bb5e1de2c808beeb202a52dc99ab`): 395 clips scored, uncut audio used to check order. Zenodo record CC BY-NC 4.0, which allows this non-commercial use with credit; only aggregate numbers are published. S20–S25 cited for prior findings, no text or data reused. |
| 2026-12-21 | @lazarevtill, [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | T-9, cat identity across sessions | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 187 clips scored, 252 for scaling only. Zenodo record CC BY-NC 4.0, which allows this non-commercial use with credit; only aggregate numbers are published. S40–S44 cited, nothing reused. MeowSense and Stowell and coauthors are cited in the run record and credited in [PR #1](https://github.com/lazarevtill/pets2human/pull/1). |
| 2026-12-21 | @lazarevtill, [PR #10](https://github.com/lazarevtill/pets2human/pull/10) | B01, reanalysis of published playback trials | S30 supplementary files 1, 3 and 4 (SHA-256 in the run record), CC BY 4.0, which allows reuse with credit. 237 trials reduced to counts; the table lists dogs' names and stays outside Git. S31–S33 cited for method and prior findings. No sounds were played or fetched. |
| 2026-12-21 | @lazarevtill, [PR #7](https://github.com/lazarevtill/pets2human/pull/7) | B01, human response during play | [S02](#s02-dog-play-pant) files 04 and 05 (MD5 in the [run record](research/runs/2026-12-21-b01-play-human-response.md)), CC BY 4.0, which allows reuse with credit. Interval times and labels were reduced to aggregate counts. No audio or video was fetched, and no dog codes, names or dates are published. |
| 2026-12-21 | @lazarevtill, [PR #11](https://github.com/lazarevtill/pets2human/pull/11) | T-11, timing between play sounds | S02, Zenodo [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), CC BY 4.0, which allows reuse with credit: `04 Annotations.zip` and `05 Metadata.csv` scored, session audio used only to check whether single breaths are visible (checksums in the run record). Only aggregate numbers are published. S35–S38 cited, nothing reused. |
| 2026-12-21 | @lazarevtill, [PR #12](https://github.com/lazarevtill/pets2human/pull/12) | Source audit for a T-9 replication | S45 at commit `3d02295b`: file names, sizes, hashes, WAV headers and text tags read; no audio opened, analyzed or republished. The replay used only the public Git tree. Permission for identity analysis remains unresolved. |
| 2026-12-21 | @lazarevtill, [PR #13](https://github.com/lazarevtill/pets2human/pull/13) | B01, feasibility of a human-voice-to-dog test | S02, Zenodo [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), CC BY 4.0, which allows reuse with credit: annotations and metadata of the explored dogs analyzed, reserved eligibility counted (original code also computed onset counts internally, no primary test), session audio of explored dogs used for a label audit. Only aggregate numbers are published. S46–S50 cited, nothing reused. |
| 2026-12-21 | @lazarevtill, [PR #18](https://github.com/lazarevtill/pets2human/pull/18) | T-18, cat source audit | Public pages, licenses, papers and tables of 42 sources read to decide whether they could be used; each is named with its license in the [decision table](experiments/source_audit/cats.csv). S11 `benchmark/wild_labels.csv` (MIT), S40 supplement (CC BY 4.0) and S45 file names (CC BY 4.0): homes, cats, dates and situations counted. Also counted: uploader descriptions of the clips in the S11 list on [Freesound](https://freesound.org/) and [Wikimedia Commons](https://commons.wikimedia.org/), and 446 cat observations with sound on [iNaturalist](https://www.inaturalist.org/), each under its uploader's own license. S04, S42, S54, S55 and S61–S63: pages, papers or metadata only. No recording was fetched, and nothing was republished. |
| 2026-12-21 | @lazarevtill, [PR #15](https://github.com/lazarevtill/pets2human/pull/15) | B01 correction and coverage check | [S02](#s02-dog-play-pant) files 04 and 05 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recomputed the summary without the long unlabelled tail and checked the planted replies. Only aggregate results reported. |
| 2026-12-21 | @lazarevtill, [PR #16](https://github.com/lazarevtill/pets2human/pull/16) | D01, agreement of the two annotation layers | S02, Zenodo [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), CC BY 4.0, which allows reuse with credit: `04 Annotations.zip` and `05 Metadata.csv` (MD5 in the [run record](research/runs/2026-12-21-d01-annotation-agreement.md)). Changes: pant times of both layers compared and reduced to aggregate numbers. No audio or video fetched, no dog codes, names or dates published. |
| 2026-12-21 | @lazarevtill, [PR #19](https://github.com/lazarevtill/pets2human/pull/19) | T-19, dog source audit | Public pages, licenses, papers and event tables of 58 sources read to decide whether they could be used; each is named with its license in the [decision table](experiments/source_audit/dogs.csv). S51 event table (supplement 2, SHA-256 `783c6be4…`), CC BY 4.0: trials counted. S52 metadata table, CC BY-NC-SA 4.0: dogs per breed counted. S53–S55: record pages or metadata only. No recording was fetched, and nothing was republished. Files opened before their terms were checked are listed in the [run record](research/runs/2026-12-21-dog-source-audit.md#deviations-and-limits). |
| 2026-12-21 | @lazarevtill, [PR #21](https://github.com/lazarevtill/pets2human/pull/21) | B01, speech detectors | S02 files 03, 04 and 05 (SHA-256 in the script), CC BY 4.0, which allows analysis and adaptation with credit: audio of five explored dogs resampled, scaled, and mixed locally with copies of its own human sounds. S64 (MIT) and S65 (Apache 2.0) were run unchanged. Only aggregate shares are published. The authors deleted the audio copies. A separate setup sample with no documented license was deleted and contributed no data to the results. Exclude it from replays. |
| 2026-12-21 | @lazarevtill, [PR #22](https://github.com/lazarevtill/pets2human/pull/22) | T-11, feasibility of a movement test | S02, CC BY 4.0, which allows analysis and adaptation with credit: files 04 and 05 (SHA-256 in the script) counted for five explored dogs, and totals from Table 2 of the paper. Their combined video and parts of the raw recordings were reduced to boxes and movement numbers, then deleted. S66 and S67 (Apache 2.0) were run unchanged. Only counts are published. |
| 2026-12-21 | @lazarevtill, [PR #24](https://github.com/lazarevtill/pets2human/pull/24) | C01, homes needed for a repeat | S03, first through C01's [published aggregate counts](research/runs/2026-12-21-c01-household-handle-control.json) (CC BY-NC 4.0 source, credited in the ledger). Changes: per-home counts reduced to a spread and sample sizes. Amendment 1: `dataset.zip` fetched from Zenodo (MD5 `b5fa911bcd6514e39dfef6876f747df4`), 439 clips read locally for non-commercial model fitting with each cat's mean removed. Only counts per numbered home, scores and original code published; no clips, identifiers, features, predictions or models. |
| 2026-12-21 | @lazarevtill, [PR #25](https://github.com/lazarevtill/pets2human/pull/25) | B01, plan for a blinded listening check | [S02](#s02-dog-play-pant), CC BY 4.0, which allows reuse with credit. Published aggregate counts from earlier runs, and the annotations, used to count human sounds during dog sounds and places for added test voices, and to repeat B01's calculation once. Technical runs before and after the clipping fix read the recordings by script, scaled each session, cut pieces and mixed in copies of voices from that session. All pieces were deleted unheard. Only aggregates and code are published. The calibration, CSV and pooling checks use synthetic fixtures. |
| 2026-12-22 | @lazarevtill, [PR #69](https://github.com/lazarevtill/pets2human/pull/69) | [T-6, Barkopedia hash audit](research/runs/2026-12-22-ext-barkopedia-hash-audit.md) | S84 breed, age-group and individual-dog sets at the pinned revisions: Hub file listings (paths, published SHA-256, sizes) and `train_labels.csv` and `validation_labels.csv`; basis: the cards' MIT license. S01 at `34c9047`: metadata and published checksums of all 77,202 clips, as in T-6's release audit; basis: the authors' CC BY-NC-SA 4.0 under the [S01 conditions](#s01-dogspeak-reuse), non-commercial. The published sources do not document permission from the video owners. No audio fetched. Changes: hashes compared and reduced to counts; no file name, hash or dog ID published. S12 cited. |
| 2026-12-22 | @lazarevtill, [PR #27](https://github.com/lazarevtill/pets2human/pull/27) | D01 · pant activity by second | [S02](#s02-dog-play-pant), [Cuaya et al.](https://doi.org/10.5281/zenodo.23806945), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Verified consent and terms in 07. Local noncommercial analysis of 04 and 05 converted the two annotation layers into binary seconds and compared timing against five controls. [One-second audit](research/runs/2026-12-22-d01-pant-seconds.md) gives digests and changes. Original code and anonymous aggregate summaries only. No media. |
| 2026-12-22 | @lazarevtill, [PR #28](https://github.com/lazarevtill/pets2human/pull/28) | [C01, within-cat composition null](research/runs/2026-12-22-c01-cat-mean-composition-null.md) | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 439 of 440 clips read locally for non-commercial model fitting, which CC BY-NC 4.0 allows with credit. Changes: C01's features with each cat's mean removed, refitted on 1,000 within-cat label shuffles, reduced to pooled scores and quantiles. Only those aggregates and original code are published; no clips, identifiers, features, predictions or models. No other external input. |
| 2026-12-22 | @lazarevtill, [PR #29](https://github.com/lazarevtill/pets2human/pull/29) | [T-9, second cohort](research/runs/2026-12-22-t9-identity-other-homes.md) | [S03](#s03-catmeows), CatMeows v1.0.2 by Ludovico, Presti, Cannas, Battini and Mattiello ([Zenodo record](https://doi.org/10.5281/zenodo.4008297)), `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 213 clips scored, 187 for scaling only, 39 unused. Zenodo record [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), which allows this non-commercial use with credit; clips were read, cut and reduced to features locally. Only counts, scores and intervals for numbered cats are published; no audio, file names, cat or owner codes, features, predictions or models. No other external inputs. |
| 2026-12-22 | @lazarevtill, [PR #30](https://github.com/lazarevtill/pets2human/pull/30) | [C01, within-cat brushing versus food across sessions](research/runs/2026-12-22-c01-within-cat-bf-sessions.md) | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 439 clips read locally, 176 brushing and food clips of 11 cats scored, all 439 used for leave-one-home-out whitening. Zenodo record CC BY-NC 4.0, which allows this non-commercial research use with credit to Ludovico et al. Changes: cut, cepstral summaries, block averages and comparisons. Only counts, scores, intervals, p-values, a synthetic power table and original code are published; no clips, file names, cat or owner codes, features or per-cat values. No other external inputs. |
| 2026-12-22 | @lazarevtill, [PR #31](https://github.com/lazarevtill/pets2human/pull/31) | C01, food against isolation F0 change | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 371 clips of 16 cats in 9 homes read locally, cut into core and handles, pitch-tracked, and food cores mixed in memory with the same cat's isolation background. Zenodo record CC BY-NC 4.0, which allows this non-commercial research use with credit; only aggregate numbers and unlabeled home values are published. S04 (CC BY 4.0 article, DiVA full text) read in full and cited: short quotations, table values and approximate readings of two figures; no data, figure or recording reused. |
| 2026-12-22 | @lazarevtill, [PR #32](https://github.com/lazarevtill/pets2human/pull/32) | C01 positive control, handles and the isolation room | [S03](#s03-catmeows) v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`): 357 of the 439 admitted clips scored, all 439 used for leave-home-out scaling; `extras.zip` not used. Zenodo record CC BY-NC 4.0, which allows this non-commercial use with credit. Changes: clips cut into handles and core and reduced to cepstral summaries, block means and counts. Only code and aggregates per numbered home are published; no audio, file names, codes, features, per-clip outputs or models. No other external input. |
| 2026-12-22 | @lazarevtill, [PR #34](https://github.com/lazarevtill/pets2human/pull/34) | [C01 abstention pilot](research/runs/2026-12-22-c01-abstention-pilot.md) | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`), the local copy already used by C01: 439 clips scored, `extras.zip` not used. Basis: the Zenodo record's CC BY-NC 4.0, which allows this non-commercial research use with credit. Clips were read, cut into C01's meow and handle segments and used for local, non-commercial logistic fitting. Only aggregate counts, scores, thresholds and intervals per numbered home, and original code, are published. No audio, file name, cat, owner or session code, feature, per-clip prediction or confidence, or model is published. |
| 2026-12-22 | @lazarevtill, [PR #35](https://github.com/lazarevtill/pets2human/pull/35) | C01, handles against the uncut recordings' background | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`) and `extras.zip` (MD5 `7663bb5e1de2c808beeb202a52dc99ab`, fetched again into a new folder): 439 clips admitted, 149 located in the 30 uncut recordings of its `sequences` folder, 40 scored; `other_vocalizations` not used. Zenodo record CC BY-NC 4.0, which allows this non-commercial use with credit. Clips and recordings were read locally and reduced to cepstral summaries and aggregate scores; only counts, scores and levels per numbered home are published, no audio, identifiers, features or positions. |
| 2026-12-22 | @lazarevtill, [PR #36](https://github.com/lazarevtill/pets2human/pull/36) | [C01, editing batch audit](research/runs/2026-12-22-c01-archive-batch-confound.md) | S03 v1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`), CC BY-NC 4.0, which allows this non-commercial use with credit: zip entry dates and CRCs and the WAV chunk headers of the 439 clips C01 admits read locally, plus two level measures per clip. Reduced to counts and statistics; no audio, file names, cat or owner codes, dates or per-file rows published. No other external inputs. |

## Source ledger

| ID | Original credit and stable link | Material and terms |
| --- | --- | --- |
| S01 | Lekhak, Wang, Dang and Zhu, [DogSpeak authors' release](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset) | Web bark sequences with identity and metadata, not situation labels. The [pinned card](https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset/blob/34c9047dcff6744700ce772d6acb313884ba8b14/README.md#license) states [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Used in T-6 at revision `34c9047dcff6744700ce772d6acb313884ba8b14`. **Open gap:** the clips come from YouTube and TikTok channels. On 2026-12-21 the pinned card, the [authors' repository README](https://github.com/Lekhak123/DogSpeak-A-Canine-Vocalization-Classification-Dataset) (`75b4373`) and the full text of S12 were searched. They state the license and that a web crawler collected the videos, but say nothing about the channel owners' permission or platform terms. The authors were not asked. On 2026-12-21 the project owner, told of this gap, allowed local, non-commercial analysis and training for T-6 on the basis of the authors' license. Later that day the owner accepted the same license as the basis for new local, non-commercial analysis and training, under [these conditions](#s01-dogspeak-reuse). The gap itself stays open, and publishing audio, features or models needs its own decision. |
| S02 | Cuaya and coauthors, [dataset paper](https://www.nature.com/articles/s41597-026-09095-x) and [Zenodo release](https://doi.org/10.5281/zenodo.23806945) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) confirmed for the 2026-10-30 release. [D01 use and credit](#s02-dog-play-pant). |
| S03 | Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello, [CatMeows 1.0.2](https://doi.org/10.5281/zenodo.4008297) | Cat, owner and session metadata and recorded situations. The Zenodo release specifies [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The [dataset paper](https://doi.org/10.1007/978-3-030-67835-7_20) mentions CC BY 4.0. Follow the [archive terms and citation instructions](#s03-catmeows) for each use. No new recording interventions. |
| S04 | Schötz, van de Weijer and Eklund, [context and cat meow prosody](https://doi.org/10.1016/j.applanim.2023.106146) | Research reference, not a reuse license for underlying audio. |
| S05 | Abzaliev, Pérez-Espinosa and Mihalcea, [dog-bark classification](https://aclanthology.org/2024.lrec-main.1432/) | Prior method and tasks, not permission to obtain its corpus. |
| S06 | DenisSergeevitch and contributors, [whales2human](https://github.com/DenisSergeevitch/whales2human) | Reference for the task queue, source and discovery records, and contributor/maintainer sequence. No whale recordings or results reused. |
| S07 | Creative Commons community, [Creative Commons attribution guidance](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution) | Reference for source, creator, license and modification notices; no text or media republished. |
| S08 | Ntalampiras and coauthors, [context classification of cat vocalizations](https://doi.org/10.3390/ani9080543) | Prior result on the S03 recordings, CC BY 4.0 article. Cited, not copied; read as abstract and result excerpts, not in full. |
| S09 | Stowell, Petrusková, Šálek and Linhart, [identification across recording conditions](https://doi.org/10.1098/rsif.2018.0940) | Method reference: test background-only audio to expose recording confounds. Cited only; no text or data reused. |
| S10 | sbor3937, [MeowSense](https://github.com/sbor3937/MeowSense) | Cat-held-out scores on S03, cited as reported on 2026-12-21 (commit `cdefdc5`). No license detected by GitHub, so no code or data reused. |
| S11 | ATHARV-IIT-BOMBAY, [meow-decoder](https://github.com/ATHARV-IIT-BOMBAY/meow-decoder) | Cat-held-out scores on S03, including a quietest-20% control, cited as reported on 2026-12-21 (commit `6c37cd5`, MIT). No code or data reused for C01; T-18 counted homes and situations in its clip list. |
| S12 | Lekhak, Wang, Dang and Zhu, [DogSpeak paper](https://doi.org/10.1145/3746027.3758298), ACM Multimedia 2025 | How S01 was collected, denoised and split. [Author copy](https://kenzhu2000.github.io/papers/acmmm25-dogspeak.pdf): collection sections read in full, the rest by keyword search and excerpts, results tables not read. Cited only. |
| S20 | Szenczi and coauthors, [kitten separation calls over time](https://pubmed.ncbi.nlm.nih.gov/37805083) | Prior finding, cited only. Abstract and excerpts read. |
| S21 | Scheumann and coauthors, [kitten isolation calls](https://pmc.ncbi.nlm.nih.gov/articles/PMC3551667) | Prior finding and the source of the 25% margin, which compares handled with undisturbed kittens. Cited only. |
| S22 | Massenet and coauthors, [puppy whines during separation](https://doi.org/10.1098/rstb.2024.0022) | Prior finding, cited only. |
| S23 | Siebert and coauthors, [dwarf goat isolation calls](https://doi.org/10.1016/j.applanim.2011.01.003) | Prior finding, cited only. |
| S24 | Green and coauthors, [infant cries within a bout](https://doi.org/10.1111/j.1467-8624.1998.tb06187.x) | Prior finding, cited only. Abstract read. |
| S25 | Watson and coauthors, [meerkat call bouts](https://doi.org/10.1098/rsos.241351), 2024 | Prior finding, cited only. |
| S30 | Faragó and coauthors, [Dogs’ reactions to motivations and emotions in conspecific and heterospecific vocalizations](https://doi.org/10.1038/s41598-026-46906-y), 2026 | [Supplementary table and analysis](#s30-listener-reactions), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). |
| S31 | Nieuwenhuis, Forstmann and Wagenmakers, [erroneous analyses of interactions](https://doi.org/10.1038/nn.2886) | Method reference, cited only. |
| S32 | Kroodsma, [pseudoreplication in playback experiments](https://doi.org/10.1016/S0003-3472(05)80180-0) | Method reference, cited only. |
| S33 | Huber and coauthors, [dogs' responses to human and dog emotional sounds](https://doi.org/10.1007/s10071-017-1092-8) | Prior finding, cited only. |
| S35 | De Gregorio and coauthors, [rhythm in ape and human laughter](https://doi.org/10.1038/s42003-026-10499-z), 2026 | Prior finding, cited only. |
| S36 | Jadoul and coauthors, [assumptions of rhythm-ratio analyses](https://doi.org/10.1111/nyas.70037) | Method reference, cited only. |
| S37 | Huang and coauthors, [vocal sequencing in marmosets](https://doi.org/10.1101/2022.08.03.502601), preprint | Prior finding, cited only. |
| S38 | Taylor, Reby and McComb, [dog growls in play and aggression](https://doi.org/10.1111/j.1439-0310.2009.01681.x) | Prior finding, cited only. |
| S40 | Russo, Schild and Knörnschild, [individual information in meows and purrs](https://doi.org/10.1038/s41598-025-31536-7), 2025 | Prior finding, cited in T-9. T-18 counted cats and dates in its supplement, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). |
| S41 | Sedova and coauthors, [identity in meows of captive feral cats](https://doi.org/10.1163/1568539x-bja10239), 2023 | Prior finding, cited only. Abstract read. |
| S42 | Schalz, Meekings and Dickins, [people telling cats apart by meow](https://escholarship.org/uc/item/304034cn), 2021 | Prior finding, cited only. |
| S43 | Prato-Previde and coauthors, [human classification of cat vocalizations](https://doi.org/10.3390/ani10122390), 2020 | Source of the one-month gap between sessions for the ten cats. Cited only. |
| S44 | Wallington and Lighten, [recording context in acoustic re-identification](https://doi.org/10.64898/2026.10.08.757537), preprint, 2026 | Method reference, cited only. |
| S45 | van Toor, Qazi and Paladini, [feline age prediction](https://doi.org/10.1038/s41598-025-17986-z), 2025, with a [public repository](https://github.com/aster-droide/feline-age-prediction) | Cropped meows labeled by age, cat and recording number. The [repository license](https://github.com/aster-droide/feline-age-prediction/blob/3d02295bef1500d2b2500a124596f77010181391/license) states CC BY 4.0. The consent wording and some Freesound origins leave the terms for this project's use unresolved. |
| S46 | Demartsev and coauthors, [vocal turn-taking in meerkats](https://doi.org/10.1016/j.cub.2018.09.065), 2018 | Prior finding, cited only. |
| S47 | Rooney, Bradshaw and Robinson, [dogs' responses to human play signals](https://doi.org/10.1006/anbe.2000.1661), 2001 | Prior finding, cited only. |
| S48 | Mitchell, [commands as play signals in dog–human play](https://doi.org/10.1007/s10071-021-01469-5), 2021 | Prior finding, cited only. |
| S49 | Ritwika and coauthors, [bursts in infant and caregiver voices](https://arxiv.org/abs/2505.01545), 2025 | Method reference, cited only. |
| S50 | [Bursty child-directed speech and infant vocalizations](https://arxiv.org/abs/2603.23797), 2026 | Prior finding, cited only. |
| S51 | Faragó, Surányi, Bensaali-Nemes, Ferrando, Szatlószki and Andics, [dogs tuned to conspecific vocalizations](https://doi.org/10.1007/s10071-026-02074-0), Animal Cognition 29:62, 2026 | Playback event table for 40 dogs, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Read and counted in the T-19 audit; not used as test data. |
| S52 | ArlingtonCL2, [Canine Age Transition Vocalization Dataset](https://huggingface.co/datasets/ArlingtonCL2/Canine-Age-Transition-Vocalization-Dataset), revision `39195df8` when credited | Web-video dog clips with age and breed. The card states [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). **Open gaps:** no documented permission from the video owners; overlap with S01 unknown. Metadata only. |
| S53 | Kawaguchi, Virányi, Faragó, Huber and Völter, [cross-modal perception of puppies and adult dogs](https://doi.org/10.1037/com0000385), 2024, with a [data record](https://data.mendeley.com/datasets/6skk6w8tnb/1) by Kawaguchi | Data record states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Record page read; files and paper not opened. |
| S54 | DataCite, [public metadata search](https://support.datacite.org/docs/api) | Dataset titles, creators and licenses, [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Used to list candidate records. |
| S55 | Hugging Face, [dataset search](https://huggingface.co/datasets) | Names and public cards of listed datasets. Each set keeps its own license; none is reused here. |
| S61 | Hirsch, van de Weijer and Schötz, [cat–human communication pilot](https://portal.research.lu.se/files/239402649) | Recordings of 19 cat–person pairs, not released. The paper plans a CC BY-NC release. Paper read; no data obtained. |
| S62 | Museum für Naturkunde Berlin, [Animal Sound Archive](https://suche.tierstimmenarchiv.de/) | 147 domestic-cat records; 53 state CC BY-SA, 7 CC BY-NC-SA and 87 no terms. Some 1950s sessions distressed the animals. [GBIF](https://www.gbif.org/dataset/b7ec1bf8-819b-11e2-bad2-00145eb45e9a) states different terms for the same files. Record text only. |
| S63 | Van Belle, [video clips of a thesis on cats in multi-cat homes](https://doi.org/10.17605/osf.io/94bn3), 2026 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Record page read; clips and thesis not opened. |
| S64 | Silero Team, [Silero VAD 6.3](https://pypi.org/project/silero-vad/6.3/) ([code](https://github.com/snakers4/silero-vad)) | Speech detector, [MIT](https://github.com/snakers4/silero-vad/blob/master/LICENSE). Run unchanged; not redistributed. |
| S65 | Google, [YAMNet for LiteRT](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) | Sound classifier trained on AudioSet, [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged; not redistributed. |
| S66 | Peng and coauthors, [D-FINE](https://github.com/Peterande/D-FINE), small COCO model [as packaged for Transformers](https://huggingface.co/ustc-community/dfine-small-coco), revision `f79e65b5` | Object detector, [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged; not redistributed. |
| S67 | Megvii, [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX), small model [as packaged by OpenCV](https://huggingface.co/opencv/object_detection_yolox) | Object detector used as a second opinion on one dog, [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Run unchanged; not redistributed. |
| S84 | ArlingtonCL2, [Barkopedia challenge](https://uta-acl2.github.io/barkopedia.html) sets: [breed](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia_DOG_BREED_CLASSIFICATION_DATASET) `34eccdb6`, [age group](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia_DOG_AGE_GROUP_CLASSIFICATION_DATASET) `091bac65`, [individual dog](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia_Individual_Dog_Recognition_Dataset) `b6682b12` | Bark clips with breed, age-group or dog-number labels. Each card states [MIT](https://opensource.org/license/mit). **Terms conflict:** 90.0% of breed clips and 99.8% of individual-dog clips are byte-identical to S01 files, which S01's card licenses CC BY-NC-SA 4.0, with no documented permission from the video owners. Listings and label tables only; for any audio use, follow S01's terms and gap. |

For a new use, record the exact version/checksum, auditable subset identifier, relevant
terms, collection and annotation credits, transform and role in the test. Link reused
entries and note explicitly if no external material was used. Keep source files outside Git.

### S03 CatMeows

Luca Andrea Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana
Mattiello, [CatMeows 1.0.2](https://doi.org/10.5281/zenodo.4008297).
Apply [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for noncommercial
scientific research on the archive. Acknowledge the authors. For scientific publication,
the archive asks for the most relevant of two citations.

- Ludovico et al., [CatMeows: A Publicly-Available Dataset of Cat Vocalizations](https://doi.org/10.1007/978-3-030-67835-7_20), 2021.
- Ntalampiras et al., [Automatic Classification of Cat Vocalizations Emitted in Different Contexts](https://doi.org/10.3390/ani9080543), 2019 (S08).

The archive states narrower terms than the dataset paper. See the use log for the
subsets and transformations in PRs #1, #8 and #9. Keep all identifiers private.

### S30 Listener reactions

Tamás Faragó, Lilla Kocsis, Beatrix Laczi, Irene Rojas Atares, Paula Pérez Fraga,
Morgane Audiguier, Soufiane Bel Rhali, Katie E. Slocombe, Enikő Kubinyi and Attila
Andics, [Scientific Reports, 2026](https://doi.org/10.1038/s41598-026-46906-y).
The [B01 run](research/runs/2026-12-21-dog-call-reactions.md) reduced the published trial
table to counts, applying the authors’ exclusion. Follow [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
for the cited supplement, subject to any separate file notices. Do not include the named
rows or assume that this basis applies to the original playback sounds.

### S50 Citation

Margaret Cychosz and Adriana Weisleder, [Infrequent Child-Directed Speech Is Bursty and May Draw Infant Vocalizations](https://arxiv.org/abs/2603.23797), 2026. Cited for prior work only.

### 2026-12-21 · Goal clarification

[PR #5](https://github.com/lazarevtill/pets2human/pull/5), @lazarevtill: original project wording; no external material used.

### S01 DogSpeak reuse

[PR #17](https://github.com/lazarevtill/pets2human/pull/17), 2026-12-21. The project owner, @lazarevtill, accepts the authors' [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
license as the basis for **local, non-commercial analysis and training** on S01. This is
a project decision, not legal clearance. A run needs no further decision from the owner if it:

- pins the dataset revision, credits the authors and their paper (S12), links the license and says what was changed;
- stays non-commercial;
- publishes only aggregate results and original code; and
- repeats in its run record that the published sources do not document permission from the video owners.

**Publishing clips, features or trained models is a separate decision.** The license allows sharing adapted
material non-commercially, with credit and under the same license. It covers only the rights the authors have
authority to license, and this project's MIT license would not apply to that material. T-6 keeps its own
[earlier decision](research/runs/2026-12-21-dogspeak-split-inflation.md#source-gap-and-owner-decision). No external
material was used for this change.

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

[B01 play sessions](research/runs/2026-12-21-b01-play-human-response.md) used files 04 and 05 only: annotated
intervals were placed on a 100 ms grid and compared by dog and recording date.
