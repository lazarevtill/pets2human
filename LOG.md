# Experiment log

[Open PRs and drafts](https://github.com/lazarevtill/pets2human/pulls) · [Current theories](theories/current/README.md) · [Failed theories](theories/failed/README.md) · [Sources](SOURCES.md)

## Open tracks

| ID | Take this on | Evidence needed | Owner and PR |
| --- | --- | --- | --- |
| D01 | [Segment vocal events during dog play](theories/current/dog-play-segmentation.md) | Pant boundaries tested at 100 ms. Equal proposal counts on fresh sessions remain open. | @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) |
| C01 | [Predict cat recording context on unseen households](theories/current/cat-context.md) | Owner-held-out comparison with label prior and a matched background-only control, when available | @lazarevtill, [PR #1](https://github.com/lazarevtill/pets2human/pull/1): one CatMeows test, inconclusive. Track still open for new households |
| B01 | [Predict a recipient's next observable action](theories/current/recipient-response.md) | Time-aligned natural recordings with independently annotated vocalizer, recipient, and prior behavior; choose a single species | Unclaimed |

A draft PR after a plan commit claims a test, not the whole track. Other contributors
can run an independently scoped attempt; link the overlapping work.

## Contributions

| Date | ID, owner, PR | Question or change | Compared result and verdict | Sources | Next step |
| --- | --- | --- | --- | --- | --- |
| 2026-12-21 | Setup; repository launch | Establish tracks, roles and contribution workflow | Infrastructure only; no scientific result | See source ledger | Claim one test with a draft PR |
| 2026-12-21 | C01, @lazarevtill, [PR #1](https://github.com/lazarevtill/pets2human/pull/1) | Do meows beat the background of the same clips on unseen households? | [Inconclusive](research/runs/2026-12-21-c01-household-handle-control.md): macro-F1 0.376 vocal, 0.394 background, 0.325 label prior; difference −0.018 (−0.192 to 0.110); 439 clips, 11 households | S03, S08–S11 | Test per-cat centring, frozen in advance, on new households where situations share a room |
| 2026-12-21 | Docs; @lazarevtill; [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | Specify lawful reuse and attribution | Documentation only; no scientific result | S07 | Maintainer review |
| 2026-12-21 | D01 · @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) | [Can 2–8 kHz energy improve pant boundaries?](research/runs/2026-12-21-d01-pant-boundaries.md) | Inconclusive on 12 held-out dogs. Band matched 17/857 vs broadband 12/857. Mean paired F1 gain +0.000227 (95% interval −0.001752 to +0.003213). | [S02](SOURCES.md#s02-dog-play-pant) | Match proposal counts on fresh play sessions. |
| 2026-12-21 | B01 listener reactions, @lazarevtill, [PR #10](https://github.com/lazarevtill/pets2human/pull/10) | Does call type change a listening dog's first move more for dog calls than for human and chimpanzee calls? | [Supported for these recordings](research/runs/2026-12-21-dog-call-reactions.md); reanalysis, answer foreseeable: ratio of odds ratios 11.4 (2.2 to 68), p = 0.0019, 231 dogs that moved. One recording set per source: p = 0.08 | S30–S33 | Same contrast where dogs hear different recordings, with noisiness measured |

Append contribution rows; don't replace failed results with later successes. Keep the
track status and owner current. When revising the same PR, update its linked entry
rather than creating a second record for the same result.

### 2026-12-21 · Goal clarification

[PR #5](https://github.com/lazarevtill/pets2human/pull/5), @lazarevtill: clarified that the project aims to build a translator; no result or experiment changed. No external inputs. Next: continue the open research tracks.
