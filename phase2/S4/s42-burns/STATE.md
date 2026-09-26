# STATE p2-s42-burns (S4.2 open-type Burns word theorem)
Start: 2026-09-26 16:33:08 CEST. Wall-clock budget 600 min -> hard deadline 2026-09-27 02:33. 75% mark (stop launching new computations): 2026-09-27 00:03.
CPU cap 15 CPU-h.

## Done
- (nothing yet) created dir

## CPU used
- 0

## Next step
- read PLAN.md, G1_BERICHT, HANDOFF, s4-burns-scout RESULT.md + tex + code

## 16:56 update
- Read: scout RESULT/STATE/tex (burns_open.tex), word.py, bb_tree.py, split_check.py, node_validate.py, B3 thm burns, B4 octagon/link forcing, PLAN v2.1, G1 report.
- code/geom.py: relaxed sub-word LPs (pocket L1,L6-L11: 8 squares, 17 vars, 98 rows; chain L1-L5: 6 squares, 13 vars, 70 rows),
  ALL rows smooth on the whole domain: om of frame squares and rho of bb/ff separations expanded as max of two smooth rows
  (exact reformulation); cells: bf exact rho, bb majorant (1+cos r+KAPPA_BB)/2, ff majorant with KAPPA_FF (>= sin 0.2 deg).
  FLOAT check vs scout word.py sub-LPs at 16 random points: relaxation loses <= 1.6e-6 (dropping ff cells would lose 2e-3!).
- code/flp.py (HiGHS float LP + vertex basis), code/rig.py (arb node test: point solve for x0, g0, lam0; dual enclosure by
  per-parameter slope form lambda(p) = lam0 - sum_k [B(P)^-T d_kB(P)^T lam0] dp_k (naive interval solve overestimated duals
  20x); g lower bound by slope form g0 - sum_k |Gam_k| H_k; slack penalty), code/bb.py (B&B, basis reuse, certificate JSONL).
- Tests: pocket slab [50.25,50.5] 4 roots: 29-121 nodes/root, ~3 s CPU/root; chain slab [50.5,50.75]: 1-9 nodes/root.
- 16:55 LAUNCHED production run_main.sh (pocket [45,50.5] 22 slabs x 128 orthants, then chain [50.5,58] 30 slabs x 32),
  w_rel=w_fr=0.1 deg, target U_HI+2e-5; logs runs/bb_pocket.log, runs/bb_chain.log; cert/pocket.jsonl, cert/chain.jsonl.

## CPU used (so far)
- tests ~40 s; production run started 16:55 (to be tallied from /usr/bin/time in runs/run_main.log)

## Next
- C++ second checker (checker/), own interval arithmetic (nextafter outward rounding), Taylor sin/cos, Krawczyk solver,
  rows rebuilt from the tex definitions, domain hard-coded; negative controls.

## 17:12 update
- checker/check.cpp compiled (clang++ -O2 -ffp-contract=off); partial checks of the first 1629 pocket nodes (24338 node
  certificates): all verified, min margin 1.8e-3 (far slabs); slab-21 test roots: verified, margin 2.9e-4.
- Far-range test (FLOAT timing, rigorous accept): full-window roots close in 1-55 nodes (pocket [44,45]: 55; [10,14]: 3;
  chain [58,59]..[80,84]: 1) -> extension domains pocketfar b in [10,45], chainfar b in [58,80] (1-deg slabs) added to bb.py
  (main_far) and to the checker (Dom structs); run after the main run.
- h-min re-verified (ref/hmin_exact.py, exit 0, runs/hmin_exact_rerun.log).
- tex/burns_s42.tex drafted (theorem, lemmas, proofs); code/stats.py (tables), code/nc_all.py (controls) written.
- production pocket run at slab 18 of 22 (17:12), 0 failures so far.

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 553 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- No background process of yours is running.

## 17:55 RESTART (attempt 2) -- new start 17:55:17; deadline per lead note 17:55+553 min = 03:08; stop new computations ~00:30 (conservative 00:03).
- Main run had finished before the interruption: pocket 2816 roots / 36486 nodes / 19651 leaves / 301527 node certs, fail 0,
  CPU 1286.6 s; chain 960 roots / 1230 nodes / 1095 leaves / 8892 certs, fail 0, CPU 34.2 s (runs/bb_*.log).
- 17:56 far runs (run_far.sh): pocketfar [10,45] 35 roots 151 nodes 1837 certs fail 0 cpu 8.8 s; chainfar [58,80] 22 roots
  22 nodes 176 certs fail 0 cpu 1.0 s. No infeasible branch LP occurred anywhere (no Farkas certificates needed).
