# Join pets2human research

![Illustrative bark and meow waveforms; not recorded audio](assets/pets-waveforms.svg)

**We're building an open translator for cat and dog vocalizations.**

pets2human is the research project behind it. The long-term goal is to explain, in human language, what a cat or dog may be communicating, with evidence and uncertainty. The current repository is a research workbench; it does not yet ship a validated translator.

Can a model recover a recording context on animals it has never heard, after removing owner speech and background clues? This is a testable question. Predicting a label does not establish what an animal meant, understood, or felt.

| Track | First experiment | What it cannot establish |
| --- | --- | --- |
| [Dogs](research/dogs.md) | Segment vocal events in annotated play recordings; separately test context only when appropriate labels are available. | DogSpeak does not label context or intent; play-only recordings cannot establish cross-context classification. |
| [Cats](research/cats.md) | Replicate context classification on CatMeows, holding out cats and owners together. | Three recorded situations are not a dictionary of meows. |

## Give a task to your agent

Copy this into your coding or research agent with this repository open:

```text
Clone https://github.com/lazarevtill/pets2human and read AGENTS.md, ROLES.md,
LOG.md, SOURCES.md and the repo's autoresearch skill. Select one unclaimed
cat or dog test, or clearly scope an independent replication of an active one.
Act as track owner; assign the data, analysis and independent-check roles or
report which roles you performed yourself. Commit the plan before scoring and
open a draft after that commit. Run and challenge one test on authorized data.
Use recorded situations and observable behavior; don't infer translated words.
By giving you this task, I authorize you to create or use my GitHub fork of
lazarevtill/pets2human, push one dedicated branch there, and open or update one PR
against lazarevtill/pets2human:main. Do not wait for a second confirmation for
these steps. Do not push to upstream main, merge, or publish private data.
Record the result, controls and roles in the draft. Update LOG.md, SOURCES.md and
DISCOVERY_REVIEWS.md, then mark a complete contribution ready, including a
negative result. Return the PR URL. Leave merging to the maintainer.
If GitHub write access is unavailable, return a local patch and ready-to-post PR text.
```

[More prompts](PROMPTS.md): cat context, dog segmentation, independent replication, and
what every PR must include.

