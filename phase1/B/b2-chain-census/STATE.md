# STATE b2-chain-census (started 2026-09-25 22:35, budget 180 min; deliverables complete at ~23:20)

## Done (all deliverables written; see taxonomy.md section 8 for the file list; C4 off-corner test added 23:19)
- taxonomy.md: answers (1)-(4), Lemma 1 (BEWIESEN, no self-stresses, sum lam_k d_k = L), chain grammars C1-C3, E1/Burns
  chain + pocket, class table S/B/G/n/N, mechanism descriptions (M2 forked chain, L3 coupled chains, Cantrell arch,
  4.693989 kinked chain), per-basin table below 4.70 (86 rows), consequences for chain forcing, caveats.
- census.json (194 records: E1exact, BurnsF2, 191 basins <= 4.75, X000 new level), MANIFEST.json (sha256 of all files).
- Pass 1 src/run_census.py (stresses, MILP minimal structures, pocket alpha, C1); pass 2 src/run_chains2.py (C2, C3);
  src/archcheck.py + src/run_extra.py (228 arch-structural rows re-polished: 227 KKT, one new level 4.682461, none < U);
  src/tolcheck.py (tolerance robustness); src/figure.py (out/mechanisms.svg|png).
- Exact/interval: src/exact_e1_chain.py (E1 chain links identically zero in t: VERIFIZIERT-EXAKT, exit 0);
  src/check_e1_structures.py (CHECK_OK); src/burns_hp.py pins (Krawczyk radius 1e-70 OK; chain identity enclosed 1e-69;
  L agrees with quintic root to 91 digits) -> VERIFIZIERT (interval), not exact.

## Key numbers (FLOAT unless marked)
- Below 4.70: 86 basins (80 levels): S 19, B 12, G 7, n 11, N 37. Below 4.69: 41 basins: S 8, B 10, G 6, n 4, N 13.
- Best layered slack > 0.01 only: L3 4.678575 (0.0101), Cantrell 4.680125 (0.0263), 4.693989 (0.0730).
- Straight slack > 0.01: 27/86 (11/41 below 4.69).
- E1: alpha (max chain share of virtual work in torque-balanced stress) = 0.1231 (V-slope prediction 0.125); Burns 0.095.
- Full-stress minimal support = whole stressed core in 78/86 basins.

## Open / next step
- Exact Burns chain identity (needs Burns's algebraic contact system; angle-equality rows are dependent at the solution).
- Off-corner turns in exact rational arithmetic: which class-N networks become chain-tight, at what size.
- Search for new basins was not part of this task (strand C).
- C4 (off-corner turns, src/multichain_exact.py, out/c4.json): tight for 84/86 below 4.70 -> uninformative; corner turns carry the content.
