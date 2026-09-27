# STATE le3a-types
Start: 2026-09-27 15:44:39 CEST. Wall-clock 600 min -> deadline 2026-09-28 01:44. Stop new computations at 23:14.
CPU cap 10 CPU-h; kill criterion > 4 CPU-h per type. Machine load ~40-47 on 10 cores; nice -n 10 gives ~65% of a core.
## Done (16:40)
- code/wspec.py: open-type specs (tree form, S4.2 conventions) from g4a words + basin configs -> data/spec_<level>.json
  X000: 14 sq, 14 params (b0 hub sq1 group 43.13, b1 = sq4 53.85, r2 r5 r16 r3 r15 r6, d0 d7 d8 d9 d10 d12), 18 links (ff2 bb7 bf8 bg1)
  B012: 16 sq, 16 params, 22 links (bb6 bg4 bf9 ff3); bg link L0_7 at -2.78 deg has cell margin 1e-4 at the basin (!)
  4.683507: 17 sq, 17 params, 25 links (ff6 bb5 bf9 bg5)
- code/geomw.py (generic rows, bisector rows for bb/ff), flpw.py (HiGHS), rigw.py (S4.2 node test, generalised to sub-word support),
  bbw.py (B&B, sub-word bases, zero-first split policy), rigm.py (NEW multi-basis affine-combination certificate + mu-LP)
- FLOAT: window-0 LP of X000 over family [5,85]^2 (2 deg grid): min U+0.0069 at basin, all > U; margin<0.01: 8 deg^2, <0.02: 80 deg^2.
- FLOAT: at X000 basin min over 4096 window corners (w=0.1) = U+0.00802 > centre U+0.00692 (window kinks are CONVEX)
- single-basis engine: far cells cheap (margin>0.1: 1-7 nodes/1deg cell; 0.03-0.05: 63), valley expensive (basin quarter cell >7000 nodes)
- multi-basis certificate (rigm): basin quarter cell [43,43.25]x[53.75,54] x full window 0.1 certified in ONE node (U+4.6e-4 rig), 1.5-2.6 s/node
## CPU used (approx): 0.35 CPU-h (probes)
## Next: B&B with multi-basis nodes -> X000 family run; generic C++ checker; B012/4.683507 cost at basin
## Update 17:07
- engine final pieces: bbm.py (single + multi-basis nodes, Hadamard fold-over sampling, zero-first splits), straddle mode for bf/bg
  links whose sign is not fixed on a root (|a|<0.08 rad; slack bound S_S still valid), run_family.py driver, gen_sub.py, shell_cells.py
- checker/check_open.cpp (generic C++; arithmetic/linalg/json copied from S4.2 checker; Neumann threshold 0.99; straddle; multi weights n/1e9)
- X000 far family (2-deg cells, far mode): 1070 roots primary ok; checker: 1036 verified, 34 rejected ("box dual solve", beta>1 on
  big boxes) -> these 34 re-done as 1/2-deg sub-roots
- B012 basin (window 0.1, tiny family box): single basis U+4.55e-3, multi U+6.99e-3 (FLOAT diag, rigorous primary)
- 4.683507 basin: single fails, multi (12 bases) U+7.49e-3; quarter-degree family box (+-0.125 all 4) multi U+5.27e-3 (primary rigorous)
- queues running: queue_x000.sh (diag band 2-deg straddle -> 1/2-deg valley sub-roots), then queue2.sh (B012, 4.683507 shells, 60 min each)
## CPU used (approx): ~0.6 CPU-h
