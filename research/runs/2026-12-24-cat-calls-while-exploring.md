# Run: do cats in an unfamiliar room call more while exploring?

**Short answer: not shown.** Once the clock is taken into account, the share of calls made while exploring is 0.03 above expectation (−0.09 to 0.13) in 22 cats. Most cats lean slightly that way and a few go strongly the other way.

- Status: **inconclusive**. Plan `7fc200e`, scored once at `d40ab56`. Blind check running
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

---

## Results

Scored once at `d40ab56`, exit 0. [Output](2026-12-24-cat-calls-while-exploring.json), CC BY-SA 4.0. Score: share of calls inside the activity minus the expected share.

| Comparison | Cats | Clock-matched | Raw |
| --- | ---: | ---: | ---: |
| **Exploring, open field (primary)** | 22 | **+0.027 (−0.094 to 0.128), p = 0.66** | +0.073 (−0.020 to 0.159), p = 0.14 |
| Exploring against sitting only | 17 | +0.026 (−0.082 to 0.127) | +0.077 (−0.024 to 0.174) |
| Exploring, novel-object stage | 12 | +0.198 (0.054 to 0.371), p = 0.035 | +0.185 (0.048 to 0.348) |
| Contact with the unknown person | 14 | −0.065 (−0.152 to 0.020), p = 0.17 | −0.344 (−0.443 to −0.231), p = 0.001 |

- **Verdict by the frozen table: inconclusive.** The interval allows a rise of 0.13 as well as a fall of 0.09.
- **The clock accounts for much of the raw score.** Cats explore most in the first minute; the raw 0.073 shrinks to 0.027.
- **Cats differ.** 17 of 22 score above zero, most of them by less than 0.10. Three score below −0.20, one of them at −0.83. Leaving out one cat gives 0.006 to 0.068.
- **The novel-object stage points to more calls while exploring**, but it is one of three secondary comparisons, holds 12 of the same cats, and its p would not survive a correction for three tests. It is a lead for new data, not a finding.
- **Cats called much less during contact with the person than before it.** Most of that also follows the clock: contact comes late in the stage and calls come early. What is left is −0.065, not separable from zero.
- **The coding is usable.** Two coders agree on exploring with kappa 0.68 in 10 cats. They logged 485 and 481 calls; 434 of the first coder's calls have a match within 1 s (exploratory: about 339 expected by chance, because calls come in dense runs).

### Exploratory, chosen after the score

- Median cat: +0.04. Without the lowest cat: +0.068 (−0.015 to 0.147). The reading stays inconclusive.
- Without the highest cat, the novel-object stage gives +0.141 (0.023 to 0.279), p = 0.068.

### Limits

- One clinic, one visit per cat, call type not coded. The four comparisons share cats.
- The clock control uses the average of other cats. It cannot remove a cat's own drift, such as settling down faster than the others.
- With 22 cats, a true difference below about 0.10 would often be missed.

**One next test.** Repeat the novel-object comparison, with this score and rule unchanged, on another set of cats coded second by second. No such open set is known here.

### Roles and sources

- Owner @lazarevtill. One agent did the data, analysis and writing. A second agent rebuilds the result from the plan alone; its report is added here.
- Data: Rolnei Rua Daros and Paula Wolfgan Wendling, *Dataset: The association between cat personality traits and behavioural responses during veterinary consultations*, [Zenodo 22266092](https://doi.org/10.5281/zenodo.22266092), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each
