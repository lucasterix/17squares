<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — joint-x-decide

## Summary

I completed family A-JX. I took R ∧ X (family C's relaxation R plus STRUCT's Lemma W, Theorem X and Prop G), turned it into a typed LP, and tiled the whole tilt domain with exact Farkas certificates. The result is a complete tiling that is CONDITIONAL on TEAM-A-R01-STRUCT: the whole fifteen-core class is empty at L <= V. This covers both F <= D and F > D, because no F filter was used, so SC1 is not needed.

How it works: the audited facts TA1 and T1, plus my own boundary-column proof, give 36 classes (9 column types x r = 0..3). Corollary K is not needed. From W1-W5 I proved one component table (JX §3.4). It lists each class's component and the part of X_4 or Y_4 next to each end of it. The LP rows are container, fat containment, a window disjunction at each crossed component end, poke sums at shared ends, and separation of the two squares. JX §4 proves that a packing implies each row, and that the linearisation on tilt boxes is conservative.

Numbers: all 36 classes close at depth <= 6. That is 20,844 leaf box pairs (128 of them empty variable boxes) and 755,924 Farkas leaves. `jx_verify.py` imports nothing from `jx_lp.py`. It rebuilds every row, does an interval Farkas check without linearisation, checks that every split lists all options, and checks quadtree coverage. Result: VERIFY PASS.

Prop G re-derived without the case list or Corollary K. If kappa(s^-) >= k, X_4 covers (ks, ks+iota+(k-1)delta_0). Otherwise it covers (ks+d-iota-(3-k)delta_0, ks+d). I found no failing case.

The run surprised me. The spawner's plan assumed the typed LP would hit the eps barrier; it did not. That barrier only affects untyped configurations (a fat interval inside a gap or across two bands), and the exact type reduction removes those before any LP runs. The same LP without STRUCT (R-mode, TEAM-A-R02-JX-R, claim_R.json) also verifies for all 36 classes: 2,494,612 Farkas leaves. It leaves 920 LP-open slivers, all entirely in F > D, and cites SC1 for them. Refining to depth 9 does not close them: one square is essentially axis-parallel there.

At scale s', R ∧ X is also infeasible (36/36, VERIFY PASS). So the s'-witness is not a feasibility control for R ∧ X. The LP's negative control is that it accepts the exact s' R-witness.

