# Experiment log

[Open PRs and drafts](https://github.com/lazarevtill/pets2human/pulls) · [Current theories](theories/current/README.md) · [Failed theories](theories/failed/README.md) · [Sources](SOURCES.md)

## Open tracks

| ID | Take this on | Evidence needed | Owner and PR |
| --- | --- | --- | --- |
| D01 | [Segment vocal events during dog play](theories/current/dog-play-segmentation.md) | Pant boundaries tested at 100 ms, where the first annotation pass matches the reviewed one on only a quarter of pants. Open: a single pant or a bout as the unit, then equal proposal counts on fresh sessions beside the human score. | @lazarevtill · [detectors #3](https://github.com/lazarevtill/pets2human/pull/3) · [annotators #16](https://github.com/lazarevtill/pets2human/pull/16) |
| C01 | [Predict cat recording context on unseen households](theories/current/cat-context.md) | Owner-held-out comparison with label prior and a matched background-only control, when available | @lazarevtill, [PR #1](https://github.com/lazarevtill/pets2human/pull/1): one CatMeows test, inconclusive. Track still open for new households |
| B01 | [Predict a recipient's next observable action](theories/current/recipient-response.md) | Time-aligned natural recordings with independently annotated vocalizer, recipient, and prior behavior; choose a single species | @lazarevtill · [playback reanalysis #10](https://github.com/lazarevtill/pets2human/pull/10) · [dog to human #7](https://github.com/lazarevtill/pets2human/pull/7) · [human to dog #13](https://github.com/lazarevtill/pets2human/pull/13) |
| T-6 | [Does a random clip split overstate breed recognition on unheard dogs?](research/runs/2026-12-21-dogspeak-split-inflation.md) | Answered for DogSpeak breed labels. Open: does the held-out breed signal survive matching for body size on dogs from another source? | @lazarevtill, [PR #6](https://github.com/lazarevtill/pets2human/pull/6) |

A draft PR after a plan commit claims a test, not the whole track. Other contributors
can run an independently scoped attempt; link the overlapping work.

## Contributions

| Date | ID, owner, PR | Question or change | Compared result and verdict | Sources | Next step |
| --- | --- | --- | --- | --- | --- |
| 2026-12-21 | Setup; repository launch | Establish tracks, roles and contribution workflow | Infrastructure only; no scientific result | See source ledger | Claim one test with a draft PR |
| 2026-12-21 | C01, @lazarevtill, [PR #1](https://github.com/lazarevtill/pets2human/pull/1) | Do meows beat the background of the same clips on unseen households? | [Inconclusive](research/runs/2026-12-21-c01-household-handle-control.md): macro-F1 0.376 vocal, 0.394 background, 0.325 label prior; difference −0.018 (−0.192 to 0.110); 439 clips, 11 households | S03, S08–S11 | Test per-cat centring, frozen in advance, on new households where situations share a room |
| 2026-12-21 | Docs; @lazarevtill; [PR #2](https://github.com/lazarevtill/pets2human/pull/2) | Specify lawful reuse and attribution | Documentation only; no scientific result | S07 | Maintainer review |
| 2026-12-21 | D01 · @lazarevtill · [PR #3](https://github.com/lazarevtill/pets2human/pull/3) | [Can 2–8 kHz energy improve pant boundaries?](research/runs/2026-12-21-d01-pant-boundaries.md) | Inconclusive on 12 held-out dogs. Band matched 17/857 vs broadband 12/857. Mean paired F1 gain +0.000227 (95% interval −0.001752 to +0.003213). | [S02](SOURCES.md#s02-dog-play-pant) | Match proposal counts on fresh play sessions. |
| 2026-12-21 | T-6, @lazarevtill, [PR #6](https://github.com/lazarevtill/pets2human/pull/6) | Does a random clip split overstate breed recognition on DogSpeak? | [Supported within scope](research/runs/2026-12-21-dogspeak-split-inflation.md#results-2026-12-21): macro-F1 0.499 with random clips, 0.431 with dogs held out; gap 0.068 (0.056 to 0.082), 126 dogs. Held-out breed beat shuffled labels (0.200, p = 0.005); sex did not (p = 0.065). Fits self-checked. [Release audit](research/runs/2026-12-21-dogspeak-split-inflation.md#release-audit-complete-descriptive): one sound is filed under 8 dogs of all 5 breeds; 13 of 77,202 clips are exact copies shared between dogs | S01, S12 | Test size-matched breeds on dogs from another source |
| 2026-12-21 | T-8, @lazarevtill, [PR #8](https://github.com/lazarevtill/pets2human/pull/8) | Do a cat's meows get longer or shorter as calls accumulate in one session? | [Contradicted within scope](research/runs/2026-12-21-cat-call-order.md): tau −0.042 (−0.159 to 0.131), p = 0.51; 395 calls, 70 sessions, 10 households. The interval excludes absolute tau ≥ 0.25 on the rank scale only | S03, S20–S25 | On new permitted recordings with clock times, separate elapsed time from the number of calls |
| 2026-12-21 | T-9, @lazarevtill, [PR #9](https://github.com/lazarevtill/pets2human/pull/9) | Do ten cats in one home keep a recognizable meow across sessions, beyond background? | [Supported within scope](research/runs/2026-12-21-cat-identity-one-household.md): pairwise accuracy 0.871 (0.720 to 1.000), background 0.505, difference 0.366 (0.021 to 0.712), p = 0.00025; 187 clips, 10 cats, 1 home. Naming one of ten across sessions: 39% | S03, S40–S44 | Repeat on new cats with verified session labels |
| 2026-12-21 | B01 listener reactions, @lazarevtill, [PR #10](https://github.com/lazarevtill/pets2human/pull/10) | Does call type change a listening dog's first move more for dog calls than for human and chimpanzee calls? | [Supported for these recordings](research/runs/2026-12-21-dog-call-reactions.md); reanalysis, answer foreseeable: ratio of odds ratios 11.4 (2.2 to 68), p = 0.0019, 231 dogs that moved. One recording set per source: p = 0.08 | S30–S33 | Same contrast where dogs hear different recordings, with noisiness measured |
| 2026-12-21 | B01 play sessions, @lazarevtill, [PR #7](https://github.com/lazarevtill/pets2human/pull/7) | During play, does a dog's call make a human sound more likely in the next 2 s? | [Contradicted under the frozen rule](research/runs/2026-12-21-b01-play-human-response.md): gain −3.3 points (−6.6 to −0.2) over matched moments. 404 of 411 cues entered the estimate across 15 dogs and 9 dates. Counts against frequent spoken replies only: the rule also says this in 26 of 48 runs with a planted reply to 1 call in 20 | S02 | Re-annotate human speech during calls from the existing audio, blind to the dog labels |
| 2026-12-21 | T-11, @lazarevtill, [PR #11](https://github.com/lazarevtill/pets2human/pull/11) | Does speeding up or slowing down over three play sounds predict a dog's next sound type? | [Inconclusive, falsifier met](research/runs/2026-12-21-play-pant-rhythm.md): AUC 0.507 (0.446 to 0.549), p = 0.75, 10 of 12 reserved dogs. The interval lies inside the planned 0.40–0.60 margin | S02, S35–S38 | Test sound type and order against the dog's next movement, coded from muted video |
| 2026-12-21 | T-9 replication, @lazarevtill, [PR #12](https://github.com/lazarevtill/pets2human/pull/12) | Can the cat-identity test be repeated on 23 other cats? | [Blocked](research/runs/2026-12-21-cat-identity-replication.md): recordings can be told apart, but reuse terms, background audio and dates are missing. Nothing scored | S45 | Maintainer decides whether to ask the authors for terms, uncut audio and a dated recording table |
| 2026-12-21 | B01 human voice to dog, @lazarevtill, [PR #13](https://github.com/lazarevtill/pets2human/pull/13) | Does a silent dog start a sound sooner or later after a human voice stops? | [Underpowered, no primary test](research/runs/2026-12-21-b01-vocal-contingency.md): 134 usable moments from 9 of 12 reserved dogs; simulations detected a doubling 41% of the time | S02, S46–S50 | Same kind of annotated play recordings from about 48 dogs, with speaker identity |
| 2026-12-21 | T-18 cat source audit, @lazarevtill, [PR #18](https://github.com/lazarevtill/pets2human/pull/18) | Can any public cat recordings outside S03 carry a waiting cat test? | [Supported within scope: none found](research/runs/2026-12-21-cat-source-audit.md). 0 of 42 sources meets every need; 2 stay undecided. The closest sets are not released or have no terms for others | S04, S11, S40, S42, S45, S54, S55, S61–S63 | Maintainer decides whether to ask the Lund group for access to Meowsic under stated terms |
| 2026-12-21 | B01 correction, @lazarevtill, [PR #15](https://github.com/lazarevtill/pets2human/pull/15) | Do the simulation totals and the result survive the annotation cutoff check? | [Replay](research/runs/2026-12-21-b01-play-human-response.md) confirms 36/50 and 5/50. Removing the long tail gives −3.4 points. The verdict stands | S02 | Check overlap with blinded human annotation before attributing the shortfall to behavior |
| 2026-12-21 | D01 annotators, @lazarevtill, [PR #16](https://github.com/lazarevtill/pets2human/pull/16) | Does the first annotation pass reproduce the reviewed pants under D01's 100 ms rule? | [Contradicted within scope](research/runs/2026-12-21-d01-annotation-agreement.md): it matched 221 of 857, mean dog F1 0.25 (0.18 to 0.31), 12 reserved dogs; 379 were cut, joined, relabelled or missing. D01's detectors scored 0.004, so disagreement alone does not explain them. No looser rule passed the planned bar. Rebuilt by a second agent from the plan | S02 | Run the same harness on the second expert's independent annotations, if the authors share them |
| 2026-12-21 | T-19 dog source audit, @lazarevtill, [PR #19](https://github.com/lazarevtill/pets2human/pull/19) | Can any public dog recordings outside S01, S02 and S30 carry a waiting dog test? | [Supported within scope: none found](research/runs/2026-12-21-dog-source-audit.md). 0 of 58 sources meets every need; 7 stay undecided. The closest, a table of 40 dogs' reactions to grunts, does not say which caller each dog heard | S51–S55 | Maintainer decides whether to ask the S51 authors which recording each dog heard |

Append contribution rows; don't replace failed results with later successes. Keep the
track status and owner current. When revising the same PR, update its linked entry
rather than creating a second record for the same result.

### 2026-12-21 · Goal clarification

[PR #5](https://github.com/lazarevtill/pets2human/pull/5), @lazarevtill: clarified that the project aims to build a translator; no result or experiment changed. No external inputs. Next: continue the open research tracks.

### 2026-12-21 · DogSpeak reuse

[PR #17](https://github.com/lazarevtill/pets2human/pull/17), @lazarevtill: the authors' license is recorded as the basis for new local, non-commercial DogSpeak analysis and training, with [conditions](SOURCES.md#s01-dogspeak-reuse). Publishing clips, features or models stays a separate decision. No result or experiment changed. No external inputs. Next: any DogSpeak test follows those conditions.

### 2026-12-21 · License alignment

[PR #20](https://github.com/lazarevtill/pets2human/pull/20), @lazarevtill.
[Audited](research/runs/2026-12-21-license-alignment.md) the MIT software distribution and
five source records. After review, withdrew the S30 training match and all other use
decisions. The [inventory](docs/datasets.md#offline-source-inventory) now reports prior
uses only. No animal result changed. Next, verify the actual subset, purpose and output
against primary terms for each new use.
