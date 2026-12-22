# Run: does a random growl split overstate sex recognition on unheard dogs?

- Status: **blocked before scoring.** The stop rule below was met in the label check: the sheet's `g`
  column is the test group (the sex of the two strangers), not the dog's sex. Nothing was scored.
- Species and scope: dogs; one lab table of measured growls (56 dogs, one recording setup). Sex is
  dog metadata, not situation, intent or meaning.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as owner, data steward, analyst and first checker. An independent checker agent reviews later.
- Date: 2026-12-22. Runtime: Python 3.13, standard library only for the audit.
- Plan commit: this commit. Track T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6).

## Question

On the same lab growl table, does a random growl split give higher sex accuracy than a dog-held-out
split? Is held-out sex above shuffled labels, and above weight alone? This repeats
[H2](../../docs/protocol.md) and T-6's sex check (DogSpeak: sex on unheard dogs p = 0.065) on a lab
source where every dog shared one setup, so channel style cannot cause inflation.

## Source and terms

Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy, ['Beware, I am large and dangerous' – human listeners can
be deceived by dynamic manipulation of the indexical content of agonistic dog
growls](https://doi.org/10.1007/s00265-024-03452-9), Behavioral Ecology and Sociobiology 78:37, 2024.
Growls recorded by Bálint, Faragó, Miklósi and Pongrácz for their
[2016 study](https://doi.org/10.1007/s10071-016-1019-9). Proposed source ID **S68**, the same ID
[PR #52](https://github.com/lazarevtill/pets2human/pull/52) proposes for this article (provisional).

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [ESM 1, data workbook](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM1_ESM.xlsx) | 15,880,669 | `6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585` |
| [ESM 2, supplementary tables](https://static-content.springer.com/esm/art%3A10.1007%2Fs00265-024-03452-9/MediaObjects/265_2024_3452_MOESM2_ESM.docx) | 34,631 | `b5014ebf1b18535eec6325084f8cc2a229068788c2e54d1f5a9ca42210e73fc4` |

**Terms.** The article is open access under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Its data statement says all data are in the supplement. Neither file states other terms. CC BY 4.0
allows analysis and adaptation with credit, a license link and a note of changes. **Changes:** codes
counted and cross-tabulated; only aggregate counts are published. The workbook stays outside Git.
Dog codes, dog names, file names and the listener sheets are never published.

## Eligibility and stop rule

Sheet `acoust` only: `pitchm`, `dF`, `cl` as features, `dog` as group, `w` (weight), `g` as sex.
Rows with an empty `dog` cell are footer totals and are dropped.

**Stop rule (from the test specification): stop if `g` is not dog sex.** Made concrete here: `g`
counts as dog sex only if it has exactly two codes, each dog has one code, and the dogs split 30 and
26, as the paper prints (30 males, 26 females).

## Planned design, frozen at this commit, not run

Kept for a later run once per-dog sex is available. Any change then is an amendment.

- Features `pitchm`, `dF`, `cl`, standardized inside training folds. Logistic regression, C = 1,
  balanced class weights, no tuning.
- Arm A: random 5-fold over growls. Arm B: GroupKFold by dog, folds balanced by sex. 20 fold draws
  each, seed 20261222.
- Primary: balanced-accuracy gap A − B, mean over draws, 95% interval from a dog-cluster bootstrap.
- Controls: sex permuted across dogs in arm B, 1,000 draws; meaningless labels (each dog takes another
  dog's sex) under both arms.
- Secondary: dog-held-out AUC for sex from weight alone against weight plus acoustics; difference
  bootstrapped over dogs.
- Falsifier: the gap interval includes 0, so H2 inflation is not shown here. Arm B p < 0.05 would
  contradict T-6's sex null on this source. A secondary interval above 0 would mean sex is coded
  beyond size.
- Forecast: a small gap (about 4 growls per dog, 3 features); held-out sex near chance once weight
  is in.

## Label check, run before this commit

The stop rule was checked interactively before this plan was written. Only codes and counts were read.

- `g` has three codes, `m`, `f` and `g`. Each dog has one. They cover 15, 18 and 23 dogs.
- The paper's methods: "15 individuals were tested with two male strangers ..., 18 dogs were tested
  with two female strangers ..., and 23 dogs were tested with a male and a female stranger."
  So `g` is the test group. No union of the three groups gives 30 or 26 dogs.
- The sheet has a second column also named `g`, coded 1 and 2. It is 1 for every growl of the `m`
  group and 2 for the `f` group, and changes within all 23 dogs of the mixed group. It is the sex of
  the stranger in that test, not of the dog.
- **The stop rule is met. No model will be fitted on this sheet for this question.**

## Audit to publish

A standard-library script will pin the workbook digest and reproduce the counts above. It will also
scan the column names of the other six sheets for a dog-sex column, without printing their values.
The `pairs` sheet's header row holds dog names, so the script reports only its size. Output:
aggregate counts in a JSON file.

## Data already inspected

- Article methods and data statement; ESM 2 text (listener model tables, no column key).
- Sheet `acoust`: header, row count, distinct and missing counts per column; the codes of both `g`
  columns, `t` and `s`; which codes stay constant within a dog; growls per dog and per test; that
  `w` never varies within a dog. Footer rows hold the test totals 106 and 109.
- Header rows of the other six sheets (`Title page` in full). The `pairs` header holds dog names.
- **Not inspected:** any value, mean or spread of `pitchm`, `dF`, `cl` or `w`, or any relation
  between them and any label.

## Independence

[PR #52](https://github.com/lazarevtill/pets2human/pull/52) uses the same workbook for weight from
formant spacing, a separate question. Its plan already maps `g` to the test group and notes that dog
sex is not in `acoust`. This run asks about sex and split inflation, and adds the check that no
sheet holds dog sex. No S01, S02 or S03 data.

## Results

Pending: the audit script and its counts.

## Handoffs and track record

- Track T-6; parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit: this commit.
- Owner @lazarevtill. Data steward, analyst and first checker: Claude Code (Opus 5.5). An
  independent checker agent reviews afterwards.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S68,
  [discovery review](../../DISCOVERY_REVIEWS.md); added with the result.
