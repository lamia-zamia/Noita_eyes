# Cluster log

Append-only record of every step on the GPU cluster (rule 7 in
`docs/Cluster plan — 2026-10-14.md`). Add the newest entry at the bottom. Never
edit or delete past entries; add a correction entry instead.

## Entry template

```text
### <YYYY-MM-DD HH:MM UTC> — <track/phase>: <short title>
Status:     started | finished | failed | aborted | decision | correction
Commit:     <git short hash>
Command:    <exact command line, incl. CUDA_VISIBLE_DEVICES>
Params:     <seed ranges, budgets, batch size, planted/real/null>
Expected:   <duration estimate from measured rate>
Result:     <numbers: best score, null distribution, recovery rate, coverage>
Output:     <checkpoint / result file paths>
Verdict:    <closed | gate passed | gate failed | needs follow-up> — one line why
```

## Entries