Controls: PAIR-WITNESS, N1, the s' witness and NCORE_r1 are all rejected by my exact R ∧ X evaluator, and STRUCT §4's margins are reproduced exactly. E1 has 10 near-axis squares, so it is outside the class. The self-test passes: random exact-premise fuzzing of every producer row and every verifier row found 0 failures, and at a larger container (V' = 4.8) the LP becomes feasible.

Incidents, all disclosed. (1) The inherited run-01 `Tilt` code had a wrong w_lo near 45 degrees; I fixed it. (2) My verifier evaluated Farkas sums on empty variable boxes, which is meaningless there. It now certifies an empty box explicitly, and I re-ran every verification. (3) A lost pool worker deadlocked two background runs. The driver now resubmits the jobs of a broken pool.

Sizes: certs 11 MB, certs_alt 12 MB, certs_R 38 MB (gzipped). All are regenerable deterministically. Nothing has had an independent audit.

## Status: theorem

### TEAM-A-R02-JX — CONDITIONAL

For every L <= 11689/2500, no admissible packing of 17 unit squares in [0,L]^2 has at least fifteen squares of unsigned tilt <= 1/64. Equivalently, every packing at L <= V has at least three tilts > 1/64. Covers F <= D and F > D.

Domain: Fifteen-core class, container enlarged to V, unrestricted rotations, boundary contact allowed. 36 classes; tilts m in [0,0.41422] for both signs and both squares.

Replay: `cd teams/team-a/runs/20260923-01/joint-x-decide && /opt/homebrew/bin/python3 jx_verify.py certs --mode X`

Evidence: teams/team-a/runs/20260923-01/joint-x-decide/JX.md, teams/team-a/runs/20260923-01/joint-x-decide/certs/verify_X.json, teams/team-a/runs/20260923-01/joint-x-decide/claim.json

### TEAM-A-R02-JX-R — COMPUTED_RIGOROUS

The same exclusion without STRUCT, using only TKPG, TA1, family C's R and T1, plus SC1 for 920 LP-open leaves that lie entirely in F > D.

Domain: As above, with classical components (iota = delta_0 = 0).

Replay: `/opt/homebrew/bin/python3 jx_verify.py certs_R --mode R --sc1`

Evidence: teams/team-a/runs/20260923-01/joint-x-decide/certs_R/verify_R.json, teams/team-a/runs/20260923-01/joint-x-decide/claim_R.json

### JX-PROPG — CONDITIONAL

For k in {1,2,3}: if kappa(s^-) >= k, X_4 contains (ks, ks+iota+(k-1)delta_0); otherwise X_4 contains (ks+d-iota-(3-k)delta_0, ks+d).

Domain: Any nondecreasing kappa, both scales s and s'.

Replay: `/opt/homebrew/bin/python3 jx_propG.py`

Evidence: teams/team-a/runs/20260923-01/joint-x-decide/JX.md, teams/team-a/runs/20260923-01/joint-x-decide/propG_check.json

### JX-SPRIME — CONDITIONAL

The typed LP of R ∧ X is infeasible on the whole tilt domain at s' = 12303/12500.

Domain: 36 classes, scale s'.

Replay: `/opt/homebrew/bin/python3 jx_verify.py certs_alt --mode X --scale 12303/12500`

Evidence: teams/team-a/runs/20260923-01/joint-x-decide/certs_alt/verify_X.json

### JX-CONTROLS — COMPUTED_RIGOROUS

R ∧ X rejects PAIR-WITNESS, N1, the s' witness and NCORE_r1 (STRUCT §4 margins reproduced exactly). E1 has 10 near-axis squares. The R-mode LP accepts the s' R-witness and rejects PAIR-WITNESS only through psum:B.

Domain: Exact rational configurations.

Replay: `/opt/homebrew/bin/python3 jx_controls.py; /opt/homebrew/bin/python3 jx_e1.py; /opt/homebrew/bin/python3 jx_selftest.py 400`

Evidence: teams/team-a/runs/20260923-01/joint-x-decide/controls.json, teams/team-a/runs/20260923-01/joint-x-decide/e1_control.json, teams/team-a/runs/20260923-01/joint-x-decide/selftest.json

### Witness s' R-witness (untyped)

The R-mode LP accepts a known exact R-witness, so the machinery is not vacuous. X kills this witness by 7.86e-3.

### Witness R-mode slivers

There are 920 LP-open leaves in F > D where one square has m <= 2e-4. Refining to depth 9 does not close them, so SC1 is genuinely used in R-mode.

## Remaining gap

X-mode is conditional on STRUCT, and neither mode has a non-author audit of JX.md or the certificates. Packings with at most fourteen near-axis squares (for example E1) are untouched. G and the Lean objective remain unresolved.

## Adversary should attack

Five things to attack. (1) The component table and Pin step (JX §3.4). (2) The window rows at component ends: the limit argument and the requirement p <= gamma K < min(a,c). (3) Poke sums when one poke is non-positive. (4) The tilt enclosures near 45 degrees and the mirror argument for symmetric classes. (5) The verifier's empty-box rule, TA1 typing, STRUCT W2/W4(i), and R-mode's reliance on SC1. Cross-check R-mode against joint-lp-decide.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/JX.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/claim_R.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_geom.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_lp.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_tile.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_selftest.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_propG.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_e1.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/jx_refine.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/certs/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/certs_R/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/certs_alt/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/selftest.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/propG_check.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-x-decide/e1_control.json
