# D01 · Dog play segmentation

Compare an energy-based segmentation baseline with one acoustic alternative on the
same held-out dogs and sessions, with a fixed event definition and boundary tolerance.
The rival is that background activity and microphone level explain the apparent gain.
Report precision, recall, exclusions and per-dog sensitivity. No transfer claim outside
play; no intent labels. See [S02](../../SOURCES.md) and the [dog track](../../research/dogs.md).

**Tests so far.** [Two energy rules](../../research/runs/2026-12-21-d01-pant-boundaries.md) matched almost no
pants within 100 ms. [The first annotation pass](../../research/runs/2026-12-21-d01-annotation-agreement.md)
does not meet that rule either: mean dog F1 0.25 against the reviewed layer. Report that human score beside any
detector, and settle first whether the unit is a single pant or a bout.
