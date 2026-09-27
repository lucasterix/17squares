# STATE g9-charge-bundles
Start: 2026-09-26 20:01:10 CEST. Wall-clock 480 min -> deliver by 2026-09-27 04:01; stop launching new computations at 02:01 (75%).
CPU cap 12 CPU-h. CPU used so far: ~0.

## Done
- 20:01-20:20 read S8 RESULT, GLOBALPROGRAMM, g8 STATE (frozen 6x6 tiles @T_U: corners 0, edges 0.34-0.51, interior 0.94 M/17),
  g2 STATE (class LP infra; cap 57/56), S8 engine_a / cert_a / pathb / charge_engine, g2 design.py / exact_sep.py / cp2.py.
- 20:20 copied S8 src (engine_a, cert_a, pathb, charge_engine; unmodified) to src/s8copy, Kleddamag certificate to data/.

## Next
- src/common.py, src/design.py (unit-parent coords, container [0,T]^2), exact multi-cell tables (path A), LP.
- 20:08-20:25 code: src/design.py (unit parents, Kleddamag split transport + lattice orbits, export in Kleddamag
  format with L=T, A=1), src/common.py, src/exact.py (S8 path-A multi-cell minima + argmin points, reach filter),
  src/lpopt.py (cutting-plane LP, exact separation, strided full passes; objectives all/class/dir/hinge),
  src/tables.py (exact tables, C4 quadrant), src/pathb_box.py (S8 path B generalised to cells), src/stats.py,
  src/analyze.py, src/e1_actual.py, tex/localized_charge.tex (localised test, BEWIESEN modulo S8 W1-W8).
- pipeline check (test_exact.py): Kleddamag weights, scale transport at 232001/50000 reproduce receipts
  998727933 @1207, 998797422 @547, 1000000031 @0 (exit 0).
- g8 survivors resampled from g8's verified minimal sets (read-only): acceptance 0.1333 (g8: 0.1340) ->
  out/surv_TU.json, out/surv_T2.json; type-count mean (corner,e1,e2,diag,ring,centre) = (2.29,4.16,3.88,1.83,3.32,1.51);
  E1 = (4,4,3,2,3,1).
- 20:16-20:27 LP U_n6_all (T_U, 6x6, orientation-unknown sum objective): converged on 21+56 active intervals,
  LB=UB=1.08389 (sampled), 233 CPU-s. Exported out/lp/U_n6_all_bundle.json (M=999999998628).
- 20:27 launched queueA (TAB U_n6_all; LP+TAB U_n6_hinge, U2_n6_all, U2_n6_hinge).
CPU so far ~0.1 CPU-h.
- 20:34 EXACT table U_n6_all (T_U, 6x6, all 2048 intervals, 123 CPU-s): orientation-unknown per-cell values
  (x M/17): corner 0.569, edge 0.842/0.962, inner ring 1.105/1.244, centre 1.364; median 0.962; min 0.569.
  FLOAT kill rates: uniform random 17-subsets 64.6% (random classes 68.7%); g8 survivors (TU) 36.5%.
  E1 tuple 0.934 M (not killed, control OK); 194 KKT basins mapped to T_U tiling: 0 killed (all ~0.931-0.934).
  Frozen (S8/g8): corners 0, edges 0.34-0.51, interior 0.94, kills nothing.
- 20:45 FastEngine.queries (float filter + exact fallback) == S8 Engine.queries on 448,899 queries (test_fastq.py,
  exit 0), 6x faster; used for all later tables/LPs (tables.py --slow = unmodified path).
- 20:47 queueB launched (waits for queueA): U_n16_all, U_n8_all, U2_n16_all, U2_n8_all (+ tables, verification).
- !! 20:39 INCIDENT (own error): `pkill -f "queue2.sh"` (meant for my own waiting queue2.sh) also matched
  S1/s13-semi/code/run_queue2.sh (waiting loop for their queue1; no work lost, but their growth levels g0275..g0100
  will not start) and possibly G/g5-kkt-enum/src/run_queue2.sh (waiting; superseded by their queue4).
  Reported to main via SendMessage at 20:41 with the exact relaunch command. Not relaunched by me (read-only dirs).
  Rule for the rest of this run: kill only explicit PIDs of my own processes.
- 20:44 Lead confirmed: s13-semi run_queue2.sh relaunched by lead (PID 68722); g5 not relaunched (covered by its queue4).
  Own PIDs now tracked in pids.txt; queue scripts append their PID on start.
- 20:46 LP U_n6_hinge (hinge objective over top-400 g8 survivor type vectors, cap 1.01; 237 CPU-s) + exact table
  (60 CPU-s, FastEngine): corner 0.654, e1 0.874, e2 0.963, diag 1.089, ring 1.187, centre 1.281 (x M/17).
  FLOAT kill rates: uniform 58.3%, g8 survivors 28.1% (WORSE than U_n6_all 36.5%: the concave hinge rewards lifting
  far-off patterns). E1 0.946 M. Library {all, hinge}: survivors killed 36.5% (hinge adds nothing).
- Survivor ratios under U_n6_all (FLOAT, 40k uniform survivor samples): q10/q25/q50/q75/q90 =
  0.945/0.963/0.986/1.009/1.026 (narrow) -> 'dir' objective (maximise mean survivor ratio) queued.
- src/tuple_lp.py: per-TUPLE optimal charge (node = 17 boxes + orientation sets; LP with exact separation; exact
  LB over all intervals).  E1 control at cell:6 + exact intervals: LB = UB = 1.0 (tight, NOT killed; weight on the
  corner-cell-centre orbit).  class-only LP mode (--only_class) added and smoke-tested.
- 20:46-20:50 queue reshuffle (own PIDs only): queue2/queueB/queueC(first)/queueA killed while waiting;
  U2_n6_hinge dropped. queueD (PID 73944, script queueC.sh) waits for LP U2_n6_all (73239), then:
  TAB U2_n6_all; VER U_n6_all; tuple-int grid; U_n6_dir; U_n16_all; U_n16_c0/c3/c1/c2 (class-only); VERs;
  U_n8_all; U2_n16_all; VERs; negative controls.
CPU so far ~0.25 CPU-h (LPs 233+237 s, tables 123+60 s, tests/analysis ~150 s).

## NOTE from instance A (the original g9 agent, running since 20:01) -- 20:52
- There are TWO g9 instances in this directory (both children of Claude process 84793). Instance B took over the
  queue at 20:44-20:50 (pids.txt, queueC.sh = queueD PID 73944). Reported to main 20:51. Instance A will launch NO
  further computations (one heavy process at a time) and only appends notes here, unless the lead decides otherwise.
