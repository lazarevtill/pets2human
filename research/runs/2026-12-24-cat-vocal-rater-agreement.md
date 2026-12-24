# Run: do three vets note the same cat sound at the same moment?

**Short answer: overall undecided; it depends on the sound.** Three trained vets scored the same cat at the same moment on a pain scale. Overall kappa is 0.63 (0.48 to 0.75), so the bar of 0.60 is neither met nor missed. When one vet scored growling, howling or hissing, another given vet did so too 81% of the time.
For unprompted purring it was 17%, on few moments.

This measures agreement on **grouped scores of a pain scale**. It does not test whether anyone recognizes a call type by ear, and it cannot validate a translator's labels.

- Status: **inconclusive** on the primary. Plan `fdaea6f`, scored once at `b81bc4d`. Rebuilt blind by a second agent, same numbers ([independent check](#independent-check))
- Species and scope: 50 cats in a veterinary hospital, 213 assessments, each by the same three trained vets in person at the same moment. Tables of scores, no audio
- Track: [T-127](https://github.com/lazarevtill/pets2human/pull/127). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S423, Maíra Belli, Alice R. de Oliveira, Mayara T. de Lima, Pedro H. E. Trindade, Paulo V. Steagall and Stelio P. L. Luna (2021), [Clinical validation of the short and long UNESP-Botucatu scales for feline pain assessment](https://doi.org/10.7717/peerj.11225), PeerJ 9:e11225, supplement S1 (MD5 `cdc47bdc…`)
- Permission: the article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows this analysis with credit. The supplement has no licence entry of its own in Crossref; [PeerJ's terms](https://peerj.com/about/terms), section 1.1, define "Articles" as "articles and accompanying materials and research" and place them under CC BY 4.0 (read on 24 December 2026). Changes: scores regrouped and reduced to agreement values. Cats are numbered; no names. The assessments were made in 2021 or earlier for that study; nothing new is done to any animal
- Labels: the scale's vocal item, as [defined by its authors](https://doi.org/10.1186/1746-6148-9-143). **0**: quiet, purring when stimulated, or meowing at the observer. **1**: purrs without being stimulated. **2**: growls, howls or hisses when handled. **3**: growls, howls or hisses without being handled. This is what a person noted, not what the cat meant or felt

## Question

Every test in this project leans on somebody's note of what an animal did. The article reports how well the vets agree on **total** scores. It does not report agreement on the **vocal item**. If trained people beside the same cat write down different sounds, no model can be judged more finely than that.

**Hypothesis:** the vets agree on the sound with a Fleiss kappa of at least 0.60, a common mark for good agreement.
**Falsifier:** the 95% interval lies below 0.60.

## Seen before this plan

- Totals per vet and class: quiet or meowing 508 notes, purring 29, growl, howl or hiss 98. Totals of the other items. **The vets' notes were not compared with each other.**
- The article: agreement on total scores 0.63 to 0.82. The vets could not see each other's scores. The first vet handled the cat; the other two watched.

## Frozen comparison

- Moments: 211 with a vocal score from all three vets.
- Sounds: scores 2 and 3 are joined, because they differ in handling and not in sound. Three classes: quiet or meowing, purring, growl-howl-hiss.
- **Primary:** Fleiss' kappa over the three classes. 95% interval from 10,000 resamples of cats, with all moments of a cat kept together. Seed 20261224. Nothing is trained.

| 95% interval of kappa | Verdict |
| --- | --- |
| All of it at or above 0.60 | Supported |
| All of it below 0.60 | Contradicted |
| Otherwise | Inconclusive |

Forecast: inconclusive, kappa near 0.6; purring clearly lower than growl-howl-hiss.

## Secondary, reported whatever the primary says

1. For purring and for growl-howl-hiss: when one vet notes it, how often another vet notes it at the same moment; and a yes-or-no kappa.
2. Kappa over the four original scores, minus the mean kappa of the scale's seven other 0-to-3 items: is a sound easier or harder to agree on than posture or activity?

These cannot change the verdict.

## Known limits

- Three vets from one hospital, trained on this scale together. Untrained people may agree less.
- Classes are rare: purring has 29 notes. Kappa depends on how common a class is; the "noted again" rate is easier to read.
- The class "quiet" also holds meowing at the observer and purring when stroked, so a miss may be a different reading of the rule, not a sound that was not heard.
- Two vets watched while one handled the cat. They were not in the same position.

## Command

`TABLE.xlsx` is supplement S1; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_cat_vocal_rater_agreement
python -m experiments.cat_vocal_rater_agreement inspect TABLE.xlsx
python -m experiments.cat_vocal_rater_agreement score TABLE.xlsx
```

---

## Results

Scored once at `b81bc4d`, exit 0. [Output](2026-12-24-cat-vocal-rater-agreement.json). 213 rated moments, **211 complete** (all three vets), 50 cats, 633 scores.

| Grouped score | Scores | Moments with at least one | Cats |
| --- | ---: | ---: | ---: |
| Quiet, purring when stimulated, or meowing at the observer | 506 | | |
| Purring without being stimulated | 29 | 24 | 13 |
| Growl, howl or hiss (handled or not) | 98 | 43 | 22 |

| Agreement | Value (95% interval over cats) |
| --- | ---: |
| **Kappa over the three groups (primary)** | **0.63 (0.48 to 0.75)** |
| All three vets give the same group | 82% of moments |
| Growl, howl or hiss: another given vet scores it too | **81%** (68% to 89%); yes-or-no kappa 0.77 (0.64 to 0.87) |
| Unprompted purring: another given vet scores it too | **17%** (0% to 30%); yes-or-no kappa 0.13 (−0.03 to 0.26) |
| Kappa over the four original scores | 0.57 (0.44 to 0.68) |
| The same, minus the mean of the scale's seven other items | +0.20 (0.05 to 0.33) |

- **Verdict by the frozen table: inconclusive.** The interval contains 0.60.
- **The two sound groups differ.** Asking whether *either* of the two other vets agreed gives 88% and 34%.
- **The vocal item is easier to agree on than posture, activity and the rest** (kappa 0.28 to 0.45). Growl, howl and hiss carry that lead.
- **No statement about meows.** The scale puts them in the "quiet" group.

### Independent check

A second agent rebuilt the test from the plan. All shared numbers agree; with another random seed the primary interval is 0.48 to 0.75. It found no bug.

**Its further tests, all exploratory:**

- One moment per cat gives 0.63 (0.42 to 0.82). A measure that depends less on rare classes (Gwet's AC1) gives 0.85, so whether the bar is met depends on the measure. The plan's measure stands.
- Growl, howl or hiss: each pair of vets reaches 0.71 to 0.84, more than shuffling scores within each cat gives (58% scored again, against 81%).
- Unprompted purring: in no moment did all three vets score it. The five agreeing pairs come from the same two vets and three cats.
- **The form may be the reason, not the ear.** One score covers the whole visit. At 5 of the 24 purring moments another vet scored growl, howl or hiss. The others gave 0, which also stands for purring when stroked. The table cannot separate "did not hear it" from "heard it and called it stimulated".

### Corrections to the plan (after scoring)

- **Agreement on the vocal item was reported before**, in the paper on the scale's English version that the plan cites: intraclass correlation 0.89 from video and 0.83 (0.78 to 0.87) from live scoring, over the 0-to-3 score. The nearest figure here is a kappa with quadratic weights, 0.75 (0.62 to 0.84). What this run adds is the split by sound group.
- The article does not say that the vets trained together.
- The plan called the group "sound". It is a score of a sound and its circumstances.

### What this means for the project

- A label "purring" from one person deserves a second listener before it is used as the truth, above all in tests like [T-125](https://github.com/lazarevtill/pets2human/pull/125), where one coder noted each purr.
- It sets no limit for a model, which can be judged on recordings with several listeners.

### Limits

Three vets, one hospital, cats before and after surgery or under treatment. Purring rests on 24 moments. Untrained people were not tested.

**One next test.** Several people label the same short recordings of cats without a scale: purr, meow, growl or hiss, or none. It needs recordings with a clear licence and listeners.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent did the independent check.
- Data: Maíra Belli, Alice R. de Oliveira, Mayara T. de Lima, Pedro H. E. Trindade, Paulo V. Steagall and Stelio P. L. Luna, [PeerJ 9:e11225](https://doi.org/10.7717/peerj.11225), 2021, supplement S1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
