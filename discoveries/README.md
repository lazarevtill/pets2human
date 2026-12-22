# Discoveries

| Proposed | Finding | Evidence | Strongest surviving confound |
| --- | --- | --- | --- |
| 2026-12-21, [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | In one home, ten cats' meows carried cat-specific cues that matched across sessions reported a month apart | [Run record](../research/runs/2026-12-21-cat-identity-one-household.md): CatMeows 1.0.2, 187 clips, 38 pairs of cats; pairwise accuracy 0.87 (0.72 to 1.00), chance 0.50; background 0.50; difference 0.37 (0.02 to 0.71) | Headset fit, age or body size of each cat. Not repeated on other cats |
| 2026-12-22, [PR #39](https://github.com/lazarevtill/pets2human/pull/39) | In dog–human play, an expert's sound types (Pant, Growl, Grunt, Other) can be told apart from 0.3 s starting at the sound's onset, on dogs from recording dates the model never heard; the 0.3 s of background just before did not predict them above guessing | [Run record](../research/runs/2026-12-22-s02-sound-type-vs-background.md): S02, 1,608 events, 17 dogs, 11 held-out dates; macro-F1 0.46 (0.42 to 0.49) against 0.21 background and 0.24 guessing; difference 0.25 (0.20 to 0.30); vocal ahead in all 17 dogs | One reviewer labelled the types by ear, so separability is partly built in. For 16% of events, shorter than the window, the vocal window also holds what follows the sound; only the background before was tested. One lab and young dogs only. Self-check and a non-blind second-agent check, no independent replay yet. Says nothing about meaning |

An entry counts as accepted once the maintainer merges its PR. The [experiment log](../LOG.md#contributions)
includes completed tests with inconclusive outcomes. A future entry links the reviewed PR, data
versions, comparison, counts, uncertainty and the strongest surviving confound. Keep
synthetic tests, plans and unsupported interpretations out of this index. Preserve and
link corrections. See [review history](../DISCOVERY_REVIEWS.md).
