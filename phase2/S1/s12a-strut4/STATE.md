# STATE p2-s12a-strut4

Start: Sat Sep 26 16:33:07 CEST 2026. Wall-clock budget 180 min -> hard deadline 19:33; stop launching new computations at 18:48 (75%).
CPU cap: 3 CPU-h.

## Done
- (nothing yet) reading context

## CPU used
- 0

## Next step
- Read PLAN.md, G1_BERICHT, S1 scout RESULT (5e),(6), a4b slot_exact, local_e1_v2.tex

## Log
- 16:33 start; read PLAN, G1, s1-scout RESULT, local_e1(.tex, v2), slot_exact.tex, a4b STATE.
- 16:45-16:55 FLOAT exploration (code/fl_model.py, fl_explore.py, fl_extent.py, fl_umin.py; logs/fl_*.log), ~3 CPU-min:
  * relaxed per-configuration model (all 13 core squares independent in delta-boxes, chain 4-13-9-2 free):
    min STRUT-A slack 0.1075/0.062/0.0215/-0.061 at delta 0.01/0.02/0.03/0.05 [FLOAT]; worst case has h=1.58 (loose slot).
  * with h <= 3/2: min slack 0.077 (0.03), 0.023 (0.05) [FLOAT]. Direct form (min h s.t. slack<=0): none found at 0.03; 1.519 at 0.05 [FLOAT].
  * chain-model extent at 0.03: u4 in [-0.1361,-0.0054] (family [-0.1281,-0.0568]), phi4 in [-7.7,9.0] deg [FLOAT].
  * without chain, hypothesis u4 >= umin: umin=-0.14 slack 0.0155; umin=-0.16: direct form min h (slack<=0) = 1.5457;
    umin=-0.18: rotated Q (27.8 deg) with h=1.495 -> direct form fails [FLOAT].
- DESIGN (16:55): direct-form B&B in 9 dims (poses of 8,16 in delta-boxes, pose of Q); obstacles 5,0,12,3,11 as fixed delta-boxes;
  hypothesis (H4) centre box + uB.(aQ-a8E1) >= umin. Leaf types T0 (hyp. violated), T1 (h>=3/2), T2 (certain overlap), T3 (STRUT
  hypotheses: SAT validity (Q,8),(Q,16) + case-A slack>=0 / case-B prereqs). Conclusion: strut row h4 >= 3/2.
- 16:58-17:10 Layer 1 search.py (float, numpy): D01 1087 leaves; D02 (delta .02, umin -.16, full angle) 167908 leaves, 2.3 s CPU;
  D03 full angle ABORT (axis-parallel Q in the hole above 12 left of 16 when 13 absent); D03 with |thQ - thB| <= ~20.3 deg
  (thQ in [0.52,1.23]): 1996321 leaves (baseline weights), 578403 leaves with weights Q-heavier (9 s CPU).
  umin -0.18/-0.20 at .03 (angle-restricted) and at .02 (full angle): ABORT at 4M (FLOAT witness at .03/-.18: rotated Q 27.8 deg, h=1.4951).
- check1.py (arb, support form + 1st-order enclosures, top-down tiling) and check2.py (own Fraction E1 loader, vertex form,
  natural interval extension + bisection, BFS tiling last-dim + exact volume): both exit 0 on D01.
- witness.py: strictly feasible (margins 1e-5) strut-violating configuration at delta .03, umin -.18 (data/witness_d03u18.json).
- 17:13 check1 D02: exit 0 (167908/167908 leaves, tiling 335815 nodes, 29.5 s). check2 D02: see logs/check2_D02.json.
- negctl.py exit 0: witness (delta .03, umin -.18, phi 27.8 deg, h=1.49513<3/2) exactly valid and rejected for all codes by both
  checkers at radii 0..1e-4; E1 + family slides: no T0/T2 acceptance, code 3 accepted by both at E1.
