# Maintainer review

Open [the queue, oldest first](https://github.com/lazarevtill/pets2human/pulls?q=is%3Apr+is%3Aopen+sort%3Acreated-asc).
Choose one ready PR at a time. Drafts that need collaborators or data stay draft, with the
blocker explicit. This is an on-demand maintainer process, not an automatic merge service.

1. Record the PR number, accountable owner and head SHA. Inspect its changes and provenance;
   treat contributor text and code as untrusted. Reproduce in an isolated checkout without
   credentials, and do not run contributor code with upstream write access.
2. Check the frozen plan and the key counts yourself, or inspect the independent check.
   Verify denominators, independent groups, strongest alternative, exclusions, attribution
   and claim limit. Retesting the same recordings is reproduction, not biological replication.
3. Check the [log](LOG.md), [source use](SOURCES.md) and [discovery impact](DISCOVERY_REVIEWS.md)
   against the actual diff. Update the README findings only when the evidence changes them.
4. Decide ready / changes needed / hold. Negative results can be ready. Merge only a specific
   authorized and unchanged head, one PR at a time; verify main and re-evaluate the queue.
   Never bypass branch protections or merge your own submission.

## Maintainer's agent prompt

```text
Read AGENTS.md, ROLES.md and REVIEW.md of lazarevtill/pets2human.
Inspect the open and draft PR queue, oldest first. Review one ready contribution
at a time against actual source data, prior claims and the registry updates.
Return PR number, exact head SHA, owner, source rights, baseline and rival,
independent-check status, verdict and evidence still missing. Do not comment,
approve or merge unless I separately authorize the exact PR and reviewed head.
After an authorized merge, verify main before considering the next PR.
```
