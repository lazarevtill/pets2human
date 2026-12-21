# Run: can any public cat recordings, other than CatMeows, carry one of the waiting cat tests?

- Status: **supported within scope**. No set found meets every need of any test. Two sets would pass one test under looser readings, given below.
- Species and scope: domestic cats; public sources only. No recording was played, decoded or scored.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
- Date: 2026-12-21. Command: `python -m experiments.source_search cats` lists the registry records. The marks were made by reading.
- Inputs: public pages, licenses, papers and tables of 42 sources, each named with its license in the [decision table](../../experiments/source_audit/cats.csv)

## Answer

**Claim tested: no public set outside CatMeows (S03) meets every minimum need of any waiting cat test.**
The claim holds. All four cat tests still need new recordings, or permission for recordings that already exist.

| Waiting test | Could carry it | Undecided | Cannot |
| --- | --- | --- | --- |
| K1: adjust the context model to each cat (C01) | 0 | 0 | 42 |
| K2: when a context model should decline to answer (C01) | 0 | 1 | 41 |
| K3: time passing or number of calls (T-8) | 0 | 2 | 40 |
| K4: recognizable meow on new cats (T-9) | 0 | 0 | 42 |

The verdicts are the same under both license readings.

## Two readings that would change K2

K2 needs 16 homes and at least three recorded situations.

- **The meow-decoder "wild" list** (S11). It labels 167 cat clips from 125 people on Freesound and Wikimedia Commons. It would pass
  if one uploader counts as one home and a description written at upload counts as "recorded at the time". The plan
  settles neither, so this stays undecided. It would still be a poor test: 83 of the 89 uploaders with a stated
  situation have only one, so a model could learn the recorder instead of the situation.
- **The feline age recordings** (S45). They have 101 contributors and at least three situations. But situations are noted for only
  6 to 12 contributors, depending on how the file names are read. The plan asks for 16 homes "for the test" and for training, and a
  home with no recorded situation can serve neither. Counting the two numbers separately would pass K2, on the authors' license only.

## Closest sources, and what each lacks

| Source | Would help | Missing |
| --- | --- | --- |
| Meowsic, Lund University (S04): 34 homes, 7 recurring situations | K2, K3 | The recordings, and terms for others to use them |
| Russo and coauthors, Berlin (S40): 27 cats from 12 homes and 2 shelters | K3, K4 | The recordings: only sound measurements are published. 10 of 14 meowing cats appear to have two dates with two or more meows |
| Hirsch and coauthors, Lund (S61): 19 cat–person pairs | K2 | Release: a CC BY-NC set is planned but not out |
| Animal Sound Archive Berlin (S62) | K4 | A way to tell most cats apart: few are named, and only 4 to 6 places are homes. Two databases also state different terms for the same files |
| Thesis videos of multi-cat homes (S63), CC BY-NC 4.0 | K3 (undecided) | Homes, dates and whether the cats call at all; the thesis was not read |

## What was searched

The question, needs, search terms and check are in the [frozen plan](../../experiments/source_audit/plan-cats.md)
and its [amendment](../../experiments/source_audit/plan-amendment-1.md).

| Search | Found | Kept |
| --- | --- | --- |
| Web: 12 fixed queries, first 20 results each | 240 results | 85 results about 30 sources, plus 4 from one reference step. 155 dropped: 143 on CatMeows or built on it, 7 without cat recordings of their own, 5 on other subjects |
| Registries: DataCite and Hugging Face, fixed queries | 352 records | 16 records about 8 more sources. Of the rest, 16 were already found, 5 are general animal-sound sets, 3 are CatMeows and 312 show no cat recordings by title |

The registry marks are [listed by record](../../experiments/source_audit/cats-registry.csv). The downloaded registry list has SHA-256
`d5f58297`…; it changes as records are added, so a later run will not match it exactly.
The search now follows only DataCite's own next links and stops with an error on a repeated page or after 100 pages. It never follows a redirect,
for either registry. These limits were added after review. Rerun with them, it returned the same 352 cat and 399 dog records. A second rerun that evening
added one record to each list, a new simulation of pet-food supplements without recordings.

**License marks.** Column `S1` needs both terms and no gap in who could grant them. Column `S1_licence_basis` follows
[the owner's rule for DogSpeak](../../SOURCES.md#s01-dogspeak-reuse): the authors' license is enough for local, non-commercial analysis with credit.
A missing license fails both. This is a project reading, not legal advice.

## Check

A second agent got the plan and the source list without the decisions, and marked 17 sources again. For the 11 found by the web
search, 99 marks can be compared: **89 agree and 10 differ. One is a test verdict**: the meow-decoder list on K3, "cannot" against
"unknown", kept as unknown. The other nine concern terms, access or grouping. The table keeps the stricter mark for a need
and the more open verdict for a test. The other six came from the registries and were marked by the checker and the track owner.

The checker first counted 10 records in the Berlin archive, which is one page of results. The full export has 147. No verdict depends on it.

## When it was frozen

The plan's SHA-256 (`52a5f79ce5a3ff7a4201b909ff415c1c338a101f99532f5fb4149541a5a60c58`)
was written to the project tracker before the first search. The commit came later. By then the
data steward had begun the web search, but the track owner had seen none of its results.
The registry list had been downloaded, with only its counts seen.

## Deviations and limits

- The data steward ran eight extra lookups to find the data pages of sources already kept. They are counted in the four sources above, not as new queries.
- Most pages and listings were saved before their terms were checked, and the terms of the Freesound and Wikimedia
  description text were not checked at all. Only counts from them are used here. The copies are deleted. No sound file was downloaded.
- The search tool's optional "objective" text was left empty, so the fixed queries ran as written.
- Registry records were first screened by title alone. A cat set with an unclear title could be missed.
- Many sources were judged from their public pages, not from every file. Some university search pages did not load.
- Counts of uploader situations and of two-date cats come from file names and short descriptions, so they are approximate.
- Web search covers English best and changes over time. "Not found" means not found here.
- Nobody was contacted.

## Next test

Ask the Lund group for access to Meowsic under stated terms. On paper it is the only set with enough homes and situations for K2.
The maintainer decides whether to write to them.

## Handoffs and track record

- Track: T-18, [PR #18](https://github.com/lazarevtill/pets2human/pull/18). Plan commit: `bf6eec4`. Parents: [C01](2026-12-21-c01-household-handle-control.md), [T-8](2026-12-21-cat-call-order.md) and [T-9](2026-12-21-cat-identity-one-household.md)
- Track owner, registry screening and write-up: Claude Code (Opus 5.5). Data steward for the web search: a second Claude Code agent. Checker: a third, which did not see the first decisions. All three are the same model, so they may share blind spots.
- Independent check: 17 of 42 sources marked again. The other 25 were read once.
- Shared records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none.