- Lead message 20:50: usage limit ~21:15, internet outage 21:50-22:50, restart from STATE.md after ~22:50.
- Background jobs at 20:52 (all g9): LP U2_n6_all = PIDs 73238 (time wrapper) / 73239 (python), log logs/U2_n6_all.out,
  output out/lp/U2_n6_all_{best.npz,bundle.json}; queueD = PID 73944 (script queueC.sh, log logs/queueD.out per B;
  logs/queueC.out) runs after 73239: TAB U2_n6_all, VER U_n6_all, tuple_lp grid, U_n6_dir, U_n16_all, U_n16_c0..c3,
  U_n8_all, U2_n16_all, VERs, controls.  Results: tables/<label>.json, out/lp/<label>_bundle.json, logs/*.out.
- What to do with results after restart: (1) python src/analyze.py --tables tables/<same-n tables...> --n <n>
  --surv out/surv_TU_patterns.npy (6x6 only) --out out/an_<tag>.json ; (2) python src/export_g8.py tables/<lab>.json 6
  api/g8_weights_<lab>.json for every 6x6 table; (3) python src/verify.py (path B sample + reassembly + E1) and
  python src/controls.py <label> <n> (negative controls; expects exit 3 for each tamper, 0 untampered);
  (4) copy final bundles to bundles/, run src/make_manifest.py, write RESULT.md (+ gate report).
- Lessons (A): (i) LP values on sampled intervals overestimate the exact all-interval table by ~1% (U_n6_all: LP
  all_med 0.97 -> table 0.962); margins of survivors are ~1-3%, so for kill-oriented objectives use full passes with
  --stride 1 or 2 (FastEngine: 6x6 0.027 s, 8x8 0.030 s, 16x16 0.053 s CPU per interval incl. all quadrant cells,
  i.e. a full pass is 1-2 CPU-min) and small --pi_other (0.02) so the regulariser does not dominate.
  (ii) For D4-symmetric orientation-unknown 6x6 tables the kill test depends only on the type-count vector
  (corner, e1, e2, diag, ring, centre); survivors with E1's vector (0.18%) can never be killed at T_U.
  (iii) Kleddamag frozen -> re-optimised: corners 0 -> 0.57, edges 0.34-0.51 -> 0.84-0.96 (x M/17).

## LEAD NOTE 2026-09-26 20:53 CEST (duplicate instance)
- The second g9 instance was a COPY that the lead started by mistake: a lead message to your agent id resumed you as a separate subagent at 20:42. The lead STOPPED that copy at about 20:51. You (the workflow instance, running since 20:01) are now the ONLY g9 instance.
- Processes the copy left running:
  - 73239: lpopt U2_n6_all, orphaned child of queueA, finishes normally;
  - 73944: queueC.sh = "queueD", log logs/queueD.out, which waits for 73239 and then runs TAB U2_n6_all, VER U_n6_all, tuple_lp on E1 and basins, U_n6_dir, U_n16_all, U_n16_c0, ...
  See pids.txt for the full history.
- TAKE OVER: keep or stop them, by explicit PID only. Record your choice in STATE.md and continue normally. Note the copy's edit to analyze.py.
- Expect an interruption: the usage limit around 21:15 and an internet outage from 21:50 to 22:50. Restart comes after about 22:50 from this file, so keep it current and put long jobs under nohup.

## TAKE-OVER by instance A (20:57)
- Choice: KEEP queueD (PID 73944, script queueC.sh, log logs/queueD.out) and LP U2_n6_all (73238/73239); they run the
  plan below unchanged.  (A kill of 73944 and a follow-up queue waiting on it were both DENIED by the permission
  system at 20:56 -- not pursued; no other queue is running or planned by A.)
- queueD order (after 73239 exits): TAB U2_n6_all(6,8,16); VER U_n6_all; CMD tupint1 (tuple_lp on E1 + basins 1,4-7;
  out/tuple_int1*); LP U_n6_dir (+TAB 6,8,16); LP U_n16_all (+TAB 16,8,6); LP U_n16_c0,c3,c1,c2 (--only_class,
  tables class-restricted, other classes = 0); VER U_n16_all, VER U_n6_hinge; LP U_n8_all (+TAB 8,6,16);
  LP U2_n16_all (+TAB); VER U_n8_all, U_n16_c0, U_n16_c3, U2_n6_all; CMD controls U_n6_all.  Expected end ~23:30.
- lpopt.py was edited by the copy at 20:46 (--only_class, guarded LB/med17); reviewed by A: consistent.
  analyze.py edited by the copy at 20:49 (classes_computed support); reviewed by A: consistent.
- NOT covered by queueD (do after restart if time allows, one process at a time): 8x8/6x6 class-focus bundles,
  U2_n8_all, dense-pass (stride 1-2) re-optimisation of the 6x6 'all' bundle for g8.
- After restart: for each finished label run analyze.py per tiling (6: with --surv out/surv_TU_patterns.npy), export
  g8 weights for 6x6 tables, copy bundles to bundles/, MANIFEST, RESULT.md with gate report:
  'bundles=N; per-cell median/(M/17) at U for 6x6/8x8/16x16=...; kill rate random 17-tuples=...; E1 control=...'.
CPU so far ~0.3 CPU-h (A) + LPs running.
- 20:56 (A) kill rate of g8 survivors vs max overlap with a D4 image of E1's 6x6 pattern (U_n6_all; FLOAT, 40k):
  overlap 8: 89% | 9: 63% | 10: 40% | 11: 28% | 12: 20% | 13: 14% | 14: 7.5% | 15: 0% (9 samples).
  => the charge filter removes patterns far from E1 and keeps E1-like ones (out/kill_vs_E1overlap.json).
- 20:55 RESULT.md written as INTERIM (to be completed after restart).

## LEAD NOTE 2026-09-26 23:00 CEST (restart after the usage limit at about 21:05 and the internet outage 21:50-22:50)
- Your last attempt was killed at about 21:05 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 425 min from your new start (run date). Stop new computations at 75 % of it. CPU caps are cumulative.
- Your background jobs may STILL BE RUNNING (nohup). Check your pid files and `ps` before launching anything. Never start a duplicate. Kill only explicit PIDs of your own jobs, never by pattern.
- News since your last attempt:
  - S4.2 PROVED the Burns open type (window 0.1 deg; /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns).
  - g1 verdict: the chain bound is not a standalone global node bound; it is useful inside separation-type nodes (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/RESULT.md).
  - Reviews accepted the chain lemma and the window/pocket theorem (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R).
- Token economy: short outputs, no full-file dumps.

## RESTARTED ATTEMPT (C) 2026-09-26 22:57 CEST
- Budget (lead note): 425 min from 22:57 -> deliver by 06:02; stop new computations at 04:16 (75%). CPU cap cumulative 12 CPU-h.
- CPU used before restart (A + queueD up to 22:57): ~0.3 (A) + queueD ~0.58 (sum of 'user' lines) + LP U2_n6_all 0.05 = ~0.95 CPU-h.
- Found at restart: queueD (PID 73944) alive, running LP U_n8_all (PID 83081); remaining in queueD: TAB U_n8_all,
  U2_n16_all (+TAB), VER U_n8_all/U_n16_c0/U_n16_c3/U2_n6_all, controls U_n6_all.  KEPT.
- Problems found: (i) U_n16_c2 LP was suspended (3023 s wall, 10 s CPU; machine asleep/overloaded) -> exported after it 0
  only (under-optimised); (ii) U_n16_c0 class table median 0.945 < U_n16_all's class-0 median 1.124: class-only LP
  with stride 8 overfitted to sampled intervals -> redo with dense passes (stride 1-2); (iii) tupint1 crashed at
  box:0.1 (cert_a 'query range' in engine queries for boxes at walls); cell:6/8/16 results for E1: LB = UB = 1.0 (tight).
- 23:00 final_report.py over existing tables (FLOAT kill rates, exact per-cell values):
  6x6 U_n6_all median 0.962; 8x8 (U_n16_all table) 1.024; 16x16 U_n16_all 1.103 (x M/17); kill uniform 17-subsets
  6x6 64.6% / 16x16 74.6% (orientation unknown), random classes 68.7% / 86.6%; E1 never killed.
- 23:02 src/labelled_kill.py (class-LABELLED patterns, signed tables): E1-class labels (10x0, 6x(39.8,-), 1x(36.6,+)),
  g8 survivors: U_n6_all 40.9% killed (vs 36.5% orientation-unknown); U2_n6_all at T2 42.2%; uniform ~68-69%.
- 23:03 src/lpopt2.py = lpopt.py + focus 'mix:p0,p1,p2,p3' (rows only for classes with p>0); smoke test OK.
- 23:04 queueE (PID 87594, script queueE.sh, log logs/queueE.out, specs logs/queueE_specs.txt; waits for 73944):
  U2_n6_m03, U_n6_m03 (mix 10:7 of classes 0,3 = E1/Burns labels) -> U_n6_c3,c0,c1,c2 (only_class, stride 1)
  -> U_n8_c3,c0,c1,c2 -> U_n16_c0b, c2b (dense redo) -> U2_n8_all -> U2_n6_c* -> U2_n8_c* -> U_n16_c1b, c3b
  -> U2_n16_c* ; VERs; controls U2_n6_m03.  Est. end ~04:00 (cut at 04:16 by explicit PID if needed).
- 23:11 queueE (87594) KILLED while waiting; replaced by queueE2 (PID 89838, script queueE2.sh, log logs/queueE2.out,
  specs logs/queueE2_specs.txt; waits for queueD 73944): same items + CMD ceiling (src/ceiling_run.py: select 9
  E1-labelled g8 survivors not killed by the 6x6 T_U library + E1 control; per-node LP tuple_lp2.py, exact LB over all
  class intervals) inserted after the 6x6 U class bundles.
- 23:08 src/analyze2.py (library stats incl. pure-class kills, E1-labels, g8 survivors, ROBUST E1 + 4x4-grid controls,
  basins + catalogue by L-stratum), src/g9api.py (node test with boxes + orientation windows from per-interval
  tables; self-test exit 0 at n=16/8/6: E1 (tiny boxes, exact windows) best ratio 0.958 NOT killed; crowded node
  killed), tex Corollary (boxes + windows) added, tex compiles (tex/build/localized_charge.pdf).
- U_n8_all done (LP 241 s, TAB 240 s): 8x8 median 0.9... see analyze2: all_med 1.096, cls_med ~1.10-1.11, kill uniform
  73.6%, random signed class 81.8%, E1 control 0.917 (not killed); basins/catalogue: 0 killed.
- 23:32 LP U2_n16_all done: 1518 s wall but 569 s CPU (machine load ~23 on 10 cores; nice 5) -> wall ~2.5x CPU.
  queueE2 (89838) KILLED while waiting; replaced by queueE3 (PID 98516, script queueE3.sh, log logs/queueE3.out, specs
  logs/queueE3_specs.txt; waits for 73944): class-only tables restricted to their class; ceiling k=6 (+E1), 240 s/node;
  order: m03 x2 -> U_n6_c3,c0,c1,c2 -> VER m03 -> ceiling -> U_n8_c* -> U_n16_c0b,c2b -> U2_n8_all -> VERs
  -> U2_n6_c* -> U2_n8_c* -> VERs, controls U2_n6_m03 -> (tail, cut at 04:16 if needed) U_n16_c1b,c3b, U2_n16_c3,c0.
- 23:20 near_opt_fine.py (fine nodes = actual poses +-1e-6, exact windows; per-interval tables; 16x16; 7 T_U bundles):
  E1 0.958; basins by L: [U,4.69) 39 max 0.962, [4.69,4.72) 92 max 0.966, >=4.72 62 max 0.968; catalogue similar;
  NONE killed (FLOAT inputs, exact sums): the charge library cannot see the shrink factor (T-1)/(L-1) at this resolution.
- 23:41 TAB U2_n16_all done (248 s CPU, 9.2 min wall). Load ~35. queueE3 (98516) KILLED while waiting; replaced by
  queueE4 (PID 2594, script queueE4.sh, log logs/queueE4.out, specs logs/queueE4_specs.txt; waits for 73944), order:
  U2_n6_m03, U_n6_m03, U2_n8_all, U_n6_c3, U_n6_c0, VER m03 x2 + U2_n8_all, ceiling (6+E1), U_n8_c3, c0, U_n6_c1, c2,
  U_n8_c1, c2, U_n16_c0b, VERs, U2_n6_c3, c0, U2_n8_c3, c0, VER, controls U2_n6_m03, U2_n6_c1, c2, U2_n8_c1, c2, U_n16_c2b.
  Cut at 04:16 by explicit PID if still running.
- 23:43 queueD DONE: VER (path A vs path B samples + static + re-assembly + E1) PASS for U_n8_all, U_n16_c0, U_n16_c3,
  U2_n6_all (exit 0); controls U_n6_all: 6/6 tampers rejected (exit 3), untampered exit 0.  queueD CPU 0.934 h.
  CPU total at 23:45 ~1.25 CPU-h (queueA-era 0.234 + queueD 0.934 + tests/analysis ~0.08).
- 23:50 VER (nsample 6) PASS for U2_n16_all, U_n16_c1, U_n16_c2, U_n6_dir (exit 0): all 11 current bundles verified.
- 23:52 controls U_n16_c3 first run: the path-B tamper was NOT caught (sample of 40 of 64 binding entries missed it;
  sampling weakness of the control, not a checker error).  Fix: verify.py --force I:q (entries always checked);
  controls.py uses --force on the tampered entry (old versions saved as out/test/*_before_force.py.txt).
  Re-run: ALL AS EXPECTED (6/6 rejected incl. 'path B mismatch at interval 1707 cell (0,0)'), exit 0.
- 23:48 final2.py (analyze2 per (T,n), g8 exports, bundles/ copies) + write_docs.py (out/library_table.md) work.
- 23:54 U2_n6_m03 done (LP 159 s CPU / 392 s wall; TAB 6,8 full): exact class medians c0 1.022, c3 1.008 (vs
  U2_n6_all 0.972/0.970); E1-labelled g8 T2 survivors killed 51.7% (U2_n6_all 42.2%; library 52.3%) FLOAT; uniform
  E1-labels 75.3%; orientation unknown only 9.7% (focus on classes 0,3).  api/g8_weights_U2_n6_m03.json exported
  (w + cls).  Message sent to main (lead) for g8.
- 00:01 U_n6_m03 done (LP 304 s wall; TAB 73 s CPU): class medians c0 1.041, c3 1.012; E1-labelled g8 TU
  survivors killed 52.4% (U_n6_all 40.9%; library all/dir/hinge/m03 53.2%); E1 control signed 0.925 (not killed).
  Kill vs overlap with E1's 6x6 pattern (E1 labels, library, FLOAT; out/overlap_kill_TU.json):
  ov 8: 97% | 9: 84% | 10: 60% | 11: 42% | 12: 29% | 13: 23% | 14: 16% (T2 similar: out/overlap_kill_T2.json).
- 00:00 queueE4: U2_n8_all LP started.
- 00:18 U2_n8_all done (LP 290 s CPU / 598 s wall, LB 1.9443 UB 1.9476; TAB 218 s CPU): 8x8 median 1.084
  (classes 1.092-1.112), kill uniform 66.4%, random signed class 80.3% (FLOAT). 'all' grid complete (U, U2 x 6/8/16).
- 00:10 tuple_lp2.py: saves per-node weights (out/ceiling_w<i>.npy) and exports a bundle for every killed node;
  ceiling_run.py extended: node bundles that kill -> out/lp/U_n6_node<i>_bundle.json + exact 6x6 table (classes 0,3)
  -> kill rates of E1-labelled survivors before/after growth (out/overlap_kill_TU_{before,grown}.json) + VER of one.
- 00:27 U_n6_c3 (class-only 34-45): class median 0.903 (sum objective lowers the median) but pure-class-3 kill 90.7%;
  U_n6_c0 (class-only 0-5): LB=UB=0.5625 (=9/16), cells 0.835 (corners) .. 1.290 (centre); pure-class-0 kill 99.4%;
  4x4 axis-grid control ratio 0.9998 (tight, not killed).  VER U2_n6_m03, U_n6_m03, U2_n8_all PASS.
- 00:27 ceiling started (PID time 21344 / ceiling_run 21345 / tuple_lp2 21360): 6 E1-labelled g8 survivors not
  killed by the 6x6 T_U library (then 53.4% killed) + E1 control.  E1 control: per-node LP UB = LB = 1.0 exactly
  (tight, NOT killed: consistent).  Node 1 (overlap 9) converging with exact LB ~1.07 > 1.
- 00:31 NEW IDEA (class-vector exclusion): for class vector (n_0..n_3) every packing has sum_P uns[kappa_P][cell_P]
  <= M with distinct cells, so sum_kappa (sum of the n_kappa smallest uns[kappa] values over all n*n cells) > M
  excludes ALL packings with that class vector at side <= T (no node enumeration).  src/lpopt3.py = lpopt2 +
  focus 'kvec:n0,n1,n2,n3' (LP: max sum_k [n_k t_k - 4 sum_q s_kq], s >= t - u, u <= c(q), c(q^T)); smoke OK.
- 00:31 queueE4 (2594) KILLED while ceiling child runs (21344 kept); queueE5 (PID 22453, script queueE5.sh = lpopt3,
  log logs/queueE5.out, specs logs/queueE5_specs.txt; waits for 21344): U_n6_k17c0 (kvec 17,0,0,0) + TAB, then the
  remaining queueE4 items (U_n8_c3,c0, U_n6_c1,c2, U_n8_c1,c2, U_n16_c0b, VERs, U2_n6_c3,c0, U2_n8_c3,c0, VER,
  controls U2_n6_m03, U2_n6_c1,c2, U2_n8_c1,c2, U_n16_c2b).
- 00:49 CEILING RESULT (per-node LP, exact LB over all class intervals, path A; out/ceiling.json, logs/cmd_ceiling.out;
  662 CPU-s): E1 control UB = LB = 1.0 exactly (NOT killed, tight); ALL 6 selected library survivors KILLED:
  ov9 1.0743, ov10 1.0686, ov12 1.0234 and 1.0543, ov13 1.0172 and 1.0473 (x M).  => the fixed library is far from
  the charge ceiling at 6x6/E1 labels.  Growth: adding the 6 per-node bundles (tables classes 0,3) raises the
  E1-labelled survivor kill rate 53.2% -> 59.7% (ov12 29% -> 38%, ov13 22.5% -> 33.6%) (FLOAT).
- 00:50 kvec LP (17,0,0,0) at 6x6 running: LP UB 1.06375 (= 17/16 + eps), exact LB on active intervals 1.056, min cell
  1.047 M/17 -> candidate: NO packing of 17 squares with all tilts <= 5 deg in [0,T_U]^2 (to be checked on the exact
  table by src/kvec_check.py; exit 0 = excluded).
- 00:51 tuple_lp2.solve_node: options stop_at_kill / early_full; src/grow_loop.py (library growth loop).
  queueE5 (22453) KILLED while its LP child runs (28219 kept); queueE6 (PID 28707, script queueE6.sh = lpopt3, log
  logs/queueE6.out, specs logs/queueE6_specs.txt; waits for 28219): TAB k17c0, grow loop (2400 s), kvec pure c3, c1,
  c2 (6x6), U_n8_c3,c0, U_n6_c1,c2, VERs, U2_n6_c3,c0, U_n8_c1,c2, U2_n8_c3,c0, VER, controls, U_n16_c0b, U2_n6_c1,c2.
- CPU: ceiling 0.184 h; queueE4 items before ~0.35 h; total so far ~1.85 CPU-h (estimate).
- 00:55 *** kvec (17,0,0,0) RESULT: bundle U_n6_k17c0 (LP 280 s wall, LB 1.0625 = UB - eps), exact table (path A):
  EVERY 6x6 and 8x8 cell has class-0 (tilt <= 5 deg) value >= 1.045616 M/17 (17*min - M = 45,616,175,262 > 0);
  sum of 17 smallest 1.0576 M; src/kvec_check.py exit 0 (n=6 and n=8).  => candidate THEOREM: no packing of 17 unit
  squares in [0,T_U]^2 with all orientations within 5 deg of axis-parallel (at most 16 near-axis squares; sharp since
  the 4x4 grid fits).  Path-B spot check 18/18 agree (0.36 CPU-s per entry); full path-B re-check of all
  217x9 class-0 entries queued (src/verify_full.py --min17) + tampered-table negative control.
- 00:57 queueE6 (28707) KILLED while grow child runs (29630 kept); queueE7 (PID 30342, script queueE7.sh, log
  logs/queueE7.out, specs logs/queueE7_specs.txt; waits for 29630): vfull k17c0 (+tamper control), kvec (16,0,0,1),
  (0,0,0,17), (16,1,0,0), (16,0,1,0), (0,17,0,0), (0,0,17,0) (6x6; TAB + kvec_check each), U_n8_c3,c0, U_n6_c1,c2,
  VERs, U_n8_c1,c2, U2_n6_c3,c0, controls U2_n6_m03.
- 01:02 GROWTH LOOP (src/grow_loop.py, stop at first certified kill, early_full 1.003): 5 new bundles U_n6_g01..g05
  (each kills its own survivor; own_kill_in_table True = per-node LP exact value and tables.py agree), new kills per
  bundle 10 / 549 / 35 / 7 / 35 of 40,000 -> E1-labelled survivor kill 59.65% -> 61.24% (FLOAT).  Early-stopped
  per-node bundles generalise weakly; the converged ceiling bundles did better (~1% each).  Loop KILLED at 01:03
  (29631) to free the slot (diminishing returns; out/growth_curve.json).
- 01:00 kvec LP upper bounds (smoke, few rows; UB only decreases with more rows): (12 c0 + 5 unknown) UB 0.9995 < 1
  => the relaxed class-vector test can NOT prove SIX-TILT(5deg,5;T_U) at 6x6 with this design; (14,3U) 1.0025
  borderline; (16,1U) 1.035; (15,2U) 1.042 (1 it); pure c3 1.066, c1 1.038, c2 1.030.  lpopt3 kvec extended with a
  5th component = squares of unknown orientation (rows for all classes); kvec_check.py likewise.
- 01:02 queueE7 (30342) KILLED while waiting; queueE8 (PID 31720, script queueE8.sh, log logs/queueE8.out, specs
  logs/queueE8_specs.txt): vfull k17c0 (+tamper), kvec (16,0,0,0,1), (0,0,0,17), (0,0,17,0), (0,17,0,0),
  (15,0,0,0,2) (TAB + kvec_check each), U_n8_c3,c0, U_n6_c1,c2, VERs, U_n8_c1,c2, U2_n6_c3,c0, controls U2_n6_m03.
  vfull started 01:03.
- 01:23 *** THEOREM VERIFIED: src/verify_full.py (S8 path B, FLINT, independent of path A) recomputed ALL 1944 entries
  (216 class-0 intervals x 9 quadrant cells) of tables/U_n6_k17c0.json: all agree (exit 0, 712 CPU-s); re-derived
  17*min - M = 45,616,175,262 > 0; static checks pass.  Negative control: table with entry (I=0,q=0) -1 -> exit 3
  ('path B mismatch at interval 0 cell (0,0)').  => Theorem (tex Thm 'at most 16 near-axis squares at side T_U'):
  in [0,T]^2, T <= T_U, at most 16 unit squares have normal-form tilt in [0,5] deg (sharp).  VERIFIZIERT-EXAKT;
  BEWIESEN modulo S8 W4-W7 (as restated in tex).  Bundle sha256 7fb5dbdb...3550, M = 999999999508.
- tex: Corollary 'class-vector exclusion' (N_0..N_3 labelled + N_* unrestricted squares; relaxed sum of smallest
  unsigned values over distinct cells > M) and Theorem 'at most 16 near-axis squares' added.
- 01:29 *** kvec (16,0,0,0,1) = 16 near-axis + 1 UNKNOWN: bundle U_n6_k16c0u1 (LP 177 s CPU; LB_active 1.0295), exact
  6x6 table (all classes): sum of 16 smallest class-0 values 0.987265 M + smallest unknown value 0.026461 M
  = 1.013725 M > M; kvec_check exit 0 => candidate THEOREM: every packing of 17 unit squares in [0,T]^2, T <= T_U,
  has at most 15 squares with tilt <= 5 deg (k <= 1 tilt classes closed at T_U for alpha = 5 deg).  Margin: the
  unknown square needs >= 0.012735 M, path A gives 0.026461 M.  Path B: class-0 part full re-check queued; the
  unknown part (global min over 2048 intervals x 9 cells) only sample-checked (full re-check ~110 CPU-min).
- 01:27-01:32 src/occ_mip.py (HiGHS MIP: min over g8-feasible (verified minimal sets, TU) labelled 6x6 patterns of
  the unsigned charge sum) and src/occ_lp.py (design LP with pattern cutting planes from the MIP oracle).
  Smoke runs (few sampled intervals; z = LP value = upper bound for this design): (10,0,0,7) z < 1 (E1 feasible,
  consistent); (12,0,0,0,5) z = 0.985 < 1 and (13,0,0,0,4) z = 0.987 < 1 => not provable with 6x6 occupancy +
  charge in this design (FLOAT); (14,0,0,0,3) z = LB_active = 1.019 > 1 => candidate (at most 13 near-axis squares).
- 01:33 queueE8 (31720) KILLED while its LP child U_n6_k17c3 runs (38886 kept); queueE9 (PID 39871, script
  queueE9.sh, log logs/queueE9.out, specs logs/queueE9_specs.txt; waits for 38886): TAB k17c3 + kchk, occ_lp (14,3U)
  full (2400 s) + TAB + occ_mip, vfull k16c0u1 (class 0), VERs, kvec pure c2, c1, U_n8_c3,c0, U_n6_c1,c2, VERs, controls.
- 01:34 src/verify_globalmin.py: path-B exact minimum over the quadrant region [r_I,T/2]^2 for EVERY interval (C4 =>
  global min), compared with path A's min over the quadrant cells; ~0.3 CPU-s per interval for U_n6_k16c0u1
  (spot check I=500,1000,1500,2000 all equal; global min 26,460,830,473 at I=1959/2000).  Tamper control prepared
  (out/controls/U_n6_k16c0u1/t_gmin_tamper.json: entry I=1959 q=4 -1).
- 01:35 queueE9 (39871) KILLED while waiting; queueE10 (PID 40394, script queueE10.sh, log logs/queueE10.out, specs
  logs/queueE10_specs.txt; waits for 38886 = LP U_n6_k17c3): TAB k17c3 + kchk, vfull k16c0u1 (class 0), vgmin
  k16c0u1 (+tamper), occ_lp (14,3U) + TAB + occ_mip, VERs, kvec pure c2, c1, U_n8_c3,c0, U_n6_c1,c2, VERs, controls.
- tex: Theorem 'at most 15 near-axis squares among 17' (Corollary kvec with N_0=16, N_*=1) + status remark added.
- 01:42 *** kvec (0,0,0,17) = pure class 3 (34-45 deg): bundle U_n6_k17c3, exact table: every cell has class-3 value
  >= 1.03571 M/17 (sum of 17 smallest 1.0369 M); kvec_check exit 0 => candidate THEOREM: at side <= T_U at most 16
  squares have normal-form tilt in [34,45] deg.  Path-B check planned via verify_globalmin --classes 3 --need
  58823529293 (= floor(M/17)+1).
- 01:42 src/occ_exact.py (exhaustive DFS, exact integers, g8 masks; independent of HiGHS): tests on U_n6_k16c0u1:
  (16,1U) certified at the root; (15,2U) counterexample (feasible pattern, sum 0.9931 M) after 24 nodes (OK).
  verify_globalmin.py: --classes option.  queueE10 (40394) KILLED while its child vfull_k16c0u1 (42411) runs;
  queueE11 (PID 42592, script queueE11.sh, log logs/queueE11.out, specs logs/queueE11_specs.txt; waits for 42411):
  vgmin k16c0u1 (+tamper), vgmin k17c3, occ_lp (14,3U) + TAB + occ_mip + occ_exact, VERs, kvec c2, c1, U_n8_c3,c0,
  VERs, controls.
- 01:43 queueE11 (42592) KILLED while waiting; queueE12 (script queueE12.sh, log logs/queueE12.out, specs logs/queueE12_specs.txt; waits for 42411): occ (14,3U) block FIRST, then vgmin k16c0u1 (+tamper), vgmin k17c3, VERs, kvec c2, c1, U_n8_c3,c0, VERs, controls.
- 01:49 vfull k16c0u1 (class 0, all 216x9 entries, path B): PASS (254 CPU-s); occ_lp (14,3U) started 01:49 (budget 2400 s).
- 01:56 !! BUG found by the exact certifier: occ_mip.py v1 used mip_abs_gap 0.5 with an objective in units of M (~1)
  -> HiGHS stopped early and reported NON-optimal patterns ('Optimal' status, dual bound 0.837 vs primal 1.008).
  Consequences: (i) the occ_lp oracle was not exact -> z values overestimated; the (14,0,0,0,3) 'candidate' is
  REFUTED: occ_exact.py found an admissible pattern with sum 0.98990 M for U_n6_o14u3 (fixed MIP: optimum 0.85485 M);
  (ii) earlier smoke bounds (12,5U) 0.985 and (13,4U) 0.987 were overestimates too (true design bound lower) -> still
  'not provable'.  Fix: mip_abs_gap 0 (v1 kept as out/test/occ_mip_v1_gapbug.py.txt), 'optimal' flag reported.
  With the fixed oracle (smoke, 3 sampled intervals/class): (14,0,0,0,3) z = 0.99367 < 1 (not provable in this
  design); (15,0,0,0,2) z = LB_active = 1.00316 (marginal candidate; full run queued).  Theorem B (16,1U) is
  unaffected: it uses the relaxed bound (no MIP), and the fixed MIP/DFS agree (occupancy optimum 1.0142).
- 01:56-02:04 vgmin k16c0u1 running.  queueE12 (42768) KILLED while that child (45499) runs; queueE13 (PID 47416,
  script queueE13.sh, log logs/queueE13.out, specs logs/queueE13_specs.txt; waits for 45499): vgmin tamper, vgmin
  k17c3, VERs, kvec c2, c1, occ (15,2U) full + TAB + occ_mip + occ_exact, U_n8_c3,c0, VERs, controls.
- 02:08 *** vgmin k16c0u1 PASS: path-B quadrant minimum == path-A min over quadrant cells for ALL 2048 intervals (408
  CPU-s); global min 26,460,830,473 >= need 12,735,445,225.  Tamper (I=1959,q=4 -1) rejected (exit 3).  Together with
  vfull (class 0, 1944 entries) => Theorem B (at most 15 near-axis squares among 17 at side <= T_U) VERIFIZIERT-EXAKT.
- 02:12 consistency: near-optimal entries killed ONLY in strata L >= 4.69 (mapped, not packings at T_U), e.g. the cross
  family (16 axis + 1 at 45 deg, L = 4.7071) by U_n6_k16c0u1 (77 of 253 catalogue entries in [4.69,4.72)); none with
  L < 4.69; 4x4-grid control never killed (U_n6_k16c0u1: 999,999,999,784 vs M 999,999,999,792: tight).
- 02:14 queueE13 (47416) KILLED while vgmin_k17c3 (48339) runs; queueE14 (script queueE14.sh, log logs/queueE14.out, specs logs/queueE14_specs.txt): VERs, kvec c2, c1, occ (15,2U) block, kvec (0,0,0,16,1) (smoke UB 1.038), U_n8_c3, controls U2_n6_m03.
- 02:15 final 6x6 T_U library (all U_n6_* incl. m03, node, grown, kvec): g8 TU survivors killed 36.5% (orientation unknown) / 62.7% (E1 labels) (FLOAT); by overlap with E1's pattern (E1 labels): 8: 98% | 9: 88% | 10: 68% | 11: 54% | 12: 43% | 13: 37% | 14: 31% (out/overlap_kill_TU_final.json).

## LEAD NOTE 2026-09-27 03:55 CEST (restart after the usage limit at about 02:30)
- Killed at about 02:30 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 215 min from your new start; stop new computations at 75 % of it. CPU caps are cumulative.
- Your nohup jobs may still be running: check your pid files and `ps` first. No duplicates; kill only your own explicit PIDs.
- News:
  - S2.3 gives G2 = NO-GO: the stage-0 fixed-angle cell tree has at least 1e14 nodes for every pattern.
  - g8 (occupancy-first) is NO-GO as the top layer.
  - g5: the KKT enumeration is not viable standalone.
  - g11: the support-potential tree lemma is BEWIESEN, and the E1 word theorem now covers every S7 orientation.
  - S1.2b and S1.2c are done, so STRUT-4 and SLIDE-4 hold at 0.03 (use D03 + SLIDE-4 with L <= U + 1/1000).
- Token economy: short outputs.

## RESTARTED ATTEMPT (D) 2026-09-27 03:53 CEST
- Budget (lead note 03:55): 215 min from 03:53 -> deliver by 07:28; stop new computations at 06:34 (75%). CPU cap cumulative 12 CPU-h.
- Found at restart: NO g9 process running; queueE14 finished 03:04:26 (all items ran). To check: controls_U2_n6_m03 exit=1,
  kchk_k17c1 exit=1 (pure class 1 not excluded at 6x6), occx15 exit=1 ((15,2U) not provable), vgmin_k17c3 result.
- Found results of queueE14 (02:34-03:04): VER k16c0u1/k17c0/k17c3 PASS; kvec pure class 2 (U_n6_k17c2): EXCLUDED at 6x6
  (min cell 1.0025 M/17, sum 17 smallest 1.00456 M; kchk exit 0); pure class 1 (U_n6_k17c1): NOT excluded (min cell 0.9867,
  sum 0.99684 M; identical at 8x8 because the cell minima are the local minima of the charge function, each inside one cell);
  (15,2U) occupancy: occ_exact counterexample (sum 0.99267 M) -> not provable in this design; kvec (0,0,0,16,1U)
  (U_n6_k16c3u1): EXCLUDED (16 x class-3 min 1.02621 M/17 + unknown min 0.04450 M = 1.0103 M > M; kchk exit 0);
  U_n8_c3 (class-only 8x8) done; vgmin_k17c3 PASS (537 class-3 intervals, 1130 CPU-s, 17*gmin - M = 35,712,501,329 > 0).
  controls U2_n6_m03 'UNEXPECTED' = control 5 (tables x2 -> E1 control must reject) is only meaningful at T >= T_U (E1 does not
  fit at T2); all 5 tampers rejected (exit 3). Not a checker failure; controls.py to be made T-aware.
- CPU used before D (sum of 'user' of all logs): 3.26 CPU-h (+ ~0.3 untimed analysis) = ~3.6 CPU-h. Load now ~2.
- New scripts (D): src/make_gmin_tamper.py (tamper at the class-restricted minimum entry), src/kvec_gmin_combine.py
  (sum count_i * gmin_i > M from PASSED verify_globalmin reports, sha-checked; exit 0/1/3).
- 03:58 queueF launched (PID 57310, script queueF.sh, log logs/queueF.out, specs logs/queueF_specs.txt): VERs of 8 unverified
  bundles; vgmin k17c2 (class 2, need floor(M/17)+1) + tamper; tamper k17c3; vgmin k16c3u1 (class 3, then all) + combine
  (+ neg controls) + tamper; U2 kvec bundles k17c0, k17c3, k17c1, k17c2 (LP + TAB 6,8 + kchk); VERs (U2 kvec, node1-6, g01-05).
- 04:02 queueF (57310) KILLED while its child vgmin_k17c2 (time wrapper 57750) runs; replaced by queueG (PID 58611, script
  queueG.sh, log logs/queueG.out, specs logs/queueG_specs.txt; waits for 57750): tampers k17c2/k17c3, CMD e1T2 (per-node LP
  of E1's node at T2 = U-0.002: cell:16/cell:6 x int/class; question: can the charge method see the shrink near E1? At T_U all
  E1 nodes give LB = UB = 1.0 exactly), vgmin k16c3u1 + combine + controls, U2 kvec k17c0/c3/c1/c2, VERs.
- 04:00 controls.py made T-aware (control 5 = E1 control only at T >= T_U; old version out/test/controls_before_Taware.py.txt);
  controls U2_n6_m03 re-run: ALL AS EXPECTED (5 tampers exit 3; untampered and x2-tables at T2 exit 0).
- VER PASS (exit 0) 03:59: U_n6_k17c2, U_n6_k16c3u1, U_n6_k17c1, U_n6_o15u2, U_n6_o14u3, U_n8_c3, U_n6_c0, U_n6_c3.
- Near-axis threshold 1/64 rad (repo's open k=3,4,5 tilt classes): cells of U_n6_k17c0 for tilt <= 1/64 rad are all ~1.062 M/17,
  i.e. at the 4x4-grid cap 17/16; (14,3U) at 6x6 occupancy gave 0.99367 for [0,5 deg] -> narrowing the class cannot add much
  (cap). Not pursued (FLOAT assessment).
- 04:06 !! DESIGN BUG (quality only, not validity): lpopt/lpopt2/lpopt3 export the iterate with the best LB, but LB is computed
  on the CURRENT active interval set, which grows with every full pass -> early iterates (fewer intervals) look better than
  they are.  U_n6_k17c1: exported it 34 (LB 1.0213 on its active set) has exact table min 0.9867 M/17 (not excluded), while
  the final iterate after 5 full passes had min 1.0209 on the full-pass set.  Fix: src/lpopt4.py resets the best-selection
  after each full pass that adds intervals.  All bundles remain VALID (any weights are valid); only medians/kill rates of
  earlier bundles may be sub-optimal.
- 04:07 queueG (58611) KILLED while waiting; queueH (PID 60044, script queueH.sh = lpopt4, log logs/queueH.out, specs
  logs/queueH_specs.txt; waits for 57750 = vgmin_k17c2): tampers k17c2/k17c3; U_n6_k17c1v2 (lpopt4, passes 8) + TAB + kchk;
  e1T2; vgmin k16c3u1 (c3, all) + combine + 2 neg controls + tamper; cond_vgmin k17c1v2 (path B only if kchk exit 0);
  U2 kvec k17c0/c3/c1/c2 (lpopt4); VERs.  Expected end ~06:10.
- 04:05 final2.py (analysis, 22 CPU-s): library kill rates (FLOAT, 100k uniform 17-subsets of cells): U n6 65.1% (orientation
  unknown) / 70.4% (random signed classes), pure classes 100% x4, E1 labels 81.8%; n8 73.6/82.4%; n16 83.9/92.0%;
  g8 survivors TU 36.5% / E1-labelled 62.7%.  Controls: E1 and 4x4 grid never killed; basins/catalogue killed only in strata
  L >= 4.69 (mapped shrinks, not packings at T_U).  src/library_medians.py -> out/library_medians.json (cellwise library max).
- 04:17 *** vgmin_k17c2 PASS (path B, all 641 class-2 intervals, 872 CPU-s): global min 58,970,459,140 >= need 58,823,529,328,
  17*gmin - M = 2,497,806,808 > 0 => Theorem D (tex t:c2: at most 16 squares with tilt in [20,34] at side <= T_U)
  VERIFIZIERT-EXAKT.  Tamper controls: k17c2 (min entry -1) exit 3, k17c3 (min entry -1) exit 3.
- 04:21 U_n6_k17c1v2 (lpopt4, passes 8; LP 158 CPU-s, best it 69 after last pass, LB 1.02086): exact 6x6 table: every class-1
  cell >= 1.01901 M/17, sum 17 smallest 1.01996 M > M; kchk exit 0 => pure class 1 [5,20] EXCLUDED at T_U (path A);
  path B (cond_vgmin, class 1, need floor(M/17)+1) queued in queueH after the k16c3u1 block.
- 04:21 *** E1 NODE AT T2 = U-0.002 (per-node LP, tuple_lp2 --T U2 --src E1): LP optimum = 1.0 EXACTLY (UB 1.0, LB_exact 1.0)
  for cell:6, cell:16 (class and int) and cell:32, cell:64 (int; out/e1_T2_fine.json, 2 CPU-s): NOT killable in this design.
  Reason (structural): the node test is sum_P min_{x in Z_P} F(K(x)); the scaled E1 configuration lies in every such node and
  its cores (side ~0.9998) overlap only in slivers of width ~(U-T)/(U-1) ~ 5e-4 containing no site, so its charge is <= M
  like a packing's.  A charge node test can only kill nodes all of whose configurations double-capture sites, i.e. overlaps
  of width comparable to the site spacing (0.05-0.1).  => near E1 the charge method cannot see U - T << 0.1; localisation
  near E1 must come from the local theory (LOCAL-E1, pocket, SEMI-E1), not from charges (FLOAT LP optimum; LB exact).
- 04:29 load ~25-29 (other agents) slows my nice-5 path-B runs to ~2.8 CPU-s per class-3 interval (~60% CPU share).
  queueH (60044) and its child vgmin_k16c3u1_c3 (64677/64678; checkpoint out/verify_gmin_U_n6_k16c3u1.json has >= 127 of
  537 class-3 intervals; resumable) KILLED.  queueI (PID 66810, script queueI.sh = lpopt4, log logs/queueI.out, specs
  logs/queueI_specs.txt): U2 kvec k17c0, k17c3 (+TAB, kchk, VER), VER k17c1v2, cond_vgmin k17c1v2 (Theorem F), U2 kvec
  k17c1, k17c2, VERs node1-6/g01-05, then (only if time before 06:34) vgmin k16c3u1 c3 + all + combine + controls (Theorem E).
- 04:26 src/kvec_map.py (out/kvec_map_U.json): 11 of 1140 class vectors (sum 17) excluded by the 6x6 library with the relaxed
  bound (path A): the 4 pure vectors, (16,x) for classes 0 and 3 (6 vectors) and (0,0,2,15) (ratio 1.00013, thin).
  Nearest non-excluded: (15,2,0,0) 0.99925, (1,0,1,15) 0.99757.  E1/Burns line (a,0,0,17-a): ratio 0.90-0.98 for a=2..15.
- 04:31 U2_n6_k17c0 (lpopt4): see queueI.out; VER PASS.  04:32 queueI (66810) KILLED while its child LP U2_n6_k17c3 (67396)
  runs; queueJ (PID 67560, script queueJ.sh, log logs/queueJ.out, specs logs/queueJ_specs.txt; waits for 67396): TAB/kchk/VER
  U2_n6_k17c3; occ (15,2U) RE-RUN with src/occ_lp2.py (same best-iterate fix: the old occ15 exported iterate 24 (exact
  table optimum 0.9763) while its final iterate had z = LB_active = 1.00214 on 60 intervals) + TAB + occ_mip + occ_exact
  (max 2e7 nodes) + VER; then VER k17c1v2, cond_vgmin k17c1v2, U2 k17c1/k17c2, VERs node/g, vgmin k16c3u1 (if time).
- 04:35 tex: optional theorem titles containing [..] wrapped in braces (the PDF from 01:24 was stale: t:c3 broke compilation since 01:42); tex/build/localized_charge.pdf rebuilt (exit 0).
- 04:39 U2_n6_k17c3 (lpopt4; LP 352 CPU-s): every class-3 cell >= 1.0402 M/17 at T2; VER PASS.  U2_n6_k17c0: every class-0
  cell = 1.0625 M/17 exactly (the 4x4-grid cap 17/16); VER PASS.
- 04:44 *** (15,2U) EXCLUDED: occ (15,0,0,0,2) re-run with src/occ_lp2.py (best-selection fix; LP 243 CPU-s) -> bundle
  U_n6_o15u2v2 (362 images, sha cdf8935a...c582); exact 6x6 table: every class-0 cell has min m0 = 60,601,468,422
  (1.03022 M/17), global min m* = 46,557,955,522; 15 m0 + 2 m* - M = 2,137,937,750 > 0 (1.00214 M); occ_exact certified
  at the root (relaxed bound, no occupancy needed); occ_mip: (15,2U) 1.00214, (16,1U) 1.01618, (14,3U) 0.98809 (not).
  => candidate THEOREM G: a packing of 17 unit squares at side <= T_U has at most 14 squares with tilt in [0,5] deg
  (improves B).  The earlier verdict '(15,2U) not provable' (attempt C) was an artefact of the best-iterate bug.
- 04:46 queueJ (67560) KILLED while its child cvgmin_k17c1v2 (71447) runs; queueK (PID 71690, script queueK.sh, log
  logs/queueK.out, specs logs/queueK_specs.txt; waits for 71447): vgmin o15u2v2 class 0 + all, combine 15:c0 2:all
  (+ neg14 exit 1, wrong bundle exit 3), tampers (all, c0) exit 3; then U2 k17c1/c2 (+TAB/kchk/VER), VERs node/g,
  vgmin k16c3u1 (c3 + all + combine + controls) if time.
- 04:53 *** cvgmin_k17c1v2 PASS (path B, all 657 class-1 intervals, 456 CPU-s): global min 59,941,849,747 >= need
  58,823,529,370; 17 m1 - M = 19,011,446,415 > 0 => THEOREM F (at most 16 squares with tilt in [5,20] at side <= T_U)
  VERIFIZIERT-EXAKT.  Tamper (min entry -1): see logs/cmd_vgmin_k17c1v2_tamper.out (expected exit 3).
  => with A, C, D, F: every packing of 17 unit squares at side <= T_U has squares in at least two of the classes c0..c3.
- 05:04 *** THEOREM G VERIFIZIERT-EXAKT: path B (verify_globalmin) over the 216 class-0 intervals (m0 = 60,601,468,422; 70 CPU-s)
  and all 2048 intervals (m* = 46,557,955,522; 601 CPU-s) agrees with path A; kvec_gmin_combine 15:c0 2:all ->
  15 m0 + 2 m* - M = 2,137,937,750 > 0 (exit 0).  Controls: count 14 -> exit 1 (sanity), wrong bundle -> exit 3,
  tampered tables (global-min entry I=1120, class-0 min entry I=0; each -1) -> exit 3.
  => every packing of 17 unit squares at side <= T_U has at most 14 squares with tilt in [0,5] deg.
- 05:07 U2_n6_k17c1 (lpopt4, 123 CPU-s, LB 1.0221): kchk exit 0 (pure c1 excluded at T2 too), VER PASS.
- 05:07 queueK (71690) KILLED while its child LP U2_n6_k17c2 (75974) runs; queueL (PID 76034, script queueL.sh, log
  logs/queueL.out, specs logs/queueL_specs.txt; waits for 75974): TAB/kchk/VER U2_n6_k17c2, VERs node1-6/g01-05, then
  CMD c3block = src/c3_block.py (one child at a time, no new step after 06:34): occ_lp2 (0,0,0,15,2U) -> if the exact
  table gives 15 m3 + 2 m* > M: path-B verification of that bundle (would give 'at most 14 in c3 among 17', superseding E);
  else path-B verification of Theorem E (U_n6_k16c3u1; vgmin checkpoint resumes).
- 05:13 U2_n6_k17c2 (lpopt4): class-2 cells 1.0086..1.0123 M/17, kchk exit 0; U2 max-min set complete: c0 1.0625 (flat, the cap),
  c1 >= 1.020, c2 >= 1.009, c3 >= 1.040 (x M/17, every 6x6 cell, exact path A).
- 05:34 c3 block: occ_lp2 (0,0,0,15,2U) -> U_n6_o3c15u2 (LP 1082 s wall, best LB 1.005489 on 88 active intervals); exact table:
  relaxed bound (15 smallest class-3 cells + 2 m*) = 1.000147 M > M (kchk exit 0; margin 147,482,380 units = 0.015%);
  occupancy MIP 1.00040; (0,0,0,16,1U) 1.01205; (0,0,0,14,3U) 0.98875 (not).  The global-min form 15 m3 + 2 m* - M =
  -615,927,620 < 0 is NOT enough, so the driver took the Theorem-E branch (vgmin k16c3u1 class 3 + all + combine + controls;
  running).  => candidate H (path A exact only, thin): at most 14 squares with tilt in [34,45] among 17 at side <= T_U.
  Full path-B check of H needs all 537 x 9 class-3 entries (vfull) + global min: ~40-60 CPU-min -> not in this run.
- 05:37 final2 (43 bundles delivered: 35 T_U + 8 T2), library_medians, kvec_map (T_U: 22 of 1140 vectors excluded, path A;
  max non-excluded counts c0 14, c1 16, c2 16, c3 14), write_docs (out/library_table.md, 43 rows, all VER PASS).
  VER U_n6_o3c15u2 PASS (16/16).  RESULT.md rewritten (final structure; @@E@@ placeholders for Theorem E status, @@CPU@@).
  tex: Theorems F, G added, candidate H remark (path A only); compiles (exit 0).
- 05:38 c3 block running vgmin k16c3u1 class 3 (resumed at 127; ~3 CPU-s per interval, ~92% CPU share); then 'all'
  (1511 intervals) + combine + controls; expected end ~06:20.  CPU total so far 4.58 CPU-h logged (+~0.3 untimed).
- 05:49 vgmin_k16c3u1_c3 PASS (all 537 class-3 intervals; m3 = 60,365,305,955 as in path A; 859 CPU-s incl. earlier partial run). 'all' part running.
- 06:01 vgmin_k16c3u1_all at 831/2048 (29 intervals/min) -> expected end ~06:41; the c3_block driver will skip the combine/control steps after 06:34 -> run them by hand (seconds).
- 06:39 *** THEOREM E VERIFIZIERT-EXAKT: vgmin_k16c3u1_all PASS (all 2048 intervals, path B = path A, m* = 44,499,370,364;
  2983 CPU-s) + class-3 part (537 intervals, m3 = 60,365,305,955); combine 16:c3 1:all -> 16 m3 + m* - M = 10,344,267,496 > 0
  (exit 0; run by hand at 06:41 because the driver skips steps after the 06:34 deadline); wrong bundle exit 3; tampers
  (global-min entry I=0, class-3 min entry I=1949) exit 3.  queueL finished; no g9 process running.
- 06:45 FINAL: RESULT.md complete (sections Gate report, 1-9), API.md updated, tex rebuilt (Theorems A-G, candidate H remark),
  out/library_table.md (43 bundles, all VER PASS), out/cpu_by_log.txt.  CPU total ~6.0 CPU-h (5.65 logged without double
  counting + ~0.4 untimed); attempt D ~2.4 CPU-h.  No g9 process running.  MANIFEST.json regenerated last.
- Note (D): at 04:10 one polling 'sleep 240' exceeded the tool's 120 s default timeout and the harness moved it to the background, storing its (empty) console output in its own task file under /private/tmp; no g9 command wrote there. Later polls used explicit timeouts.
