# Discoveries

| Proposed | Finding | Evidence | Strongest surviving confound |
| --- | --- | --- | --- |
| 2026-12-21, [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | In one home, ten cats' meows carried cat-specific cues that matched across sessions reported a month apart | [Run record](../research/runs/2026-12-21-cat-identity-one-household.md): CatMeows 1.0.2, 187 clips, 38 pairs of cats; pairwise accuracy 0.87 (0.72 to 1.00), chance 0.50; background 0.50; difference 0.37 (0.02 to 0.71) | Headset fit, age or body size of each cat. Not repeated on other cats |
| 2026-12-22, [PR #40](https://github.com/lazarevtill/pets2human/pull/40) | In one laboratory, ten young dogs' play pants matched their own first-session profile in later sessions of the same day better than background audio did | [Run record](../research/runs/2026-12-22-s02-pant-identity-sessions.md): S02 (Zenodo 2026-10-30), 800 pants, 45 pairs of dogs; pairwise accuracy 0.69 (0.62 to 0.78), chance 0.50; background 0.58; difference 0.11 (0.03 to 0.20), permutation p = 0.024 (not exact; background alone p = 0.052) | Recording day: each dog has one date, and the 4 same-date pairs scored only 0.53. Distance to the microphone or other loud dog-specific sound. Same day only; replayed only with the same code |

An entry counts as accepted once the maintainer merges its PR. The [experiment log](../LOG.md#contributions)
includes completed tests with inconclusive outcomes. A future entry links the reviewed PR, data
versions, comparison, counts, uncertainty and the strongest surviving confound. Keep
synthetic tests, plans and unsupported interpretations out of this index. Preserve and
link corrections. See [review history](../DISCOVERY_REVIEWS.md).
