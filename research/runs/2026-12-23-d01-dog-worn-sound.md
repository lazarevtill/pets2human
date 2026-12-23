# Run: is a dog's panting easier to find in the recording that the composite videos carry, and is that recording worn by the dog?

- Status: proposed. Plan frozen by this commit. No label has been joined to this sound
- Species and scope: dogs; S02 only; young dogs playing with their caregiver in one laboratory. Observable sounds only
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and did the sound-only
  search below. A second Claude agent will be analyst, a third the checker
- Repository: branch from `781ac5b`, 2026-12-23
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); caregivers consented to public sharing. Local analysis with credit; only totals are published

## Question

[PR #111](https://github.com/lazarevtill/pets2human/pull/111) found that the release's "collar microphone" files (`M1`) hold a mix of the two room microphones. So
[#41](2026-12-22-d01-collar-mic-pants.md) and [#81](2026-12-23-d01-collar-fresh-dogs.md) did not test a collar microphone. The release also has one composite video per dog,
with sound. For some dogs that sound is a different recording. The [data paper](https://doi.org/10.1038/s41597-026-09095-x) says a wireless microphone on the dog's collar was "the
main source of the recordings".

1. **Is this other recording made by a microphone on the dog?**
2. **If so, does D01's unchanged energy rule find reviewed pant time better in it than in the room microphone?**

**Why it matters.** If distance made the rule fail, a microphone on the dog is the cheapest fix. That is still untested.

## Data already inspected

- **Sound of all 17 composite videos, without labels.** Each was compared with the dog's `M1` file. This fixed the cohort (next section). Levels and correlations were seen.
  The videos were deleted without looking at a picture.
- #81's published numbers on `M1`, and the room microphone's scores for these dogs, which several runs have used.
- The metadata: the cohort has 8 dogs, 13 sessions and 5 recording dates.
- **Not seen:** any label joined to the video sound, for any dog.

## Which dogs (from sound only, already known)

The video sound is aligned to `M1` with #81's onset rule. Then both are cut into 2 s pieces, band-passed at 300 to 8000 Hz, and the shift of the best absolute correlation
within ±20 ms is found. **A dog qualifies if the alignment is accepted and fewer than half of its pieces share one shift** (±1 sample). A fixed shift means the video carries the room mix.

| Result | Dogs | Pieces at one shift |
| --- | ---: | --- |
| Own recording: **the cohort** | 8 | 2% to 3% |
| Room mix | 7 | 92% to 99% |
| Not aligned: left out | 2 | |

No other dog may enter. A dog of the cohort leaves if one of its sessions fails #81's alignment or 90% coverage rule against the video sound.

## Step 1: is it worn by the dog?

For each annotated sound, the level (mean power at 300 to 8000 Hz, in dB) is taken in both recordings, and the value is **video minus room**. Two kinds are compared: the dog's voiced
sounds (#81's list: Growl, Grunt, Bark/yelp, Whine, Moan, Cough/woof) and human vocal sounds (`noise`/`Human`). Sounds that overlap one of the other kind are left out. A dog needs at least 5 of each.

**W = mean over dogs of (video − room for the dog's sounds) − (video − room for human sounds)**, with #81's bootstrap over recording dates.

- A microphone on the dog is much nearer to the dog's mouth than to the caregiver's, so W should be large. A fixed microphone, such as one in a camera, should give about 0.
- **Rule: worn by the dog if W ≥ 3 dB and the lower end is above 0**, with at least 6 dogs and 4 dates.
- If not, stop. Report that the recording is not shown to be worn by the dog. Step 2 is then not computed.

## Step 2: primary

Everything is #81's, unchanged: 20 ms frames, detector, chance-corrected pant-time score, onset alignment of each session, 10,000 resamples of whole dates with
`default_rng(20261221)`. The video sound takes the place of the `M1` file.

**Primary statistic: the mean over dogs of (video score − room score).**

| Outcome | Verdict |
| --- | --- |
| Lower end above 0 **and** mean ≥ 0.10 | **Supported**: a microphone on the dog helps this rule |
| Upper end below 0.10 (**the falsifier**) | **Contradicted**: distance is not what made this rule fail |
| Anything else, fewer than 6 dogs or 4 dates, or more than 1 session accepted against another dog's video sound | **Inconclusive** |

**Precision.** With the spread between dogs seen in #81, eight dogs give about ±0.05. So a true gain between about 0.05 and 0.15 will probably come out as "inconclusive".

**Forecast.** Step 1 passes clearly. The mean difference is about +0.05 and the verdict "inconclusive".

## Secondary, which cannot change the verdict

1. **Local contrast**, #81's analysis (d) and its table: is a pant louder than the second beside it, and more so in the video sound (bar 0.05)?
2. The same contrast for the dog's voiced sounds. A microphone on the dog should raise it.
3. The primary without frames within 1 s of human sounds, and with one date left out.
4. The same primary on `M1` for the same 8 dogs, to show what #81's file gave them.
5. Half check of the alignment, as in #81.

## Rival explanations

| Rival | Check |
| --- | --- |
| The video sound comes from a camera, not the dog | Step 1 |
| It was cut or edited, so time slips | #81's coverage rule and half check |
| It is compressed (AAC), which removes quiet detail | Stated limit; the format is reported. It can only hide a gain |
| Annotators listened to the room recording | Pants that only the dog's microphone hears count as false. Stated limit; local contrast uses labelled pants only |
| Rubbing, steps and the tag are loud on the dog | Secondary 3 covers people nearby, not the dog's own noise. Stated limit |

## Seed, budget, stop rule, privacy

One scoring pass per step, on pushed code, no fitting. Step 1 is pushed before step 2 is run. About 3.4 GB of video is fetched by range requests, checked by CRC-32, reduced to sound with macOS `afconvert` and deleted at
once, unwatched. The sound is deleted after the check. No dog code, name, date or per-dog value is published in a way that names the dog.

## Amendment before scoring · 2026-12-23

Written with the harness, before any label was joined to this sound. It changes no rule. It fixes what the plan left unsaid:

- **Video sound** is the mean of the file's two channels, as in the search that fixed the cohort. In the cohort's files one channel holds the recording and the other is
  silent (below −100 dB), so the mean is that recording at half its size. A fixed factor cancels in W and changes no ranking.
- **Step 1** uses sounds that lie wholly in the stretch both recordings cover. A dog's value is the mean over its sounds, with its sessions pooled.
- **Wrong-dog control:** each session is also aligned to the video sound of the next dog of the cohort that was recorded on another date.

## Results · 2026-12-23

**Cohort.** The sound-only rule gave the plan's split: 8 dogs with their own recording (2% to 3% of pieces at one shift), 7 with the room mix (92% to 99%), 2 not aligned.

**Step 1, scored once at `c38522b`: not shown to be worn by the dog.** Only 3 dogs on 3 dates could be used, and 6 and 4 were needed. One dog left because a session could not be
placed, four had fewer than 5 of one kind of sound. In these 3 dogs, W = −4.0 dB (−9.9 to −0.1): human sounds gained more in the video than the dog's voiced sounds did. The
plan asked for +3 dB. **Step 2 is not computed.**

## Handoffs and track record

- Track D01. Parents: [#41](https://github.com/lazarevtill/pets2human/pull/41), [#81](https://github.com/lazarevtill/pets2human/pull/81), [#111](https://github.com/lazarevtill/pets2human/pull/111)
- Plan commit: the first commit of this branch. Log, source and discovery rows: added with the results
