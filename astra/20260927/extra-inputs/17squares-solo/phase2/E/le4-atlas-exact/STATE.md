# STATE le4-atlas-exact
Start: 2026-09-27 15:44:38 CEST. Wall-clock 240 min -> deliver by 19:44; no new computations after 18:44.
CPU cap 3 CPU-h. CPU used so far: ~0.03 CPU-h (scan 34 s, polish 14 s, member_arb 9 s).
## Done (16:12)
- code/lib.py: type definitions (BURNS11 = S4.2 full word, POCKET8 = S4.2 pocket = g4a h-word, ARCH = g4b typeA, L3P = g4b L3 type,
  E1OPEN = S1.6 word with conservative window 1/50 deg) + float embedding search over 8 D4 images.
- positive controls (FLOAT): S4.2 Burns ref -> BURNS11 identity (cells 0.1271), POCKET8 identity (hub 50.368, T1 slack 0.132 deg);
  g4b B004 -> L3P identity (T1 0.094 / B-bis 0.361, cell 0.0486); B006 -> ARCH identity (cells 0.2976); E1 exact -> E1OPEN identity.
- scan_float over 235 variants (runs/scan_float.json).
- polish.py: 229/235 variants converge (residual < 1e-45, L_pol(E1) = U to 40 digits); EXACT: all 235 float reps scaled by
  1+1e-9 and all 229 polished scaled by 1+1e-30 are exactly feasible (arb 256 bit).
- member_arb.py (primary): all float-inside embeddings VERIFIED at r0; certified chart radii r_cert.
- NEW (primary): 4.688090 in h-word type (3/3 variants), 4.693320/22/27/28 in g4b A-far/A-far-bis cells, X000 1/2 variants in S1.6 E1 type,
  L3 at chart distance ~0.0105 from E1 -> inside SEMI-E1 (3/100).
## Next
- independent checker member_iv.py (mpmath.iv; link tables parsed from source files; h-word also in M2 frame via g4a K-links)
- negative controls; S1.6 W* cell lookup for E1OPEN points; aggregation table; RESULT.md, MANIFEST.json.
## Update 16:25
- Pipeline v2 (with S1.6 cell windows 1/50,1/20,1/10): member_arb ALL VERIFIED; member_iv (independent, mpmath.iv, link tables parsed
  from sources, h-word also in M2 frame, S1.6 cell union lookup) 946/946 claims VERIFIED; nc.py 233 controls ALL BEHAVE.
- Level table (runs/level_table.json|md): 26 VERIFIZIERT-EXAKT, 1 PARTIAL (X000 1/2 variants via S1.6 far_pocket), 41 none.
  All 21 claimed-covered levels confirmed; new: 4.688090 (h-word), 4.693320/22/27/28 (g4b A-far cells), X000 partial (S1.6),
  L3 also in SEMI-E1 (delta = 0.010495 in [1/100, 3/100]) and one L3 variant in S1.6 (cell 84, w=1/20, non-handover).
- CPU so far ~0.1 CPU-h.
- Running: near_miss.py (FLOAT diagnostics for the uncovered variants).
## Next
- MANIFEST.json, tex note, RESULT.md, final structured answer.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
## Update 16:38
- tex/le4_atlas_exact.tex + .pdf (tectonic exit 0).
- Findings (FLOAT near-miss, running near_miss.py, ~1 variant/40 s): uncovered tier-1 levels 4.683018, 4.683507, 4.685293, X000 v2,
  4.688328, 4.688559 contain the h-word with windows satisfied but 1-3 forcing cells degenerate (margin 0 to 60 digits at polished data);
  B012 contains the full S4.2 word with cells L2, L11 degenerate -> they sit on the boundary of the certified open types.
- To do: feas_iv.py (independent feasibility checker, after near_miss), diag_burns.py (why 31/57 Burns variants miss the full S4.2 type),
  make_manifest.py, RESULT.md, structured answer.
- CPU so far ~0.25 CPU-h (near_miss ~0.5 CPU-h expected).
## Update 17:12
- feas_iv.py (independent feasibility, vertex SAT, mpmath.iv): reps 235/235, polished 229/229, squeezed controls 235/235 rejected.
- near_miss.py done (938 CPU-s): of 42 uncovered variants 38 DEGEN (word of an existing type with domains/windows OK but 1+ forcing
  cells degenerate, margin 0 to 60 digits; degen_axes.py: mostly transverse = corner contacts), 2 WINDOW, 2 CELL.
- diag_burns.py: the 31 Burns variants outside the full S4.2 type all fail link L2 (11 only L2 degenerate; others also L4/L5 chain
  cells or tilts) -> covered only by the pocket (h-word) type.
- krawczyk.py: 229/229 converged polishes pass the Krawczyk test (radius 1e-40, r independent contact eqs, rest pinned).
- Running: krawczyk_iv.py (independent checker, ~12 min).
- CPU so far ~0.5 CPU-h.
