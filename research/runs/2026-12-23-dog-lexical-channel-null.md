# Run: canineLexical · do the strongest Causality Strength links between dog "words" and activities survive holding out channels and accounts?

- Status: **contradicted within scope by the frozen rule on the frozen split; weak**
  ([results](#results-2026-12-23)). The 35 strongest pooled CS links, picked on half of the
  channels and accounts, gave within-channel CS 0.002 (−0.009 to 0.010) on the other half, under
  the 0.02 bar. The verdict depends on the split draw. On 20 other split salts (exploratory, after
  the independent check) the same rule gives contradicted 5 times and inconclusive 15 times, never
  supported. On every draw the pooled link shrank, from 0.11–0.17 to 0.007–0.061, and the
  within-channel upper bound stayed below 0.07, the smallest CS the paper treats as a link. See
  [changes after independent check](#changes-after-independent-check--2026-12-23). Plan frozen in `b61c453` before any count; harness and
  tests in `0ca1e1c` before any scoring; scored once
- Species and scope: dogs; the released canineLexical text annotations only (no audio, no video).
  "Words" are model-derived vocal unit strings. "Activities" are video-model predictions. Nothing
  here concerns meaning, intent or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check, in sequence. A separately
  started checker agent replayed `6f9e473` ([comment](https://github.com/lazarevtill/pets2human/pull/86#issuecomment-7977805673))
- Repository commit, runtime version, date, command: branched from `9c9343b`; scored at `0ca1e1c`
  with Python 3.13.13 and numpy 2.4.6 on 2026-12-23 (261 s on a shared machine). Command in
  [Reproduce](#reproduce)
- Outputs: [scored run](2026-12-23-dog-lexical-channel-null.json), SHA-256
  `493f7ec193d1b2032b98375d24b549d6912b068a972beabdc93f209ce3a9e7d1`;
  [exploratory checks](2026-12-23-dog-lexical-channel-null-exploratory.json), SHA-256
  `cd184bb5d9bbaaacea818044a60d7d5fa6cf4a100dc10f903489ae092bf550a0`;
  [checks after the independent check](2026-12-23-dog-lexical-channel-null-after-check.json), SHA-256
  `9d3fc45d318b3ae696305ac2530d91ac1d8b11303cb4b75d835c952219b9a8da`
- Track: **T-86** (new track; [PR #86](https://github.com/lazarevtill/pets2human/pull/86)). Parent claim: Wang, Li,
  Zhang, Wu and Zhu (2024), [Phonetic and Lexical Discovery of Canine Vocalization](https://aclanthology.org/2024.findings-emnlp.816),
  Findings of EMNLP 2024. Related grouping work: T-6 ([PR #6](https://github.com/lazarevtill/pets2human/pull/6)),
  T-65 ([PR #65](https://github.com/lazarevtill/pets2human/pull/65), [PR #83](https://github.com/lazarevtill/pets2human/pull/83))

## Question

The paper discovers dog "words" in web videos and links each to an activity with a
Causality Strength (CS). It reports that 87.1% of its top 35 words had plausible activity
profiles. The counts pool sentences from more than 1,300 YouTube uploaders. A channel's dog may
have its own sound units and be filmed doing its own things. Pooled links can then reflect who
filmed, not what goes with the sound.

**In the released canineLexical data, do the dog words with the strongest activity links keep a
positive link on channels not used to pick them, once each channel's own activity base rate is
removed?** No model is trained or tuned. CS is a count statistic.

## Claim under test and competing explanations

| Explanation | Pooled CS on held-out channels (E) | Within-channel CS on E |
| --- | --- | --- |
| Word-specific links that hold inside channels and transfer | stays positive | stays positive, near the pooled value (R near 1) |
| Channel composition: words and activities both track the channel | positive | near 0 (R near 0) |
| Selection noise (winner's curse on S) | falls toward 0 | falls toward 0 |
| Mixed | positive | positive but well below pooled |

## Data, version and terms

[canineLexical data](https://huggingface.co/datasets/ArlingtonCL2/canine-lexical-data) by Theron S.
Wang, Xingyuan Li, Chunhao Zhang, Mengyue Wu and Kenny Q. Zhu (ArlingtonCL2), Hugging Face
revision `5ed2fb99fa8caf3f88bea519fec8435aeff22537`. Fetched 2026-12-23 into a new local cache
folder outside Git. Each file was checked against the pinned listing (LFS SHA-256 or git blob ID):

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `words/word_occurrences.csv.gz` | 8,138,564 | `40f5b7b1b32dbfa1a591ac9db3eb906aedd7ee92fae8bfaa05f9df2e5a1b2d4a` |
| `activity/train_activity.jsonlines` | 14,117,985 | `167368250a4851a01524eeafca529ec8c5274c3dc11f904e656817334d84748a` |
| `words/train_audio.dat` (join check only) | 1,454,635 | `722db9d9f0a3d23c6340e222b43c22eebf869561bc98937e9e72693ce0ba3ec2` |
| `README.md` (dataset card) | 2,694 | `b7b19c230b5c8ce41e0b6abe382b881db9509be00e1630a40d3501c00630852a` |

The files hold model-derived phone and word strings, predicted activity labels, timestamps and
source-video names. They hold no audio or video, and none is fetched.

**Licence basis.** The card states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use:
local, non-commercial research analysis with credit. Only aggregate numbers, the selected word
strings with their aggregate values, and original code are published. **Open gap:** the sentences
come from YouTube and AudioSet videos. The card and paper document no permission from the video
owners, and T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19), `experiments/source_audit/dogs.csv`)
marked this source's rights need "not met". This run follows the S52 ([PR #67](https://github.com/lazarevtill/pets2human/pull/67))
and S84 ([PR #69](https://github.com/lazarevtill/pets2human/pull/69)) precedent: the card
licence is the basis for a metadata-only use, and the gap is disclosed. Channel names, video IDs,
account names and sentence names are personal identifiers. They are hashed in memory and never
written to Git, the JSON output or the PR. No per-channel table is published.

**Paper and code.** The paper ([ACL Anthology](https://aclanthology.org/2024.findings-emnlp.816),
CC BY 4.0) gives the CS formulas. The authors' code ([UTA-ACL2/canineLexical](https://github.com/UTA-ACL2/canineLexical),
MIT, commit `65f3c75745679f68673baf88fe510c0b8fcdea7e`) was read, not run. This run reimplements
its Algorithm 1 (`6_semantics/statistics.py::analysis2`) and copies one list of 29 integers, the
noise phone labels (`evaluation/phone_durations.py`), with credit.

**Source IDs.** This loop's reservation returned no usable source IDs ("SNaN"). The dataset, paper
and code are now ledger entry [S310](../../SOURCES.md#source-ledger); the use-log row credits them
in full.

## Labels and meaning

- Word: a string of Dog-HuBERT k-means phone IDs that the adaptor grammar parsed as one unit
  (`word_occurrences.csv.gz`). A vocal unit label made by models, not a human annotation.
- Activity: one of 16 classes (14 used in the paper) that the authors' fine-tuned TSN predicted on
  video clips from 5 s before to 5 s after each sentence. The paper reports top-1 accuracy 0.61.
  A situation label predicted by a model, not observed behaviour, recipient response or intent.
- Before and after: timing of a predicted activity clip relative to a word.

## Eligibility, grouping and split

Sentences: rows of `train_activity.jsonlines`. Word occurrences: rows of `word_occurrences.csv.gz`,
joined on file name (the `.wav` suffix removed). Occurrences without an activity row are dropped,
as in the authors' code. Clips with end ≤ start are dropped. Each count is reported.

Groups are parsed from each sentence name, in this order:

1. `[<channel>]_[<video>]_<n>_<n>`: a YouTube channel.
2. `<account>_video<N>_<n>_<n>`: an uploader account.
3. `<11-character ID>_<n>_<n>`: an AudioSet video with no channel. **Excluded from the primary.**
4. Anything else: unparsed, excluded.

Parse counts are reported first. Agreement with the file's `video` field is reported as a check.

Split: each group key (`channel:<id>` or `account:<name>`) is hashed with SHA-256 over
`20261223|<key>`. If the first 16 hex digits are even as an integer, the group goes to the
selection half S, otherwise to the evaluation half E. No group is in both halves.

## Measure: Causality Strength, reimplemented

Each word occurrence is placed in source-video time (sentence start + word start). Each predicted
clip of its sentence is put before, during or after the word by Algorithm 1 with the authors'
thresholds (0.5 and 0.3); a long clip can count both before and after. The unit is an
(occurrence, clip) pair. For word w, direction d (before = activity before the word, the paper's
CS(a→w); after = CS(w→a)) and class a:

- n(w, d): pairs of w in direction d; n(a, w, d): those with class a.
- Pooled CS (the paper's measure) = n(a, w, d) / n(w, d) − P(a | d), where P(a | d) is class a's
  share of all direction-d pairs of all words in the same half.
- Within-channel CS = Σ_g [n_g(a, w, d) − n_g(w, d) · p_g(a | d)] / Σ_g n_g(w, d), where
  p_g(a | d) is channel g's own share of class a among all its direction-d pairs.

Base rates use all occurrences, as the authors' totals do.

## Selection on S (no access to E)

- Eligible words: fewer than half of their phones are noise labels (the authors' filter); at least
  30 joined occurrences in S; in at least 5 S channels.
- For each eligible word, its best (class, direction) pair is the one with the highest pooled CS
  on S. Ties: lower class ID, then before over after.
- The 35 words with the highest best-pair CS are kept, mirroring the paper's top 35. Ties: word
  string order. A word in fewer than 5 S channels never enters, whatever its CS.

## Evaluation on E, scored once

For each of the 35 pairs, with the pair fixed:

- **Baseline:** pooled CS on E (the paper's measure on new channels; shows regression from
  selection).
- **Primary metric:** M_within, the mean over pairs of within-channel CS on E.
- M_pooled, the mean of pooled CS on E; M_S, the mean of pooled CS on S (the selection value).
- R = M_within / M_pooled.
- A pair with no E pairs in its direction is dropped from all E means and counted. If fewer than
  20 pairs remain, the result is **inconclusive by support**.

**Uncertainty.** Channel bootstrap over E groups: 2,000 draws with replacement. Each draw
recomputes M_within, M_pooled and R with the 35 pairs fixed. 95% percentile intervals. If any draw
gives M_pooled ≤ 0, R's interval is not used, and the count is reported.

**Permutation p (reported, not used in the decision).** Within each E channel, sentence contexts
(clip lists, re-anchored to the sentence start) are shuffled among that channel's sentences;
positions are recomputed with Algorithm 1; M_within is recomputed. 1,000 permutations.
One-sided p = (1 + #{M_perm ≥ M_within}) / 1,001. The null mean shows the estimator's centre.

**Seed.** 20261223 for the split hash. `numpy.random.SeedSequence(20261223).spawn(3)` gives the
generators for the bootstrap, the permutation and control C1, in that order.

## Decision rule and falsifier

On the primary only:

- **Supported within scope** (links survive channel control and transfer): lower bound of M_within
  > 0.02 and R ≥ 0.5.
- **Contradicted within scope** (links are mostly channel composition or selection): upper bound
  of M_within < 0.02, or upper bound of R < 0.25.
- Otherwise **inconclusive**.

0.02 is under a third of the smallest CS the paper treats as a link (0.07). **Falsifier** for the
paper's stable-semantics reading: the contradicted rule above. An interval that reaches 0.02 or
below means a link of that size is not shown inside channels.

## Controls and robustness (reported apart, not used in the decision)

- C1, comparator words: for each selected word, one of the 20 eligible non-selected words nearest
  in S occurrence count, drawn at random, with its own best S pair. 1,000 draws of 35. Mean
  within-channel CS on E per draw. Shows whether the top ranking transfers better than ordinary
  words' best links. A random class would give 0 by construction (CS sums to 0 over classes),
  so the per-word best pair is used.
- C2: base rates per video instead of per channel (split and bootstrap still by channel).
- C3: AudioSet videos added as singleton groups, hashed into S and E; full pipeline rerun.
- C4: "No dog" clips removed everywhere; full pipeline rerun.
- C5: S and E swapped; full pipeline rerun.
- C6: sentence-level positions: clips that end at or before the sentence start are before, clips
  that start at or after its end are after, others are excluded; full pipeline rerun.
- C7: leave-word-out base rate: p_g(a | d) without w's own pairs; a channel with no other pairs
  is dropped for that pair.

Each control gets the same bootstrap (2,000 draws), not the permutation. Anything chosen after
seeing results is labelled exploratory.

## Forecast

Pooled CS falls from S to E. Within-channel CS keeps under half of pooled CS on E (R about 0.3 to
0.5). Expected verdict: inconclusive or contradicted.

## Data already inspected before this plan

- Scout: the two Hugging Face cards, the file list and sizes; the first 700 bytes of
  `train_activity.jsonlines` (2 rows, schema); the first 300 bytes of `train_audio.dat` (7 names,
  the three name patterns); a summary of the paper (CS formulas, 14 classes, top 35 and 87.1%,
  no grouping by user); T-19's `dogs.csv` row.
- This agent: the pinned card and file listing; the paper via a text extract (CS formulas, the
  5 s window, the classes, TSN accuracy, about 1,300 users and 6.8k videos); the authors' code at
  the commit above (`statistics.py`, `README.md`, `phone_durations.py`, `word_statistics.py`).
  The code shows that the authors' totals pool all users, that `get_user` derives a user from the
  name, and that users entered only a tf-idf ranking. In the data: the header and 2 rows of
  `word_occurrences.csv.gz` (names masked), the same 2 activity rows as the scout, and 2 masked
  lines of `train_audio.dat`.
- No word count, word-activity count, CS value, channel count or split count was computed.

## Resource budget and stop rule

numpy only, under 15 minutes in total on 2 threads. One scoring run. If a bug is found after
scoring, the fix and both runs are reported, and the first verdict stays visible.

## Reproduce

Fixed in the code commit, before any scoring. From the repository root, with DIR holding the
four pinned files (fetch them from the Hugging Face revision above; the script checks the three
data digests and stops on a mismatch):

```sh
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 \
  python -I experiments/lexical_channel_cs.py DIR research/runs/2026-12-23-dog-lexical-channel-null.json
python -m unittest tests.test_lexical_channel_cs
```

Implementation notes fixed with the code (no data seen): every bootstrap, primary and controls,
starts from the same bootstrap generator state; `class_id` and `class_label` must agree across the
file; class IDs 0 to 15 are all candidates in selection.

Added after scoring (exploratory checks and the loop-based self-check; aggregates only):

```sh
python -I experiments/lexical_channel_cs_explore.py DIR research/runs/2026-12-23-dog-lexical-channel-null-exploratory.json
python -I experiments/lexical_channel_cs_check.py DIR
```

Added after the independent check (exploratory; about 10 s; aggregates only):

```sh
python -I experiments/lexical_channel_cs_after_check.py DIR research/runs/2026-12-23-dog-lexical-channel-null-after-check.json
```

A same-agent rerun of the scoring command gave identical JSON apart from the `seconds` field
(277.5 against 260.8). The run takes about 4 to 5 minutes on 2 threads, most of it the 1,000
permutations.

## Results (2026-12-23)

Scored once at `0ca1e1c`. No bug was found after scoring. Two reporting notes are listed under
[notes](#notes-on-the-scored-run).

### Inputs, parsing and split

- 33,778 sentences and 91,977 predicted clips; no clip had end ≤ start. 14 class labels occur;
  IDs 12 and 13 never do, as in the paper.
- 651,930 word occurrences; 646,215 join an activity row (5,715 do not). 7,326 distinct words
  in all rows, matching the authors' vocabulary count; 7,266 among joined rows. 31,054 sentences
  have words. Of the 31,294 lines of `train_audio.dat`, 31,054 name an activity row, all with
  words; 240 have no activity row.
- Every sentence name parsed: 15,288 in 529 YouTube channels, 14,462 in 56 uploader accounts,
  4,028 in 3,213 AudioSet videos (excluded from the primary). The YouTube `video` field agreed with
  the name in 15,288 of 15,288. The paper's "more than 1,300 users" is not matched by the names:
  they give 585 channels and accounts, or 3,798 groups if each AudioSet video counts as one.
- Split: S has 269 groups (259 with words), 11,153 sentences and 223,364 joined occurrences. E has
  316 groups (311 with words), 18,597 sentences and 340,832 occurrences.

### Selection on S

221 words were eligible (123 of all 7,266 joined words are noisy). The 35 selected words had
34 to 980 S occurrences (median 110) in 7 to 85 S channels (median 32). Their best pairs: 18 with
the activity before the word, 17 after. Activities: begging for food 10, No dog 6, sitting 5,
standing 5, laying down 5, walking 2, playing with human 1, running 1. Mean pooled CS on S
(the selection value M_S) was 0.147 (range 0.111 to 0.237). Per-word values are in the JSON.

### Primary result on E

| Measure, mean over the 35 pairs | Value | 95% channel bootstrap |
| --- | --- | --- |
| M_S, pooled CS on S (selection value) | 0.147 | not resampled |
| M_pooled, pooled CS on E (the paper's measure; baseline) | 0.0125 | −0.0040 to 0.0212 |
| **M_within, within-channel CS on E (primary)** | **0.0021** | **−0.0088 to 0.0104** |
| R = M_within / M_pooled | 0.17 | not used: 158 of 2,000 draws had M_pooled ≤ 0 |

All 35 pairs were evaluable (15 to 1,881 E pairs each, in 5 to 119 E groups). Pooled CS on E was
positive for 21 words and within-channel CS for 15. Within-channel CS exceeded 0.02 for 8 words
and 0.07 for 1.

**Decision: contradicted within scope.** The upper bound of M_within (0.0104) is below 0.02.
The falsifier for the stable-semantics reading is met for this selection on the frozen split.
The forecast (R about 0.3 to 0.5) was too high: the pooled link itself fell from 0.147 to 0.013
on new channels, and almost nothing of it was left inside channels. Added after the independent
check: the same rule gives this verdict on only 5 of 20 other split draws
([changes](#changes-after-independent-check--2026-12-23)).

**Permutation (reported, not decisive).** Shuffling sentence contexts within E channels gave a
null mean of 0.0002 (95% of permutations −0.0092 to 0.0098). One-sided p = 0.35. The observed
within-channel CS is typical of the null. The estimator is centred on zero under the null.

### Controls and robustness

| Run | Words shared with primary | M_S | M_pooled on E | M_within on E (95%) | Rule would say |
| --- | --- | --- | --- | --- | --- |
| Primary | 35 | 0.147 | 0.0125 | 0.0021 (−0.0088 to 0.0104) | contradicted |
| C2 video base rates | 35 | 0.147 | 0.0125 | 0.0007 (−0.0065 to 0.0038) | contradicted |
| C3 AudioSet as singletons | 31 | 0.137 | 0.0126 | −0.0026 (−0.0099 to 0.0078) | contradicted |
| C4 No dog removed | 30 | 0.169 | 0.0071 | 0.0051 (−0.0088 to 0.0175) | contradicted |
| C5 halves swapped | 8 | 0.132 | 0.0222 | 0.0008 (−0.0157 to 0.0308) | inconclusive |
| C6 sentence-level positions | 23 | 0.151 | 0.0202 | 0.0080 (−0.0114 to 0.0403) | inconclusive |
| C7 leave-word-out base rate | 35 | 0.147 | 0.0125 | 0.0022 (−0.0089 to 0.0104) | contradicted |

C1, comparator words: 1,000 draws of 35 frequency-matched eligible words, each with its own best
S pair, gave a mean within-channel CS on E of 0.000 (95% of draws −0.0077 to 0.0077). 29% of
draws reached the primary's 0.0021. The top-ranked links did no better than ordinary words' best
links.

Every point estimate of M_within is between −0.003 and 0.008. In C5 and C6 the intervals are
wider and reach 0.031 and 0.040, so those variants cannot exclude a within-channel link of 0.02
to 0.04. Only 8 of the 35 words are picked again when the halves are swapped. The selection
itself is unstable.

### Exploratory checks (chosen after the scored run)

- **Where the selection value came from.** On S itself, in sample, the 35 pairs had pooled CS
  0.147 and within-channel CS 0.083 (S-channel bootstrap 0.035 to 0.101). About 44% of the
  selection value was between-channel composition. The within-channel part did not carry to new
  channels either (0.002 on E). A video split inside S, added after the independent check, partly
  tells selection noise from channel-specific links: about half of the pooled selection value
  repeats on other videos of the same channels, and little carries to new channels
  ([changes](#changes-after-independent-check--2026-12-23)).
- **Channel concentration.** The largest single channel held a median 47% of a selected word's S
  occurrences (quartiles 34% to 60%), against 18% (13% to 24%) for the other 186 eligible words.
  14 of the 35 selected words had more than half of their S occurrences in one channel; none of
  the 186 others did. Ranking by pooled CS picks words concentrated in one channel.
- **Account video field.** It holds `video<N>.mp4` without the account name. The number matched
  the sentence name in 14,462 of 14,462.

### Self-check

A second, loop-based script (`experiments/lexical_channel_cs_check.py`) shares no code with the
harness. It re-parses the files, rewrites Algorithm 1 and the split, and recounts with plain
Python. It picked the same 35 words and gave M_S 0.1472, M_pooled 0.0125 and M_within 0.0021,
identical to the scored run. It counts 259 S and 311 E groups because it only sees groups with
words. This is a self-check by the same agent, not an independent replication.

### Notes on the scored run

- The bootstrap resamples all 316 E groups, including 5 with no word occurrences. They add no
  pairs. This follows the plan's "E groups"; it slightly widens the weights' spread.
- The coded `video` field check reported 0 of 14,462 for accounts. The check required the
  account name in the field, which the field never holds (see the exploratory check above). The
  primary grouping uses the name alone, as planned.

### Interpretation, evidence strength and limits

The strongest Causality Strength links between dog "words" and activities in the released
canineLexical data mostly do not transfer to channels and accounts they were not picked on. Their
pooled CS fell by more than half on every one of 21 split draws. Inside the held-out channels the
link was 0.002 on the frozen split. Over 20 other split draws it ranged from −0.004 to 0.0215, and
15 of them could not exclude 0.02, so a small within-channel link is not ruled out. A link of 0.07,
the smallest the paper treats as a link, is excluded on every draw. Ranking by pooled CS mostly
finds words concentrated in one channel. Part of their selection value repeats on other videos of
the same channels, and little carries to new channels. This does not show that the words carry no
activity information. It shows that the top of a pooled CS ranking is not evidence of a stable link.

Evidence strength: **weak, for this release and this selection rule** (moderate before the
independent check). Frozen plan, one scoring run, a channel-grouped split, a null-calibrated
estimator, a matching self-check and an independent replay that matched exactly. But the 0.02-bar
verdict changes with the split draw, and the effective number of groups is about 14 in E and 21 in
S. Four of six planned reruns give the same verdict; the other two are inconclusive.

Limits:

- The activity labels are TSN predictions with top-1 accuracy 0.61. Errors in these predictions can distort the measured association.
  This tests the published pipeline's outputs, not dogs' behaviour.
- [Table 7](https://aclanthology.org/2024.findings-emnlp.816.pdf#page=8) prints the 35
  units and their associated activities, as [PR #100](https://github.com/lazarevtill/pets2human/pull/100)
  later pointed out. Individual plausibility judgements are unavailable. The authors selected
  by CS from "the 200
  words with the highest occurrence counts" after its noise filter, and its code ranks words by
  frequency or tf-idf (`get_top100`). This run ranks by CS with its own frequency floor. None of
  the 35 selected words is among the 35 most frequent non-noisy words; their median frequency rank
  is 181, and 13 lie outside the 200 most frequent ([changes](#changes-after-independent-check--2026-12-23)). So this tests the paper's CS
  links, not its "87.1% of the top 35" claim.
- The sample is smaller than its group count. In E the 5 largest groups hold 53% of the joined
  occurrences, and the effective number of groups (1/Σp²) is 14.0; in S it is 20.8. The verdict
  changes with the split draw.
- Groups are YouTube channels and uploader accounts. The 56 accounts hold 39% of S sentences and
  54% of E sentences.
- A channel is not a dog. A channel can show several dogs, and one uploader may appear both as a
  YouTube channel and as an account. Such overlap would leak between halves and favour transfer.
- The selection half is fixed; its uncertainty is not propagated. The swap (C5) picked a
  different set and was inconclusive.
- Words are model-derived units (Dog-HuBERT k-means plus adaptor grammar). Nothing here concerns
  meaning, intent or translation.

### One next discriminating test

Does any within-channel word to activity link exist in these data? Rank words by frequency, as
the paper does: the 35 most frequent non-noisy words. Take each word's best pair on S and score
within-channel CS on E once, with the same bootstrap and 0.02 bar. Freeze the decision over the 21
split salts used here (20261223 and 1 to 20): report every draw, and decide on the median
M_within and the share of draws whose upper bound is under 0.02. Frequent words carry less
selection noise, and many split draws remove the dependence on one draw. A positive result would
mean the units hold activity information that the CS ranking hides. A null would mean that,
inside channels, these units carry no measurable activity link. (Updated after the independent
check; the earlier version used the top 100 and one split.)

## Changes after independent check · 2026-12-23

A separate checker agent replayed head `6f9e473`
([comment](https://github.com/lazarevtill/pets2human/pull/86#issuecomment-7977805673)). The
scored JSON was identical apart from `seconds`, and every number in the record matched. The frozen
rule was applied correctly. No reserved group was used for tuning. Decision: fix needed, because
the wording claimed more than one split draw supports. The plan, the scored code, the scored JSON
and the verdict under the frozen rule are unchanged. The plan text above is kept as frozen, also
where finding 2 shows it was wrong. Everything below is exploratory: it was chosen after the
scored run and after the check, and it decides nothing.

New code: `experiments/lexical_channel_cs_after_check.py` imports the scored harness unchanged.
It first rebuilds the primary through its own split helper and stops unless it gives the scored
values exactly. Output: [after-check JSON](2026-12-23-dog-lexical-channel-null-after-check.json).

1. **The verdict depends on the split draw (major).** The checker reran the primary with 5 other
   hash salts. I reran it with salts 1 to 20 in place of 20261223 in the split hash; the bootstrap
   seed is unchanged. Salts 11 to 15 give the checker's five point estimates exactly (M_within
   −0.0013, 0.0125, 0.0004, 0.0215, 0.0017).

   | Over the 20 other salts | Min | Median | Max |
   | --- | --- | --- | --- |
   | M_S, pooled CS on S | 0.109 | 0.133 | 0.165 |
   | M_pooled, pooled CS on E | 0.0068 | 0.0195 | 0.0611 |
   | M_within, within-channel CS on E | −0.0042 | 0.0081 | 0.0215 |
   | Upper bound of M_within | 0.0067 | 0.0253 | 0.0578 |

   The frozen rule gives contradicted on 5 salts and inconclusive on 15, never supported. The
   lower bound of M_within is above 0 on 4 salts (3, 5, 6 and 14) and above 0.02 on none. Two
   results hold on every draw: pooled CS on E is under half of M_S, and the upper bound of
   M_within is under 0.07. A likely cause is concentration. On the frozen split the 5 largest E
   groups hold 53% of joined occurrences, and the effective number of groups (1/Σp²) is 14.0 in E
   and 20.8 in S; over the 20 salts it is 13.5 to 32.3 in E. So "585 channels and accounts"
   overstates the sample.

   Changed: the Status line, the interpretation and evidence strength (moderate to **weak**), the
   limits, the README row, and the LOG, DISCOVERY_REVIEWS and PR text. Removed claims, quoted: "They
   also show no link inside those channels" and "showed no link inside the other half's channels".

2. **The selection is not the paper's top 35 (minor).** The frozen plan says the 35 are kept
   "mirroring the paper's top 35". That matches the number, not the rule. The paper says it selects
   "the 200 words with the highest occurrence counts in the sentences after excluding words that
   contain more than half noise phones", and that "87.1% of the top 35 words are plausible". I
   ranked non-noisy words by all joined occurrences. None of the 35 selected words is among the 35
   most frequent. Their ranks run from 54 to 237, median 181 (the checker reported 180; tie order
   may differ). 13 lie outside the 200 most frequent, and 199 of those 200 are among the 221
   eligible words. So the run tests the paper's CS links, not its "87.1% of the top 35" claim.
   Changed: the record title (it was "do the top dog "word" to activity links survive holding out
   YouTube channels?"), the PR title (it said "published … links"), the limits and the
   DISCOVERY_REVIEWS row.

3. **Noise and channel-specific links can be partly told apart (minor).** Following the checker,
   I used S channels only, so E was not touched again. Each S channel's videos were split by hash
   into A and B (salts 1 to 5). The top 35 were picked on A with the plan's rule and scored on B,
   with B's own channel base rates and a bootstrap over B channels. M_S on A was 0.150 to 0.155.
   Pooled CS on B was 0.0637 to 0.0993 (median 0.0748). Within-channel CS on B was 0.0129 to 0.0415
   (median 0.0325); its lower bound was above 0 on 3 of 5 salts. Salts 1 to 3 give the checker's
   point estimates. So about half of the pooled selection value repeats on other videos of the
   same channels, and little of it carries to new channels. Videos of one channel may share a dog, a
   setting and editing, so this is not evidence of word meaning. Changed: the exploratory
   paragraph that said "Selection noise and channel-specific links are not told apart" and the
   interpretation that said "plus noise".

4. **Wording (minor).** The groups are YouTube channels and uploader accounts. The 56 accounts
   hold 39% of S sentences and 54% of E sentences. The README row said "held-out YouTube
   channels"; it now says channels and accounts, as do the titles. Source IDs were not yet
   assigned at this revision; S310 was added later (note below).

5. **Pending check.** Lines that said an independent replay would follow now cite the comment
   above. The next test now ranks by frequency, as the paper does, and freezes its decision over
   the same 21 split salts.

Rerun after the edits, from the read-only cache: the scored command gave JSON identical to the
committed file apart from `seconds`; the exploratory script gave a byte-identical file; the
self-check printed the same values; the after-check script took about 10 s. The 13 module tests
pass (2 new, for the split helper and the concentration measure), and so does the full suite
(501 tests, 1 skipped).

2026-12-23: source ID S310 assigned to the canineLexical data, paper and code; ledger row added and the
"no source ID" placeholders replaced. No number or verdict changed.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-86 (new track); parent
  claim Wang et al. 2024; plan commit `b61c453`, harness commit `0ca1e1c`;
  [PR #86](https://github.com/lazarevtill/pets2human/pull/86)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  track owner, data steward, analyst and first self-check, in sequence (role overlap). A separate
  checker agent replayed `6f9e473` independently ([comment](https://github.com/lazarevtill/pets2human/pull/86#issuecomment-7977805673)) and asked for the changes
  listed in [changes after independent check](#changes-after-independent-check--2026-12-23)
- Output from each role and unresolved responsibility: steward: pinned files, digests, licence
  basis and the open video-owner gap above. Analyst: harness, tests, scored and exploratory JSON,
  and the checks after the independent check.
  Source ID: S310 covers the dataset, the paper and the authors' code (ledger row added 2026-12-23)
- Independent replay or self-check: loop-based self-check by the same agent, identical point
  estimates. Independent replay at `6f9e473` ([comment](https://github.com/lazarevtill/pets2human/pull/86#issuecomment-7977805673)): identical JSON apart from
  `seconds`, and every number matched. It found the split dependence, which my own rerun of 20
  split salts confirms. No fresh-data replication
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
  Proposed impact: qualifies the "explain meaning or translate" row with a bounded, weak negative
  result