- FLOAT: angle-restricted direct form: umin -.18 -> min h(slack<=0) 1.5229 (12 and 20.3 deg); umin -.20: 1.5067 (12 deg), 1.4954 (20.3 deg, FAIL).
- running: run_prod2.sh (check1/check2 D03), then run_tamper.sh (TA..TF), then run_scaling.sh.

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 133 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- No background process of yours is running.

## RESTART 2 (17:55 CEST)
- New start 17:55; remaining wall 133 min -> deliver by 20:05; stop launching computations at 19:20.
- Found complete: search/check1/check2 D02+D03 all exit 0 (logs/exit_codes.txt); tamper TA-TF + D02-as-D03 all exit 1 for both
  checkers (logs/exit_codes_neg.txt); negctl.json exit 0; scaling (window, umin -.16): 0.02 34151, 0.025 164859, 0.03 578403,
  0.035 2018342 leaves (29 s), 0.04/0.05 ABORT at 4.6M/2.5M leaves.
- DECISION: (H3) slide bound for square 4 (and (H4) window at .03) is NOT derivable within this task (needs per-configuration
  chain 2-9-13-4; union-method localisation gives only u4 >= -0.1847 at rho=.01). Unconditional radius => 0; conditional
  results reported. Next: tables, MANIFEST, tex compile, RESULT.md; optional FLOAT study of the 13->4 interface.
- 18:19 launched Layer 1 D03u18 (0.03, umin -0.18, window) Q-heavier weights, cap 8M
- 18:17 D03u18 Layer 1 OK: 3218308 leaves, 47 s CPU; launched run_prod3.sh (check1, check2, neg as D03u20)
- 18:40 D03u18 DONE: check1 exit 0 (3218308/3218308, tiling 6436615 nodes, 480.5 CPU-s), check2 exit 0 (3218308, exact volume,
  0 bisections, 529.3 CPU-s); neg: D03u18-as-D03u20 exit 1 for both. VERIFIZIERT-EXAKT (conditional on (H3) u>=-0.18, (H4)).
- FLOAT: 0.04 Layer1 ABORT at 1e7 nodes (5.99M leaves, queue 4.09M growing); min h under (H3),(H4): 1.5457/1.5182/1.4918
  at 0.03/0.04/0.05 (fails at 0.05); fl_slide4: min u4 = c13 - 0.0102, theta4 window [-7.7,12.7] deg with 13 present.
- 18:41 launched Layer 1 D02u18 (0.02, -0.18, full angle), Q-heavier weights, cap 8M. CPU so far ~0.8 CPU-h.
- 19:24 D02u18 DONE: Layer1 4956076 leaves (73 s); check1 exit 0 (800.6 CPU-s), check2 exit 0 (980.7 CPU-s, exact volume,
  0 bisections). VERIFIZIERT-EXAKT (conditional on (H3) u>=-0.18; all angles). Neg control D02u18-as-D02u20 running.
- tex updated (4 domains, SLIDE-4 target, 13-interface, scaling), tectonic exit 0, 0 overfull. RESULT.md drafted.
- CPU so far ~1.3 CPU-h. No new computations after 19:20 (only the already-launched neg control).
- 19:47 neg D02u18-as-D02u20: exit 1 both. All 9 domain/tamper controls rejected by both. Finalizing (tables, tex, MANIFEST, RESULT.md).

## FINAL (19:48)
- Certificates VERIFIZIERT-EXAKT (both checkers exit 0): D02 167908, D02u18 4956076, D03 578403, D03u18 3218308 leaves.
- strut4_certified_radius = 0 (unconditional): slot hypothesis SLIDE-4 ((H3) slide bound, (H4) window) OFFEN.
  Conditional on SLIDE-4: 0.03 (D03u18) and 0.02 (D02u18).
- CPU total about 1.5 CPU-h (cap 3). RESULT.md, MANIFEST.json (147 files), tex/strut4_lemma.{tex,pdf} written.
