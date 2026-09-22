# Family E2 — directional transversal counting (explorer r4, 2026-09-22)

Status: IN PROGRESS. Files: lemma.md (statement+proof), dtl_lib.py (exact
helpers), scan_e1.py (float discovery), cert_e1.py / cert_45.py / cert_univ.py
(exact certificates), witness.md (why it is weak).

## Plan
1. State and prove the Directional Transversal Lemma (DTL): for direction u,
   threshold h, spacing rho < min_i lambda_i(h), every offset c0:
      17 <= sum_k floor( S(c0 + k rho) / h ),
   with lambda_i(h) = w(alpha_i) - h sin(2 alpha_i) the length of the window
   where the interior chord of square i is >= h, and S the container section.
2. Phi(T) := sup{ L : some admissible (u,h,rho,c0) gives count <= 16 }.
   Downward closed in L, hence every packing with multiset T has L >= Phi(T).
3. Evaluate on T_E1 = {0 deg x10, 36.62 deg x1, 39.80 deg x6}: float scan for the
   best (u,h,rho), then exact certificate at a rational L.
4. Universal bound (all tilts): explicit parameters, exact certificate.
5. New class exclusion: common tilt near 45 deg via u = diagonal (chords exactly 1).
6. Witness for weakness at L_0 for T_E1.

## Results (updated as they arrive)
(pending)
