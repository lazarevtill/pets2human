# Run: do two observers agree less on dog and cat calls than on other behaviour?

**Short answer: not clear.** In the 17 published studies that fit the plan, printed observer agreement for calls was neither clearly lower nor clearly higher than for other behaviour in the same study (chance of the higher figure minus one half: −0.065, 95% interval −0.193 to +0.061).
The score was first computed with 18 studies (−0.057, −0.178 to +0.065); one of them has a licence version that the plan did not allow. A moderate disadvantage of calls is not ruled out. Several articles that had to be left out describe calls as harder to agree on, in words instead of numbers.

- Status: **inconclusive, with one deviation from the plan.** An article under CC BY 2.0 was scored although the plan allowed only CC BY 4.0 or CC0; every version is now checked and the result is given without it ([source audit](#source-audit-after-scoring)). Plan `d28dd29`, amended before extraction at `5f4b8a4`, scored once at `5f4b8a4`. Two agents extracted the figures independently; a third rebuilt the result from the plan, same numbers ([independent check](#independent-check))
- Species and scope: published studies in which people coded the behaviour of dogs or cats, and two of them coded the same material. Figures printed in open articles, no audio
- Track: [T-132](https://github.com/lazarevtill/pets2human/pull/132). Owner @lazarevtill. One agent wrote the plan, the code and the text; two agents extract the figures independently; a fourth rebuilds the result
- Source: S427, the open articles found by the search below, each cited with its DOI in the result
- Permission: only articles under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) or CC0 (`license` field of Europe PMC). Changes: printed agreement figures collected in one table

## Question

Every test in this project that uses labels such as "bark", "whine", "meow" or "purr" rests on people who wrote them down. If two people often disagree on whether a dog called, no translator trained on such labels can do better than that. Is hearing a call harder to agree on than seeing a dog sit or wag its tail?

**Hypothesis:** inside a study, codes made of calls have lower agreement than the other behaviours.
**Rivals:** (1) careful teams agree better on everything; comparing inside a study removes this. (2) Rare behaviour gives lower kappa values; not removed, named as a limit. (3) Authors drop codes with poor agreement before printing; counted where the article says so.

## Seen before this plan

- The search result and a word filter: 491 articles, 425 of them CC BY or CC0, 48 with a vocal word near an agreement figure. Titles only.
- Figures from five studies used in earlier tests here, among them S426 (0.74 and 0.77 for vocalising, 0.74 to 0.99 for the rest) and one with 0.66 for vocalising. **No figure was collected or compared across studies.**

## Which articles count

- **Search,** Europe PMC, 24 December 2026: dog or cat words in title or abstract, a phrase for agreement between observers, a word for a call, "behaviour" or "behavior", open access. The exact query is at the end of this plan.
- **In:** two or more people coded the same behaviour of dogs or cats, live or from video, and the article prints a number for at least one **vocal** code and at least three **other** codes in the same statistic.
- **Out:** questionnaires, agreement of one person with themselves, agreement between tests on different days, sums of many items, figures given only as a range or limit ("all above 0.8").

**Codes.** *Vocal:* made only of calls (bark, whine, growl, howl, meow, purr, hiss, or "vocalising"). *Other:* a behaviour without calls. *Mixed:* both, for example a stress score with whining in it; not used. Panting and lip smacking count as other.

**Two agents extract** the figures without seeing each other's table, with the quoted passage for each. A script compares the tables. Where they differ, the article is read again and the choice is written down. The verdict is computed only after that.

## Frozen comparison

- **Number per study:** the chance that a vocal code has the higher agreement than another code of the same study and statistic, ties half, minus 0.5. Kappa, intraclass correlation, other correlations and percent agreement are never mixed; a study with two statistics gives their mean.
- **Primary:** mean over studies, 95% interval from 10,000 resamples of studies, sign-flip p. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| Fewer than 10 studies | Too few studies |
| 95% interval below 0 | Calls agree less |
| 95% interval above 0 | Calls agree more |
| Otherwise | Inconclusive |

Forecast: inconclusive, near 0, with a median kappa for calls of about 0.8.

## Secondary, reported whatever the primary says

1. The usual level: median over studies for vocal and other codes, per statistic. This is the ceiling a label-based test can expect.
2. Dogs and cats apart, if five studies or more.
3. How many codes each article says it dropped for poor agreement, vocal and other.

## Known limits

- Printed figures are a chosen part of all figures. Poor ones may be missing, for calls and for other behaviour alike.
- Agreement means that two people made the same note, not that the note is right. Two coders of one video share its sound.
- Studies differ in what they call vocalising. Few separate kinds of call.
- The filter needs a vocal word near a figure in the main text. Figures printed only in supplements are missed unless the article is in the set for another reason.

## Amendment before extraction (2026-12-24, after the maintainer's comment on `ea409da`)

No figure had been extracted. The primary number and the verdict rule stay as they are.

- **"Ceiling" is withdrawn.** Agreement between two people depends on how often the behaviour occurs, on the definition and on both people's errors. It is no upper limit for a model that is tested against better, jointly checked labels. It describes how noisy ordinary labels are. The sentence under "Question" that a translator "can do no better" is withdrawn too.
- **Studies of the same animals.** Articles that share authors and the same animals or videos count as **one** study. The article with more codes is used; with equal numbers, the earlier one. Both are listed.
- **Reasons for leaving an article out,** one per article, in this order: not dogs or cats; no second person; questionnaire; same person twice or different days; no number for a vocal code; fewer than three other codes in the same statistic; only a range or limit; sum of many items; same animals as another article.
- **Statistics are kept apart.** Kappa (with Krippendorff's alpha), intraclass correlation, other correlations and percent agreement are compared only with themselves. **Added:** the primary number for each statistic with at least five studies.
- **What the word filter selects.** It finds only articles that print a vocal word near an agreement figure in the main text. Articles that say "agreement was above 0.8 for all behaviours", or that dropped vocal codes without a number, are not in it. So the result covers printed figures, not all coding. The counts at every step are reported.

## Command

Standard library only.

```sh
python -m unittest tests.test_vocal_label_reliability
python -m experiments.vocal_label_reliability score TABLE.json
```

---

## Source audit after scoring

**How the mistake came about:** the script accepted the word `cc by` from Europe PMC, and the record said "4.0" without a look at the articles. The maintainer found it. The number "425 CC BY or CC0" in the plan has the same weakness: it counts CC BY of any version.

**Versions, checked for all 18 on 24 December 2026:** 14 articles state 4.0 in their own licence text. Three give no version there; the publisher's page (Thielke and coauthors) or its Crossref record (Rialland and coauthors, Flint and coauthors) says 4.0. One, Brondani and coauthors, states 2.0. The version and where it was read stand next to each study in the [result file](2026-12-24-vocal-label-reliability.json).

| Studies | Chance of the higher figure minus 0.5 (95% interval) | Above / below 0 | p |
| --- | --- | --- | ---: |
| **17 that fit the plan** | **−0.065 (−0.193 to +0.061)** | 8 / 9 | 0.35 |
| 18 as scored | −0.057 (−0.178 to +0.065) | 9 / 9 | 0.39 |
| 14 that state 4.0 themselves | −0.030 (−0.180 to +0.110) | 8 / 6 | 0.71 |

Without that article the six studies with intraclass correlations give −0.163 (−0.332 to −0.005) with p = 0.19: the interval just leaves out zero, the test does not support it, and it is one of several secondary looks. It is not claimed.

The article was left out for its licence alone, but after the result was known. CC BY 2.0 also allows this use with credit; the deviation is from the plan, not from the licence. The archived 18-study calculation is **exploratory**. [Brondani et al. (2013)](https://link.springer.com/article/10.1186/1746-6148-9-143) specifies [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). The frozen rule allowed CC BY 4.0 or CC0. Europe PMC's `cc by` field alone does not give a version. The table preserves the original observations and credits. The corrected source line leaves all estimates and the original selection rule intact.

Excluding just this article gives −0.065 (95% interval −0.193 to +0.061) across 17 studies. This sensitivity check was chosen after scoring and remains inconclusive. The dog-only comparison concerns 15 studies. Three cat studies fall below the threshold for separate inference.

The archive stores each code as four values. The original scoring command expects named fields. To reproduce the published output from the repository root and then check the single exclusion, run the following in Python. The DOI check catches repeated articles. Articles sharing animals still require manual review.

```python
import json
from pathlib import Path
from experiments.vocal_label_reliability import score

path = Path("research/runs/2026-12-24-vocal-label-reliability.json")
archive = json.loads(path.read_text(encoding="utf-8"))
rows = archive["studies"]
assert len(rows) == len({s["doi"].strip().lower() for s in rows}) == 18
fields = ("name", "kind", "statistic", "value")
for study in rows:
    assert all(len(code) == len(fields) for code in study["codes"])
    study["codes"] = [dict(zip(fields, code)) for code in study["codes"]]

def rounded(x):
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return round(x, 4) if isinstance(x, float) else x

replay = score(rows)
assert rounded(replay) == archive["result"]
print(replay["primary"])
others = [s for s in rows if s["doi"] != "10.1186/1746-6148-9-143"]
assert len(others) == 17
print(score(others)["primary"])
```

## Results

**From search to table:** 491 articles found, 425 of them CC BY or CC0, 48 with a vocal word near an agreement figure, **18 included at scoring** (15 on dogs, 3 on cats). Left out: 9 without a number for a vocal code, 7 with only a range or limit, 6 questionnaires, 3 with fewer than three other codes, 2 not on dogs or cats, 1 without a second person, 1 with a sum of many items, 1 with the same person twice.

**Two extractions:** 353 and 351 figures in the 19 articles that at least one agent counted as eligible; 351 are the same. Three differences were settled by the rules before scoring: "snarl" stays unused because the article does not define it; coughing and sneezing at a health check are no behaviour; a scale called "vocalizations" that includes snapping is mixed, so its article is out.

Scored once at `5f4b8a4`, exit 0. [Output and all figures](2026-12-24-vocal-label-reliability.json).

| Calls against other behaviour, inside a study | Studies | Chance of the higher figure minus 0.5 (95% interval) | Above / below 0 | p |
| --- | ---: | --- | --- | ---: |
| **Primary** | 18 | **−0.057 (−0.178 to +0.065)** | 9 / 9 | 0.39 |
| Dogs only | 15 | −0.075 (−0.218 to +0.067) | 7 / 8 | 0.33 |
| Kappa only | 5 | +0.058 (−0.233 to +0.255) | 4 / 1 | 0.75 |
| Intraclass correlation only | 7 | −0.133 (−0.291 to +0.016) | 3 / 4 | 0.21 |
| Other correlations only | 6 | −0.005 (−0.229 to +0.229) | 2 / 4 | 0.97 |

- **By the frozen table: inconclusive.** Cats (3 studies) and percent agreement (2) are too few to test.
- **Codes dropped for poor agreement:** five of the articles name them, 1 vocal and 14 others.

**Printed levels, median over studies (number of studies):**

| Statistic | Calls | Other behaviour |
| --- | ---: | ---: |
| Kappa | 0.87 (6) | 0.71 (8) |
| Intraclass correlation | 0.84 (7) | 0.95 (8) |
| Other correlations | 0.90 (6) | 0.91 (7) |

The two columns do not come from the same studies, so they must not be compared with each other. They are printed figures, not the usual quality of labels: for calls, kappa runs from 0.14 to 1.0 between studies.

### Independent check

A third agent computed the primary number from the plan and the table before opening the code or the score: −0.057 (−0.180 to +0.063), p = 0.38. It compared 25 figures from all 18 studies with the articles; all are as printed. Its further looks (45, exploratory):

- **One study should not count as calls.** Rebout and coauthors (2026) scored a dog in a finished film with replaced sound, so "vocalization" was read from its mouth. The frozen rules let it in. Without it the number is −0.031 (−0.150 to +0.085).
- **No single study decides the result.** Leaving one out gives −0.084 to −0.031, never an interval without 0. Without every doubtful study it is −0.003 (−0.156 to +0.151; 11 studies).
- **Doubtful entries:** a value of 0.099 that is probably a misprint for 0.99; Cronbach's alpha between coders filed as intraclass correlation, which the plan does not name; two studies that reach three other codes only because one behaviour counts twice; signs of seizures in one study of cats.
- **What the test could see:** a gap of about 0.17 would usually be found. The interval is a little too narrow (about 93% instead of 95%).

### The main caveat

The rule "printed numbers only" leaves out evidence that points one way. At least four of the articles left out place calls low without a usable number: two print a lower band for vocalising than for most other behaviour, one calls vocalising, whining and barking "moderate" while most behaviour is "good to excellent", and one dropped growling because agreement was below 0.7. With guessed values for five such articles the checker gets −0.07 to −0.10, still with 0 inside the interval.

### What this can be used for

- A test here that uses other people's call labels should give the agreement figure of that study, or say that none is printed.
- It is **not** shown that calls are as easy to agree on as other behaviour.
- How often a behaviour occurs moves these statistics, kappa down and percent agreement up. So a low figure for a rare call is no proof of poor listening.

**One next test.** One set of videos with sound, coded for calls and for postures by the same two people, with the agreement on calls compared with and without the sound of other animals.

### Not checked

Figures that appear only in supplements, whether the videos in the other studies had good sound, and articles that the word filter did not catch.

### Studies used

- Nitzschner and coauthors (2012), [Dogs (Canis familiaris) evaluate humans on the basis of direct experiences only](https://doi.org/10.1371/journal.pone.0046880), PloS one: 1 vocal and 15 other figures
- Rialland and coauthors (2012), [Validation of orthopedic postoperative pain assessment methods for dogs: a prospective, blinded, randomized, placebo-controlled study](https://doi.org/10.1371/journal.pone.0049480), PloS one: 1 vocal and 13 other figures
- Brondani and coauthors (2013), [Validation of the English version of the UNESP-Botucatu multidimensional composite pain scale for assessing postoperative pain in cats](https://doi.org/10.1186/1746-6148-9-143), BMC veterinary research: 13 vocal and 65 other figures. Copyright © 2013 Brondani et al. Licensee BioMed Central Ltd. Agreement figures extracted and grouped under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
- Riemer and coauthors (2014), [The predictive value of early behavioural assessments in pet dogs--a longitudinal study from neonates to adults](https://doi.org/10.1371/journal.pone.0101237), PloS one: 3 vocal and 35 other figures
- MacLean and coauthors (2017), [Endogenous Oxytocin, Vasopressin, and Aggression in Domestic Dogs](https://doi.org/10.3389/fpsyg.2017.01613), Frontiers in psychology: 4 vocal and 5 other figures
- Thielke and coauthors (2017), [Nasally-Administered Oxytocin Has Limited Effects on Owner-Directed Attachment Behavior in Pet Dogs (Canis lupus familiaris)](https://doi.org/10.3389/fpsyg.2017.01699), Frontiers in psychology: 1 vocal and 3 other figures
- Kaminski and coauthors (2017), [Human attention affects facial expressions in domestic dogs](https://doi.org/10.1038/s41598-017-12781-x), Scientific reports: 1 vocal and 5 other figures
- Prato-Previde and coauthors (2018), [Pet dogs' behavior when the owner and an unfamiliar person attend to a faux rival](https://doi.org/10.1371/journal.pone.0194577), PloS one: 1 vocal and 11 other figures
- Protopopova and coauthors (2019), [Behavioral predictors of subsequent respiratory illness signs in dogs admitted to an animal shelter](https://doi.org/10.1371/journal.pone.0224252), PloS one: 3 vocal and 13 other figures
- Henschel and coauthors (2020), [Effect of shared information and owner behavior on showing in dogs (Canis familiaris)](https://doi.org/10.1007/s10071-020-01409-9), Animal cognition: 2 vocal and 9 other figures
- Bräuer and Blasi (2021), [Dogs display owner-specific expectations based on olfaction](https://doi.org/10.1038/s41598-021-82952-4), Scientific reports: 1 vocal and 18 other figures
- Stolzlechner and coauthors (2022), [Optimising Puppy Socialisation-Short- and Long-Term Effects of a Training Programme during the Early Socialisation Period](https://doi.org/10.3390/ani12223067), Animals: 3 vocal and 14 other figures
- Wirobski and coauthors (2023), [Similar behavioral but different endocrine responses to conspecific interactions in hand-raised wolves and dogs](https://doi.org/10.1016/j.isci.2023.105978), iScience: 2 vocal and 4 other figures
- Hattori and coauthors (2024), [Exogenous oxytocin increases gaze to humans in male cats](https://doi.org/10.1038/s41598-024-59161-w), Scientific reports: 1 vocal and 3 other figures
- Abdai and coauthors (2025), [Companion dogs show signs of jealous behaviour toward non-living agents](https://doi.org/10.1038/s41598-025-86821-2), Scientific reports: 1 vocal and 9 other figures
- Binks and coauthors (2025), [Distinctive seizure signature in the first video case-control study of a naturally-occurring feline autoimmune encephalitis model](https://doi.org/10.1016/j.bbi.2025.02.018), Brain, behavior, and immunity: 1 vocal and 19 other figures
- Flint and coauthors (2025), [Treats containing cannabidiol, L-tryptophan and α-casozepine have a mild stress-reducing effect in dogs](https://doi.org/10.3389/fvets.2025.1632868), Frontiers in veterinary science: 2 vocal and 3 other figures
- Rebout and coauthors (2026), [Caring About Dogs, Filming Dogs, Watching Dogs: How Far Does the Human-Dog Relationship Travel Through Cultural Production? A Case Study of Good Boy (2025)](https://doi.org/10.3390/ani16142168), Animals: 1 vocal and 16 other figures

17 of the articles are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), Brondani and coauthors is [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); see the [source audit](#source-audit-after-scoring). Changes: printed figures collected in one table.

### Roles and sources

- Owner @lazarevtill. One agent wrote the plan, the code and the text and settled the three differences. Two agents extracted the figures. A fourth did the independent check.
- [Log](../../LOG.md), [sources](../../SOURCES.md) and [discovery review](../../DISCOVERY_REVIEWS.md): one row each

## Search

```text
((TITLE:(dog OR dogs OR puppy OR puppies OR canine OR "Canis familiaris" OR cat OR cats OR kitten OR kittens OR feline)) OR (ABSTRACT:(dogs OR puppies OR "domestic dog" OR cats OR kittens OR "domestic cat"))) AND ("inter-observer" OR interobserver OR "inter-rater" OR interrater OR "inter-coder" OR intercoder OR "observer agreement" OR "observer reliability" OR "coder reliability" OR "coding reliability" OR "Cohen's kappa" OR "second observer" OR "second coder" OR "two observers" OR "independent coder" OR "double coded" OR "double-coded" OR "Krippendorff") AND (bark OR barking OR whine OR whining OR vocalization OR vocalisation OR vocalizations OR vocalisations OR vocalizing OR vocalising OR meow OR meowing OR purr OR purring OR growl OR growling OR howl OR howling) AND (behaviour OR behavior) AND OPEN_ACCESS:Y
```
