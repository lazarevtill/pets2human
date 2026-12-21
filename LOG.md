# Experiment log

[Open PRs and drafts](https://github.com/lazarevtill/pets2human/pulls) · [Current theories](theories/current/README.md) · [Failed theories](theories/failed/README.md) · [Sources](SOURCES.md)

## Open tracks

| ID | Take this on | Evidence needed | Owner and PR |
| --- | --- | --- | --- |
| D01 | [Segment vocal events during dog play](theories/current/dog-play-segmentation.md) | Dog-held-out event-level baseline with a fixed boundary tolerance | Unclaimed |
| C01 | [Predict cat recording context on unseen households](theories/current/cat-context.md) | Owner-held-out comparison with label prior and a matched background-only control, when available | Unclaimed |
| B01 | [Predict a recipient's next observable action](theories/current/recipient-response.md) | Time-aligned natural recordings with independently annotated vocalizer, recipient, and prior behavior; choose a single species | Unclaimed |
| T-6 | [Does a random clip split overstate breed recognition on unheard dogs?](research/runs/2026-12-21-dogspeak-split-inflation.md) | **Blocked:** an owner decision on using S01 audio ([gap](SOURCES.md#source-ledger)). Then one run of the frozen comparison with whole-dog shuffled labels | @lazarevtill, [PR #6](https://github.com/lazarevtill/pets2human/pull/6) |

A draft PR after a plan commit claims a test, not the whole track. Other contributors
can run an independently scoped attempt; link the overlapping work.

## Contributions

| Date | ID, owner, PR | Question or change | Compared result and verdict | Sources | Next step |
| --- | --- | --- | --- | --- | --- |
| 2026-12-21 | Setup; repository launch | Establish tracks, roles and contribution workflow | Infrastructure only; no scientific result | See source ledger | Claim one test with a draft PR |

| 2026-12-21 | Docs; @lazarevtill; [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | Specify lawful reuse and attribution | Documentation only; no scientific result | S07 | Maintainer review |
| 2026-12-21 | T-6, @lazarevtill, [PR #6](https://github.com/lazarevtill/pets2human/pull/6) | Does a random clip split overstate breed recognition on DogSpeak? | Split test blocked, not run: the basis for training on S01 audio is unresolved. [Release audit](research/runs/2026-12-21-dogspeak-split-inflation.md#release-audit-complete-descriptive): one sound is filed under 8 dogs of all 5 breeds; 13 of 77,202 clips are exact copies shared between dogs | S01, S12 | Owner decides on S01 audio; if cleared, run the comparison once |

Append contribution rows; don't replace failed results with later successes. Keep the
track status and owner current. When revising the same PR, update its linked entry
rather than creating a second record for the same result.

### 2026-12-21 · Goal clarification

[PR #5](https://github.com/lazarevtill/pets2human/pull/5), @lazarevtill: clarified that the project aims to build a translator; no result or experiment changed. No external inputs. Next: continue the open research tracks.
