# C01 · Cat context transfer

Test whether meow-only features beat label priors and a matched non-vocal/background
control on held-out cats and households. Group shared owners and original sequences.
If a control cannot be constructed from the released clips, say so instead of replacing
it with an easier comparator. Report uncertainty by group and limit conclusions to the
observed situations. See [S03](../../SOURCES.md) and the [cat track](../../research/cats.md).

**Tests so far.** [One CatMeows run](../../research/runs/2026-12-21-c01-household-handle-control.md) held out whole households and used the
non-vocal handles of the same clips as the control. It was inconclusive, so the question stays open.

**Size of the next test.** Detecting a 10-point advantage over background, if there is one, needs
[about 57 homes](../../research/runs/2026-12-21-c01-homes-needed.md) with C01's frozen pipeline and 55 with each cat's mean removed.
Both ranges are wide (29 to 171 and 28 to 163) and treat C01's home scores as independent. Their models share training homes, and
counting that could raise the figures to 167 and 132 at C01's size. A model trained once on CatMeows and frozen before scoring new
homes would avoid the overlap. The adjusted version's small lead over background rests on one home.
