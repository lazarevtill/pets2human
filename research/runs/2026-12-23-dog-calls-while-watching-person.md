# Run: do dogs call more while they are looking at a person?

- Status: **on hold for source review; no claim is made.** What can be read now is a
  [retrospective subset](#bounded-reading-videos-without-a-no-derivatives-licence-2026-12-23): 17 videos with a detected call, none under a
  "no derivatives" licence. There, detected calls filled 2.3 percentage points *less* of the watching time (−5.0 to +0.3).
  The [35-video result](#results-on-the-71-licensed-videos-retrospective-2026-12-23), +1.0 points (−2.1 to +4.4), "contradicted" under the frozen rule, is kept as
  history: 18 of its videos carry a "no derivatives" licence, and whether that allows this use is open. All videos were first fetched and scored after a rights
  hold that had not been read. Plan frozen in `9a6cd22` before any sound was fetched
- Species and scope: dogs in user-uploaded home videos that show exactly one dog. Observable events only: a detected dog
  call, and a spell that annotators marked as "dog watch person". Nothing here says why a dog calls or what it wants.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.6) wrote this plan.
  A second Claude agent will be data steward and analyst, a third the checker.
- Repository commit: branch from `781ac5b`

## Question

Within the same video, is a dog's call more likely during the seconds it is marked as watching a person than during the
other seconds when both the dog and a person are in view?

- **Hypothesis:** yes. Calls that go with looking at a person are what one would expect if some calls are directed at people.
- **Competing explanations:** the person was talking and the dog looked up; the dog was nearer the microphone; annotators
  heard the call and were readier to mark watching; the two are unrelated.

This matters for the project because a call can only be tied to a listener if one can first show when a listener is
being addressed. Looking is the simplest observable sign. A positive result would not show that a call has meaning.

## Data and terms

- **VidOR** ([Shang and coauthors, 2019](https://xdshang.github.io/docs/vidor.html)): 7,835 training and validation videos,
  with timed relations such as "dog watch adult" drawn by annotators. The page links the lead author's
  [release](https://huggingface.co/datasets/shangxd/vidor), marked CC BY-SA 4.0. Revision `ada7e5c`.
- **The videos** come from YFCC100M, whose
  [authors state](https://cacm.acm.org/research/yfcc100m) that every item was published under a Creative Commons licence.
  Each video's own licence is listed only in the YFCC100M table, which needs a signed agreement. It was not signed, so
  this run treats every video as if it had the strictest variant (BY-NC-ND): local, non-commercial analysis, nothing shared.
- **FSD50K** ([Fonseca and coauthors, 2022](https://doi.org/10.5281/zenodo.4060432)), evaluation clips only, to set the
  detector's threshold. Dataset CC BY 4.0, clips under their own Creative Commons licences. Local use only.
- **YAMNet**, Apache 2.0, as already used in this project.
- Published: original code and aggregate numbers. No video, frame, sound, video ID, uploader, box or per-video value.
  Video files are deleted once the sound is extracted, and the sound is deleted after the check.

## Data already inspected

Only annotations. Among the 7,835 videos, 420 show exactly one dog and 372 of those also show a person. The author has
seen counts and total seconds of watching, and counts of other relations. No sound was opened, and no call was related to
any relation. A data search before this plan looked up uploaders in a public copy of the YFCC100M table. That copy has
been deleted and is not used.

## Eligibility, from annotations alone

1. Exactly one object labelled dog in the whole video, and at least one adult, child or baby.
2. Usable time: frames where the dog and a person both have a box.
3. At least 2 s of usable time inside "dog watch person" spells and at least 2 s outside them.

This gives 100 videos (about 16 minutes inside). The one-dog rule means that a call can hardly come from another visible
dog. A dog out of view remains possible.

## Measures

- Sound: 16 kHz mono. YAMNet windows of 0.975 s every 0.48 s.
- **Dog-call score** of a window: the largest of Bark, Yip, Howl, Bow-wow, Growling and Whimper (dog). Pant and the
  generic Dog class are left out.
- **Threshold**, fixed before any VidOR sound is scored: on FSD50K evaluation clips, the lowest of 0.05, 0.1, 0.2, 0.3
  and 0.5 at which at most 1% of windows are flagged in 300 randomly drawn clips without any animal label. The share of
  clips labelled Bark or Growling with at least one flagged window is reported beside it.
- A window counts if at least half of it is usable time. It is inside if at least half of its usable part is watching.

## Go or stop, before the primary is computed

With the threshold fixed, count eligible videos with at least one call window in usable time, **without looking at whether
calls fall inside or outside**. These are the informative videos.

- Fewer than 15: stop. Report the count and mark the question blocked for lack of calls.
- 15 or more: write down the mean call share over all usable windows of the informative videos (call it m) and the
  simulated power for a call rate inside that is 1.5 and 2 times the rate outside. Push that, then score once.

## Primary analysis

For each informative video, a = share of inside windows with a call, b = share of outside windows with a call.
**D = mean of (a − b) over informative videos.** If calls and watching are unrelated, D is expected to be 0 whatever the
length of the spells.

- Interval: 95% percentile bootstrap over videos, 10,000 draws, seed 20261223.
- p: rotate each video's watching track by a random offset within its usable windows, 10,000 times. Two-sided.

| Outcome | Verdict |
| --- | --- |
| Interval above 0 and p ≤ 0.05 | Supported within scope |
| Upper end below 0.4 m (a rate about 1.5 times higher would give this much or more) | Contradicted: no increase of that size |
| Anything else | Inconclusive |

**Forecast:** inconclusive. About a quarter of the videos may contain a call, and the spells are short.

## Secondary and controls, which cannot change the verdict

1. **Speech.** The same D for YAMNet's Speech class at 0.5. If speech rises as much as calls, the dog may be looking at
   whoever is talking. Then repeat the primary without windows where speech is at or above 0.5.
2. **Nearness.** Compare the dog's box area inside and outside. Repeat the primary after matching inside and outside
   windows on terciles of box area within each video.
3. **Direction in time.** Share of calls in the 2 s before a spell starts against the first 2 s of the spell.
4. **Any sound.** The same D for overall loudness in dB. A dog that looks because something happened would show here.
5. **Rate ratio:** calls observed inside divided by calls expected from each video's overall rate.
6. The primary at the thresholds just below and above the chosen one, and for barks alone.
7. Without videos whose Flickr IDs are close enough to suggest one upload session (within 2,000,000 of each other): keep
   one video per group.

## Limits known in advance

- Uploaders are unknown, so several videos may come from one person and one dog. The interval may be too narrow.
- Whether annotators heard the sound is not documented in what was read. If they did, the labels are not blind to calls.
- "Watch" was marked from the picture and may miss looks toward the person filming, who is not in view.
- YAMNet misses quiet calls and can take other sounds for barks. A constant error rate would pull D toward 0.
- Web videos are chosen by people for being worth sharing.

## Seed, budget, stop rule and approval

Seed 20261223 throughout. About 1 GB of downloads and an hour of CPU at two threads. One scoring run on pushed code.
No model is fitted or tuned; YAMNet is used as released. No playback, no contact with uploaders or authors.

## Handoffs and track record

- Track ID: new. Related: B01 (recipient response), which asks what listeners do after a call.
- Track owner: @lazarevtill; Claude Code (Opus 5.6) acting. Data steward and analyst: a second agent. Checker: a third.
- Plan commit, PR, log, source and discovery rows: added with the work

---

## Amendment 1 (2026-12-23, before scoring)

Written and pushed before any call was compared with any watching spell. The text above is unchanged. The code that
made these numbers never puts a call next to a watching label: a test plays every call track backwards and gets the
same counts and the same simulated power.

### Inputs as found

- My own eligibility code finds 420 one-dog videos, 372 with a person and **100 eligible**, the same 100 as the author's
  script: 16.0 minutes inside spells, 39.1 minutes outside.
- All 100 videos were fetched with range requests (485 MB), and every CRC matched. **None is lost:** each has a sound
  track that decodes. Five are FLV files named `.mp4`. `afconvert` cannot open those, so the harness takes out their MP3
  stream first.
- Sound and picture lengths agree within 0.41 s in every video. In one video the sound starts 0.19 s after the picture;
  in the other 99 the gap is under 0.04 s. No correction is made.
- The FSD50K clips came one by one from a [mirror](https://huggingface.co/datasets/Fhrozen/FSD50k) at revision `ccf1aca`.
  All 450 match the CRC-32 listed in the official Zenodo archive, and that archive lists the same 10,231 clips as the
  official ground truth.

### Threshold: 0.05

| Threshold | Windows flagged in 300 clips without an animal label (5,603 windows) | Bark or Growling clips with a flag (150 clips) |
| ---: | ---: | ---: |
| **0.05** | **0.50%** | **81%** |
| 0.1 | 0.23% | 79% |
| 0.2 | 0% | 75% |
| 0.3 | 0% | 73% |
| 0.5 | 0% | 67% |

0.05 is the lowest value on the plan's list, so secondary 6 has only a threshold above it, 0.1.

### Go or stop: go

**47 of 100 videos have at least one call window in usable time.** The limit was 15. They hold 3,945 usable windows, of
which 467 are call windows. In 11 videos there is only one. All 100 videos have at least one inside and one outside window.

- **m = 0.142**, so the "contradicted" line is an upper end below 0.4 m = 0.057.
- On average 31% of usable windows are inside. A rate 1.5 times higher would then give about 0.43 m, as the plan assumed.

### Simulated power

400 simulated data sets per line, using the real watching tracks, each video's own call share, and calls as clustered
as the real ones (correlation between neighbouring windows 0.35).

| True rate inside / outside | Supported | Inconclusive | Contradicted |
| ---: | ---: | ---: | ---: |
| 1 | 3% | 15% | 82% |
| 1.5 | 77% | 21% | 3% |
| 2 | 99.5% | 0.5% | 0% |

This is optimistic. It gives every video the same ratio and treats the videos as independent. The plan's forecast,
"inconclusive", assumed about 25 informative videos and is left as it was.

### Choices the plan left open

1. A video enters only if it has at least one inside and one outside window. m is the mean of the per-video call shares.
2. "At" a threshold counts as flagged. The verdict table is read from the top, and the first row that fits applies.
3. Rotation is circular over a video's usable windows in order, with every offset equally likely. p counts the observed
   arrangement as one of the draws.
4. Speech: YAMNet's Speech class alone, on the same 47 videos, and also on all videos that contain speech.
5. Nearness: box area as a share of the picture, averaged over the usable frames of a window. In each tercile that holds
   both kinds of window the difference is weighted by n_in × n_out / (n_in + n_out).
6. Direction: only spells that begin while dog and person are already in view, with at least one outside window centred
   in the 2 s before and one inside window centred in the first 2 s. Averaged over spells, then over videos.
7. Loudness: also without call windows, because calls are loud themselves.
8. "Barks alone" is the class Bark. For another threshold or class, the informative videos and m are worked out again.
9. Upload groups: sort by ID, join neighbours within 2,000,000, keep the lowest ID.

### Did the annotators hear the sound?

[The paper](https://doi.org/10.1145/3323873.3325056) does not say. It never mentions sound, audio or muting. It says that
annotators browsed the clip in which both objects of a pair appear and marked first and last frames, and that they were
paid one point per clip viewed and eight per relation found. So the labels cannot be called blind to calls.

---

## Amendment 2 (2026-12-23, after the first score, before the recomputation)

**What went wrong.** At 18:51 CET the maintainer asked for this test to stay a plan until each video's licence was
established, or to be limited to videos with independently verified public terms. The videos were fetched from 18:56 and
scored at 19:23. Nobody on this track had read the comment. The fault is the agents', not the maintainer's or the data's.

**What was done.** VidOR keeps the Flickr ID of each video. Flickr's public
[oEmbed service](https://www.flickr.com/services/oembed/) states the licence of a public item without a login. All 100
eligible videos were looked up on 2026-12-23. The YFCC100M table was not used.

| Public licence today | Videos |
| --- | ---: |
| CC BY 2.0 | 8 |
| CC BY-SA 2.0 | 2 |
| CC BY-NC 2.0 | 9 |
| CC BY-NC-SA 2.0 | 16 |
| CC BY-ND 2.0 | 16 |
| CC BY-NC-ND 2.0 | 20 |
| **Creative Commons, together** | **71** |
| All Rights Reserved | 4 |
| Item page answers, but shows no licence | 9 |
| Not found | 16 |

**Rule.** Only the 71 videos with a public Creative Commons licence are used. The other 29 are out, whatever they were
published under before. Their sound and scores have been deleted. The rule looks at the licence and at nothing else. The harness
now enforces it: without a licence check no later step reads any video.

**What stays the same.** Eligibility, threshold 0.05, windows, primary, table, seed and secondary analyses. One analysis is
added, which cannot change the verdict: the primary without the "no derivatives" licences (36 of the 71). Nothing
derived from a video is shared, only totals, so those licences are not thought to forbid this use. The extra analysis shows what the
result would be if the maintainer reads them more strictly.

**Go or stop, recounted: go.** 35 of the 71 videos have a call window (2,971 usable windows, 284 with a call; nine videos have
only one). m = 0.124, so the "contradicted" line is 0.050. Simulated power is lower than before:

| True rate inside / outside | Supported | Inconclusive | Contradicted |
| ---: | ---: | ---: | ---: |
| 1 | 4% | 38% | 59% |
| 1.5 | 52% | 43% | 5% |
| 2 | 92% | 8% | 0% |

**Status of the new number.** It is not a fresh test. The result for all 100 videos was known when this was written, and most
of the same videos are used again. The new number replaces the first as this run's result, and it is labelled retrospective.
The first score stays in the history of this branch at `a87e262` and is not used for any claim.

**Forecast:** close to the first difference with a wider interval, so probably inconclusive.

---

## Results on the 71 licensed videos (retrospective, 2026-12-23)

Computed once, on pushed commit `2b2b523`. Row 3 below was corrected after the independent check. Numbers: [aggregate JSON](2026-12-23-dog-calls-while-watching-person.json).

**What was measured:** a sound that YAMNet scores as a dog call, and a spell that annotators marked as "dog watch person".
Nobody listened to the sound, and nothing here says what a call is for.

### Primary

| Videos | Call share inside − outside (D) | 95% interval | p | Line for "contradicted" (0.4 m) | Verdict |
| ---: | ---: | ---: | ---: | ---: | --- |
| 35 | **+0.010** | −0.021 to +0.044 | 0.61 | 0.050 | **Contradicted: no increase of that size** |

Detected calls were not clearly more frequent while the dog was marked as watching a person. The mean call share, averaged over the 35
videos, was 12.4% (9.6% if windows are pooled). The upper end is close to the line, and it still allows a rate about 1.4 times as high inside as outside. So this rule
excludes a rise of 1.5 times, narrowly, and not a smaller one. The simulation gave this verdict in only 5% of cases when a rise
of 1.5 times was real. The forecast in Amendment 2 was "probably inconclusive".

### Secondary and controls

None of these can change the verdict. They are not corrected for their number.

| Check | Videos | Difference inside − outside | 95% interval | p | The same table would say |
| --- | ---: | ---: | ---: | ---: | --- |
| 1. Speech, videos with calls | 35 | −0.083 | −0.144 to −0.026 | 0.015 | |
| 1. Speech, all videos with speech | 67 | −0.049 | −0.097 to −0.001 | 0.074 | |
| 1. Calls, windows with speech left out | 32 | +0.004 | −0.056 to +0.075 | 0.91 | Contradicted (line 0.080) |
| 2. Dog's box, share of the picture | 35 | −0.011 | −0.044 to +0.019 | 0.28 | |
| 2. Calls, matched on box size | 35 | +0.010 | −0.024 to +0.042 | 0.65 | Contradicted (line 0.050) |
| 3. Calls, first 2 s of a spell − 2 s before | 31 | −0.033 | −0.107 to +0.036 | | |
| 4. Loudness, dB | 35 | −0.26 | −1.56 to +1.13 | 0.72 | |
| 4. Loudness without call windows, dB | 34 | −0.33 | −1.76 to +1.11 | 0.67 | |
| 6. **Calls at threshold 0.1** | 24 | +0.023 | −0.022 to +0.069 | 0.30 | **Inconclusive** (line 0.050) |
| 6. **Bark class alone** | 25 | +0.023 | −0.018 to +0.071 | 0.32 | **Inconclusive** (line 0.042) |
| 7. One video per upload group | 33 | +0.014 | −0.020 to +0.050 | 0.48 | Contradicted (line 0.052) |
| 8. Without "no derivatives" licences | 17 | −0.023 | −0.050 to +0.003 | 0.39 | Contradicted (line 0.044) |

- **Rate ratio (5):** 129 call windows inside against 117 expected from each video's overall rate, 1.10 times
  (0.96 to 1.28). This compares inside with the whole video, so it understates inside against outside.
- **Speech** was detected less often during watching, not more. The planned worry, that dogs look up at whoever is
  talking and call at the same moment, does not show here.
- **The two checks in bold undercut the verdict.** Stricter detection keeps fewer videos and leaves room for a rise of
  1.5 times. The verdict holds for the threshold fixed in advance, not for every reasonable detector.

### Exploratory (chosen after the first score)

- Of the 284 call windows, 98 (35%) score between 0.05 and 0.1. These weak detections separate the primary from the
  stricter check.
- YAMNet scores Speech at 0.5 or more in 6% of call windows and in 49% of the other usable windows (all 71 videos).
  Talking may hide calls. Speech was rarer inside, so this would more likely hide calls outside than inside.
- Per video, D is above 0 in 14, below 0 in 20 and 0 in one.

### Self-check, not independent

A second route rebuilds the primary straight from the annotation files, on a 1 ms grid, with plain loops. It gives
the same D, m, 35 videos, 2,971 windows and 129 + 155 calls, and with another seed an interval of −0.022 to +0.045. It
reuses the saved YAMNet scores, so it does not test the detector.

### Independent check

A separate Claude agent wrote its own scorer from the plan and the amendments, computed the YAMNet scores again from the sound, and scored
before it read the results or the code. The status line at the top had already told it the verdict, so it was not blind.
It got D = +0.010 (−0.023 to +0.046), p = 0.60, 35 videos, 284 call windows: contradicted. It left out the last, padded window of
each sound; with that window included it got the numbers above exactly.

It found two faults, both corrected here:

- **Row 3 broke its own rule** (Amendment 1, choice 6). Five of 102 spells started when the dog or the person came into view, so they had
  no real "before". The row first read −0.006 (−0.065 to +0.050) in 32 videos.
- **One step ignored the licence check.** `listen` scored every sound file in the folder. So the sentence "no later step reads any
  video" in Amendment 2 was not true of the code when it was written. The sound of the 29 excluded videos had been deleted before, and none entered the result.
  The step now reads the licence list, and a test covers it.

What it tried beyond the plan is exploratory:

- **The verdict sits on one threshold.** At 0.03, 0.04 and 0.05 the table says contradicted. At 0.06, 0.07, 0.08, 0.1, 0.15 and 0.2 it says inconclusive, and
  the difference grows to +0.036.
- Leaving out one video makes the verdict inconclusive in 2 of 35 cases, and leaving out two in 102 of 595. Another seed never does (500 tried).
- Row 7 is inconclusive if upload groups are formed before the videos with calls are picked (31 videos, +0.015).
- With a planted rise of 1.5 times on the real tracks, the rule says supported in 55% and contradicted in 3%.
- In 33 of the 98 weakest detections (0.05 to 0.1) YAMNet's top class was Speech, and in none of the 55 strongest (0.5 or more). Some weak detections may
  be people.

### The first score

All 100 videos were scored once, on `833c354`, before the licence check: D = +0.004 (−0.029 to +0.039), 47 videos, same verdict.
It is given so that readers know what had been seen. No claim rests on it.

## Rights note (2026-12-23, after the independent check)

The maintainer asked for a private record that ties each copy to its original, with creator, licence and version, and for a second
agent to check it. Both are done. A Claude agent that had not worked on this run checked the record. It is not a lawyer, and neither is the
author of this note. **The maintainer decides whether the reading below is accepted.** Until then the PR stays a draft.

**What the private record holds.** For each of the 71 videos: VidOR's ID, the Flickr item page, the creator and their page, the licence with its
version and link, and the date of the look-up. VidOR
[documents](https://xdshang.github.io/docs/vidor.html) its ID as the video's ID in YFCC100M, and that collection
[uses the Flickr ID](https://cacm.acm.org/research/yfcc100m). All 71 item pages carry the same number. The checker looked up 15 again and got
the same answers. For each of the 450 FSD50K clips: page, title, uploader and licence, all equal to the official release's own table.

| FSD50K clips, licence and version | All 450 | Without an animal label | Bark or Growling |
| --- | ---: | ---: | ---: |
| CC0 1.0 | 205 | 136 | 69 |
| CC BY 3.0 | 154 | 105 | 49 |
| CC BY-NC 3.0 | 66 | 39 | 27 |
| CC Sampling+ 1.0 | 25 | 20 | 5 |

**Correction to Amendment 2.** It gave the wrong reason for using the 36 videos with a "no derivatives" licence. Version 2.0 does not allow making
a derivative work even in private, so "nothing is shared" is no defence. The use rests on something else: these licences allow copying and the changes
"technically necessary to exercise the rights in other media and formats", and 16 kHz mono sound is such a change of format. Sampling+ allows
non-commercial copying, and the same reading is needed for its 25 clips. Without its 20 clips that carry no animal label, at most 0.64% of windows would be flagged at
0.05, so the threshold would be the same. Row 8 above gives the result without the 36 videos.

**Non-commercial terms.** This is unpaid research in a public repository, and only totals are published. **Credit.** The licences ask for credit when
a copy is distributed or shown. None is. Creators are credited together through S411 to S413 and one by one in the private record, because naming
them here would identify the videos.

**The guard was too loose.** It accepted any text that began with "CC ". It now accepts six exact licence names, and a test covers it. The same 71 videos pass.

**Uploaders are now known.** The 71 videos come from 58 people, one of whom made 12. The 35 videos with calls come from 31, one of whom made four. Drawing
over uploaders instead of videos gives D = +0.010 (−0.020 to +0.040), the same verdict. This is exploratory and uses the saved scores.

**Not shown.** The copies were not compared byte for byte with Flickr's files. The licences are those stated on 2026-12-23. A licence does not show that an
uploader owned everything in a video, and it does not cover the privacy of the people filmed. The first fetch also copied the 29
videos that were later excluded, and nothing here undoes that.

## Bounded reading: videos without a "no derivatives" licence (2026-12-23)

After reading the rights note, the maintainer asked that unsettled sources stay out of any endorsed claim. This section says what is left. Nothing was
fetched, scored or fitted for it. It is row 8 of the [secondary table](#secondary-and-controls).

| Licence of the video (2.0) | Eligible videos |
| --- | ---: |
| CC BY | 8 |
| CC BY-SA | 2 |
| CC BY-NC | 9 |
| CC BY-NC-SA | 16 |
| **Total without "no derivatives"** | **35** |

| Measure | Videos with a call | Difference | 95% interval | p |
| --- | ---: | ---: | ---: | ---: |
| Share of time with a detected call, watching minus not watching | 17 | −0.023 | −0.050 to +0.003 | 0.39 |

- **What it says:** in these 17 videos the interval lies below the line for a rise of 1.5 times (+0.044). No drop is shown either, because the
  interval includes 0.
- **What it is not:** a planned result. The subset was added after the first score of all 100 videos was known. 17 videos is just above the plan's
  stop limit of 15. All limits below apply.
- **Still open for this subset too.** (1) The licences are those stated on 2026-12-23, not when the videos were collected. (2) The archive copies were not
  compared with Flickr's files. (3) The 0.05 call threshold was set on 450 FSD50K clips, of which 66 are BY-NC and 25 Sampling+. Without the
  Sampling+ clips the threshold would be the same; without the BY-NC clips it was not worked out.

## What is left

**Strongest rival explanation: a real rise diluted by the measures.** Two things push D toward 0.

1. Looks at the person filming are not marked, because that person is not in view. They count as "outside".
2. Some flagged windows may not be the dog. On FSD50K 0.5% of windows without an animal label were flagged, but home
   videos hold other sounds, and no person has checked the flags. The stricter threshold gives a larger D, as dilution
   would, but its interval is wide and also includes 0.

Other limits:

- Annotators may have heard the calls. That would be expected to push D up, so it is unlikely to explain a flat result.
- They were paid per relation found, and nothing read reports how well two annotators agree on a spell.
- Several videos may share a dog. Drawing over uploaders ([rights note](#rights-note-2026-12-23-after-the-independent-check)) covers that only if one dog
  has one uploader.
- One annotated dog per video, chosen by uploaders and by the VidOR team. A dog out of view may have called.
- The simulated power assumed the same ratio in every video.

**Conclusion, historical, on hold with the sources of the 35 videos.** In 35 home videos with one dog and a person in view, the frozen rule narrowly excludes a rate of detected calls 1.5 times
as high during annotated watching as outside it, at the planned threshold only. Annotated watching is therefore not shown to be a usable sign, on its
own, of which calls are directed at a person. That does not show that dogs never direct calls at people.

## One next discriminating test

Take the same 35 videos. One person, hearing sound only, marks the dog's calls. Two others, seeing the picture only,
mark each look at a person, **including looks into the camera**. Freeze the same D and table. A D above the line would mean
the dilution above hid a rise. A D near 0 would leave little room for it.

## Reproduction

Python 3.13.13, `ai-edge-litert` 2.5.0, NumPy 2.4.6 ([requirements](../../experiments/yamnet_cat_labels_requirements.txt)),
macOS `afconvert`, two threads. `yamnet.tflite` SHA-256 `4d8b4a53…`. VidOR annotation archives SHA-256 `3c4024df…`
(training) and `65a06594…` (validation). FSD50K ground truth MD5 `ca27382c…`.

```sh
python -m unittest tests.test_dog_watch_calls
OUT=research/runs/2026-12-23-dog-calls-while-watching-person.json
python -m experiments.dog_watch_calls tracks training-annotation.zip validation-annotation.zip PRIVATE
python -m experiments.dog_watch_calls licences PRIVATE $OUT
python -m experiments.dog_watch_calls fetch PRIVATE
python -m experiments.dog_watch_calls threshold FSD50K.ground_truth YAMNET PRIVATE $OUT
python -m experiments.dog_watch_calls listen YAMNET PRIVATE
python -m experiments.dog_watch_calls count PRIVATE $OUT
python -m experiments.dog_watch_calls score PRIVATE $OUT
python -m experiments.dog_watch_calls uploaders PRIVATE $OUT   # needs the private admission record
```

## Track record

- Track T-110, [PR #110](https://github.com/lazarevtill/pets2human/pull/110). Plan `9a6cd22`, harness `46d0fdf` and
  `6ddddb0`, Amendment 1 and first score `833c354`, Amendment 2 and the code of this result `2b2b523`.
- Accountable: @lazarevtill. Plan: Claude Code (Opus 5.6). Data steward and analyst: a second Claude agent (Opus 5.6), one agent in
  both roles, until the rights hold was noticed; the first agent did the licence check and the second computation. Checker: a third agent.
- The 100 video files were deleted once their sound was extracted. The sound of the 29 videos without a public licence was
  deleted on 2026-12-23. The other sound and the FSD50K clips were deleted
  after the independent check.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) (S411 to S413, S65), [discovery review](../../DISCOVERY_REVIEWS.md).
