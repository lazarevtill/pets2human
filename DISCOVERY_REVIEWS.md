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
| 2026-12-21 | [PR #6](https://github.com/lazarevtill/pets2human/pull/6) | No new finding about dogs; supports protocol H2 | [Split test](research/runs/2026-12-21-dogspeak-split-inflation.md#results-2026-12-21): on DogSpeak, random clip splits overstated breed recognition by 0.068 macro-F1 (0.056 to 0.082). Breed was still above chance on unheard dogs, but body size or channel style could explain that. The contributor checked the fits. Maintainer review verified metadata and aggregate arithmetic. Replication remains open. The [release audit](research/runs/2026-12-21-dogspeak-split-inflation.md#release-audit-complete-descriptive) found one sound filed under 8 dogs of 5 breeds. |
| 2026-12-21 | [PR #8](https://github.com/lazarevtill/pets2human/pull/8) | No discovery changed; one idea set aside | [Call order](research/runs/2026-12-21-cat-call-order.md): the interval for the order trend in 10 households lies inside ±0.25 Kendall tau. The direct percentage interval still allows a 25% increase. Replayed blind by a second agent on the same recordings. |
| 2026-12-21 | [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | **Proposes the first bounded finding** | [Cat identity](research/runs/2026-12-21-cat-identity-one-household.md): in one home, ten cats' meows matched across sessions a month apart (0.87, chance 0.50); edge background did not (0.50). Survived a blind replay and seven post hoc attacks on the same recordings. Not repeated on new cats; headset fit, age and size remain open. |
| 2026-12-21 | [PR #10](https://github.com/lazarevtill/pets2human/pull/10) | Qualifies a published finding; no new discovery | [Listener reactions](research/runs/2026-12-21-dog-call-reactions.md): the direct comparison the source study left out supports a larger call-type effect for dog calls, for its recordings only. Foreseeable from printed results. Replayed blind by a second agent on the same table. |
| 2026-12-21 | [PR #7](https://github.com/lazarevtill/pets2human/pull/7) | No discovery changed | [Human response during play](research/runs/2026-12-21-b01-play-human-response.md): annotated human sounds were not more likely after a dog's call. Weak replies, or replies hidden under the dog's own sound, are not excluded. Replayed blind by a second agent on the same annotations, not replicated on new dogs. |
| 2026-12-21 | [PR #11](https://github.com/lazarevtill/pets2human/pull/11) | No discovery changed; one idea set aside | [Play-sound timing](research/runs/2026-12-21-play-pant-rhythm.md): the ratio of two successive intervals does not predict the next sound type at a useful size in 10 dogs. Replayed blind by a second agent on the same annotations. |
| 2026-12-21 | [PR #12](https://github.com/lazarevtill/pets2human/pull/12) | No discovery changed | [Replication audit](research/runs/2026-12-21-cat-identity-replication.md): the open dataset considered for repeating T-9 cannot support it yet. T-9 remains unreplicated. |
| 2026-12-21 | [PR #13](https://github.com/lazarevtill/pets2human/pull/13) | No discovery changed | [Human voice to dog](research/runs/2026-12-21-b01-vocal-contingency.md): too few dogs contributed eligible cues for the primary test. An independent recount confirmed 134 cues. This says nothing about whether dogs respond. |
| 2026-12-21 | [PR #18](https://github.com/lazarevtill/pets2human/pull/18) | No discovery changed | [Cat source audit](research/runs/2026-12-21-cat-source-audit.md): a search for usable recordings, not evidence about cats. No set found outside CatMeows meets every need of a waiting test, and two stay undecided; C01, T-8 and T-9 still have no second dataset. A second agent marked 17 of 42 sources again without seeing the first marks; one verdict differed and stays undecided. |
| 2026-12-22 | [PR #26](https://github.com/lazarevtill/pets2human/pull/26) | No discovery changed | [Frozen-model test](research/runs/2026-12-22-c01-frozen-model.md): a plan and scoring code for new homes, blocked until such recordings exist. Synthetic smoke test only. |

[PR #5](https://github.com/lazarevtill/pets2human/pull/5) · 2026-12-21 · No discovery changed. The project goal was clarified; no evidence was added, removed or reclassified.

[PR #17](https://github.com/lazarevtill/pets2human/pull/17) · 2026-12-21 · No discovery changed. Documentation of the DogSpeak reuse basis only.

[PR #20](https://github.com/lazarevtill/pets2human/pull/20) · 2026-12-21 · No discovery changed.
The [license audit](research/runs/2026-12-21-license-alignment.md) checks packaging, attribution
and prior uses. The S30 counterexample led to removing permission decisions from the
lookup. No animal evidence changed. S45 audio remains outside scope.
