# Run: does a meow model frozen on CatMeows beat its background in new homes?

- Status: **blocked**: no eligible recordings from new homes are known. The plan and scoring code are ready to run
- Species and scope: cats; the next [C01](2026-12-21-c01-household-handle-control.md) test, on homes that took no part in training
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) is track owner,
  analyst and self-checker
- Date: 2026-12-22. Python 3.13, `experiments/c01_requirements.txt`

## Plan, frozen before any code was written

**Question.** On homes that took no part in training, does a meow model trained once on all of CatMeows label the recorded
situation better than a model of the background around the same meow? Homes count equally.

**Why this design.** C01 trained eleven models, each leaving out one home, so any two models shared nine training homes. The
[homes-needed calculation](https://github.com/lazarevtill/pets2human/pull/24) showed that its *t* test therefore treats home
scores as independent when they are not. Training once and freezing the model removes that overlap: every new home is scored
by the same fixed models. The data holder can also run the script where the recordings are kept and share only its printed counts.

**Claim under test.** *In new homes, the meow labels the situation more often than its own background does.*

**Models, fixed now.** C01's two arms, features, standardization and classifier, unchanged (`experiments/c01_handle_control.py`):
logistic regression, C = 1, balanced class weights. Each arm is trained once on all 439 admitted CatMeows 1.0.2 clips and never
refitted. Nothing is tuned, and no new recording is used for training.

**New recordings that qualify**

- Existing recordings only. Nothing may be recorded, and no cat isolated, for this project.
- CatMeows' three situations, as its authors define them: brushing by the owner at home (B), waiting for food at home (F), and
  isolation in an unfamiliar place (I). Other situations are left out, not relabelled.
- Clips cut like CatMeows: one vocalization with 0.5 s before and after it, mono 16-bit PCM WAV at 8 kHz.
- A manifest with the columns `clip`, `home`, `cat` and `situation`. No home may come from CatMeows.
- Homes with fewer than 10 clips are dropped before scoring. At least 16 homes must remain, or the script stops.

**Measure.** For each home, *d* = share of its clips the meow arm labels correctly − share the background arm labels correctly.

**Decision rule**, on the 95% *t* interval of the mean *d* over homes:

| Interval | Verdict |
| --- | --- |
| Above 0 | **Supported within scope** |
| Below 0 | **Contradicted**: the background labels situations better |
| Contains 0 | **Inconclusive** |

**What a given number of homes can show.** If homes vary as much as in C01, 16 homes detect an advantage of about 20 points 80% of
the time, 34 homes about 13 points, and 57 homes about 10 points ([PR #24](https://github.com/lazarevtill/pets2human/pull/24)).
Those figures come from C01's refitted models, so they are only a guide here.

**Also reported, whatever it shows**

1. Pooled macro-F1 for each arm, with a 95% interval from 10,000 resamples of homes (seed 20261221).
2. The same comparison with each cat's mean removed from its features, in CatMeows for training and in the new data for scoring.
   This uses each new cat's own clips, without their labels.
3. Clips per situation, and homes dropped for having fewer than 10 clips.

**Rival explanations.** A new collection may differ from CatMeows in microphone, rooms or how clips were cut. That would lower both
arms, and it could favour either one. Isolation is recorded away from home, so room sound alone can mark it. This is the reason
for the background arm.

**Already seen.** Every CatMeows clip, through C01 and PR #24. No recording from a new home: none is known to qualify. The
[cat source audit](2026-12-21-cat-source-audit.md) found 0 of 42 public sources usable. Meowsic at Lund has 34 homes, but its seven
situations are not known to include these three.

**Stop.** One scoring run per new collection. Until one exists, only a synthetic smoke test is run.

## Handoffs and track record

- **Track and PR:** C01, draft PR (number added after it opens). Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1);
  sizes from [PR #24](https://github.com/lazarevtill/pets2human/pull/24).
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill wrote the plan and code. A data holder would run it and share the output.
- **Open:** recordings from at least 16 new homes that meet the list above, and terms that allow this use.
