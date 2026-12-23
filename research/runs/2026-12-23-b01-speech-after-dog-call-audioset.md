# Run: B01 · in web videos, do people start talking after a dog calls?

- Status: **contradicted within scope** under the frozen rule: no net lean of 0.10 or more toward speech after dog calls,
  relative to birdsong. A smaller lean, or replies balanced by dogs calling after speech, is not excluded.
  `D` = −0.032 (95% interval −0.084 to +0.019). Scored once. A blind second scorer got the same numbers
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

## Results (2026-12-23)

**Verdict: contradicted.** The training file was scored once, with the code of commit `e876cc2`. The upper end of the `D`
interval, 0.019, is below 0.10. The lean for dogs is itself not shown to be above 0.

| Group | Clips after / before | `F`: speech starts within 2 s after | `B`: speech ended within 2 s before | Lean `I` (95% interval) |
| --- | --- | --- | --- | --- |
| Dog calls | 1,441 / 1,574 | 0.256 | 0.241 | +0.031 (−0.012 to +0.074) |
| Birdsong | 4,864 / 5,429 | 0.193 | 0.170 | +0.063 (+0.033 to +0.093) |
| `D`, dog minus bird | | | | **−0.032 (−0.084 to +0.019)** |

When a dog's call ended and nobody was speaking, someone started within 2 s about 26% of the time. When a call began and
nobody was speaking, speech had ended within the 2 s before about 24% of the time. Both are clip means.
Birdsong shows the same small lean, or a larger one. The forecast in the plan, a small positive `D` and probably an inconclusive verdict, was wrong.

**This is about order in time in web videos, not cause.** The comparison cannot separate "people answer dogs" from "dogs call
less just after speech". Nothing here says what a call means.

### Could this sample have seen a lean?

Yes, for the size named in the plan. The simulation was run before the rehearsal and before scoring, with real eligible-clip
counts and synthetic outcomes. The sample gives "supported" 80% of the time when the true `D` is:

| Mean of `F` and `B` | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 |
| --- | --- | --- | --- | --- | --- |
| `D` detected 80% of the time | 0.25 | 0.17 | 0.14 | 0.13 | 0.13 |

The real level was 0.25 for dogs and 0.18 for birds. At levels 0.15 to 0.25, a true `D` of 0 gives "contradicted" in 62% to
95% of runs, and a true `D` of 0.10 gives it in at most 2%.

**In terms of replies.** On the rehearsal file, a planted reply after 1 bout in 20 raised the lean from 0.016 to 0.077, and
after 1 bout in 10 to 0.126. So the rule's 0.10 matches an added reply to about 1 call in 10, and the interval found here
leaves room for less than 1 in 20. This holds only if barks and birdsong are marked alike, and if dogs do not call more just
after people speak. In real clips the dilution that worried us in Amendment 1 is much weaker than in the synthetic ones.

### Controls

- **Swapped clips.** With speech tracks shuffled between dog clips, the lean averages +0.019 (95% of swaps from −0.033 to
  +0.072). The real dog lean is ordinary among them: 31% of swaps are as high or higher. For birds the average is +0.028
  (−0.005 to +0.058) and 1.5% of swaps reach the real lean. So birdsong seems to have a small lean
  of its own. Its cause is not known: ends may be marked unevenly, or people may comment on birds.
- **If the bird lean is itself a human reaction**, subtracting it hides part of a dog effect. The dog lean alone, with no
  baseline, still does not clear 0 or its own swapped clips.
- **Synthetic worlds.** All four behave as the plan requires.

### Secondary analyses (none can change the verdict; no correction for their number)

