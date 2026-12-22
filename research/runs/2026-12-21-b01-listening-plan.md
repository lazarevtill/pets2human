# Plan: did the annotators miss human voices during dog sounds?

- Status: **approved, waiting for listeners.** The maintainer approved the plan on 2026-12-22, at `f4a48fa`. The amendments made since then, [below](#changes-since-the-plan-was-frozen),
  tighten scoring and fix clipping. It still needs two named listeners and the maintainer's approval to share pieces with them. No listening has started.
- Species and scope: dogs and people in S02 play sessions; the 22 sessions of the 12 reserved dogs (80 labeled minutes, 7 recording dates)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) wrote the plan
- Date: 2026-12-21. Task: [issue #23](https://github.com/lazarevtill/pets2human/issues/23)
- Plan frozen in `5c5818b`. Amended before any listening, see [Changes](#changes-since-the-plan-was-frozen).
- Approving the plan does not allow anyone to share recordings or start listening. Recruiting the listeners is up to the maintainer.

## Question

[B01](2026-12-21-b01-play-human-response.md) found that people were not marked as making a sound more often after a dog's call.
Its check also found fewer human sounds during dog calls than expected if the two were unrelated. In the sessions used here, 129 published voices start during a dog sound, as
defined [below](#scoring), where about 185 would be expected. **That is half the rate seen outside dog sounds.** One explanation is that the annotators missed voices under the
dog's own sound. **Do two listeners who cannot see the labels hear voices there that the published labels lack?**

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
Each session counts only up to the end of its last label in the reviewed layer. Any label counts here, including shakes and sneezes, because it shows that the reviewer got that far. In one session those labels stop 142 s before the recording ends, while the first layer goes on
([PR #16](https://github.com/lazarevtill/pets2human/pull/16)). Every voice after that point would otherwise look missed.

**Pieces, in one random order for each listener:**

- **Main pieces.** This part of every session is cut into 20-second pieces, played with 2 extra seconds on each side. Only marks that start in the middle 20 seconds count.
- **96 altered copies of main pieces.** Each has one human voice added. The 48 voices are published human sounds of 0.3 to 1.5 s, clear of dog sounds, taken from the dogs in turn.
  Each voice is added twice within its own recording, once in a dog sound and once in quiet, where neither annotation layer marks a person within 0.5 s. Every second voice is made 6 dB quieter.
- **24 unaltered repeats**, to see how often a listener agrees with their own earlier marks.

With 250 main pieces, that is about 2.4 hours of sound for each listener. Each session keeps its channels and is scaled by one factor, so that its loudest sample is at 0.45 of full scale.
An added voice from the same session can then never clip, so clipping cannot give away an altered piece. A session with one very loud moment is played quieter (see [Limits](#limits)).
The listeners get numbered files with identical dates, so nothing shows which pieces belong together. Marking takes longer; measure how much longer in practice.

**What listeners mark.** They get [these instructions](2026-12-21-b01-listening-instructions.md), which do not mention the question. The start and end of every human vocal sound: speech, laughter or anything else made with the voice. Each mark is "sure" or "unsure". A piece without a voice is
noted as empty, so that a skipped piece shows. They may see the
sound's spectrogram. Both use wired headphones and the same software, and keep one volume after practice. They write down no words.

**Practice.** 20 pieces from the practice sessions, without showing the published labels. If the listeners agree on less than 0.7 (defined below), clarify the
instructions once and use 20 other pieces. If that fails too, stop.

## Scoring

**During a dog sound** means inside a published dog call, with gaps of up to 2 s between calls closed. The gaps matter: the dataset ends a run of pants when another
sound interrupts it. A voice the annotators noticed therefore sits *between* two calls and a missed one *inside* a call, which would fake the effect we are looking for.

All comparisons use steps of 100 ms.

**Main number.** A voice is a stretch of at least 0.1 s that both listeners marked "sure". The published labels *contain* one if a published human sound comes within 0.2 s of it.
Let X be the share contained during dog sounds and Y the share contained outside them, over all dogs together. **The main number is 1 − X/Y:** 0 points means dog sounds make no difference, and 50 points
would explain the whole shortfall. The 95% interval leaves out one recording date at a time (Student's t, 6 degrees of freedom).

**Checks on the listeners, before the main number is computed:**

1. **Agreement.** Using "sure" marks, twice the time both marked divided by the sum of what each marked must be at least 0.7, both during dog sounds and outside them.
   Overlap is used, not exact edges, because this dataset's two layers agree on both edges within 100 ms for only 221 of 857 pants ([PR #16](https://github.com/lazarevtill/pets2human/pull/16)).
2. **Added voices.** A placement counts as heard when both listeners mark it "sure". Each donor
   voice appears once in dog sound and once in quiet, at the same level. If either listener marks
   the corresponding time in either original, even "unsure", exclude **both** copies. Report how many
   placements triggered exclusion in each condition, how many pairs were lost, and how many remain.
   The two trigger counts can include the same donor. Calculate H on the remaining complete pairs as the
   fraction heard in dog sound divided by the fraction heard in quiet, capped at 1. Without any quiet
   detections H is undefined. Distinguish this from a measured zero in dog sound.
3. **Minimum calibration sample.** Require at least 24 complete pairs out of the planned 48 and a defined
   H for a directional verdict. This is a proposed minimum of half the planned pairs, chosen before any
   listening. It is a safeguard against sparse calibration, with no claim of statistical power. Show the
   descriptive counts and ratio by level even if the combined sample fails this check.

**Verdict.** The limit is 33 points, which would explain half of the shortfall: voices would then truly be 25% rarer during dog sounds, not 50%.

| Verdict on "missed voices explain at least half of the shortfall" | Rule |
| --- | --- |
| Contradicted | Agreement and calibration pass, and 1 − H × (1 − upper end of the interval) is below 33 points |
| Supported | Agreement and calibration pass, the interval is above 0, the main number is at least 33 points, and it stays above 0 when only pants count as dog sounds |
| Inconclusive | Anything else, including failed agreement, fewer than 24 complete pairs or undefined H |

"Contradicted" assumes the worst: that the annotators also missed every voice the listeners lose. For example, if H is 0.9, the interval must end below 26 points.
The pants rule is there because a listener can mistake a growl or moan for a voice. Pants are less voice-like.
Voices during other dog sounds are left out of that number.

**Disagreements stay disagreements.** Nobody discusses or changes marks, and there is no third judge. The main number uses only sounds both marked. Also report, without
changing the verdict: sounds that either marked, "unsure" marks counted as sure, each listener alone, each added-voice level, each listener's self-agreement, results with gaps not closed, and published
human sounds that neither listener heard.

**Order.** Both listeners finish. The steward commits the SHA-256 of both mark files. Then the analyst scores once. A listener who stops early is replaced by a new one who does all pieces; nothing is scored before that.

## What it would mean for B01

Only if agreement passes, B01's calculation is repeated unchanged on these 22 sessions, once with the published human sounds and once with those both listeners marked.
Both results are reported side by side as a reanalysis of dogs already used. **Neither can turn B01 into "supported".**

- *Supported here:* the published labels lack a larger share of listener marks during dog sounds in the pooled sample. Session mix could explain the difference. Check it before attributing the gap to masking.
- *Contradicted here:* missed voices are not the main reason, though some may be missed. People waiting for the dog remains possible.
- *Inconclusive here:* B01 keeps its open question.

## Can it reach a verdict?

[The script](../../experiments/b01_listening_power.py) counts the shortfall in the published labels and derives both limits from it. It then makes up results. Each range covers voices spread evenly
over dates or 40% on one date, and small or large differences between dates.

| Missed voices truly explain | Main number | Supported | Contradicted | Inconclusive |
| --- | --- | --- | --- | --- |
| None of the shortfall | 0 points | 0% | 77% to 100% | 0% to 23% |
| Less than half | 17 points | 0% to 1% | 24% to 41% | 59% to 75% |
| Half | 33 points | 36% to 48% | 0% to 1% | 52% to 64% |
| All | 50 points | 92% to 100% | 0% | 0% to 8% |

**It can tell all from nothing, but often not the cases in between.** Assumed: both listeners confirm 80% of the published voices, H is 0.9, and the published labels lack 5% of voices outside dog
sounds. The simulation leaves out the agreement check, calibration sample rule and pants rule, so real chances are lower. [All counts and results](2026-12-21-b01-listening-plan.json).

## Privacy and access

- The voices belong to real people. The [paper](https://doi.org/10.1038/s41597-026-09095-x) says: "Participants provided explicit informed consent for the public sharing and reuse of
  identifiable audio and video recordings and associated annotations." One or two researchers were also in the room; both are among the dataset's authors.
- CC BY 4.0 allows sharing copies and altered copies with credit and a note of the changes. The pieces carry both.
- The steward gives pieces to the listeners directly: not through GitHub and not by public link. Listeners do not try to identify anyone, pass nothing on, and confirm in writing that they deleted the pieces after scoring.
- Published: totals, the two hashes and the scripts. Not published: sound, mark files, times, file names, dog codes, dates, or a listener's name without their agreement.

## Before anyone listens

1. The maintainer approves this plan. **Done on 2026-12-22.** Still needed: approval to share pieces with two named people.
2. The listeners agree in writing to the task and to how their marks are used. If they work through an institution, it confirms whether ethics approval is needed.
3. The script can read the real recordings. **Done:** a [technical run](#technical-run) made every piece and deleted it unheard.

## Changes since the plan was frozen

Changes 1–3 were made on 2026-12-21. All changes precede any listening.

1. **Unlabeled time is left out** (`6364626`), because one session's reviewed labels stop early.
2. **The limit was wrong and is now 33 points, not 16.** The first version took it from B01's count of voices starting *inside* a call, but scored voices *during* dog sounds with gaps closed. The script
   now derives the limit from the same definition and sessions that will be scored. The main number became a ratio, and a fixed 0.85 limit for added voices became the worst-case rule. An automated reviewer found the mismatch.

3. **Writing the scripts exposed gaps in the plan.**
   - Three of the 12 dogs have fewer than the four clean voices the plan asked for. The voices now come from the dogs in turn, and the same voice is tried in both places.
   - An added voice counted as not heard if a listener had marked the same moment in the original. That would have punished finding a real missed voice. Such copies are now left out.
   - The plan did not say that agreement uses "sure" marks, that voices during other dog sounds are left out of the pants number, or how loud the pieces are.
   - An automated reviewer found that file dates could have shown which pieces belong together, and that the script dropped the quieter channel of stereo recordings. Both are fixed.

After review, the simulation script was also corrected to end a session at its last label of any kind, as the plan already said. It had used the last voice or dog call. No count or result changed.

### Proposed calibration amendment · 2026-12-22

[Review](https://github.com/lazarevtill/pets2human/pull/25#issuecomment-7926168150) identified two problems.
The insertion time can repeat. Give each piece a unique private ID shared across the two listeners'
different numbering schemes. Require exactly one matching key row per listener. Give each donor
pair its own private ID linking exactly one dog placement and one quiet placement. Keep both IDs
in the steward's key only. Excluding placements separately can change the mix of donors and distort H.
Use complete pairs and the minimum above.

Codex checked the scorer on invented data. With 24 pairs sharing insertion times and one missed dog
placement, it counted 23 dog hits and 24 quiet hits. Excluding one dog placement in the three-donor
example left two pairs and H = 1. With 23 pairs or no quiet detections the verdict was inconclusive.
The scorer also rejected missing and duplicate key rows and marks beyond the rendered duration.
The label-only replay reproduced the simulation and the planned 250 main, 96 altered and 24 repeated
pieces. A separate review found that a key and marks missing the same session could still produce a
verdict. The scorer now regenerates the assignment from labels, including the listener permutations,
all donor pairs before exclusions, and the repeats. Synthetic attempts to omit the same session,
donor pair or repeats for both listeners all stopped before scoring. No new listener or animal evidence.

### Clipping fix · 2026-12-22

The [technical run](#technical-run) found that scaling each session by its 99.99th percentile clipped loud moments in 424 of 740 pieces, cutting the loudest by up to 23 dB.
An added voice could also clip only in its altered copy, which would mark that copy. Each session is now scaled by its loudest sample, to 0.45 of full scale. The rerun found no clipped piece.
A deliberately broken copy of the old scaling fails the tests.

## Already seen

The plan's author has read the published labels of the practice dogs, and the results of B01, D01 and T-11 on the reserved dogs. For the changes, scripts read the reserved dogs'
published labels again: to repeat B01's calculation without the unlabeled stretch, to count the shortfall, and to count places for added voices. The technical run opened the
recordings to cut every piece and measure its format; nobody listened, and the pieces were deleted. No listener marks exist.

## Technical run

On 2026-12-22, [a script](../../experiments/b01_listening_dry_run.py) made the pieces for both practice rounds and the main round from the pinned files, read them back, scored mark
files that hold only an empty row for every piece, and deleted everything. Nobody listened. [Totals](2026-12-21-b01-listening-dry-run.json):

- Main round: 370 pieces for each listener (250 main, 96 altered, 24 repeats), every private ID once for each listener, all at 48 kHz and in mono, 4.5 to 24 s long, 1.6 GB for both.
  Practice rounds: 20 pieces each, partly stereo.
- No file time survives. After the clipping fix, no piece clips; the median piece peaks at 0.15 of full scale, so listeners set their volume in practice.
- Scoring the empty marks passes the check against the planned assignment and gives "inconclusive" with H undefined, as it should.

## Reproduce

No packages are needed. From the repository root:

```sh
work=$(mktemp -d)
base=https://zenodo.org/api/records/23806945/files
curl -fsSL "$base/04%20Annotations.zip/content" -o "$work/04"
curl -fsSL "$base/05%20Metadata.csv/content" -o "$work/05"
python3 -m experiments.b01_listening_power "$work" | diff research/runs/2026-12-21-b01-listening-plan.json -
python3 -m unittest discover -s tests -p 'test_b01_listening_power.py'
```

## Scripts

[One script](../../experiments/b01_listening.py) makes the pieces and scores the marks. [Its tests](../../tests/test_b01_listening.py) invent 30 recordings and two listeners whose correct answers are known.
They check that missed voices are found, that people who wait for the dog are not mistaken for missed voices, and that each verdict rule works.

```sh
pip install -r experiments/b01_listening_requirements.txt
python3 -m unittest discover -s tests -p 'test_b01_listening.py'
python3 -m experiments.b01_listening places "$work"   # counts from the labels only: 250 main, 96 altered, 24 repeats
curl -fsSL "$base/03%20Play%20session%20recordings.zip/content" -o "$work/03"   # 377 MB
python3 -m experiments.b01_listening_dry_run "$work" "$(mktemp -d)" | diff research/runs/2026-12-21-b01-listening-dry-run.json -
```

The other two commands, `pieces` and `score`, are for the steward and the analyst, and only after the conditions [above](#before-anyone-listens). `pieces` refuses to write inside this repository.
It gives the listeners numbered files in different orders and keeps the key apart. The private key records each
piece's IDs, frame count and sample rate. The whole key must match the planned labels and order. A mark must start at or after zero
and end within the piece. The scorer rejects invalid times and missing pieces before calculating any result.
Use the four columns `piece,start,end,sure` in order. A no-voice row such as `2,,,` must stand alone for that piece.
An independent synthetic check on 2026-12-22 found that short or overlong rows could silently count as silence.
The reader now rejects them.
It reports totals and the hashes of both mark files.

## Limits

- Voices too faint for both listeners stay invisible. Added voices show how often that happens only for voices the annotators could hear.
- Both listeners could mistake the same dog sound for a voice. The pants rule reduces this but does not remove it.
- Sessions are not equally loud. Their loudest 0.01% of samples ends between 0.03 and 0.45 of full scale, depending on each session's single loudest moment. Listeners hear less in
  quiet sessions. The primary estimate pools voices across sessions, so the two conditions can weight sessions differently.
- Closing 2-second gaps does not remove the labeling effect for longer voices.
- One laboratory, 12 dogs. The 0.7 agreement limit and "half of the shortfall" are choices, fixed here before any mark exists.
- The 50 and 33 points come from one count of 326 voices and are used as if exact. H is also used without its uncertainty; the 48 planned pairs give it an error of several points, and exclusions reduce the effective sample.

### Session mix counterexample · 2026-12-22

An independent Codex check used two invented sessions per date on seven dates. In session A, the labels
contain 10 of 40 listener marks during dog sounds and 1 of 4 outside. In session B, they contain 4 of 4
during and 40 of 40 outside. Within each session, the two shares are equal. Pooled by date, they are
14/44 and 41/44. The main number is 1 − 14/41, or 65.9 points. Leaving out any date gives the same result.
With H = 1 the numerical rule passes the support threshold. This [test](../../tests/test_b01_listening_power.py)
uses invented counts only and does not test listener agreement or the pants rule.

**Session diagnostic.** The scorer keeps the frozen primary and compares the two containment shares within
each session with marks in both conditions. It reports the mean difference (outside minus during)
with equal session weights and the number of sessions omitted. This absolute difference is distinct
from the pooled relative shortfall. It cannot change the verdict. The example above gives zero
within sessions. A synthetic replay also checks that sessions missing either condition are omitted.

## Next step

The maintainer finds two listeners and approves sharing pieces with them by name. They agree in writing, and the practice round starts.

## Handoffs and track record

- Track: B01, [PR #25](https://github.com/lazarevtill/pets2human/pull/25). Parent: [B01 play sessions](2026-12-21-b01-play-human-response.md), [PR #7](https://github.com/lazarevtill/pets2human/pull/7)
- Track owner, plan, simulation, technical run, clipping fix and listener instructions: Claude Code (Opus 5.5). Calibration amendment, independent synthetic review and CSV checks by Codex. Plan approval: @lazarevtill as maintainer.
  Data steward, listeners, analyst and checker: not assigned.
- Shared records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none.
