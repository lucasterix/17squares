<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — core-plus-x

## Summary

Worker core-plus-x (family A-CORE). All five brief tasks are done. The main new result goes further than the brief: two exactly replayed certificates exclude the whole fifteen-core class at L <= V. They are unaudited candidates.

(1) CORE-FACTS: the run-01 facts are re-certified with my own exact kernel, cpx_exact.py, which checks every square/rectangle pair two ways (separating axes and exact clipped area). Two facts are new: PAIR-WITNESS is an exact R_core+^0 witness with b_i = 3s+d, and NCORE_r1 satisfies the corner lemma.

(2) R_core+: defined, with a proof that every packing satisfies it (Proposition 2). R_core++ is defined conditionally on STRUCT and is never used.

(3) Theorem A: an exact width argument proves that no R_core^0 data for r in {1,2} contain a square at the central crossing. This covers centres within 1/10 (L_inf) of (V/2,V/2) with unsigned tilt >= 22.7 deg, and centred squares with tilt >= 13.6 deg. The margin is eps/sqrt2 and no tiling is needed. It removes the whole eps-level near-miss family for every vertical position and every partner. Finding against the brief's hypothesis: vertical core positions are not the mechanism. In that family the float optimum has all C2+ atoms slack; the F5 kill of NCORE_r1 depends on where its partner sits.

(4) Lemma 6*: generalises the corner lemma to all four corner orientations and all pinned lines, which forbids row-r cores from straddling certain band ends ("core cuts").
- Box engine bb2.py: shrunken inner squares, translation-robust tests, the inherited anisotropic-hitting constraint, a measure bound and Minkowski-difference disjointness.
- Float search steers only; bb2_verify.py re-proves every leaf in exact Fraction arithmetic.
- r=1: 1,236 tasks, 3,206,184 leaves, 0 failures, CERTIFIED.
- r=0: 7,267 tasks, 16,750,399 leaves, 0 failures, CERTIFIED.
- The results use neither the column budgets nor vertical positions.

Controls:
- Positive: PAIR-WITNESS and two exact r=0 R_core^0 witnesses (also upgraded to R_core+^0 witnesses) are never killed with the row budgets (JB) off.
- Negative: the same engine at r=0 with the row budgets (JB) off does not close (27.2M nodes, pending count growing).
- Independent point audit: 27,000 sampled points, no mismatch.
- Verifier self-tests: forged and truncated traces are rejected.

(5) Witnesses: three exact R_core+^0 witnesses at wall rows; each fails only a JB row budget, by 0.40 to 0.61. So the row budget is the load-bearing atom there.

Note on files: REPORT.md is an early progress log. The harness blocked rewriting it, so the authoritative status is in CORE_PLUS.md (sections 6.4, 7.2 and 10) and the four claim JSON files.

## Status: theorem

### TEAM-A-R02-CORE-FACTS — COMPUTED_RIGOROUS

Exact facts F1-F7: PAIR-WITNESS satisfies R_core^0 and fails R_core only at JB row C2 (5157563/8400000); it satisfies R_core+^0 with b=3s+d. N1 and the s'-witness leave room for only 2 cores. NCORE_r1 violates R_core only at eps level (<=2236627/164795400000) and violates R_core+ for every vertical position of core 3. NCORE_r1 satisfies the corner lemma. E1 has at most 10 near-axis squares.

Domain: point statements about exact rational configurations, V=11689/2500, s=3937/4000

Replay: `/opt/homebrew/bin/python3 facts_replay.py out/facts.json  # ALL FACTS CONFIRMED`

Evidence: teams/team-a/runs/20260923-01/core-plus-x/facts_replay.py, teams/team-a/runs/20260923-01/core-plus-x/out/facts.json

### TEAM-A-R02-CORE-CORNER (Lemma 6, Theorem A, Corollary A1) — PROVED

For missing row r in {1,2}, no R_core^0 data (hence no packing of the fifteen-core class) contain an exceptional square Q with G_x(Q) meeting (s+d,3s) such that both Q and its reflection in x=V/2 satisfy (H1)-(H4) of the corner lemma. In particular this excludes every square centred within rho<(1-d)/2 of (V/2,V/2) with |c-g|<=d-2rho: unsigned tilt >=22.7 deg at rho=1/10, or >=13.6 deg at rho=0.

