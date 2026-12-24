# Run: when a dog shows where a toy is hidden, does vocalising mark the right box better than a silent look?

- Status: **plan frozen, not scored**
- Species and scope: 30 pet dogs with their owners, 8 trials each. Only the dog knew which of four boxes held its toy. Tables of counts, no audio
- Track: [T-130](https://github.com/lazarevtill/pets2human/pull/130). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S426, Melanie Henschel, James Winters, Thomas F. Müller and Juliane Bräuer (2020), [Effect of shared information and owner behavior on showing in dogs](https://doi.org/10.1007/s10071-020-01409-9), Animal Cognition 23:1019–1034, Online Resource 2 (MD5 `f0d8fa31…`)
- Permission: article and supplement are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows this analysis with credit. Changes: counts recombined into totals. Rows per dog, with breed and age, are not published here
- Labels, coded from video by the authors: a **showing** is a pointing part (looking at a box, moving towards it, being next to it, standing up at it) together with, or within two seconds of, an attention part (looking at the owner, moving to the owner, or vocalising). **Vocalising** joins barks, howls and whimpers. None is a meaning or an emotion

## Question

A call can only help an owner find something if it comes at the right place. Here the right place is known, and the owner does not know it, so the owner cannot steer the dog towards it.

The authors list how often each kind of showing pointed at the right box, over all dogs together. For every way of pointing, the share with vocalising is higher: 0.31 against 0.25 to 0.29 next to a box, 0.47 against about 0.30 when moving towards it. They do not test this. It could come from the dogs: perhaps the dogs that vocalise are also the ones that show well.

**Hypothesis:** within the same dog, phase and way of pointing, showings with vocalising mark the right box more often than showings without.
**Rivals:** (1) dogs that vocalise show better in general; (2) they vocalise more in easy trials; (3) vocalising goes with a clearer way of pointing, such as standing up at the box.

## Seen before this plan

- The published averages above, so the direction is no surprise. The test is whether it survives inside dogs.
- Counts of showings per dog, with and without vocalising. 20 of the 30 dogs vocalised. **No showing was compared with the right box here.**
- With invented target boxes the primary number varies by 0.035. The real spread can be larger, because dogs differ. So a difference of about 0.10 to 0.15 could be found; one of 0.05 could not.

## Frozen comparison

- One **cell** is one dog, one phase of a trial (60 seconds or less) and one of the four ways of pointing. Used are cells with at least one vocal and one silent showing. This removes the three rivals. Opening a box is left out (4 vocal showings).
- **Primary number per dog:** share of vocal showings at the right box minus share of silent ones, averaged over the dog's cells with weights v·s/(v+s). **20 dogs**, each counted once.
- Mean over dogs, sign-flip p with 10,000 flips, 95% interval from 10,000 resamples of dogs. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05, above 0 | Supported: vocal showings mark the right box better |
| p below 0.05, below 0 | Contradicted: they mark it worse |
| Otherwise | Inconclusive |

Forecast: about +0.05, inconclusive.

## Secondary, reported whatever the primary says

1. Only phase 1, in which the owner sits still and cannot walk to a box.
2. Without trials in which the dog fetched the toy itself; without the authors' problem trials.
3. Each way of pointing alone.
4. The same number for the box the owner then picked instead of the right one.
5. **The owner's side:** does the owner pick the right box more often in phases with vocalising, within the same dog, condition and phase number?
6. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- Few dogs, and half of them vocalised rarely. One dog gives about a quarter of all vocal showings; counting each dog once limits its weight but makes rare callers noisy.
- One vocal bout can count in several cells at once, for example while the dog is next to a box and looks at it. Only the dog is an independent unit.
- Six dogs belong to three owners with two dogs each.
- Barks and whimpers are joined, so nothing can be said about a kind of call.
- A dog knows the place because it saw the toy being hidden. A better aim would not show that it vocalises in order to tell the owner.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `fdcb6f4`)

Nothing had been scored. The primary number and the verdict rule stay as they are.

- **Added sensitivity:** every cell counts the same inside a trial and every trial the same inside a dog. A trial with many repeated showings then weighs no more than one with few.
- **Added counts:** dogs, trials and matched cells behind the primary number.
- **What a positive result would mean:** where a dog shows in both ways, its vocal showings hit the right box more often. The vocalising is scored together with a pointing part, so this would not show that the sound itself names a box, nor that it makes the owner find the toy.

## Command

`TABLE.xlsx` is Online Resource 2; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_dog_vocal_showing_accuracy
python -m experiments.dog_vocal_showing_accuracy inspect TABLE.xlsx
python -m experiments.dog_vocal_showing_accuracy score TABLE.xlsx
```
