# RESULT p2-s15-window (plan item S1.5): non-tight pocket window theta in (0.45, 0.65) rad -- CLOSED

gate_report: non-tight window: relaxation with margin=+0.054 infeasibility gap (FLOAT; b3/v2's own relaxation
R(theta;a,b,d) = NT_C relaxation with the chain slacks as explicit ordered parameters, max feasibility margin -0.1536..-0.0540,
monotone in theta), trees=1 (treeWIN, 3241 nodes), leaves=1621 (K1 1249, K1w 42, K4 37, K16 2, O1 276, C 15),
closed=yes (VERIFIZIERT-EXAKT: generator arb + independent checker numpy/mpmath.iv relative geometry exit 0 + third
verification with v2's absolute-coordinate geometry exit 0 at depth 32; negative controls pass), cpu=~0.82 CPU-h.

## Sign convention (correction to task text)
Task text: "the relaxation is feasible, FLOAT margin <= -0.054". In the b3/reviewer convention margin >= 0 means feasible,
so margin <= -0.054 means the relaxation is INFEASIBLE on the whole window with gap >= 0.054. No extra obstructions were
needed; the old trees NT_D, NT_D7a/b failed for computational reasons only (60x overestimated naive enclosure of X_r on
theta-boxes; chain slacks as fuzzy intervals / tree dimensions).

## Method
- theta-only quantities (u3^t, P3, P8, P0, Yq, Xr, off_Q, x(V1(S0))) enclosed in mean-value form (naive intersect MV).
- relative-coordinate SAT (anchored at K12, K16, (U,2)).
- slack-cell certificate K(N,S,A,B,D,W): order 0<=a<=b<=d<=Sigma(theta)<=S, each obstacle depends on one slack only
  (H3,BL,O15: a; H8: b; H0,BH,O10: d); uncovered ordered cells certified by E1-branch test W (v2 Lemmas 8, 9).

## Files (dir /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window; hashes in MANIFEST.json)
- runs/treeWIN.json  sha256 5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc
- exact/gen_window.py (generator), exact/check_window.py (checker; imports pinned copy of v2 checker
  exact/check_tree_v2_pinned.py), exact/retry_leaf_v2abs.py, tamper_tests.py, nc_perturb.py, test_*.py, sample_leaves.py
- float/model_float.py, float/search_window.py, runs/float_window_grid.json
- tex/window_lemma.tex + .pdf (tectonic, 0 overfull boxes)
- logs/: treeWIN.log, check_treeWIN.log, check_treeWIN_v2abs.log (depth 24: 1 leaf unreached), check_treeWIN_v2abs_md32.log
  (VERIFIED), retry_leaf_v2abs.log, validity_lemma_window*.log, tamper_tests.log, tamper_tests_v2abs.log,
  nc_perturb_-0.08.log, nc_perturb_v2abs_-0.08.log, sample_leaves_treeWIN.log, float_window_grid.log

## Claims
1. [FLOAT] max feasibility margin of R(theta;a,b,d) on the window: -0.1536 (0.45) ... -0.0540 (0.65), monotone; best pose
   always E1's wedge {O1,O15,O10,H8}; agrees with reviewer rev-b3 (-0.15355 / -0.054025).
2. [VERIFIZIERT-EXAKT] Window lemma: for every theta in [fl(0.45), fl(0.65)] and all 0<=a<=b<=d<=Sigma(theta) no pose of S7
   is relaxed-feasible. Tree 3241 nodes, generator 1.7 s; checker exit 0 (1102 direct + 519 subdivided, 0 failed);
   v2abs checker exit 0 at depth 32 (59 + 1562, 0 failed); b3 validity_lemma (arb + mpmath.iv) exit 0 on [0.45,0.65].
3. [BEWIESEN] Reduction (Prop. red), identities (Lemma ident), slack-cell lemma, W-on-cell lemma (tex, reusing v2's
   BEWIESEN Lemmas 3, 7, 8, 9, 16, Remarks 5, 6).
4. [VERIFIZIERT-EXAKT modulo v2's certified trees] v2 Theorem 17 (E1's type without chain tightness) now holds for all
   block angles theta in (0, pi/2); also covers the 2.2e-17 gap [0.65, fl(0.65)) not contained in v2's trees.
5. Negative controls: 10 tampers rejected (exit 1), P1 accepted (relative mode); T1,T2,T3,T7,T9 rejected + P1 accepted in
   v2abs mode; perturbed relaxation (strut bounds -0.08, FLOAT-feasible pose at theta 0.64, margin +0.016) rejected by
   the checker (421 leaves relative mode, 772 leaves v2abs mode) and not closable by the generator (exit 2).

## Open
- Adversarial review of window_lemma.tex (not done by a second agent).
- Scope unchanged from v2 Section 11 (exactly axis-parallel frame, struts at block angle, E1 separation types, band (P7a)).
