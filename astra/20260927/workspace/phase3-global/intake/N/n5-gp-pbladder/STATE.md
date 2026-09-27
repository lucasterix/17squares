# STATE n5-gp-pbladder (gate G-P of n2: PB cutting-plane ladder)
Start 2026-09-27 16:23 CEST. Wall budget 540 min -> deliver by 01:23; stop launching computations at 23:08 (75%). CPU cap 10 CPU-h.
## Log
- 16:24 setup: copied n2 src (pb_ladder, charge_ladder, sample_cubes), n2 ext/g9 (g9 src incl. S8 engine copy s8copy, Kleddamag data MIT), vec17 hist, n2's 7 exact 4.645 tables + bundles, g8 minsets (TU) into ext/ and out/.
## CPU used
- 0
## Next
- reproduce n2 7-bundle deepest survivor 0.9693 at 4.645; per-node ceiling of deepest survivor and E1 cell at 4.645/4.642.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
- 16:25-16:45 ceiling run T=929/200 (src/ceiling.py = driver around g9 tuple_lp2.solve_node; per-node LP, exact LB over all intervals):
  n2's deepest 7-bundle survivor (0.9693): UB 1.0627, exact LB 1.0617 -> KILLED by its own node bundle (path A, one code path; FLOAT/VERMUTUNG).
  n2's 6-bundle deepest (0.9543): UB ~1.074 (running). E1 node: pending.
- 16:40 basin_nodes.py: E1 and all 40 lowest KKT basins (mapped to 4.645) pass g8 nogoods + g9 class counts (are in R).
- Wrote src/ladder_mip.py (MIP with distinct-N enumeration + exact integer recheck), src/design_lp.py (class-aware hinge LP,
  lpopt4 best-iterate fix), src/loop.py (Kelley ladder driver with stop rules, CPU ledger), src/transport.py (reuse weights at new T).
- 17:01 ceiling T=4.645 done (927 user + 11 sys CPU-s = 0.26 CPU-h; wall 1964 s):
  * n2_s7 (7-bundle deepest 0.9693): UB 1.0627, exact LB 1.0617 KILLED (own node bundle).
  * n2_s6 (6-bundle deepest 0.9543): UB 1.0726, exact LB 1.0568 KILLED.
  * E1 node at 4.645 (x=[[0,0,0],[1,0,0],[4,0,0],[5,0,0],[6,0,0],[9,3,1],[11,0,0],[13,3,1],[16,3,1],[18,0,0],[21,3,1],[23,3,1],[25,3,0],[28,3,1],[30,0,0],[32,0,0],[35,0,0]]):
    UB 1.00189 (LP on generated rows, NOT converged; more rows only lower it), best exact LB 0.99384 -> NOT killed.
    => at 4.645 the E1 node is at best marginally killable by this design family (ceiling <= 1.0019, FLOAT). E1's node is in R
       (passes g8 nogoods + g9 counts), so the ladder cannot close at 4.645 unless the E1 ceiling is > 1 (VERMUTUNG: it is not).
- 17:02 launched E1 ceiling at T=2321/500 (4.642), budget 900 s.
