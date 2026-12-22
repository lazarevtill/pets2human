# Run: do pants rise over a play session while voiced sounds do not?

- Status: **inconclusive about a rise**. The test missed its prespecified support criterion.
  The frozen rule called this “contradicted at this scale” (plan frozen in `15afc9e`, code in
  `8dc0776`, scored once).
- Species and scope: dogs; S02 only; 17 young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) is track owner's agent, data steward and analyst; a second Claude agent (Opus 5.5) checked
  the head on 2026-12-22, not blind (see [Handoffs](#handoffs-and-track-record))
- Repository commit, runtime version, date, command: plan written on `49cad9a` (origin/main),
  2026-12-22; Python 3.13 with numpy; command fixed in [Reproduce](#reproduce) after the code commit.
  Scored with code commit `8dc0776`, Python 3.13, numpy 2.3.5 (scipy 1.16.3 for one test only)
- Dataset source, pinned version and permitted use: S02, Cuaya et al. 2026,
  [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (analysis and adaptation with credit)
- Creator, collection and annotation credits, source and terms links, changes and applicable notices:
  see [S02 in the source ledger](../../SOURCES.md#s02-dog-play-pant). Changes: interval times are
  reduced to per-block shares and rates, then to rank correlations and aggregates
- Exact input subset, intended actions, commercial status, consent and limits on public outputs:
  `04 Annotations.zip` (both layers) and `05 Metadata.csv` only. No audio or video is fetched or read.
  Non-commercial research. The source reports caregiver consent for sharing and reuse. Only
  aggregates are published: no file names, dog codes or names, dates, per-session rows or per-block values
- Documented basis for each step and any unresolved gap: CC BY 4.0 covers reading, reducing and
  publishing derived aggregates with credit. No gap
- Labels and meaning: annotated vocal *events* and human sound intervals; time since the start of a
  published session. Nothing here is a situation label, an inferred intent or a translation

## Plan

**Question.** Within a dog–human play session, does the share of time a dog spends panting rise
with elapsed time, while its voiced sounds (growls, grunts, barks/yelps, moans, whines) do not
rise as much?

**Claim under test (the exertion reading).** Panting during play tracks respiratory or heat load,
which builds up with continued play, while voiced sounds track something else. If so, pant time
should rise across a session and rise more than voiced sounds. The data paper itself names this
possibility as a limitation: panting "may reflect increased respiratory demand rather than a
communicative function". A shared rise of pants and voiced sounds instead fits rising arousal or a
recording or annotation change that affects all dog sounds.

**Why it matters for a translator.** If pant time is mostly a running exertion meter, a pant cannot be
read as a message without first removing time in play; a classifier that uses pants would partly
learn the clock.

**Rival explanations and how they show**

| Explanation | Pant trend | Voiced trend | Human trend | Check |
| --- | --- | --- | --- | --- |
| Exertion or heat builds up | up | flat | any | primary difference |
| Arousal builds up | up | up | any | difference near 0 |
| Caregivers talk more, toys come later (protocol) | follows human | follows human | up | Human trend, reported as a live rival if same sign as pants |
| Annotators label less late in long files | down | down | down | difference cancels a shared drop; truncation rule; first layer |
| Dog moves away from the microphone | down | down | flat | difference cancels a shared drop |
| Session edges were cut by the authors to continuous play | unclear | unclear | unclear | first 60 s dropped; stated as a limit |

**Source and files.** S02 as above. Checks before reading (the same files as earlier S02 runs):
`04 Annotations.zip` MD5 `d6905fd9a6db21afa96b91a3d58a311d`, SHA-256
`01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5`; `05 Metadata.csv` MD5
`21081dc58e2d158512462b768ec0b2e7`, SHA-256
`20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e`. The script stops if either differs.

**Labels.** Main analysis: the second, expert-reviewed layer (`text` column). Pant = `Pant`. Voiced =
`Growl`, `Grunt`, `Bark/yelp`, `Moan`, `Whine`. Human = `Human`. Not counted in any measure:
`Cough/woof`, `Other`, `Sneeze`, `Shake`. First layer (sensitivity): letters E = Pant; A, H, C, D, B =
Growl, Grunt, Bark/yelp, Moan, Whine; L = Human, as in the [B01 code](../../experiments/b01_human_response.py).

**Session end.** A session ends at its metadata duration, except when the last label of any kind
in the analysed layer ends more than 60 s before that duration. Then the session ends at that last
label: the annotator stopped there. In the reviewed layer one table is known to stop 142 s early
([PR #16](https://github.com/lazarevtill/pets2human/pull/16), [PR #25](https://github.com/lazarevtill/pets2human/pull/25)).
The script counts and reports every table this rule cuts, per layer.

**Blocks.** Drop the first 60 s of each session: the protocol starts quietly, and caregivers may add
talk after about one minute and toys after one to two minutes. Cut the rest, from 60 s to the session
end, into 30 s blocks. A final partial block is kept if it lasts at least half a block (15 s), and
dropped otherwise. Per block:

- *pant occupancy*: seconds inside the union of Pant intervals, divided by the block length;
- *voiced onset rate*: number of voiced sounds whose onset falls inside the block, divided by the block
  length in seconds;
- *human vocal share*: seconds inside the union of Human intervals, divided by the block length.

**Eligibility.** All 30 sessions of 17 dogs from 11 recording dates are read. A session with fewer than
three blocks is dropped. By duration alone, 25 sessions qualify at 30 s blocks, covering all 17 dogs
and 11 dates.

**Per session.** Kendall tau-b of each measure against block index (1, 2, …). Block index has no ties,
so tau-b = (concordant − discordant) / sqrt(pairs × (pairs − pairs tied on the measure)). If a measure
is the same in every block of a session (for example no voiced sound at all), its tau is set to 0, no
trend; the script counts these cases per measure.

**Per dog.** The mean over that dog's eligible sessions. The dog is the unit of inference; sessions are
never pooled across dogs. Each dog was recorded on one date only.

**Grouping and split.** Nothing is fitted or tuned, so there is no training part. All eligible dogs
enter the test. Uncertainty respects recording dates: the interval resamples whole dates, with all of a
date's dogs together. No dog appears on more than one date.

**Primary metric.** The mean over dogs of (pant tau − voiced tau).

- *Test*: exact two-sided sign-flip test over dogs: all 2ⁿ sign patterns of the per-dog values when
  n ≤ 16; otherwise 100,000 random patterns from `numpy.random.default_rng(20261221)`, with
  p = (1 + count of |flipped mean| ≥ |observed mean|) / (1 + 100,000). With 17 dogs, the random version runs.
- *95% interval*: 2.5th and 97.5th percentiles of the dog mean over 10,000 resamples of recording dates
  with replacement (`random.Random(20261221)`, the B01 `interval` function).

**Also reported with the same test and interval**, whatever they show:

1. pant tau alone (part of the decision rule);
2. voiced tau alone;
3. human vocal share tau (covariate; rival check below);
4. sensitivity A: the first annotation layer, every rule unchanged;
5. sensitivity B: 20 s blocks (final partial block kept from 10 s);
6. the 12 dogs on the seven dates that earlier S02 runs reserved (dates sorted, shuffled with
   `random.Random(20261221)`, last seven), because the other five dogs were explored in those runs;
7. counts: sessions, dogs and dates used, blocks, tables cut by the session-end rule, constant
   series per measure.

**Decision rule** (main analysis, reviewed layer, 30 s blocks):

- *Supported within scope*: the pant tau interval lies above 0, and the difference interval lies above 0
  with sign-flip p ≤ 0.05.
- *Contradicted at this scale (falsifier)*: the pant tau interval does not lie above 0 (it includes 0 or
  lies below it), or the upper end of the difference interval is ≤ 0.
- *Inconclusive*: anything else.
- *Human rival*: if the mean human tau has the same sign as the mean pant tau, the human trend is
  reported as a live rival next to any verdict, with a note whether its interval excludes 0.
  A supported verdict then reads "pants rise, but talk and toys rise with them".

Clarification written before scoring: the editor's rule said "fails if the pant tau interval includes
0"; an interval wholly below 0 is also counted as failing, because falling pants contradict the
exertion reading more strongly than flat ones.

Sensitivities A and B and the reserved-date subset do not change the verdict. They are reported as
agreeing or not with the main result.

**Multiplicity.** One primary test. The other rows are descriptive and uncorrected.

**Seed and budget.** Seed 20261221 everywhere. No model, no audio; seconds of CPU, one process.

**Stop rule.** Score once, after the code commit. If a checksum differs or fewer than 8 dogs qualify,
stop and report without a verdict. No measure, block length, offset or label set is changed after
seeing any trend; anything added later is labelled exploratory.

**Data already inspected before freezing**

- Metadata: 30 sessions, 17 dogs, 11 dates; 1–3 sessions per dog (7, 7 and 3 dogs); durations 34–613 s
  (median 203 s); every table marked as annotated; no dog on more than one date.
- Label vocabularies of both layers, and which tables the session-end rule cuts (one reviewed table;
  no first-layer table). Eligible counts from durations: 25 sessions, 17 dogs and 11 dates at 30 s blocks;
  27 sessions at 20 s; 12 dogs on the reserved dates.
- The data paper's protocol text: a quiet start, vocal encouragement after about one minute and toys
  after one to two minutes if needed; sessions are segments cut to continuous play; the authors' note on
  exertion.
- Earlier runs on the same tables (PRs #3, #7, #11, #13, #16, #22, #25, and open PRs #27, #39, #40)
  inspected label counts, bout and silence durations, layer agreement and B01 timing in the explored
  dogs. None reports pant, voiced or human time against elapsed session time, and none was used to
  choose this design. The analyst has computed no per-block measure on any dog.

**Independence from existing work.** T-11's earlier tests asked whether timing or sound type predicts
the next sound ([PR #11](https://github.com/lazarevtill/pets2human/pull/11)) or movement
([PR #22](https://github.com/lazarevtill/pets2human/pull/22)). This one asks about slow change over the
whole session, a rival those tests controlled for (S1 in PR #11) but never measured.

## Reproduce

`DIR` holds `04 Annotations.zip` saved as `04` and `05 Metadata.csv` saved as `05`, from the Zenodo
record above (the script checks their MD5). From the repository root at `8dc0776` or later:

```sh
python -m pip install -r experiments/t11_pant_trend_requirements.txt
python -m experiments.t11_pant_trend DIR > research/runs/2026-12-22-t11-pant-trend-session.json
python -m unittest tests.test_t11_pant_trend   # synthetic checks; one compares tau-b with scipy if installed
```

The scored run used the same entry point through `python -I -c` with the repository root on the path:
about 11 s wall time as reported by the author (not timed by a committed command; the checker's and a
2026-12-22 cleanup replay took about 2.5 s and 5 s), one process, no audio. Output:
[2026-12-22-t11-pant-trend-session.json](2026-12-22-t11-pant-trend-session.json), SHA-256
`23fdec13e0e72a0be5a8cf776ddc45eea5c31629452c314bfa0d75fb126d4a1c`. It holds counts, dog means,
intervals, p values and how many dogs lie above or below 0; no file names, dog codes, dates or
per-session values.

## Results (2026-12-22)

*Synthetic validation* (separate from the animal result): nine tests pass. They cover the block edges
and the half-block rule, the session-end rule, tau-b against `scipy.stats.kendalltau` on 200 tied
series, exact and drawn sign-flip p values, the decision rule on planted trends (rising pants alone:
supported; pants and voiced rising together: contradicted), the stop for too few dogs, the reserved
dates and the loader on a made-up release.

**Main analysis** (reviewed layer, 30 s blocks): 25 sessions and 182 blocks from all 17 dogs and
11 dates. Five short sessions had fewer than three blocks. The session-end rule cut one table, as
expected. In 9 of the 25 sessions the voiced rate was the same in every block, so its tau was 0.

| Kendall tau-b against block, mean over dogs | Mean | 95% interval (dates resampled) | Sign-flip p | Dogs above / below 0 |
| --- | --- | --- | --- | --- |
| Pant occupancy | −0.038 | −0.240 to +0.167 | 0.70 | 8 / 8 |
| Voiced onset rate | −0.177 | −0.262 to −0.108 | 0.004 | 2 / 11 |
| **Pant minus voiced (primary)** | **+0.139** | **−0.113 to +0.409** | **0.27** | 9 / 6 |
| Human vocal share (covariate) | +0.032 | −0.173 to +0.207 | 0.74 | 9 / 8 |

**Frozen rule.** The test missed its prespecified support criterion because the pant interval
includes 0. The rule labels this outcome “contradicted at this scale”. The difference interval also
includes 0. The human trend has the opposite sign to the pant trend, so the rule does not flag it
as a live rival. Both point estimates are close to 0.

**Scientific interpretation after [review](https://github.com/lazarevtill/pets2human/pull/46#issuecomment-7940318544).**
The evidence is inconclusive about a rise. A positive trend remains compatible with both intervals,
up to +0.167 for pant tau and +0.409 for pant minus voiced. Both intervals also allow a decline.
No equivalence margin was specified. The frozen rule, scores and thresholds are unchanged.

**Sensitivities**, each with the same rule (none changes the verdict):

| Analysis | Sessions / dogs / dates | Pant | Voiced | Pant minus voiced | Human |
| --- | --- | --- | --- | --- | --- |
| First layer, 30 s | 26 / 17 / 11 | +0.056 (−0.089 to +0.169), p 0.44 | −0.202 (−0.302 to −0.065), p 0.012 | +0.258 (+0.025 to +0.430), p 0.018 | −0.044 (−0.186 to +0.089), p 0.57 |
| Reviewed, 20 s | 27 / 17 / 11 | −0.018 (−0.177 to +0.154), p 0.81 | −0.091 (−0.165 to −0.043), p 0.14 | +0.072 (−0.109 to +0.285), p 0.51 | +0.052 (−0.066 to +0.167), p 0.45 |
| Reserved dates only, 30 s | 18 / 12 / 7 | −0.024 (−0.268 to +0.255), p 0.85 | −0.185 (−0.312 to −0.100), p 0.035 | +0.161 (−0.141 to +0.566), p 0.34 | −0.002 (−0.235 to +0.207), p 0.99 |

In every analysis the pant interval includes 0. In the first layer the difference interval lies above 0
(p = 0.018), with a larger contribution from the negative voiced estimate than from the positive
pant estimate. The frozen rule also needed the pant interval above 0.

**Also-reported observation, not a test of the claim: voiced sounds became rarer.** The voiced tau was
negative in all four analyses, with intervals below 0 and sign-flip p from 0.004 to 0.14 (uncorrected).
Only 2 of 17 dogs had a rising voiced rate in the main analysis. This was not the planned question,
so it is a candidate for a new frozen test, not a finding. The interval for the human vocal share includes
both rises and falls, leaving changes in caregiver talk unresolved.

**Self-check (same agent, not independent).** Scoring again gave byte-identical output. A separate
script, which reads the tables itself, measures occupancy on a 10 ms grid and uses
`scipy.stats.kendalltau`, reproduced the dog means for pant (−0.0376), voiced (−0.1771) and the
difference (+0.1394) to four decimals. Human share differed slightly: 0.0308 on a 10 ms grid and
0.0321 on a 1 ms grid, compared with 0.0324. The grid rounds the edges of short human sounds;
no block pair in the harness differed only by floating-point noise.

**Controls and remaining rivals**

- *Arousal rising for all sounds*: the voiced rate tended to fall. The pant trend is uncertain.
- *Caregiver talk and toys (protocol)*: the human trend is uncertain. Toy timing is unannotated.
- *Annotators labelling less late in a file*: the one early-stopping table was cut. A decline in
  labelling across the board or for short voiced sounds remains possible.
- *Segment selection*: the authors cut sessions to continuous play. If they started segments at bursts
  of voiced play, voiced sounds would fall within segments for that reason alone. Untested.

**Limits**

- Sessions are short: after the first minute, 3 to 18 blocks (mean 7.3). Exertion that builds over
  longer play, or carries over from earlier play before a segment starts, is not tested.
- Occupancy is labelled bout time. The [data paper](https://www.nature.com/articles/s41597-026-09095-x)
  says almost all pants were annotated as bouts, not breaths (also noted in
  [PR #11](https://github.com/lazarevtill/pets2human/pull/11)), so faster or deeper breathing inside bouts
  is invisible here.
- With 11 dates, the percentile date-resample interval looks narrower than the sign-flip test: for voiced
  sounds at 20 s it excludes 0 while p = 0.14. A wider interval would still include 0 for pants, so the
  verdict stands. The +0.17 bound would loosen.
- Setting tau to 0 for constant series pulls the voiced mean toward 0.
- One laboratory, 17 young dogs, one annotation team whose reviewed layer corrects the first.
  Room temperature and the dogs' condition are unknown.
- Pant and voiced are annotated sound events. Nothing here shows what a dog means or feels.

**Conclusion.** In S02's short play segments, whether pant time rises with elapsed time or rises
more than voiced sounds remains unresolved. Exertion was unmeasured. Voiced sounds tended to become
rarer in a descriptive comparison whose cause is open.

**One next discriminating test.** Freeze a test of the voiced decline across sessions: in the dogs with
two or three same-day sessions, does a later session start with a lower voiced rate than the end of the
earlier one (a state that carries over), or does it start high again (segment selection or a new
game)? Session order should be confirmed from the authors' tables before scoring. This uses the same
dogs, so it would sort out rivals rather than replicate the result.

**Sources and permission.** S02: Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa
Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and Claus Lamm,
[Dog play pant](https://doi.org/10.5281/zenodo.23806945), Zenodo release of 2026-10-30, with the
[data paper](https://www.nature.com/articles/s41597-026-09095-x). Recorded at BARKS Lab, Eötvös Loránd
University, Budapest. The metadata credits Louisa Pillwax, Csenge Reisinger and Liene Kruskopa for
annotation and Paula Pérez-Fraga for review. Terms: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
which allows analysis, adaptation and sharing with credit and a notice of changes; the source reports
caregiver consent for sharing and reuse. Subset: `04 Annotations.zip` (both layers) and `05 Metadata.csv`,
checked by checksum, read locally. No audio, video or other file was fetched for this run. The paper
was read only for its protocol. Changes: interval times were reduced to per-block shares and rates, rank
correlations and aggregates. Published here: code, synthetic tests and aggregate numbers. Not
published: the tables, file names, dog codes or names, dates, per-session or per-block values. The
source keeps its own license; the project's MIT license covers only original code and text. No gap
found.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-11; parent
  [PR #11](https://github.com/lazarevtill/pets2human/pull/11); plan `15afc9e`, code `8dc0776`;
  [PR #46](https://github.com/lazarevtill/pets2human/pull/46)
- Track owner / data steward / analyst / checker: @lazarevtill owns the track; Claude Code (Opus 5.5)
  for @lazarevtill was owner's agent, data steward and analyst (one agent in all three roles);
  checker: a second Claude agent (Opus 5.5) checked head `fb65859` on 2026-12-22, not blind (it read
  the PR). Pass with minor issues
- Output from each role and unresolved responsibility: steward checked files, terms, label vocabularies
  and eligible counts before the plan; analyst wrote the harness and tests, scored once and wrote this
  record. Checker: confirmed the commit order and that the plan text was unchanged after scoring, scanned
  the diff for private data, compared the code with the plan, reran the scoring and the tests, and wrote its
  own scorer. Unresolved: a blind replay from the plan alone by another person or agent
- Independent replay or self-check; separate fresh-data replication if any: the author's self-check
  (replay and a second implementation, above). The checker's replay through the documented command was
  byte-identical to the committed JSON (SHA-256 above). Its own scorer (own reader, 1 ms grid,
  `scipy.stats.kendalltau`) reproduced 25 sessions, 182 blocks, 17 dogs, 11 dates, the one cut table and
  the dog means for pant (−0.0376), voiced (−0.1771), human (0.0324) and the difference (+0.1394). It found
  every reported number consistent with the JSON and the verdict consistent with the frozen rule. All 21
  test modules and the link check passed. Not checked by it: the PR #11 bout statement and the author's
  wall time. Its two minor issues were fixed in a cleanup on 2026-12-22, without rescoring: the LOG row
  said voiced sounds "fell" and now says they tended to fall, an unplanned observation; and the
  reserved-date test used 9 dates and now uses 11. The cleanup also replayed the scoring
  (byte-identical), sourced the bout statement to the data paper and labelled the wall time as the
  author's. No fresh-data replication
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md):
  no discovery changed; the exertion reading of pant time is set aside at this scale
