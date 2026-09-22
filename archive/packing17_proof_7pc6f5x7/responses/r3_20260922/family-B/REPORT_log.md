# Family B — Capacity of one forced cell (round R3, 2026-09-22)

Status: STARTED. Nothing claimed yet.

Target: surviving same-cell region of the two-angle theorem: pairs (Q_1,Q_2) of remaining squares
with f_1+f_2 > D, k_1=k_2=k, at least one w_j > 1.21. Decide whether two individually admissible
remaining squares can be interior-disjoint AND satisfy the joint chord budgets.

## Log
- [start] directory created, reading context.
- [ckpt 1] Context read (TA1 + audits, TOKEN_STRUCTURE.tex, missing-cell M+, master audit R2-MA1..5). Float exploration
  (explore_region.py): TA1-surviving same-cell angle region is t1 in (1/64, ~18.2 deg), t2 in (~13.8, 45] deg
  (both tilts ~18 deg is the max-slack point, slack 0.069 in inf-norm; near (0,45) the slack vanishes).
  Float penalty search (fsearch.py, 16 cells, individual pinned + SAT + joint budgets) finds NO feasible point;
  best residual penalties ~0.009-0.02, all near (t1 ~ 0-2 deg, t2 ~ 45 deg) diagonal-corner placements. COMPUTED (eye only).
- [lemma candidate] Individual pinned columns: in the same-cell regime each remaining square avoids C_k' x B_i for ALL k' != k
  (possibly-deficient parts of other columns are beyond the squares' reach: reach beyond fat interval <= gamma/2 < s - ...). To be written up.
- [ckpt 2] Float region/SAT test (fregion.py): on a 1.125-deg orientation grid, in ALL 16 cells, every TA1-surviving pair is
  excluded by individual conditions (containment, TA1 fat-interval box, 24 pinned rectangles) + separating-axis theorem alone,
  no joint budgets needed; worst float margin 0.0153 (cells with k or r in {0,3}), 0.33 (interior cells). Margin at the razor
  corner (t1=0, t2=45): 0.0111. COMPUTED (eye).
- [ckpt 3] Exact machinery written (exact_core.py: Fractions only; angle boxes in u=tan(theta/2), Pythagorean centre frame,
  shrunk-square inner octagons rho=1/(1+eps), Lipschitz corrections eps*Dg for normals and (3/4)(eps1+eps2) for W(Delta)).
  Adaptive driver (driver.py). Pilot cell (0,1): 1484 leaves, 0 unresolved, 47 s. Independent checker (checker.py, different
  vertex enumeration: octagon vertices + segment-segment intersections) agrees on the thinnest leaves. Controls (controls.py):
  with rectangles disabled the test FAILS at (18,18) cell (1,1) [TA1 slack 0.069] and at (0,45) cell (0,0) [TA1 slack 2e-5],
  as it must; enabled: margins 0.338 / 0.0111. COMPUTED_RIGOROUS for the pilot cell.
- [ckpt 4] Corollary constants certified exactly (corollary_constants.py): f(1041/1000)+q2-gamma-D = 571691/2500000000 > 0,
  2f(6311/5000)-D = 2727731/31250000000 > 0, q2=141421356/10^8 < sqrt2.
- [ckpt 5] Full 16-cell run stalled on the four INTERIOR cells (k,r in {1,2}): there the exact centre region has a razor-thin
  feature -- a square poking into BOTH adjacent pinned bands at a corner is excluded only by sqrt2-(gamma+d) = 1.36e-5 --
  which no angle-interval method can resolve. Fixed by an ANALYTIC lemma (no double poke in interior cells, SAME_CELL.tex
  Lemma 2, reduces to 2*7071^2 < 10^8) fed to the certificate as four removed open quadrants (written with w_min, hence
  inner sets). After the fix the interior boxes certify at the coarsest level (margins 0.22-0.31). Run restarted for all 16 cells.
- [ckpt 6] FULL RUN COMPLETE (driver_all.log): 16 cells, 16120 leaves, 0 unresolved, 228 s wall (10 procs). Interior cells
  certify at the coarsest level (196 leaves each); boundary cells need up to u-width 1/512 near (t1~0-3 deg, t2~37-45 deg).
  Independent replay (replay.sh -> checker.py) launched. Hashes in SHA256SUMS.txt.
