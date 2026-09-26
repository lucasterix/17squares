# STATE rv-window-pocket (adversarial review of S1.5 window lemma + S3.2 pocket_theorem_v2/check_tree_v2)

Start: Sat Sep 26 20:01 CEST 2026. Wall-clock 300 min -> hard end 01:01; stop launching new computations at 23:46 (75%).
CPU cap: 2 CPU-h. CPU used so far: 0.

## Done
- read S1.5 RESULT/STATE, S3 RESULT/REPAIRS

## Next
- read pocket_theorem_v2.tex, window_lemma.tex, check_tree_v2.py, gen_window.py, check_window.py
- re-run checkers on stored certificates (hash check first)
- own spot-checker on random leaves

## 20:55 progress
- Hashes: treeWIN.json 5c8ad7eb.. matches MANIFEST; check_tree_v2_pinned.py 9b9aebea.. byte-identical to S3 original.
- Re-runs (mine, nice 5): check_window.py relative: exit 0, 1102 direct + 519 subdiv, 0 failed, 1.1 s CPU (logs/rerun_check_window_rel.log).
  check_window.py --v2abs --maxdepth 32: exit 0, 59 + 1562, 0 failed, 122 s CPU (logs/rerun_check_window_v2abs_md32.log).
  7 v2 trees via check_tree_v2.py: launched (code/run_v2_trees.sh, logs/rerun_v2_*.log).
- Own geometry code/rv_geom.py (absolute coords, direct Y^gen/X^cl definitions, U from e1_exact.json) validated at E1:
  O1,O15,O10,H8 tangent to 1e-16, W1=W2=0, band slacks 0.727/1.067 (= tex), identities p_k=P_k, y15+1/2=Yq, x10-1/2=Xr.
- Spot-checker code/rv_spot.py written (own replay/parse/coverage/S>=Sigma, FLOAT refutation pass, arb bisection).
CPU used so far: ~0.04 CPU-h (re-runs) + spot-checker pending.

## 21:35 progress
- 7 v2 trees re-verified by check_tree_v2.py (my run): all exit 0 (runs/v2_exitcodes.txt, logs/rerun_v2_*.log), ~14 s CPU total.
- Own structural checks on ALL 1330 K leaves of treeWIN (own replay/parse/coverage/S>=Sigma with own f, U): 0 problems.
- Own (V') check (code/rv_validity.py): off_R < 1/2 certified on the window x L in [f,U] x d in [0,Sigma+]; FLOAT max off_R = -0.070 (room 0.57).
- Spot-checker hard leaves (81: all K1w/K4/K16), first pass (direct forms, no refinement): 291/299 claims VERIFIED, 0 REFUTED,
  8 W-cells INCONCLUSIVE (budget) -- diagnosed as MY naive enclosure loss (theta: 60-80x, slack d: direct form), not the tree;
  at witness centres all claims hold (float). Fix: theta-refinement (union over K sub-intervals) + identity forms (Lemma ident,
  hand-verified, (V') certified by me) + no splitting of a/d for W (monotone worst cases). Re-run in background (code/run_spot_chain.sh).
- Own negative controls (code/rv_nc.py): perturbed (-0.08) feasible pose never certified, its leaf 961 not verifiable (exit 1);
  box 1e-9 around E1 never certified; 73 FLOAT-false claims: 71 REFUTED, 2 INCONCLUSIVE, 0 VERIFIED. AS REQUIRED.
- Finding so far (minor/doc): check_window.py takes the theta-domain and SHA-256 from the command line (TREES dict with sha256=None
  is dead code) -- 'pinning' is by invocation/log, not hard-coded as the tex suggests; T1/T9-type tampers are meaningful only when
  the flipped obstacle does not also overlap (double overlaps exist, e.g. leaf 168: O15 and H3 both meet S7).
CPU used so far: ~0.12 CPU-h.

## 22:08 progress
- Spot-checker upgraded (theta-refinement K=32/4, identity forms optional, W split dims = pose + b): the 8 W leaves verify
  (runs/rv_spot_w8_v2.json, 43 s CPU); random 150 easy leaves 160/160 claims (1.3 s CPU, direct forms);
  FULL TREE with --ident: all 1621 leaves, 1963 claims VERIFIED, 0 REFUTED, 0 INCONCLUSIVE, 62.6 s CPU (runs/rv_spot_full.json).
- Own hypothesis check at E1 (code/rv_hyp_e1.py): all (F),(B),(C'),(S),(P) hold; slacks match tex (P7b S3 0.041, band 0.727/1.067).
- Launched corroboration run with DIRECT definitional forms of Y^gen/X^cl on the whole tree (runs/rv_spot_full_direct.json).
CPU used so far: ~0.10 CPU-h. Next: MANIFEST.json, RESULT.md, structured output.

## 22:28 DONE
- Direct-form full-tree run: 1621 leaves, 1963 claims VERIFIED, 0/0, 114.6 s CPU (runs/rv_spot_full_direct.json).
- RESULT.md written (verdict: accept with repairs; fatal 0, serious 0, minor 4, doc 5). MANIFEST.json generated.
- CPU total ~0.13 CPU-h (cap 2). Wall 20:01-22:28. No background process running.
