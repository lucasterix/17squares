# STATE p2-s3-repairs (plan item S3.2) -- FINAL

Started 2026-09-26 13:00:51 CEST; wall budget 180 min (deadline 16:00); finished ~13:47 (about 47 min used).
CPU cap 2 CPU-h; used about 0.18 CPU-h (sum of /usr/bin/time user+sys over all runs: 623.7 s = 0.173 h, plus tectonic/sympy).
Heavy processes: always at most one at a time; thread env vars set to 2.

## Done (chronological)
- 13:05 read reviews rev-b3-pocket and rev-b1-b4-chain-forcing, PLAN v2, reviewer code and logs; copied inputs
  (7 trees, tamper JSONs, e1_exact.json) to b3/inputs/, originals to orig/ (phase 1 untouched).
- 13:10 wrote b3/check_tree_v2.py (own code): numpy outward-rounded intervals, rigorous endpoint trig with mpmath.iv,
  mode-correct W1, pinned domain / R_loc / mode flags / admissible types / SHA-256, validity side conditions,
  own t0 isolation (Sturm count via sympy), sympy re-derivation of the closed-form identities.
- 13:12-13:14 full replay of all 7 trees: exit 0 each (VERIFIZIERT-EXAKT; third implementation).
- 13:15-13:21 negative controls, draft 1 (b3/runs/drafts/): tamper T3 rejected at 3 layers (v1 accepts: exit 0);
  W1-only controls; perturbed struts. FINDING: b3's NC1-NC3 fail boxes are infeasible (FLOAT), the feasible poses
  quoted in the v1 tex lie outside the boxes.
- 13:24 feasible-pose control caught a flaw in the control mode: closed forms g2, g3 used under perturbed struts
  (not identities there). Same flaw in b3's v1 --perturb-all control. Fixed (closed forms only for unperturbed struts).
  Random feasible NT poses were first flagged because F (f > U, "nothing to prove") was not excluded -> control fixed.
- 13:20-13:35 tex v2: pocket_theorem_v2, chain_lemma_v2, forcing_v2 via asserted-replacement scripts tex/make_*_v2.py;
  tectonic exit 0 for all three; diffs tex/*_v1_to_v2.diff.
- 13:30-13:40 FINAL runs with final code (b3/run_final_controls.sh; code hashes in b3/runs/final_code_sha256.txt):
  feasible+wsyn controls all behave; tamper+W+perturbed all behave; 7 trees again exit 0.
- 13:45 trig sanity (20000 points vs arb and numpy): 0 failures, width 1 ulp.
- 13:46 REPAIRS.md, RESULT.md, MANIFEST.json.

## Key numbers (labels)
- 7/7 trees re-verified, 3,175,940 leaves, 6,351,873 nodes, 0 failed, 6,297 leaves only after subdivision [VERIFIZIERT-EXAKT]
- mode-blind W1 relevant only in NT trees: blind-only W leaves (W2 off) NT_A 4,274, NT_B 11,968, NT_C 1,293; C, D, B3: 0 [VERIFIZIERT-EXAKT counts]
- perturbed struts -0.01: B3 25,164 failed leaves (reviewer 25,223), NT_B 152,252 [VERIFIZIERT-EXAKT, control]
- synthetic NT W leaves (chain-tight W1 < 0 < true W1): 10/10 rejected by v2, 10/10 accepted by blind W1
- feasible-pose boxes never certified: 6 at E1, 6 at NC poses, 48 random (4 modes) [pose feasibility FLOAT]
- NC1-NC3 boxes max slack -1.218e-3, -1.646e-3, -3.473e-4 [FLOAT]
- U in [4.67553009360455, 4.675530093604551] (own exact isolation)

## Files
see MANIFEST.json (SHA-256 of every file); main: b3/check_tree_v2.py, b3/neg_controls_v2.py, b3/runs/*,
tex/*_v2.tex/.pdf, REPAIRS.md, RESULT.md.

## Next step
none within this task; see RESULT.md next_steps.
