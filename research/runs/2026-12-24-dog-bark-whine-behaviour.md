# Run: does the same shelter dog behave differently when it barks and when it whines?

- Status: **plan frozen, not scored**
- Species and scope: 289 dogs of one county shelter, 1,766 one-minute videos in their kennels, at most one per day. Tables of shares, no audio
- Track: [T-129](https://github.com/lazarevtill/pets2human/pull/129). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S425, Alexandra Protopopova, Lindsay Renee Mehrkam, May Meredith Boggess and Clive David Lawrence Wynne (2014), [In-Kennel Behavior Predicts Length of Stay in Shelter Dogs](https://doi.org/10.1371/journal.pone.0114319), PLOS ONE 9(12):e114319, [data on Dryad](https://doi.org/10.5061/dryad.5n7p9), file `InKennelBxPredictsStay.xlsx` (MD5 `cfe4b999…`)
- Permission: the data are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) in the Dryad record and its Zenodo copy; the article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rows per dog, with breed and dates, are not published here
- Labels, coded from video by trained students: the share of twelve 5-second intervals in which a behaviour was seen. **Barking:** very short, low call. **Whining:** cyclic call. The other behaviours are postures and movements. None is a meaning or an emotion

## Question

If bark and whine tell a listener different things, the same dog should at least **do** different things in a barking minute and in a whining minute. If it does not, the kind of call adds nothing about behaviour here beyond "this dog is calling".

The article relates each behaviour to looks, time in the shelter, attention and length of stay. It never compares the calls with the other behaviours.

**Hypothesis:** at least one of ten behaviours differs between a dog's mostly whining and mostly barking minutes.
**Rivals:** (1) whining dogs are other dogs than barking dogs; (2) on two days a week a second person crouched down and spoke to the dog, which raised both calls and many behaviours; (3) a whine is quiet and is missed when the dog is far back; (4) some days are noisy or hot for all dogs.

## Seen before this plan

- Each column on its own, counts of dogs, and the article's results: with the second person, barking, whining, pawing, jumping, gazing, standing and tail wagging were all more frequent.
- Notes in the authors' code on single dogs whose behaviours rose or fell over their stay. **No bark or whine was compared with a behaviour here.**
- Spread of each difference when the labels are shuffled within dog and observer type: 0.017 to 0.047. So a difference of about one to two of the twelve intervals (0.06 to 0.17, by behaviour) would usually be found.

## Frozen comparison

- **Whining minute:** more intervals with whining than with barking. **Barking minute:** the reverse. Ties and silent minutes are left out.
- Compared only **within the same dog and the same observer type** (one passive person, or two with one speaking). This removes rivals 1 and 2.
- Only videos in which the dog was in the front half of the kennel in all twelve intervals. This limits rival 3. **45 dogs, 227 videos, 92 of them whining minutes.**
- **Ten behaviours**, each seen in at least 60 of these videos: pawing at the door, jumping on the cage door, gazing at the observer, facing away, tail wagging, standing, sitting, lying down, sniffing, panting.
- **Number per behaviour:** share of intervals in whining minutes minus barking minutes, averaged over dogs with weights for the number of minutes compared. 95% interval from 10,000 resamples of dogs.
- **Test:** flip the sign of whole dogs 10,000 times and keep the largest of the ten t-values each time. This gives p-values adjusted for looking at ten behaviours. Seed 20261224. Nothing is trained.

| Adjusted p | Verdict |
| --- | --- |
| Below 0.05 for at least one behaviour | Supported, for the named behaviours and in the direction found |
| Otherwise | Not shown. Differences smaller than those above stay possible |

Forecast: supported, more likely than not, with jumping or standing on the barking side.

## Secondary, reported whatever the primary says

1. **Rival 4:** the same after taking off what the other dogs did on that day.
2. The same in all videos, wherever the dog stood (58 dogs, 316 videos).
3. Minutes with only whining against minutes with only barking (25 dogs).
4. Each call alone against silent minutes. This shows whether a difference comes from the bark or from the whine.
5. The range when one dog is left out.

These cannot change the verdict.

## Known limits

- The table has shares per minute, so it cannot say whether a call and a behaviour came at the same moment or which came first.
- The same student may have coded calls and behaviours from one video.
- Bodies set limits: a panting or jumping dog may be less able to whine. A difference would be real but mechanical.
- In a row of kennels a neighbour's bark can be noted for the wrong dog.
- Dogs that were locked in the inner part, or filmed in heavy rain, are missing. One shelter, May to December 2012.

## Amendment before scoring (2026-12-24, after the maintainer's comment on `5424921`)

Nothing had been scored. The test and the verdict rule stay as they are.

- **"Not shown" means no clear difference in these dogs.** It does not mean that the kind of call adds nothing. The sentence under "Question" that says so is withdrawn.
- **Joint intervals are added:** next to each 95% interval, one that is wide enough for all ten behaviours at once (from the largest standardised error over behaviours in the same 10,000 resamples). They show which sizes stay possible.
- **Who can be compared:** only 45 of 289 dogs both barked more in one minute and whined more in another, with the same observer type and at the front all the time. Dogs that always do the same, dogs with one video and dogs that stay back are not covered.
- **Observers:** the person in front of the kennel is part of the situation. Eleven women took turns, and the table does not say who.
- A link between a call and a behaviour is not a meaning.

## Command

`TABLE.xlsx` is the Dryad file; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_dog_bark_whine_behaviour
python -m experiments.dog_bark_whine_behaviour inspect TABLE.xlsx
python -m experiments.dog_bark_whine_behaviour score TABLE.xlsx
```