| Analysis | Dog lean | Baseline lean | Difference |
| --- | --- | --- | --- |
| 2. Loud bystander sounds as baseline | +0.031 (−0.012 to +0.074) | +0.018 (−0.034 to +0.071) | +0.013 (−0.055 to +0.083) |
| 3. Laughter instead of speech | +0.184 (+0.083 to +0.286) | +0.137 (+0.036 to +0.237) | +0.047 (−0.100 to +0.190) |
| 4. Window 1 s | +0.046 (−0.008 to +0.096) | +0.066 (+0.032 to +0.102) | −0.021 (−0.085 to +0.039) |
| 4. Window 3 s | +0.053 (+0.013 to +0.094) | +0.064 (+0.038 to +0.091) | −0.010 (−0.058 to +0.039) |
| 4. Window 2 s without the first 0.2 s | +0.027 (−0.025 to +0.079) | +0.058 (+0.023 to +0.092) | −0.031 (−0.094 to +0.031) |
| 5. Same bouts in both directions | +0.001 (−0.056 to +0.058) | +0.061 (+0.023 to +0.101) | −0.060 (−0.130 to +0.009) |
| 6. Whole clips | +0.059 (+0.014 to +0.104) | +0.054 (+0.023 to +0.085) | +0.005 (−0.049 to +0.060) |
| 7. Without edited clips | +0.032 (−0.013 to +0.076) | +0.069 (+0.038 to +0.099) | −0.037 (−0.091 to +0.018) |

For speech, no version puts the difference above 0, and every upper end is below 0.10. Two versions put the dog lean itself
above 0 (3 s, whole clips); birdsong leans as much in both. Laughter starts after both sounds more than it ends before
them; whether dogs differ from birds there is open.

**1. Call type.** Growl and whimper together minus bark: −0.070 (−0.206 to +0.063). The kind of call is not shown to matter.

| Type | Clips after / before | Lean `I` (95% interval) |
| --- | --- | --- |
| Bark and bow-wow | 1,020 / 1,075 | +0.058 (+0.007 to +0.108) |
| Yip | 94 / 116 | −0.199 (−0.405 to −0.013) |
| Howl | 75 / 82 | −0.071 (−0.407 to +0.239) |
| Growl | 132 / 153 | +0.009 (−0.172 to +0.184) |
| Whimper | 92 / 116 | −0.038 (−0.222 to +0.136) |

The bark lean is about the size of the birdsong lean. The yip lean points the other way, but it is one of five types, with
few clips and no correction. It is a lead, not a finding.

**8. Time profile.** In both directions speech boundaries crowd next to the call. For dogs, 7.1% of eligible bouts (clip mean) have speech
starting in the first 0.25 s after the call, and 7.1% have speech ending in the last 0.25 s before it. By 1 s both are near
2.5%. Birdsong shows the same shape (5.4% and 4.6%). Hidden speech, uneven marking or quick turns in both directions would
all look like this. All bins are in the JSON.

### Rehearsal (evaluation file, decides nothing)

`D` = +0.102 (−0.024 to +0.230), dog lean +0.071 (−0.038 to +0.183), bird lean −0.032 (−0.097 to +0.034); 176 and 163 dog
clips. The training file gave the opposite sign, inside the rehearsal's wide interval. No rule was changed because of it.

### Blind check (a separate agent, before it saw this code or these results)

The checker wrote its own scorer from the plan and the amendments' text, and scored the training file once. It got the same
`F`, `B`, `I`, `D` and intervals for the main comparison, and the same clip counts. Its secondary numbers agree within
0.001, and their interval ends within 0.004. It used 200 clip swaps instead of 1,000. Before it had Amendment 1, it had scored only the
evaluation file (`D` = 0.101, −0.026 to 0.230). The verdict stays "contradicted" with two other rules for boundary ties,
with bouts pooled instead of averaged by clip, with only the bouts usable in both directions, and without birdsong clips
that also carry the label `/m/01z5f` (Canidae).

What it tried beyond the plan is exploratory:

- **The method can see replies.** After a telephone rings, speech gives a lean of 0.317 (0.206 to 0.426). Nobody planned this
  control: it stood out among 69 other sounds, whose average lean is 0.036. Dogs are ordinary among them.
- **The 0.10 bar is high.** Adding speech after 5%, 10% and 20% of the real dog bouts moves `D` to 0.019, 0.066 and 0.127. If
  −0.032 is what no replies look like, replies to one call in ten would still miss the bar. Read the verdict as "no large
  net lean", not as "people do not respond".
- **Repeated calls.** An answer to one bark also comes before the next. With no other call within 2 s, `D` is −0.038
  (−0.127 to 0.051).
