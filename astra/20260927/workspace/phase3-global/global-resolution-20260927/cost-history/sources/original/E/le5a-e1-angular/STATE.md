# STATE le5a-e1-angular (E1 angular gap: localisation lemma / angle-only SEMI-E1; pocket band [45,48])

Start 2026-09-27 15:44:40 CEST. Wall-clock 480 min -> deadline 23:44. 75% mark (no new computations): 21:44.
CPU cap 8 CPU-h. Heavy runs: nice -n 10, 1 thread, one at a time.

## Done
- 15:45-16:15 read S1.6 RESULT/tex (type, word LP, node cert Thm, handover Lemma), SEMI-E1 RESULT/tex (statements),
  GLOBALPROGRAMM, synthesis 2.1/4.  Copied S1.6 code word.py, flp.py, e1data.py, rig.py to code/ (read-only origin).
- code/fscan.py FLOAT scan (word LP, merged pairs, branches b313/b48, L <= U+1/1600).

## Key numbers (FLOAT)
- At E1 angles, L <= U+1/1600: max core position deviation 0.0029 (y12+).
- Random angle deviations uniform in [-eps,eps]^16: L-U median ~0.6 eps (eps=0.003: all 30 samples > U+1/1600).
- Soft direction phi7+: L-U = 6.20e-4 at +0.03 rad (x1 moves +0.0274), 7.54e-4 at +0.035; theta-: 3.07e-4 at -0.003.

- 16:00-16:30 FLOAT: joint NLP (code/nlp.py, nloc.py, nstiff.py): exact branched model (all 8 pairs branched) at
  eps = 0.03 rad (abs, all 16 angles), L <= U+1/1600: max core deviation 0.0275 (x1+, along phi7+) [4 branches];
  merged model (S1.6 'full'): 0.044 (x6+) -> merged rows too weak at 0.03 rad; merged model has a first-order descent
  (L-U = -0.087 eps with r38=-1.75eps, r05=+2eps) -> relaxation artefact of the merged rows.
  Extent of F_m (m = 1/1600): theta- 1.40 deg, phi7+ 1.72 (box), r313/r48 up to 2.9, d2+/d6+ 1.72 (box), d1 1.6, r38 1.5;
  m = 1e-4: r313/r48 ~2 deg, d2+/d6+ box, others <= 0.4 deg; m = 0: only E1 (local NLP).
- 16:30 method: fixed-dual ("stress") localisation certificates, uniform over a tree-coordinate box, with a bootstrap
  on position bounds (code/loc.py primary arb; design by a robust LP).  Single box theta,phi7 +-a, 14 stiff +-w:
  a=w=0.2: 0.0196; 0.25: 0.0251; 0.3: 0.0311 (fail); a=1/16: w=0.3 0.0206, w=0.4 0.0293, w=0.5 0.0398 (fail).
- 16:35 production tiles w=1/4 deg, a=1/8 deg, grid theta0+{-1..1 step 1/4}, phi7^0+{-3/2..3/2 step 1/4}
  (code/prod.py -> cert/tiles_w025.jsonl, logs/prod_w025.log; ~36 s/tile).
- checker/check_loc.py (independent: own dyadic intervals on ints, own pi/trig/atan, own E1 loader, own rows,
  recomputes the bootstrap itself): test 4 tiles -> ALL CLAIMED VERIFIED exit 0 (3 OK, 1 unclaimed FAIL).

## CPU used
- ~0.25 h (as of 16:45)

## Next step
- second pass for failed tiles (a=1/16, w=1/4 then 1/8); negative controls; tex; pocket band scouting.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.

## 16:52 update
- tex/le5a_localisation.tex drafted (Def type T_loc(B,w), Thm main, Cor, Lemma cert (fixed-dual), Lemma boot,
  abs section); numbers.tex/sec_results.tex to be generated (code/make_numbers.py).
- checker: tree + abs modes, 'main' mode (EMPTY required) for pocket-band main certificates.
- negative controls (code/negctl.py on data/test_check.jsonl): 12/12 as expected (logs/negctl_exit_codes.txt).
- code/loc_abs.py + prod_abs.py (absolute-angle boxes): smoke test eps=0.2 deg: x1+ 0.0229, y12+ 0.0171 (design W).
- code/pocket.py (main certificates L > U_HI+5e-6 via the same pipeline) prepared.
- Observed: theta- direction: tiles at theta0-1/4 give core 0.0247 for all phi7 (chain shift); theta0-1 fails
  (0.044): packings of the word with L <= U_loc exist there (FLOAT extent 1.4 deg) with positions > 0.03 -> no
  localisation possible; only main certificates (L > U) help there.
- Production running (PID in logs/prod.pid), ETA ~17:55.
