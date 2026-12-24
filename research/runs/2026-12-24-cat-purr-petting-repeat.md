# Run: do cats that are petted longer purr longer? A between-cat test related to T-125

- Status: **on hold for the maintainer's review. Not scored.** Plan frozen and amended twice
- Species and scope: 30 pet cats at home with the woman they live with, one filmed interaction of 15 minutes each. Side check: 30 other cats in two visits. Tables of seconds and counts, no audio
- Track: related to [T-125](https://github.com/lazarevtill/pets2human/pull/125). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Sources: **S430**, Elizabeth A. Johnson, Arianna Portillo, Nikki E. Bennett and Peter B. Gray (2021), [Exploring women's oxytocin responses to interactions with their pet cats](https://doi.org/10.7717/peerj.12393), PeerJ 9:e12393, supplemental file 1 (MD5 `2cddd2c9…`). **S431**, Madoka Hattori, Kodzue Kinoshita, Atsuko Saito and Shinya Yamamoto (2024), [Exogenous oxytocin increases gaze to humans in male cats](https://doi.org/10.1038/s41598-024-59161-w), Scientific Reports 14:8953, Table S2 (MD5 `37528c7f…`)
- Permission: both **articles** are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (Crossref). **Neither supplementary table has a licence entry of its own.** What the publishers say about supplements stands in the second amendment. **Use of the PeerJ table is on hold** for the maintainer's decision, see there. Changes: seconds and counts recombined into totals. The first table also holds the women's age, background and hormone values; these columns are not used and no row is published
- Labels, coded from video by the authors. S430: **purred**, seconds of "low, continuous rhythmical tone produced during respiration while the cat's mouth is closed"; **contact**, seconds of gentle petting plus seconds of other gentle skin contact. None is a meaning or an emotion
- The recordings are finished work of the authors. No cat was handled or given anything for this run

## Question

T-125 found, inside 56 cats, that purrs were noted in the episodes with more recorded contact. The count of all tests ([#136](https://github.com/lazarevtill/pets2human/pull/136)) keeps that result and asks for a repeat on other animals. These are other cats, another laboratory, another country, and purring in seconds.

**This is a repeat of the link, not of the design.** T-125 compared a cat with itself. Here every cat has one session, so cats are compared with each other.

**Hypothesis:** cats with more seconds of contact have more seconds of purring.
**Rivals:** (1) a purr is quiet and is heard better when the cat is close to the person who films; (2) friendly pairs do more of everything, talking and playing included; (3) some cats purr more and are petted more because they are such cats.

## Seen before this plan

- The means printed in the article: 231 seconds of purring, 550 of friendly behaviour. The article relates each behaviour to the women's oxytocin. It does not relate purring to petting.
- Counts: 22 of 30 cats purred, all were petted. **No cat's purring was compared with its petting.**
- With 30 cats a true rank correlation of 0.5 would be found about 8 times in 10, one of 0.3 about 4 times in 10.

## Frozen comparison

- **Primary number:** rank correlation (Spearman) over 30 cats between seconds of purring and seconds of contact (petting plus skin contact).
- Two-sided p from 10,000 shuffles of cats, 95% interval from 10,000 resamples of cats. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05 and interval above 0 | Repeated: cats petted longer purr longer |
| Otherwise, interval ends below 0.3 | Not repeated: no link of 0.3 or more |
| Otherwise | Inconclusive |

Forecast: about 0.35, inconclusive or just repeated.

## Secondary, reported whatever the primary says

1. Petting alone, without other skin contact. Only the 22 cats that purred.
2. **Rival 2:** purring against baby talk and against play instead of contact; and the correlation with contact after their share is taken away.
3. **Side check inside cats, S431:** T-125's own number on 21 cats with four cells each (two visits, owner and stranger): touch in the cells where the calls fall, minus the cat's mean, minus the same for the other cats. **The label is unclear:** the article says "purred with its face toward the person", the table says "Number of talk", and counts go up to 153. These may be meows. So this check cannot repeat or refute the result for purrs.
4. The range when one cat is left out.

These cannot change the verdict.

## Known limits

- One session per cat. A link between cats can come from the cat, the woman or the pair.
- The women filmed themselves or had it filmed. Rival 1 stays open, as in T-125.
- In 23 homes more than one cat was around. Purring of another cat may have been noted.
- 30 cats are few.

## Amendment before scoring (2026-12-24, after an independent review of the plan)

Nothing had been scored. The statistic, the thresholds, the seed and the secondaries stay as they are. **The names of the verdicts were wrong and are replaced:**

| Result | Verdict, new name | Old name, withdrawn |
| --- | --- | --- |
| p below 0.05 and interval above 0 | **Between-cat link found** | "Repeated" |
| Otherwise, interval ends below 0.3 | **No between-cat link of 0.3 or more** | "Not repeated" |
| Otherwise | **Inconclusive** | |

- **Why:** T-125 compared each cat with itself. This test compares cats with each other. A link here can come entirely from differences between cats (rival 3), and no link here would not count against a link inside cats.
- **No outcome of this test repeats or refutes T-125, or changes its place in the count of all tests ([#136](https://github.com/lazarevtill/pets2human/pull/136)).** T-125 still needs a repeat inside other cats.
- The side check inside cats (S431) cannot do that either, because its calls may be meows.
- The words "repeat" in the text above, in the file names and in the branch name are from the first version of the plan. They do not describe what this test can show.

## Second amendment before scoring (2026-12-24, after the maintainer's comment on `d3fd8eb`): on hold

Nothing had been scored, and **nothing will be until the maintainer clears it.** The changes below were made from the article text and tested on made-up data only. The workbook was not opened for them.

- **Personal details of the owners.** The first workbook also holds the women's age, background, health answers and hormone values. The first version of the code read the whole sheet and picked columns later. Now four columns are taken, one at a time, each only if its header matches: purring, petting, baby voice and play.
- **What was seen of them.** While choosing the source, one script listed every column of this workbook with up to four example values, the owners' columns included. This was too much. Nothing of it was saved in this repository, published or used; only the positions of the four columns come from it.
- **Contact becomes petting.** The first plan added petting and other skin contact. The article defines them as different codes (with the hands; with other skin) but does not say that they exclude each other, so seconds could count twice. The **primary number is now purring against gentle petting alone.** The statistic, thresholds and verdict names stay.
- **Permission.** Both articles are CC BY 4.0 (Crossref). The first version of this plan said the same of their supplements; that had not been checked. Checked now, on 24 December 2026:
  - **S430, PeerJ:** the table is registered as a part of the article (10.7717/peerj.12393/supp-1) without a licence entry of its own. [PeerJ's terms](https://peerj.com/about/terms), section 1.1, define "Articles" as "articles and accompanying materials and research" and place them under CC BY 4.0.
  - **S431, Scientific Reports:** no licence entry of its own either. [Springer Nature's licence form](https://cms-resources.apps.public.k8s.springernature.io/springer-cms/rest/v1/content/27848838/data/v1) (version 4.2.3, 2026) defines the article as "including any supplementary information". The form of 2024 was not seen.
  - Whether this is enough, and whether a table with personal details of owners should be used at all, is for the maintainer to decide.
- **Guards.** No result if one of the two values never differs or with fewer than 10 cats; resamples without a value are counted; missing, odd or negative values stop the run; in the side check every cat needs its four cells.
- **Side check.** The other cats are now taken from the same resample, as in [#135](https://github.com/lazarevtill/pets2human/pull/135), and p comes from giving each cat the touch of a random cat.
- As said above: a comparison between cats, with or without the side check and its unclear call label, cannot confirm the purr result of T-125.

## Command

The two tables are the files named above; needs numpy and openpyxl. **Do not run `score` while this is on hold.**

```sh
python -m unittest tests.test_cat_purr_petting_repeat
python -m experiments.cat_purr_petting_repeat inspect PEERJ.xlsx SPRINGER.xlsx
python -m experiments.cat_purr_petting_repeat score PEERJ.xlsx SPRINGER.xlsx
```
