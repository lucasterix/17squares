# STATE le6-cluster-cuts
Start: Sun Sep 27 15:44:39 CEST 2026. Wall-clock 360 min -> deliver by 21:44; stop new computations at 20:14.
CPU cap 6 CPU-h. CPU used: 0.
## Done
- (starting) reading n2, g10
## Next
- copy n2 oracle, understand FEAS-split / relaxation
## 16:15 read n2 STATE/DESIGN/cegar.py/pilot17.py, g10 tex (T1-T10), n2 cegar_lemmas.tex. Copied n2 src -> src_n2/, charge table + sample cubes -> data/.
Plan: families XP (b: interval-exact pair offsets via sloped tangent pairs on kink-free pieces), LIN (a: g10 T2+T3 CHORD wall rows + T4 PAIR-LIN rows with angle variables, piece-labelled disjuncts; T6 via pruning; T8 disc-bound corner check), C3 (c: TBD, local probe) ; dive driver with per-dive stats.
## 16:15 code written: src/ccuts.py (OracleCC: xp, lin, t8, smart), src/dive17.py (Knuth dives, n2 rng/split rule, per-dive paths), src/replay17.py (paired replay: closure depth of a stronger oracle on baseline paths), src/test_cuts.py (sampling controls).
- test_cuts 20000 samples: 3785 disjoint pairs, 0 failures for n2/XP/LIN covers (positive control); bump +0.02 -> 4/15/881 failures (negative control). XP excludes 22.7% of the offset-box points n2 allows (random dyadic intervals). [FLOAT]
- smoke E1@4.645 (FLOAT, few dives): base min 29 (27 dives, 57 ms/call, UNK 15%); XP pw1/10 min 29 (16 dives, 104 ms/call, UNK 29%, 21 kept disjuncts/pair vs 8.3); LIN 657-957 ms/call, UNK 39-52%.
- Floor anatomy: depth-29 dives = 17 first splits (every square once) + 12 second splits, 0 box splits.
- added 'smart' inner-search filters (FBBT-infeasible disjuncts skipped, theta-label consistency, full-slack ordering): sound, search-only.
- 16:15 queue1 started (E1@4.645: base 376 dives seed 1; replay XP; replay base+smart; XP dives).
CPU used so far: ~0.1 h
## 16:25 C3 family added (ccuts.C3Tables: lazily computed 2-/3-square tables = XP oracle on adjacent-tile groups with all intervals halved; all 2^k sub-cells INF => cell empty). tex/cluster_cuts.tex written (XP lemmas incl. new sloped tangent pair + concavity in s; LIN rows = g10 T2/T3/T4 with piece labels; T8 empty test; smart search filters). queue2 (C3/LIN replays E1@4.645; rand0/1/4 @4.645 base/replays/XP dives; E1 and rand @U-1e-4) and queue3 (depth-17/34 probes, C3 and LIN dives) wait in background.
Insight (BEWIESEN, easy): for equal intervals n2's pair region is already exact (= 2*core(I), core = intersection of the rotated squares); the per-pair loss is only for unequal intervals -> XP. Any purely pairwise cut is bounded by the pairwise-exact relaxation, which at depth 17 contains packings of cores (regular octagons of inradius 1/2 for 45-deg halves).

## LEAD NOTE 2026-09-27 16:30: n2 has finished (N/n2-cegar-arch/RESULT.md, DESIGN.md section 8)
- Verdict: NO-GO for per-cube CEGAR / cube-and-conquer as the global architecture (>= 3e10 CPU-h for the rung 4.645). GO for the certificate infrastructure.
- Key observation for you: at closure the angle intervals are about 22 deg and only about 4 squares carry the refutation. The 2^29 floor is therefore an artefact of splitting one square at a time.
- Judge your cut families against that. Do they let a cell close at coarse angles, e.g. before every square has been split? Measure them on orientation-unknown cells, too.
- The class-level master (gate G-S) continues as N/n5-gs-classmaster, started now. Your cuts are the natural lazy clauses for it: put your cut tables in a form it can call, and document the interface in your RESULT.
- Keep your wall-clock budget. The machine is overloaded (load about 30), so keep tool outputs short and do not start extra processes.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
## 16:38 e1_4645_base DONE: bit-identical reproduction of n2's p17_E1_knuth (same depth histogram, Knuth mean 7.566e14, 14572 calls, 1923 UNK) [FLOAT; reproduction exact]. CPU 773 s.
- FLOOR ANATOMY: all 40 depth-29 dives split squares 0..11 twice and 12..16 once: the widest-first rule with index tie-break splits every square once (17 levels, all intervals still contain 0), then the 2nd round goes in index order; closure after the 12th second split with 5-8 'fat' squares (interval excluding 0). The discrete histogram (29, 32, 33, 36, ...) is the index order.
CPU used so far: ~0.35 h
## 16:50 e1_4645_rp_xp (paired replay of all 376 baseline paths with XP, FLOAT): floor 29 -> 27 (2 of 40 floor dives save 2; 37 save 0; 1 UNK), median 37 -> 37, mean saving 0.67 levels (22.6% of dives save >= 1; max 11 on a deep dive), Knuth 7.6e14 -> 1.9e14 (x3.9, carried by 2-3 deep dives), 283 ms/call (x5.3; 95/376 leaves UNK at node budget 2000, 0 FEAS). CPU ~400 s.
- policy controls (viol, strong branching) queued as queue3 after queue2.
CPU used so far: ~0.5 h
## 17:08 queue1 DONE.
- e1_4645_rp_bases (control: n2 oracle + smart search only): floor 29->29, median 37->37, mean saving 0.12, Knuth x1.08, 17 UNK leaves. => search changes alone do not move the floor.
- e1_4645_xps (independent XP dives, seed 1, 88 dives / 450 CPU-s): depth min 27 (10 dives) / median 36 / max 54; Knuth 4.6e14 (base 7.6e14); 141 ms/call (x2.6), UNK 26% (base 13%). Floor anatomy: 17 first splits + 10 second-round splits (squares 0..9) instead of 12.
CPU used so far: ~0.75 h
