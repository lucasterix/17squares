# STATE rv-bisector (adversarial review of g4b's bisector engine)

start: 2026-09-27 15:44 CEST (wall-clock budget 300 min -> stop launching at ~19:29, deliver by 20:44); CPU cap 2 CPU-h.
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector

## done
- 15:45-15:52 read g4b RESULT.md, tex Lemma lem:bisector (+ setting, LP defs, slack bounds), code/s42l3bf/geom.py,
  code/s42cbf/geom.py (diffs vs originals), the three bisector checkers (diffs vs check_l3.cpp / check_l3_far.cpp /
  check_arch_far.cpp; full read of check_l3_bf.cpp), primaries bb_l3bf.py / far_l3bf.py / far_archbf.py,
  nc_bf.py / nc_far2.py / nc8b.py, logs nc_bf.json, nc_far2_l3bf.json, check_l3bf.log, STATE narrative.
- Lemma algebra re-derived by hand: correct (n_A = c nbar - s tbar, n_B = c nbar + s tbar, m_A + m_B = 2c tbar,
  rho = c^2 + |s| c; conclusion nbar.Delta >= c - |s| kappa/(2c^2)). Notes: with the type's exact cell (kappa = |sin r|)
  the correction is sin^2(r/2)/cos(r/2) <= 3.05e-6 at |r| = 0.2 deg; the hard-coded 1e-5 is valid iff |r| <= 0.36 deg.
- MANIFEST SHA-256 of the 3 cert files, 3 checker sources + binaries, 2 geometries, 3 primaries: all MATCH.
- cert file census (own code): l3bf local 512 roots/177878 nodes/89195 certs; l3bf far 4697/116469/60583;
  archbf far 223/121009/60616 -- all equal the checker log counts; all lines variant=bisector, w=1/10, status ok.
- 15:50 launched runs/rerun_checkers.sh (nice 10, sequential): full re-run of check_l3_bf, check_l3_bf_far --partial,
  check_arch_bf_far --partial on the stored files -> runs/rerun_*.out

## key numbers (labels)
- tightest stored primary bounds: local ('99/2','71/2',orth 18) 4.675550109237; far L3 (55,40) 4.675550120148;
  far arch (i=16,j=18) 4.675550094661 (all vs primary target U+2e-5; checker target U+1e-5) [data, from cert files]

## CPU used
- ~0.01 CPU-h (file census); checker re-run running (expected ~6 CPU-min)

## next
- own spot-checker (mpmath point part with the certificate bases + HiGHS sampling in tightest leaves; bisector vs branched LP)
- lemma worst-case LP check (exact) + negative control at |r| = 1 deg
- NCs: tampered basis row, wrong window (recompiled W_DEG=0.2), swapped bisector axis (recompiled), t0/g0 swap,
  crash reproduction (missing 'variant') + patched clean rejection
- REVIEW.md, RESULT.md, MANIFEST.json

## update 16:20
- checker re-runs DONE: identical numbers, exit 0 x3 (182+121+61 CPU-s).
- lemma_check.py exit 0: 120 cases, 0 violations; with exact cells min = cos(r/2) to 5e-51 -> sharp form proved (REVIEW 2.2).
- compare-geom: my rows = g4b rows to 3.3e-16 / 2.8e-16.
- certificate-level NCs (runs/nc/cert_level_ncs.log): A1/A2/A3 rc1, B rc3, C1 rc3, C2 accepted (legitimate), D rc134 (SIGABRT),
  E rc3, F rc3 (duplicate key, redone as F2, pending), crashfix D/E rc3.
- single_nc.py PASS: TRUE box ok=1 (4.67986), FALSE boxes (Q3 cw/Q4 ccw 0.7/1.0 deg) ok=0 bound 4.6726/4.6695.
- chain2 (spot-checks with debug comparison + 9 checker variants) RUNNING since 16:07:43 (pid in runs/chain2.nohup).
- REVIEW.md drafted with %%placeholders%% for chain2 numbers.
- CPU so far ~0.25 CPU-h (re-runs 0.10, NC batch ~0.09 incl. C2 full walk 271 s, spot chain 1 aborted ~0.05, misc).

## handover 16:17
- StructuredOutput enforced; chain 2 status: == spot_l3loc_dbg 16:07:43 | == spot_archfar_dbg 16:09:20 | == spot_l3far_dbg 16:11:38 | == spot_l3loc_tight 16:17:01 | 
- REVIEW.md/RESULT.md placeholders filled with measured values; unfinished items marked.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
