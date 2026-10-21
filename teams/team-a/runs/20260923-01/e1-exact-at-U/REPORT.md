# E1 independent exact verification at U — worker e1-exact-at-U (run 20260923-01, wave 2)

- Claim ID / approach family: E1 (inherited-exact, algebraic-construction) — independent audit
- Producer and immutable base commit: archived legacy workspace (inherited); this worktree at branch codex/team-a (wave-2 input 8a8f82d)
- Status: IN PROGRESS
- Exact domain and quantifiers: see below (to be filled)

## Status log
- started: reading data format of archive/legacy_workspace/candidate_data.json and SOLUTION.tex §sec:constr.
- 02:10 verifier `e1_exact_verify.py` (own code, stdlib) runs in ~40 s: ALL CHECKS PASS.
  P_t Sturm: one root in (3/8,1/2]; P_t irreducible (mod 7 irreducible); t0 interval width 2^-280;
  identities c^2+s^2=1, c7^2+s7^2=1, L(c+s)=2c+3s+3 exact in K; JSON decimals within 5e-60;
  P_L(L)=0 in K; Sturm: one root of P_L in (4.6755,4.6756]; P_L irreducible; Q(U)=K;
  U < V with V-U > 6.99e-5; containment 29 exact zeros / 243 strict (min >= 0.58328450468367);
  136 pairs weakly separated; 22 contact pairs (closed squares meet, exact), 114 strict (min gap >= 0.0231613, pair (4,5)).
  Next: mutation tests, Team B V-packing relation, full write-up.
