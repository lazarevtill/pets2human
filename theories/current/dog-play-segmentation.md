# D01 · Dog play segmentation

Compare an energy-based segmentation baseline with one acoustic alternative on the
same held-out dogs and sessions, with a fixed event definition and boundary tolerance.
The rival is that background activity and microphone level explain the apparent gain.
Report precision, recall, exclusions and per-dog sensitivity. No transfer claim outside
play; no intent labels. See [S02](../../SOURCES.md) and the [dog track](../../research/dogs.md).

**Tests so far.** [Two energy rules](../../research/runs/2026-12-21-d01-pant-boundaries.md) matched almost no
pants within 100 ms. [The first annotation pass](../../research/runs/2026-12-21-d01-annotation-agreement.md)
matches only 221 of 857 reviewed pants under that rule (mean dog F1 0.25). Report that score beside any
detector as a reference, not a ceiling, and settle first whether the unit is a single pant or a bout.

**Alternative unit.** [D01 by second](../../research/runs/2026-12-22-d01-pant-seconds.md) found a
0.225 mean F1 gain over a local shuffle for seconds at least half covered by pant labels.
The reviewer edited the first pass. On three of 12 dogs even a constant positive rule
scored higher than the first pass. Repeat with independent annotations on different dogs
before adopting this target. Report boundary detection separately.

**Boundary reproducibility.** A [second implementation](../../research/runs/2026-12-22-d01-blind-replay.md)
recovered 17 and 12 matches out of 857 on the same dogs. The analyst knew those counts and
worked from the plan without the original code. The [learned frame detector](../../research/runs/2026-12-22-d01-learned-frame-detector.md)
improved overlap with labelled pant time by 0.116 over broadband energy after the shift control
(interval 0.076 to 0.183). The interval spans the proposed 0.15 gain. A time-overlap gain
leaves the accuracy of individual breath boundaries open.

**Microphone.** Whether a microphone on the dog helps has not been cleanly tested here. Two runs ([#41](../../research/runs/2026-12-22-d01-collar-mic-pants.md),
[#81](../../research/runs/2026-12-23-d01-collar-fresh-dogs.md)) thought they had, but the release's "collar" files hold a
[mix of the shotgun and a second track that may be the collar microphone](../../research/runs/2026-12-23-d01-same-recording-audit.md). What #81 does show is that
adding that second track raised the energy rule's pant-time score by only 0.025 on 14 dogs (interval −0.019 to 0.073). It also found that, in 2–8 kHz energy, labelled
pants barely differ from the second beside them in either file, while voiced sounds did stand out in an exploratory check on 8 dogs. Against these
labels, short-term loudness is therefore a poor cue for pants; the placement of the pant labels was not ruled out as the cause.