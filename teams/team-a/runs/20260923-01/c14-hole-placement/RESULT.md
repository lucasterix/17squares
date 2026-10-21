<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — c14-hole-placement

## Summary

c14-hole-placement (family A-14, wave 3; inputs at f505750). The full report is in REPORT.txt, because the harness refused REPORT.md. The proofs are in PLACEMENT.txt. Condensed report follows.

NEW MECHANISM: band-grid area (BGA), PROVED.
- Setting: at L <= V, N squares have tilt <= 1/64 rad. G is the union of the 16 band boxes C_k x C_l.
- Statement: the other 17-N squares satisfy sum area(T_i cap G) <= (16-N)h^2.
- Proof: area(G) = 16h^2. Every side-s axis core inside [0,V]^2 meets G in exactly h^2, because an s-interval meets the s-periodic band set in exactly h. The cores are disjoint, and the interiors of the T squares avoid them.
- Controls: E1 at U and Team B's exact E1 at V satisfy it (N=10: 0.30138 <= 0.36206).

BGA-CURVE (COMPUTED_RIGOROUS).
- Method: exact Fraction branch-and-bound over tilt interval x centre box, using inner rectangles and the p4 symmetry. 94 bins, 662,657 leaves, all PASS, replay identical.
- Bounds: min area >= h^2 - 1e-4 for tilts <= 5 deg; >= 402293/1e7 > 2h^2/3 for tilts <= 11.05 deg; > 0 up to 27.25 deg.

Consequences in C14 (any hole pattern), unconditional:
- t_max <= 11.05 deg is impossible.
- t_mid <= 5 deg forces t_max >= 25.75 deg.
- A full triple table.

General counts:
- With exactly n tilts > 1/64 rad, all tilts <= tau_n is impossible.
- tau_n = 12.75, 11.05, 9.75, 9.0, 8.5, 8.25 deg for n = 2..7.
- So at most seven tilted squares forces a tilt > 8.25 deg, and regime R-C forces a tilt > 9.75 deg. This is not conditional on RP/MP.

Task 1: HP-CLASS (PROVED from C14-TOK).
- Holes are of four types: constant (C); moving right along rows (X), or the transpose (Y); or one hole moving along a row and one along a column (XY).
- D4 orbit counts: C 21, X/Y 154, XY 42.
- Each orbit gets a locality class (HOME / LINE / GLOBAL) and budgets B1-B6. B2 is new: line packing.
- B4 is CONDITIONAL on the pending C14-FOOT repair; no exclusion uses it.

Task 2 (HOME and LINE are COMPUTED_RIGOROUS; PAT is PROVED).
- HOME lemma: for tilt <= 28 deg, a square whose band boxes lie in one box or a diagonal pair covers more than h^2/2 of one box.
- Hence in 17 of the 21 constant orbits (all non-orthogonally-adjacent holes, including non-adjacent holes in different rows and columns), t_max > 28 deg.
- LINE-near: all tilts <= 12.5 deg are impossible.
- LINE-far: all tilts <= 15 deg are impossible.
- GLOBAL: BGA only.

Task 3 (exact, witness_check.py).
- 19 witnesses cover 17 of the 21 constant orbits at level A+L: container, disjointness, C14 tilts with t_mid > 3.1 and t_max > 28, R3, and labels.
- Every witness fails the R14 windows and line packing.
- Lemma TIP-45 (PROVED): hiding next to a full band misses the windows by eps = sqrt2 - gamma - d.
- A float optimisation converges to exactly 2 eps.
- The 4 same-column orbits have no witness (OPEN). Moving patterns: OPEN.
- Missing information: R14 windows, line packing, A-square positions.

## Status: partial

### BGA — PROVED

In every admissible packing at L <= V = 11689/2500 with exactly N squares of unsigned tilt <= 1/64 rad, the other 17-N squares T_i satisfy sum_i area(T_i cap G) <= (16-N) h^2, where G = union of C_k x C_l (k,l=0..3), C_k = (ks+d,(k+1)s), s=3937/4000, d=V-4s, h=s-d.

Domain: All admissible packings at L<=V; closed unit squares, disjoint interiors, boundary contact allowed; only the core lemma (TKPG) is used.

Replay: `/opt/homebrew/bin/python3 bga_controls.py  (BGA_CONTROLS PASS)`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/PLACEMENT.txt, teams/team-a/runs/20260923-01/c14-hole-placement/bga_identity_test.py, teams/team-a/runs/20260923-01/c14-hole-placement/bga_controls.py

### BGA-CURVE — COMPUTED_RIGOROUS

