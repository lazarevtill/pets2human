# Discovery reviews

Use a dated line and a verified PR link for each contribution, including when nothing
scientific changes. Original entries remain visible; revise the same PR's entry in place.
The maintainer checks the proposed discovery impact against the reviewed revision.

| Date | PR | Impact | Reason and evidence |
| --- | --- | --- | --- |
| 2026-12-21 | [PR #3](https://github.com/lazarevtill/pets2human/pull/3) · D01 | No discovery changed | [Held-out test](research/runs/2026-12-21-d01-pant-boundaries.md#result--2026-12-21) found under 2% recall for both rules. The paired F1 interval spans zero and one largest-dog omission reverses the gain. [Counts](experiments/d01/result.json). |
| 2026-12-21 | Repository setup | No discovery changed | [Synthetic checks](experiments/README.md) verify software behavior, not real animal behavior. |
| 2026-12-21 | [PR #1](https://github.com/lazarevtill/pets2human/pull/1) | No discovery changed | [C01 on CatMeows](research/runs/2026-12-21-c01-household-handle-control.md) is inconclusive: neither a vocal signal beyond background nor its absence was shown on 11 held-out households. Replayed by a second agent on the same recordings, not replicated on new cats. |
| 2026-12-21 | [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | No discovery changed | Source use and credit clarified; no experimental inputs or results changed. |
| 2026-12-21 | [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | **Proposes the first bounded finding** | [Cat identity](research/runs/2026-12-21-cat-identity-one-household.md): in one home, ten cats' meows matched across sessions a month apart (0.87, chance 0.50); edge background did not (0.50). Survived a blind replay and seven post hoc attacks on the same recordings. Not repeated on new cats; headset fit, age and size remain open. |

[PR #5](https://github.com/lazarevtill/pets2human/pull/5) · 2026-12-21 · No discovery changed. The project goal was clarified; no evidence was added, removed or reclassified.
