# Run: T-99 · do listeners pick a dog's growl at a woman as the "larger dog" when that growl is longer?

**Short answer: not shown.** Across 23 dogs, the share of "larger dog" answers for the growl at the woman leaned toward dogs whose growl at the woman was longer, but weakly: correlation 0.24 (−0.22 to 0.72), p = 0.29. The interval allows
anything from a weak opposite link to a strong one. In 33 other dogs, pitch did go with the choices: the lower the growl's pitch, the more often listeners picked it (−0.55, −0.79 to −0.19).

- Status: **inconclusive**, as forecast. Plan `3a9d329`, scored once at `b9e719f`. [Rebuilt blind with the same numbers](#independent-check-2026-12-24); three wordings corrected
- Species and scope: dog growls judged by human listeners; one published online study (S180), reanalysed. No sound is played or fetched. Nothing here says what a dog means or intends
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data steward and analyst. A separate Claude
  agent that has not seen the score will rebuild the result from this plan
- Repository: branch from `781ac5b`, 2026-12-24. Python 3.13, NumPy, SciPy. No model is trained
- Dataset source, pinned version and permitted use: Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy,
  ['Beware, I am large and dangerous'](https://doi.org/10.1007/s00265-024-03452-9), Behavioral Ecology and Sociobiology 78:37, 2024, ESM 1 (SHA-256
  `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585`), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Growls recorded by Bálint, Faragó, Miklósi and Pongrácz for their
  [2016 study](https://doi.org/10.1007/s10071-016-1019-9). Only code and totals are published, never dog names, listener numbers or file names

## Question

[#99](2026-12-23-s180-listener-choice-dog-units.md) found that listeners pick the growl a dog gave at a woman, rather than the one it gave at a man, as "the larger dog" in 0.527 of answers, with no clear lean across dogs (0.463 to 0.589).
But the 23 dogs differ far more than chance allows: from 0.21 to 0.89.

**Does a dog's share follow how much longer its growl at the woman was than its growl at the man?** If so, listeners follow a cue that happens to differ between a dog's two growls, not something growls at women have in common. #99 named this
as its next test.

**Why it matters for the translator.** If a listener's answer can be predicted from growl length, a label such as "sounds larger" must not be read as information about the situation.

## Data already inspected

- Published results of #97, #99, #101, #102 and #103 on the same workbook. In particular: the sorted list of the 23 shares; the longer growl of a dog's pair was picked in 0.533 of answers (0.492 to 0.575, 56 dogs); the lower-pitched one in 0.552;
  and growls at the woman were 0.09 s longer on average (−0.33 to +0.53). So the direction of the primary is partly foreseeable.
- For this plan: 84 growl pairs in the 23 dogs (4 dogs with 2 pairs, 19 with 4); no missing length, pitch or spacing. No choice was joined to an acoustic value.
- **Not seen:** which dog has which share and which length difference, together. #99 left this open on purpose.

## Method

1. **Answers.** #99's 2,787 answers on 23 dogs, with its checks of the choice column. The run stops if a count differs.
2. **Share.** A dog's share of answers that chose the growl at the woman.
3. **Length difference.** ln(length of the growl at the woman / length of the growl at the man), averaged over the dog's answers.
4. **Recording order.** 12 dogs met the woman first, 11 the man. Each group's mean is removed from both numbers, because order shifts the share (0.57 and 0.48).
5. **Primary number.** Spearman correlation over the 23 dogs. Two-sided p from 100,000 shuffles of the shares inside the two order groups. 95% interval from 10,000 resamples of dogs inside the groups. Seed 20261224.

| Outcome | Verdict |
| --- | --- |
| Correlation above 0 and p ≤ 0.05 | **Supported**: the share follows growl length |
| Not supported, and the upper end is below 0.4 (**the falsifier**) | **Contradicted**: no moderate link |
| Anything else | **Inconclusive** |

**Forecast: inconclusive (55%), supported (35%).** With 23 dogs, a true correlation of 0.4 would be found only about half the time.

## Secondary, frozen, cannot change the verdict

- **Pitch and formant spacing** in place of length. Holm correction over the three cues.
- **33 other dogs.** They faced two strangers of the same sex. Same correlation between the share choosing the growl at the larger stranger and its length difference (4,015 answers). These dogs share no growl with the 23, so this is a separate check of the same idea,
  although by largely the same listeners.
- **Inside dogs.** For dogs with four growl pairs: the share in the two pairs with the larger length ratio minus the share in the other two. Average over dogs, exact sign-flip test. This holds the dog and the strangers fixed.

## Rivals

| Rival | Check |
| --- | --- |
| Listeners follow pitch, which goes along with length | Pitch as a cue of its own; the two cannot be fully separated in natural growls |
| Recording order shifts both share and length | Removed by group; shuffles stay inside groups |
| A few extreme dogs | Ranks, not values |
| Chance from a few answers | 81 to 142 answers per dog; not modelled further |

## Limits known in advance

23 dogs, one study, 254 published answers missing from the release. A link across dogs does not prove that length is the cue; only growls that differ in length alone could.

## Seed, budget, stop rule

One scoring pass. Comments on the PR are read before scoring.

## Handoffs and track record

- Track T-99. Parents: [#99](https://github.com/lazarevtill/pets2human/pull/99), [#101](https://github.com/lazarevtill/pets2human/pull/101). Plan commit: the first commit of this branch
- Log, source and discovery rows: added with the results

---

## Results

Scored once at `b9e719f`, exit 0. [Output](2026-12-24-s180-choice-follows-growl-length.json). All planned counts matched: 2,787 answers on 23 dogs, 4,015 answers on 33 other dogs.

| Correlation of a dog's share with | 23 dogs, growl at the woman | 33 other dogs, growl at the larger stranger |
| --- | ---: | ---: |
| **Growl length (primary: left column)** | **0.24 (−0.22 to 0.72), p = 0.29** | 0.25 (−0.15 to 0.58), p = 0.18 |
| Mean pitch | −0.21 (−0.59 to 0.22), p = 0.34 | **−0.55 (−0.79 to −0.19), p = 0.0015, Holm 0.004** |
| Formant spacing | 0.27 (−0.29 to 0.64), p = 0.21 | 0.17 (−0.19 to 0.49), p = 0.37 |

- **Primary: inconclusive.** p is above 0.05, and the upper end is far above 0.4.
- **Length leans the same way in both groups** (0.24 and 0.25). Neither is clear.
- **Pitch is clear in the 33 dogs only.** The plan named only length for these dogs; pitch and spacing were fixed in the code before scoring, not in the plan. In the 23 dogs pitch points the same way and is weak. So pitch goes with part of the spread in one group and is not shown to in the other. These are the same answers behind #101's pitch result, so this is not separate support for it.

| Inside dogs: share in the two pairs with the longer growl minus the share in the other two | Dogs | Difference | p |
| --- | ---: | ---: | ---: |
| Growl at the woman | 19 | +0.073 (−0.002 to +0.149) | 0.084 |
| Growl at the larger stranger | 28 | +0.041 (−0.040 to +0.130) | 0.39 |

### What this adds

#99 asked what makes the 23 dogs so different. Growl length is not shown to be the answer, and it is not ruled out. The clearest cue in this study remains pitch, which #101 had already found at the level of dogs: a dog's lower-pitched growl was picked
in 0.552 of answers. The new part is that pitch also tracks *how far* a dog's share leans, in 33 dogs.

This is about how people judge recorded growls. It says nothing about what the dog meant or how large it was.

### Limits

- 23 dogs. The plan expected to find a true correlation of 0.4 only about half the time.
- These are natural growls, so other features may differ along with length or pitch. In this sample length goes only weakly with the other two (−0.25 to 0.19). Even a clear link would not show that listeners follow length; only growls altered in one cue at a time could.
- The two groups share most listeners. One study; 254 published answers are missing from the release.

### Independent check (2026-12-24)

A separate Claude agent (Opus 5.6) rebuilt the test from the plan and the workbook before it opened the harness, the score or the PR. It works for the same owner, so this is a second build, not outside review.

| | 23 dogs: harness | 23 dogs: blind | 33 dogs: harness | 33 dogs: blind |
| --- | ---: | ---: | ---: | ---: |
| Length | 0.24, p 0.29 | 0.24, p 0.28 | 0.25, p 0.18 | 0.25, p 0.17 |
| Pitch | −0.21, p 0.34 | −0.21, p 0.34 | −0.55, p 0.0015 | −0.55, p 0.0014 |
| Formant spacing | 0.27, p 0.21 | 0.27, p 0.22 | 0.17, p 0.37 | 0.17, p 0.37 |

Same counts, same verdict. A rerun of the harness gave an identical file. Its further checks are exploratory:

- **The 23-dog result is unsettled, not hidden by one dog.** Leaving out one dog gives 0.16 to 0.39 (lowest p 0.087); leaving out two gives −0.01 to 0.54.
- **Order matters.** Dogs that met the woman first: 0.62. Dogs that met the man first: −0.16.
- **The agreement between the two groups depends on the measure.** With seconds in place of the length ratio it is 0.25 in the 23 dogs and −0.07 in the 33.
- **Pitch in the 33 dogs does not hang on one dog** (−0.60 to −0.48). Inside dogs, the higher- and lower-pitched pairs do not differ (+0.003, −0.091 to 0.087), which is too imprecise to support the link or to exclude it.
- Drawing listeners at random as well widens the interval only slightly (−0.26 to 0.71).

**Corrected after the check, no number changed.** (1) The plan says growls at the woman were 0.09 s *longer* on average. #97 reported man minus woman, so they were 0.09 s *shorter*. The plan text is kept as frozen. This reverses the direction the plan called partly
foreseeable; the score does not use it. (2) Pitch in the 33 dogs was called a planned secondary; it was fixed in the code before scoring, not in the plan. (3) "Pitch explains part of the spread" is now "goes with".

**One next test.** The same question on an already released listener table where one dog's growls differ in length only, or in pitch only. None is in the source ledger. Without one, S180 has little left to give on this point.

### Reproduce

```sh
python -m unittest tests.test_s180_length_link
python -I experiments/s180_length_link.py 265_2024_3452_MOESM1_ESM.xlsx
```
