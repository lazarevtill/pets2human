# Run: canineLexical · do the 35 most frequent dog "words" keep their best activity link inside held-out channels, over 21 split draws?

- Status: **contradicted within scope for the 35 most frequent words; moderate**
  ([results](#results-2026-12-23)). On all 21 split draws, the within-channel link on held-out
  channels had an upper bound under the frozen 0.02 bar (median 0.0040, largest upper bound
  0.0096). A small link of about 0.004 is above the shuffle null on most draws, no larger than
  for the next most frequent words, and mostly gone with video base rates. The secondary arm, the
  paper's Table 7 words, passes the bar (median 0.0225), but those words were picked on every
  channel. Exploratory checks show the leak can explain it. Plan frozen in `af47645`; harness and
  tests in `c6ed952` before scoring; scored once at `c6ed952`. Qualified after the
  [independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778): the same pairs stay under the bar even on the
  selection half where they were picked (about 0.015, exploratory X4). So the rule does not
  separate a transfer failure from the absence of a 0.02 link anywhere. The link does shrink, from
  about 0.015 on the selection half to about 0.004 on held-out channels
  ([changes](#changes-after-independent-check-2026-12-23))
- Species and scope: dogs; the released canineLexical text annotations only (no audio, no
  video). "Words" are model-derived vocal unit strings. "Activities" are video-model predictions.
  Nothing here concerns meaning, intent or feeling
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) is track owner, data steward, analyst and first self-check, in sequence (role
  overlap). A separately started checker agent replayed the PR at `a33b443`
  ([independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778))
- Repository commit, runtime version, date, command: branched from `9c9343b` (origin/main) on
  2026-12-23. Scored at `c6ed952` with Python 3.13.13 and numpy 2.4.6 (418 s on a shared machine,
  2 threads). Command in [Reproduce](#reproduce)
- Outputs: [scored run](2026-12-23-t86-frequent-words-heldout.json), SHA-256
  `5bc8a8495d072da40920ffbc94b9ac3cdbd4ef9317923e3bf766e83d8f7afd5f`;
  [exploratory checks](2026-12-23-t86-frequent-words-heldout-exploratory.json), SHA-256
  `27a48a0dc9a63f6caf24a8d55625dc92049854e863879a3ec73a3696eb428a40`
  (was `f8d097786dfa84b398747d9a5d27bfbd17e9f9cb0bab00d915849767f599395c` before X4 was added;
  X1 to X3 are unchanged). Aggregates only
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

## Reproduce

From the repository root, with DIR holding the pinned files (fetch them from the Hugging Face
revision above; the script checks the three data digests and stops on a mismatch):

```sh
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 \
  python -I experiments/lexical_frequent_words_heldout.py DIR research/runs/2026-12-23-t86-frequent-words-heldout.json
python -m unittest tests.test_lexical_frequent_words_heldout
```

On this machine DIR was the shared read-only cache folder `canine-lexical-data/`. The run takes
about 7 minutes, most of it the 4,200 permutations. `--reproduce-only` runs only the check
against #86 (about 3 s).

Added after the scored run (exploratory; about 20 s; aggregates only; X4 added after the
independent check):

```sh
python -I experiments/lexical_frequent_words_heldout_explore.py DIR research/runs/2026-12-23-t86-frequent-words-heldout-exploratory.json
```

## Results (2026-12-23)

Scored once at `c6ed952`. No bug was found after scoring. Before any number for the frozen word
sets was computed, the harness recomputed #86's strongest-CS set on all 21 salts and matched
#86's published M_S, M_pooled, M_within and M_within interval exactly on every salt.

### Inputs

33,778 sentences and 91,977 predicted clips. 651,930 word rows; 646,215 join an activity row;
7,266 distinct joined words. Sentences: 15,288 in 529 YouTube channels, 14,462 in 56 accounts,
4,028 AudioSet (excluded). These match #86. Over the 21 salts, E held 267 to 318 of the 585
groups. The effective number of E groups (1/Σp² of joined occurrences) was 13.5 to 32.3 (median
16.6). Every W35 and T7 word had S pairs on every salt; no word was dropped. The fewest S
occurrences of any W35 word on any salt was 726, in at least 93 S groups.

### Primary arm: the 35 most frequent words (decides)

| Over the 21 draws | Min | Median | Max |
| --- | --- | --- | --- |
| M_S, pooled CS on S (selection value) | 0.0276 | 0.0308 | 0.0365 |
| M_pooled, pooled CS on E | 0.0041 | 0.0071 | 0.0120 |
| Shrinkage M_pooled / M_S | 0.13 | 0.23 | 0.44 |
| **M_within, within-channel CS on E (primary)** | **0.0010** | **0.0040** | **0.0061** |
| Lower bound of M_within | −0.0014 | | 0.0024 |
| Upper bound of M_within | 0.0034 | 0.0067 | 0.0096 |

On the frozen salt 20261223: M_within 0.0039 (0.0020 to 0.0066), M_pooled 0.0053 (0.0015 to
0.0099), M_S 0.0343. Every draw is in the JSON (`draws.W35`).

**Decision: contradicted within scope.** The upper bound of M_within is below 0.02 on 21 of 21
draws (11 needed). The median is 0.0040, not 0.02. The lower bound is above 0 on 14 of 21 draws.
The falsifier is met for a within-channel link of 0.02 or more. It is not met for any link: a
link of about 0.004 is likely present (see B1). The plan's falsifier sentence said "a link"; the
frozen rule tests the 0.02 bar.

The best pair of a word changed often across draws. The most common pair of a word was picked on
a median of 10 of 21 draws, and words had 3 to 10 different best pairs. Pooled CS on E was under
half of M_S on all 21 draws.

Forecast: right for the primary (contradicted; median between −0.01 and 0.01; pooled under half
of M_S). Wrong for T7 (below).

### Baselines and comparisons (planned; do not decide)

| Comparison over the 21 draws | Median M_within on E (min to max) | Upper bound < 0.02 | Lower bound > 0 | Rule would say |
| --- | --- | --- | --- | --- |
| **W35, primary** | **0.0040 (0.0010 to 0.0061)** | **21** | **14** | **contradicted** |
| B3, #86's strongest-CS set | 0.0081 (−0.0042 to 0.0215) | 6 | 4 | inconclusive |
| R1, frequency counted on S only | 0.0045 (0.0024 to 0.0076) | 21 | 15 | contradicted |
| R2, video base rates | 0.0010 (−0.0004 to 0.0022) | 21 | 3 | contradicted |
| T7, Table 7 words (leaked) | 0.0225 (0.0077 to 0.0369) | 2 | 18 | supported |

- **B1, shuffle null.** Shuffling sentence contexts inside E groups gave null means of −0.0001
  to 0.0002, and every null 95% range lay inside −0.0032 to 0.0031. The observed W35 value was at
  or above the null's top on most draws: p ≤ 0.05 on 19 of 21 salts (p = 0.005, the floor with 200
  permutations, on 14). So the small link is not shuffle noise. For T7, p ≤ 0.05 on 19 of 21.
- **B2, comparator words** (ranks 36 to 105). Mean M_within per salt 0.0025 to 0.0090 (median
  0.0061). The share of comparator draws at or above W35 had a median of 0.89 (0.09 to 1.00). The
  most frequent words carry no more link than the next 70.
- **B3, #86's set.** Reproduced exactly. Under this run's 21-draw rule it is inconclusive.
- **R1.** Counting frequency on S only changed 1 to 7 of the 35 words per salt. Same verdict.
- **R2.** With each video's own base rate, the link fell to 0.0010; the largest upper bound was
  0.0038. Most of the 0.004 is between videos of the same channel.
- **T7, the paper's Table 7 words** (activity from the paper, direction picked on S). Median
  M_within 0.0225, M_pooled 0.0604 against M_S 0.0771. The rule would say supported. The forecast
  (under 0.02) was wrong. The authors picked these words and activities on all channels,
  including every E half here, so this arm is not held out.

### Exploratory checks (chosen after the scored run; decide nothing)

Script: `experiments/lexical_frequent_words_heldout_explore.py`, which imports the scored harness
unchanged. Output: [exploratory JSON](2026-12-23-t86-frequent-words-heldout-exploratory.json).

- **X2, the paper's pick made in-sample (a leak benchmark for T7).** On all joined occurrences,
  including AudioSet: the 200 most frequent non-noisy words, each with its best pair, and the 35
  with the highest CS. This recovers 31 of the 35 Table 7 words, 30 with a Table 7 activity. So
  the release and this CS reproduce the paper's pick closely. Scored on the E halves (in-sample):
  median M_within 0.0324 (0.0163 to 0.0449), lower bound above 0 on 21 of 21. In-sample picking
  alone gives more than T7's 0.0225.
- **X1, the paper's pick made on S only (held out).** The same pick on S, scored on E. It picked
  10 to 26 Table 7 words per salt, and 32 to 35 of its words had S CS above 0.07. Median M_within
  0.0070 (−0.0053 to 0.0191); upper bound under 0.02 on 12 of 21; the rule would say contradicted.
  Pooled CS fell from 0.114 on S to 0.021 on E (medians).
- **X3, each word's largest E group removed** (the group with the most of that word's pairs,
  chosen without the outcome). W35 is unchanged (median 0.0040; upper bound under 0.02 on 21).
  T7 falls from 0.0225 to 0.0078 (−0.0005 to 0.0187); upper bound under 0.02 on 12 of 21. Most of
  T7's held-out link sits in one group per word.
- **A seesaw.** Word `136` with "Standing after" shows the pattern. When a few large channels fall
  in S, its S CS is high (0.08 to 0.15) and its E CS low (−0.013 to 0.051); when they fall in E,
  S often picks another activity, and the paper's pair shows pooled CS of 0.08 to 0.15 on E. T7 fixes the activity from all channels, so it scores the
  favourable half every time.
- **X4, in-sample ceiling** (added after the [independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778), which
  ran it first with its own script). The same S-picked W35 pairs scored within-channel on S, the
  half used to pick them. Median M_within 0.0148 (0.0132 to 0.0195). The lower bound is above 0 on
  21 of 21 draws. The upper bound is under 0.02 on 17 of 21 (largest 0.0236); the rule would say
  contradicted even in-sample. On the frozen salt: 0.0177 (0.0115 to 0.0220). Per draw, the E value
  is a median of 0.26 times the S value. So these words do not reach 0.02 even where they were
  picked, and the link shrinks on held-out channels.

### Self-check

The harness reproduced #86's published values for #86's set on all 21 salts, to the fourth
decimal, from code that shares no lines with #86's. This checks the parsing, split hash,
Algorithm 1, CS measures and bootstrap against an implementation that a separate checker replayed.
A same-agent rerun of the scored command gave identical JSON apart from `seconds` (418.2 against
386.6), and a rerun of the exploratory script gave a byte-identical file. This is a
self-check by the same agent, not an independent replication. The
[independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778) is reported in
[Changes after independent check](#changes-after-independent-check-2026-12-23).

### Interpretation, evidence strength and limits

In the released canineLexical data, the 35 most frequent dog "words" (all single phone units)
carry at most a tiny activity link inside held-out channels and accounts: about 0.004, a fifth of
the 0.02 bar and a seventeenth of the 0.07 the paper treats as a link. It is above the shuffle
null on most draws. It is no larger than for less frequent words, and most of it is between
videos of one channel. It holds on every split draw, unlike #86's result.

This is not a pure transfer failure. On the selection half, the same pairs have a within-channel
CS of about 0.015, also under the bar (X4, exploratory). So frequent single phones carry at most a
small within-channel link anywhere in this release. On held-out channels it falls further, to
about 0.004. The frozen rule tests a 0.02 link on held-out channels; it cannot tell "the link does
not carry to new channels" from "there is no within-channel link of 0.02 to carry".

The paper's own Table 7 words keep a larger link on the held-out halves, but they were chosen on
all channels. The same pick made in-sample on this release gives more; made on half the channels
it gives about 0.007; and removing each word's largest group cuts Table 7 to about 0.008. So this
release does not show that the paper's top 35 links carry to channels not used to pick them. It
does not show that they do not; it cannot test them cleanly. Nothing here is a word meaning.

Evidence strength: **moderate for the primary, within this release and its model-made units and
labels**, as a test of "a within-channel link of 0.02 or more on held-out channels". Frozen plan
and word list, harness checked against #86 before scoring, one scoring run, all 21 draws with the
same verdict, R1, R2 and X3 agree, and an independent check reproduced the scored and exploratory
outputs. The margin to the bar is wide on held-out channels (largest upper bound 0.0096), but
the bar is out of reach in-sample too (X4), so the margin is **weak evidence of a transfer
failure as such**. **Not interpretable for T7** as a held-out test, by design.

Limits:

- Activity labels are TSN predictions with top-1 accuracy 0.61, so label noise shrinks any link.
  This tests the published pipeline's outputs, not dogs' behaviour.
- Words are model units. All 35 in the primary are single phone clusters, so this is a test of
  frequent phones, not of the multi-phone "words" the paper highlights.
- The 21 draws reuse one release. They are not 21 independent samples, and they share #86's
  salts. The effective number of E groups is 13.5 to 32.3.
- The 0.02 bar was set by this track. A link of about 0.004 is not excluded and is likely present.
- The 0.02 bar is out of reach even in-sample: the same pairs score about 0.015 on the selection
  half (X4, exploratory). The verdict therefore says these units have no 0.02 link on held-out
  channels, not that a larger in-sample link failed to transfer.
- Video base rates (R2) also remove real links if a whole video shows one activity, so R2 is
  conservative.
- A channel is not a dog. One uploader may appear as a channel and an account, which would leak
  between halves and favour transfer.
- Table 7 lists activities without direction. Direction was picked on S for T7.
- The video owners' permission is undocumented (T-19).

### One next discriminating test

Is the small residual link (about 0.004) a dog vocal unit link or the recording scene? Score the
35 most frequent noise units (the words this run and the paper exclude as noisy) the same way on
the same 21 salts, with the same bar and shuffle null. If noise units show a within-channel link
as large as the vocal units', the residual is the scene (for example outdoor running against
indoor lying), not dog vocal units. If they show none, the vocal units hold a small, real link.

## Changes after independent check (2026-12-23)

A separately started checker agent replayed head `a33b443`
([independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778)). It reproduced the scored JSON (identical apart from
`seconds`), the exploratory JSON (byte-identical), #86's values on all 21 salts, and the verdict.
It found no leak and no tuning on E. Its decision was "fix needed", for text only. The frozen
plan, the word sets, the scored harness, the scored JSON and the verdict are unchanged.

1. **B2 share was misquoted.** This record said the share of comparator draws at or above W35 had
   a median of 0.82. The JSON gives 0.89; 0.822 is the 10th of 21 sorted values. Corrected in the
   B2 bullet. The conclusion does not change.
2. **The bar is out of reach in-sample (major).** The check scored the S-picked W35 pairs
   within-channel on S itself and got a median of 0.0148 (0.0132 to 0.0195), with the upper bound
   under 0.02 on 16 of 21 draws. So "contradicted" cannot tell non-transfer from no 0.02 link at
   all, and the PR title, "a wide margin" and the LOG and DISCOVERY rows read as a pure transfer
   failure. Fix: X4 was added to the exploratory script (a few lines; the scored harness is
   untouched), so the number now comes from committed code. It gives the same median and range.
   It counts 17 of 21 upper bounds under 0.02, not 16: on salt 4 the bound is 0.019986, under
   0.02 unrounded (as the frozen rule counts) but 0.0200 when rounded. The status, interpretation,
   evidence strength, limits, PR title and body, and the LOG and DISCOVERY_REVIEWS rows now say
   that the link is about 0.015 on S, also under the bar, and shrinks to about 0.004 on E. X4 is
   exploratory and decides nothing.
3. **"Independent replay pending"** in this record, LOG.md and DISCOVERY_REVIEWS.md now points
   to the check.

The check also ran leave-word-out base rates with its own script (not committed): each word's own
pairs removed from its group's base rate. Median 0.0041, upper bound under 0.02 on 21 of 21. A
word's pairs are about 1.5% of its group's pairs, so self-inclusion does not explain the result.

Reruns at the revised head: the scored command gave JSON identical to the committed file apart
from `seconds` (354.4 s). The exploratory script gave X1 to X3 identical to the earlier
file, plus X4. `python -m unittest discover -s tests` passes (501 tests, 1 skipped); the 13 tests of this run pass.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-86; parent #86 (plan
  `b61c453`, not merged). Plan commit `af47645`; harness `c6ed952`;
  [PR #100](https://github.com/lazarevtill/pets2human/pull/100)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as track
  owner, data steward, analyst and first self-check, in sequence (role overlap). A separately
  started checker agent replayed this PR at `a33b443` ([independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778))
- Output from each role and unresolved responsibility: steward: pinned files and digests, the
  licence basis, the open video-owner gap, and ledger row S366 (a duplicate of S310 on #86's
  branch, for the maintainer to merge). Analyst: harness, tests, scored and exploratory JSON.
  The paper text was extracted with pypdf 6.1.1 in a private venv outside Git; the PDF and the
  authors' code were read from scratch copies, removed after the run
- Independent replay or self-check: same-agent self-check above, then the
  [independent check](https://github.com/lazarevtill/pets2human/pull/100#issuecomment-7986851778) of `a33b443`: scored JSON identical apart from
  `seconds`, exploratory JSON byte-identical, #86 reproduced on all 21 salts, verdict reproduced.
  Decision "fix needed" (text only); fixed as listed in
  [Changes after independent check](#changes-after-independent-check-2026-12-23). No fresh-data
  replication
- Links to contribution log, source-use row and proposed discovery impact: [LOG.md](../../LOG.md),
  [SOURCES.md use log](../../SOURCES.md#use-log), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md).
  Proposed impact: qualifies #86's proposed README row; no README change here, because that row
  is on #86's unmerged branch
