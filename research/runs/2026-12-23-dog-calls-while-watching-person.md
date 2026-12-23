# Run: do dogs call more while they are looking at a person?

- Status: proposed, plan frozen before any sound was fetched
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
