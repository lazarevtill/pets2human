# Run: do cats in an unfamiliar room call more while exploring?

- Status: **plan frozen, not scored**
- Species and scope: 30 pet cats in a room new to them, before a mock veterinary visit. Timestamped behaviour records, no audio
- Track: [T-124](https://github.com/lazarevtill/pets2human/pull/124). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S420, Rolnei Rua Daros and Paula Wolfgan Wendling (2026), [dataset](https://doi.org/10.5281/zenodo.22266092), files `BehaviouralTestPWCW.RData` (MD5 `3b2447f7…`) and `BehaviouralTestHH.RData` (MD5 `cc50f0de…`). [Article](https://doi.org/10.1016/j.applanim.2026.107231), CC BY 4.0
- Permission: the record states [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), which allows this analysis. Changes: recounted as totals. The result table is shared under the same licence. The files hold cats' names and file paths of the coders; neither is published
- Labels: observable events coded from video. `Vocalizando`: a call, type not coded. `Explorando`, `Sentado`: exploring, sitting. None is a meaning or an emotion

## Question

The article counts calls per cat and stage. It does not ask **when** within a stage a cat calls. If calls go with an activity, a later context test needs to model that activity, not only the situation.

**Hypothesis:** a cat calls more often while it explores the room than at other moments of the same five minutes.
**Rivals:** (1) the clock: cats explore most in the first minute and may also call most then; (2) calls are spread without regard to activity.

## Seen before this plan

- The columns, stages, bout lengths, number of calls per cat, share of the stage spent exploring, and exploring by sixth of the stage (0.71, 0.49, 0.37, 0.34, 0.29, 0.24). **No call was compared with any behaviour.**
- Spread of the primary score when each call train is moved by a random shift: standard error 0.037. So a true difference near 0.10 would be found about 8 times in 10, and smaller ones often missed.

## Frozen comparison

- Main stage: `Open field`, about 5 minutes, first coder. A cat counts if it has at least 5 calls and explores 10% to 90% of the stage: **22 cats, 1,543 calls**.
- Raw score per cat: share of its calls that fall in exploring bouts, minus the share of the stage it explores.
- **Primary score per cat, clock-matched:** the raw score minus the mean score of the *same calls* laid on the exploring bouts of each of the other 29 cats at the same time since the start. This removes whatever all cats share by the clock.
- Mean over cats; 95% interval from 10,000 resamples of cats; sign-flip p. Seed 20261224. Nothing is trained.

| Clock-matched mean | Verdict |
| --- | --- |
| Interval above 0 | Supported: more calls while exploring |
| Interval below 0 | Contradicted: fewer calls while exploring |
| Interval inside −0.10 to 0.10 and includes 0 | No link larger than 0.10 |
| Otherwise | Inconclusive |

Forecast: inconclusive or a small positive difference.

## Secondary, reported whatever the primary says

1. The raw score, and the range when one cat is left out.
2. Exploring against sitting only, other seconds cut out (17 cats).
3. The same score in the `Novel object` stage (12 cats).
4. Calls inside contact with the unknown person, `Contato`, in the `Unknown human` stage (14 cats).
5. The second coder on 10 of the cats: agreement on exploring (kappa each half second) and calls matched within 1 s. Too few of these cats qualify (3) to repeat the main score.

These cannot change the verdict. Stages 3 and 4 hold the same cats, so they are not independent samples.

## Known limits

- The video coder heard and saw the cat at once, so a call may be easier to notice in a moving cat.
- A person or an owner's voice is not coded in the open-field stage.
- One clinic, healthy pet cats, one visit each. A link would not show that exploring causes calling, or what a call says.

## Command

`DIR` holds the two files; needs numpy and pyreadr.

```sh
python -m unittest tests.test_cat_calls_while_exploring
python -m experiments.cat_calls_while_exploring inspect DIR
python -m experiments.cat_calls_while_exploring score DIR
```