- **Different clips.** `F` and `B` average over partly different clips. Secondary 5 uses the same bouts for both and agrees.

## Conclusion

In these 10 s web clips, speech did not follow a dog's call more often than the mirrored comparison and birdsong would lead
one to expect. This agrees with [17 dogs playing in a laboratory](2026-12-21-b01-play-human-response.md), where no added
human sound was found after a call. **Evidence strength: moderate, for no net lean of 0.10 in these labels.** It is weak
evidence about whether people ever respond to dogs.

## Limits

- **A net measure.** If people speak more just after calls and dogs call more just after speech, the two cancel. This is the
  strongest rival explanation left. The labels cannot test it, because they do not say who is spoken to.
- Speech that starts while the dog is still calling is not counted. Neither is a reply in gesture, touch or movement.
- Annotators heard 10 s excerpts chosen for sound events. The clips are not a sample of daily life with dogs. The person
  heard may be filming, commenting to viewers, or on a television.
- The baseline works only if barks and birdsong are marked with equal care. The loud bystander sounds are the only check on
  this, and they agree.
- One clip per video, but nothing links videos from the same uploader. The intervals treat clips as independent.
- The power simulation gives all bouts of a clip one shared outcome, and assumes that birds have no lean.

## Deviations and disclosures

- Amendments 1 and 2 were pushed before scoring (`8d59144`, `e876cc2`). Amendment 1 came before the rehearsal.
- Eligible clips are slightly fewer than in the plan: 1,024 dog clips instead of 1,033, and 3,395 bird clips instead of
  3,411. The plan's counts used the half-open rule and did not join speech gaps. That rule gives the plan's counts exactly.
- The first power run was stopped by a one-hour limit and printed nothing. The simulation was rewritten to run faster, with
  the same design. The rehearsal and power runs were repeated on the final code; every earlier number stayed the same.
- Before the score, boundary ties were counted on the evaluation file: two among 531 dog bouts, ten among 2,118 bird bouts.
- After the score, one recount of eligible clips was made for the point above. Nothing else was computed after the score.
- In the JSON, `of_which_with_speech_` (with a trailing underscore) belongs to the clips eligible in both directions.

## Reproduction

Python 3.13.13, NumPy 2.3.5. `LABEL_DIR` holds the three label files from the release page. The script checks their digests.

```
python -m unittest tests.test_b01_audioset_speech
python -m experiments.b01_audioset_speech power LABEL_DIR
python -m experiments.b01_audioset_speech rehearse LABEL_DIR
python -m experiments.b01_audioset_speech score LABEL_DIR
```

Outputs: [score](2026-12-23-b01-speech-after-dog-call-audioset.json) (SHA-256 `2e372511…b9a6`),
[rehearsal](2026-12-23-b01-speech-after-dog-call-audioset-rehearsal.json),
[power](2026-12-23-b01-speech-after-dog-call-audioset-power.json).

## One next discriminating test

Test whether two opposite effects cancel. In existing recordings of people with their dogs, longer than 10 s, mark blind for
each utterance whether it is addressed to the dog. Compare the share of dog-addressed utterances among those that start
within 2 s after a call with the share among those that end within 2 s before one. A higher share after calls would show
replies that this net measure hides. An equal share would leave no sign of them. Missing input: recordings with addressee
marks and terms that allow this use. No new recording, playback or provocation is needed.

## Handoffs at the end of the run

- Data steward and analyst: a second Claude agent (Opus 5.6). Verified the digests, one clip per video, and no video in both
  files; wrote the harness, tests and amendments; ran the power simulation, the rehearsal and the single score.
- Checker: a third Claude agent, working from the plan and the text of the amendments alone. It
  matched the score; see [the blind check](#blind-check-a-separate-agent-before-it-saw-this-code-or-these-results).
- Commits: plan `635e5d8`, harness `8d59144`, scored code `e876cc2`, rehearsal output `ef12480`, raw score `daa19f5`.
  [PR #107](https://github.com/lazarevtill/pets2human/pull/107).
- Records: this PR's rows in [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log) and
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
