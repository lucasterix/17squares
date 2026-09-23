<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_3258e3ad-8c7). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — fifteen-core-sanity

## Summary

I found no counterexample to the fifteen-core closure (HEURISTIC). The runs produced 900 records of ACTUAL 17-square packings with fifteen tilts <= 1/64 rad (the "class") and 166 unconstrained control records. No record reaches L <= V, whether feasible or not. The best class value found is 4 + 1/sqrt2 ~ 4.7071115 (float), 0.0315 above V. Every structured start family reached it: relaxation-witness starts, E1 projections, 4x4 grids with the missing cell at each of the 16 cells, hops, and basin-hopping chains. In these optima one square (or two) sits at 45 deg and the rest have tilt 0.

- **Exact result (PROVED, TEAM-A-R02-FCUB candidate):** there is an explicit packing P_h at L = 4 + 1/sqrt2 with 16 squares of tilt 0 and one at 45 deg. It is checked exactly in Q(sqrt2) by exact_q2.py, and a mutated copy is rejected. So the class threshold is at most 4 + 1/sqrt2. If the closure is accepted, the threshold lies in (V, 4 + 1/sqrt2].
- **Exact rational packings:** two class packings from the float search are in exact_out/. One is in the F <= D regime, with both exceptional tilts certified >= 44.87 deg, at L = 4.707122.
- **F <= D probe (HEURISTIC):** with one tilt forced to >= 18.19 deg and the other to >= 2.40 deg, the best is 4.7071228. The next optima are about 4.7130, with the second square pinned at 2.40 deg.
- **Homotopy from E1 (HEURISTIC):** lowering the tilt caps of 5 of E1's 7 tilted squares down to 1/64 rad (all 21 choices) ends at L in [4.885, 5.000].
- **Engine control:** started near E1 without the constraint, the optimiser reaches U + 2e-4, and U + 1.7e-8 from exact E1.
- **Calibration caveat:** from random starts without the constraint, the search never finds E1 (best 4.7071, also with basin hopping). The random-start part is therefore weak evidence.
- **Negative control:** exact.py accepts Team B's exact E1 at L = V as admissible with only 10 certified small tilts, so it is not in the class. This report excludes nothing.

The Write tool refused REPORT.md, so the full report is in REPORT.txt in the worker directory. REPORT.md there is an early stub and is superseded by REPORT.txt.

REPORT (condensed; the full text is in REPORT.txt): R1 no class record at L <= V; best class L = 4+1/sqrt2 from all structured families. R2 exact P_h: rows 0-1 are the unit cells [i,i+1]x[j,j+1]; rows at y in {2, 3+h} use columns x in {0, 1+h, 2+h, 3+h}; the 45-degree square has centre (1+h/2, 3+h/2), h = 1/sqrt2. Proof: the L1 distance from D's centre is >= h on every axis square, with equality only at four corners. R3 F <= D probe 4.7071228. R4 controls: E1 engine validation passes; random-start calibration is weak. R5 homotopy ends above 4.885. Replay commands: `cd teams/team-a/runs/20260923-01/fifteen-core-sanity && /opt/homebrew/bin/python3 replay.py && /opt/homebrew/bin/python3 exact_q2.py`. Float runs: run_class.py families relax/e1proj/grid/random/forced/hop, mbh.py, homotopy.py, control_e1.py (outputs in runs/*.jsonl, out/control_e1.json).

## Status: partial

### TEAM-A-R02-FCUB — PROVED

For every L >= 4+1/sqrt2 there is an admissible packing of 17 unit squares in [0,L]^2 with sixteen squares of tilt 0 and one at tilt pi/4 (explicit P_h). Hence the fifteen-core class threshold is at most 4+1/sqrt2 < 4.7071068.

Domain: Actual admissible packings per PROBLEM.tex (closed squares, disjoint interiors, boundary contact allowed); upper bound on the fifteen-core class only.

Replay: `cd teams/team-a/runs/20260923-01/fifteen-core-sanity && /opt/homebrew/bin/python3 exact_q2.py`

Evidence: teams/team-a/runs/20260923-01/fifteen-core-sanity/REPORT.txt, teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_q2.py, teams/team-a/runs/20260923-01/fifteen-core-sanity/claim.json

### FCS-EXACT-RATIONAL — COMPUTED_RIGOROUS

