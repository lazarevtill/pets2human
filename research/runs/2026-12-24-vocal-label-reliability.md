# Run: do two observers agree less on dog and cat calls than on other behaviour?

- Status: **plan frozen, nothing extracted**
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

## Search

```text
((TITLE:(dog OR dogs OR puppy OR puppies OR canine OR "Canis familiaris" OR cat OR cats OR kitten OR kittens OR feline)) OR (ABSTRACT:(dogs OR puppies OR "domestic dog" OR cats OR kittens OR "domestic cat"))) AND ("inter-observer" OR interobserver OR "inter-rater" OR interrater OR "inter-coder" OR intercoder OR "observer agreement" OR "observer reliability" OR "coder reliability" OR "coding reliability" OR "Cohen's kappa" OR "second observer" OR "second coder" OR "two observers" OR "independent coder" OR "double coded" OR "double-coded" OR "Krippendorff") AND (bark OR barking OR whine OR whining OR vocalization OR vocalisation OR vocalizations OR vocalisations OR vocalizing OR vocalising OR meow OR meowing OR purr OR purring OR growl OR growling OR howl OR howling) AND (behaviour OR behavior) AND OPEN_ACCESS:Y
```