For each of 94 bins [a,b] deg with threshold theta (bga_bins.txt), every square of signed tilt with tan t in [tan_lo(a),tan_hi(b)] and any centre has area(T cap G_per) >= theta; in particular >= h^2-1e-4 on [0,5] deg, >= 402293/1e7 > 2h^2/3 on [0,221/20] deg, > 0 on [0,27.25] deg.

Domain: All positions (periodic band grid, superset of container positions); unsigned tilts via mirror symmetry.

Replay: `/opt/homebrew/bin/python3 bga_cert.py bga_bins.txt fresh.json  (94 bins PASS)`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/bga_cert.py, teams/team-a/runs/20260923-01/c14-hole-placement/bga_kernel.py, teams/team-a/runs/20260923-01/c14-hole-placement/bga_bins.txt, teams/team-a/runs/20260923-01/c14-hole-placement/bga_curve.json

### BGA-C14 — PROVED

No C14 packing (exactly three tilts > 1/64 rad, t_max > 8.03 deg, any hole pattern) has t_max <= 221/20 deg, or t_mid <= 5 deg with t_max < 25.75 deg, or M(t_min)+M(t_mid)+M(t_max) > 2h^2.

Domain: C14 at L <= V.

Replay: `/opt/homebrew/bin/python3 bga_consequences.py  (BGA_CONSEQUENCES PASS)`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.py, teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.json

### BGA-COUNT — PROVED

With exactly n tilts > 1/64 rad at L <= V, all tilts <= tau_n is impossible, tau_n = 12.75, 11.05, 9.75, 9.0, 8.5, 8.25 deg for n = 2..7 (6.5 deg for n = 17); hence at most seven tilts > 1/64 rad forces a tilt > 8.25 deg.

Domain: All admissible packings at L <= V.

Replay: `/opt/homebrew/bin/python3 bga_consequences.py`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.json

### HP-CLASS — CONDITIONAL

The two holes of fourteen near-axis cores are constant, or stay in their rows moving right (X; Y transposed), or one moves along row l* and the other along column k* (XY); D4 orbits: 21 constant, 154 X/Y, 42 XY, each with a locality class HOME/LINE/GLOBAL.

Domain: Fourteen cores in [0,V]^2, generic phases.

Replay: `/opt/homebrew/bin/python3 holes_classify.py  (HOLES_CLASSIFY PASS); depends on TEAM-A-R02-C14-TOK (a)-(e),(g), candidate with xaudit verdict SOUND`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/PLACEMENT.txt, teams/team-a/runs/20260923-01/c14-hole-placement/holes_classify.py

### HOME-LINE lemmas — COMPUTED_RIGOROUS

For tilts <= 28 deg: if the band boxes met by a square lie in one box or a diagonal pair, some box has area >= 603/10000 > h^2/2. If they lie in one row or column, area(T cap G) >= ML(t) on 46 bins.

Domain: All positions and signed tilts in the bins.

Replay: `/opt/homebrew/bin/python3 bga_local_cert.py home home_bins.txt h.json; ... line line_bins.txt l.json  (7 and 46 PASS)`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/bga_local_cert.py, teams/team-a/runs/20260923-01/c14-hole-placement/home_cert.json, teams/team-a/runs/20260923-01/c14-hole-placement/line_cert.json

### PAT — CONDITIONAL

In C14: for constant holes not orthogonally adjacent (17/21 orbits; including non-adjacent holes in different rows and columns) t_max > 28 deg and T_min,T_mid (if <= 28 deg) each cover >= 603/10000 of a distinct hole box; LINE-near: sum ML <= 2h^2 (all tilts <= 12.5 deg impossible); LINE-far: all tilts <= 15 deg impossible.

Domain: C14 at L <= V, all hole patterns as classified.

Replay: `/opt/homebrew/bin/python3 pattern_consequences.py  (PATTERN_CONSEQUENCES PASS); depends on C14-TOK (g) and TOK-based HP-CLASS`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/pattern_consequences.py, teams/team-a/runs/20260923-01/c14-hole-placement/pattern_consequences.json

### LP — PROVED

On every line of an open band with n cores, n disjoint unit segments fit into [0,V] minus the open T chords (stronger than the R14 windows).

Domain: All packings at L <= V with the stated cores.

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/PLACEMENT.txt

### TIP-45 — PROVED

A 45-degree square centred in the gap column [(k+1)s,(k+1)s+d], reaching x=(k+1)s+d, whose footprint meets C_k (3 cores) but not the full C_{k+1}, violates the R14 windows (half-chords sum to gamma+eps).

Domain: R14 relaxation, exact 45 deg only.

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/PLACEMENT.txt

### WITNESSES — COMPUTED_RIGOROUS

19 exact three-square configurations cover 17 of the 21 constant-hole orbits at level A+L: container, disjointness, C14 tilts with t_mid > 3.1 and t_max > 28 deg, R3, and labels. All of them fail the R14 windows and line packing.

