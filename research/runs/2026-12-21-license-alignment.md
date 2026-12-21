# Repository audit of software and source licenses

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
