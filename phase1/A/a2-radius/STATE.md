# STATE a2-radius (A-M2: certified isolation radius for LOCAL-E1 in the CORRECTED chart B')

## FINAL SUMMARY (attempt 2, 2026-09-26 00:02 -> ~01:45 CEST)   Milestone A-M2: REACHED
All statements are about the chart-B' systems (a1b-chartBprime, chart 'Bp': 13 core squares, 47 rows, 128 raw branches
= 32 first-order classes), all 128 branches, VERIFIZIERT-EXAKT (producer exact integer replay + independent checker
check_a2.py with own K arithmetic / own inventory / own sympy Hessians / own replay; final run check_a2_final.log: 430 checks, 0 failures, 46/46 negative controls rejected, EXIT 0).
- rho_B' (fixed side) >= 1/100: no chart-feasible z with 0 < |z|_inf <= 1/100 at L <= U   [bootstrap_eps0_1_d1_100.json]
  (also 1/125: bootstrap_eps0_1_d1_125.json)
- SIDE GROWTH (two-sided bootstrap, signed Hessian bounds):
    L - U > 0.006741 |z|_inf  for 0 < |z|_inf <= 1/125   (0.006741 < c/2 = 0.0067410172)  [bootstrap_2s_eps6741_1000000_d1_125.json]
    L - U > 0.006    |z|_inf  for 0 < |z|_inf <= 1/100                                 [bootstrap_2s_eps6_1000_d1_100.json]
  one-sided also: 0.006741 @ 1/200, 7/1000; 0.006 @ 1/125; 0.00337 @ 1/100; robust (Hessian x1.01) 0.0055 @ 1/125,
  0.003 @ 1/100.  Two-sided certs pass with 1%-widened signed enclosures (robust2s_check.log).
- BC-240 face LP (r_cap 1/125): crude 2kappa/Kmax = 7.073e-4; face-LP rho >= 1.2338e-3 (producer 1.233818e-3,
  checker 1.2338203e-3; face th7+); L - U >= c' d - K' d^2, c' >= 0.013482034521, K' <= 44.313, Farkas faces rho >= 9.289e-3.
- Hessian box bounds (arb): max K_r 7.7956 (1/200) .. 7.8252 (1/125) .. 7.8450 (1/100) .. 7.9144 (17/1000).
- Negative controls (checker): tampered eps/delta/multipliers/classes/rows, relaxed charts (no S4/S13/shelf) with
  explicit feasible configurations at side U-1.1e-9 (G3), genuine scaled-E1 packings (G1), near-optimal chart motions
  with dL/|z| -> 0.013572 (G2, sharpness of c), E1 scaled to U-1e-9 certified infeasible (G4), E1 family z=0 exact.
- Consequence (conditional): LOCAL-E1 fixed side at rho* = min(0.017, rho_SLOT, 0.01) = rho_SLOT; side growth for
  genuine packings needs SLOT also at L in [U, U+1e-4] (OFFEN).
- NOT done: chart validity hypotheses (SLOT, SAT slot pairs) not re-proved; c/2 at 1/100 fails (class 13, float).
Files: a2_radius_Bp.tex / build/a2_radius_Bp.pdf, a2_results.json, MANIFEST.json, run_all.sh, repro/.


