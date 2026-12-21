# Run: can any public dog recordings we have not used carry one of the waiting dog tests?

- Status: **supported within scope**. No set found meets every need of any test. One comes close and stays undecided.
- Species and scope: dogs; public sources only. No recording was played, decoded or scored.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5)
- Date: 2026-12-21. Command: `python -m experiments.source_search dogs`, a script added with the [cat audit](https://github.com/lazarevtill/pets2human/pull/18), lists the registry records. The marks were made by reading.
- Inputs: public pages, licenses, papers and event tables of 58 sources, each named with its license in the [decision table](../../experiments/source_audit/dogs.csv)

## Answer

**Claim tested: no public set outside S01, S02 and S30 meets every minimum need of any waiting dog test.**
The claim holds: none was found. One set comes close and stays undecided:

> *Dogs tuned to conspecific vocalizations*, [Animal Cognition 29:62](https://doi.org/10.1007/s10071-026-02074-0), 2026 (S51). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Event table only.

It has 40 listening dogs. Each heard grunts from three different dogs, plus human, chimpanzee, violin and noise sounds.
Three coders marked from video whether the dog reacted. 107 of 120 dog-grunt trials, from 36 dogs, have an agreed mark
both before and after the grunt.

**Why it is undecided.** Test G4 needs caller and listener told apart. The table identifies the listener, but not which recording or caller
was played in each trial, so the two cannot be paired. An unknown need never counts as met.

**What it could still show.** Read only as "did the listener react more after a dog grunt than after the noise before it", the table is usable. That is a weaker question:

- "Before" is the reaction to the noise played just before the call, not what the dog was doing on its own.
- A few unusual recordings cannot be ruled out, because no recording is named.
- Grunts are the only dog sound, and the paper does not say whether coders knew which sound was playing.
- The paper already reports its result, so a new test on this table would not be a fresh prediction.

## Result by test

| Waiting test | Could carry it | Undecided | Cannot |
| --- | --- | --- | --- |
| G1: compare pant detectors with equal numbers of guesses (D01) | 0 | 1 | 57 |
| G2: breed or body size on dogs outside DogSpeak (T-6) | 0 | 5 | 53 |
| G3: does a dog answer a human voice (B01) | 0 | 1 | 57 |
| G4: what a listening dog does next (B01) | 0 | 3 | 55 |

No source could carry a test under either license reading. Under the strict reading, two of the five
undecided G2 sets drop out, because nothing shows that the video owners agreed.

**Undecided, and what would settle each**

Seven sources have an undecided mark for at least one test. That gives ten undecided source–test pairs
because The Sounds of Play appears under all four tests.

| Source | Test | Missing |
| --- | --- | --- |
| [The Sounds of Play](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7612027), preprint | all four | Full text not read. It may describe the S02 recordings |
| [Dogs tuned to conspecific vocalizations](https://doi.org/10.1007/s10071-026-02074-0) (S51), CC BY 4.0 | G4 | Which recording and caller each dog heard |
| [Cross-modal perception of puppies and adult dogs](https://data.mendeley.com/datasets/6skk6w8tnb/1) (S53), CC BY 4.0 | G4 | Files sit behind a browser check and the paper behind a paywall |
| [Canine Age Transition set](https://huggingface.co/datasets/ArlingtonCL2/Canine-Age-Transition-Vocalization-Dataset) (S52), CC BY-NC-SA 4.0 | G2 | 13 German Shepherds and 21 Labradors, but some may also be in DogSpeak and the original video IDs were removed |
| [Barkopedia Dog Vocal Detection](https://huggingface.co/datasets/ArlingtonCL2/Barkopedia-Dog-Vocal-Detection), CC BY-NC-SA 4.0 | G2 | Whether one channel means one dog, and which channels are in DogSpeak |
| [Agonistic growls study](https://doi.org/10.1007/s00265-024-03452-9), CC BY 4.0 | G2 | Breed for each of 56 dogs; size is given. Only sound measurements are shared, which may not be enough |
| [Two Mescalina sets with Mudi barks](https://www.sciencedirect.com/science/article/abs/pii/S0376635724000433) | G2 | Terms, access and dogs per breed; only the abstract was readable |

**Near misses:** a [howl playback study](https://doi.org/10.1038/s42003-023-04450-9) (the caller is a wolf); a
[whine study](https://doi.org/10.1371/journal.pone.0152920) (no behavior recorded before the call); and
[play pants](https://escholarship.org/uc/item/8t78q9xk) and a [74-dog bark set](https://aclanthology.org/2024.lrec-main.1432/)
offered on request without published terms.

## What was searched

The question, needs, search terms and check are in the [frozen plan](../../experiments/source_audit/plan-dogs.md)
and its [amendment](../../experiments/source_audit/plan-amendment-1.md).

| Search | Found | Kept |
| --- | --- | --- |
| Web: 13 fixed queries, first 20 results each | 260 results | 134 results about 47 sources; 126 dropped (87 on S02, 36 on S01, 3 on dolphins) |
| Registries: DataCite and Hugging Face, fixed queries | 399 records | 20 records about 11 more sources. Of the rest, 30 were already found, 5 are general animal-sound sets, 2 are excluded by the plan and 342 show no dog recordings by title |

The registry marks are [listed by record](../../experiments/source_audit/dogs-registry.csv). The downloaded registry list has SHA-256
`a6a522e2`…; it changes as records are added, so a later run will not match it exactly.

**License marks.** Column `S1` needs both terms and no gap in who could grant them. Column `S1_licence_basis` follows
[the owner's rule for DogSpeak](../../SOURCES.md#s01-dogspeak-reuse): the authors' license is enough for local, non-commercial analysis with credit.
A missing license fails both. This is a project reading, not legal advice.

## Check

A second agent got the plan and the source list without the decisions, and marked 19 sources again. For the 16 found by the web
search, 144 marks can be compared: **137 agree and 7 differ. One is a test verdict**: the growls study on G2, "cannot" against "unknown if
the sound measurements are enough", kept as unknown. The table keeps the stricter mark
for a need and the more open verdict for a test. The other three came from the registries and were marked by the checker and the track owner.

The two readers counted 108 and 107 trials with usable behavior labels in S51. A third count gave 107.
These counts do not supply the missing caller or recording for any trial.

A fourth agent then compared this record with the tables and the checker's notes. It found the growls disagreement, which had been
recorded as agreement, and the unchecked spectrogram set listed below. Both are corrected or disclosed here.

Both readers first marked S51 as able to carry G4, and the draft called the claim narrowly contradicted. Maintainer review pointed out that
the caller is unknown for each trial, so the mark is now undecided and the claim holds. The 144 comparisons above are the original marks.

## When it was frozen

The plan's SHA-256 (`ea907490b6bedf0228cc4be0584bdaee7415e5229a4d0b3924cb82d40a39ae78`)
was written to the project tracker before the first search. The commit came later. By then the
data steward had begun the web search, but the track owner had seen none of its results.
The registry list had been downloaded, with only its counts seen.

## Deviations and limits

- Files without a stated license were opened before their terms were checked: two OSF folders (one with the data tables of a
  [puppy-whine study](https://doi.org/10.1073/pnas.2316818121)) and a short text key on the Internet Archive. They were deleted.
  No verdict rests on them: that study fails on its missing license and on what its paper says. No sound file was downloaded.
- One OSF folder was reached through a view-only link printed in its paper. One unrelated page was opened by mistake.
- The search tool's optional "objective" text was left empty, so the fixed queries ran as written.
- One registry set should have been marked again under the plan's rule and was not: spectrograms of barks from 7 dogs. It is far below every test's floor.
- Registry records were first screened by title alone. A dog set with an unclear title could be missed.
- Many sources were judged from their public pages, not from every file. The table says what was not opened.
- Web search covers English best and changes over time. "Not found" means not found here.
- Nobody was contacted.

## Next test

Ask the S51 authors for the recording and caller of each trial. That would settle this set, and show whether dogs react to grunts in general or
to a few recordings. The maintainer decides whether to write to them. The other three tests need new recordings or terms.

## Handoffs and track record

- Track: T-19, [PR #19](https://github.com/lazarevtill/pets2human/pull/19). Plan commit: `f547a71`. Parents: [D01](2026-12-21-d01-pant-boundaries.md), [T-6](2026-12-21-dogspeak-split-inflation.md), [B01 playback](2026-12-21-dog-call-reactions.md) and [B01 human voice](2026-12-21-b01-vocal-contingency.md)
- Track owner, registry screening and write-up: Claude Code (Opus 5.5). Data steward for the web search: a second Claude Code agent. Checker: a third, which did not see the first decisions. All three are the same model, so they may share blind spots.
- Independent check: 19 of 58 sources marked again. The other 39 were read once.
- Shared records: [log](../../LOG.md), [sources](../../SOURCES.md), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none.