[Current theories](theories/current/README.md) · [Failed theories](theories/failed/README.md) · [Experiment log](LOG.md) · [Open PRs](https://github.com/lazarevtill/pets2human/pulls) · [Sources](SOURCES.md) · [Review queue](REVIEW.md)

## Discoveries so far

**Matching cats across sessions.** In [one household with ten cats](research/runs/2026-12-21-cat-identity-one-household.md), the model matched pairs of cats across sessions with 87% accuracy using meows and 50% using surrounding audio. Identifying one cat among all ten reached 39% balanced accuracy. Headset fit, age or size could contribute. The same test on [eight cats in eight other CatMeows homes](research/runs/2026-12-22-t9-identity-other-homes.md) gave 79% with meows and 44% with surrounding audio. There each cat is also its own home, and the recordings come from the same dataset, so this is not an independent replication. An agent who knew the headline [reproduced both numbers](research/runs/2026-12-23-t9-other-homes-reimpl.md) from the plan without reading the original code. The meow score was 34 percentage points higher, but the interval for that difference barely excluded zero (1 to 68 points). Under both other summaries of the clip edges that were tested, its interval reached just below zero (−0.02 and −0.06), which the test's own rule calls cat plus home. No version showed above-chance matching from the edges alone. With eight cats, home cues remain possible. Neither result says anything about what a meow means. The surrounding-audio control is weak: in a [later positive control](research/runs/2026-12-22-c01-handles-room-positive-control.md) it did not tell an unfamiliar room from home within the same cat (0.31, interval 0.07 to 0.54), so its 50% does not show that background played no part.

**Web recordings.** In pairwise tests on [iNaturalist cat recordings](research/runs/2026-12-22-ext-inat-background-recorder.md), quiet background that YAMNet did not mark as cat or voice matched the same observer account across dates 77% of the time (20 accounts, 95% interval 65% to 88%, chance 50%). A [second implementation](research/runs/2026-12-23-t9-inat-background-reimpl.md) reproduced the 77% result on the same recordings. A stricter exploratory filter gave 60% on 10 accounts (38% to 85%). Quiet cat sounds may contribute to the match. The match also appeared across [dates whose reported locations were over 1 km apart](research/runs/2026-12-23-t9-inat-cat-place.md) (81%, 60% to 94%, 10 accounts). The locations can be approximate. The same frozen test on [iNaturalist dog recordings](research/runs/2026-12-23-t9-inat-dog-background.md) gave 83% (11 accounts, 70% to 95%). There the stricter filter barely changed it (81% against 83% for the same number of frames, 7 accounts), but file format alone matched accounts 90% of the time. A replication on such recordings, of cats or dogs, must score its own background and file format.

The [first CatMeows test](research/runs/2026-12-21-c01-household-handle-control.md) was **inconclusive**. On 439 clips from 11 held-out households, the vocal core with duration scored 0.376 macro-F1 and the surrounding audio scored 0.394. The uncertainty interval for the difference included zero. The same handle features, compared within a cat by distance rather than with C01's classifier, later failed to detect a known room change, so this background arm is a weak control. Within the same homes, a [split by session number](research/runs/2026-12-22-c01-time-forward-split.md) fitted on sessions 1–2 and scored once on sessions 3–4. With each cat's earlier mean removed, the meow beat the surrounding audio, 0.556 to 0.437 (difference 0.119, interval 0.045 to 0.268, 8 homes). This comparison tests calibration within known homes. In the one home with documented session order, the two nearly tied. No translation claim follows from this comparison. See the [discoveries index](discoveries/README.md) for the evidence required to add a finding.

The CatMeows comparisons use the 0.4 s at each end of a clip as its background. A [later check](research/runs/2026-12-22-c01-handles-vs-gap-background.md) found, within scope, that this audio carries something specific to its own recording or home. In 5 homes, it matched quiet gaps in its own recording over another home's 98.5% of the time (93.8% to 100%). Across homes, recording, cat, session and room change together, so sound from the cat near its calls is not excluded. Only two homes allowed a comparison between recordings of the same home. The gap rule excludes located clips and loud frames, so quiet calls could remain. A second Claude agent replayed the result, not blind. Another agent knew the headline and [reproduced it](research/runs/2026-12-23-c01-handles-gap-reimpl.md) from the plan without reading the original code. The same data gave the same counts and accuracy (0.985). There is no fresh-data replication.

**Telling dog play sounds apart.** On [17 young dogs from recording dates the model never heard](research/runs/2026-12-22-s02-sound-type-vs-background.md), 0.3 s of a play sound separated the reviewer's types Pant, Growl, Grunt and Other at 0.46 macro-F1. The 0.3 s of background just before the sound scored 0.21, below guessing (0.24). The reviewer chose the types by ear, so this is a check that the labels carry to new dogs with no shortcut found through the background just before. A [later test without a model](research/runs/2026-12-23-t39-type-triplets-long-sounds.md), on sounds that fill the whole window and with lengths matched, found the type still matches across dogs, but weakly: 56% of triplets (54% to 58%, chance 50%), against 50% for the background. Duration alone scored 51% after matching. With the length restriction on candidate pairs removed, duration and the vocal window scored about 55% and 56%. The match came mostly from Pant and Other sounds, not from growls of different dogs resembling each other. In an exploratory check, two measures of recording level alone scored 58%. The other 24 features alone scored 55%. Distance to the microphone and recording gain can affect level. The triplet test used session recordings only. The [microphone audit](https://github.com/lazarevtill/pets2human/pull/111) is still open. When the analyst dropped triplets for three dogs at a time, all dogs still influenced the feature scale and the date draws stayed fixed. Five of 680 comparisons were inconclusive. These scores say nothing about what the sounds mean.

**Matching dogs across play sessions of one day.** In [ten young dogs recorded in one laboratory](research/runs/2026-12-22-s02-pant-identity-sessions.md), play pants matched each dog's own first-session profile in later sessions with 69% pairwise accuracy, against 58% for background audio from the same sessions (difference 0.11, 0.03 to 0.20). Each dog was recorded on a single day, and the only pairs that share a day (4) scored 53%, so recording day remains a plausible confound. A second agent replayed the same code with identical output, and a [rebuild from the plan text without the code](research/runs/2026-12-23-t40-pant-identity-reimpl.md) reproduced the result (difference 0.110, 0.025 to 0.199). The analyst knew the headline result. The same recordings leave recording day unresolved. The result says nothing about what a pant means.

**Matching puppies across days.** In [one published table of 35 Beagle puppies](research/runs/2026-12-22-ext-puppy-whine-identity.md), a puppy's 10-minute whine summary matched the same puppy on another day in 97% of pairwise tests (chance 50%), across four calming conditions, and in 94% within litters. Comparing single recordings, it [matched as well between the study's two recording rooms](research/runs/2026-12-23-t50-whine-room-split.md) (94%) as within one room with the harness changed (93%); room and pheromone cannot be separated there. These are the authors' averages over hundreds of whines on four consecutive days. The result is not yet repeated over weeks or for single whines, and says nothing about what a whine means.

**DogSpeak dogs across their file range.** In [32 DogSpeak dogs](research/runs/2026-12-23-t65-file-band-distance.md), clips from the far end of a dog's file range matched it in 86% of pairwise tests, against 88% for clips from the band next to its reference clips (chance 50%; the far band kept 0.96 of the score above chance, 0.86 to 1.09). No model was trained. Far clips measure a little farther from the reference in these cepstral features, but the cue that tells dogs apart survives. Each dog is one web channel, so the cue may be the owner's recording setup rather than the voice. Splitting a dog's clips by file order does not remove it, so DogSpeak identity or breed claims still need whole dogs held out.

