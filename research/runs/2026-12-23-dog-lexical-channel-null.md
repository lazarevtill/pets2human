# Run: canineLexical · do the top dog "word" to activity links survive holding out YouTube channels?

- Status: **proposed** (plan frozen in this commit, before any word, activity or channel count)
- Species and scope: dogs; the released canineLexical text annotations only (no audio, no video).
  "Words" are model-derived vocal unit strings. "Activities" are video-model predictions. Nothing
  here concerns meaning, intent or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check, in sequence. A separately
  started checker agent replays the PR afterwards
- Repository commit, runtime version, date, command: branched from `9c9343b`; Python 3.13, numpy
  (shared venv; versions recorded with the results); 2026-12-23. Command fixed with the code commit
  (see [Reproduce](#reproduce))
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

**Source IDs.** This loop's reservation returned no usable source IDs ("SNaN"). No row is added to
the source ledger; the use-log row credits the dataset, paper and code in full. The maintainer
should assign IDs.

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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: NEW; parent claim Wang et al.
  2024; plan commit is this commit; PR to follow
- Track owner / data steward / analyst / checker: Claude Code for @lazarevtill in the first three
  roles (role overlap); an independent checker agent replays afterwards
- Output from each role and unresolved responsibility: steward: pinned files, digests, licence
  basis and open gap above; source IDs to be assigned by the maintainer
- Independent replay or self-check: to follow
- Links to contribution log, source-use row and proposed discovery impact: to follow
