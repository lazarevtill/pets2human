# Run: do CatMeows editing batches line up with situation?

- Status: **inconclusive** under the frozen rule (plan `c2bc9f0`, code `e6e72f1`, scored once): batch carries
  no more situation information within homes than the block structure gives by chance (p = 0.55), but the effect
  size is V = 0.41, above the 0.3 cutoff. See [Results](#results--2026-12-22)
- Species and scope: cats; a technical audit of how the CatMeows 1.0.2 clips were packaged, for the
  [C01](2026-12-21-c01-household-handle-control.md) track and the T-9 identity runs. It asks about files, not about cats
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) is track
  owner, data steward and analyst. Checker: a second Claude agent (Opus 5.5) checked head `76fe66f` on 2026-12-22, not blind (it read the PR): pass with
  minor issues (see [Handoffs](#handoffs-and-track-record))
- Repository commit, runtime version, date, command: base `49cad9a`, code `e6e72f1`; Python 3.13.
  numpy 2.3.5, scipy 1.16.3 (`experiments/c01_requirements.txt`); 2026-12-22;
  `python -I experiments/c01_batch_audit.py DATASET_ZIP WAV_DIR`. [Output](2026-12-22-c01-archive-batch-confound.json),
  SHA-256 `29f95ce03412b500247aaa732cd06cd1a691f8821938b8204f28b175d6e3187a`
- Dataset source, pinned version and permitted use: S03 CatMeows 1.0.2, `dataset.zip`
  (MD5 `b5fa911bcd6514e39dfef6876f747df4`), CC BY-NC 4.0, non-commercial research with credit
- Creator, collection and annotation credits, source and terms links, changes and applicable notices: Luca Andrea
  Ludovico, Giorgio Presti, Simona Cannas, Monica Battini and Silvana Mattiello,
  [CatMeows 1.0.2](https://doi.org/10.5281/zenodo.4008297), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/);
  see [S03](../../SOURCES.md#s03-catmeows). Changes: zip entry dates, WAV chunk lists and two level measures reduced to counts
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: the 439 clips
  admitted by C01 (`c01_handle_control.admit`). Read zip metadata and WAV headers, measure two levels per clip,
  cross-tabulate with situation. Non-commercial. No new recordings or animal contact. Only aggregate counts
  and statistics are published: no file names, cat or owner codes, per-file rows or timestamps linked to cats
- Documented basis for each step and any unresolved gap: the archive's CC BY-NC 4.0 covers this non-commercial
  analysis with credit, as for C01, T-8 and T-9. No gap
- Labels and meaning: situation (brushing, isolation in an unfamiliar room, waiting for food) is the recording
  situation coded in the file name; it is not a vocal event, a recipient behavior or an intent. Home is the
  majority owner code of each cat, as in C01. Session is the first digit of the clip number. Batch is metadata
  about packaging, defined below

## Plan

**Question.** C01 found that the 0.4 s non-vocal handles of each clip predict situation in unseen homes about as
well as the meow does (macro-F1 0.394 against 0.376). One explanation is acoustic: the rooms differ. Another is
editorial: the clips were cut and exported in batches, and if each batch held mostly one situation, any batch
difference in gain, trimming or file format would carry the situation label into the background. Do the
editing batches recorded in the archive line up with situation within homes?

**Claim under test.** *Within homes, CatMeows editing batches carry information about situation beyond what
the cat × situation × session structure of the recordings gives by chance.*

**Batch, frozen before any cross-tabulation with labels.** Batch = (date cluster, chunk layout).

- *Date cluster.* The calendar date of each clip's zip modification time (the DOS date and time stored in the
  `dataset.zip` entry, local time as written by the archiver). Then, while a cluster holds fewer than 5 admitted
  clips and more than one cluster exists: take the smallest cluster (tie: the earliest), merge it into the
  nearest other cluster in days between their closest dates (tie: the larger cluster, then the earlier).
- *Chunk layout.* The ordered tuple of RIFF chunk IDs in the extracted WAV, read from offset 12 with each chunk
  advanced by 8 + size + pad byte. A chunk whose declared size runs past the end of the file adds `TRUNC`; 1 to 7
  stray bytes after the last chunk add `TAIL`.
- Each extracted WAV must match its zip entry (CRC-32) and the admitted set must match the zip entry names.

**Eligibility.** The 439 admitted clips; homes, cats, sessions and blocks as in C01 (101 cat × situation ×
session blocks in 11 homes).

**Primary statistic.** Conditional mutual information I(batch; situation | home) in bits, plug-in estimate,
homes weighted by clip count.

**Null and p-value.** Permute situation labels among cat × situation × session blocks within homes
(`c01_handle_control.shuffled_blocks`), 10,000 draws, seed 20261221.
p = (1 + number of null values ≥ observed) / 10,001. The null keeps the number of clips per block, the
set of situations in each home and any batch structure tied to cats or sessions.

**Effect size.** Home-weighted mean Cramér's V of batch × situation, over homes with at least 2 situations
(weight = clips in the home; empty rows and columns dropped; V = 0 in a home with only one batch). Reported with
a home bootstrap 95% interval (10,000 draws of the eligible homes, seed 20261221) and the null mean of V from the
primary permutation, since V is biased upward in small homes.

**Decision rule and falsifier, fixed now.**

| Result | Verdict |
| --- | --- |
| p > 0.05 and V < 0.3 | **Not a situation confound** (claim contradicted) |
| p ≤ 0.05 and V ≥ 0.5 | **Confound**: control batch in every C01 or T-9 rerun (claim supported within scope) |
| Otherwise | Inconclusive |
| Fewer than 2 batches | Not a confound: nothing to line up |

**Also reported, whatever they show.**

1. *(a) Session too.* I(batch; situation | home, session), with the block permutation run within home × session
   strata, 10,000 draws.
2. *(b) Do batches differ in level within a situation?* Two measures per clip: handle peak level
   (`c01_handle_control.peak_db` over the outer 0.4 s at each end) and onset offset (start time of the first
   25 ms frame whose energy is within 20 dB of the clip's peak frame, minus the documented 0.5 s). For each
   measure, statistic = sum over situations of the Kruskal–Wallis H across batches. The unit is the block: each
   block takes the majority batch of its clips (tie: the first batch in sorted order), and the null permutes these
   block batches among blocks within home × situation strata, 10,000 draws. The number of clips whose own batch
   differs from their block's batch is reported.
3. *(c) Do archive times follow session order?* Within each cat, Spearman correlation between zip time and session
   digit (cats where both vary). Mean over cats, count of positive and negative cats, cat bootstrap 95% interval
   (10,000 draws). Situation is not used.
4. Batch counts, the pooled batch × situation table, and per numbered home: clips, situations, batches, V and its
   share of the CMI. Homes are numbered by size as in C01.

**Rival explanations.** (1) Zip dates may record when files were copied for release, not when they were edited;
then dates measure nothing about editing, and a null result says little. Check (c) and the number of dates speak
to this. (2) Dates may follow recording days. If a home recorded one situation per day, batch lines up with
situation for a reason that is about scheduling, not editing; it is still a confound for C01's background arm.
(3) Chunk layouts may come from the recorder or editor version rather than from batches of work. (4) A home with
one or two situations can only show a small or no association; the eligible homes and their sizes are reported.
(5) With 101 blocks the block null is coarse, so a modest association may not reach p ≤ 0.05 (an inconclusive
verdict, not a negative one).

**Data already inspected (honest list).** The editor who proposed this test had seen the overall date histogram
and chunk counts. Before writing this plan I checked, without situation labels: the zip MD5; that the zip has 440
WAV entries in one folder, each with an extra field; that all 439 admitted clips are in it; the sorted sizes of the
15 calendar dates (1, 3, 3, 4, 4, 7, 7, 10, 11, 20, 20, 34, 48, 94, 173 clips; five dates under 5 clips, so about
10 date clusters); and the three chunk layouts (`fmt `,`PAD `,`data`: 370; `fmt `,`data`: 49;
`fmt `,`smpl`,`inst`,`PAD `,`data`: 20), with no truncated or trailing bytes. C01's published per-home situation
counts are public. I have not cross-tabulated dates, layouts or levels with situation, home, cat or session, and
have not looked at which dates hold which clips.

**Stop rule.** Score once after the code commit. No change to the batch definition, merge threshold, statistic or
decision rule after seeing results; anything added later is labelled exploratory. No model fitting, no new
recordings, no contact with anyone.

## Results · 2026-12-22

**Inconclusive under the frozen rule.** Within homes, the editing batches carry 0.225 bits of information about
situation. Randomly reassigning situations to whole cat × situation × session blocks gives 0.232 on average
(95th percentile 0.307), so p = 0.55: no excess association. The effect size is a home-weighted Cramér's V of 0.41
(home bootstrap 0.22 to 0.59), above the 0.3 cutoff for "not a confound" and below the 0.5 cutoff for "confound".
Only the effect size kept the verdict from "not a confound".

| Measure | Observed | Block null | p |
| --- | --- | --- | --- |
| Primary: I(batch; situation \| home), bits | 0.2248 | mean 0.2323, 95th 0.3072 | 0.551 |
| Home-weighted Cramér's V, 10 homes with ≥ 2 situations | 0.406 (0.22 to 0.59) | mean 0.413 | – |
| (a) I(batch; situation \| home, session), bits | 0.1579 | mean 0.1129 | **0.009** |
| (b) Handle peak level: Kruskal–Wallis H summed over situations | 150.6 | mean 143.4 | 0.34 |
| (b) Onset offset from 0.5 s: same statistic | 195.5 | mean 140.7 | **0.002** |
| (c) Spearman, zip time vs session digit within cats, 18 cats | mean 0.09 (−0.16 to 0.34) | – | 9 positive, 8 negative |

Situation entropy given home is 1.229 bits, so the batches carry about 18% of it, as random block assignment
would. 10,000 draws for each null, seed 20261221. The code gives each null and bootstrap its own stream,
`numpy.random.default_rng([20261221, k])`: k = 0 for the primary null (CMI and V), 1 for the V bootstrap,
2 for (a), 3 for (b) and 4 for (c). A replay with a single `default_rng(20261221)` would give different draws.

**Batches.** 439 clips, 21 cats, 11 homes and 101 blocks. The 15 calendar dates merged into 10 date clusters.
Each cluster has a single chunk layout, so the 10 batches are the 10 date clusters. The four earliest clusters
use `fmt `,`data` (49 clips). One cluster uses `fmt `,`smpl`,`inst`,`PAD `,`data` (20 clips), and the other five
`fmt `,`PAD `,`data` (370). Two batches hold only one situation: 7 food clips and those 20 isolation clips. The
largest batch has 61 brushing, 24 food and 92 isolation clips. Pooled counts per batch and the V and CMI share of
each numbered home are in the [output](2026-12-22-c01-archive-batch-confound.json). H01 holds 187 of 439 clips and
0.108 of the 0.225 bits.

**What the planned checks add.**

- *(a) Within the same home and session number, situations were batched apart more often than chance (p = 0.009).*
  The primary null lets situation labels move between sessions, and that null is already high. Read (a) as a
  hint that some sessions were edited one situation at a time. It is one of four secondary tests. It would pass
  a Bonferroni threshold of 0.0125, but that correction was not planned.
- *(b) Batches do not differ in handle peak level within a situation (p = 0.34), but they do differ in where the
  meow starts relative to the documented 0.5 s (p = 0.002).* This is consistent with the cut being placed
  differently in different batches, or with differences between the cats in each batch (see Limits). This test
  uses each block's majority batch; 29 clips (7%) are in another batch than their block.
- *(c) Archive times do not follow session order within cats.* The dates are not a proxy for recording sessions
  in order.

**Exploratory, decided after seeing the results.** The block null's mean V (0.41) is already above the 0.3
cutoff. Under the same null (seed stream [20261221, 0], 10,000 draws), V fell below 0.3 in 1.75% of draws
(minimum 0.240, 5th percentile 0.322), so with these home sizes the frozen rule was very unlikely to return
"not a confound", though not impossible. The cutoff was not checked against the null before freezing. These
figures come from [a replay of the primary null](../../experiments/c01_batch_check/null_v.py), added after
scoring at the checker's request; it reproduces the observed V 0.4064 and the null mean 0.4127. Read the observed V
as being at its chance level, not as a moderate association. The primary test and the effect size do not show
that batch lines up with situation across the whole home. Checks (a) and (b) suggest that editing differs
between batches and may follow situation inside sessions.

**Controls and self-check.** The null keeps clip counts per block, the situations in each home and any batch
structure tied to cats or sessions. A [second route](../../experiments/c01_batch_check/second_route.py), written by
the same agent after scoring, rebuilt the batches with its own date merge and chunk reader. It recomputed CMI with
scikit-learn and V with SciPy, and ran both block permutations with its own code and seed 7 (2,000 draws). It
matched the batch sizes, CMI 0.2248, V 0.4064 and (a) CMI 0.1579, with p = 0.544 and 0.0095. The synthetic tests
in `tests/test_c01_batch_audit.py` give V = 1, CMI = log2 3 and p < 0.01 when batch equals situation. They give
p = 1 and a detected level difference when batch follows session. They are software checks, not animal evidence.

**Limits.**

- The DOS dates in the zip are local times written by whoever built the archive. They may record export or
  copying rather than editing. The extra timestamp fields were not read.
- With 10 eligible homes and 101 blocks the null is coarse, and one home holds nearly half of the CMI (0.108 of
  0.225 bits).
- The onset difference may come from cats rather than editing. Within a home and situation, the null swaps
  batches between blocks of different cats, so a batch that holds one cat's clips also differs in that cat's
  meow onset.
- An onset earlier than 0.4 s would put the meow inside C01's handles. This audit did not test whether that
  happens more in some situations.
- Situation is the recording situation, not a meaning or intent. Nothing here concerns what cats communicate.

**Next discriminating test.** Score C01's handle arm separately on situation pairs that share a batch within a
home and session, and on pairs from different batches, with homes held out. If the handles separate situations only
across batches, editing explains C01's background result. If they also separate them within a batch, the room
explanation remains.

## Reproduce

DATASET_ZIP is CatMeows 1.0.2 `dataset.zip` (MD5 `b5fa911bcd6514e39dfef6876f747df4`); WAV_DIR is its
extracted `dataset` folder. Both stay outside Git.

```
pip install -r experiments/c01_requirements.txt
python -I experiments/c01_batch_audit.py DATASET_ZIP WAV_DIR > out.json      # one process, 1 to 3 minutes
python -I experiments/c01_batch_check/second_route.py DATASET_ZIP WAV_DIR     # self-check, about 1 minute
python -I experiments/c01_batch_check/null_v.py DATASET_ZIP WAV_DIR           # exploratory V null, about 1 minute
python -m unittest tests.test_c01_batch_audit
```

The output is deterministic: `out.json` should match the published JSON byte for byte.

## Sources and permission

CatMeows 1.0.2 ([S03](../../SOURCES.md#s03-catmeows)) by Luca Andrea Ludovico, Giorgio Presti, Simona Cannas,
Monica Battini and Silvana Mattiello, [Zenodo 10.5281/zenodo.4008297](https://doi.org/10.5281/zenodo.4008297), under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Dataset paper:
[Ludovico et al., 2021](https://doi.org/10.1007/978-3-030-67835-7_20). Used: `dataset.zip` (MD5 above), its entry
dates and CRCs, and the 439 clips C01 admits (one mis-coded duplicate dropped). Actions: local, non-commercial
reading of zip metadata, WAV chunk headers and two level measures per clip, reduced to aggregate counts and
statistics. Published: counts, statistics, numbered homes and original code. Not published: audio, file names, cat
or owner codes, dates, per-file rows or features. No new recordings, no animal contact. No gap.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan `c2bc9f0`, code `e6e72f1`;
  [PR #36](https://github.com/lazarevtill/pets2human/pull/36)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data steward and
  analyst; checker: a second Claude agent (Opus 5.5) checked head `76fe66f` on 2026-12-22, not blind (it read the PR): pass with
  minor issues
- Output from each role and unresolved responsibility: the steward verified the zip MD5, the CRCs and the admitted
  set. The analyst scored once and wrote the second route. The checker confirmed that the plan commit holds only
  the run record and that the Plan section is unchanged after scoring, found no private data in the diff, and
  matched every reported number to the JSON. It found four minor issues, fixed in a cleanup on 2026-12-22: the
  exploratory V claim was too strong (now the 1.75% figure above), the onset result (b) was read causally (now
  hedged), the DISCOVERY_REVIEWS row placed (b) "within sessions" (reworded), and the per-test seed streams were
  not stated (now stated). No result, plan text or verdict changed
- Independent replay or self-check: the same agent's second route, plus the checker's rerun of head `76fe66f`: the
  audit gave byte-identical JSON (SHA-256 above, about 3 minutes wall time), the second route matched, all 21
  test modules passed and the link checker found 0 broken links. The checker also recomputed the V null (1.75%
  of draws below 0.3), reproduced in the cleanup by `null_v.py`. The checker was not blind and no new data were
  used
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md): no discovery
  changed
