# Run: T-73 · among café cats, is surprise at a moved voice larger for the owner's voice than for a familiar cat's call?

- Status: **blocked** (plan frozen in `22179af`; stop rule met; [audit](#audit-results-2026-12-22)
  published, question not scored). The supplements name no café for Experiment 1 cats.
- Species and scope: cats as listeners; one published playback study, reanalysed from its
  supplementary tables. This project plays no sounds to animals.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first checker. An independent
  checker agent reviews the PR afterwards.
- Date: 2026-12-22. Runtime: Python 3.13, standard library only (the plan's pandas and numpy
  were not needed). Command: `python -m experiments.owner_voice_cafe SUPPLEMENT_DIR`

## Plan

**Question.** [Takagi and coauthors (2021)](https://doi.org/10.1371/journal.pone.0257611) played a
voice five times from a speaker outside the room, then once more from the same speaker or from a
second speaker inside the room. Eight blind raters scored each masked clip for "surprise" (0 to 4).
In Experiment 1 (owner's voice; 27 café cats at five cafés and 23 house cats) cats were most
surprised when the same voice came from the new place. In Experiment 2 (a familiar cat's meow;
45 café cats at four cafés) that pattern did not appear. Among café cats only, is the effect of
the new place on surprise larger for the owner's voice than for the familiar cat's call?

**Why the paper does not settle it.** One significant and one non-significant pattern do not show
that two effects differ; that needs a [test of the difference](https://doi.org/10.1038/nn.2886).
The two experiments were fitted separately. Experiment 1 also mixes house and café cats, while
Experiment 2 has café cats only, so housing differs between the two.

**Labels and meaning.** "Surprise" is a human rating of a masked video clip: an observed reaction
of the listening cat, not its intent or a meaning of the sound. "Sound" says whether the test
sound matched the five habituation sounds (same voice or meow, or a different one). "Position"
says whether it came from the same speaker or the other one. Latency is the number of video
frames until the cat's head turns toward the inside speaker.

**Competing explanations**

| Explanation | Prediction |
| --- | --- |
| Cats map the owner's location from the voice, but not a familiar cat's | Experiment 1 location effect larger |
| Cats react to any sound from a new place, whatever it is | Similar location effects |
| Housing explains the published contrast: house cats react more | Difference shrinks to zero among café cats |
| Isolation meows are more arousing and mask a location effect | Experiment 2 has higher surprise in every cell; cannot be separated here |
| Cafés differ (room size, number of cats, rater batch) | Wide café-level spread; handled by resampling cafés |

**Eligibility.** Café cats in the same-sound group (the test sound matched habituation) with both
the same-place and the new-place trial rated. Sound is between cats and place is within cats in
this design.

**Primary metric.** For each eligible cat: mean rating over the eight raters on the new-place trial
minus the same on the same-place trial. Primary: mean of these differences among Experiment 1 café
cats minus the mean among Experiment 2 cats, in rating points.

**Uncertainty.** 95% percentile interval from 10,000 café-cluster bootstrap resamples, seed
20261222. Cafés are drawn with replacement from the union of cafés in both experiments; a drawn
café brings all its eligible cats from both experiments. A cat tested in both experiments then
keeps its pairing automatically. If a resample has no cats in one experiment, it is drawn again.

**Baseline.** The published separate tests: Experiment 1 location by sound interaction
χ²(1) = 5.675, p = .017, same-sound new-place highest; Experiment 2 interaction χ²(1) = 58.98,
with the different-sound new-place cell highest.

**Falsifier.** If the interval includes 0, a reaction specific to the owner's voice is not shown
once housing is matched. If it lies above 0, the claim is supported for these cafés and
recordings only. If it lies below 0, it is contradicted.

**Forecast.** The interval includes 0: few cafés, and cats share cafés.

**Secondary, only if the primary runs.** (1) House versus café cats within Experiment 1, same metric,
cat bootstrap for house cats and café clusters for café cats. (2) Latency to look toward the inside
speaker as the outcome, same contrast, only for cats that looked on both trials.

**Split.** No model is fitted. The reserved data are the rating and latency columns, which no one
in this run has opened. They are scored once, if the stop rule is not met.

**Stop rule (fixed by the planner before any data were opened).** If café identity per cat is
missing, stop at an audit with counts and do not open ratings or latencies.

## Data already inspected before this commit

Article text (methods, results and figure captions). Supplement file headers, cat identifiers,
rater identifiers, condition and trial-order columns, row counts, and the subject tables
(age column not used; housing or café letter; experiments joined; error notes). **No rating or
latency value was read.** These structural facts were seen:

- The rating files map to experiments by their identifiers and counts: S1 Data (`n` IDs) is
  Experiment 1, S3 Data (`v` IDs) is Experiment 2, S2 Data (`c` IDs) is Experiment 3. S4 Data holds
  latencies for all three.
- S1 Table (Experiment 1) gives housing only as "Cat café" or "House". **It names no café.**
  S2 Table (Experiment 2) gives a café letter, A to D, for every cat.
- Experiment 1 rating IDs run from n1 to n55 with gaps; S1 Table runs from N1 to N50. Under the
  same names, the trial losses in the table do not match the ratings. Experiments 2 and 3 match.
- No identifier links a cat across experiments; the tables only list which experiments it joined,
  and their overlap counts differ.

This meets the stop rule. The run will therefore publish only the audit below and a harness for
the primary, tested on synthetic data.

## Audit, frozen

A1. Cats, clips, rater rows and raters per experiment, against the paper's counts.
A2. Housing and café identity available per rated cat, per experiment.
A3. Alignment of rating IDs with subject-table IDs, scored by trial loss (cats with one rated trial
against cats with an error note): agreement under the same names, and under the best renumbering
that keeps the order and drops one table row.
A4. Cats listed as joining both experiments, as counted from each subject table; cafés known to
take part in both.
A5. Clips with a number of rater rows other than eight.
A6. Cats that would be eligible for the primary: Experiment 2 per café; Experiment 1 under the
renumbering of A3, marked as inferred.
A7. Latency file: rows and cats per experiment, and cats missing from the ratings.

Nothing else will be computed from these files in this run.

## Data and terms

- Source S97: Saho Takagi, Hitomi Chijiiwa, Minori Arahori, Atsuko Saito, Kazuo Fujita and Hika
  Kuroshima, "Socio-spatial cognition in cats: Mentally mapping owner's location from voice",
  PLOS ONE 16(11): e0257611, 2021, https://doi.org/10.1371/journal.pone.0257611.
- Terms: the article states the Creative Commons Attribution License
  ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), which allows analysis and
  adaptation with credit. Videos S1 and S2 (s006, s007) were not fetched.
- Files read (SHA-256 of the copies used):
  - s001.docx S1 Table `c2cfc6b7ee37408fe935ce678eb4a9b73f910216e15b73ca505b3b188b0b89d5`
  - s002.docx S2 Table `1db67c7cbe0fd67a56c7aeaa0c891af22fa70a0367c9c6b8d462ed6e6ea8d28c`
  - s003.docx S3 Table `918beae908030f396e352d5b403fef7c009a97f2e4e487a09b3d608adbddd324`
  - s008.csv S1 Data `1451d8fd41f691f6739ef86d57308e427aa6a8a015c14cfa72a3e7f810b47d8b`
  - s009.csv S2 Data `5bc1b5114cc1c62f68026f8f15e499b66ff1840f06ae5322e1b0812857fa1e68`
  - s010.csv S3 Data `5c681e1fc121013efc9a6122d17e22fe8667ec3e102994d962df5ecdf96cf8ce`
  - s011.csv S4 Data `6aaa94ee1eac1b88e55870ca3978a9e99df0f4396243dd65aa4852c58995249d`
  - s004 and s005 (stimulus tables) were fetched; only their captions were read.
- Published outputs: counts and original code only. No supplement rows, cat ages or cat
  identifiers are copied into Git.

## Handoffs and track record

- Track ID: T-73, [PR #73](https://github.com/lazarevtill/pets2human/pull/73), plan commit
  `22179afcfe389ff87333dc75a44969290b2de46acb1002906b6f0ca73559f8c8`. Parent: B01 listener reactions
  ([PR #10](https://github.com/lazarevtill/pets2human/pull/10)) applied the same "test the
  difference" check to dogs; this run applies it to cats and to housing.
- Track owner, data steward, analyst and first checker: Claude Code (Opus 5.5) for @lazarevtill.
  Independent checker: a separate agent, after the PR is opened.
- Output: the [audit JSON](2026-12-22-ext-owner-voice-cafe.json),
  [code](../../experiments/owner_voice_cafe.py) and [test](../../tests/test_owner_voice_cafe.py).
  Unresolved: café identity and the ID key for Experiment 1 (see next test). Next owner: the
  maintainer, for the decision on asking the authors.
- Self-check: the same agent wrote and ran the audit. The control in A3 and the corroboration
  below are checks within one implementation, not an independent replay.
- Records: [LOG.md](../../LOG.md), [S97 use row](../../SOURCES.md#use-log),
  [discovery review](../../DISCOVERY_REVIEWS.md). Proposed impact: no discovery changed.

## Audit results (2026-12-22)

Run once on the pinned files with digests checked. The script drops the rating and latency
columns as it reads each row; no outcome value was printed or used. Counts are from the
[audit JSON](2026-12-22-ext-owner-voice-cafe.json).

| Check | Experiment 1 (owner's voice) | Experiment 2 (cat's meow) | Experiment 3 (electronic sounds) |
| --- | --- | --- | --- |
| A1 cats rated, paper | 49, paper 50 | 45, paper 45 | 47, paper 47 |
| A1 clips, paper | 80 trials (81 labels), paper 82 | 82, paper 82 | 83, paper 83; its four cells add to 84 |
| A1 raters | 8 | 8 | 8 |
| A2 housing in subject table | 27 "Cat café", 23 "House", **no café named** | café A 5, B 5, C 22, D 13 | 24 "Cat café", 23 "House" |
| A3 trial loss agrees under the same codes | 18 of 45 shared codes | 45 of 45 | 46 of 47 |
| A3 best order-keeping renumbering | 1 mismatch, unique | not needed | not needed |
| A4 cats listed in both Experiments 1 and 2 | 14 by this table | 16 by this table (paper text: 16) | |
| A5 clips with other than 8 rater rows | 1 clip split 7 + 1 | none | none; 1 cat's two clips share one order label |
| A6 eligible same-sound cats with both trials | 15; inferred 7 café, 8 house | 20: A 1, B 3, C 9, D 7 | 17 |
| A7 latency file | 50 cats; 1 has no ratings | 45 cats, codes carry a suffix | 47 cats, codes carry a suffix |

**Primary.** Not computed. Experiment 1 names no café for any cat, so the café-cluster interval
cannot be built. This meets the stop rule. Ratings and latencies were not read.

**What else blocks it.**

1. In Experiment 1 the rating codes (n1 to n55, with gaps) are not the S1 Table codes (N1 to N50).
   Under the same names, trial loss agrees for 18 of 45 cats. So the published files do not say
   which rated cat lived in a café.
2. No code links a cat across experiments. The two subject tables disagree on how many cats took
   part in both (14 against 16). Overlaps with Experiment 3 also differ by one in each direction.
3. Cafés A and C supplied cats to both experiments. So the union holds at most 7 cafés, not 9.
4. Even with café names, the primary would compare about 7 Experiment 1 café cats with 20
   Experiment 2 cats, in at most 7 cafés.

**Control (planned within A3).** The same alignment method finds the codes consistent where the
tables and ratings are known to share them: 45 of 45 in Experiment 2. In Experiment 3 the one
miss is the cat whose two clips share one order label (exploratory check). So the method does not
explain the Experiment 1 mismatch.

**Corroboration (planned within A3).** The best renumbering keeps the rating codes in numeric
order and drops one table row. Only one row gives the fewest mismatches. It is exactly where the
one cat that has latencies but no ratings falls in numeric order. One cat still disagrees: it has
one rated trial but no error note.

**Exploratory, decided after the first run.** The first run reported every Experiment 2 and 3 latency
code as missing from the ratings. The latency file writes these codes with a constant
two-character suffix. The script now strips it when no code matches as written, and reports both.
The A1 clip count by condition and the paper's stated total were added at the same time. No
frozen check was changed.

**Synthetic checks of the frozen primary** (tests, not data): the café-cluster interval excludes 0
for a planted difference of 1.5 points (1.12 to 1.96); it covers 0 in 19 of 20 null samples; and
with café-level effects it is 3.6 points wide, against 1.5 when the same cats are resampled one
by one.

## Conclusion

The question is open. The published supplements cannot support a housing-matched contrast
between the owner's voice and a familiar cat's call. This audit says nothing about whether cats
track their owner's location.

**Evidence strength.** Descriptive, complete for the pinned files. Self-checked only.

**Limits.** The renumbering is an inference, not the authors' key; one cat stays unexplained. The
cat ages in the subject tables were not used. The stimulus tables (S4, S5) were not read beyond
their captions. Nothing here tests the paper's own analysis.

**One next discriminating test.** The maintainer decides whether to ask the authors for three
fields: the café of each Experiment 1 cat, the key from rating codes to S1 Table rows, and a
cross-experiment cat key. With them, run the frozen primary once:
`primary()` in the script, with the plan's seed and 10,000 resamples. It would be weak with about
7 cats on one side. A stronger test needs new data in which the same café cats hear both sound
types, collected by a lab with its own approval; this project plays no sounds to animals.

## Reproduction

```
python -m experiments.owner_voice_cafe SUPPLEMENT_DIR > audit.json
python -m unittest tests.test_owner_voice_cafe
```

SUPPLEMENT_DIR holds files s001 to s003 and s008 to s011 from the
[article page](https://doi.org/10.1371/journal.pone.0257611), with the SHA-256 digests above.
