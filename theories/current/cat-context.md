# C01 · Cat context transfer

Test whether meow-only features beat label priors and a matched non-vocal/background
control on held-out cats and households. Group shared owners and original sequences.
If a control cannot be constructed from the released clips, say so instead of replacing
it with an easier comparator. Report uncertainty by group and limit conclusions to the
observed situations. See [S03](../../SOURCES.md) and the [cat track](../../research/cats.md).

**Tests so far.** [One CatMeows run](../../research/runs/2026-12-21-c01-household-handle-control.md) held out whole households and used the
non-vocal handles of the same clips as the control. It was inconclusive, so the question stays open.

**The handles are a weak control.** In a [positive control](../../research/runs/2026-12-22-c01-handles-room-positive-control.md), the same 0.4 s
handles did not match isolation blocks to isolation blocks within a cat across sessions (0.31, interval 0.07 to 0.54,
8 homes), although isolation was recorded in an unfamiliar place. A near-chance handles score in C01, T-9 or the
[frozen-model plan](https://github.com/lazarevtill/pets2human/pull/26) therefore does not show that background is harmless. A stronger background control, for example longer
meow-free stretches of the uncut recordings, is needed before a meow is said to beat its background.

**Size of the next test.** Detecting a 10-point advantage over background, if there is one, needs
[about 57 homes](../../research/runs/2026-12-21-c01-homes-needed.md) with C01's frozen pipeline and 55 with each cat's mean removed.
Both ranges are wide (29 to 171 and 28 to 163), so 11 homes cannot tell which version is easier to test. They also treat C01's home
scores as independent, although their models share training homes. A rough, probably too high estimate that counts this is 167 and
132 homes. A model trained once on CatMeows and frozen before scoring new homes would avoid the overlap. The adjusted version's
small lead over background is unconfirmed and sensitive to one home.

The [follow-up plan](https://github.com/lazarevtill/pets2human/pull/26) would test a single fixed model.
The [source audit](../../research/runs/2026-12-21-cat-source-audit.md) found no eligible new collection.

**What background can identify.** The same handles [matched quiet gaps](../../research/runs/2026-12-22-c01-handles-vs-gap-background.md)
from their own recording over another home's 98.5% of the time in five homes. This leaves
home, cat, session and recording setup entangled. On [web recordings](../../research/runs/2026-12-22-ext-inat-background-recorder.md)
quiet audio matched the observer account across dates 77% of the time in 20 accounts.
A stricter filter gave 60% on ten accounts with a wide interval that included chance.
An account can cover several animals or locations. Keep account groups together and measure
background performance on the target archive itself.

**Transfer still needs new homes.** A [split by session number](../../research/runs/2026-12-22-c01-time-forward-split.md)
gave a 0.119 macro-F1 advantage over surrounding audio in eight known homes after calibration.
The one home with confirmed chronological order showed little separation.
