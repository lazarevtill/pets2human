# Run: B01 · does a dog's call make a human sound more likely in the next two seconds of play?

- Status: **proposed** (plan frozen before scoring)
- Species and scope: dogs; one lab; dog–human play; the recipient is a human
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst; a separately started agent checks the result
- Date: 2026-12-21. Runtime: Python 3.11+, standard library only
- Command: `python3 -m experiments.b01_human_response DIR`

## Plan, frozen before the true alignment was scored

**Question.** During play, when a dog starts to call after both parties have been silent for at
least a second, is a human vocalization more likely in the next two seconds than at matched
moments when the dog does not call?

**Place in the project.** This is the "recipient response beyond prior behavior" stage in the
[README](../../README.md). It tests whether a call carries usable information about what the
listener does next. A response would not show what the call means, and this is not translation.

**Competing explanations and predictions**

| Explanation | Gain at the call | Same gain measured just before the call |
| --- | --- | --- |
| The human responds to the call | above 0 | clearly lower |
| Lively moments make both parties louder | above 0 | about the same |
| Human sounds prompt the dog, or cut its call in two | any | the same or higher |
| No link | about 0 | about 0 |

**Source.** [S02](../../SOURCES.md), Cuaya and coauthors, [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
CC BY 4.0 on the record and in the readme, with caregiver consent for sharing and reuse. Two
files are read, both outside Git; no audio or video is fetched.

| Release file | MD5 |
| --- | --- |
| 04 Annotations.zip | `d6905fd9a6db21afa96b91a3d58a311d` |
| 05 Metadata.csv | `21081dc58e2d158512462b768ec0b2e7` |

**Labels.** Second, expert-reviewed layer. Dog calls: Pant, Growl, Grunt, Bark/yelp, Moan, Whine,
Cough/woof, Other. Sneeze and Shake are ignored. Recipient behavior: the start of a "Human"
interval. The [paper](https://doi.org/10.1038/s41597-026-09095-x) says caregivers' vocalizations
"were annotated when present", so coverage is documented for the whole session.

**Why call starts, not call ends.** The paper's annotation rule ends a bout when any noise
intervenes. A human sound therefore cuts a pant bout in two, and call *ends* precede human
sounds by construction. Requiring a second of silence from both parties before a call *start*
avoids this, and also drops calls that merely resume after a human sound.

**Eligibility.** All 30 sessions, 17 dogs, 11 recording dates. Time is cut into 100 ms steps; a
step is occupied if any part of an interval touches it. Step k is eligible when

- the human is silent in steps k−10 to k+2. A human start in the first 0.2 s after the cue step
  is too early to be a response, so such moments are excluded with or without a call;
- the dog is silent in steps k−10 to k−1;
- k is at least 10 and at least 40 steps from the end of the session.

An eligible step is a **cue** if the dog is audible in it, otherwise a **matched candidate**.

**Outcome.** A human sound starts in steps k+3 to k+20, about 0.2 to 2.1 s after the call starts.

**Comparison.** The baseline is the recipient's own prior behavior and the shared situation: the
outcome rate over candidates in the same session, the same fixed 30 s block, and the same class
of time since the last human sound (steps 11–20, 21–40, 41–80, 81–160, more, or none yet). A cue
needs at least 10 candidates. Raw gain = outcome at the cue minus that rate, averaged per dog
over dogs with at least 5 cues.

**Offset.** A call hides the moments just after it from its own comparison pool, so the raw gain
is above 0 without any response (about +0.014 here when the alignment is destroyed). For each
dog, subtract the mean gain over 1,000 random slides of its track around its own session.

**Primary metric.** Mean corrected gain, dogs weighted equally. 95% percentile interval from
10,000 resamples of whole recording dates. One-sided p: share of slides whose mean raw gain
reaches the observed one. Seed 20261221.

**Main control.** The same estimate 2.1 s before each call, whose whole window ends before the
call starts. Per dog, subtract it from the gain at the call.

**Decision rule**

- *Supported within scope:* the interval for the gain **and** the interval for the gain minus the
  before-call control both lie above 0, p < 0.025, and the gain stays above 0 without the dog and
  without the date that have the most cues.
- *Contradicted (falsifier):* otherwise, if the interval's upper end is below 0.05. That rules out
  a response to 1 call in 20 or more.
- *Inconclusive:* anything else. If only the before-call comparison fails, shared activity remains
  the live explanation.

**Reported whatever they show; they cannot change the verdict:** windows ending at 1.1 s and 4.1 s,
60 s blocks, pant cues, other cues, and the first annotation layer (other annotators, before
expert correction).

**Split.** Nothing is fitted or tuned on outcomes, so there is no training set; every dog is scored
once. Dogs and dates stay whole in the resampling. Households are not recorded in the metadata.

**Budget and stop.** One scoring run, a few CPU minutes. Stop after the checks above and one
independent replay.

**Already inspected before freezing**

- Label counts per session and tier, session lengths, and the readme and paper.
- [D01, PR #3](https://github.com/lazarevtill/pets2human/pull/3), which uses the same release for a
  different question. It reports that 105 of 857 pants lie within 100 ms of a human sound. That
  says nothing about which came first.
- Support, without outcomes: 710 calls start after a second of dog silence; 411 are usable cues;
  15 dogs on 9 dates have at least 5. For the before-call control: 186 cues, 12 dogs.
- Outcomes only with the alignment destroyed, by sliding or by pairing one dog's calls with
  another dog's human. These led to three changes: a sliding 15 s window became fixed blocks, the
  before-call contrast became a requirement, and the offset is now removed.
- Known-truth runs of the full procedure on swapped pairs: "supported" in 0 of 42 with no planted
  reply, 4 of 10 with a reply planted after 1 in 10 calls, 10 of 10 with 1 in 5. (32 of the 42
  used an earlier way of averaging the same offset.) Weak responses can therefore be missed.

**Known limits before scoring.** The same person annotated both parties, so the two tracks are not
independently labeled. "Human" does not say who spoke; a researcher was in the room. Caregivers
were asked to be quiet at first and to encourage dogs that did not play. Silent responses such as
movement or touch are invisible here. The authors note that pants may reflect exertion.
