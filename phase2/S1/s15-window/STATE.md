# STATE p2-s15-window (S1.5: non-tight pocket window theta in (0.45,0.65) rad)

Start: Sat Sep 26 16:33:07 CEST 2026. Wall-clock budget 480 min -> hard end 00:33; stop launching new computations at 22:33 (75%).
CPU cap: 15 CPU-h. CPU used so far: ~0.45 CPU-h (float grid 0.30, trees+checks+NC ~0.1, v2abs check running).

## Done (17:15)
- SIGN CORRECTION: task text says "relaxation feasible, FLOAT margin <= -0.054". In b3/reviewer convention margin>=0 <=> feasible,
  so margin <= -0.054 means INFEASIBLE with gap >= 0.054. Confirmed with own FLOAT model (float/model_float.py, validated at E1: margin 0,
  active O1,O15,O10,H8; band slacks 0.727/1.067 as in tex).
- STEP 1 (FLOAT, runs/float_window_grid.json, 21 thetas 0.45..0.65, 800k samples + NM/Powell each): max margin -0.15355 (0.45) ...
  -0.05402 (0.65), monotone; active set always the E1 wedge {O1,O15,O10,H8}; flat in the slacks. => the EXISTING relaxation has
  infeasibility gap >= 0.054 on the whole window (lead's convention: margin +0.054 >= +0.005) -> Step 2.
- Diagnosis of old failures: naive interval X_r on a 0.01 theta-box: +-0.317 (true slope 0.4-1.1): 60x overestimation.
- STEP 2: exact/gen_window.py (arb): 4D pose tree, mean-value theta enclosures, relative SAT, slack-cell certificate K
  (per-variable piece covers a:{H3,BL,O15}, b:{H8}, d:{H0,BH,O10} + W on remaining ordered cells).
  treeWIN [0.45,0.65]: CLOSED, 3241 nodes, 1621 leaves (K1 1249, K1w 42, K4 37, K16 2, O1 276, C 15), 1.7 s.
  sha256 5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc (runs/treeWIN.json, logs/treeWIN.log)
- exact/check_window.py (independent: numpy outward rounding + mpmath.iv trig from pinned copy of check_tree_v2.py, AD mean-value
  theta enclosures, own relative SAT/W, own replay/slack-cell logic, v2 validity cover): WINDOW TREE VERIFIED, exit 0
  (1102 leaves direct, 519 after checker-side subdivision, 0 failed). logs/check_treeWIN.log
- Tests: generator vs FLOAT (3000 tiny boxes) 0 rigor errors/0 misses; checker vs FLOAT (4000, also perturbed -0.08) 0/0;
  FLOAT leaf sampling treeWIN 64840 points 0 bad (worst claimed gap -0.0081).
- Negative controls: tamper T1..T10 all rejected (exit 1), positive control P1 accepted (runs/nc_tamper/, logs/tamper_tests.log);
  perturbation PZ=-0.08 (runs/nc_perturb/, logs/nc_perturb_-0.08.log): FLOAT-feasible pose at theta 0.64 (+0.016); checker --perturb
  rejects treeWIN (421 leaves), leaf containing the feasible pose rejected even after subdivision; no claim certified at the feasible
  configuration; generator PERTURB=-0.08 cannot close around it (exit 2, FAIL box centre FLOAT-feasible +0.0148).

## Running
- v2abs third verification (v2's absolute-coordinate sat_overlap/w_parts, maxdepth 24): logs/check_treeWIN_v2abs.log

## Next
- re-run b3 validity lemma copy (b3copy/, hashes match B3 MANIFEST), tex window_lemma.tex (+pdf via tectonic), MANIFEST.json, RESULT.md.

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 433 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- No background process of yours is running. This agent will be relaunched later than the others (priority order); count your budget from your actual new start.

## RESTART 2 (started Sat Sep 26 18:25:54 CEST 2026; end by ~01:38, stop launching at ~23:38)
- v2abs third verification (maxdepth 24) had 1 FAILED leaf (#363, K4, theta [0.64375,0.65]) due to depth limit only:
  exact/retry_leaf_v2abs.py re-verifies it alone at checker depth 31 (logs/retry_leaf_v2abs.log, VERIFIED, 5 s CPU).
  Full re-run with --maxdepth 32 launched: logs/check_treeWIN_v2abs_md32.log.
- b3copy/validity_lemma.py (hashes == B3 MANIFEST) on [0.45,0.65], NONTIGHT=1 EXT=1 (and +YQGEN=1): both libraries ok, exit 0
  (logs/validity_lemma_window*.log).
- v2abs depth-32 full re-run: WINDOW TREE VERIFIED exit 0 (59 direct + 1562 subdiv, 0 failed), 129 s CPU.
- v2abs perturb -0.08 NC: rejected (772 leaves), 72 s CPU. v2abs tampers T1,T2,T3,T7,T9 rejected, P1 accepted (916 s CPU).
- tex/window_lemma.tex updated + compiled (tectonic -C) to window_lemma.pdf, 0 overfull.
- CPU used total ~0.82 CPU-h. RESULT.md written, MANIFEST.json generated. DONE.
