# STATE p2-s12b-types (S1.2 type forcing to delta = 0.03, except STRUT-4)
Start: Sat Sep 26 16:33:06 CEST 2026. Wall clock 480 min -> deadline 00:33 Sep 27; stop new computations at 22:33.
CPU cap 10 CPU-h.

## Design decisions (so far)
- Container bound for all type statements: L <= U + 1/1000 (covers side <= U and growth claims up to 1e-3).
- SLOT at rho = 3/100: NO split of square 12 needed. The a4b 4-region (cx > 5/2) is replaced by the oblique split
  16 cx + 19 cy > 71 and cy > 27/20 (roughly perpendicular to u_B), and the bounding-box diagonal by the EXACT hull
  diameter of the 4-region centre set. FLOAT: hull diam 0.9014 at level 4; pocket clusters pass (3 comps, no inner edge).
  (With a4b's split, 27 sub-boxes of 12 gave 4-region diam 0.997-1.05: fails; see logs/explore_slot_r0.03_L4_n3.log.)
- Core SAT validity: support form G_{o,m} with first-order box enclosure; all 94 non-alternative non-tight lines are
  excluded at r = 3/100 at the ROOT box (worst ub -0.1108, line 5:3|16).

## Done
- 16:33-16:45 read sources; copied inputs to inputs/ (a4b code, a4 SAT code, scout code, e1_exact.json sha ok).
- 16:45 FLOAT explorations: explore_slot (a4b split fails at 0.03 even with 12 split 3^3), explore_split (oblique split
  passes), explore_s5 (arc consistency + stage 5 float: SAT (2,6),(13,3),(13,12),(4,8) ok; (4,16) 3478 bins undecided;
  STRUT-13 min slack 0.0005 (!); SHELF 0.0623; STRUT-4 fails in union).
- 16:51 Layer 1 slot_search.py 3/100 4 1/1000 r0.03_L4 -> data/cert_bb_r0.03_L4.npz, data/cert_slot_r0.03_L4.npz
  (125 s, 4.7 GB peak). 234440 stage-1 exclusions; bins 2/9/13/4 = 4918/7610/21992/17033 final.
- 16:53 satA.py 3/100: PASS (94/94 non-tight excluded, 23 tight not excluded, 3 alternatives not excluded), 0.1 s.
- 16:53 checker A (check_slotA.py) launched on r0.03_L4 -> logs/checkA_r0.03_L4.log

- 16:55 satB.py verify: PASS (94/94, mpmath.iv vertex form, own inventory 15/23/94/3). Negative controls: satA FAIL
  at 3/40 and 2/25, satB search FAIL at 2/25 (5:3|16); witness.py certifies genuine separation of 5:3|16 at 2/25 and
  of the 3 alternative lines at 3/100 (pair only). satA PASS also at 1/20 and 7/100.
- 17:00 d4_arb.py re-run in my dir: PASS (N(g,1/10) <= 7). tex draft tex/type_forcing_003.tex (numbers pending).
- 17:04 checker A stage 4 step 0: 26.3M witness pairs verified (654 s wall, ~13 us/pair CPU).
- data/branch_completion.json (machine-readable (b), E1 row values in mpmath.iv).

- 17:13 *** checker A (check_slotA.py) PASS on r0.03_L4 (1168 s wall, 576+23 s CPU, PEAK MEMORY 13.3 GB):
  stage1 234440 exclusions verified; 4-region exact hull diam 0.90142 (15 hull vertices); pocket 3 comps no inner edge;
  stage4 9 steps, 42.36M witness pairs verified (26.29M+2.87M+2.50M+3.59M+0.25M+0.19M+6.89M+0.72M+2.05M);
  final bins 2/9/13/4 = 4918/7610/21992/17033; stage5: SAT (2,6),(13,3),(13,12),(4,8) 0 undecided; (4,16) 3478
  undecided (not claimed); STRUT-A 13 min slack 0.000462 (THIN), caseB prereqs ok (f13 in [-0.3494,-0.0416],
  h13 >= 1.3452); SHELF margin 0.06225; STRUT-A 4 fails on 2813 bins (not claimed); u_B.(a4-a8E1) in [-0.1916,0.0484].
  AFTER the run: stage-4 loop of checker A made chunked (memory only, same checks); re-run planned for the record.
- 17:14 checker B (check_slotB.py) launched -> logs/checkB_r0.03_L4.log

## CPU used (approx, CPU-seconds)
- explorations ~250 s; slot_search 125 s; satA/satB/witness ~10 s; checker A 600 s. Total ~0.28 CPU-h.

## Next
- satB.py (mpmath.iv, vertex form, verifies satA certificate + own classification); negative controls r=0.08, tamper.
- checker B for SLOT (adapt check2_vertex.py: oblique split, own hull diameter, rho/dL params).
- STRUT-13 margin is thin (0.0005 float): consider stage-5 refinement.

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 433 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- ORPHANED JOB STILL RUNNING (your one heavy process): check_slotB.py r0.03_L4 3/100 1/1000 (PID 8990, started about 17:14; the T3 checker B). Wait for it or stop it deliberately and record why. Your interim RESULT.md (17:20) exists; update it.

## RESTART 2 (started 17:55 CEST; deadline 01:08, stop new computations 22:33)
- 17:55 orphan checker B (PID 8990) had FINISHED: *** checker B check_slotB.py r0.03_L4 RESULT PASS (2356 s wall,
  1508 s user CPU, peak 5.6 GB). Stage 1 234440 exclusions re-verified (12739 bisections); hull diam 0.90142 (15 v);
  comps 282/1317/475; stage 4 9 steps all pairs re-verified (45.36M), final bins identical; stage 5 (vertex form):
  SAT 2-6/13-3/13-12/4-8 0 undecided; (4,16) 503 undecided (not claimed); STRUT-13 0 failing, min slack 0.00881;
  SHELF min margin 0.06225; STRUT-4 2512 failing (not claimed). Exit code not captured by the orphan wrapper; the log
  ends with 'RESULT PASS' which the script prints only together with sys.exit(0).  => T3 VERIFIZIERT-EXAKT.
- 17:56 launched code/run_negctl_slot.sh (tamper bb / tamper slot / tamper const / drop5, both checkers) -> logs/exit_codes_negctl.txt
- CPU so far ~0.28 + 0.42 (checker B) + refine (~0.05) = ~0.75 CPU-h.
- 18:03 negctl SLOT done (logs/exit_codes_negctl.txt): all 10 must-fail runs exit 1 for the right reason
  (tamperbb A/A-flag/B: stage-1 witness of the E1-pose cell of 13 rejected; tamperslot A/B: stage-4 pair (4 bin
  containing E1 pose vs copied 13 node) rejected; tamperconst (Lipschitz/rotation terms dropped) A/B: level-0 exclusion
  rejected; drop5 (core square 5 removed): search, A, B fail capacity (hull diam 2.038)). Generators exit 0.
- 18:05 data/sat_margin_table.json (per-pair worst root-box upper bound of G over non-tight lines at r=0.03 and 0.07).
- 18:05 launched code/run_034.sh: slot_search 17/500 -> checkers A, B at 0.034; then FLOAT search at 1/25.
- 18:08 slot_search 17/500 PASS (hull diam 0.91232, 17 v; comps 3). float_s5: STRUT-13 73 bins fail (min -0.0357), SHELF 0.0399.
- 18:24 checker A at 17/500: stages 1-4 PASS (240218 exclusions; 9 steps, 56.75M witness pairs), stage 5: SAT slot
  pairs 0 undecided, SHELF 0.03987, STRUT-13 FAILS on 73 level-4 bins (exit 1, expected; closed by stage 5b);
  968 s wall / 658 s CPU / 9.0 GB.
- 18:30-18:40 stage 5b at 0.034: impl A (no core-box split) FAILS (10279 leaves, -0.0158); impl B PASS (min >= 0.02001);
  NEW impl A2 = code/refine_strut13_A2.py (A primitives + adaptive split of the core rho-box, depth 3) PASS (min >= 0.02003).
  Controls: TAMPER13_BIN=217,89,103 (bin of 13 in 9's free region, rotated 0.5 rad vs 3) -> A, B, A2 all exit 1;
  GENUINE13 hook (713 genuine/family poses of 13): 0 discarded in A, B, A2 at 0.03 and 0.034.
  negctl_genuine at 0.034 exit 0 (713 records, 0 bad; tamper detected 347). Records re-run with final code:
  logs/exit_codes_refine_final.txt.
- checker B at 17/500 running (started 18:24).
- 18:57 checker B at 17/500: stages 1-4 PASS; stage 5 SAT slot 0 undecided, SHELF 0.03987, STRUT-13 36 level-4 bins
  fail (closed by 5b impl B, exit 0); (4,16) 1135 undecided, STRUT-4 4544 failing (not claimed). 1973 s / 1814 s CPU.
  => T3 at 0.034 VERIFIZIERT-EXAKT (stages 1-4 both checkers + stage 5 both + 5b A2 and B).
- satB verify of satA certs at 1/20 and 7/100: exit 0 (logs/exit_codes_sat_extra.txt) -> T1 exact to 7/100.
- tex: enclosure table (tab:encl), margins table (tab:margins), controls, 0.034 subsection. RESULT.md rewritten.
- running: FLOAT slot_search at 1/25 (scan).
- 19:03 FLOAT scan 1/25 passed Layer 1 (hull 0.93453) -> launched code/run_040.sh (keep cert): search exit 0 19:07;
  float_s5: SHELF 0.0144, SAT 13-12 worst -0.0061, STRUT-13 1158 bins fail; refine B prelim PASS (min 0.00892).
- 19:39 checker A at 1/25: stages 1-4 PASS (1816 s), stage 5 SAT slot 0 undecided, SHELF 0.01439, STRUT-13 1158 bins
  fail (expected). refine A2 (CDEPTH 3) at 1/25 FAILS (2584 leaves, -0.0102, 244 s). Plan: after checker B, A2 with CDEPTH=4.
- checker B at 1/25 running (started 19:39).
- 20:50 (my poll shell was killed exit 137; background jobs unaffected). checker B 1/25 at stage 4 step 5.