Domain: fifteen-core class at L<=V; any partner; any vertical core positions; F<=D not used

Replay: `/opt/homebrew/bin/python3 theorem_a_check.py out/theorem_a.json  # THEOREM A CHECK PASSED`

Evidence: teams/team-a/runs/20260923-01/core-plus-x/CORE_PLUS.md, teams/team-a/runs/20260923-01/core-plus-x/theorem_a_check.py

### Lemma 6* / Corollary 6* (core cuts) and Lemma 7 (inner/outer squares) — PROVED

General corner lemma for all four orientations: if (xhi'-X')^2+(Y'-ylo')^2<1 and the hypotheses hold, then no row-r core covers the band end X from the band side. Lemma 7: a box of square parameters contains, and is contained in, explicit concentric squares of half side 1/2 -/+ (sqrt2 max|t-t_m| + sqrt(hx^2+hy^2)).

Domain: R_core^0 data, any r

Evidence: teams/team-a/runs/20260923-01/core-plus-x/CORE_PLUS.md

### TEAM-A-R02-CORE-INTERIOR (Theorem B1) — COMPUTED_RIGOROUS

R_cert has no data for r=1 (hence r=2): all orientations, all positions. R_cert = C0, SC (f1+f2<=D), C4, anisotropic hitting, C1+C2+C5 in p-free form, JB row budgets, Theorem A and core cuts. So the missing core row of a fifteen-core packing at L<=V is not interior.

Domain: fifteen-core class at L<=V; WLOG x1<=V/2 by mirror symmetry; column budgets and vertical positions not used

Replay: `/opt/homebrew/bin/python3 bb2_verify.py cert2/r1_jb --procs 8 --ckpt fresh.jsonl  # CERTIFICATE VALID ... missing row 1`

Evidence: teams/team-a/runs/20260923-01/core-plus-x/cert2/r1_jb/, teams/team-a/runs/20260923-01/core-plus-x/out/verify_r1_jb.json, teams/team-a/runs/20260923-01/core-plus-x/bb2.py, teams/team-a/runs/20260923-01/core-plus-x/bb2_verify.py

### TEAM-A-R02-CORE-WALL (Theorem B0) — COMPUTED_RIGOROUS

R_cert has no data for r=0 (hence r=3), over all orientations and positions. Theorem A is not used.

Domain: as B1 with r=0

Replay: `/opt/homebrew/bin/python3 bb2_verify.py cert2/r0_jb --procs 8 --ckpt fresh.jsonl  # re-run while PAUSED; CERTIFICATE VALID ... missing row 0`

Evidence: teams/team-a/runs/20260923-01/core-plus-x/cert2/r0_jb/, teams/team-a/runs/20260923-01/core-plus-x/out/verify_r0_jb.json

### Corollary B — CONDITIONAL

No admissible packing of 17 unit squares in [0,L]^2 with L<=V has at most two unsigned tilts above 1/64 rad. With M1: at least three tilts exceed 1/64.

Domain: all packings at L<=V; not a lower bound on s_17; E1 untouched

Evidence: teams/team-a/runs/20260923-01/core-plus-x/CORE_PLUS.md

### Float landscape — HEURISTIC

After Theorem A the best interior-row R_core^0/R_core configurations found violate by ~5e-3, and wall-row R_core by ~8e-3. R_core^0 is feasible at wall rows.

Domain: float search, discovery only

Evidence: teams/team-a/runs/20260923-01/core-plus-x/runs/

### Witness PAIR-WITNESS + b=3s+d (r=3)

An exact R_core+^0 witness. Vertical positions do not kill it; only JB row C2 does (excess 5157563/8400000).

### Witness controls/ctl_r0_01_plus.json, ctl_r0_02_plus.json

Exact R_core+^0 witnesses at r=0, including the anisotropic atoms. Each fails only JB row C1 (0.59, 0.40). They also serve as positive controls: the engine never kills their boxes when the row budgets (JB) are off.

### Witness negative control cert2/ctl_r0_nojb

With the row budgets (JB) off, the same engine at r=0 does not close (27.2M nodes, 3,496 pending). The closing of B0/B1 is therefore not an artefact of over-aggressive tests.

## Remaining gap

