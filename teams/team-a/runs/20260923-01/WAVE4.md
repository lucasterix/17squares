# Wave 4 of run 20260923-01 (spawner decision, 2026-09-23)

Trigger: wave 1's three research workers each closed the fifteen-core class
(commit `c6f8e6f`), and each route passed a non-author adversary. Before
master review, the claim gets consolidation and common-mode scrutiny.

| Worker | Kind | Purpose |
|---|---|---|
| `resolve/xaudit-joint-lp-decide-f0` | resolver | wording GAP on the C2 near-miss witness (not load-bearing) |
| `audit-shared-deps` | audit | fresh audit of the inputs the three routes SHARE, where not re-audited in this run (packing ⇒ R, T1-T3, domination, boundary-column lemma, ...) |
| `closure-writeup` | research (synthesis) | standalone `FIFTEEN_CORE_CLOSURE.tex` + claim TEAM-A-R02-FIFTEEN; its non-author adversary runs in stage 2 |
| `fifteen-core-sanity` | research (falsification) | numerical search over ACTUAL fifteen-core packings; any at L <= V would refute all routes |

Wave 3 (A-14/A-13, SC1U adversary, manuscript-repair vetting) runs in parallel.
