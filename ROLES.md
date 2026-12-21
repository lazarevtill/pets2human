# Roles and handoffs

A contributor owns one reviewable question. The roles below turn the ownership,
independent checking and maintainer review of the reference workflow into explicit handoffs.
They are responsibilities, not a requirement to launch five agents.

| Role | Takes | Returns | Authority |
| --- | --- | --- | --- |
| Track owner / coordinator | An unclaimed row in [LOG.md](LOG.md), or an independently scoped reproduction | Accountable GitHub handle, plan commit, one draft PR, integrated result and updated records | May publish only the authorized fork branch and one PR |
| Data steward | Question, eligibility and dataset candidates | Source IDs and credits, access/terms, label meanings, provenance, grouped split manifest summary and leakage audit | May veto unavailable or unshareable inputs; no raw data in Git |
| Analyst | Frozen plan, admissible inputs and split summary | Exact commands, baseline and alternative on the same eligible cases, counts, failures and uncertainty | Does not re-tune against reserved data |
| Independent checker | Plan, pinned inputs, artifact locators and expected result | Independent replay/recount, strongest rival test, discrepancies and recommended claim limit | No self-approval; distinguish replay on the same data from replication on new groups |
| Maintainer | Ready PR at an exact head SHA plus the three records | Review and accept, hold or request changes; only maintainer may authorize merging the reviewed head | No unattended merge; reassess the queue after each change |

The owner finds the next useful task after inspecting open and failed work, announces it
through a draft, and remains responsible for the result even if other agents produce artifacts.
Assign named collaborators only if they actually contribute. When parallel workers are supported
and authorized, the steward audits sources while the analyst prepares the frozen harness;
give the checker the plan and reproducible commands, not the analyst's verdict before replay.
A solo agent may perform several roles in sequence, but must label a second implementation
as a self-check, not an independent person or biological replication.

## Record every handoff

Use the [run template](research/runs/_template.md): the responsible handle and/or actual agent
role, input revision, exact output path, remaining blocker and next owner. Hand off only the
data each role can access. A ready PR needs a verified check of the decisive result; note
whether that was independent, a self-check or not possible. An unresolved plan stays draft.

[Inspired by whales2human's owner and maintainer process](https://github.com/DenisSergeevitch/whales2human/blob/main/AGENTS.md).
