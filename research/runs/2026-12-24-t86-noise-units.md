# Run: T-86 · do noise units carry the same small activity link as dog units?

**Short answer: there is no sign that dog units carry more than noise units.** Within channels, the link to predicted activities is 0.0067 (0.0035 to 0.0089) for dog units and 0.0085 (0.0049 to 0.0112) for noise units from the same
sentences: dog minus noise −0.0018 (−0.0052 to 0.0017). So the small remainder in #100 is not special to dog units and is no evidence for a dog "word". The test cannot say whether the recording scene or the dog's sounds in that sentence make the link.

- Status: **contradicted** ("dog units carry more"), as forecast. Plan `7c9f287`, scored once at `32e309e`. [Rebuilt blind with the same numbers](#independent-check-2026-12-24); the first reading, "the scene", was withdrawn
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
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each

---

## Results

**Precision check after scoring (2026-12-24).** The original harness rounded the interval endpoints to five decimal places before applying the frozen rule.
In a synthetic case a positive lower bound of 0.000004 displayed as zero and reversed the verdict. The revised harness decides at full precision and rounds only for reporting.
The published difference interval (−0.00522 to +0.00170) and noise lower bound (+0.00491) stay on the same sides of their thresholds even allowing ±0.000005 for rounding.
The recorded results and verdict stand. No new input was used.

Scored once at `32e309e`, exit 0. [Output](2026-12-24-t86-noise-units.json). 35 noise units, 35 dog units matched on count, 585 channels and accounts.

| Link within channels (0.07 is what the authors call a link) | Dog units | Noise units | Dog minus noise |
| --- | ---: | ---: | ---: |
| **Primary** | 0.0067 (0.0035 to 0.0089) | 0.0085 (0.0049 to 0.0112) | **−0.0018 (−0.0052 to 0.0017)** |
| #100's own wording and dog units | 0.0042 (0.0019 to 0.0062) | 0.0082 (0.0049 to 0.0109) | −0.0040 (−0.0075 to 0.0001) |
| Without the three commonest noise units and their partners | 0.0062 (0.0027 to 0.0087) | 0.0092 (0.0053 to 0.0122) | −0.0030 (−0.0068 to 0.0008) |
| Without the largest channel or account | 0.0058 (0.0027 to 0.0080) | 0.0084 (0.0047 to 0.0114) | −0.0026 (−0.0058 to 0.0011) |
| Activity mix per video | 0.0014 (0.0000 to 0.0025) | 0.0015 (0.0001 to 0.0032) | −0.0002 (−0.0021 to 0.0016) |
| Five other fold draws, lowest to highest | 0.0051 to 0.0072 | 0.0085 to 0.0094 | −0.0039 to −0.0016 |

- **Verdict by the frozen table: contradicted.** The noise link is clearly above 0, and dog units adding 0.005 is excluded (upper end 0.0017), with the picked activities held fixed.
- **All ten planned comparisons point the same way:** the noise link is the larger one. They reuse the same units and data, and two of the checker's variants reverse the sign. That noise units carry *more* is not claimed.
- **Both links are above the shuffle null** (p = 0.005 each, the smallest possible with 200 shuffles). So sentences do carry a real, tiny trace of the activity.
- **Most of it is the video.** With each video's own mix of activities as the baseline, both links fall to 0.0015.

### What this adds

#100 left one question open: is the remaining 0.004 a signal of the dog units? Units the authors themselves set aside as noise do no worse. Links of this size therefore say nothing about dog vocal units in this release. A claimed
link should be compared with noise units from the same sentences, not only with zero or with shuffled activities.

It does not show that dog sounds never go with activities. The activities are guesses by a video model, the units come from a sound model, and both are coarse.

### Limits

- The noise list is the authors' judgement of clusters. If some noise units hold dog sound, the two sets are more alike than they should be.
- Noise and dog units sit in the same sentences, tens of milliseconds apart: practically every noise unit shares its sentence with a dog unit. So the test cannot tell whether the scene or a *sentence* of dog sounds goes with an activity. The plan says otherwise ("the remainder describes the recording
  scene"); that step does not follow and is withdrawn. The plan text is kept as frozen.
- Matching is on count, not on how evenly a unit is spread over sentences.
- The dog side was partly known from the pilot. The intervals keep the picked activities fixed.
- No permission from the owners of the source videos is documented; only totals are published.

### Independent check (2026-12-24)

A separate Claude agent (Opus 5.6) rebuilt the test from the plan before it opened the harness, the score or the PR. It works for the same owner, so this is a second build, not outside review. All point values, unit lists and the verdict agree to five decimals; intervals differ by at most 0.0002 from
random draws. It found no error in the code.

**The shuffle showed little change in the estimated link.** Rerun here with [committed code](../../experiments/lexical_noise_units_explore.py) ([output](2026-12-24-t86-noise-units-exploratory.json), exploratory). Names are shuffled among the units of each sentence, so every unit keeps its sentences and loses its place in them:

| | Link | Names shuffled inside sentences | Left to the place in the sentence |
| --- | ---: | ---: | ---: |
| Dog units | 0.0067 | 0.0067 | 0.0000 (−0.0004 to 0.0004) |
| Noise units | 0.0085 | 0.0083 | 0.0001 (−0.0003 to 0.0006) |

The intervals allow small timing effects in either direction. This control cannot say whether it matters *which* unit it is, because each unit stays in its own sentences.
On that point the checker has a second hint: grouping occurrences only by how densely a sentence is packed with units, ignoring their names, gives a link of 0.0100 (0.0053 to 0.0146). A coarse trait of the sentence is enough for a link of this size.

**Corrected the same day.** The first version of this section, and of the PR text, read the shuffle as "the link does not belong to the unit". It does not show that.

**Where the result is less firm** (exploratory, the checker's numbers):

- **Picking the activities again in every resampling** doubles the interval: −0.0070 to 0.0056. That would be inconclusive by the frozen rule.
- **Matching on the number of sentences** instead of occurrences gives +0.0010 (−0.0031 to 0.0052), inconclusive.
- **Without the five or ten largest channels** the difference is +0.0014 or +0.0024, inconclusive. No single channel matters.
- **Not decisive:** the 0.005 margin (same verdict at 0.002), any one activity, before or after.

**One next test.** The question needs observed, not predicted, activities, on channels that were not used to find the units. No open release with that is in the source ledger.

### Reproduce

`DIR` holds `words/` and `activity/` from the pinned revision:

```sh
python -m unittest tests.test_lexical_noise_units
python experiments/lexical_noise_units.py DIR --inspect
python experiments/lexical_noise_units.py DIR OUT.json
python experiments/lexical_noise_units_explore.py DIR EXPLORE.json   # written after the check
```
