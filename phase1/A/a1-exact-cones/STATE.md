# STATE a1-exact-cones (A-M1: exact zero-cone certificates, reduced chart)
Started 2026-09-25 22:32 CEST, budget 180 min. Status: COMPLETE (final pipeline run via ./run_all.sh, all exit 0).

## Milestone A-M1: REACHED for chart B  [VERIFIZIERT-EXAKT]
- Chart B (13 rigid squares, 39 vars, side fixed at U, 48 rows/branch): 128 raw branches = 32 first-order classes (128 at 2nd order).
- All 32 classes: exact stress lam in K^48, A_b^T lam = 0 exactly in K, all 48 lam_r > 0 certified, rank A_b = 39 exact
  => first-order cone {0} for all 128 branches. lam_r >= 0.007216894943 * s_L (s_L = sum over x<=L,y<=L rows) everywhere.
- Extra: exact moduli: kappa_B >= 0.002767491 (fixed-side face-LP modulus), c_B >= 0.013482034521 (side growth), weakest face th7+ in every branch.
- Chart A (keep square 2): 256 raw / 32 classes; cone = ray {s e_x2, s>=0} exactly, all 32.
- Controls: without S4 / S13 / shelf: exact nonzero cone direction in all 32 branches (each).
- Independent checker check_certs.py: 1014 checks, 0 failures, 17/17 negative controls rejected, exit 0.
  (own K-arith gmpy2, own inverse, E1 recomputed from tex 17/17, own inventory 29/22/114, own enumeration 128/32,
   exact rational interval signs, rank via det mod p (t -> root of P_t mod p), moduli 4992/4992 faces, rows_exact 72/72 incl. Hessians)

## Files (this dir; hashes in MANIFEST.json)
kfield.py, e1_exact.py (-> e1_exact.json == ../../shared/e1_exact.json, sha256 c83fd451bd23447f...), inventory.py (-> inventory.json),
chart.py, CHART.md (make_chart_md.py), cones.py (-> certs_B.json), cones_extra.py (-> cones_extra.json), moduli_exact.py (-> moduli_B.json),
hessian_distinct.py (-> hessian_distinct.json), export_rows.py (-> rows_exact.json), reconcile_full.py (FLOAT), kappa_float.py (FLOAT),
fd_check.py (FLOAT sanity of gradients+Hessians), check_certs.py (independent checker), run_all.sh, make_manifest.py, a1_zero_cones.tex.

## Discrepancies with the float literature
- arch-computer-assisted "128 raw / 64 derivative-distinct": exact = 32 first-order classes, 128 second-order classes. 64 not reproduced.
- all other float numbers reproduced: 29/22 inventory; full-system stress (sel 0) sum 5.236365507622, min 0.004984477655, rank 50/62, 54 rows;
  kappa_u 2.77e-3 (-> 2.7674910e-3); c = 0.013482034521819 (th7+); chart A 256/32 with cone = +x2 ray.
- (4,13) gap is exactly 3/125.

## Not done / out of scope
- validity of STRUT/SHELF rows for genuine packings (coupled 2-4-9-13 family), SLOT-CONFINEMENT, SAT-branch-validity radius,
  second-order constants, radius rho (A2-A4). Control "configuration at U-1e-9 must not be excluded" is N/A for cone certificates
  (they exclude nothing); applies to radius certificates.
