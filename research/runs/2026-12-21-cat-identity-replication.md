# Run: can the "recognizable meow" test be repeated on 23 other cats?

- Status: **blocked**. No clip was played, decoded or scored. This record is a source audit.
- Species and scope: cats; the public recordings of van Toor, Qazi and Paladini (2025)
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) acted as data steward. See the separate checks under Handoffs below.
- Date: 2026-12-21. Runtime: Python 3.11 and 3.13, standard library only
- Command: `python -m experiments.cat_identity_replication TREE.json` (the script's header says
  how to get `TREE.json`)

## Question

A preregistered test asks whether ten cats in one home keep a recognizable meow from one
recording session to another, beyond the background of the same clips. Can the same question be
asked fairly on these completely different cats?

**Answer: not with what is public.** The recordings can be told apart, but no background audio is
documented, no recording has a date, and the terms are unresolved.

This would be a replication, outside the program's family of five primary tests. It would use its
own one-sided 0.05 test. No test was run, so none of that error allowance has been used. The
result of the first test was not known when this was written.

## Source

- Paper: [10.1038/s41598-025-17986-z](https://doi.org/10.1038/s41598-025-17986-z), CC BY 4.0.
- Data: [aster-droide/feline-age-prediction](https://github.com/aster-droide/feline-age-prediction),
  commit `3d02295bef1500d2b2500a124596f77010181391`, 793 cropped clips, labeled CC BY 4.0.
  Git tree of the cropped folder: `6a10ede379615a52441b0b80e9f4783f7b182ebf`. SHA-256 of our sorted
  list of paths, sizes and hashes:
  `17f33616bbdd303708268f764a649bfbca9cc7260165a1769c8e32d082cd9775`.
- We found no earlier use of this dataset to test individual identity. The search was short.

## What blocks the test

### 1. The terms are unresolved

The clips have two origins, and the repository's CC BY 4.0 label is not explained for either.

**Sent in by cat owners.** The paper says participants were told about "consent for research use" and
that the dataset would be published so that researchers can use it "for further analysis". The
consent letter in its Appendix B is narrower: use "for research purposes as part of a deep learning
tool for age estimation of the domestic cat". It does not mention public release, an open license
or other research, and owners may withdraw at any time. We cannot tell which wording governs.

**Taken from Freesound.** The paper says uploaders were contacted about the cats' ages. It does not
say they agreed to new terms. Titles left inside the files point to Freesound for 312 clips from
38 cat codes. On 2026-12-21 the matching Freesound pages showed:

| License on Freesound | Clips | Cat codes |
| --- | ---: | ---: |
| CC0 | 207 | 22 |
| CC BY, credit required | 36 | 5 |
| CC BY-NC, narrower than CC BY unless the uploader agreed to more | 27 | 3 |
| No exact match found | 42 | 9 |

One code appears in two rows. We found no uploader credits in the repository. The authors may hold wider permissions that are not published;
this audit records what is missing from the public record, not a breach.

None of the 23 cats that could be tested carries a Freesound title, so for them everything rests
on the consent letter. Under the [source policy](../../SOURCES.md#source-use-and-attribution),
the audio stays unused until this is settled.

### 2. No background audio is documented

- Clips were cut out by hand around each meow. The paper says noise was sometimes cut out as well,
  so clip length cannot be used as a measurement. The longer original recordings are not published.
- From the file headers, the median clip is 0.70 s (5th to 95th percentile: 0.26 to 1.29 s).
- The first test uses 0.8 s of non-vocal audio per clip. With even 0.3 s of meow, a clip would need
  1.1 s. Only 6 of the 240 clips from testable cats are that long, before asking what they contain.
- The looped copies repeat the same clips and add nothing.

Whether scraps of background survive inside the clips was not checked, because that needs the
audio. No label marks them.

This control cannot be skipped. Most candidate cats have distinct contributor numbers. A stable room
or phone sound could therefore look like a stable voice. Actual homes and phones are unverified.

### 3. No recording has a date

Two recordings of one cat may be minutes or years apart. No date tag exists for any testable cat.
The test could therefore say "across recordings" but not "across sessions".

## What works: recordings can be separated

An earlier plan called these labels unverified. The repository's own code documents the file names:
age, cat, sex with a **recording number**, optional situation, meow number.

| Count | Value |
| --- | ---: |
| Clips / cat codes (the paper says 111 cats) | 793 / 112 |
| Cat codes with ten or more clips | 28 |
| Clips without a recording number | 306 |
| Cat codes with two or more recordings | 25 |
| Removed: two cats under one code; kittens, whose litters were pooled | 1; 1 |
| **Testable cats** | **23** |
| Their clips / recordings / contributors | 240 / 86 / 21 |
| Testable cats with two clips in each of two recordings | 13 |
| Contributors with two testable cats | 2 |

Titles inside the files support the numbering: in all 330 clips whose title follows the same
pattern, contributor and recording number agree with the file name.

Labels that need the authors' correction:

- one identical file is stored under two cat codes;
- one cat code has two ages, and that odd clip shares its source title with a recording of another cat;
- one recording number covers two source files with different sample rates;
- one clip carries the source tags of a different cat code.

## Competing explanations a repeat must separate

| Explanation | Meow, other recording | Background, other recording | Pitch only |
| --- | --- | --- | --- |
| Cats have a stable individual meow | above chance | near chance | above chance |
| Home or phone noise is stable | above chance | above chance | chance |
| Room echo or phone processing colors loud sound only | above chance | near chance | chance |

The first test compared cats sharing one home and headset model. Here the last two rows are much
more likely, and only two contributors have two testable cats. A fair repeat should therefore
require **all three** of: meow above chance, meow above background, and pitch above chance. This is
a proposal, not a frozen plan.

**Falsifier for this audit:** a public table or statement that supplies the items below.

## What would unblock it

From the dataset's authors:

1. **Terms:** for each clip, owner-submitted or Freesound; the Freesound link and license; and
   confirmation that owners agreed to public release and to research beyond age estimation.
2. **Background:** the uncut recordings with start and end times of each meow, or at least 0.4 s of
   non-vocal audio on each side of it.
3. **Recordings:** a table giving each clip's recording, date and time, home and phone; whether one
   recording ever has two numbers; and corrections for the labels above.

The Freesound CC0 clips alone are not enough. Their full recordings are public, but only four cats
have two or more CC0 source files.

## What this decides for the translator

- **If the repeat becomes possible and is positive:** calibrating to each animal would be justified
  beyond one home and one breed.
- **If it is negative:** any signature found in one home should not be assumed for other cats, and a
  shared model stays the default.
- **For now:** a result from the one-home test applies to those ten cats only. Clips collected for a
  translator should keep their background, date and recording ID. Without these, voice and home
  cannot be told apart.

## Already inspected

- File names, sizes and hashes; the paper, its appendix, the repository's code and part of one
  analysis notebook.
- For the 793 cropped files: the 44-byte header and the text tags after the audio, fetched by byte
  range. The audio between them was not requested. Clip lengths were pooled, never listed by cat.
- The looped copies' names end in the clip's average pitch. Sixteen such names were displayed before
  this was noticed. None was tabulated, and the script ignores that folder.
- Freesound pages of the titled clips, for their licenses.

The script reproduces the counts from names and sizes. The header, tag and license findings came
from private scripts, because the tags contain uploader and pet names.

## Limits

- Freesound licenses are those shown on the audit date; an uploader may have changed one.
- Reading the digits of a cat code as the contributor follows the consent letter. At least two
  pairs of Freesound codes share an uploader, so different digits do not guarantee different homes.
- This is a reading of published documents, not legal advice.

## One next discriminating test

Ask the authors of [Russo, Schild and Knörnschild 2025](https://doi.org/10.1038/s41598-025-31536-7)
for recording days and uncut audio. They recorded cats in 12 homes and 2 shelters with one
microphone and recorder, on one to five days each. One shared recorder removes the phone
explanation. Their supplement holds acoustic tables for 14 cats' meows, but no audio and no day
column.

## Handoffs and track record

- Track: replication of [T-9, PR #9](https://github.com/lazarevtill/pets2human/pull/9). T-9's result was
  scored after this agent started and was not shown to it. This record:
  [PR #12](https://github.com/lazarevtill/pets2human/pull/12).
- Track owner: @lazarevtill. Data steward: Claude Code (Opus 5.5). Checker:
  a coordinating agent checked the consent wording against the paper and reran the counts; the
  Freesound license counts were not independently repeated.
- Maintainer replay: the pinned Git tree reproduced the listing digest and counts, including
  112 codes, 23 candidates, 240 clips and 86 recordings. This replay used only the public
  listing. It did not repeat the header, tag or Freesound checks or score any audio.
- Unresolved: contact with either group of authors, which is the owner's decision.
