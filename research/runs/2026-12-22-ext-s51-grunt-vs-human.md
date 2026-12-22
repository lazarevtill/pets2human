# Run: B01 · within the same dogs, do dog grunts draw more reactions than human calls?

- Status: **inconclusive, falsifier met** (reanalysis, direction foreseeable; plan frozen in
  `74e047b`, harness `6101b91`, scored once)
- Species and scope: dogs as listeners. Reanalysis of one published playback table (S51).
  This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. One Claude Code
  (Opus 5.5) agent acts as track owner, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards.
- Repository commit, runtime version, date, command: branched from `49cad9a`. Python 3.13,
  standard library only. 2026-12-22. Command under [Reproduce](#reproduce).
- Dataset source, pinned version and permitted use: S51 supplementary files 2 and 3 (below),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse and adaptation with credit.
- Creator, collection and annotation credits: Tamás Faragó, Kinga Surányi, Flavie Bensaali-Nemes,
  Elodie Ferrando, Zsófia Szatlószki and Attila Andics,
  [Dogs tuned to conspecific vocalizations: behavioral evidence for a voice processing preference](https://doi.org/10.1007/s10071-026-02074-0),
  Animal Cognition 29:62, 2026. Department of Ethology, ELTE Eötvös Loránd University, Budapest.
  Three coders marked the reactions. Changes: the table is reduced to counts and per-dog
  differences; the name column is dropped at load.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  sheet `GoodData_corr` of file 2, blocks 1 to 3, test sounds and the noise just before each.
  Non-commercial research. Only counts, shares and contrasts are published. No names, no rows.
- Documented basis: the article and its supplement are CC BY 4.0. The Crossref record states
  CC BY 4.0 for text mining (from 2026-06-19) and for the version of record (from 2026-09-01),
  checked 2026-12-22. The [S51 ledger row](../../SOURCES.md) and the
  [T-19 audit](2026-12-21-dog-source-audit.md) record the same licence. No audio is used.

> **This is not a blind test.** The article's title already claims a preference for
> conspecific vocalizations, and the authors modelled sound type against the noise before.
> The answer can be foreseen in direction. The run adds a within-dog contrast with a plain
> interval, a negative control and checks of its fragility. It is not a prediction that came true.

## Plan

**Question.** In S51, 40 dogs each heard dog grunts, human vocalizations, chimpanzee
vocalizations and violin music in one session of three blocks. Each test sound came after a run
of the same noise. Three coders marked from video whether the dog reacted to each sound. On
trials where the dog did not react to the noise just before, is a reaction more likely after a
dog grunt than after a human vocalization, within the same dogs?

**Why it adds something.** [PR #10](2026-12-21-dog-call-reactions.md) reanalysed S30, where
each dog heard one source only. A rival there could not be ruled out: the dog-call groups may
have been tested in another period or by another team. In S51 each dog heard every sound type
in one session, so period and team cannot differ between sound types within a dog.
The two studies are not independent in method: both come from the same Budapest group
(Faragó, Andics). The dogs are different. S30 is shown only as a descriptive reference and is
never pooled with S51.

**What it cannot say.** The table does not say which recording or caller each dog heard
([T-19](2026-12-21-dog-source-audit.md)). So the claim stops at these recordings. A reaction is
any coded reaction, not its direction and not what the sound means to the dog.

**Source.** Supplementary files of [10.1007/s10071-026-02074-0](https://doi.org/10.1007/s10071-026-02074-0),
kept outside Git:

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [2, data table, XLSX](https://static-content.springer.com/esm/art%3A10.1007%2Fs10071-026-02074-0/MediaObjects/10071_2026_2074_MOESM2_ESM.xlsx) | 156,070 | `783c6be48d055cb6b0460e8ee68ed581cc9c0f34c8a4d3cf132f48508bbf7604` |
| [3, brms analysis script, text](https://static-content.springer.com/esm/art%3A10.1007%2Fs10071-026-02074-0/MediaObjects/10071_2026_2074_MOESM3_ESM.txt) | 16,303 | `15dba0f3fa60eb048ab8a358819084ecc195720eccaf860f7d2fd4fb2a00ab87` |

File 1 (a PDF, 172,033 bytes, SHA-256 `7a05159185544103ce4751a360f56555859c3cdbc19ec047ae840902da6d5e3f`)
was downloaded but not opened. The table lists dogs' names, so it is not copied into this repository.

**Labels and meaning** (from the table's `Data_Info` sheet):

- `hab2`: `h2` is the last noise before a test sound; `TestSound` is the test sound.
- `species`: the test sound type (`dog`, `hum`, `chimp`, `music`). On a noise row it names the
  test sound that followed.
- `aggr`: a reaction counts if at least two of three coders marked one (1), else 0.
  `reaction`, `reaction_F`, `reaction_Sz`: coders 1, 2 and 3.
- The test sounds are recorded vocalizations and violin. "Grunt", "human" and "chimpanzee" name
  the source of a recording. They are not labels of meaning, and a reaction is observed listener
  behaviour, not an inferred intent.

**Eligibility.** Fixed before any reaction was split by sound type.

1. Rows with a dog ID. The name column is dropped when the file is read.
2. A trial is a test-sound row plus the row just before it in the sheet. That row must be the same
   dog, `hab2 = h2`, the same `species`, and one step earlier in `sound_order`.
3. Neither row is in block 4. The authors' script drops block 4 (`filter(block != 4)`); the
   harness stops if the script does not contain that filter.
4. Both rows have an agreed code (`aggr` 0 or 1).

*Why pair by order and not by block.* In four trials the block label changes between the noise
and its test sound (two dogs). Pairing by dog, block and type would lose or mispair them. For the
block-1 check, the block is the test row's label. One test sound has `h1` just before it, not
`h2`; it is excluded. One `h2` row has `sound_condition = hum`; its `hab`, `hab2` and `prehab`
say noise, so it counts as the noise.

*Expected counts.* The harness stops unless it finds these eligible trials: grunt 108, human 108,
chimpanzee 108, violin 107. 36 dogs have at least one of each type. Four dogs have no agreed codes.

**Outcome per trial.** 1 if the agreed code is a reaction to the test sound and no reaction to
the noise just before; otherwise 0. Per dog and type: the share of its eligible trials with
outcome 1.

**Primary test.** The unit is the dog. Every dog counts equally.

- *Statistic:* D = mean over dogs of (grunt share − human share). Dogs need at least one eligible
  trial of each type.
- *Test:* sign flip over dogs, 10,000 random draws, two-sided.
  p = (1 + number of draws with |D\*| ≥ |D|) / 10,001.
- *Interval:* dog bootstrap, 10,000 resamples, percentile 95% interval.
- *Seed:* 20261222. Each test starts its own generator from this seed.
- *Split:* none is needed. Nothing is fitted or tuned. Every eligible dog is scored once.

**Decision rule.**

- *Supported within scope, for these recordings:* interval above 0 and p ≤ 0.05.
- *Contradicted:* interval below 0 and p ≤ 0.05 (human calls draw more reactions).
- *Inconclusive, falsifier met:* anything else, including an interval that contains 0. A
  within-dog conspecific advantage is then not shown, and PR #10's period-or-team rival stays open.

**Negative control.** Chimpanzee minus human, same method, judged by its own 95% interval
without correction.

- Primary supported and control interval contains 0: the period-or-team rival is weakened, for
  overall reactivity only.
- Control interval excludes 0: dogs also separate two non-dog vocalizations. The primary result
  is then not specific to conspecific calls.

**Secondary checks.** Holm correction across the seven. Reported whatever they show; none can
change the verdict.

1. Grunt minus the mean of human and chimpanzee. Dogs need each of the three types.
2. Grunt minus violin, a non-vocal reference.
3. Block 1 only, grunt minus human (first exposure to each type).
4. Coder 1 alone, same eligible trials.
5. Coder 2 alone, same eligible trials.
6. Coder 3 alone, same eligible trials.
7. The conditional reading: among eligible trials with no agreed reaction to the noise, the share
   with a reaction to the test sound. Dogs need at least one such trial of each type.

**Descriptive, no test.**

- Per type: eligible trials split by reaction to the noise and to the test sound, summed over dogs.
- Baseline check: the share of trials with a reaction to the noise, grunt trials minus human
  trials, per dog, with its interval. If it is clearly not 0, the primary partly measures the noise.
- Smallest and largest D when each dog is left out in turn.
- S30 approach shares from [PR #10's published counts](2026-12-21-dog-call-reactions.json),
  side by side. Different dogs, a between-dog design and a different outcome (first move toward
  the speaker). Never pooled or tested.

**Competing explanations**

| Explanation | Prediction | Handled by |
| --- | --- | --- |
| Dogs react more to conspecific grunts | D > 0, control near 0 | Primary and control |
| No difference by sound type | D near 0 | The null |
| Dogs react to any less familiar or harsher vocal sound | D > 0 and control not 0 | Control, in part. No acoustic measures in the table |
| Habituation over the session | D differs in block 1 | Check 3 |
| One coder drives the result | D differs by coder | Checks 4 to 6. Whether coders were blind is not checked here |
| The noise before is reacted to differently | Baseline check not 0 | Baseline check and check 7 |
| A few particular recordings | Same as the first row | **Cannot be ruled out**: the recording of each trial is unknown |
| Period or team (PR #10's rival) | Cannot differ within a dog | Design |

**Forecast.** D small and positive, about +0.05 to +0.15. The interval may include 0. The
chimpanzee control near 0.

**Rough sensitivity, no simulation.** Per-dog shares move in steps of one third or one half.
With 36 dogs and a per-dog spread near 0.3, the interval will be about ±0.1 wide. A smaller true
difference would often be missed. An inconclusive result would not show equal reactivity.

## What this decides for the translator

- *If supported:* listener-reaction wording for dog sounds should come from dog sounds and dog
  listeners. It does not say what a grunt means.
- *If inconclusive or contradicted:* the translator does not present overall reactivity as
  specific to dog calls. PR #10's result stays limited to its recordings and its design.

## Already inspected before freezing

- **T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19)).** Trial counts, and
  107 or 108 grunt trials from 36 dogs with agreed codes before and after.
- **Proposal stage.** Header row, data dictionary, counts per condition, coder 1 totals over all
  rows (1,088 no reaction, 848 reaction).
- **This run, before this commit.**
  - Sheet names and the `Data_Info` and `Manuscript_Info` sheets.
  - The authors' R script, in full.
  - Value sets of every column, pooled over all rows: `aggr` 966 no, 651 yes, 319 missing;
    coder 2 983, 634, 319; coder 3 991, 629, 316. Never split by sound type, block, or noise
    against test sound.
  - Row counts per block, `hab`, `hab2`, `species`, `prehab`. The stimulus order of one dog.
  - The pairing irregularities above, with only whether `aggr` was present.
  - Eligible counts per type under the frozen rule (above), including block 1 alone: 35 dogs
    have both a grunt and a human trial in block 1.
  - The Crossref record's title, authors, dates and licence. Its abstract was not printed.
- **Not seen.** Any reaction split by sound type or by noise against test sound. The paper's
  abstract, results, figures and file 1.

## Known limits before scoring

- One laboratory, one study, one session per dog, 36 dogs with codes.
- The recording and caller of each trial are unknown, so recording sets cannot be tested.
- The test sounds differ in more than species: loudness, duration and familiarity are not in the table.
- Whether coders could hear the sounds or knew the type is not checked here.
- The order of types within blocks varies by dog; the run does not model order.
- A reaction is a yes or no mark from video. Its kind and strength are not recorded.

## Reproduce

Put supplementary files 2 and 3 in an empty directory outside the repository, then:

```sh
python -m unittest discover -s tests
python -m experiments.s51_grunt_vs_human SUPPLEMENT_DIR
```

## Results

Scored once from a clean export of `6101b91`, the harness committed after the plan.
[Aggregate output](2026-12-22-ext-s51-grunt-vs-human.json). Everything above this heading is the
frozen plan; only the status line has changed.

**Verdict under the frozen rule: inconclusive, falsifier met.** Grunts drew a reaction after an
unanswered noise somewhat more often than human calls did, but the interval contains 0. A
within-dog advantage of grunts over human calls is not shown. PR #10's period-or-team rival stays open.

Eligible trials, agreed codes. The primary outcome is the "no, then yes" column.

| Test sound | Trials | Noise no, test no | **No, then yes** | Yes, then no | Yes, then yes |
| --- | --- | --- | --- | --- | --- |
| Dog grunt | 108 | 25 | **57** | 3 | 23 |
| Human | 108 | 35 | **48** | 5 | 20 |
| Chimpanzee | 108 | 37 | **42** | 9 | 20 |
| Violin | 107 | 30 | **55** | 4 | 18 |

| Quantity, per dog | Dogs | Difference | 95% interval | p |
| --- | --- | --- | --- | --- |
| **Grunt minus human (primary)** | 36 | **+0.083** | **−0.037 to +0.204** | **0.25** |
| Chimpanzee minus human (control) | 36 | −0.056 | −0.194 to +0.074 | 0.51 |
| Noise reaction before grunts minus before human calls (baseline) | 36 | +0.009 | −0.093 to +0.111 | 1.0 |

Per-dog differences: −2/3 in 1 dog, −1/3 in 10, 0 in 10, +1/3 in 9, +2/3 in 6. Leaving out one
dog at a time gives +0.067 to +0.105. The control interval contains 0, and the noise just before
was reacted to equally often before both types.

**Secondary checks** (Holm across seven; none can change the verdict):

| Check | Dogs | Difference | 95% interval | p | Holm p |
| --- | --- | --- | --- | --- | --- |
| 1. Grunt minus mean of human and chimpanzee | 36 | +0.111 | +0.028 to +0.194 | 0.021 | 0.12 |
| 2. Grunt minus violin | 36 | +0.009 | −0.120 to +0.130 | 1.0 | 1.0 |
| 3. Block 1 only | 35 | +0.114 | −0.086 to +0.314 | 0.39 | 1.0 |
| 4. Coder 1 alone | 36 | +0.056 | −0.046 to +0.157 | 0.41 | 1.0 |
| 5. Coder 2 alone | 36 | +0.056 | −0.074 to +0.185 | 0.50 | 1.0 |
| 6. Coder 3 alone | 36 | +0.037 | −0.111 to +0.185 | 0.71 | 1.0 |
| 7. Only trials with no reaction to the noise | 34 | +0.176 | +0.049 to +0.304 | 0.017 | 0.12 |

Every grunt-against-human version points the same way, by 4 to 18 points. None survives Holm
correction. Each coder
alone gives a smaller difference than the agreed code. Grunts and violin drew about equal reactions.

**S30, descriptive only** ([PR #10's published counts](2026-12-21-dog-call-reactions.json);
different dogs, one source per dog, outcome is the first move):

| Source | S30: moved toward the speaker, of dogs that moved | S30: moved at all | S51: any agreed reaction to the test sound |
| --- | --- | --- | --- |
| Dog | 41 of 57 (72%) | 57 of 59 | 80 of 108 (74%) |
| Human | 45 of 60 (75%), non-verbal calls | 60 of 61 | 68 of 108 (63%) |
| Chimpanzee | 39 of 55 (71%) | 55 of 58 | 62 of 108 (57%) |

The outcomes differ, so the columns are not comparable as numbers and are not pooled.

### Self-check, same agent

Not independent. The [self-check script](../../experiments/s51_grunt_vs_human_check/selfcheck.py)
([output](2026-12-22-ext-s51-grunt-vs-human-selfcheck.json)) was written after scoring.

- A second pairing route (the latest earlier `h2` of the same dog and type, not the row above)
  finds the same 431 trials and the same counts. Both routes count 108 grunt trials.
  The [earlier audit](2026-12-21-dog-source-audit.md) reported 107 and noted disagreement
  between readers. The present count uses the explicit pairing and eligibility rules above.
  Neither count identifies the caller or the recording played in a trial.
- Exact sign-flip p-values: primary 0.246, control 0.509, check 1 0.020, check 7 0.017. The
  10,000-draw values above agree.

### Exploratory checks, decided after scoring

- **Reaction to the test sound alone**, ignoring the noise: grunt minus human +0.111
  (0.000 to +0.222), p = 0.086. Grunt minus chimpanzee +0.167 (+0.083 to +0.250), p = 0.001.
- **The authors' contrast on the probability scale**, (test minus noise) for one type minus the
  same for another, per dog:

| Contrast | Difference | 95% interval | 89% interval | p |
| --- | --- | --- | --- | --- |
| Grunt minus human | +0.102 | −0.028 to +0.231 | 0.000 to +0.204 | 0.17 |
| Grunt minus chimpanzee | +0.194 | +0.093 to +0.296 | +0.111 to +0.278 | 0.002 |
| Human minus chimpanzee | +0.093 | −0.065 to +0.250 | −0.037 to +0.222 | 0.32 |
| Grunt minus violin | +0.019 | −0.120 to +0.148 | −0.093 to +0.130 | 0.90 |

- **Comparison with the paper**, whose abstract was read only after scoring. The authors report
  stronger dishabituation to dog vocalizations than to human or chimpanzee ones, no difference
  between human and chimpanzee, and no advantage of vocal over non-vocal sounds. They used a
  Bayesian model with a random intercept per dog and 89% intervals. This plain per-dog analysis
  agrees on direction and on human against chimpanzee. Here grunts and violin drew about equal
  reactions, in line with the paper's finding of no general vocal advantage. Grunts against
  chimpanzee calls is clear here too, but only as an exploratory check. **Grunts against human
  calls is not shown at 95%**; at 89% its lower limit is 0. The published grunt-over-human claim
  depends on the narrower interval or the model. This qualifies it; it does not contradict it.

### Conclusion and limits

- **Evidence strength: weak.** For these recordings, the interval rules out a grunt advantage
  above about 20 points and a human advantage above about 4 points. It does not decide between
  no difference and a small grunt advantage.
- One laboratory, one session per dog, 36 dogs with codes. Same group as S30.
- The recording of each trial is unknown. Any difference belongs to these recordings.
- Loudness, duration and familiarity of the sounds are not in the table.
- Whether coders were blind to the sound type was not checked.
- The checks with nominal p below 0.05 (1, 7 and the exploratory grunt-against-chimpanzee
  contrast) are not confirmatory.
- Percentile intervals from 36 dogs can be slightly narrow. The exact sign-flip p agrees with the
  interval's verdict here.
- A reaction is a yes or no mark. It says nothing about what a grunt means to the listener.

**Planning figure, rough.** The per-dog differences have a spread of 0.38. With that spread, a
gap of 8 points needs about 160 dogs for 80% power at p ≤ 0.05; a gap of 11 points needs about 90
(normal approximation).

### Next discriminating test

Run this harness's rule, unchanged, on a second within-dog playback table where each dog hears dog
and human vocalizations after a run of noise. Use about 160 dogs, and record which recording each
trial used. No such table was found by [T-19](2026-12-21-dog-source-audit.md).

### Deviations

- The self-check and the exploratory checks were added after scoring.
- The plan expected an interval about ±0.1 wide; it was ±0.12.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: B01. Parents:
  [PR #10](https://github.com/lazarevtill/pets2human/pull/10) (S30 rival) and
  [PR #19](https://github.com/lazarevtill/pets2human/pull/19) (S51 audit). Plan commit
  `74e047b`. Harness commit `6101b91`. PR: [#62](https://github.com/lazarevtill/pets2human/pull/62).
- Track owner / data steward / analyst / checker: @lazarevtill is accountable. One Claude Code
  (Opus 5.5) agent did the track owner, data steward, analyst and first-check roles in sequence.
  An independent checker agent replays the PR afterwards. Same model family, so blind spots may
  be shared.
- Output from each role: steward, the source table, digests, licence and pairing rule above;
  analyst, the harness, its tests and the scored output; first check, the self-check script and
  output. Unresolved: the independent replay.
- Independent replay or self-check: self-check only so far (second pairing route, exact p).
  A replay of one published table, not a replication on new dogs.
- Links: [log](../../LOG.md), [sources](../../SOURCES.md),
  [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: no discovery
  changed; qualifies a published claim for these recordings.
