# STATE p2-s33-checker (S3.3 foreign checker for LOCAL-E1 radius/bootstrap certificates)

Start: 2026-09-26 16:33:10 CEST. Wall-clock budget 360 min -> hard end 22:33; stop new computations at ~21:03 (75%).
CPU cap: 4 CPU-h. CPU used so far: ~0.01 h (cargo fetch only).

## Done
- 16:33-16:45 read PLAN v2.1, G1_BERICHT, HANDOFF, LOCAL_E1_ASSEMBLED, local_e1_v2.tex (sec. 9-11, app. A),
  a2-radius/a3/a5 results, a2 bootstrap.py/bootstrap2.py/a2common.py, A3 bootreplay.mjs, cert JSON format,
  CHART_Bprime.md, e1_exact.json, genuine_configs.json.
- 16:46 Rust project rust/ (crate s33check), crates fetched into cargo_home/ (num-bigint 0.4.8, num-integer,
  num-traits, serde_json, sha2). Toolchain: rustc 1.98.1.

## Design (foreign checker)
- Language Rust; arithmetic: num-bigint (pure Rust) + OWN fixed-point dyadic interval arithmetic (outward rounding,
  2^-320) + OWN exact K = Q[t]/(P_t) arithmetic (integer numerators, common denominator). No GMP/FLINT/arb/mpmath,
  no JS BigInt, no code of a2/A3.
- Inputs used: e1_exact.json (K data, t0 interval), a2 certificate files (ONLY Lam multipliers + class/row lists),
  a1b rows_exact_Bprime.json (only for exact cross-comparison of my gradients/Hessians), a2 genuine_configs.json
  (only rational configurations, feasibility re-certified by me). Hessian bounds, gradients, E_k, s_L, classes,
  alignment, replay: all own.
- Hessian box enclosures: mean-value form with interval first-order AD (overestimation O(r^2)), intersected with
  natural extension.

## Next
- write rust/src/{dy,kf,e1,chart,classes,cert,main}.rs

## Progress 17:07
- Code written: rust/src/{dy,kf,e1,chart,classes,cert,main}.rs; builds offline.
- selftest: 49 checks 0 failures: own exact gradients 63/63 and Hessians (263 nonzero entries) EQUAL a1b's export
  in K; all 63 rows vanish exactly at E1; 128 raw / 32 classes (4 each) / 128 distinct at 2nd order; sampled
  Hessian values inside box enclosures (3576/3576); FLOAT FD check 1.9e-8.
- Own Hessian box bounds (8x8 angle sub-boxes, mean-value + monotone corners): max K 7.805696 (1/100),
  7.793915 (1/125), 7.776136 (1/200), 7.788003 (7/1000), 7.846485 (17/1000); a2 bounds >= mine 297/297 at all
  five radii, none refuted; own upper vs own rigorous lower bound of sup: gap <= 5e-5 relative.
- hessval: tampered a2 entries (x9/10, x999/1000) are REFUTED (exit 1).
- configs: 68 checks 0 failures (G1/G2 feasible, G3 relaxed feasible with removed row violated, G4 infeasible 128/128).
- First replays: row 1 (fixed 1/100) 32/32 exit 0; row 9 (2s c/2 1/125) 32/32 worst 0.674852 (class 13) exit 0.
- CPU so far ~0.1 h.
## Next
- nohup ./run_all.sh (full pipeline, ~40 replays sequential) -> logs/exit_codes.txt

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 313 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- No background process of yours is running. This agent will be relaunched later than the others (priority order); count your budget from your actual new start.

## RESTART 2026-09-26 18:25 CEST (attempt 2)
- Budget: stop new computations ~22:05, deliver by ~23:30 (313 min from 18:25 per lead note).
- Found: run_all.sh had completed (logs/exit_codes.txt): ALL_AS_EXPECTED=yes, 10/10 certificates 32/32, 14 replay NEG + 2 hessval NEG rejected. CPU of run_all ~0.55 h (sum of step times ~33 min).
- 18:30 compare/make_table.py run -> compare/summary.md, per_class.md/csv: own vs A3 per class |diff| <= 1.1e-11, own <= a2 producer 32/32 each row.
- 18:35 added env overrides S33_E1_PATH / S33_ROWS_EXACT (main.rs) + neg_inputs/ (tampered a1b gradient coefficient, tampered E1 x7 numerator); run_extra.sh launched (logs/exit_codes_extra.txt). NOTE: the NEG runs overwrite out/selftest.json and out/replay_bootstrap_eps0_1_d1_100.json -> re-run selftest and R01 afterwards.
- 18:31-18:52 full run_all.sh re-run with final binary b741ccbb (added [pre] checks: rows vanish at E1, E1 SHA pinned; hess at 3/250; input-tamper NEGs): ALL_AS_EXPECTED=yes, 1227 s. Attempt-1 NEG_R01_e1_tamper was ACCEPTED by old binary (missing precondition) -> fixed, now rejected.
- 18:54 run_extra.sh: NEG missing class 13, NEG delta 1/50: both rejected. 21/21 NEG total.
- 18:57 tex/independence_s33.tex written, compiles (tectonic). RESULT.md written, MANIFEST.json regenerated.
- CPU total ~1.1 h (attempt 1 ~0.64 h, attempt 2 ~0.45 h). DONE; delivering.
- Note: once used pkill pattern "run_all.sh" to stop duplicate own pipelines; ps just before listed only this agent's 3 instances.
