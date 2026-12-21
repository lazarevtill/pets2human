---
name: autoresearch
description: Run one bounded pets2human dog or cat reproduction, falsification, or source audit and return evidence another researcher can check.
---

# pets2human autoresearch loop

1. **Orient.** Read the root AGENTS.md, the protocol and the species track. Inspect
   existing results, code and available data. Pick one species, target label and
   comparison, not a generic accuracy chase.
2. **Freeze.** Write a local [run record](../../../research/runs/_template.md) before
   fitting: hypothesis, rival explanation, predictions, falsifier, primary metric,
   splits, controls, seed, duration/resource budget and stop condition. Use the
   smallest meaningful experiment; default to one baseline and one comparison.
3. **Admit.** Pin the dataset source/version and confirm license and permission. Check
   class/group support, allowlisted inputs, session/source overlap and duplicate
   signals. Unknown provenance or missing groups block scientific claims. In this
   case prepare an audit, or prove only the offline plumbing on synthetic data.
4. **Run.** Capture the commands, tool versions, split rule and result hashes for
   public reproducible files only. Keep animal/owner/source overlap out of validation
   and test, and do not rerun until a favorable score appears. For real data,
   thresholds may be chosen on validation only. Keep local artifacts payload-free.
5. **Challenge.** Try the one control that most directly tests the rival explanation,
   such as background-only, group-shuffled labels, or source-held-out evaluation.
   Compare on matching splits and report both outcomes, coverage and failure modes.
6. **Submit one contribution and stop.** If the current user task includes the
   README launch prompt or the explicit launch block, no second confirmation is
   needed within that scope: push one dedicated branch in the contributor's fork,
   then open or update one PR to `lazarevtill/pets2human:main`. Include the run
   record and [PR details](../../../.github/pull_request_template.md); return the
   verified PR URL. Negative and inconclusive findings are valid. A blocker
   merits a PR only if there is a reproducible audit or concrete artifact to review.
   If access is missing or the task is local-only, return a patch and complete
   PR title/body. Never merge, touch upstream main, or start a background run.

These are experiments on existing authorized records. No animal interventions,
real-time animal diagnosis, or inference of an English sentence from a class label.
