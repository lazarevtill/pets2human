# pets2human

Open bioacoustics research on dogs and cats. **Not a translator.**

Can a model recover a recording context on animals it has never heard, after removing owner speech and background clues? This is a testable question. Predicting a label does not establish what an animal meant, understood, or felt.

| Track | First experiment | What it cannot establish |
| --- | --- | --- |
| [Dogs](research/dogs.md) | Segment vocal events in annotated play recordings; separately test context only when appropriate labels are available. | DogSpeak does not label context or intent; play-only recordings cannot establish cross-context classification. |
| [Cats](research/cats.md) | Replicate context classification on CatMeows, holding out cats and owners together. | Three recorded situations are not a dictionary of meows. |

## Give a task to your agent

Copy this into your coding or research agent with this repository open:

```text
Read AGENTS.md and follow .agents/skills/autoresearch/SKILL.md in pets2human.
Choose one cat or dog question. Run one reproducible test against a plausible
alternative explanation, or audit a data blocker if the required inputs are
unavailable. Use authorized existing data and keep raw recordings out of Git.
By giving you this task, I authorize you to create or use my GitHub fork of
lazarevtill/pets2human, push one dedicated branch there, and open or update one PR
against lazarevtill/pets2human:main. Do not wait for a second confirmation for
these steps. Do not push to upstream main, merge, or publish private data.
Put the exact commands, result or blocker, and run record in the PR. Return its URL.
If GitHub write access is unavailable, return a local patch and ready-to-post PR text.
```

[More prompts](PROMPTS.md): cat context, dog segmentation, independent replication, and
what every PR must include.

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

Start with [hypotheses and evaluation](docs/protocol.md), [datasets and licenses](docs/datasets.md), and [contributing](CONTRIBUTING.md). Replications, counterexamples and negative results are welcome. This repository contains no animal recordings or real-data results. Do not use it to diagnose animals or infer distress from audio alone.

Inspired by the open research format of [whales2human](https://github.com/DenisSergeevitch/whales2human). This is an independent project.
