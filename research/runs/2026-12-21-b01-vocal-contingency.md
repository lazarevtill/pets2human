# Run: B01 · does a silent dog start a sound sooner or later after a human voice stops?

- Status: **blocked by support**. No primary test was performed on the reserved dogs.
  With 134 usable moments, simulations missed a doubling more often than they detected it.
- Species and scope: dogs; one lab; dog–human play; the recipient is the dog
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as data steward and analyst
- Date: 2026-12-21. Runtime: Python 3.13, [pinned package](../../experiments/b01_vocal_contingency_requirements.txt)
- Command: `python -m experiments.b01_vocal_contingency DATA_DIR --part reserved --support`

## Plan

**Question.** During play, when a human vocalization ends and the dog has been silent since before
it began, does the dog start a sound in the next 0.2 to 2 seconds more or less often than at
nearby moments of the same session?

**Relation to other work here.** [PR #7](https://github.com/lazarevtill/pets2human/pull/7) tests the
opposite direction, dog sound to human voice, on the same release. The two are complementary: here
the dog is the recipient. No dog-to-human result is reported in this run.

**What is known**

- Human turns follow each other after about 0.2 s. Caregiver and infant responses concentrate in
  the first [1 to 2 seconds](https://annewarlaumont.org/s/PretzerEtAl_2019.pdf). Voices of both
  come in [bursts](https://arxiv.org/abs/2505.01545), so ordinary counts can overstate contingency.
- Meerkats call [less for 0.2 s after another's call and more later](https://doi.org/10.1016/j.cub.2018.09.065).
- A [master's thesis](https://liu.diva-portal.org/smash/get/diva2:1462012/FULLTEXT01.pdf) on dogs at
  home reports mean dog–human gaps of 0.65 to 1.16 s and calls this turn-taking. We found no
  chance baseline and no separate directions in it.
- Owners' voices during play have been related to play behavior
  ([Rooney 2001](https://doi.org/10.1006/anbe.2000.1661), [Mitchell 2021](https://doi.org/10.1007/s10071-021-01469-5)),
  not to when the dog next vocalizes.

**What would be new.** We found no test of dog vocal timing after a human voice against a baseline
that keeps both parties' own bursts.

**What the search changed.** The 2 s window comes from the caregiver and thesis results. The
baseline is local rather than session-wide because of the burst problem, following
[jitter](https://pubmed.ncbi.nlm.nih.gov/22031767) and
[case-crossover](https://pubmed.ncbi.nlm.nih.gov/16222160) designs. The test is two-sided because
meerkats show both signs.

**Competing explanations and predictions**

| Explanation | Dog's onset rate after the voice, against nearby moments | Control |
| --- | --- | --- |
| The dog's vocal timing depends on the voice | higher or lower | primary test |
| Lively spells make both louder, or people talk when the dog is idle | same; a session-wide baseline would differ | baseline within 4 to 10 s |
| The voice cuts a pant bout, which then resumes | falsely higher | dog silent from 1 s before the voice |
| The voice hides dog sounds, so they are labeled late or not at all | falsely higher | first 0.2 s dropped; only voice-free time counted |
| People speak just as the dog falls quiet, when it is likely to start again | higher | same silence rule at every shifted moment; simulated |
| One play event sets off both | can be higher, here and in PR #7's direction | **not separable by timing alone** |

**Source.** [S02](../../SOURCES.md), Cuaya and coauthors, [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
CC BY 4.0, with caregiver consent for sharing and reuse; [data paper](https://doi.org/10.1038/s41597-026-09095-x).
Files used: annotation archive, MD5 `d6905fd9a6db21afa96b91a3d58a311d`, and the metadata table.
Session audio, MD5 `655f4ea80ebdc1c2cd5ac0c7eee4b5d3`, was used only for the audit of explored dogs.

**Labels.** Second, expert-reviewed layer. Human: label "Human". Dog: every label in the calls tier
except Sneeze and Shake. Sounds of one party less than 0.5 s apart are merged into one bout, so
single pants are never separate responses.

**Split and grouping.** Shared with [D01](https://github.com/lazarevtill/pets2human/pull/3): sort the
11 recording dates, shuffle with `random.Random(20261221)`; the first four are explored (5 dogs, 8
sessions), the last seven reserved (12 dogs, 22 sessions). The dog is the unit of inference.

**Statistic**

1. *Cue.* A human bout from s to e is usable if the dog is silent from s − 1.0 to e + 0.2, s ≥ 1.0,
   and e + 2.0 is within the session. This excludes running, cut and already-started sounds.
2. *Response.* The dog's next onset b counts if b ≤ e + 2.0 and b is not under any voice or within
   0.2 s after one. Exposure is the time from e + 0.2 to the earlier of b and e + 2.0, minus time
   under any voice and the 0.2 s after it.
3. *Baseline.* Move the whole human track by every shift from ±4 to ±10 s in 0.25 s steps and apply
   the same two rules to each moved bout. "Any voice" still means the real voice track. Shifted
   moments are not excluded for lying near real ones, so the baseline has no self-exclusion bias.
4. *Per dog,* summed over sessions: y onsets in t seconds at the cues, Y onsets in T seconds at the
   shifts. O = yT/(T + t) and E = Yt/(T + t), the Mantel–Haenszel terms. Dogs with T = 0 or
   O = E = 0 drop out.
5. *Effect size.* Rate ratio R = ΣO/ΣE over dogs.
6. *Single primary test.* Two-sided exact sign-flip test of Σ(O − E) over dogs. The 95% interval is
   every ratio r for which the same test on O − rE gives p > 0.05; it is reported as open when no
   bound exists.

**Decision rule.** This is one of the program's five primary tests.

- *Supported within scope:* p < 0.05 after Holm correction across five primary tests at 0.05.
  R above 1 means sooner, below 1 later.
- *Contradicted (falsifier):* not supported, and the whole interval lies inside 0.8 to 1.25.
- *Inconclusive:* anything else. With this support, that is the expected verdict.

**Secondary checks**, reported whatever they show; they cannot change the verdict:

1. The dog with the most cues removed.
2. 0.5 s instead of 1 s of prior dog silence.
3. Time under a voice counted, which shows how much masking matters.
4. First annotation layer, from other annotators before expert correction.

A comparison of dog sound types was considered and dropped: the expected number of responses,
judged from label counts, is too small to split.

## Power and false positives

[Simulation](../../experiments/b01_vocal_contingency_simulation.py), 1200 synthetic studies per
row, with the 12 reserved dogs' published session lengths and label counts. Sound lengths, pauses
and each party's own rhythm are set from the explored dogs. "Strict" is p < 0.01, the first Holm step.

| Built into the simulation, 12 dogs | Called an effect | Strict | Median R |
| --- | --- | --- | --- |
| No link | 5% | 1% | 0.97 |
| Shared liveliness, 10 s swings | 5% | 1% | 1.07 |
| Shared liveliness, strong 20 s swings | 4% | 0% | 1.13 |
| People talk when the dog is idle | 7% | 2% | 0.89 |
| People answer the dog, 3 times the rate | 5% | 1% | 0.96 |
| People speak as the dog falls quiet | 6% | 2% | 0.94 |
| Voices hide or cut 60% of dog bouts | 5% | 1% | 0.97 |
| Shared liveliness, answers, masking and cuts together | 4% | 1% | 1.03 |
| Shared liveliness, 5 s swings | 5% | 1% | 1.12 |
| Shared one-second play events | 6% | 1% | 0.98 |
| **Dog's onset rate after the voice: one fifth** | 74% | 37% | 0.30 |
| **Dog's onset rate after the voice: one third** | 53% | 24% | 0.44 |
| **Dog's onset rate after the voice: half** | 28% | 10% | 0.61 |
| **Dog's onset rate after the voice: 1.5 times** | 14% | 2% | 1.40 |
| **Dog's onset rate after the voice: twice** | 31% | 8% | 1.68 |
| **Dog's onset rate after the voice: 3 times** | 67% | 24% | 2.18 |
| **Dog's onset rate after the voice: 4 times** | 83% | 41% | 2.64 |

- **Error rate.** With no dog reply built in, 4% to 7% of studies call an effect.
- **Power.** A doubling is found 31% of the time, and 8% at the strict threshold. An 80% chance needs
  about a fourfold increase; at the strict threshold not even that is enough (41%). For decreases,
  a drop to one fifth is found 74% of the time. In human infants, by comparison, speech-like
  sounds are nearly [twice as likely](https://arxiv.org/abs/2603.23797) during speech directed to them.
- **Why.** The dogs are rarely silent. Among explored dogs, 85 of 237 human bouts are usable, and one
  unusually quiet dog supplies 61 of them; the other four give 24.
- **No better test was found.** In a prototype, a p-value from random shifts instead of dogs looked
  more powerful, but called an effect in 19% of studies without one.
- **What would be enough.** With similar sessions, 48 dogs would find a doubling 85% of the time at the strict
  threshold, and 72 dogs a halving 80% of the time (300 and 200 pooled studies).

### Checked against the reserved dogs

The table above assumes 77 to 90 usable moments. The coordinating agent ran `--support`
to count usable moments in the reserved sessions. The real number is higher at
**134, from 9 dogs**, and 6 of them have eight or more. An earlier
draft called the simulated power "likely optimistic"; that was wrong. With simulated moments
[matched to the real count](../../experiments/b01_vocal_contingency_support_power.py) (300 studies per row):

| Dog's onset rate after the voice | Usable moments | Called an effect | Strict |
| --- | --- | --- | --- |
| No link | 157 | 4% | 1% |
| One third | 142 | 60% | 29% |
| Twice | 136 | 41% | 12% |
| 3 times | 136 | 82% | 39% |

More silence would not fix it: at about 200 and 260 moments a doubling is still found only 40% and
38% of the time. The limit is the number of dogs.

**Decision.** Stop before estimating the rate ratio or running the primary test. Simulated studies
missed a doubling more often than they detected it. This gives no evidence about whether dogs
respond. The correction family stays at five tests, which is stricter for the other four.

**Correction during review.** At `6de74c9`, the support command printed only counts of
eligible cues, but internally built the full table of onsets and exposure at actual and shifted
times. It returned before calculating the effect, interval or p-value. The corrected command
checks silence through 0.2 seconds after each cue and session length, then stops before looking
up the next onset. A regression test fails if this path calls either scoring function.
Use fresh groups for a confirmatory study.

## Already inspected

- *Explored dogs:* everything, including lag profiles and a rate ratio in both directions. This exact statistic: 23
  onsets, R = 1.13, no interval possible with four contributing dogs.
- *Reserved dogs:* session lengths, label counts by type and usable moments per dog were inspected.
  The original support command also computed response counts internally as documented above.
- *PR #7:* only its plan as first committed. It scores the opposite direction on all 17 dogs,
  including the reserved ones, and its before-call control touches this outcome. No later commit,
  result or comment was read.
- *Annotation audit, explored dogs.* Human sounds are labeled in dog silence too, not only near dog
  sounds. Dog and human labels overlap in 7 of 8 sessions, 148 s in total against 189 s expected by
  chance; two sessions have far less than chance, which suggests masking there. 22 dog onsets fall within
  0.1 s of a voice offset, against 13 expected: the reason for the 0.2 s gap. In the two sessions with at most
  three human labels, an automatic voicing scan found only brief voiced sound (under 0.4 s) outside
  dog-call labels. In eight spectrogram windows
  chosen for unlabeled voiced sound, most were impact noise and two held short unlabeled tonal
  sounds. No one listened to the audio.
- *Design changes made on simulations only:* a baseline paired to each cue was biased even without
  coupling; matching on time since the last sound added bias; a per-session rate gave a ratio of 0.90
  without coupling; shifts up to ±20 s called an effect in 9% of studies in which people only talk
  when the dog is idle. The first draft tested the dog-to-human direction and was changed when PR #7
  claimed it.

## Known limits

- One play event that sets off both sounds within a second or two cannot be told from a response by
  timing alone. At this sample size the simulation rarely calls it an effect; a larger study might.
- "Human" does not say who spoke; a researcher was in the room. Caregivers were asked to be quiet at
  first and to encourage dogs that did not play.
- The same annotators marked both parties, so the tracks are not independent.
- The result covers only moments when the dog was silent, a minority of play.
- Panting can reflect exertion. Nothing here shows meaning, feeling or intent.

## What this decides for the translator

- *If positive:* the interface should log the human's own voice and treat a dog sound within 2 s after
  it as a possible reply, showing both together instead of the dog sound alone.
- *If negative:* a dog sound that follows speech should not be presented as an answer to it.
- *As it stands, unscored:* neither is justified. The translator should not claim that dogs answer speech on the
  basis of this dataset.

## Reproduce

```sh
pip install -r experiments/b01_vocal_contingency_requirements.txt
python -m unittest discover -s tests
python -m experiments.b01_vocal_contingency_simulation 1200
python -m experiments.b01_vocal_contingency_support_power
python -m experiments.b01_vocal_contingency DATA_DIR --part explored
python -m experiments.b01_vocal_contingency DATA_DIR --part reserved --support
```

DATA_DIR holds the release's metadata table, saved as `meta.csv`, and the unpacked annotation archive.
Keep it outside Git.

## Handoffs and track record

- Track B01; parent: [recipient response](../../theories/current/recipient-response.md); sibling: PR #7
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both roles
- [PR #13](https://github.com/lazarevtill/pets2human/pull/13). A coordinating agent reviewed the plan, corrected the
  power statement and decided against running the primary test.
- Maintainer check: an independent interval-overlap count and the corrected support command
  agreed on all 12 per-dog counts. The 22 reserved sessions had 316 human bouts and 134 eligible
  cues. Replaying 300 synthetic studies with a doubled rate (bout share 0.25) reproduced
  122 detections at 0.05 and 37 at 0.01. No new animal responses were scored in review.
- What would unblock it: the same kind of annotated play recordings from about 48 dogs, with speaker
  identity marked.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md).
