# Run: does a random growl split overstate sex recognition on unheard dogs?

- Status: **blocked before scoring.** The stop rule below was met in the label check: the sheet's `g`
  column is the test group (the sex of the two strangers), not the dog's sex. Nothing was scored.
- Species and scope: dogs; one lab table of measured growls (56 dogs, one recording setup). Sex is
  dog metadata, not situation, intent or meaning.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.5)
  acts as owner, data steward, analyst and first checker. An independent checker agent reviews later.
- Date: 2026-12-22. Runtime: Python 3.13, standard library only for the audit.
- Command: `python -I experiments/growl_sex_label_audit.py 265_2024_3452_MOESM1_ESM.xlsx > OUT.json`
- Plan commit `901bd4a`. Track T-6, parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6);
  [PR #55](https://github.com/lazarevtill/pets2human/pull/55).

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
[2016 study](https://doi.org/10.1007/s10071-016-1019-9). Proposed source ID **S180**, the same ID
[PR #52](https://github.com/lazarevtill/pets2human/pull/52) proposes for this article (first proposed as S68, which PR #50 had already taken for another source).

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

## Results, 2026-12-22

**The question cannot be asked of this workbook: it holds no dog sex.** The `g` column the plan
would have used is the test group. Nothing was scored and no model was fitted.

The audit script and its [output](2026-12-22-ext-growl-split-sex.json) are committed together after `901bd4a`.
Output SHA-256 `3376f3cd00a368562e995c3f372e844ecdd0698bd78d76f8948b871901d8aae1`.

| Check | Sheet | Paper | Reads as dog sex? |
| --- | --- | --- | --- |
| Growls, dogs | 215, 56 (47 dogs with 4 growls, 9 with 3) | 215, 56 | |
| Growls per test | 106, 109 | 106, 109 | |
| First `g`: dogs per code `m`, `f`, `g` | 15, 18, 23; one code per dog | 15 with two men, 18 with two women, 23 with one of each | No: three codes |
| Dog totals reachable by joining codes | 0, 15, 18, 23, 33, 38, 41, 56 | 30 males, 26 females | No: 30 and 26 are unreachable |
| Second `g` (1 or 2) by group | 1 for all `m` growls, 2 for all `f`; changes within all 23 mixed dogs | the stranger's sex differs between the two tests in the mixed group | No: not constant within a dog |

**Second route: the authors' own column names.** Added after the plan commit, so exploratory. It
reads only sound names and two code columns, and scores nothing. The playback sheet `data` lists each played growl
with columns named `group1`, `s_gender1`, `group2` and `s_gender2`. All 215 growls of `acoust` appear
there. For all 215, the first `g` equals `group` and the second `g` equals `s_gender`. So the first
`g` is the stranger pairing and the second is the stranger's sex.

**No dog sex anywhere in the workbook.** Column names of all seven sheets were read. The last 58
of the 98 `data` columns were first read after the plan commit. Rows include the header row.

| Sheet | Rows | Sex or gender columns | Whose |
| --- | --- | --- | --- |
| `subjects`, `subject final` | 546, 273 | `sex` | listeners: the other columns are survey items (country, `doglove`, browser, age) |
| `data` | 10,203 | `sex`, `ownergender`, `s_gender1`, `s_gender2` | `sex` sits among the same listener items; `s_gender` is the stranger's. Per-growl dog fields end in 1 or 2 (`name1`, `size1`, `group1`); none is sex |
| `Sheet5` | 7,838 | none | a trial log |
| `pairs` | 57 | not reported | its header row is dog names; only its size is published |
| `Title page` | 9 | none | title and authors |

**Controls.** The tests run the same audit on synthetic workbooks. A true two-code sex column with 30
and 26 dogs passes the rule. Three stranger groups of 15, 18 and 23 fail it, and the dog names of a
fake `pairs` sheet are not echoed. A changed header or digest stops the script.

**Self-check.** The counts were first taken with separate scratch scripts before the plan commit.
The committed script reproduced them. The same agent wrote both, and the committed reader grew out
of the scratch reader, so this is a self-check. The playback-sheet match is a second data route.

**Evidence strength.** Strong for the label reading: three separate lines agree (the paper's group
counts, the code structure within dogs, and the authors' named columns for every growl). Nothing
about dogs is claimed.

## Limits

- The paper does not define the sheet codes. The reading rests on its methods text and on the
  authors' column names in another sheet.
- The header scan reads names, not contents. A dog-sex field under an unrelated name would be missed.
  All column names were read by eye as well; none looked like one.
- The planned design was not run, so this says nothing about split inflation or about sex in growls.
- Anyone reading `g` as sex would test the stranger pairing instead. Bálint and coauthors (2016)
  report lower growl pitch and formants towards men in some households, so such a test could look
  positive for the wrong reason.

## Next discriminating test

Obtain the sex of each of the 56 dogs, keyed to the `acoust` dog codes, and run the frozen design
above unchanged. The maintainer decides whether to ask the authors. This run contacted no one.

## Reproduce

```
python -I experiments/growl_sex_label_audit.py 265_2024_3452_MOESM1_ESM.xlsx > OUT.json
python -m unittest tests.test_growl_sex_label_audit
```

The script checks the pinned SHA-256 before parsing and stops on a different file or header. It
prints aggregate counts only. About 7 CPU seconds (49 s on a busy shared machine).

## Handoffs and track record

- Track T-6; parent [PR #6](https://github.com/lazarevtill/pets2human/pull/6); plan commit `901bd4a`;
  [PR #55](https://github.com/lazarevtill/pets2human/pull/55).
- Owner @lazarevtill. Data steward, analyst and first checker: Claude Code (Opus 5.5), one agent in
  all roles. An independent checker agent reviews afterwards.
- Outputs: the run record, the [audit JSON](2026-12-22-ext-growl-split-sex.json), the
  [script](../../experiments/growl_sex_label_audit.py) and its [test](../../tests/test_growl_sex_label_audit.py).
  Unresolved: per-dog sex for the 56 dogs.
- Check so far: self-check only. No fresh-data replication.
- Records: [log](../../LOG.md), [sources](../../SOURCES.md) S180,
  [discovery review](../../DISCOVERY_REVIEWS.md): no discovery changed.
