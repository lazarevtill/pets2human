# Run: can an open speech detector find the human voices in dog-play recordings?

- Status: **contradicted, exploratory**. Two open detectors miss most of the marked human sounds, both during dog sounds and outside them.
- Species and scope: dogs and people in S02 play sessions; five explored dogs, 8 recordings. This run did not read the 12 reserved dogs, but they are not fresh: [D01](2026-12-21-d01-pant-boundaries.md), [B01 play sessions](2026-12-21-b01-play-human-response.md) and [T-11](2026-12-21-play-pant-rhythm.md) already scored them.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
- Date: 2026-12-21. Runtime: Python 3.13 with [pinned packages](../../experiments/s02_speech_detectors_requirements.txt)
- Command: `python -m experiments.s02_speech_detectors DATA_DIR`
- **No plan was frozen.** This is a feasibility check for the next step of [B01](2026-12-21-b01-play-human-response.md), run on dogs already explored.

## Why

B01 found that people were not marked as making a sound more often after a dog's call. One rival explanation is that
the human annotator missed quiet speech under the dog's own sound. The next step was to label the speech again without seeing the dog labels.
Software would be blind to those labels by design. This check asks whether it hears people well enough.

## Answer

**It does not.** At the usual setting (score 0.5 or higher):

| Moment, as marked by the annotators | Length | Silero flags | YAMNet flags |
| --- | --- | --- | --- |
| Person, no dog sound | 156 s | 9.3% | 16.2% |
| Person during a dog sound | 148 s | 16.2% | 20.2% |
| Dog sound, no person | 1297 s | 0.3% | 0.1% |
| Neither | 293 s | 0.0% | 0.0% |

- **A looser setting does not rescue it.** If 5% of the time without a person may be flagged by mistake, Silero finds
  23% of person time outside dog sounds and 42% during them; YAMNet finds
  41% and 48%.
- **Copied voices are rarely found in either place (exploratory).** Stretches of human voice at least 0.3 s long and clear of dog sounds
  were copied, at their own loudness, into other moments of the same recording. Silero scored each moment without and with the copy:

  | Copies placed in | Stretches | Newly flagged with the copy | No longer flagged with it | Newly flagged, by dog |
  | --- | --- | --- | --- | --- |
  | A dog sound, no person | 128 | 12.1% | 0.3% | 33%, 21%, 22%, 0%, 5% |
  | Neither | 127 | 13.0% | 0.1% | 36%, 23%, 24%, 17%, 5% |

  This does not show whether dog sounds hide voices from the detector. The two rows use different moments, and one dog supplies 80 of the stretches.
- **It depends on the dog's session.** For the five dogs, Silero flags 47%, 20%, 9%, 0%, 1% of person time
  without a dog sound. One dog gives 61% of that time and another only 0.2 s, so the pooled figures lean on few dogs.

## What follows for B01

An automatic relabeling would miss most human sounds, so it cannot settle whether speech was missed under dog calls.
**B01 is unchanged.** The step still needs people: two listeners who cannot see the dog labels.

This does not show that the B01 labels are right, and it was not used to recompute the B01 result.

## Method

- **Data:** S02 session audio (file 03), annotations (04) and metadata (05), pinned by SHA-256 in [the script](../../experiments/s02_speech_detectors.py). First four shuffled recording dates, as in B01, D01 and T-11.
- **Detectors:** [Silero VAD 6.3](https://pypi.org/project/silero-vad/6.3/) (S64) gives a speech score every 32 ms.
  [YAMNet](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) (S65) scores windows of about 1 s; the highest of its speech, shout, whisper, laughter and singing scores is used.
- **Moments:** taken from the reviewed labels. "No dog sound" and "neither" also need the first annotation pass to agree, with a margin of 0.2 to 0.5 s.
- **Sound level:** the louder channel, scaled to near full volume. Copies last 0.3 to 1.5 s.
- **Seed:** 20261221. Aggregate output: [JSON](2026-12-21-s02-speech-detectors.json).

## Check

One Claude Code agent did this first with its own scripts, on the same recordings. The track owner then wrote the script published here from the
definitions, not from that code. Silero finds 9% in both and YAMNet 16% in both. For the copies, only the net change
can be compared: 12% in dog sounds and 13% in quiet here, against 10% and 13% in the first run. Newly and no longer flagged moments were counted separately only here. Both are the same model and used the same recordings, so this
is a repeat of the calculation, not new evidence. An early version of the published script averaged scores instead of counting them; the
comparison exposed it, and it was fixed before these numbers were written. [Tests](../../tests/test_s02_speech_detectors.py) cover the moment rules, the threshold, and a gain and a loss in the same stretch, on made-up labels.

## Reproduce

The download is about 390 MB; the run takes 2 to 5 minutes on 4 cores.

```sh
work=$(mktemp -d)
zenodo=https://zenodo.org/api/records/23806945/files
curl -fsSL "$zenodo/03%20Play%20session%20recordings.zip/content" -o "$work/03"
curl -fsSL "$zenodo/04%20Annotations.zip/content" -o "$work/04"
curl -fsSL "$zenodo/05%20Metadata.csv/content" -o "$work/05"
curl -fsSL https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/resolve/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675/yamnet.tflite -o "$work/yamnet.tflite"
pip download --no-deps --only-binary :all: silero-vad==6.3 -d "$work"
pip install -r experiments/s02_speech_detectors_requirements.txt
python -m experiments.s02_speech_detectors "$work" > "$work/result.json"
diff research/runs/2026-12-21-s02-speech-detectors.json "$work/result.json"
```

## Limits

- Five dogs, one laboratory. No interval is given, because five dogs are too few for a useful one.
- "Human" marks any human voice: speech, laughter or other vocal sounds ([paper](https://www.nature.com/articles/s41597-026-09095-x), Table 2). Caregivers were asked to make as little noise as possible, which may leave much of it faint.
- Only two general-purpose detectors were tried, without training them on this data. A model trained for this room might do better.
- The first agent also found that the first audio track is a mix of the other two for three dogs. This was not checked again.
- The first agent tested its setup once on a sample speech file that states no license. It was deleted, and no number depends on it.

## Next test

Two people label human speech in all 22 sessions of the reserved dogs from the existing audio, without the dog labels, with some planted clips to measure
what they miss. Freeze that plan before anyone listens. B01 already scored these dogs with the existing labels, so this would check that result, not confirm it on fresh dogs.
The [draft plan](https://github.com/lazarevtill/pets2human/pull/25) for [issue #23](https://github.com/lazarevtill/pets2human/issues/23) still requires maintainer approval and two listeners.

## Maintainer check

The four synthetic tests passed. From the published shares, the net increases are 11.8 percentage
points across 128 placements in dog sounds and 12.9 across 127 in quiet. These are descriptive
comparisons on different placements. The maintainer check did not rerun the acoustic models.

## Handoffs and track record

- Track: B01, [PR #21](https://github.com/lazarevtill/pets2human/pull/21). Parent: [B01 play sessions](2026-12-21-b01-play-human-response.md), [PR #7](https://github.com/lazarevtill/pets2human/pull/7)
- Track owner, analyst of the published script and write-up: Claude Code (Opus 5.5). First run: a second Claude Code agent. Data were fetched by both.
- Local copies of the audio are deleted after the run. Only aggregate shares are published.
- Shared records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none.
