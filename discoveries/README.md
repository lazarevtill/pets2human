# Discoveries

| Proposed | Finding | Evidence | Strongest surviving confound |
| --- | --- | --- | --- |
| 2026-12-21, [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | In one home, ten cats' meows carried cat-specific cues that matched across sessions reported a month apart | [Run record](../research/runs/2026-12-21-cat-identity-one-household.md): CatMeows 1.0.2, 187 clips, 38 pairs of cats; pairwise accuracy 0.87 (0.72 to 1.00), chance 0.50; background 0.50; difference 0.37 (0.02 to 0.71) | Headset fit, age or body size of each cat. Not repeated on other cats |
| 2026-12-22, [PR #50](https://github.com/lazarevtill/pets2human/pull/50) | In one study, 35 Beagle puppies' 10-minute whine summaries matched the same puppy across four consecutive days and four calming conditions, also within litters | [Run record](../research/runs/2026-12-22-ext-puppy-whine-identity.md): Zenodo 10.5281/zenodo.19050512, 139 recordings, 7 litters; pairwise accuracy 0.968 (0.942 to 0.987), chance 0.50; within litters 0.937 (0.861 to 0.985); whine counts and latency only 0.774 | Unblinded per-recording measurement and recording placement; an arousal trait beyond the measured whine counts. Not repeated over weeks or for single whines |

An entry counts as accepted once the maintainer merges its PR. The [experiment log](../LOG.md#contributions)
includes completed tests with inconclusive outcomes. A future entry links the reviewed PR, data
versions, comparison, counts, uncertainty and the strongest surviving confound. Keep
synthetic tests, plans and unsupported interpretations out of this index. Preserve and
link corrections. See [review history](../DISCOVERY_REVIEWS.md).
