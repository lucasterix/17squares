# STATE le3b-types
Start: 2026-09-27 15:44:42 CEST. Wall-clock 600 min -> deadline 2026-09-28 01:44. Stop launching new computations at 23:14.
CPU cap 10 CPU-h; kill criterion > 3 CPU-h per type (then OFFEN). All heavy runs under nice -n 10, one at a time. Machine load ~35 on 10 cores.
Types: 4.683014 (BA013), 4.683018 (BA014), 4.685293 (BA019).
## Done (16:50)
- words extracted (data/words.json); generic type builder code/wtypes.py, types_def.py (full words T014/T018/T293, sub-words T014B9, T018A9, T293S12).
- rows.py (C^1 relaxed rows; bisector row exact form cos r/cos(r/2)), flp2.py (HiGHS), rig2.py (S4.2 node test + free expansion point
  + optional position-window slack bounds), bb2.py (B&B), run_box.py (basin box), fam.py (family roots, tree coordinates).
- checker/check_le3b.cpp (independent C++: own intervals, sin/cos, duals, Krawczyk solve, own rows, tree walk, definitional check).
- FLOAT: sub-words certify at w=0.1 cheaply (B9 23 nodes, S12 7 nodes) but fail at w=0.5 (box min U-1.2e-2 / U-8e-3);
  full words robust (box min w=0.5: +2.8e-3 (014), +2.9e-3 (018); w=1: +2.0e-3/+1.7e-3/..).
- Position window dpos=1/20 makes full-word certificates cheap: w=0.1 1 node each; T293 w=0.25: 29 nodes.
- Degeneracy: corner contact 13/5 (T014) has cell margin 0 -> dropped; parallel-path 4-cycles (4 on 9,0 in T018; 16 left of 10,15 in T014)
  cause singular boxes.
## CPU used (approx): 0.15 CPU-h
## Running
- T293 w=1/2 dpos=1/20 local (cap 60000) -> cert/local_T293_w050_d005.jsonl
## Next
- drop parallel-path links, T014/T018 w=0.25/0.5; sub-word family cells; checker on all; NCs; tex.
## Update 17:15
- engine v2: split expansion (Lambda at box centre, value at star point), tau bisector rows (Lemma bisexact b), well-conditioned basis
  picker, position-window slack bounds (dpos). Types frozen: T014t/T018t/T293t (full words, tau rows, drops: T014 (13,5),(16,15); T018 (4,0)),
  T293 (plain bisector), sub-words T014B9, T018A9, T293S12 (plain bisector, no position window).
- CERTIFIED (primary) + CHECKED (C++ checker, exit 0): T293 w=1/2 dpos=1/20: 20523 nodes, 10262 leaves, 355 CPU-s primary, 54 CPU-s checker,
  checker min margin 1.99e-4 over target.  -> cert/local_T293_w050_d005.jsonl
- primary: T293t w=1/10 (1 node), 1/4 (17), 1/2 (9765 nodes, 183 CPU-s), dpos=1/20 -> cert/local_T293t.jsonl
- FLOAT: T014t box minima w=0.25/0.5/1: U+6.5e-3/+5.8e-3/+5.8e-3 (tau rows make T014 robust).
## CPU used (approx): 0.5 CPU-h
## Running: job1 (runs/job1.sh): T293t w=1/2 dpos=1/50; T014t, T018t ladders 1/10,1/4,1/2.
## Next: NCs on small certs; sub-word families; w=3/4, 1 measurements; tex; RESULT.