## Attempt 2 (RESTART), started 2026-09-26 00:02 CEST, budget 180 min (deliver by ~02:55)
Attempt 1 (2026-09-25 23:24-23:40) worked on the OLD chart B (vertex shelf rows, refuted by A4). Its files are
kept verbatim in oldB_attempt1/ (NOT results for B'): hessbox (r_cap 1/125, max K_r 7.825), radius_face
(rho_fixed 1.2338e-3 face t7+, c' 0.013482, K' 44.31, farkas_rho 9.29e-3), bootstrap (eps = c/2, delta = 1/125:
classes 5,6,7 failed with max beta 1.0; run stopped at class 10).

## Plan (chart B' = a1b-chartBprime chart 'Bp', 47 rows/branch, 63 distinct rows)
1. a2common.py (imports a1b kfield/chart read-only) + hessbox.py: arb Hessian bounds of the 63 B' rows over
   |z|_inf <= r_cap, r_cap in {1/125 (SLOT 0.008), 1/200 (SLOT 0.005)} -> hess_bounds_<r>.json
2. radius_face.py: crude rho = 2 kappa/K_max, face-LP rho_F = 2E_F/(y.Khat) with exact duals, side growth c', K'
3. bootstrap.py: per-coordinate bootstrap, fixed side (eps=0) and side growth (eps=c/2), 32 classes/128 branches,
   exact integer replay -> bootstrap_<...>.json
4. check_a2.py: independent checker (own E1 enclosures from shared/e1_exact.json via mpmath.iv, own sympy
   Hessians), replays all certificates; negative controls (tampered certs, E1 family, explicit genuine
   near-E1 configurations, relaxed-chart configuration at side U - 1e-9)
5. a2_radius_Bp.tex, MANIFEST.json

## Status
(attempt 2: starting)

### 00:26 progress (attempt 2)
- hessbox.py -> hess_bounds_{1_125,1_200,7_1000,17_1000}.json (63 rows; max K_r 7.8252 at 1/125; shelfmid 6t6t <= 1/2) [arb]
- radius_face.py (r_cap 1/125): crude 2kappa/Kmax = 7.073e-4; face-LP rho_fixed = 1.233818e-3 (face t7+); side growth
  c' = 0.013482034521, K' = 44.3126, Farkas faces rho >= 9.289e-3  -> radius_face_1_125.json
- bootstrap.py (generalised LP with err allowed): FIXED SIDE eps=0, delta_max = 1/125: 32/32 classes exact replay OK
  (beta -> 0 in ~10 sweeps) -> bootstrap_eps0_1_d1_125.json.  eps=0 at 17/1000: FAILS (float, 5:t / 6:t).
  SIDE GROWTH eps = 6741/10^6 (< c/2): delta 1/200: 32/32 OK (max beta 0.630); delta 7/1000: 32/32 OK (max beta 0.79);
  delta 1/125: classes 5,6,7 fail (float) -> old-chart failure = delta too large, not class-specific.
- check_a2.py (independent: own K/gmpy2, own inventory+branches, sympy Hessians, mpmath.iv, own replay) accepts
  fixed-side and d200 certs (trial run); face-LP own rho 1.23334e-3; own K' 44.3202.
- genuine_configs.py -> genuine_configs.json: scaled E1 (genuine 17-square packing), near-optimal B' motions
  dL/|z| = 0.013572 at |z| = 3e-5 (sharpness of c), relaxed-chart (no S4/S13/shelf) shrinking configs at side < U.

### 00:45 progress
- FIXED SIDE eps=0 delta_max = 1/100 (hess 1/100): 32/32 exact OK -> bootstrap_eps0_1_d1_100.json  => rho_B' >= 1/100
- SIDE GROWTH eps = 337/100000 (< c/4) at delta 1/100: 32/32 exact OK (certall: all sweeps' lam kept; with the
  subset of sweeps class 5 replay failed although float succeeded -> fixed by keeping all sweeps)
- eps=0.006 at 1/125: float OK classes 5,6,7 (0.72); eps 0.0065 at 1/125 fails (class 5); eps 0.004/0.0045/0.0055 at
  1/100 fail (class 5, genuine fixpoint at 1). certall eps=6/1000 delta=1/125 RUNNING.
- check_a2.py try4: 358 checks, 0 failures, 43/43 negative controls rejected (343 s) [before adding c/4, 0.006 files]
- a2_radius_Bp.tex drafted; run_all.sh, make_manifest.py, make_summary.py written.
NEXT: final checker run with all 6 certificate files, tex numbers, tectonic, run_all.sh reproducibility, MANIFEST.

### 00:53 progress
- certall eps=6/1000 delta=1/125: 32/32 exact OK (max beta 0.752458) -> bootstrap_eps6_1000_d1_125.json
- Certificates (producer, exact replay): fixed d100 / d125 (max beta < 1e-9); growth 0.006741 @ 1/200 (0.630086),
  @ 7/1000 (0.810350); 0.006 @ 1/125 (0.752458); 0.00337 @ 1/100 (0.315790). Hashes in repro/hashes_run1.txt.
- FINAL checker run (all 6 certs) RUNNING -> check_a2_final.log / check_a2_result.json (machine load ~45).
- tex updated (abstract, table with CHK placeholders, corollaries).

### 01:03 progress
- FINAL checker (check_a2_final.log): 382 checks, 0 failures, 43/43 negative controls rejected, EXIT 0.
  All 6 certificates accepted with own bounds: fixed d100/d125 (beta < 1e-9), 0.006741@1/200 (0.630085),
  0.006741@7/1000 (0.810340), 0.00337@1/100 (0.315788), 0.006@1/125 (0.752441). Face LP own rho 1.2338203e-3;
  c' >= 0.013482034522, K' <= 44.312505, Farkas rho >= 0.009289.
- Checker Hessian enclosures now factored-tree (endpoint iv) with poly cross-check; the first (expanded poly) version was
  up to 0.3% looser and made class 13 of BOTH certall certificates stall (check_a2_try5_oldpolybounds.log) ->
  the certall certificates are near-critical. ROBUST re-runs with Hessian bounds x 1.01 (A2_HINFLATE) RUNNING.
- Repro (repro/run2, run_repro.sh): hess_bounds x6, radius_face, genuine_configs byte-identical; bootstrap fixed d125
  and growth d200 identical except the new metadata field keep_all_sweeps (repro/compare_run1_run2.json).
- tex compiles (tectonic, build/a2_radius_Bp.pdf).

### 01:19 progress
- ROBUST one-sided certificates (Hessian bounds x 1.01 in float AND exact replay; A2_HINFLATE=101/100):
  0.0055 @ 1/125 (max beta 0.608821) and 0.003 @ 1/100 (0.271415): 32/32; checker (own bounds x 1.01) accepts both.
  With x1.01, class 13 already fails in float at (0.006, 1/125) and (0.00337, 1/100) -> those two are near-critical.
- TWO-SIDED bootstrap (bootstrap2.py; separate bounds z_j/delta in [-BM_j, BP_j]; SIGNED Hessian enclosures
  hess_signed_<r>.json; corner bounds for bilinear terms): eps = 0.006741 (< c/2) at delta_max = 1/125: 32/32 exact OK,
  max beta 0.676306, <= 55 sweeps -> bootstrap_2s_eps6741_1000000_d1_125.json.  = A4's conjectured side-growth
  (kappa = c/2, r_boot = 8e-3) for the chart.  Two-sided FLOAT at (c/2, 1/100): class 13 fails (class 5: 0.82).
- checker run 7 (8 one-sided certs): 406 checks, 0 failures, 43/43, EXIT 0.  Final run (+ two-sided, +3 NCs) RUNNING.

### 01:41 FINAL
- two-sided 0.006 @ 1/100: 32/32 (producer 0.652427, checker 0.652421); robust2s_check.py: both two-sided certs pass
  with 1%-widened signed enclosures (worst 0.680286 / 0.658861), EXIT 0.
- FINAL checker: 430 checks, 0 failures, 46/46 negative controls rejected, EXIT 0 (check_a2_final.log,
  check_a2_result.json). a2_results.json regenerated; tex compiled; MANIFEST written.
