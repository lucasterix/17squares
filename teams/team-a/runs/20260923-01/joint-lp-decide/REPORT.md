# Claim or experiment — joint-lp-decide (family A-JOINT continuation)

- Claim ID / approach family: A-JOINT (continuation of run-01 `joint-budget-relaxation` @ `70ac1e4`)
- Producer and immutable base commit: worker `joint-lp-decide`, run 20260923-01, branch `codex/team-a` (worktree base `41be926`)
- Status: IN PROGRESS (created at start; updated after every concrete result)
- Exact domain and quantifiers: family C's relaxation `R(r, kappa)` at the official scale
  `V = 11689/2500`, `s = 3937/4000`, `d = 3693/5000`, `gamma = 1689/2500`, regime `F <= D`.
  `R` is a RELAXATION of the fifteen-core class, not a packing.
- Exact statement: (to be filled)
- Dependencies: (to be filled)

## Log

- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, FAMILIES, BRIEF.
  Next: family-C REPORT section 1, xaudit-C REPORT, run-01 `joint_lp.py`, `myR.py`, tests.
- [code] `base/` = byte copies of run-01 files from commit `70ac1e4` (sha256 in JOINT_BUDGET.md sec. 6).
  `myR.py`, `regressions.py` copied unchanged; `regressions.py` replays ALL PASS (PAIR-WITNESS one atom
  5157563/8400000; s' witness 25 atoms pass; N1 four atoms).
- [bug] run-01 `joint_lp.Tilt` used `w_lo = w(m0)` on boxes with `m1 > sqrt2-1`; `w` is unimodal, so
  this is NON-conservative for boxes straddling or right of `sqrt2-1`. Fixed in `jlp.py` (min of both ends).
- [code] `jlp.py` (LP rows, exact Phase-I simplex, verified Farkas), `tile.py` (adaptive tiling, gz JSONL
  certificates), `verify_certs.py` (independent verifier, imports nothing from jlp/tile).
- [result] class switch0: complete tiling, 744 infeasible boxes + 328 regime (F>D) boxes; independent
  verifier: 22677 Farkas leaves, min certified margin 5.985e-4, COMPLETE.
