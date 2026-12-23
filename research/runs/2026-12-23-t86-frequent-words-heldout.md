# Run: canineLexical · do the 35 most frequent dog "words" keep their best activity link inside held-out channels, over 21 split draws?

- Status: **proposed; plan frozen before any count of activities for these words**
- Species and scope: dogs; the released canineLexical text annotations only (no audio, no
  video). "Words" are model-derived vocal unit strings. "Activities" are video-model predictions.
  Nothing here concerns meaning, intent or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check, in sequence (role
  overlap). A separately started checker agent will replay the PR afterwards
- Repository commit, runtime version, date, command: branched from `9c9343b` (origin/main) on
  2026-12-23. Python 3.13 and numpy from the shared environment; exact versions go in the output.
  Command fixed in the code commit, before scoring
- Track: **T-86** ([PR #86](https://github.com/lazarevtill/pets2human/pull/86), plan `b61c453` on
  branch `loop-dog-lexical-channel-null`, not merged). This is #86's stated next test. Parent claim:
  Wang, Li, Zhang, Wu and Zhu (2024), [Phonetic and Lexical Discovery of Canine Vocalization](https://aclanthology.org/2024.findings-emnlp.816),
  Findings of EMNLP 2024

## Question

#86 ranked words by Causality Strength (CS) and found that the 35 strongest links mostly did not
carry to held-out channels and accounts. Its verdict changed with the split draw. Words picked
for a large CS are noisy picks. Frequent words are not picked on the outcome.

**In the released canineLexical data, take the 35 most frequent non-noisy words. Pair each with
its best activity on the selection half of channels and accounts. Do these pairs keep a positive
within-channel CS on the held-out half, across #86's 21 fixed split salts?** No model is trained
or tuned. CS is a count statistic.

## Correction to the premise, found while writing this plan

The test was proposed as "the paper's own selection rule". It is not. The paper (Section 4.2)
takes "the 200 words with the highest occurrence counts … after excluding words that contain more
than half noise phones". Its "top 35" behind the 87.1% plausibility judgement is Table 7, titled
"Top 35 words (CS >0.07)". These are words picked by CS from that 200-word list. Table 7 prints
all 35 words and their activities. So #86's limit "the paper's own top 35 … are not released" is
partly wrong: the words and activities are printed; the per-word plausibility labels are not.

So this run has two arms:

- **Primary arm (decides):** the 35 most frequent non-noisy words, the top of the paper's
  frequency ranking. This answers #86's next test: do frequent units carry a within-channel
  activity link? It is not the paper's Table 7 set.
- **Secondary arm (reported, does not decide):** the paper's Table 7 words with the activities it
  lists. The authors picked them on all channels, including every held-out half here. That leak
  favours them. A null on this arm would be informative; a positive one would not.

## Claim under test and competing explanations

| Explanation | Pooled CS on held-out channels (E) | Within-channel CS on E |
| --- | --- | --- |
| Frequent units carry an activity link that transfers | positive | positive, at or above 0.02 |
| Channel composition: units and activities both track the channel | positive | near 0 |
| No link; best pair is selection noise | near 0 | near 0 |

## Data, version and terms

[canineLexical data](https://huggingface.co/datasets/ArlingtonCL2/canine-lexical-data) by
Theron S. Wang, Xingyuan Li, Chunhao Zhang, Mengyue Wu and Kenny Q. Zhu (ArlingtonCL2), Hugging
Face revision `5ed2fb99fa8caf3f88bea519fec8435aeff22537`. Read from the shared read-only cache
(fetched by #86's agent, digests checked against the pinned listing):

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `words/word_occurrences.csv.gz` | 8,138,564 | `40f5b7b1b32dbfa1a591ac9db3eb906aedd7ee92fae8bfaa05f9df2e5a1b2d4a` |
| `activity/train_activity.jsonlines` | 14,117,985 | `167368250a4851a01524eeafca529ec8c5274c3dc11f904e656817334d84748a` |
| `words/train_audio.dat` (digest check only) | 1,454,635 | `722db9d9f0a3d23c6340e222b43c22eebf869561bc98937e9e72693ce0ba3ec2` |
| `README.md` (dataset card) | 2,694 | `b7b19c230b5c8ce41e0b6abe382b881db9509be00e1630a40d3501c00630852a` |

The script checks the three data digests and stops on a mismatch.

**Licence basis.** The card states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use:
local, non-commercial research analysis with credit. The paper is CC BY 4.0. The authors' code
([UTA-ACL2/canineLexical](https://github.com/UTA-ACL2/canineLexical), MIT, commit
`65f3c75745679f68673baf88fe510c0b8fcdea7e`) is read, not run. This is source S310 on #86's
branch, not yet merged. If S310 is still unmerged at PR time, a ledger row goes under this test's
reserved ID S366 with a note for the maintainer. **Open gap** (as in #86): the sentences come from
YouTube and AudioSet videos, and no permission from the video owners is documented (T-19: "not
met"). Metadata-only use under the card licence, following S52 and S84. No channel, account,
video or sentence name is written to Git, the JSON output or the PR. Published: aggregate numbers,
word strings (phone ID strings) with aggregate values, and original code.

**Credit for definitions.** The CS measures, Algorithm 1 placement, split hash, salts, bootstrap
seed and noise phone list follow #86's frozen plan and code (read, not imported). The 29 noise
phone labels come from the authors' `evaluation/phone_durations.py` and `get_top100` (MIT).

## Labels and meaning

- Word: a string of Dog-HuBERT k-means phone IDs that the adaptor grammar parsed as one unit. A
  vocal unit label made by models. All 35 words in the primary arm are single phones.
- Activity: one of 16 classes predicted by the authors' video model (TSN, top-1 accuracy 0.61) on
  clips around each sentence. A situation label predicted by a model, not observed behaviour, not
  recipient response, not intent.
- Before and after: where a predicted clip falls relative to a word, by Algorithm 1.

## Word sets, frozen here

Frequency is counted over joined occurrences (rows of `word_occurrences.csv.gz` whose sentence has
an activity row), over the whole release. Counting uses no activity label, so it does not touch
the outcome. A word is noisy if at least half of its phones are noise labels (the authors' code,
`>= 0.5`). Ties are broken by word string.

**W35, primary.** `113`, `133`, `139`, `127`, `2`, `68`, `103`, `44`, `38`, `112`, `13`, `73`,
`123`, `136`, `115`, `132`, `69`, `97`, `30`, `110`, `55`, `99`, `91`, `121`, `104`, `18`, `101`,
`14`, `48`, `0`, `62`, `84`, `28`, `94`, `35`. Joined counts 12,846 down to 3,660. Rank 36 has
3,659, so there is no tie at the cut. The same 35 words come out with all rows instead of joined
rows, and with the paper's text rule ("more than half" noise excluded) instead of the code's.
Only `136` is also in Table 7.

**T7, secondary.** Table 7 of the paper, with its listed activities:
`59-124-11` standing; `113-59-124` standing; `124-11-104` standing; `27-91` standing, sitting;
`110-31` standing; `124-11` standing, walking; `59-124-74` standing; `11-104` standing; `7-42-22`
laying down; `91-131` standing; `59-124` standing; `27` standing; `46-3` laying down; `116-46-3`
laying down; `128` sitting, begging for food; `92-36` sitting, begging for food; `7-42-51` laying
down; `34` playing with human; `81-4-81` sitting, taking a shower; `61-70` begging for food; `125`
walking; `36` sitting, begging for food; `5-70` sitting, begging for food; `38-135` laying down;
`113-59-83-17` laying down; `59-74-130` standing; `57-92` sitting, begging for food; `56` sitting,
playing with human; `51-22` laying down; `12-36` sitting; `98` playing with human; `136` standing;
`126-4-126` playing with human; `66` standing; `83-9-16` begging for food. All 35 occur in the
release (joined frequency ranks 14 to 204; 34 of 35 in the top 200). Activity names map to the
release labels case-insensitively; "taking shower" maps to "Taking a shower".

**Comparator pool.** The non-noisy words ranked 36 to 105 by the same count (70 words).

## Grouping and split (from #86)

Sentence names are parsed into groups: `[<channel>]_[<video>]_<n>_<n>` is a YouTube channel;
`<account>_video<N>_<n>_<n>` is an uploader account; an 11-character AudioSet ID is excluded from
both halves; anything else is excluded. Group key `channel:<id>` or `account:<name>`.

For salt `s`, a group goes to the selection half S if the first 16 hex digits of
SHA-256(`<s>|<key>`) are even as an integer, else to the evaluation half E. **The 21 salts:
20261223, then 1 to 20** (#86's frozen salt and its 20 after-check salts). No group is in both
halves.

## Measures (from #86)

Each word occurrence is placed in source-video time (sentence start + word start). Each predicted
clip of its sentence is put before, during or after the word by the authors' Algorithm 1
(thresholds 0.5 and 0.3); a long clip can count both before and after. The unit is an
(occurrence, clip) pair. For word w, direction d (before or after) and class a:

- Pooled CS = n(a, w, d) / n(w, d) − P(a | d), with P(a | d) class a's share of all direction-d
  pairs of all words in the same half.
- Within-channel CS = Σ_g [n_g(a, w, d) − n_g(w, d) · p_g(a | d)] / Σ_g n_g(w, d), with
  p_g(a | d) group g's own share of class a among all its direction-d pairs.

**Best pair on S.** For each word, the (class, direction) with the highest pooled CS on S, over
all 16 class IDs and both directions. Ties: lower class ID, then before over after. For T7, the
class is limited to the listed activities. A word with no S pairs is dropped and counted.

## Evaluation on E, per salt

With each word's pair fixed from S:

- **Primary metric:** M_within, the mean over words of within-channel CS on E.
- Secondary: M_pooled, the mean pooled CS on E (the paper's measure on new channels); M_S, the
  mean pooled CS on S (selection value); shrinkage M_pooled / M_S.
- A word with no E pairs in its direction is dropped from the E means and counted. A draw with
  fewer than 20 evaluable words is **short of support**.
- **Uncertainty:** bootstrap over all E groups, 2,000 draws with replacement, words fixed. 95%
  percentile interval for M_within and M_pooled.
- Descriptive: effective number of E groups (1/Σp² of joined occurrences), minimum S occurrences
  and S groups over the 35 words.

## Decision rule and falsifier (primary arm only, frozen over all 21 draws)

- **Supported within scope:** the median of the 21 M_within values is at least 0.02, and the
  lower bound of M_within is above 0 in at least 11 of 21 draws.
- **Contradicted within scope:** the upper bound of M_within is below 0.02 in at least 11 of 21
  draws.
- Otherwise **inconclusive**. A draw short of support meets neither bound condition.

Every draw is reported. 0.02 is under a third of the smallest CS the paper treats as a link
(0.07). **Falsifier** of "these units carry a within-channel activity link that transfers to new
channels": the contradicted rule.

## Baselines and comparisons (reported, not used in the decision)

- **B1, within-channel permutation null.** In each E group, sentence contexts (clip lists,
  re-anchored to the sentence start) are shuffled among that group's E sentences. Positions are
  recomputed with Algorithm 1, and M_within is recomputed with the S pairs fixed. 200 permutations
  per salt. Null mean, 95% range and one-sided p = (1 + #{null ≥ observed}) / 201 per salt. The
  same permutations give the T7 arm's null.
- **B2, comparator words.** 1,000 draws of 35 distinct words from the comparator pool (ranks 36 to
  105), without replacement, each with its own best S pair. Mean within-channel CS on E per draw.
  Per salt: mean, 95% range, share of draws at or above the primary. The top 35 are the most
  frequent words, so no closer frequency match exists.
- **B3, #86's strongest-CS set, for context.** #86's rule (eligible: non-noisy, at least 30 S
  occurrences in at least 5 S groups; top 35 by best-pair pooled CS on S) is recomputed by this
  code on all 21 salts. Before any primary number is computed, the script checks that it gives
  #86's published M_S, M_pooled, M_within and M_within interval on every salt, and stops if not.
  #86's frozen-salt values: M_within 0.0021 (−0.0088 to 0.0104).
- **Secondary arm T7.** The same evaluation, bootstrap and permutation, on Table 7's words. The
  primary rule is applied and reported as "the rule would say", with the leak noted.

## Robustness (reported apart, not used in the decision)

- **R1, frequency counted on S only.** The 35 most frequent non-noisy words by S joined
  occurrences, per salt; then as the primary. Removes any use of E counts in picking words.
- **R2, video base rates.** p_g(a | d) replaced by each video's own share; the bootstrap stays by
  channel and account.

Each gets the same bootstrap and the primary rule, reported as "the rule would say".
Anything chosen after seeing results is labelled exploratory.

## Seeds

Split: the 21 salts above. Generators: `numpy.random.SeedSequence(20261223).spawn(3)` gives the
bootstrap, permutation and comparator generators, in that order (as #86). The bootstrap and
permutation generators restart for each salt and each arm; the comparator draws are made once and
reused on every salt.

## Forecast

Contradicted or inconclusive. Median M_within between −0.01 and 0.01. Pooled CS on E under half
of M_S on most draws. T7: median M_within under 0.02 despite the leak.

## Data already inspected before this plan

- #86's PR body, run record, code (`lexical_channel_cs.py` and the after-check script) and its two
  JSON outputs (primary and after-check): CS-set results on all 21 salts, concentration (effective
  groups 14.0 in E and 20.8 in S on the frozen salt), and the frequency ranks of its 35 words (54
  to 237; none in the frequency top 35).
- The authors' code at `65f3c757`: `6_semantics/statistics.py` (`analysis2`, `generate_p`,
  `get_top100`: noise rule `>= 0.5`, a 15-pair floor, top 200 by per-direction pair totals or
  tf-idf), `evaluation/word_statistics.py`, `evaluation/phone_durations.py`.
- The paper PDF (SHA-256 `3b7b5d18e9130a4b593fc5afbd3f852c4925a1f34999412cced5342d70cceff2`),
  text extracted locally: Section 4.2, Tables 5 to 7, the Appendix B captions.
- Outcome-blind counts by this agent: joined and all-row word frequencies under both noise
  boundaries; the W35 list and the rank-35/36 counts; T7's frequency ranks; that W35 words are all
  single phones (the top 200 has 101 single phones, 67 two-phone, 30 three-phone and 2 four-phone
  words). Only sentence names and word rows were read; no clip, activity label, CS value or split
  count was computed for W35, T7 or the comparator pool.

## Resource budget and stop rule

numpy only, 2 threads. Under 30 minutes in total, most of it the 4,200 permutations, run in the
background. One scoring run. If a bug is found after scoring, the fix and both runs are reported,
and the first verdict stays visible.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-86; parent #86 (plan
  `b61c453`); plan commit and PR added after push
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as track
  owner, data steward, analyst and first self-check (role overlap). Independent checker to follow
- Output from each role and unresolved responsibility: steward: pinned files, digests, licence
  basis and the open video-owner gap. Analyst: code, tests, scored JSON
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with results
