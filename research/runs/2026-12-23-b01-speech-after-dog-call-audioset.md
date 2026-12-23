# Run: B01 · in web videos, do people start talking after a dog calls?

- Status: **proposed** (plan only; no before-versus-after number has been computed)
- Species and scope: dogs as callers, people as recipients; 10 s excerpts of public web videos
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan
  as track owner's agent. A second Claude agent is data steward and analyst, a third the checker
- Repository commit, runtime version, date, command: from `main` at `781ac5b`, 2026-12-23. Python 3.13 and NumPy.
  Command, fixed now: `python -m experiments.b01_audioset_speech score LABEL_DIR > result.json`
- Dataset source, pinned version and permitted use: Google, AudioSet
  [temporally-strong labels](https://research.google.com/audioset/download_strong.html), May 2021. The page releases
  them under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Files: `audioset_train_strong.tsv` (SHA-256
  `29e4646c…c92b`), `audioset_eval_strong.tsv` (`ffda0646…0f60`), `mid_to_display_name.tsv` (`6aeaa214…ddf7`)
- Creator, collection and annotation credits: Shawn Hershey, Daniel P. W. Ellis, Eduardo Fonseca, Aren Jansen,
  Caroline Liu, R. Channing Moore and Manoj Plakal,
  [The benefit of temporally-strong labels in audio event classification](https://doi.org/10.1109/ICASSP39728.2021.9414579),
  ICASSP 2021; annotators unnamed. Changes: labels reduced to rates and one index
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: labels only.
  **No audio or video is fetched, and none is needed.** Non-commercial. Published: code and aggregates. No video ID
- Documented basis for each step and any unresolved gap: CC BY 4.0 covers analysis and publishing aggregates with
  credit. The licence does not cover the videos, which are not used. No gap
- Labels and meaning: people marked every distinct sound they perceived, with start and end times. *Speech* and *bark*
  are heard sound types. They do not say whom the speech addresses or why the dog called

## Plan

**Question.** After a dog's call ends and nobody is speaking, does speech start within 2 s more often than speech had
ended within the 2 s before a call began, and is that lean larger than the same lean around birdsong?

**Why it matters.** B01 asks whether a call carries usable information about what a listener does next. The one natural
test so far, [17 dogs playing in one laboratory](2026-12-21-b01-play-human-response.md), found no added human sound after a
call. This asks the same in over a thousand ordinary videos. A lean toward "speech follows the call" would be a
recipient response. It would not show what the call means.

**Mirror comparison.** Annotators cannot hear speech under a loud bark, and may end a call where a voice starts. Both
create speech that seems to begin as the call ends. Both are the same when the clip is played backwards, so they also
create speech that seems to end as a call begins. The test therefore compares the two directions:

- *After:* no speech is active at the end `e` of a call bout, and `e ≤ 8 s`. Outcome: speech starts in `(e, e + 2]`.
- *Before:* no speech is active at the start `s` of a call bout, and `s ≥ 2 s`. Outcome: speech ends in `[s − 2, s)`.

`F` is the mean over clips of the share of eligible bouts with the *after* outcome; `B` is the same for *before*. The
**lean** is `I = (F − B) / (F + B)`, from −1 to 1. It does not depend on how much speech a kind of clip has.

**Baseline sound.** People may mark the end of a sound less exactly than its start, which would tilt `I` for any sound.
Birdsong gets the same treatment, because people rarely answer it: Chirp/tweet, Caw, Coo, Hoot, and Bird vocalization,
in clips with no dog label.

**Definitions, all fixed here.**

- *Dog call:* Bark, Bow-wow, Yip, Howl, Growling, Whimper (dog). Panting and the generic "Dog" label are not calls.
  Growling and Howl count only in clips that also carry Dog, Bark, Bow-wow, Yip, Whimper (dog) or Pant (dog).
- *Speech:* Speech, Male speech, Female speech, Child speech, Conversation, Narration, Shout, Yell, Whispering, Children
  shouting. Laughter, singing, crowds and synthesized speech are not speech.
- Calls no more than 0.5 s apart form one bout. Speech intervals no more than 0.25 s apart are joined.
- One clip is one video. The clip is the unit everywhere.

**Split.** The 16,996 evaluation clips are the rehearsal: the code is debugged there, and its numbers are reported but
decide nothing. The **103,463 training clips are scored once**. No video is in both files; the script checks this.

**Primary statistic.** `D = I(dog) − I(bird)` on the training clips, with a 95% percentile interval from 10,000 resamples
of whole clips within each group, `numpy.random.default_rng(20261223)`.

| Outcome | Verdict |
| --- | --- |
| `I(dog)` interval above 0, `D` interval above 0, and `D ≥ 0.10` | **Supported**: speech follows dog calls more than the mirror and the birdsong baseline explain |
| `D` interval below 0.10 (**the falsifier**) | **Contradicted**: no lean of a useful size |
| Anything else | **Inconclusive** |

A lean of 0.10 means that of 100 speech moments near a call, 55 come after it and 45 before. My forecast is a small
positive `D`, more likely inconclusive than supported.

### Secondary analyses (frozen, cannot change the verdict)

1. **Call type.** `I` for bark (with bow-wow), yip, howl, growl and whimper, using bouts made of one type only. Planned
   contrast: growl and whimper together minus bark. A difference would mean that the *kind* of call predicts whether
   people speak next, which is closer to the project's goal than the primary. 95% interval, no correction, labelled secondary.
2. **Loud bystander sounds** in place of birdsong: thunder, car passing, car horn, train horn, aircraft, helicopter,
   creak, splash. Birdsong is quiet, so it masks less speech than a bark does. If `I` for these is as high as for dogs, the
   lean comes from loudness or from annotation, and a "supported" verdict must say so.
3. **Laughter** (Laughter, Belly laugh, Baby laughter, Giggle, Chuckle) as the outcome instead of speech.
4. **Window:** 1 s and 3 s; and 2 s without the first 0.2 s on each side, where masking would act.
5. **Same bouts:** only bouts eligible in both directions.
6. **Whole clips:** only clips with a label within 0.1 s of both ends, in case an excerpt was shorter than 10 s.
7. **Editing:** without clips that carry Narration, Music or Speech synthesizer.
8. **Time profile:** speech starts after, and ends before, in 0.25 s bins to 3 s, for dogs and birds.

### Controls

- **Swapped clips.** Give each dog clip the speech track of another random dog clip, 1,000 times. This breaks every link
  between call and speech and keeps both tracks' own shape. Report where the real `I(dog)` falls.
- **Synthetic checks before scoring**, in the test file: masking alone, sloppy ends for every sound, a planted response, and
  a planted "dog answers speech". The first two must give `D` near 0, the third above 0, the fourth below 0.

### Rival explanations

| Rival | Prediction | Check |
| --- | --- | --- |
| Speech hidden under the call | both directions equal | Mirror; window without 0.2 s |
| Ends are marked less exactly than starts | same lean for birds | Baseline |
| Loud sounds are annotated differently | same lean for loud bystander sounds | Secondary 2 |
| Dogs call less just after people speak | `I` above 0 without any human response | **Cannot be separated.** The lean is about order, not cause; any verdict says so |
| Editing or trimming of videos | lean changes without edited clips | Secondary 7 |

### Data already inspected

The release page, column layout and label names. Counts of eligible bouts and clips by sound type, and how many of those
clips contain any speech at all (1,033 dog clips eligible in both directions, 448 with speech; 3,411 bird clips, 1,154
with speech; fewer in the evaluation file). An earlier source search counted calls that end in a gap in speech. **No
count, rate or comparison of speech after or before a call has been computed on either file.**

### Budget, stop rule and roles

Minutes of CPU, no model, no fitting. One scoring pass. A crash before output may be fixed and is reported; nothing
changes after output, and anything added is labelled exploratory. The checker writes a second scorer from this plan
before seeing the harness or any result.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01; parent
  [#7](https://github.com/lazarevtill/pets2human/pull/7); plan commit: the first commit of this branch
- Track owner / data steward / analyst / checker: see above; updated when the work is done

## Amendment 1 (2026-12-23, before the rehearsal and before scoring)

Written by the runner. **Seen when this was written:** the plan, the design counts in it, file digests, column names,
label names, that every time has exactly three decimals, that one training row has zero length, and synthetic clips. No
number about speech after or before a call has been computed on either file. The frozen text above is unchanged. These
points were open in it:

1. **Speech touching the boundary.** Speech is active at time `t` if `start ≤ t ≤ end`, both ends included. So speech that
   starts exactly at `e` makes the bout ineligible for *after*, and speech that ends exactly at `s` makes it ineligible
   for *before*. With the usual half-open rule the two directions would treat a tie differently and the mirror would not be
   exact. Times are compared as whole milliseconds.
2. **Who is resampled.** `F` averages over clips with at least one bout eligible for *after*, `B` over clips with at least one
   eligible for *before*. The bootstrap draws from clips with an eligible bout in at least one direction. The random
   generator starts afresh for every comparison; dog clips are drawn first. A draw with no outcome at all has no lean; it
   is left out of the interval and counted.
3. **Groups.** "No dog label" means none of Dog, Bark, Bow-wow, Yip, Howl, Growling, Whimper (dog), Pant (dog). A clip with
   Howl or Growling and no other dog label is in neither group. The loud bystander clips follow the same rule.
4. **Label names.** Narration is "Narration, monologue"; Chuckle is "Chuckle, chortle"; car passing is "Car passing by"; car
   horn is "Vehicle horn, car horn, honking, toot"; aircraft is "Aircraft" and "Fixed-wing aircraft, airplane"; splash is
   "Splash, splatter". Sub-types that are not listed do not count.
5. **Call type.** Bouts are built from all calls first; then only bouts with a single type are used. Bark and Bow-wow are one
   type. Growl and whimper together means growl-only and whimper-only bouts pooled. The contrast resamples dog clips once,
   for both sides together.
6. **Laughter.** Laughter replaces speech everywhere: in eligibility, joining and outcome.
7. **Without the first 0.2 s.** Eligibility is unchanged. The outcome windows become `(e + 0.2, e + 2]` and `[s − 2, s − 0.2)`.
   For 1 s and 3 s windows, eligibility moves with the window (`e ≤ 10 − w`, `s ≥ w`).
8. **Whole clips.** Some label starts at or before 0.1 s and some label ends at or after 9.9 s.
9. **Time profile.** One set of bouts for all bins: `e ≤ 7 s` for *after*, `s ≥ 3 s` for *before*. Shares are clip means.
10. **Swapped clips.** Speech tracks move among all dog clips that have a call, with no clip keeping its own. Eligibility is
    computed again after the swap.

**Added, and unable to change the verdict:**

- *Power, before scoring.* Real training clips give the eligible-clip counts; outcomes are synthetic. All bouts of a clip
  share one outcome per direction, the least informative case.
- *What a lean means as a reply rate, on the rehearsal file.* Real dog calls, speech from other clips, and a planted 1 s
  reply 0.2 to 1.5 s after a chosen share of bouts. The synthetic tests showed why this is needed. With dense barking, a
  reply to 30% of bouts gave a `D` of only 0.076, because a reply to one bark often ends just before the next. So
  "contradicted" cannot be read as "people do not reply". I had first asked for 0.10 in the two planted tests, which the
  plan does not; both missed it (0.076 and −0.087). The tests now ask for a clear sign, as the plan does.

**A limit seen while writing the tests.** The birdsong baseline removes uneven marking only if it acts on both sounds alike.
If call ends were marked less exactly for barks than for birdsong, `D` could move with no reply at all. Secondary 2 is the
only check on this.

## Amendment 2 (2026-12-23, after the rehearsal, before scoring)

**Seen when this was written:** every number the rehearsal gives on the evaluation file, and the power simulation. Nothing
about speech after or before a call in the training file. No definition failed in the rehearsal, so **no definition,
threshold, window or verdict rule changes**. Two reporting additions, neither of which can change the verdict:

1. **Swapped clips for birds too.** The plan asks for this control in dogs only. In the rehearsal the swapped lean for dogs
   was centred a little above 0 (0.02), although the swap breaks every link between call and speech. The shapes of the
   tracks alone can therefore tilt the lean slightly. The same number for birds shows how much of `D` that could make.
2. **One more level in the power table.** In the rehearsal, the mean of `F` and `B` was about 0.25 for dogs, above the
   highest simulated level (0.20). A row for 0.25 is added; the other rows do not change.
