# Experiment log

[Open PRs and drafts](https://github.com/lazarevtill/pets2human/pulls) · [Current theories](theories/current/README.md) · [Failed theories](theories/failed/README.md) · [Sources](SOURCES.md)

## Open tracks

| ID | Take this on | Evidence needed | Owner and PR |
| --- | --- | --- | --- |
| D01 | [Segment vocal events during dog play](theories/current/dog-play-segmentation.md) | Pant boundaries tested at 100 ms. Equal proposal counts on fresh sessions remain open. | @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) |
| C01 | [Predict cat recording context on unseen households](theories/current/cat-context.md) | Owner-held-out comparison with label prior and a matched background-only control, when available | Unclaimed |
| B01 | [Predict a recipient's next observable action](theories/current/recipient-response.md) | Time-aligned natural recordings with independently annotated vocalizer, recipient, and prior behavior; choose a single species | Unclaimed |

A draft PR after a plan commit claims a test, not the whole track. Other contributors
can run an independently scoped attempt; link the overlapping work.

## Contributions

| Date | ID, owner, PR | Question or change | Compared result and verdict | Sources | Next step |
| --- | --- | --- | --- | --- | --- |
| 2026-12-21 | Setup; repository launch | Establish tracks, roles and contribution workflow | Infrastructure only; no scientific result | See source ledger | Claim one test with a draft PR |
| 2026-12-21 | D01 · @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) | [Can 2–8 kHz energy improve pant boundaries?](research/runs/2026-12-21-d01-pant-boundaries.md) | Inconclusive on 12 held-out dogs. Band matched 17/857 vs broadband 12/857. Mean paired F1 gain +0.000227 (95% interval −0.001752 to +0.003213). | [S02](SOURCES.md#s02-dog-play-pant) | Match proposal counts on fresh play sessions. |

Append contribution rows; don't replace failed results with later successes. Keep the
track status and owner current. When revising the same PR, update its linked entry
rather than creating a second record for the same result.
