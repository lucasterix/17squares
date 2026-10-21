# Claim or experiment — core-plus-x (family A-CORE continuation)

- Claim ID / approach family: TEAM-A-R02-CORE-FACTS, TEAM-A-R02-CORE-... (A-CORE, actual exceptional-row core geometry)
- Producer and immutable base commit: Team A worker `core-plus-x`, run 20260923-01; worktree branch `codex/team-a`
  (run-01 inputs `teams/team-a/runs/20260922-01/core-row-geometry/` @ `70ac1e4`).
- Status: in progress (started 2026-09-23)
- Exact domain and quantifiers: fifteen-core class at `L <= V = 11689/2500`, surviving regime `F <= D` (BRIEF.md)
- Exact statement: (pending)
- Dependencies: TKPG, TA1, SC1 (inherited audited, control/claims.json); run-01 Lemmas 1-5 / Prop. 1 (unaudited,
  `CORE_ROW.md` @ `70ac1e4`); TEAM-A-R01-STRUCT only where labelled CONDITIONAL.

## Progress log

- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, FAMILIES, OBJECTION_LEDGER,
  BRIEF, run-01 core-row-geometry (CORE_ROW.md, REPORT.md, code, cands, out, logs), STRUCT.md Lemma W.
- [replay] Run-01 checkers copied to `run01_copy/` (same team, disclosed; sha256 of the originals recorded in
  `CORE_PLUS.md` sec. 1) and re-run: PAIRW_p_noJB PASS 0/73; PAIRW_p FAIL 1/83 (JB row C2, 5157563/8400000);
  N1 and s' 2 < 3 cores; NCORE_r1 all violations eps-level; kill_plus NCORE_r1 KILLED (core 3), PAIR-WITNESS not killed.
- [discovery, HEURISTIC] own float search `search_plus.py` (13 variables, min-max violation), r=1, Q1 forced into the
  central family (tilt >= 42 deg, centre within 0.05 of (V/2,V/2)): with JB best max-violation 4.46e-4 (binding: JB rows
  C1, C2, F<=D); WITHOUT JB best 4.8e-6 (eps-level; C4/C5 atoms only; all three vertical positions ADMISSIBLE). So the
  vertical-position kill of NCORE_r1 is configuration-specific; the family's eps-level conflict is C4 + C5.
- [idea] corner lemma: the eps conflict is a width-1 argument between the pinned vertical line x=2s (C5) and the pinned
  row line y=2s+d (C4): margin 1 - (gamma+d)/sqrt2 = eps/sqrt2 > 0, exact, no tiling needed. Being written up.
- [result 1, COMPUTED_RIGOROUS] `facts_replay.py` (own kernel `cpx_exact.py`: SAT + exact clipped-area cross-check)
  confirms the run-01 facts F1-F5 and adds F2 (explicit vertical positions b = 3s+d make PAIR-WITNESS an exact
  R_core+^0 witness), F6 (corner lemma applies to NCORE_r1), F7 (E1 outside the class). Output `out/facts.json`,
  last line `ALL FACTS CONFIRMED`. Claim file: `claim_core_facts.json` (TEAM-A-R02-CORE-FACTS).
- [result 2, PROVED + exact arithmetic] Lemma 6 (corner lemma) and Theorem A / Corollary A1 in `CORE_PLUS.md` sec. 3:
  for r in {1,2} no data of R_core^0 (hence of R_core, R_core+, and no packing of the fifteen-core class) has an
  exceptional square centred within 1/10 (L_inf) of (V/2,V/2) with |c-g| <= d-1/5 (unsigned tilt >= 22.7 deg), or
  centred exactly there with tilt >= 13.6 deg; the geometric form (i)-(iii) is more general. No vertical positions,
  JB, F<=D or partner used. `theorem_a_check.py` -> `THEOREM A CHECK PASSED` (arithmetic of the proof, 2000 exact
  family samples as kernel consistency tests, controls). Claim file: `claim_corner.json` (TEAM-A-R02-CORE-CORNER).
- [exploration, not a result] Exact box machinery (Lemma 7 inner squares; `bb_core.py`, `bb_pair.py`; float-steered
  search `bb_search.py` + exact replay verifier `bb_verify.py`). Full pair tilings are too large in the naive form:
  R_core, r=1: 17.8M nodes for 52% of the 6-d volume (`cert/r1_jb/`); r=0 with one tilt >= 30 deg: 49% after 4 rounds
  (`cert/r0_jb_T30/`). Both stopped; no certificate claimed. Diagnosis: x-translation-invariant tests (row chord sums,
  shadow lengths, SC) were evaluated on squares shrunk by the x-uncertainty. Next: engine v2 with x-free tests.
- [result 3, in verification] Engine v2 (`bb2.py`: translation-robust `K0` tests, anisotropic outer-square test,
  measure test, Minkowski disjointness) + general corner lemma (Lemma 6*, Corollary 6* core cuts, CORE_PLUS.md
  sec. 5, PROVED). The float-steered search closes `R_cert`, r = 1, over ALL orientations and positions:
  6,413,602 nodes, 1,236 tasks, pending 0 (`cert2/r1_jb/`). Controls: PAIR-WITNESS and two exact r=0 R_core^0
  witnesses never killed without JB (`bb2_controls.py` -> CONTROLS PASSED); negative control r=0 without JB does not
  close (27.2M nodes, 3,496 pending, `cert2/ctl_r0_nojb.log`); independent point-level kill audit (own exact code,
  15,000 sampled points in 5,000 random leaves, every kill reason) -> KILL AUDIT PASSED (`out/kill_audit_r1_jb.txt`).
  Exact replay (`bb2_verify.py`) running with checkpoints. Claim: Theorem B1 (CORE_PLUS.md sec. 6), candidate.