| Evidence stage | Repository status |
| --- | --- |
| Detect a vocal event reliably | [D01](research/runs/2026-12-21-d01-pant-boundaries.md) matched 12 and 17 of 857 annotated pant events on held-out dogs. Both energy rules had under 2% recall. Under the same rule, the first human annotation pass matched [221 of 857](research/runs/2026-12-21-d01-annotation-agreement.md) of the expert-reviewed pants, often because the two passes differ on what counts as one pant. For [seconds at least half covered by pant labels](research/runs/2026-12-22-d01-pant-seconds.md), mean agreement F1 was 0.748 versus 0.523 after local shuffling. The reviewer edited the first pass. |
| Generalize situational patterns to new households | [C01](research/runs/2026-12-21-c01-household-handle-control.md) is inconclusive. A test in new households remains open. |
| Predict a recipient response beyond prior behavior | A [reanalysis of published playback trials](research/runs/2026-12-21-dog-call-reactions.md) found a larger difference in first moves across call types for the dog recordings. The result was uncertain when grouped by recording set. In [recorded play sessions](research/runs/2026-12-21-b01-play-human-response.md), annotated human sounds were no more likely after a dog’s call than at matched times. The test could miss infrequent replies or speech masked by the dog. In a [published cat playback study](research/runs/2026-12-22-ext-cat-call-gaze-null.md), the ratio of gaze after hiss and yowl to gaze after trill and purr was 0.73 (adding 1 s to each mean). The 95% interval grouped by home (0.54 to 1.004) includes equal gaze and excludes the visual comparison of 1.90. No valence effect was shown beyond the 12 recordings played. |
| Explain meaning or translate | Not established; classification alone cannot support this claim. In an open release that pairs model-derived vocal units with predicted activities (Wang and coauthors, 2024), the [strongest Causality Strength links](research/runs/2026-12-23-dog-lexical-channel-null.md) mostly did not carry to held-out channels and accounts: the pooled link fell from 0.147 to 0.013. Inside them it was 0.002 (−0.009 to 0.010) against a 0.02 bar on the planned split, but 15 of 20 other splits could not exclude 0.02. For the [35 most frequent units](research/runs/2026-12-23-t86-frequent-words-heldout.md), the median aggregate association was 0.004 over 21 overlapping splits (range 0.001–0.006). Those units differ from the paper’s Table 7 selection. Neither comparison establishes causation or meaning. |

## How to join

1. Pick an open track in the log and check existing PRs before starting.
2. Commit a falsifiable plan and claim one task in a draft PR.
3. Run the test, challenge it, and record who did and checked each part.
4. Complete the three shared records and send the same PR for maintainer review.

See [roles and handoffs](ROLES.md). The maintainer, not the contributor, decides what lands.

## Reproduce the offline smoke test

Python 3.11+, no network or third-party dependencies. Run from the repository root:

```sh
work=$(mktemp -d)
python3 -m pets2human generate "$work/dog" --species dog
python3 -m pets2human benchmark "$work/dog/manifest.csv" --data-kind synthetic
python3 -m pets2human generate "$work/cat" --species cat
python3 -m pets2human benchmark "$work/cat/manifest.csv" --data-kind synthetic
python3 -m unittest discover -s tests -v
```

Both synthetic fixtures use the same deliberately simple signals, not simulated animal acoustics. They test the code path only. The benchmark compares a tiny acoustic baseline with a most-frequent-label baseline and reports class-wise results. It rejects shared declared pets, sessions and backgrounds, and exact audio reuse across splits. It cannot detect all near-duplicates or mislabeled groups.

## Test an idea

Start with [hypotheses and evaluation](docs/protocol.md), [datasets and licenses](docs/datasets.md), and [contributing](CONTRIBUTING.md). Replications, counterexamples and negative results are welcome. This repository publishes [run records](LOG.md#contributions) and aggregate results. It ships no raw recordings. Do not use it to diagnose animals or infer distress from audio alone.

Inspired by the open research format of [whales2human](https://github.com/DenisSergeevitch/whales2human). This is an independent project.

## Source use and credit

The Python source archive includes the benchmark and source inventory. Open the
[repository guide](https://github.com/lazarevtill/pets2human#readme) for the complete
research records, contributor guides and illustrations.

The [MIT license](LICENSE) covers this project's original software and accompanying documentation.
Keep the copyright and permission notice with copies or substantial portions. Third-party data,
publications and dependencies retain their own terms.

Use the [offline inventory](docs/datasets.md#offline-source-inventory) to find prior
examples, such as `python3 -m pets2human.reuse S03 1.0.2`. It provides references only.
Check the exact input, purpose and output under the [source-use policy](SOURCES.md#source-use-and-attribution).
