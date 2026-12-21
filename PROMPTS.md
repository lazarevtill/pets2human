# Prompts for research agents

Give the agent a checkout of [lazarevtill/pets2human](https://github.com/lazarevtill/pets2human).
The [README prompt](README.md#give-a-task-to-your-agent) is ready to paste and already
includes PR authorization. For a targeted task, paste one scenario below **and** the
launch block at the end of this page. The scenario alone can be run locally without publishing.

For all scenarios, follow the [automatic reuse checks](docs/datasets.md#automatic-reuse-checks)
before obtaining data and before publishing results. Use a documented basis without another
owner decision. If terms conflict, continue with permitted sources or a concrete audit.
Publication still requires the authorization below.

## 1. Choose and test a hypothesis

```text
Work in the pets2human repository. Read AGENTS.md and follow
.agents/skills/autoresearch/SKILL.md. Pick one species and the smallest test that
distinguishes two plausible explanations of the same observation. State each
prediction and the falsifier before running. Use only authorized existing data;
group by animal and recording source and compare with a relevant control.
If the dataset is not usable, produce a source/label audit and a runnable local
reproduction plan instead of inventing a result. Record commands, counts,
uncertainty, and a negative or inconclusive result if applicable. Finish with
a PR-ready patch, run record and PR text.
```

## 2. Cats: test whether context transfers to an unseen household

```text
Follow AGENTS.md and the cat track. Audit the pinned CatMeows version and
permissions, then freeze train/validation/test groups so no cat, owner, or
original sequence crosses a boundary. Compare a simple meow-only baseline
against label priors and a non-vocal/background-only control with matched
splits. Report macro-F1, per-class and group counts, confusion, and grouped
uncertainty where supported. Note if trimmed audio makes the background-only
comparison impossible. If no justified split has enough groups/classes, report
feasibility only. Use no synthetic result as evidence about real cats.
```

## 3. Dogs: reproduce vocal-event segmentation, not intent decoding

```text
Follow AGENTS.md and the dog track. For an authorized annotated play corpus,
pick one event definition. Freeze a dog/session-held-out split and boundary
tolerance. Compare a simple energy or duration baseline with one justified
alternative. Report event-level precision and recall and failure examples as
aggregate summaries. Do not train on or publish private recordings. Do not
reinterpret DogSpeak identity, breed or sex labels as situation or intent.
If the required annotation or permission is absent, report the exact blocker
and leave a reproducible audit and test plan.
```

## 4. Red-team a claim or reproduce an existing result

```text
Read AGENTS.md and select one existing claim. Pin the commit and data version;
rerun the original command without changing its splits, then try one skeptical
control (e.g. owner/room/audio overlap audit, background-only, group-level label
shuffle, leakage-safe re-split, or alternate annotation rule). State what each
outcome would support before running. Report reproduced, contradicted,
inconclusive or blocked, with command output and scope. Prepare a local patch and
PR text, and do not change the original claim without evidence.
```

## Launch with one pull request

Append this block to any targeted prompt when you want the agent to run it and submit
the result in one pass. The block is the authorization; there is no separate approval round.

```text
By giving you this task, I authorize you to create or use my GitHub fork of
lazarevtill/pets2human, push one dedicated branch there, and open or update one PR
against lazarevtill/pets2human:main. Do not wait for a second confirmation for
these steps. Do not push to upstream main, merge, or publish private data.
Reuse an open PR for the same branch and contribution. Include a run record,
hypothesis and falsifier, source/version and license, split and leakage controls,
exact commands, baseline and comparison results, limitations, and how to reproduce.
Negative and inconclusive results belong in a PR. For a data blocker, submit
only a reproducible audit or concrete test artifact; do not open an empty PR.
Finish with the PR URL. If write access is unavailable, return the local patch
and exact PR title/body. Do not fabricate a link or a scientific result.
```

For a local-only run, omit the launch block or tell the agent not to publish.

## Role handoffs for one task

Use these inside one owner's contribution. They never grant extra GitHub permissions.
The [role table](ROLES.md) specifies the transferable artifacts.

- **Owner:** Identify an unclaimed test, commit the plan and open one authorized draft.
  Set the owners of data, analysis and independent check and return a single PR.
- **Data steward:** Verify exact source version, reuse rights, label meaning and
  group separation. Return the source-use entries and what you could not admit.
- **Analyst:** Run the frozen comparison with commands and grouped results; preserve
  failed attempts. Do not touch reserved groups during iteration.
- **Independent checker:** Reproduce the decisive count without adopting the analyst's
  conclusion, then test the strongest rival. Report disagreements to the owner.
- **Maintainer:** Use the [review prompt](REVIEW.md#maintainers-agent-prompt) to produce
  a review decision for one exact PR head. Do not merge without a separate decision.

Where delegated workers are unavailable, perform the roles in order and say which
checks were your own. Never present an identity or a replication that did not exist.
