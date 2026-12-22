# Run: B01 · do dogs that heard the same random sound sequence make the same first move?

- Status: **blocked** by the study design: each dog heard its own sequence (plan frozen in `4f895af`, power in `d1d9782`, scored once at `d1d9782`)
- Species and scope: dogs as listeners in one published playback study (S30), reanalyzed. This
  project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner's agent, data steward, analyst and first self-checker. An
  independent checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branched from `49cad9a`; Python 3.13,
  numpy 2.4; 2026-12-22; commands under [Reproduce](#reproduce).
- Dataset source, pinned version and permitted use: S30 supplementary files 1, 2 and 4 (below),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Counts only. The table lists dogs'
  names and stays outside Git. No playback audio is used.
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  Faragó, Kocsis, Laczi, Rojas Atares, Pérez Fraga, Audiguier, Bel Rhali, Slocombe, Kubinyi and
  Andics, [Scientific Reports, 2026](https://doi.org/10.1038/s41598-026-46906-y), CC BY 4.0.
  Changes: rows reduced to counts and test statistics.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  file 1 columns `name` (only to apply the authors' exclusion), `species`, `type`, `Context`,
  `sound`, `Initial_reaction`, `Approach_latency`, `Withdrawal_latency`; file 2 read as text for
  the design; file 4 for the exclusion. Non-commercial research. Public outputs: counts per group,
  test statistics, simulated power and pooled latency quantiles. No names, no sequence labels,
  no per-dog rows.
- Documented basis for each step and any unresolved gap: the [S30 ledger entry](../../SOURCES.md#s30-listener-reactions),
  CC BY 4.0 for the supplement. The original playback sounds are outside this basis and are not used.
- Labels and meaning: `Initial_reaction` is an observed event (first move toward or away from the
  speaker, coded from video). Caller and call type name the recording situation, not a feeling.
  `sound` names the playback sequence the dog heard (prefix = group, number = sequence 1 to 44).

## Question

S30 built each group's playback from all of that group's recordings, put in random order by a
Praat script. Within each of the 12 caller-by-call groups, does the first move differ between
sequences more than chance allows? [PR #10](https://github.com/lazarevtill/pets2human/pull/10)
treats each dog as an independent unit within its group. If dogs who heard the same sequence
moved alike, its dog-level p-value would be too small.

**Independence from earlier work.** PR #10 pooled sequences and never looked at them. S30 is not
S01, S02 or S03. The task proposal assumed about 5 dogs per sequence.

## What the design already shows (inspected before freezing, no outcomes)

- **One dog per sequence.** In file 1, every group's sequence labels are all different: 238 rows,
  238 distinct group-and-label pairs, 0 repeats (237 after the authors' exclusion). Labels run
  from 1 to 44 with gaps; about 20 of 44 are used per group.
- **The paper says the same.** Methods: "we generated 44 unique sequences for each group and each
  participant was assigned one at random. Each unique sequence was used only once for playback."
- **The Praat script** (file 2) loops 44 times. Each loop draws a random permutation of the
  type's recordings with `randomInteger`, never two alike in a row, adds a silence of 1.5 s or
  3 s after each, saves the sequence, and appends the order to `ord_<type>.txt`. No seed is set
  or saved. The `ord_` files are not in the supplement. The script offers only the dog-call types
  (`g`, `w`, `m`) and fills the last slot at position 10, so it handles 10 recordings. The paper
  gives 12 to 35 recordings for the other nine groups and pauses of 0.5 to 1.5 s or 2 to 3 s, so
  the published script is the dog-call version, not the one for every group.

**Consequence, fixed now.** With one dog per sequence, sequence and dog cannot be told apart.
For a group of n dogs with both moves present, the Pearson chi-square of sequence by move equals
n whatever the outcomes, and so does every within-group permutation. The planned test has one
possible value of p, which is 1. Its power is 0 at any between-sequence spread. The question as
posed is **not identifiable** from these files.

## Plan

**Eligibility.** PR #10's dogs: all rows minus the one the authors' script removes (237). The test
uses dogs that moved (PR #10 reports 231); the 6 without a move are left out, as in PR #10.

**Gate (design, no outcomes).** Count dogs per sequence label within each group.
- If no label holds two dogs (expected, seen above): the primary is not identifiable. Verdict:
  **blocked by design** for the question as posed. The primary is still computed once, to show
  mechanically that its null has a single value and p = 1.
- If any label holds two or more dogs (would mean a parsing error or a different file): run the
  primary and apply the decision rule below.

**Primary statistic.** Sum over the 12 groups of the Pearson chi-square for sequence label by
first move (toward or away). A group with only one kind of move adds 0.

**Null.** Sequence labels permuted within group, 20,000 draws, seed 20261222.
p = (1 + draws at or above the observed sum) / 20,001.

**Secondary.** The same for the three dog-call groups only.

**Decision rule (applies only if the gate passes).** p ≤ 0.05: contradicted; first moves depend on
the sequence heard, so particular recordings or orders become a live explanation for PR #10's
effect. p > 0.05 with simulated power below 80% at SD 1.0: inconclusive, not support. p > 0.05
with power of 80% or more at SD 1.0: supported only for spreads of that size.

**Simulated power, reported before any outcome is read** (`--simulate`). 2,000 simulated studies
per cell, 999 within-group permutations each, seed 20261222. Every dog moves, with group sizes from
Table 4 (237) and a 71% approach rate (PR #10's pooled rate). Each sequence (or first recording)
gets a random shift in log odds, SD 0, 0.5 or 1.0. Three designs:

| Design | Who shares a label | Why it is here |
| --- | --- | --- |
| A. Actual | Nobody: one sequence per dog | The real design. Power must be 0. |
| B. Task premise | 4 sequences per group, about 5 dogs each | Positive control: the harness must see clustering when labels repeat |
| C. Next test | Dogs whose sequence started with the same recording; first recording uniform among the group's recordings (10 per dog-call group; 12, 32 and 16 for human calls; 14, 35 and 13 for chimpanzee calls; 12, 14 and 12 for speech, all from the paper) | Power of the test the `ord_` files would allow |

Each design also for the dog-call groups only.

**Controls.**
1. *Calibration:* at SD 0, designs B and C reject at between 2% and 8% (Monte Carlo SE about 0.5%).
2. *Positive control:* design B at SD 1.0 rejects in more than 10% of studies.
3. *Mechanical:* on the real data, the within-group null has exactly one value.

If control 1 or 2 fails, the harness is wrong: report that and stop.

**Planned description, not a test.** First-move latency pooled over all dogs that moved
(median, quartiles and share within 5 s of playback onset), never split by group or sequence.
It shows whether the first move usually falls within the first recording or two, which design C
assumes.

**Forecast.** The proposal forecast "p > 0.05 with low power (about 5 dogs per sequence)". After the
design inspection above the forecast is: gate fails, p = 1 by construction, power 0, blocked by
design.

**What this decides for the translator.** Nothing about meaning. If blocked: PR #10's dog-level test
gains no dependence from shared sequences, because no sequence was shared, and its open question
stays the recording set (its check 4). Whether particular recordings drive first moves needs the
per-dog playback orders.

## Already inspected before freezing

- Proposal stage: the Praat script; PR #10's run record and JSON, including its published
  approach, withdrawal and no-move counts per group.
- This run: file 1's header; per group, the number of dogs, distinct sequence labels and dogs per
  label (outcome columns not read); within each group, the rank correlation between table row
  position and sequence number (outcome-free; −0.18 to 0.52, no consistent order, so the sequence
  number is not shown to follow table order); file 4 searched for `sound` (not used in any model)
  and the exclusion. The paper's methods text on sequence building and recording counts.
- Not computed: any count of first moves by sequence, any latency by group or sequence.

## Known limits before scoring

- The design rules the planned test out; no outcome can change that.
- Random assignment of sequences is the authors' statement; the table cannot confirm it.
- Other shared factors (testing period, experimenter, room) are outside this test.
- Design C assumes the first move answers the first recording. Without recording lengths that
  stays an assumption; the latency description only bounds it.

## Reproduce

Put supplementary files 1, 2 and 4 in an empty directory outside the repository, then:

```sh
python -m unittest discover -s tests
python -m experiments.s30_sequence_clustering --simulate
python -m experiments.s30_sequence_clustering SUPPLEMENT_DIR
```

| File | SHA-256 |
| --- | --- |
| [1, raw data, CSV](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM1_ESM.csv) | `c89125df5357fd3b7d0753552dfe887254f2c2490706cdba6f3786f86baa9ff6` |
| [2, sequence script, Praat](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM2_ESM.praat) | `52d2c8d0d179f07581478e678ae48ed88d64260e1fe073cf44a2b02885af0990` |
| [4, analysis script, R Markdown](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-026-46906-y/MediaObjects/41598_2026_46906_MOESM4_ESM.rmd) | `c748b1d74021b3d2bce776c3c6e6c644e5421dfd1da4d5c1840a1615c9337011` |

## Results

Scored once at `d1d9782`. [Aggregate output](2026-12-22-ext-s30-sequence-clustering.json).
[Power output](2026-12-22-ext-s30-sequence-clustering-power.json), committed before any outcome was read.
Everything above this heading is the frozen plan; only the status line has changed.

**Verdict under the frozen rule: blocked by design.** No two dogs in any group heard the same
sequence, so the question cannot be answered from these files. This is neither support nor
contradiction of PR #10's assumption from the data.

| Check | Result |
| --- | --- |
| Dogs, after the authors' exclusion | 237 (231 moved) |
| Groups where two dogs share a sequence | 0 of 12; 237 sequences for 237 dogs |
| Sequence prefixes per group | 1 in every group; numbers within the script's 44 cycles |
| Primary statistic, all 12 groups | 231, the number of dogs that moved, as predicted |
| Within-group null: distinct values, p | 1 value, p = 1 |
| Secondary, dog calls only | 57, 1 value, p = 1 |

**Power and controls** (2,000 simulated studies per cell, 999 permutations each):

| Design | SD 0 | SD 0.5 | SD 1.0 | SD 1.0, dog calls only |
| --- | --- | --- | --- | --- |
| A. Actual: one sequence per dog | 0% | 0% | 0% | 0% |
| B. Premise: 4 sequences per group, about 5 dogs each | 5.2% | 24% | 81% | 36% |
| C. Next test: first recording known | 5.2% | 12% | 52% | 25% |

- Control 1, calibration: passed. At SD 0, B and C reject 5.2% to 5.8% (range 2% to 8% required).
- Control 2, positive control: passed. B at SD 1.0 rejects 81% (more than 10% required).
- Control 3, mechanical: passed. The real data's null has exactly one value.

**First-move latency, pooled over the 231 dogs that moved** (planned description, not a test):
quartiles 2.0, 6.2 and 14.3 s from playback onset; 45% within 5 s. The column has no unit; the
values are read as seconds. A dog-call sequence holds 10 recordings and their pauses in about
60 s. That average of roughly 6 s per slot includes pauses and applies only to dog calls.
The quartiles pool all groups. Without each dog's first recording and its end time, we cannot
tell how often a move fell within that recording. Design C's assumption remains unverified.

**Self-check by a second route.** A separate pandas count from the raw table, not using the
harness, found 237 dogs, 237 distinct group-and-sequence pairs, at most 1 dog per sequence, 231
movers, both moves in all 12 groups, and so a statistic of 231. Same agent, same table: a
self-check, not an independent replay.

### Exploratory, added after scoring

The task's premise of "about 5 dogs per sequence" matches one thing in the table: sequence
*numbers* recur across groups, 2 to 9 dogs per number (median 5). By the script, number *i* in
two groups names two unrelated sequences built in separate runs. A shared number could matter
only if it tracked something shared, such as test day. One run, decided after the score:
each group's approach rate removed, moves shuffled within group, 20,000 draws, seed
`[20261222, 3]`.

| Sequence numbers shared across | Numbers | Statistic | p |
| --- | --- | --- | --- |
| All 12 groups | 44 | 43.3 | 0.51 |
| Dog-call groups only | 37 | 44.2 | 0.27 |

No sign that dogs sharing a number moved alike. Its power was not simulated, so this is not
evidence that no such factor exists.

Command: `python -m experiments.s30_sequence_clustering SUPPLEMENT_DIR --exploratory`.

## Conclusion

The question cannot be answered from the S30 files. The authors gave every dog its own random
sequence and used each sequence once, and the table confirms it. So:

- Sequence order adds no shared unit within a group beyond the dog itself. Shared sequences cannot
  have made PR #10's dog-level p-value too small, because there were none. Other shared factors
  (testing period, experimenter, room) are outside this test.
- Within a group, every dog heard the same recordings in a different order. PR #10's claim stays
  scoped to "these recordings". Whether particular recordings drive first moves is still open.

**Evidence strength:** strong for the design fact (the table, the paper's methods text and the
script agree), none for any claim about dogs. **For the translator:** nothing about meaning.

**Limits.** Random assignment of sequences is the authors' statement. The published script is the
dog-call version: it handles 10 recordings and pauses of exactly 1.5 or 3 s, while the paper
reports 12 to 35 recordings for other groups and pauses of 0.5 to 1.5 or 2 to 3 s. No seed was
set, so the sequences cannot be regenerated. Latency is read as seconds. The exploratory check
was chosen after the score and was not power-checked.

**One next discriminating test.** The script writes each sequence's order, pauses included, to
`ord_<type>.txt`. Those files are not in the supplement. With them and the recording lengths,
each dog's first move can be matched to the recording playing at that moment. A within-group
test of that recording against the move would show whether particular recordings drive first
moves. With first recordings only, simulated power is 52% for SD 1.0 in log odds across all 12
groups and 25% for dog calls only. Asking the authors for these files is the maintainer's
decision.

## Reproduce the full run

Put supplementary files 1, 2 and 4 in an empty directory outside the repository, then:

```sh
python -m unittest discover -s tests
python -m experiments.s30_sequence_clustering --simulate              # about 4 CPU minutes
python -m experiments.s30_sequence_clustering SUPPLEMENT_DIR
python -m experiments.s30_sequence_clustering SUPPLEMENT_DIR --exploratory
```

Python 3.13, numpy 2.4.6 (`experiments/s30_sequence_clustering_requirements.txt`). The scored run and the power run used `OMP_NUM_THREADS=2`.

## Handoffs and track record

- Track B01; parent: [PR #10](https://github.com/lazarevtill/pets2human/pull/10) and
  [recipient response](../../theories/current/recipient-response.md). Plan commit `4f895af`;
  power commit `d1d9782`; [PR #63](https://github.com/lazarevtill/pets2human/pull/63).
- Track owner: @lazarevtill. Data steward, analyst and first self-check: Claude Code (Opus 5.5),
  one agent in all three roles. Independent checker: a separate agent, after the PR is ready.
- Output: plan, harness, test, power output, one scoring run, one self-check, one exploratory run.
  Unresolved: the per-dog playback orders.
- Independent replay: not yet. No fresh-data replication.
- Budget and stop: one scoring run, minutes of CPU time. No changes to the scoring code after it ran;
  the exploratory function and its flag were added afterwards.
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md#use-log) and
  [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md) rows for PR #63.