exact_out/best_relax.json (L=4.707110611..., 16 certified tilts <=1/64) and exact_out/best_forced.json (L=449394205122733/95471118200000, 15 certified tilts <=1/64, the two exceptional tilts certified >=44.87 deg, so F<=D) are admissible class packings; both have L > V exactly.

Domain: Exact rational packings, checked with Fraction SAT and containment.

Replay: `cd teams/team-a/runs/20260923-01/fifteen-core-sanity && /opt/homebrew/bin/python3 replay.py`

Evidence: teams/team-a/runs/20260923-01/fifteen-core-sanity/exact.py, teams/team-a/runs/20260923-01/fifteen-core-sanity/replay.py, teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_relax.json, teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json

### FCS-SEARCH — HEURISTIC

Penalty/L-BFGS search over actual 17-square packings with 15 tilts <=1/64 rad (900 class records: structured, relaxation-witness, E1-projected, random, F<=D-forced, hopping, basin hopping, homotopy from E1) found no configuration at L <= V; the best is 4.7071115 ~ 4+1/sqrt2. The F<=D probe's best is 4.7071228. Caveat: unconstrained random-start controls also never find E1.

Domain: Float discovery only; not a proof.

Replay: `cd teams/team-a/runs/20260923-01/fifteen-core-sanity && /opt/homebrew/bin/python3 summ.py runs/relax.jsonl runs/grid.jsonl runs/forced.jsonl runs/hop1.jsonl`

Evidence: teams/team-a/runs/20260923-01/fifteen-core-sanity/runs, teams/team-a/runs/20260923-01/fifteen-core-sanity/sq.py, teams/team-a/runs/20260923-01/fifteen-core-sanity/run_class.py

### FCS-CONTROL-E1 — COMPUTED

Started near E1 without the tilt constraint, the optimiser reaches L-U in [2.0e-4,3.2e-4] (noise sigma<=0.1), and 1.7e-8 from exact E1 with a gentle schedule. Team B's exact E1 at L=V passes the exact checker with only 10 certified small tilts, so it is not in the class.

Domain: Engine validation and negative control.

Replay: `cd teams/team-a/runs/20260923-01/fifteen-core-sanity && /opt/homebrew/bin/python3 control_e1.py && /opt/homebrew/bin/python3 exact.py selftest`

Evidence: teams/team-a/runs/20260923-01/fifteen-core-sanity/control_e1.py, teams/team-a/runs/20260923-01/fifteen-core-sanity/out/control_e1.json, teams/team-a/runs/20260923-01/fifteen-core-sanity/controls/e1_rational_at_V.json

### Witness P_h (4+1/sqrt2 class packing)

The class contains a packing at L=4+1/sqrt2, so its threshold is at most 4+1/sqrt2. It is consistent with the closure (L > V by 0.0315).

### Witness exact_out/best_forced.json

An exact class packing in the F<=D regime (both exceptional tilts >=44.87 deg) at L=4.707122 > V.

## Remaining gap

The experiment cannot certify the closure; the three routes at c6f8e6f still need master review. The class threshold lies somewhere in (V, 4+1/sqrt2], if the closure holds, and is not determined. G is unresolved.

## Adversary should attack

Main weakness: the global search is weak. Unconstrained random starts never find E1, so a class packing at L<=V in a basin the structured starts did not reach is not excluded. An adversary could try exotic class topologies not covered here, e.g. core squares far from the 4x4 grid, or both exceptional squares in separate gaps with intermediate tilts of 5-30 deg. Also check the P_h proof (the L1-distance argument) and the exact class test in exact.py (canonical quarter-turn representative, |s|/c <= 1/64).

## Files written

- teams/team-a/runs/20260923-01/fifteen-core-sanity/REPORT.txt
- teams/team-a/runs/20260923-01/fifteen-core-sanity/REPORT.md
- teams/team-a/runs/20260923-01/fifteen-core-sanity/claim.json
- teams/team-a/runs/20260923-01/fifteen-core-sanity/sq.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/run_class.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/mbh.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/homotopy.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/profile_k.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/control_e1.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/exact.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_q2.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/exactify.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/replay.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/summ.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/profile.py
- teams/team-a/runs/20260923-01/fifteen-core-sanity/controls/e1_rational_at_V.json
- teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_relax.json
- teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json
- teams/team-a/runs/20260923-01/fifteen-core-sanity/out/control_e1.json
- teams/team-a/runs/20260923-01/fifteen-core-sanity/runs/
