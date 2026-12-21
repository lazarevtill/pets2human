# Plan: did the annotators miss human voices during dog sounds?

- Status: **proposed and blocked.** The plan is ready, but it needs two listeners and the maintainer's go-ahead. No listening has started.
- Species and scope: dogs and people in S02 play sessions; the 22 sessions of the 12 reserved dogs (80 labeled minutes, 7 recording dates)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) wrote the plan
- Date: 2026-12-21. Task: [issue #23](https://github.com/lazarevtill/pets2human/issues/23)
- Plan frozen in `5c5818b`. Amended once, before any listening: time after a session's last published label is now left out, see [Material](#material).
- This is planning only. It does not allow anyone to recruit people, share recordings or start listening.

## Question

[B01](2026-12-21-b01-play-human-response.md) found that people were not marked as making a sound more often after a dog's call.
It also found that, over all 30 sessions, 181 human sounds start inside a dog call, where 268 would be expected if the two were unrelated. One explanation is that the
annotators missed voices under the dog's own sound. **Do two listeners who cannot see the labels hear human sounds there that the published labels lack?**

| Explanation of the shortfall | What the listeners would show |
| --- | --- |
| Voices were missed during dog sounds | The published labels lack many more of the listeners' sounds during dog sounds than outside them |
| People wait for the dog to stop, or a voice cuts a call in two | The published labels lack about the same share in both places |

**These dogs are not fresh.** [D01](2026-12-21-d01-pant-boundaries.md), [B01](2026-12-21-b01-play-human-response.md) and [T-11](2026-12-21-play-pant-rhythm.md) already
scored them. The plan checks the labels behind B01. It cannot confirm B01 on new dogs.

## Who does what

| Role | May see | Must not |
| --- | --- | --- |
| Two listeners, A and B | Sound pieces with random numbers | See any published label, file name, dog or date, the other listener's marks, this plan or B01's result before finishing |
| Data steward | Everything | Listen for the score, or tell a listener which pieces are altered or repeated |
| Analyst | Marks, after both listeners have finished | Change the rules below |
| Checker | Plan, marks and labels | See the analyst's result before recounting |

- **Listeners must be people.** [An open check](https://github.com/lazarevtill/pets2human/pull/21) found that two speech detectors miss most of the marked human sounds.
- A listener qualifies with no known hearing loss, no earlier contact with S02 recordings or labels, and no acquaintance with the people recorded.
- Listeners are blind to the labels, not to the dogs: they will hear the dog. They are told that some pieces are altered or repeated, but not which.

## Material

S02, [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), CC BY 4.0. Only these three files are used. The scripts must stop if a file differs.

| Release file | Use | SHA-256 |
| --- | --- | --- |
| 03 Play session recordings.zip | Sound pieces | `339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389` |
| 04 Annotations.zip | Scoring and placing test voices; steward, analyst and checker only | `01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5` |
| 05 Metadata.csv | Choosing sessions; steward, analyst and checker only | `20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e` |

**Sessions.** Shuffle the sorted recording dates with seed 20261221. The first four dates are for practice only. All sessions of the other seven are used; none may be dropped.
Each session counts only up to its last label in the reviewed layer. In one session those labels stop 142 s before the recording ends, while the first layer goes on
([PR #16](https://github.com/lazarevtill/pets2human/pull/16)). Every voice after that point would otherwise look missed.

**Pieces, in one random order for each listener:**

- **Main pieces.** This part of every session is cut into 20-second pieces, played with 2 extra seconds on each side. Only marks that start in the middle 20 seconds count.
- **96 altered copies of main pieces.** Each has one human voice added, copied from the same dog's sessions: a published human sound of 0.3 to 1.5 s, clear of dog
  sounds. For each dog, four go into dog sounds and four into quiet, where neither annotation layer marks a person within 0.5 s. Half keep their own level and half are 6 dB quieter.
  If a dog has too few suitable voices or places, use what exists and report the number.
- **24 unaltered repeats**, to see how often a listener agrees with their own earlier marks.

That is about two and a half hours of sound for each listener. Marking takes longer; measure how much longer in practice.

**What listeners mark.** The start and end of every human vocal sound: speech, laughter or anything else made with the voice. Each mark is "sure" or "unsure". They may see the
sound's spectrogram. Both use wired headphones and the same software, and keep one volume after practice. They write down no words.

**Practice.** 20 pieces from the practice sessions, without showing the published labels. If the listeners agree on less than 0.7 (defined below), clarify the
instructions once and use 20 new pieces. If that fails too, stop.

## Scoring

**During a dog sound** means inside a published dog call, with gaps of up to 2 s between calls closed. The gaps matter: the dataset ends a run of pants when another
sound interrupts it. A voice the annotators noticed therefore sits *between* two calls and a missed one *inside* a call, which would fake the effect we are looking for.

**Main number.** Take the human sounds that both listeners marked "sure", where their marks overlap for at least 0.1 s. A sound is *missing* if no published human sound comes within 0.2 s of it.
The main number is the share missing during dog sounds minus the share missing outside them, over all dogs together. The 95% interval leaves out one recording date at a time (Student's t, 6 degrees of freedom).

**Checks on the listeners, before the main number is computed:**

1. **Agreement.** In 100 ms steps, twice the time both marked divided by the sum of what each marked must be at least 0.7, both during dog sounds and outside them.
   Overlap is used, not exact edges, because this dataset's two layers agree on both edges within 100 ms for only 221 of 857 pants ([PR #16](https://github.com/lazarevtill/pets2human/pull/16)).
2. **Added voices.** One counts as heard if both listeners mark it in the altered copy and neither marks that moment in the original.
   The share heard in dog sounds must be at least 0.85 of the share heard in quiet. A bigger loss could hide half of the shortfall from the listeners too.

**Verdict.** Missing 87 of 268 sounds, 32%, would explain the whole shortfall. Half of that is 16 points.

| Verdict on "missed voices explain at least half of the shortfall" | Rule |
| --- | --- |
| Contradicted | Both checks pass and the whole interval is below 16 points |
| Supported | Agreement passes, the interval is above 0, the main number is at least 16 points, and it stays above 0 when only pants count as dog sounds |
| Inconclusive | Anything else, including a failed agreement check |

The pants rule is there because a listener can mistake a growl or moan for a voice. Pants are less voice-like.

**Disagreements stay disagreements.** Nobody discusses or changes marks, and there is no third judge. The main number uses only sounds both marked. Also report, without
changing the verdict: sounds that either marked, "unsure" marks counted as sure, each listener alone, each added-voice level, each listener's self-agreement, results with gaps not closed, and published
human sounds that neither listener heard.

**Order.** Both listeners finish. The steward commits the SHA-256 of both mark files. Then the analyst scores once. A listener who stops early is replaced by a new one who does all pieces; nothing is scored before that.

## What it would mean for B01

Only if agreement passes, B01's calculation is repeated unchanged on these 22 sessions, once with the published human sounds and once with those both listeners marked.
Both results are reported side by side as a reanalysis of dogs already used. **Neither can turn B01 into "supported".**

- *Supported here:* B01's "no response found" rests on labels that miss voices, and needs new recordings with separate microphones.
- *Contradicted here:* missed voices are not the main reason. People waiting, or voices cutting calls, remain possible.
- *Inconclusive here:* B01 keeps its open question.

## Can it reach a verdict?

[A simulation](../../experiments/b01_listening_power.py) with made-up sounds gives these chances. Each range covers sounds spread evenly over dates or 40% on one date, and small or large differences between dates.

| True extra share missing during dog sounds | Supported | Contradicted | Inconclusive |
| --- | --- | --- | --- |
| 0 points (nothing extra missed) | 0% to 1% | 54% to 95% | 5% to 45% |
| 16 points (half of the shortfall) | 20% to 46% | 2% to 6% | 51% to 75% |
| 32 points (all of it) | 73% to 100% | 0% | 0% to 27% |

**It can tell all from nothing, but usually not half from either.** Assumed: 328 published human sounds in these sessions ([D01](2026-12-21-d01-pant-boundaries.md)), half of them during dog
sounds; both listeners confirm 80%; the published labels miss 5% outside dog sounds. On the practice dogs, 126 of 253 human sounds start during a dog sound as defined here
(counted once, code not published). The simulation leaves out the listener checks and the pants rule, so real chances are lower. [All settings and results](2026-12-21-b01-listening-plan.json).

## Privacy and access

- The voices belong to real people. The [paper](https://doi.org/10.1038/s41597-026-09095-x) says: "Participants provided explicit informed consent for the public sharing and reuse of
  identifiable audio and video recordings and associated annotations." One or two researchers were also in the room; both are among the dataset's authors.
- CC BY 4.0 allows sharing copies and altered copies with credit and a note of the changes. The pieces carry both.
- The steward gives pieces to the listeners directly: not through GitHub and not by public link. Listeners do not try to identify anyone, pass nothing on, and confirm in writing that they deleted the pieces after scoring.
- Published: totals, the two hashes and the scripts. Not published: sound, mark files, times, file names, dog codes, dates, or a listener's name without their agreement.

## Before anyone listens

1. The maintainer approves this plan and the sharing of pieces with two named people.
2. The listeners agree in writing to the task and to how their marks are used. If they work through an institution, it confirms whether ethics approval is needed.
3. The scripts that make and score the pieces are written, tested on made-up marks, and committed. **They do not exist yet.**

## Already seen

The plan's author has read the published labels of the practice dogs, and B01, D01 and T-11's results on the reserved dogs. For the amendment, B01's
calculation was repeated once without the unlabeled stretch, which read the reserved labels but gave the same verdict. No recording was opened, and no listener marks exist.

## Reproduce

No packages and no data are needed. From the repository root:

```sh
python3 -m experiments.b01_listening_power | diff research/runs/2026-12-21-b01-listening-plan.json -
python3 -m unittest discover -s tests -p 'test_b01_listening_power.py'
```

## Limits

- Voices too faint for both listeners stay invisible. Added voices show how often that happens only for voices the annotators could hear.
- Both listeners could mistake the same dog sound for a voice. The pants rule reduces this but does not remove it.
- Closing 2-second gaps does not remove the labeling effect for longer voices.
- One laboratory, 12 dogs. The 0.7, 0.85 and 16-point limits are choices, fixed here before any mark exists.

## Next step

The maintainer decides on the plan and looks for two listeners. Then the scripts are written and tested before practice starts.

## Handoffs and track record

- Track: B01, [PR #25](https://github.com/lazarevtill/pets2human/pull/25). Parent: [B01 play sessions](2026-12-21-b01-play-human-response.md), [PR #7](https://github.com/lazarevtill/pets2human/pull/7)
- Track owner, plan and simulation: Claude Code (Opus 5.5). Data steward, listeners, analyst and checker: not assigned.
- Shared records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none.
