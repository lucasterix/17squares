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
| chord-budget (COREBAR family) | all-line hybrid budget | COREBAR, UNIT-CHORD-FENCE, THREE-CORE (Team B) | original core-bar witness; full-chord controls | angle-offset coupling near the edge escapes | audited SOUND; stop densifying |
| shared-angle profiles | common angle over several lines (T1-T3, Lemma W) | ATC, ATC-CROSS, SHARED-ANGLE; novelty vs WALL-ADAPTIVE unknown | COREBAR (control), E1 | needs a near-tangency incidence lemma; gain vanishes at tangency (E1) | STOP at checkpoint |
| slice order | per-axis global permutation (SLICE-ORDER); joint two-axis refuted | automatic on ATC-CROSS/COREBAR pieces; implied by the fixed-angle branch LP | E1 (ten 2-cycles) | needs a consumer acting on angle intervals before centres are fixed | STOP as an exclusion mechanism |

No consumer, tree, LP, probe densification, C13 restart or global-availability assignment.
