# Hypotheses and evaluation

1. **H1 — Audio contains context information.** Per species, a vocalization-only classifier beats both training-label priors and a background-only control on previously unseen animals and households. If either comparison fails or is inconclusive, do not call it evidence for H1.
2. **H2 — Random clip splits overstate transfer.** Compare a random split with a matched animal/household/source-held-out split. Publish the gap and group uncertainty, including a time/device/background ablation. Owner speech must not be a model shortcut.
3. **H3 — Abstention helps under shift.** Pick threshold and target coverage on a held-out validation set only. On the untouched test set report selective risk and coverage, including unrepresented contexts. Compare with a forced prediction baseline.

Freeze label definitions, exclusions, group splits, baselines and decision thresholds before tuning; use train/validation/test with animal, household, recording session and source video/soundscape grouping. Check sources and exact/near duplicates. Keep cats and dogs separate, and report group and per-class support, macro-F1, confusion matrix and group-level uncertainty. For small cohorts, report all held-out-group results and call underpowered findings inconclusive. The included two-way smoke test is not a substitute for this real-data protocol.

Keep observational association, controlled reception evidence and semantic interpretation distinct. A label encodes an observed situation, not a hidden feeling or an English phrase. Scientific claims require a linked run or source and a specific result that would change the conclusion.
