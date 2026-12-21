# Contributing

Choose one species and one claim. Include the prediction, falsifier, sources, data terms, frozen split, command and output. State what was not tested. Null results and leakage findings are useful; keep findings separate from speculation. Use issues for experiment proposals and pull requests for documented changes.

Only use licensed existing recordings or voluntarily provided, passively captured material with informed permission. No induced fear, isolation, deprivation, confrontation or playback designed to provoke a response. Stop recording if the animal disengages or shows discomfort. Do not publish owner voices, images, location, identifiers, or raw recordings here. Veterinary or welfare judgments are outside this project's scope.

For agent-assisted work, use the [prompt pack](PROMPTS.md) and attach a payload-free
[run record](research/runs/_template.md). The README launch prompt authorizes the agent to use your fork and submit one PR in the same run. Read-only use or a targeted scenario without the launch block does not authorize publishing.

Claim an open test in [LOG.md](LOG.md) via a draft after the frozen plan. Follow [roles and handoffs](ROLES.md) and update [all three shared records](AGENTS.md#claiming-and-handing-off-one-track) in the same PR. [Maintainer review](REVIEW.md) is separate.

Use the [automatic reuse checks](docs/datasets.md#automatic-reuse-checks) for each input and
proposed output. A documented, applicable basis is enough to continue authorized work.
Record creators, primary links, release, terms, subset and changes. If permission is
unclear, keep that material out and complete a source audit or use a permitted alternative.
See [source use and attribution](SOURCES.md#source-use-and-attribution).

Original software and accompanying documentation use the [MIT license](LICENSE).
Keep third-party license notices intact. Before submitting, run
`python3 -m unittest discover -s tests -p test_licensing.py` and inspect the staged diff
for identifying fields and third-party content. Filename checks cannot establish permission.
