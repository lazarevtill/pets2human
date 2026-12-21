# Experiment log

[Open PRs and drafts](https://github.com/lazarevtill/pets2human/pulls) · [Current theories](theories/current/README.md) · [Failed theories](theories/failed/README.md) · [Sources](SOURCES.md)

## Open tracks

| ID | Take this on | Evidence needed | Owner and PR |
| --- | --- | --- | --- |
| D01 | [Segment vocal events during dog play](theories/current/dog-play-segmentation.md) | Dog-held-out event-level baseline with a fixed boundary tolerance | Unclaimed |
| C01 | [Predict cat recording context on unseen households](theories/current/cat-context.md) | Owner-held-out comparison with label prior and a matched background-only control, when available | Unclaimed |
| B01 | [Predict a recipient's next observable action](theories/current/recipient-response.md) | Time-aligned natural recordings with independently annotated vocalizer, recipient, and prior behavior; choose a single species | Unclaimed |

A draft PR after a plan commit claims a test, not the whole track. Other contributors
can run an independently scoped attempt; link the overlapping work.

## Contributions

| Date | ID, owner, PR | Question or change | Compared result and verdict | Sources | Next step |
| --- | --- | --- | --- | --- | --- |
| 2026-12-21 | Setup; repository launch | Establish tracks, roles and contribution workflow | Infrastructure only; no scientific result | See source ledger | Claim one test with a draft PR |

| 2026-12-21 | Docs; @lazarevtill; [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | Specify lawful reuse and attribution | Documentation only; no scientific result | S07 | Maintainer review |
| 2026-12-21 | T-11, @lazarevtill, [PR #11](https://github.com/lazarevtill/pets2human/pull/11) | Does speeding up or slowing down over three play sounds predict a dog's next sound type? | [Inconclusive, falsifier met](research/runs/2026-12-21-play-pant-rhythm.md): AUC 0.507 (0.446 to 0.549), p = 0.75, 10 of 12 reserved dogs. An average AUC outside 0.40–0.60 is ruled out | S02, S35–S38 | Test sound type and order against the dog's next movement, coded from muted video |

Append contribution rows; don't replace failed results with later successes. Keep the
track status and owner current. When revising the same PR, update its linked entry
rather than creating a second record for the same result.

### 2026-12-21 · Goal clarification

[PR #5](https://github.com/lazarevtill/pets2human/pull/5), @lazarevtill: clarified that the project aims to build a translator; no result or experiment changed. No external inputs. Next: continue the open research tracks.
