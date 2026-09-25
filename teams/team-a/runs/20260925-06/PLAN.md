# Team A run 20260925-06: plan (queue revision 32)

Intake: `INTAKE.json` (7250a76). Brief: `research/master/chord-admission-20260925/TEAM_A_NEXT.md`.
A-019 is closed: UNIT-CHORD-FENCE is admitted.

## Workers (parallel, independent, each capped)
| Worker | Task | Cap |
| --- | --- | --- |
| budget-audit (non-author) | A-020: scope of CHORD-BUDGET-SCOPE | 20 min / 2 CPU-min |
| profile-research | A-021: common-angle chord profiles | 45 min / 5 CPU-min |
| order-research | A-022: global convex-slice order | 45 min / 3 CPU-min |

A non-author adversary is assigned dynamically, and only for a concrete lemma, certificate or counterexample (cap 30 min / 3 CPU-min).
A-021 and A-022 do not read each other before their own derivations.

## Family registry (updated as results arrive)
| Family | Exact added predicate | Accepted-scope overlap | Controls | Current gap | Stop decision |
| --- | --- | --- | --- | --- | --- |
| chord-budget (COREBAR family) | all-line hybrid budget | COREBAR, UNIT-CHORD-FENCE, THREE-CORE (Team B) | original core-bar witness; full-chord controls | pending audit | - |
| shared-angle profiles | common angle over several lines | ATC, ATC-CROSS, SHARED-ANGLE | COREBAR witness (control only) | pending | - |
| slice order | global permutation of convex slices | separating-branch / ATC-CROSS (to compare) | abstract vs realisable controls | pending | - |

No consumer, tree, LP, probe densification, C13 restart or global-availability assignment.
