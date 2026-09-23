# fifteen-core-sanity — numerical falsification test of the fifteen-core closure

- Claim ID / approach family: experiment (no claim yet); family A-SANITY (falsification search)
- Producer: Team A worker `fifteen-core-sanity`, run 20260923-01, wave 4; immutable input `c6f8e6f`
- Status: IN PROGRESS
- Domain: ACTUAL admissible packings of 17 unit squares in [0,L]^2 (closed squares,
  interiors pairwise disjoint, boundary contact allowed), fifteen of which have unsigned
  tilt <= 1/64 rad (unsigned tilt = distance of theta to the nearest multiple of pi/2).

(Report is being written; results follow.)

## Interim log

- [1] Engine `sq.py` (floats, discovery): exact SAT penetration depth for two unit squares,
  containment, L-BFGS on L + mu*E. Finite-difference gradient check: max error 2.3e-9.
- [2] E1 control (unconstrained, `control_e1.py`): starts at E1 (+ noise sigma <= 0.1) end at
  L - U in [2.0e-4, 3.2e-4]; sigma = 0.2 escapes to the 5x5-type value 5.0. A gentle
  schedule from exact E1 returns L - U = 1.7e-8.
- [3] `exact.py selftest`: Team B's exact E1 at L = V is admissible, 10 certified tilts <= 1/64, not in class;
  mutation rejected.
- [4] Class search (relax/e1proj/grid): best L = 4.70711... = 4 + 1/sqrt2 (numerically), where one
  or both free squares sit at 45 degrees and the other is axis-parallel. Exact rational version
  at L ~ 4.7071106 (16 certified near-axis tilts) in `exact_out/best_relax.json`.
- [5] Forced F <= D probe (|tilt_15| >= 18.19 deg, |tilt_16| >= 2.40 deg): best so far 4.71307,
  second exceptional square pinned at its lower bound 2.40 deg.
