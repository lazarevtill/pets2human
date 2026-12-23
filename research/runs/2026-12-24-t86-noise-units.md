# Run: T-86 · do noise units carry the same small activity link as dog units?

- Status: **plan frozen, not scored**
- Species and scope: units found by a model in dog recordings (canineLexical, S310), joined to activities predicted by another model. Text annotations only, no sound or video. Nothing here is a meaning, an intent or a translation
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data steward and analyst. A separate Claude agent that has not seen the score will rebuild the result from this plan
- Repository: branch from `781ac5b`, 2026-12-24. Python 3.13, NumPy. Counting only: no model is trained, loaded or tuned
- Dataset source, pinned version and permitted use: Theron S. Wang, Xingyuan Li, Chunhao Zhang, Mengyue Wu and Kenny Q. Zhu (ArlingtonCL2), [canineLexical data](https://huggingface.co/datasets/ArlingtonCL2/canine-lexical-data) at revision
  `5ed2fb99fa8caf3f88bea519fec8435aeff22537`, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), fetched again for this test; the three files match the digests pinned by [#86](2026-12-23-dog-lexical-channel-null.md) and [#100](2026-12-23-t86-frequent-words-heldout.md).
  Same use as those two runs: local, non-commercial analysis with credit. The noise labels come from the authors' [code](https://github.com/UTA-ACL2/canineLexical/blob/65f3c75745679f68673baf88fe510c0b8fcdea7e/evaluation/phone_durations.py) (MIT)
- Open gap, as before: no permission from the owners of the source videos is documented. Only totals and unit numbers are published, never a channel, account, video or sentence name

## Question

[#100](2026-12-23-t86-frequent-words-heldout.md) found that the most frequent dog units keep only a tiny link to predicted activities on channels they were not picked on: about 0.004, where the authors call 0.07 a link. It could not say what that remainder is.

**Do units that the authors marked as noise carry the same link?** If they do, the remainder describes the recording scene (outdoors and running, indoors and lying down), not the dog's sounds. If they do not, dog units hold a small link of their own.
#100 named this as its next test.

**Why it matters for the translator.** A link between a sound unit and an activity is only useful if the dog's voice makes it. Noise units come from the same sentences, videos and channels, so they show how large a link the scene alone can produce.

## Data already inspected

- Published results of #86 and #100.
- Counts per unit, without any activity: occurrences and number of channels or accounts for noise and dog units.
- **Precision pilot on dog units only.** With #100's single split, a dog-minus-dog difference has an interval of about ±0.005, as wide as the link itself. Such a test could not answer the question. With the ten-fold scheme below, two halves of the most frequent
  dog units gave links of 0.0051 to 0.0060 and differences of 0.0001 and 0.0009, ±0.003. So the dog side is partly known in advance.
- **Not seen:** any activity link of any noise unit.

## Method

1. **Noise units.** The 35 most frequent units whose phones are *all* on the authors' noise list (49,390 to 1,604 occurrences).
2. **Dog units.** For each noise unit in turn, most frequent first, the unused unit with the closest count among those #100 calls non-noisy (fewer than half noise phones). Ties by unit string. Three noise units are more frequent than any dog unit; see the secondary checks.
3. **Link.** #100's within-channel measure, unchanged: how much more often an activity falls just before or after the unit than expected from that channel's own mix of activities.
4. **Ten folds** by hash of channel or account (585 groups, salt 20261224). A unit's best activity and direction are picked on nine folds, by the authors' pooled measure as in #100, and scored on the tenth. The counts of all ten are added, so every group is scored once and never helps pick for itself.
5. **Primary number.** Mean link of the 35 dog units minus mean link of the 35 noise units. 95% interval from 10,000 resamples of groups, the same draw for both sets, picks held fixed.

| Outcome | Verdict |
| --- | --- |
| Lower end of the difference above 0 | **Supported**: dog units carry more than noise units |
| Otherwise, upper end below 0.005 and the noise link's own interval above 0 (**the falsifier**) | **Contradicted**: noise units carry a link too, and dog units do not add a link of the size seen |
| Anything else | **Inconclusive** |

0.005 is the smallest dog link in the pilot, rounded.

**Forecast: contradicted (50%), inconclusive (35%), supported (15%).** Noise and dog units sit in the same sentences.

## Secondary, frozen, cannot change the verdict

- **Shuffle null** for each set: whole sentences' activities shuffled inside each channel, 200 times, picks fixed.
- **#100's own wording:** the 35 most frequent units with *at least half* noise phones against #100's 35 dog units.
- Without the noise units more frequent than any dog unit, and their partners.
- Activity mix per video instead of per channel.
- Without the group that has the most pairs.
- Five other fold draws (salts 1 to 5), 2,000 resamples each.

## Rivals

| Rival | Check |
| --- | --- |
| Noise units are commoner, so their share cannot move as much | Matched on count; the three commonest noise units are dropped in one check |
| Noise units hold faint dog sound | Cannot be excluded: the list is the authors' judgement of clusters. It would make the sets more alike |
| One large channel drives it | Resampling of groups; leave-largest-out |
| Selection noise in the picked activity | Same picking rule and equal counts in both sets |

## Limits known in advance

- Activities are predicted by a video model (top-1 accuracy 0.61) and are not observations. Units come from a sound model. A channel is not a dog.
- Matching is on count, not on how evenly a unit is spread over sentences.
- A small difference between tiny links would matter little for use, whatever the verdict.

## Seed, budget, stop rule

Seed 20261224. One scoring pass. Comments on the PR are read before scoring; a hold stops it.

## Handoffs and track record

- Track T-86. Parents: [#86](https://github.com/lazarevtill/pets2human/pull/86), [#100](https://github.com/lazarevtill/pets2human/pull/100). Plan commit: the first commit of this branch
- Log, source and discovery rows: added with the results
