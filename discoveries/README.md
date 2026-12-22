# Discoveries

| Proposed | Finding | Evidence | Strongest surviving confound |
| --- | --- | --- | --- |
| 2026-12-21, [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | In one home, ten cats' meows carried cat-specific cues that matched across sessions reported a month apart | [Run record](../research/runs/2026-12-21-cat-identity-one-household.md): CatMeows 1.0.2, 187 clips, 38 pairs of cats; pairwise accuracy 0.87 (0.72 to 1.00), chance 0.50; background 0.50; difference 0.37 (0.02 to 0.71) | Headset fit, age or body size of each cat. No independent cohort outside CatMeows. The background control is weak: it [did not detect a known room change](../research/runs/2026-12-22-c01-handles-room-positive-control.md) |
| 2026-12-22, [PR #29](https://github.com/lazarevtill/pets2human/pull/29) | Eight cats from eight other CatMeows homes also carried cat- or home-specific meow cues that matched across session numbers, beyond the background of the same clips | [Run record](../research/runs/2026-12-22-t9-identity-other-homes.md): CatMeows 1.0.2, 213 clips, 24 pairs of cats; pairwise accuracy 0.79 (0.49 to 1.00), chance 0.50; background 0.44; difference 0.34 (0.01 to 0.68) | Each cat is its own home, so room or recorder placement that colors the meow more than the edge background. Same dataset as PR #9, not an independent replication |

An entry counts as accepted once the maintainer merges its PR. The [experiment log](../LOG.md#contributions)
includes completed tests with inconclusive outcomes. A future entry links the reviewed PR, data
versions, comparison, counts, uncertainty and the strongest surviving confound. Keep
synthetic tests, plans and unsupported interpretations out of this index. Preserve and
link corrections. See [review history](../DISCOVERY_REVIEWS.md).
