# Run: T-99 · do listeners pick a dog's growl at a woman as the "larger dog" when that growl is longer?

- Status: **plan frozen, nothing scored**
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
