# STATE le1-arch (wave E / h2a: close the Cantrell double-arch family)
start: 2026-09-27 15:44:41 CEST; deadline 21:44; stop new computations 20:14. CPU cap 6 CPU-h.
## Done
- 15:50 read g4b RESULT sections 1-10, engine code s42cbf (geom/rig/flp/bb_s42_orig/far_archbf), checker check_arch_bf_far.cpp,
  L3 local bisector driver bb_l3bf.py + check_l3_bf.cpp (template for the frame-orthant local variant), nc_bf.py.
- copied engine modules verbatim to code/eng/ (hashes equal to g4b's s42cbf), remaining-pair list to runs/arch_remaining_g4b.json.
## Key numbers
- 80 open one-degree pairs (7 diagonal), tau_R in [26,37], tau_L in [28,40], FLOAT margin min 0.003044 max 0.005247.
## CPU used
- 0
## Next
- write code/eng/bb_archbf_loc.py (quarter slabs x 32 frame orthants), test on valley-bottom quarter pair; checker.
## Update 16:10
- code/eng/bb_archbf_loc.py (local bisector driver: global quarter slabs on [10,80], 32 frame orthants, r15/r16 full window,
  mirror i<=j on diagonal pairs, kill 5e5 nodes/pair). Tests (FLOAT cost): quarter pair [32.75,33]^2 32 roots 1752 nodes 8.8 s;
  one-degree roots (slab 1) on pair 22:22: 32 roots 32202 nodes 173 s (quarter variant 17122 nodes 98 s -> quarter chosen).
- PRODUCTION running since 15:55:12 (code/run_prod.sh, python pid 39256, nice 10), pairs hardest first (runs/pairs_by_margin.txt),
  output cert/arch_loc_raw.jsonl, log runs/prod.log. First pair 22:22 (valley bottom, diagonal): 320 roots ok, 17122 nodes, 98 s.
- checker/check_arch_bf_loc.cpp (= g4b check_arch_bf_far.cpp lines 1-821 verbatim + new local domain section loc_domain.inc +
  new main; clang++ -O2 -std=c++17 -ffp-contract=off). Pair list read from file, root boxes built by itself, a0/b0 exact strings.
- code/nc_loc.py: 16 controls on the one-pair sub-certificate 22:22 (full mode): NC0 positive accepted; NC1-NC13 rejected;
  NC14/NC15 (info) rejected -> all behave (runs/nc_loc_test.log, runs/nc_loc_test_22_22.json). NOTE: the intended SIGSTOP of the
  primary failed (pgrep returned two pids), so this 32 s NC run overlapped the primary (23 CPU-s).
## CPU used (so far)
- tests 9 + 173 s; NC test 23 s; production running.
## Update 16:22 -- cost-model runs done (production paused 16:06:12-16:20:40 by code/run_cost.sh; trap log shows wrong time)
Primary only (code/engw: wide-window geometry = production geometry + window-dependent kappa, EPS_BIS, S_W=3.70 for w>0.1),
root = quarter tilt pair x 32 frame orthants, maxnodes 20000/root, depth cap 48 (runs/cost.log, runs/cost_*.jsonl). FLOAT (cost):
| run | box | window | roots ok/tried | nodes | CPU s |
| W01 | basin [37,37.25]^2 | 0.1 uniform | 32/32 | 236 | 1.7 |
| W02 | basin | 0.2 uniform | 32/32 | 5326 | 31.5 |
| W03 | basin | 0.3 uniform | 24/32 (8 depth) | 32648 | 194.6 |
| W05 | basin | 0.5 uniform | 0/6 (LP BELOW U at a window point: 4.6754977) | 2416 | 13.8 |
| W10 | basin | 1.0 uniform | 0/2 (LP below U: 4.6752368) | 3744 | 21.4 |
| N0205 | basin | Q3,Q4 0.2 + others 0.5 | 6/10 (4 depth; killed early) | 15779 | 88.7 |
| N0210 | basin | Q3,Q4 0.2 + others 1.0 | 0/6 (below) | 985 | 5.9 |
| V02 | valley bottom [32.75,33]^2 | 0.2 uniform | 24/32 (8 depth) | 35896 | 205.8 |
Reference production valley bottom w=0.1: 32/32, 1752 nodes, 8.8 s.
FLOAT window scan at basin (runs/float_window_scan.log): min LP - U over 400 random/corner points: w 0.1 +3.5e-3, 0.2 +2.45e-3,
0.3 +1.35e-3, 0.5 -9.0e-4, 1.0 -6.9e-3, (Q34 0.2, others 0.5) +1.9e-3, (Q34 0.2, others 1) -2.7e-4, (Q34 0.1, others 1) +1.0e-4.
Incident: killing N0205 hit the /usr/bin/time wrapper, the python child ran ~10 s concurrently with W03 before being killed.
CPU: cost runs ~564 s + float scans ~20 s.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
## Update 16:40 -- FLOAT window-reach data (production paused 16:21:32-16:34:37 and 16:36:11-16:39:00)
- runs/float_reach_map.log / float_reach_summary.json: random-sample min LP - U on an 11x11 tilt grid (tau_R<=tau_L) for
  w = 1e-5, 0.1, 0.2, 0.3, 0.5, 1 (160 samples each; OPTIMISTIC: misses the worst point, e.g. basin w=0.3 +1.34e-3 vs B&B edge).
- runs/float_grid3_drop.log: exhaustive {-w,0,w}^7 scan at 3 tilts: worst pattern (r15-, r16+, d9-, d3-, d1 0, d4+, d10+);
  drop = 1.57e-3/1.63e-3/1.78e-3 (w=0.1) and 4.74e-3/4.91e-3/5.34e-3 (w=0.3) at basin/valley bottom/(20,30): linear,
  ~0.016-0.018 per degree -> FLOAT reach w*(tau) ~ margin_bf(tau)/0.0178 deg (basin 0.26-0.29, valley bottom ~0.17-0.19;
  matches the B&B edges W03 (basin 0.3: 8 depth fails) and V02 (valley bottom 0.2: 8 depth fails)).
- CPU: reach map ~785 s (6 x ~130 s), corner scans ~30 s, grid3 scan ~160 s.
## Update 17:00 -- chunked second check (machine load ~30 on 10 cores: my nice-10 processes get ~43-47% of a core)
- Production so far: 8/80 pairs (hardest first), 1002 CPU-s, 171276 nodes, 0 fails; predicted remainder ~4500 CPU-s (FLOAT
  margin model) -> ~2.8 h wall at 45%.
- Plan: check completed pairs chunk-wise while the primary is paused (code/extract_chunk.py + code/check_chunk.sh; full mode
  per chunk pair list; the union of the chunk pair lists = the 80 pairs, checked again by code/coverage.py).
- CHUNK A (8 pairs, runs/pairs_A.txt, cert/arch_loc_A.jsonl): 3520 roots, checker exit 0 ALL VERIFIED, 87398 node certificates,
  0 failed, min margin 5.705e-04 over U+1e-5; checker 90 CPU-s (201 s wall). Production paused 16:56:30-16:59:53.
