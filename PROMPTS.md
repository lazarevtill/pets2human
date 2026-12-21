# Prompts for research agents

Give the agent a checkout of [lazarevtill/pets2human](https://github.com/lazarevtill/pets2human).
Choose one prompt and paste it as a task. These work without a particular agent, vendor or plugin.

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
a local patch and draft PR text. Do not publish.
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
and leave a local test plan.
```

## 4. Red-team a claim or reproduce an existing result

```text
Read AGENTS.md and select one existing claim. Pin the commit and data version;
rerun the original command without changing its splits, then try one skeptical
control (e.g. owner/room/audio overlap audit, background-only, group-level label
shuffle, leakage-safe re-split, or alternate annotation rule). State what each
outcome would support before running. Report reproduced, contradicted,
inconclusive or blocked, with command output and scope. Leave a local patch and
draft PR text, and do not change the original claim without evidence.
```

## Optional: authorize a contribution after reviewing it

This is separate from running the research. Append only if you actually want the agent
to publish the exact reviewed patch:

```text
I approve publishing the reviewed patch and aggregate run record [identify them].
Use my fork [owner/repo] and one non-default branch. Open one PR against
lazarevtill/pets2human:main, or return a local patch if the required access is
unavailable. Do not publish raw recordings or personal data. Do not merge.
```
