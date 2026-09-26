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