Theorems B0/B1 and Corollary B are unaudited candidates. They rest on the worker's re-derivation (CORE_PLUS.md sec. 9) of run-01 Proposition 1 / Lemma 3, on Theorem A, Lemma 6* and Lemma 7, and on two certificates that no non-author has audited yet. Beyond the fifteen-core class nothing is covered. Packings with at least three tilts above 1/64 rad remain, where RP3/RP4/MP6/MP7/FF1 give only restricted-domain results. G, the matching lower bound, the LaTeX write-up and Lean are untouched. E1 is outside the class.

If B0/B1 survive audit, family A-JOINT's R and A-JX's R AND X (both fifteen-core relaxations) no longer carry the fifteen-core class. REPORT.md is stale: it is an early log, and the harness refused a rewrite.

## Adversary should attack

1. Soundness of each kill test in bb2.py:
- single_data: the K0 translation argument, S3 coverage of the admissible x-range, the S6/S7 outer square, the certain-Phi intersection.
- corner_cuts: the robust (H1')-(H4') conditions and the B-interval correspondences under reflection.
- capacity: the strict count at cut ends, and ignoring cuts that fall at component ends.
- pair_kill: the PM overlap bound, P2 via the Minkowski-difference chord, and P4 on K0.

2. The sec. 9 re-derivation of C5 (count argument) and of the JB row budgets from cor:packing and cor:pin.

3. Deriving the anisotropic constraint (int Q meets B x C_r) from thm:anisotropic plus C4.

4. The mirror WLOG x1<=V/2 and the y-reflection r=2 -> 1, r=3 -> 0.

5. Lemma 6/6*: which boundary point is extreme on each line, and the Cauchy-Schwarz step.

6. Replay logic in bb2_verify.py: the trace and split rule, U matching, tree completeness.

7. Whether SC1's F<=D and M1 are used within their audited scope.

## Files written

- teams/team-a/runs/20260923-01/core-plus-x/CORE_PLUS.md
- teams/team-a/runs/20260923-01/core-plus-x/REPORT.md
- teams/team-a/runs/20260923-01/core-plus-x/claim_core_facts.json
- teams/team-a/runs/20260923-01/core-plus-x/claim_corner.json
- teams/team-a/runs/20260923-01/core-plus-x/claim_interior.json
- teams/team-a/runs/20260923-01/core-plus-x/claim_wall.json
- teams/team-a/runs/20260923-01/core-plus-x/cpx_exact.py
- teams/team-a/runs/20260923-01/core-plus-x/rcoreplus_check.py
- teams/team-a/runs/20260923-01/core-plus-x/facts_replay.py
- teams/team-a/runs/20260923-01/core-plus-x/theorem_a_check.py
- teams/team-a/runs/20260923-01/core-plus-x/bb2.py
- teams/team-a/runs/20260923-01/core-plus-x/bb2_search.py
- teams/team-a/runs/20260923-01/core-plus-x/bb2_verify.py
- teams/team-a/runs/20260923-01/core-plus-x/bb2_controls.py
- teams/team-a/runs/20260923-01/core-plus-x/kill_audit.py
- teams/team-a/runs/20260923-01/core-plus-x/make_controls.py
- teams/team-a/runs/20260923-01/core-plus-x/search_plus.py
- teams/team-a/runs/20260923-01/core-plus-x/cert2/r1_jb/
- teams/team-a/runs/20260923-01/core-plus-x/cert2/r0_jb/
- teams/team-a/runs/20260923-01/core-plus-x/cert2/ctl_r0_nojb/
- teams/team-a/runs/20260923-01/core-plus-x/out/verify_r1_jb.json
- teams/team-a/runs/20260923-01/core-plus-x/out/verify_r0_jb.json
- teams/team-a/runs/20260923-01/core-plus-x/out/kill_audit_r1_jb.txt
- teams/team-a/runs/20260923-01/core-plus-x/out/kill_audit_r0_jb.txt
- teams/team-a/runs/20260923-01/core-plus-x/out/engine_hashes.txt
- teams/team-a/runs/20260923-01/core-plus-x/frozen_engine/
- teams/team-a/runs/20260923-01/core-plus-x/controls/
- teams/team-a/runs/20260923-01/core-plus-x/run01_copy/
- teams/team-a/runs/20260923-01/core-plus-x/runs/