Domain: Relaxation witnesses at L = V, not packings of 17 squares.

Replay: `/opt/homebrew/bin/python3 witness_summary.py  (WITNESS_SUMMARY 17 of 21)`

Evidence: teams/team-a/runs/20260923-01/c14-hole-placement/witness_check.py, teams/team-a/runs/20260923-01/c14-hole-placement/witness_summary.py

### Witness witness_home_0033.json

Holes (0,0),(3,3), tilts 18.92/18.92/44.96. Passes P0+R3+labels exactly and fails the R14 windows on the column-0 lines [35/37,s]. The area mechanism cannot exclude far HOME patterns with t_max > 28 deg.

### Witness witness_summary (19 files)

Exact level-A+L configurations for 17 of 21 constant orbits. All fail R14 windows and line packing. No R14-level configuration is known.

### Witness E1 controls

E1 at U and Team B's E1 at V satisfy BGA with N=10 (0.30138 <= 6h^2). No statement excludes E1.

## Remaining gap

Open parts of C14:
- HOME patterns with t_max > 28 deg: level A+L admits them, and their R14/LP status is open. TIP-45 covers exactly 45 deg only.
- The 4 constant orbits with both holes in one column: no witness and no exclusion.
- Moving (LINE/GLOBAL) patterns inside their area budgets: no witnesses.
- Every triple with t_max >= 28.22 deg, where the area bound is void.

Status of the results:
- BGA and its certificates await an independent adversary.
- HP-CLASS and PAT depend on candidate C14-TOK.
- G is unresolved.

## Adversary should attack

1. BGA's one-line identity: every core lies inside [0,V]^2, and an s-interval meets the bands in exactly h.
2. Soundness of bga_cert.py / bga_local_cert.py:
   - lam = 1/(1+TD) containment for a whole tilt interval;
   - erosion by the centre box;
   - the p4 fundamental domain o+[0,s/2]^2 and the mirror step for unsigned tilts;
   - outward rounding of the tan bounds;
   - whether the float pre-screen can ever cause an unsound acceptance.
3. HOME/LINE:
   - the monotonicity S(K) subset S(T);
   - symmetry invariance of the predicates.
4. PAT:
   - TOK(g) gives band-box coverage for constant holes;
   - moving-hole regions U_j have area h^2;
   - king-adjacency separation s+d > sqrt2;
   - the XY pairing argument in HP-CLASS.
5. The BGA-COUNT claim that at most seven tilted squares force a tilt > 8.25 deg is strong; attack it directly.
6. witness_check.py piecewise window/LP logic.

## Files written

- teams/team-a/runs/20260923-01/c14-hole-placement/REPORT.txt
- teams/team-a/runs/20260923-01/c14-hole-placement/PLACEMENT.txt
- teams/team-a/runs/20260923-01/c14-hole-placement/claim_c14p_bga.json
- teams/team-a/runs/20260923-01/c14-hole-placement/claim_c14p_pat.json
- teams/team-a/runs/20260923-01/c14-hole-placement/claim_c14p_wit.json
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_kernel.py
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_cert.py
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_bins.txt
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_curve.json
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.py
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.json
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_controls.py
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_identity_test.py
- teams/team-a/runs/20260923-01/c14-hole-placement/bga_local_cert.py
- teams/team-a/runs/20260923-01/c14-hole-placement/home_bins.txt
- teams/team-a/runs/20260923-01/c14-hole-placement/home_cert.json
- teams/team-a/runs/20260923-01/c14-hole-placement/line_bins.txt
- teams/team-a/runs/20260923-01/c14-hole-placement/line_cert.json
- teams/team-a/runs/20260923-01/c14-hole-placement/holes_classify.py
- teams/team-a/runs/20260923-01/c14-hole-placement/holes_classify.json
- teams/team-a/runs/20260923-01/c14-hole-placement/pattern_consequences.py
- teams/team-a/runs/20260923-01/c14-hole-placement/pattern_consequences.json
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_check.py
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_all_constant.py
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_summary.py
- teams/team-a/runs/20260923-01/c14-hole-placement/rationalize_design.py
- teams/team-a/runs/20260923-01/c14-hole-placement/witnesses_constant.json
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_home_0033.json
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_home_diag_1122.json
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_b_*.json (12 files)
- teams/team-a/runs/20260923-01/c14-hole-placement/witness_c_*.json (5 files)
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_mu_scan.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_mu_periodic.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_mu_local.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_mu_pair.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_bga_sanity.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_witness_search.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_design_lab.py
- teams/team-a/runs/20260923-01/c14-hole-placement/flt_design_all.py
