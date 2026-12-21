# Run: B01 · does a dog's call make a human sound more likely in the next two seconds of play?

- Status: **contradicted under the frozen rule** (plan frozen in `9cef35a`, scored once). Read it as
  "no response found", not "no response exists": the rule turned out to be too lenient, see
  [the correction](#correction-to-the-plan)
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

## Results

Scored once from a clean checkout of `9cef35a`. [Aggregate output](2026-12-21-b01-play-human-response.json).

**In these sessions, annotated human sounds were not more likely 0.2 to 2.1 s after a dog began to
call than at matched moments.**

| Dogs weighted equally | Cues / dogs / dates | Human sound follows | At matched moments | Corrected gain | 95% interval |
| --- | --- | --- | --- | --- | --- |
| At the call | 411 / 15 / 9 | 8.4% | 10.6% | **−3.3 points** | −6.6 to −0.2 |
| Just before the call (control) | 186 / 12 / 9 | 13.8% | 14.3% | −0.5 points | −3.7 to 3.3 |
| Call minus control | 12 dogs | | | −2.6 points | −5.9 to 1.1 |

The cue column includes all 17 dogs. The estimates include **404 of 411** call cues
from 15 dogs and **171 of 186** control cues from 12 dogs with at least five cues each.
The mean weights those dogs equally. The gain also removes the offset, which was 1.2
points at the call.

- None of the conditions for "supported" holds. The one-sided p is 0.99, and the gain stays negative
  without the dog (−3.7) or the date (−3.6) with the most cues.
- The interval ends below 5 points, which is the frozen falsifier.

| Check fixed in the plan | Cues / dogs | Corrected gain, points (95% interval) |
| --- | --- | --- |
| Window ends at 1.1 s | 411 / 15 | −2.7 (−4.6 to −1.2) |
| Window ends at 4.1 s | 411 / 15 | −5.7 (−10.4 to −1.7) |
| 60 s blocks | 461 / 15 | −4.0 (−8.0 to 0.1) |
| Pant cues only | 344 / 15 | −3.1 (−7.0 to 0.9) |
| Other calls only | 67 / 5 | −4.3 (−9.6 to 3.7) |
| First annotation layer | 474 / 17 | −1.8 (−3.6 to −0.1) |

### Correction to the plan

The plan says an upper end below 0.05 "rules out a response to 1 call in 20 or more". **That is
wrong.** The checker found it, and simulations with the frozen harness confirm it. They use 100 slides
per run, as the plan's known-truth runs did, instead of the scored run's 1,000. Below, one dog's calls
are paired with another dog's human, so no response is possible, and replies are then planted:

| Planted reply | Contradicted | Inconclusive | Supported |
| --- | --- | --- | --- |
| None | 39 of 48 | 9 | 0 |
| 1 call in 20 | **26 of 48** | 19 | 3 |
| 1 call in 10 | 5 of 48 | 26 | 17 |
| 1 call in 5 | 0 of 48 | 9 | 39 |

So the verdict counts against a frequent spoken reply, about 1 call in 5. It cannot exclude a
reply to 1 call in 20, and only weakly speaks against 1 in 10. The plan's known-truth runs reported how
often a real reply is "supported", but not how often it is wrongly "contradicted".

### Independent replay

A separate Claude agent wrote its own implementation from the plan text. It was given only the plan
and the data, and reports that it opened neither the harness nor this result. At the call every count agrees: 404 cues from dogs with at least 5, 43 followed
by a human sound, matched sum 47.489. Its gain is −3.3 points (−6.5 to −0.2) with the same verdict. In
the control, cues and answers agree and the matched sums differ slightly (26.12 and 26.15), because it
left all control cues out of the pool rather than only the current one. This is a second
implementation on the same annotations by another AI agent, not a replication on new dogs.

### Post hoc challenges

Chosen by the checker after its replay. They cannot change the verdict.

- **Human sounds are scarce while the dog is audible: the strongest rival.** 181 human sounds start
  inside a call, against 268 (95% 247 to 291) when dog tracks are slid. At cues, dog sound fills
  66% of the response window. Annotators may miss overlapping speech, a human sound may cut a call
  short, or people may wait for the dog to stop. These annotations cannot tell which. The slide
  correction removes that dependence and so cannot fix it.
- **Missed overlap would weaken the test further.** In the checker's simulations with 60% of human
  sounds during calls lost, "contradicted" still comes up in 36 of 50 runs with a reply to 1 call in 10,
  and in 5 of 50 with 1 in 5. These use 100 slides and 1,000 date resamples per run.
- **The drop below zero may come from that.** Counting only steps without dog sound, the gain is 0.9
  points (−1.7 to 3.5).
- **The drop is not robust.** An interval suited to 9 dates is −7.5 to 1.0. With 15 s blocks or 1.5 s of
  silence the interval includes 0. No single dog or date drives the sign.
- **One session's reviewed labels stop 142 s before its recording ends**, while the first annotation layer goes on. Found later, in
  [PR #16](https://github.com/lazarevtill/pets2human/pull/16). This run read that stretch as silence. Without it the gain is −3.4 points (−6.8 to −0.2) and the verdict is the same.
- **No variant finds a response.** Among 19 other settings, only calls of 0.5 s or less gave a positive gain
  (5.4 points, −0.3 to 11.5; 6 dogs). A human sound can itself shorten a call, so that split partly
  selects on the outcome.

## Conclusion

In 15 young dogs at one lab, annotated human sounds were not more likely in the two seconds after a
call began. A frequent spoken reply is unlikely here; a rare one, or one hidden under the
dog's own sound, remains possible.

This does not show that people ignore their dogs, or that calls quiet people. For the
[translator goal](../../README.md), it means these annotations give no support for wording such as "your
dog's call asks for an answer". It differs from the [playback reanalysis](2026-12-21-dog-call-reactions.md)
on the same track, where the listeners were dogs.

**Remaining confounds and limits**

- Caregivers were asked to make little noise, so few spoken replies could be expected. Movement, touch
  and gaze are not annotated.
- One annotator labeled both parties, and "Human" does not separate the caregiver from the researcher.
- Nine dates are few, one lab is one setting, and most cues are pants, which may reflect exertion.
- The before-call control uses fewer, more isolated calls, so it is not a perfect twin of the main
  estimate. It did not decide this verdict.

**One next discriminating test.** On the existing audio, have someone who cannot see the dog labels
re-annotate human speech in the cue and matched windows, then run this harness unchanged. A smaller shortfall
during calls would support missed overlap as an explanation. If it persists, test whether
people wait or the labeling rules cut calls short when a human sound starts.

## Reproduce

No packages are needed. The scoring run takes 6 seconds. From the repository root:

```sh
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
curl -fsSL "$base/04%20Annotations.zip/content" -o "$work/04"
curl -fsSL "$base/05%20Metadata.csv/content" -o "$work/05"
python3 -m unittest discover -s tests -p 'test_b01_human_response.py'
python3 -m experiments.b01_human_response "$work" > "$work/result.json"
diff research/runs/2026-12-21-b01-play-human-response.json "$work/result.json"
for seed in 1 2; do
  python3 -m experiments.b01_human_response_check.known_truth "$work" 0.05 "$seed" 24
done
```

The harness stops if either file is not the pinned release. Output was byte-identical on Python 3.11,
3.13 and 3.15, SHA-256 `c3d40181a1b7dec8445c831103d362ee3e163d5d97c9007592c1ad6b23b481df`. The
known-truth table uses seeds 1 and 2 with 24 runs each for shares 0, 0.05, 0.1 and 0.2.

To repeat the primary estimate without the stretch that has no reviewed labels:

```sh
python3 - "$work" <<'EOF'
import sys
from pathlib import Path
from experiments import b01_human_response as b01
sessions = b01.load(Path(sys.argv[1]))
for s in sessions:
    labeled = (s["human"] | s["dog_bits"]).bit_length()
    if s["n"] - labeled > 1000:  # 100 ms steps; true for one session
        s["n"] = labeled
print(b01.estimate(sessions, draws=1000)[1])  # gain -0.0336, interval -0.0679 to -0.0021
EOF
```

The other files in [the check folder](../../experiments/b01_human_response_check) are the checker's
scripts exactly as they ran. They read the two data files from a folder `data` next to their own folder, as set up
below. Only `replay.py` also needs a fixed folder, `/tmp/claude-501/checker`, where it writes its output.

The counts 36 of 50 and 5 of 50 above come from `ch_plant.py`, in two runs of 25 simulated worlds each. It also needs no packages. Continuing in the same shell:

```sh
mkdir -p "$work/checker/data"
cp -R experiments/b01_human_response_check "$work/checker/code"
cp "$work/04" "$work/05" "$work/checker/data"
cd "$work/checker/code"
# added replies, share of overlapping speech lost, worlds, seed
python3 ch_plant.py 0.1 0.6 25 1  # contradicted 0.68 = 17
python3 ch_plant.py 0.1 0.6 25 2  # contradicted 0.76 = 19; together 36 of 50
python3 ch_plant.py 0.2 0.6 25 1  # contradicted 0.12 = 3
python3 ch_plant.py 0.2 0.6 25 2  # contradicted 0.08 = 2; together 5 of 50
```

### Maintainer replay · [PR #15](https://github.com/lazarevtill/pets2human/pull/15)

Codex reran the four commands on Python 3.13 using the same two pinned tables. The comments for the
20% case originally assigned the two counts to the opposite seeds. The corrected total remains 5 of 50.
The 10% case remains 36 of 50. This checks the simulated control on existing material. It adds no new dogs.

## Handoffs and track record

- Track B01; parent: [recipient response](../../theories/current/recipient-response.md); plan commit
  `9cef35a`; [PR #7](https://github.com/lazarevtill/pets2human/pull/7). The plan text is unchanged since
  freezing; only the status line was updated.
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both roles.
  Checker: a second Claude agent, started before scoring and never shown the result.
- Steward output: terms, checksums, label and coverage audit. Analyst output: harness, tests, aggregate
  JSON, known-truth runs. Checker output: blind replay, challenges, the correction above.
- Unresolved: no human has checked the annotations against the audio, and there is no fresh-data
  replication. These dogs are spent for this question.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
  Proposed discovery impact: none.
