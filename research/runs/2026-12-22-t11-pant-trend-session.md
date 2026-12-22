# Run: do pants rise over a play session while voiced sounds do not?

- Status: **proposed** (frozen plan; nothing scored)
- Species and scope: dogs; S02 only; 17 young dogs playing with their caregiver in one laboratory
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) is track owner's agent, data steward and analyst; checker pending
- Repository commit, runtime version, date, command: plan written on `49cad9a` (origin/main),
  2026-12-22; Python 3.13 with numpy; command fixed in [Reproduce](#reproduce) after the code commit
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

To be filled after the code commit.

## Results

Not scored.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-11; parent
  [PR #11](https://github.com/lazarevtill/pets2human/pull/11); plan commit and PR added after publication
- Track owner / data steward / analyst / checker: @lazarevtill owns the track; Claude Code (Opus 5.5)
  for @lazarevtill is owner's agent, data steward and analyst; checker pending
- Output from each role and unresolved responsibility: plan only; independent check unassigned
- Independent replay or self-check; separate fresh-data replication if any: none yet
- Links to contribution log, source-use row and proposed discovery impact: added with the result
