# Wave 5 of run 20260923-01 (spawner decision, 2026-09-23)

Input: everything at `7bac6d4`. `c14-struct-decide` (wave 3) is still running.

| Worker | Kind | Purpose |
|---|---|---|
| `resolve/xaudit-closure-writeup-fw5f0` | resolver | CONSTANTS gap (auditor-supplied `xc_constants.py`) |
| `resolve/xaudit-c14-hole-placement-fw5f1`, `-fw5f2` | resolvers | HP-CLASS and PAT gaps |
| `closeout/pin-route2`, `closeout/pin-route3` | replay | CERT-PROVENANCE: non-author, hash-pinned replays of the Route II and Route III certificates (Route III including r = 0) |
| `coverage-map-v2` | synthesis | the coverage map with the closure, M1+, BGA, C13 and C14 results |
| `rd-area` | research | regime R-D with area plus chord budgets (not master's saturation-transfer lemma) |
| `c13-residual` | research A-13 | the R-C residual via three-hole patterns, BGA per box, and line packing |
| `ledger-draft` | synthesis | drafts of the objection ledger, claims table and families for the close-out |
