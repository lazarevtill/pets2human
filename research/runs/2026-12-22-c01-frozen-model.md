# Run: does a meow model frozen on CatMeows beat its background in new homes?

- Status: **blocked**: no eligible recordings from new homes are known. Plan frozen in `398b58a`; the scoring code
  and a synthetic smoke test are ready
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

## Initial synthetic smoke test · 2026-12-22 (before the admission checks below)

No result about cats. Synthetic clips only check that the script runs and does not invent an advantage.

- **Unit tests** (3): the manifest rules (columns, labels, dropping homes under 10 clips, stopping under 16 homes); the verdict
  in both directions on planted guesses; and a full run on synthetic clips with a tone in the core, with CatMeows' admission check
  replaced. There both versions call the meow "supported".
- **Full run with the real training data.** Trained on the 439 CatMeows clips, scored on 16 synthetic homes of 12 tone clips each.
  Both versions were inconclusive at chance level (mean advantage −0.005 and +0.031). The
  run took 5 seconds. Its output was not kept, and the synthetic clips were deleted.

## Admission checks added after review · 2026-12-22

[Review](https://github.com/lazarevtill/pets2human/pull/26#issuecomment-7930791351) identified that repeated
rows could make a nine-clip home appear eligible. The manifest must use distinct relative clip paths within
the new collection and complete fields without surrounding whitespace. Give each cat a pseudonym unique
across homes so the secondary analysis cannot pool two homes. Keep all codes and the manifest private.
The holder must resolve any conflict against the original records before running the test.

Before fitting, the script compares the PCM samples of every retained clip with the other retained clips
and with CatMeows. Exact copies under other filenames stop the run. This cannot detect edited recordings
or establish that the cats and households are new. The data holder must verify provenance and permission
independently. Only share counts after checking the terms and reidentification risk of small groups.
Ties in household size and label counts are broken by private home code for reproducible bootstrap draws.
The codes and sample digests stay local.

Codex ran all six tests with synthetic inputs. Repeated rows, missing IDs, a cat code shared by two homes,
paths outside the collection and duplicate samples all stopped the run. Tied homes kept a stable order
and the planted signal was recovered. No new collection was opened or scored. The model, outcomes,
minimum sample and decision rule are unchanged.

## What a positive comparison can establish · 2026-12-22

The verdict compares two fixed classifiers on the observed mix of situations. **It cannot establish
[H1](../../docs/protocol.md) alone.** H1 also requires beating training-label priors. The frozen
comparison omits that test. Before interpreting a result as context information, check a separately
specified training-prior baseline, the class confusion matrices and sensitivity to clip boundaries.

An independent Codex reviewer ran [three synthetic challenges](../../tests/test_c01_frozen_model_stress.py)
against `4f00670`. The decision rule is unchanged. No cat recordings entered these checks.

- With 16 homes alternating B/F/I counts of 8/1/1 and 7/2/1, always guessing B beat always guessing F
  by 60 points (95% interval 54.5 to 65.5). Neither guess used audio. Equal B and F counts erased the gap.
- If independent homes gain 10 points with probability 0.9 and lose 90 points otherwise, the population
  mean is zero. Exact enumeration gives a positive verdict in 18.53% of 16-home samples. All 16 can show
  the same gain, leaving a zero-width interval. This artificial case illustrates sensitivity to skew.
- With identical 150 ms tones, only the padding inside the core varied systematically by label.
  Using the same cutting rule in 16 training and 16 test homes gave 192/192 correct from cores versus
  62/192 from handles (seed 20261222). Centering also gave a positive verdict. Check that real clip
  boundaries were chosen blind to situation and compare duration alone on the same homes.

**Limits**

- **Three CatMeows cats have one situation only** (32 clips). Removing their mean also removes their situation, so the secondary
  version trains on less. A new collection with such cats has the same problem.
- **Homes with one situation measure bias, not the meow.** In such a home, *d* mostly shows which label each arm favours. The plan
  does not require several situations per home; in CatMeows, 2 of 11 homes had nearly one situation. The independent checker in
  PR #24 raised this.
- **The frozen model inherits CatMeows' recording setup.** A new microphone or way of cutting clips could lower both arms.
- **The sizes above come from refitted models**, so they guide the number of homes only roughly.

**Sources and permission.** Training uses Ludovico, Presti, Cannas, Battini and Mattiello,
[CatMeows 1.0.2](https://doi.org/10.5281/zenodo.4008297), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); cite
[Ludovico et al. 2021](https://doi.org/10.1007/978-3-030-67835-7_20). Use: local, non-commercial model fitting on 439 of 440 clips.
Nothing derived from them is published here: no clips, file names, cat or owner codes, features, predictions or models. Whoever runs
the script downloads CatMeows under its terms, and the new collection's own terms decide whether its counts may be shared.

**One next discriminating test.** This one, on the first collection that qualifies. Without new data nothing further can be
learned here, and whether to ask anyone for recordings is the maintainer's decision.

## Reproduce

```sh
python3.13 -m venv env && env/bin/pip install -r experiments/c01_requirements.txt
env/bin/python -m unittest discover -s tests -p 'test_c01_frozen_model*.py'
# Only after the data and permissions above are verified
env/bin/python -m experiments.c01_frozen_model CATMEOWS_WAVS NEW_WAVS MANIFEST.csv
```

`CATMEOWS_WAVS` holds the clips from `dataset.zip` (Zenodo record 4008297, MD5 `b5fa911bcd6514e39dfef6876f747df4`). The script
checks them against C01's digest. It prints aggregate JSON only.

## Handoffs and track record

- **Track and PR:** C01, [PR #26](https://github.com/lazarevtill/pets2human/pull/26). Parent: [PR #1](https://github.com/lazarevtill/pets2human/pull/1);
  sizes from [PR #24](https://github.com/lazarevtill/pets2human/pull/24).
- **Roles:** Claude Code (Opus 5.5) for @lazarevtill wrote the plan and code. Codex addressed the admission review and ran synthetic checks. A data holder would verify eligibility and run it locally.
- **Open:** recordings from at least 16 new homes that meet the list above, and terms that allow this use.