- 17:58 launched full second-checker run (run_check.sh -> runs/check_full.log/.err).
- 18:02 second checker FULL run: ALL VERIFIED b in [10,80], exit 0, 37889 nodes, 20861 leaves, 167902 node certs
  (= all certs stored: pocket 158525, chain 8154, pocketfar 1047, chainfar 176), min margins over T2=U+1e-5:
  pocket 1.64e-4, chain 2.19e-4, pocketfar 3.8e-3, chainfar 9.1e-2; CPU 128 s (runs/check_full.log).
- nc_all.py: 33 controls, 32 behave; NC5b (slab 0/21 orth 5 trees swapped) ACCEPTED -> not a soundness issue: the
  checker walks its own hard-coded boxes, both swapped trees are genuine certificates for the other box. Replaced by NC5c.
- nc_extra.py (runs/nc_extra.log/json): NC5c hardest slab-21 root (orth 32, 217 nodes) with slab-0 tree -> rejected;
  NC6 w=1/20 tree labelled 1/10 -> rejected; NC7a/b far file root removed/duplicated -> rejected; NC8 chain 0.25-deg
  common box (float corner G=U-5.4e-4 at b=50.5) -> rejected (2 bases); pocket 0.25 box: no corner with G<U (min U+3.9e-4,
  INFO). 8/8 behave. CPU 311 s.
- 18:22 launched nc_primary.py (primary B&B refuses window 0.8 deg).
- 18:3x controls: nc_primary: 6/7 roots at window 0.8 refused; chain orth 0 certified LEGITIMATELY (float min G_chain over
  that box U+3.7e-3, code/nc_primary_check.py). validate_checker (FLOAT): 9000 samples, 0 violations.
- tex updated (Cor far [10,80], domain facts, Farkas note, float validation), stats.py patched (NC5b reclassified, nc_extra
  merged), MANIFEST built, tex compiles (tectonic, tex/burns_s42.pdf).
- 18:38 BONUS: float probe (runs/probe_window.log): w=0.15 corner margins at handover 50.5: pocket +1.09e-3, chain +1.18e-3;
  w=0.2 chain at 50.5 only +3.2e-4. Test w=0.15 slab 21/22 (runs/test_w15_pocket.jsonl): ~5x nodes of w=0.1. 
  LAUNCHED run_w15.sh (chain then pocket, w=3/20, kappa via env) -> cert_w15/, runs/w15_*.log. Est. 1-1.5 CPU-h.
  Checker for w=0.15: to be built as checker/check_w.cpp (macros), original check.cpp untouched.
- 18:4x w15 chain from 50.5: slab 0 orths 24-31 FAIL (depth): float min G_chain = U+5e-6 at b=50.5, r2=r3=0.15, d3=0
  (code/probe_w15_chain.py). Chain min on [50.625,50.75]: U+1.56e-3; on [50.75,51]: U+3.1e-3 (FLOAT).
  => w15 layout: pocket [45,50.5] 1/4 slabs (running, run_w15.sh) + pocketx [50.5,50.625] 1/8 slab x128 + chain
  [50.625,58] 1/8 slabs x32 (run_w15c.sh queued; bb.py got env overrides S42_BRANGE_*/S42_SLAB, backup
  code/bb_before_env_override.py). Old chain-from-50.5 w15 files moved to runs/w15_unused/.
- checker/check_w.cpp = check.cpp + macros (W_DEG_V, W_STR, KAPPA_*_V, HANDOVER_V, CHAIN_SLAB_V, POCKETX_HI);
  builds check_w10 (1/10, must reproduce check) and check_w15 (3/20, handover 50.625, 3 files). code/nc_w15.py controls.
  tex/sec_w15.tex drafted (needs handover 50.625 update + numbers_w15.tex).
- 20:30 machine load ~31 (CPU share ~37-50%): w15 slab 21 ~55 s wall/root -> pocket [45,50.5] done ~22:10; pocketx
  [50.5,50.625] would need ~3.5 h wall -> DROPPED. w=0.15 is now a PARTIAL bonus: pocket [45,50.5] + chain [50.625,58]
  (gap (50.5,50.625) OPEN). run_w15c.sh (chain8 only) and run_w15check.sh (check_w15gap, nc_w15.py, gen_w15.py) queued.
  checker builds: check_w10, check_w15 (with pocketx, unused), check_w15gap (-DALLOW_GAP). tex/sec_w15.tex rewritten.
