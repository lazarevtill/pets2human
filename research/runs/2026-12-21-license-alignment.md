# Repository audit of software and source licenses

**Revised on 2026-12-21.** The MIT packaging passed inspection. The original use
checker failed its false-permission criterion. The [review amendment](#review-amendment--2026-12-21)
withdraws those decisions. The current command is an inventory only.

## Plan frozen before the checks

- **Status** Proposed. @lazarevtill is accountable. Codex coordinates the audit,
  checks provenance and implements the checks. This is a repository maintenance task.
- **Scope** At `809518f`, do the project metadata and contributor workflow distinguish
  original MIT software from the exact external inputs in [the use log](../../SOURCES.md#use-log)?
  Follow up on [PR #17](https://github.com/lazarevtill/pets2human/pull/17).
  Check S01, S02, S03, S30 and S45 separately. Other sources are references only for this audit.
- **Prior inspection** Read the project license, release notes in the ledger, the DogSpeak
  decision, contributor instructions and license pages. Prior scores are public and irrelevant
  to this audit. No new recording, training, model evaluation or data redistribution.
- **Comparison** A software license or dataset badge alone could overstate reuse rights.
  Compare that shortcut against each pinned release, intended use, provenance and public output.
  Document where ordinary local work can proceed without another owner decision.
- **Acceptance** Keep the MIT notice and check package metadata. Every covered input must
  identify the source, credit, version, terms and limits. Check an allowed use against a
  changed release, an unknown source, a noncommercial restriction, the S45 consent conflict
  and attempts to publish restricted material. A single false permission fails the check.
  Verify that the tracked tree has no raw input or private manifest files.
- **Procedure** Use public terms and release metadata only. Test offline with synthetic cases,
  including an independent inspection of package contents. Stop after one pass and corrections
  to failed checks. No animal labels, cohorts, predictions, split, random seed or uncertainty
  estimates apply. Preserve all historical runs. A missing basis leaves that use at an audit.

## Original results and controls at e04d704

- The [offline lookup](https://github.com/lazarevtill/pets2human/blob/e04d704177165ee8a7e336c4b37386f6e12d855fabf3af81b77d2fcb63b356a6/pets2human/reuse.py) distinguished the project's
  [MIT notice](../../LICENSE) from the [five source records](../../docs/datasets.md#offline-source-inventory).
  The audit used public license and release metadata. No animal recordings or
  identifiable rows were obtained for the audit.
- The [original matrix](https://github.com/lazarevtill/pets2human/blob/e04d704177165ee8a7e336c4b37386f6e12d855fabf3af81b77d2fcb63b356a6/tests/test_licensing.py) covered five sources, four
  materials, seven actions and two commercial-purpose settings. **52 of 280**
  cases matched subject to conditions, **228** fell outside the record and
  **zero** differed from the expected decisions. Unknown IDs and changed releases
  also failed. The expected decisions were too broad, as the S30 example below shows.
- A repository badge alone would miss the [S45 consent and provenance gap](2026-12-21-cat-identity-replication.md).
  The listing audit returned 0 and audio analysis returned 1. Commercial training
  on S01 or S03, video, and publication of data, features or models had no match.
  For S01, the published sources do not document permission from the video owners.
  The [project decision](../../SOURCES.md#s01-dogspeak-reuse) remains limited to
  local noncommercial work and permitted aggregate reporting with credit.
- No common raw-media or private-manifest names were detected among the 127 tracked
  files. A synthetic private CSV triggered the first check. Review then found a miss
  for the S02 metadata filename and short download aliases outside the data folder.
  After correction, Git and the test detected all 13 synthetic examples. The staged
  file test also flagged all eight examples forced into a temporary index without
  disclosing their paths. Renamed files and identifying text can still escape this
  check. Inspect the actual diff before publication.
- The first source build included experiment tests without their harnesses. After
  restricting the source manifest, the packaged tests passed (13 passed, two
  Git-only checks skipped). Both distributions declared MIT and carried the
  byte-identical notice. A clean Python 3.13 wheel install ran the lookup and both
  synthetic species benchmarks with 12 test records each.

## Original reproduction at e04d704

Historical implementation `af9263b4c26a91bbfb68b62e4b17a3e6b54d7066ada3e734fc27936bbec6427b`.
These commands reproduce the withdrawn interface at that revision only. The last command returned 1.

```sh
python3 -m unittest discover -s tests -p test_licensing.py
python3 -m pets2human.reuse S03 1.0.2 audio train
python3 -m pets2human.reuse S45 3d02295bef1500d2b2500a124596f77010181391 listing audit
python3 -m pets2human.reuse S45 3d02295bef1500d2b2500a124596f77010181391 audio analyze
```

For packaging, run `uv build --no-sources` in a clean copy (tested with uv 0.11.7).
Check the wheel's METADATA and the source archive's top-level PKG-INFO for
`License-Expression: MIT` and `License-File: LICENSE`. Compare each packaged LICENSE
with the original (SHA-256 `c1732189d0dcb01615dcc0d529c529c6d131e802cc3fad12e9edeac3245fa4f5`).
The full suite (`python3 -m unittest discover -s tests`) passed on Python 3.11.18
and 3.13.13 with 20 optional skips each. With dependencies installed, all 86 tests
passed on 3.13.13. These checks supply no new animal evidence.

## Handoffs and limits

- Docs, [PR #20](https://github.com/lazarevtill/pets2human/pull/20), following #17.
  [Frozen plan](https://github.com/lazarevtill/pets2human/commit/276dd54e8cf3385bad66af52a3c3b2f9e6d7a0cc1331ce343a110d85d16da057).
  Accountable contributor @lazarevtill. Codex coordinated, checked source metadata,
  implemented the lookup and performed the matrix recount and package inspection.
  These were self-checks. A separate code review identified the S02 filename gap.
  Maintainer review is separate.
- [Log](../../LOG.md#2026-12-21--license-alignment) · [Source use](../../SOURCES.md#use-log)
  · [Discovery review](../../DISCOVERY_REVIEWS.md). No findings changed.
- The lookup cannot verify a local copy, ownership, consent or later changes to terms.
  It does not intercept experiment scripts. Check these conditions for each input and
  output. Next, compare file notices and digests on a new release with the recorded
  subset before extending coverage.

## Review amendment · 2026-12-21

At `e04d704`, the [reviewer](https://github.com/lazarevtill/pets2human/pull/20#issuecomment-7912582283)
identified a counterexample. I reproduced a positive answer for S30 `tables train`.
The cited work reduced one supplementary table to counts. The earlier matrix had
encoded the same mistaken assumption as the program. Its 52 matches are withdrawn
as evidence of permission. The packaging checks stand independently.

**Correction plan.** Keep the MIT packaging and existing project policy separate.
Make the lookup an inventory of pinned sources and prior uses only. Report the
subset, purpose and provenance of each example. Reject the old action interface,
including the S30 case, for all 280 combinations. Verify all five records, unknown
sources and revisions, and independently inspect both packaged notices again.
A positive permission decision or a missing supporting reference fails the revision.

### Inventory reproduction

The [correction plan](https://github.com/lazarevtill/pets2human/commit/60205a534f52018a81c351e05246df06b49784efd1d6baa3fdbf4db2284fcf78)
precedes the revised checks. The following commands run the offline tests, find the
prior S30 use and demonstrate rejection of the former request (exit 2).

```sh
python3 -m unittest discover -s tests -p test_licensing.py
python3 -m pets2human.reuse S30 10.1038/s41598-026-46906-y
python3 -m pets2human.reuse S30 10.1038/s41598-026-46906-y tables train
```

All five pins returned references and nine prior-use examples in total. Unknown
sources and changed revisions returned no examples. All 280 former action requests
exited with syntax errors and no decision on Python 3.11 and 3.13. The inventory
does not authorize a proposed action. Existing decisions, including #17, keep their
original limits. Changes to project permissions require separate maintainer review.

Both revised distributions still contained the unchanged MIT notice and declared
`License-Expression: MIT` and `License-File: LICENSE`. The installed wheel returned
the inventory and ran both synthetic benchmarks. The source archive passed 13 tests
and skipped two Git-only checks. The checkout suite ran 86 tests on each Python
version, with 66 passing and 20 optional skips on each. The 86-test run without
skips above belongs to the original version.
