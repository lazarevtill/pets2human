# Run: do three vets note the same cat sound at the same moment?

- Status: **plan frozen, not scored**
- Species and scope: 50 cats in a veterinary hospital, 213 assessments, each by the same three trained vets in person at the same moment. Tables of scores, no audio
- Track: [T-127](https://github.com/lazarevtill/pets2human/pull/127). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S423, Maíra Belli, Alice R. de Oliveira, Mayara T. de Lima, Pedro H. E. Trindade, Paulo V. Steagall and Stelio P. L. Luna (2021), [Clinical validation of the short and long UNESP-Botucatu scales for feline pain assessment](https://doi.org/10.7717/peerj.11225), PeerJ 9:e11225, supplement S1 (MD5 `cdc47bdc…`)
- Permission: article and supplement are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows this analysis with credit. Changes: scores regrouped and reduced to agreement values. Cats are numbered; no names. The assessments were made in 2021 or earlier for that study; nothing new is done to any animal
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
