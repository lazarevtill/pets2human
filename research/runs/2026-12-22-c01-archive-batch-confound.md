# Run: do CatMeows editing batches line up with situation?

- Status: **proposed** (plan frozen in this commit; nothing scored)
- Species and scope: cats; a technical audit of how the CatMeows 1.0.2 clips were packaged, for the
  [C01](2026-12-21-c01-household-handle-control.md) track and the T-9 identity runs. It asks about files, not about cats
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) is track
  owner, data steward and analyst. Checker pending
- Repository commit, runtime version, date, command: base `49cad9a`; Python 3.13 with numpy and scipy
  (`experiments/c01_requirements.txt`); 2026-12-22; command fixed with the code commit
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: C01; parent
  [PR #1](https://github.com/lazarevtill/pets2human/pull/1); plan commit and PR recorded after push
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as owner, data steward and
  analyst; checker pending
- Output from each role and unresolved responsibility: plan only
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with the result
