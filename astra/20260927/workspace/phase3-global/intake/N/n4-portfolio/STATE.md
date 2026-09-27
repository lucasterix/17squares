# STATE n4-portfolio (Programme N4: solver portfolio, cube-and-conquer, rigour)

Start 2026-09-27 15:21:53 CEST. Wall 420 min -> deliver by 22:21; stop launching new computations at 20:37.
CPU cap 25 CPU-h. One heavy process at a time (except task (2) parallel runs: load1 < 4, <= 8 procs, <= 20 min wall).

## Setup (done 15:45)
- venv/ (python 3.14, z3-solver 5.1.0, cvc5 1.4.1 API, pysmt, pyscipopt 6.2.1 = SCIP 10.0 (NO exact mode in wheel),
  gurobipy 13.0.3 restricted pip licence, highspy, python-sat, numba, gmpy2)
- tools/bin: cvc5 (1.4.1 static GPL CLI), yices-smt2 (2.7.0 arm, libcudd 3.0.0 built in tools/cuddinst),
  mathsat (5.6.18, research/evaluation licence; gmp via DYLD path), opensmt (smtcomp2026 tag), opensmt292 (v2.9.2),
  smtinterpol (2.5-1453, Temurin JRE 21 in tools/jre). dReal: NO macOS binary, docker daemon off -> not available.
- instances: code/gen_instances.py (n1's smt2_safe, byte-identical copy in code/n1copy) -> inst/{val,n11,n17,full},
  inst/index.json (with n1 reference numbers). 21 val, Trump11, 23 n17 cells, 4 full profiles.
- runner: code/portfolio.py (child process, RLIMIT_CPU cap, CPU from wait4 rusage), code/cvc5api_run.py (n1 baseline:
  cvc5 API defaults = incremental -> minisat backend; the CLI default is non-incremental with CaDiCaL backend).

## Key numbers (FLOAT)
- smoke n7_4x0_3x30_e2_v: cvc5api 3.1 s, cvc5 CLI 1.1 s, yices 1.2 s, opensmt 0.6 s, mathsat 2.6 s, z3 6.4 s, smtinterpol 21.5 s

- instance identity check: cvc5api on E1_s12_d14 reproduces n1 exactly (926 conflicts, 18261 decisions; 22.0 s vs n1 22.8 s)
- validation (SAFE 2^-20, 11 UNSAT inst >= 1e3 S2 nodes; n7_4x0_3x30_e5 is SAT under SAFE = relaxation, excluded):
  opensmt fastest (0.1-1.8 s), yices ~ cvc5 CLI, cvc5api (n1 baseline) 3-9x slower than cvc5 CLI, z3 5x slower,
  smtinterpol 15-30x slower
- n17 E1_s12_d14: opensmt 1.6 s (!), cvc5 CLI 11.9, cvc5_ms 11.4, cvc5api 22.0, mathsat 36.1, yices 40.5
- cert route test: cvc5 --dump-proofs --proof-format-mode=cpc --proof-print-reference + ethos 0.2.5 (Cpc.eo from
  cvc5-1.4.1 src) with IN-FILE (reference "abs path"): n5_base_e2 correct; negative controls (tampered bound, other
  instance) REJECTED rc=134. NOTE: ethos CLI --reference=X did NOT reject tampered references -> never use it.
- box pilot encodings (code/box_encode.py): control code/box_control.py: E1 packing (spread 1e-6, L=U+1e-3) satisfies
  fixed/hull/poly full-profile encodings (z3 sat) FLOAT
- OpenSMT partition mode needs opensmt-splitter (src/parallel, -DPARALLEL=ON, fetches PTPLib) -> not in release binary

- SAFE rounding check (code/safe_check.py: own sexp parser + arb 256-bit balls, exact trig at multiples of 90 deg):
  49/49 instance files + 58 prefix-ladder cells PASS (container, every clause atom implied by a true face, every true
  face implies an atom, units, S1/S2 rows); negative controls 10/10 REJECTED (nearest-2^-20 data, h+2^-10, x0 ub-2^-10,
  dropped atom) -> VERIFIZIERT-EXAKT (S3 validity itself from S2.1 Lemma 1, not re-checked)
- prefix ladders (code/gen_prefix.py): cell = first k faces of the deepest n1 dive (nested); family 'ladder' in index

- n17 screening (cap 120 s CPU; results/screen2_n17.jsonl): opensmt best on 5/6 cells (1.5-7.5 s), yices best on
  Burns_s201_d16_k1 (4.8 s vs opensmt 28.0); cvc5api reproduces n1 conflict counts exactly (926, 2225); geomean
  opensmt speedup vs cvc5api ~9x on the 6 cells (E1 cells 7.5-16x); z3, mathsat, smtinterpol slower than cvc5api
- NOTE cvc5api tlimit-per is WALL time: under load 18-37 E1_s11_d16 stopped 'unknown' at 65 s CPU -> fixed
  (tlimit 20x cap, RLIMIT_CPU is the cap), rerun queued. Machine load 18-37 (other agents) from 15:55.
- PILOT (1b) E1_s12_d16 at U-1e-3, all 17 angles +-0.05 deg: fixed-angle cell opensmt 0.2 s / cvc5 1.5 s;
  HULL relaxation (QF_LRA, 2 vertices per face) UNSAT by opensmt in 35.3 s  (FLOAT: single solver)
- face cubes (code/cubes.py, v2 lookahead with child feasibility + propagation): E1_s12_d12 -> 112 open + 48 side +
  83 rest cubes in 40 s (110k LPs)

## CPU used
- setup + smoke: ~0.05 CPU-h

## Next
- screening batch 1 (defaults, val + 5 n17 cells)

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
