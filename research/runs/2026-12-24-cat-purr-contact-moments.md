# Run: do purrs fall in the same moments as body contact with the owner?

- Status: **plan frozen, not scored**
- Species and scope: 14 single-housed pet cats at home, filmed by fixed cameras, every 5 seconds, in the 5 minutes before the owner leaves and the 5 minutes after the return, on two days. Tables, no audio
- Track: [T-126](https://github.com/lazarevtill/pets2human/pull/126). Follows [T-125](https://github.com/lazarevtill/pets2human/pull/125). Owner @lazarevtill; one agent did the data, analysis and writing; a second agent rebuilds the result blind after scoring
- Source: S422, Therese Rehn (2017), [raw data](https://doi.org/10.6084/m9.figshare.5419210) (figshare file 9348292, MD5 `e7c207ae…`) of Matilda Eriksson, Linda J. Keeling and Therese Rehn, [Cats and owners interact more with each other after a longer duration of separation](https://doi.org/10.1371/journal.pone.0185599), PLOS ONE 12(10):e0185599
- Permission: the DOI registry entry and the figshare page state [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/); the figshare API returns no licence value. The article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: samples recombined into totals. Cat codes are not published
- Labels, coded from video by the authors: **purr** and **meow**, yes or no in each 5 s, also when the cat is out of view; **contact**, body contact started by the cat or by the owner in the same 5 s, not coded when the cat cannot be seen. None is a meaning or an emotion

## Question

T-125 found that a cat's purrs were noted in three-minute episodes with more body contact than usual. Two rivals stayed open: the counts cannot place a purr inside contact, and a quiet purr may only be heard when the filming person is close to the cat.

These data are other cats, sampled every 5 seconds by cameras that do not follow the cat.

**Hypothesis:** purrs fall in the same 5-second samples as contact more often than the same purrs shifted in time.
**Rivals:** (1) both crowd into the greeting after the return, without sharing moments; (2) no link at this scale.

## Seen before this plan

- Totals and counts per cat of purrs, meows and contact, each on its own. **No purr was compared with contact in the same sample.** With the owner present there are 77 purr samples, 73 of them with the cat in view, in 6 cats: 24, 23, 20, 3, 2 and 1.
- 119 of all 196 purr samples lie in the time without the owner. So contact with the owner is not needed for a coded purr.
- The article reports more purring after the longer absence, and no correlation between purring and the owner's talking. It does not test purring against contact.
- Spread of the primary number under random shifts: 0.045 for purrs, 0.037 for meows.

## Frozen comparison

- Samples: phases 1 and 5 (owner present), 56 blocks of about 60 samples: 14 cats, 2 days, 2 phases.
- **Primary number:** over all purr samples with the cat in view, the mean of contact (1 or 0) minus the block's own share of contact, minus the same quantity averaged over the other 13 cats at the same time in the same phase. The last step removes rival 1.
- **Test:** 10,000 random circular shifts of the purrs within every block; two-sided p. Seed 20261224. Nothing is trained.

| Result | Verdict |
| --- | --- |
| p below 0.05, more contact than under shifts | Supported in these cats |
| p below 0.05, less contact than under shifts | Contradicted in these cats |
| Otherwise | Inconclusive |

**What it can and cannot show.** Three cats give 67 of 73 purr samples. The test speaks about *these cats' moments*. It cannot say how many cats behave this way; no interval over cats is given for that reason.

Forecast: supported, with a large difference.

## Secondary, reported whatever the primary says

1. Leaving out each purring cat in turn. **If the result holds only with one cat in, the record says "one cat", not "these cats".**
2. The two phases separately.
3. Meows, the same test (77 samples, 9 cats).

## Known limits

- One trained observer coded purrs and contact from the same video, so an expectation could enter both. No agreement figure is given.
- Three cameras stood in the home, one at the entrance. They do not move, but the distance to the cat varies. A purr during contact may still be easier to hear, for example when the owner holds the cat near the camera.
- Samples in a row are not independent; the shift test keeps the runs of purrs whole except where a run is cut at the block's edge.

## Command

`TABLE.xlsx` is figshare file 9348292; needs numpy, pandas and openpyxl.

```sh
python -m unittest tests.test_cat_purr_contact_moments
python -m experiments.cat_purr_contact_moments inspect TABLE.xlsx
python -m experiments.cat_purr_contact_moments score TABLE.xlsx
```
