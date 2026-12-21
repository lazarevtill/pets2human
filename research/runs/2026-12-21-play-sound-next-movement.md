# Run: can the type of a dog's play sound be tested against its next movement?

- Status: **blocked** for growls and barks: too few of them, even if every sound had usable video. A wider comparison is possible but needs a person to check the video.
- Species and scope: dogs; S02 only. Feasibility check on the five explored dogs and the printed totals. This run read no label, sound or video of the 12 reserved dogs. They are not fresh, though: [D01](2026-12-21-d01-pant-boundaries.md), [B01 play sessions](2026-12-21-b01-play-human-response.md) and [T-11](2026-12-21-play-pant-rhythm.md) already scored them.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
- Date: 2026-12-21. Runtime: Python 3.13 or newer, standard library
- Command: `python -m experiments.s02_movement_power "05 Metadata.csv" "04 Annotations.zip"`
- **No plan was frozen, because no hypothesis was tested.** Whether sound type predicts movement was not calculated for any dog.

## Why

[T-11](2026-12-21-play-pant-rhythm.md) ended by proposing to test sound type and order against the dog's next movement, coded from video with the sound off.
This run asks whether S02 can carry that test before anyone freezes a plan and scores the reserved dogs again, this time on movement.

## Answer

**Not for pants against growls and barks.** The [data paper](https://www.nature.com/articles/s41597-026-09095-x) (S02, Table 2) prints
how often each sound occurs. Taking away the explored dogs leaves this for the 12 reserved dogs:

| Sound | Events | Dogs |
| --- | --- | --- |
| Pant | 857 | 12 |
| Growl | 81 | 8 |
| Bark or yelp | 48 | 5 |
| Grunt | 103 | 9 |
| Moan | 23 | 3 |

Each dog has to be compared with itself. With only five usable dogs, the exact test cannot go below p = 0.0625, however strong the effect.
In simulations with a true difference of half a standard deviation, the test finds it this often at p < 0.05:

| Comparison with pants | Every sound has usable video (best case) | 35% or 50% of sounds do |
| --- | --- | --- |
| Growls and barks | 50% to 78% | 2% to 44% |
| All voiced sounds: adds grunts and moans | 90% to 98% | 54% to 82% |

Even the best case leaves growls and barks below the usual 80%. **Losing video makes it much worse, and how much video the reserved dogs have is unknown.**

**What goes into the simulation.** The counts above; sounds spread evenly or unevenly over dogs, which gives each range; a difference between dogs of 0.3
standard deviations; at least four usable sounds of each kind per dog; 400 runs per setting. All but the counts are assumptions.
Subtracting dogs from the printed totals is only right if no dog is in both groups. The script checks that from the metadata, before opening any labels.
[Every setting and result](2026-12-21-play-sound-next-movement.json).

## What the video suggested (exploratory, not reproducible from this repository)

A second agent measured this once on the explored dogs with an open detector that draws boxes around dogs. Nobody looked at the boxes, the video was
deleted, and the measuring scripts are not published here. **Treat these figures as a first impression, not evidence.** They only motivated the 35% and 50% settings.

- **Finding the dog:** a box in 75% and 69% of frames for the two camera views, from 16% to 94% by session. For three of the five dogs the two
  views agreed fairly well on how much the dog moved (rank correlation 0.68 to 0.83 in four sessions). For a fourth they agreed poorly (0.35), and the fifth had too little data.
- **Usable sounds:** 189 of 437 pants and 41 of 117 growls had movement one second before and after. For growls with no other
  sound type within a second, 3 were left. One dog's video was coded for only its first two minutes, which lowers the pant count.
- **Missing video:** the combined video covers 1,907 of 2,515 annotated seconds. One session is absent and another dog has 61 of 408 seconds.
- **Timing:** the video's sound could be lined up with the annotated sound. Whether the *picture* matches the sound within a tenth of a second could not be shown.

## A rival explanation built into the labels

A link between sound and movement could come from the labeling. The paper says a bark is "accompanied with quick mouth opening
and closing", and one or both of two people who labeled or reviewed the sounds were in the room for every session. It does not say whether labelers
were blind to the play. Labels made without seeing the play would remove this doubt.

## Check

A second agent did the feasibility study. The track owner then wrote the published count and simulation separately, from the stated assumptions. The counts
are identical. For the 35% and 50% settings the ranges are 2% to 44% and 54% to 82% here, against 4% to 45% and 55% to 86%. The best case was run once. Both are the same model.
[Tests](../../tests/test_s02_movement_power.py) check the exact test's floor, that only four recording dates are read, and that a dog on both sides is refused.

## Limits

- The simulation assumes how sounds spread over the reserved dogs. Their labels were not opened to find out.
- Video coverage of the reserved dogs is unknown. Losses like those above would lower the figures.
- The first agent began with a video library whose package includes GPL parts while stating LGPL. It dropped that library and measured everything again with
  OpenCV. It also did not record digests for a few raw camera files used only to check their length.

## Next test

On new recordings with more growling and barking dogs, compare movement after growls and barks with movement after pants, with sound labels made blind to the play.

With S02 alone, pants against all voiced sounds is the only version with a fair chance. It would first need a person to confirm, for each dog,
that picture and sound match and that the boxes sit on the dog. It also leans on grunts, and the paper names pant–grunt among the pairs its two experts labeled differently.
The reserved dogs' sound labels were already used in three tests, so a positive result would still need new dogs to confirm it.

## Handoffs and track record

- Track: T-11 follow-up, [PR #22](https://github.com/lazarevtill/pets2human/pull/22). Parent: [T-11](2026-12-21-play-pant-rhythm.md), [PR #11](https://github.com/lazarevtill/pets2human/pull/11)
- Track owner, published script and write-up: Claude Code (Opus 5.5). Video measurements: a second Claude Code agent, which also checked licenses.
- Video, audio and boxes were deleted. Only counts are published.
- Shared records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none.
