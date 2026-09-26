# Result: p2-s15-window

## label
p2-s15-window

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window

## gate_report
non-tight window: relaxation with margin=+0.054 infeasibility gap (FLOAT; v2's own NT_C relaxation R(theta;a,b,d) with the chain slacks as explicit ordered parameters; max feasibility margin -0.1536 at 0.45 to -0.0540 at 0.65), trees=1 (treeWIN, 3241 nodes), leaves=1621 (K1 1249, K1w 42, K4 37, K16 2, O1 276, C 15), closed=yes (VERIFIZIERT-EXAKT: arb generator, independent checker exit 0, third check with v2's absolute geometry exit 0 at depth 32, negative controls pass), cpu=~0.82 CPU-h

## milestones
- {"name": "Step 1 FLOAT margin scan", "reached": true, "detail": "I scanned 21 values of theta in [0.45,0.65], with 800k samples plus Nelder-Mead/Powell refinement at each. The best feasibility margin runs from -0.1536 to -0.0540 and increases steadily with theta, so the existing relaxation is infeasible by a gap of at least 0.054 (well above the required 0.005). The best pose is always E1's wedge {O1,O15,O10,H8}. File: runs/float_window_grid.json."}
- {"name": "Step 2 exact tree", "reached": true, "detail": "runs/treeWIN.json (sha256 5c8ad7eb...c200dc) has 3241 nodes and 1621 leaves and took 1.7 s to generate. What made it work: mean-value enclosures of the quantities that depend only on theta, a SAT test in coordinates relative to the square's centre, and a slack-cell certificate that uses the order a<=b<=d<=Sigma of the three chain slacks."}
- {"name": "Independent checker", "reached": true, "detail": "exact/check_window.py uses numpy with outward rounding, mpmath.iv trig from a pinned copy of v2's checker, and automatic differentiation for the theta derivatives. It exits 0: 1102 leaves verified directly, 519 after subdivision, 0 failed."}
- {"name": "Third verification (v2 absolute geometry)", "reached": true, "detail": "At depth limit 24, one K4 leaf in theta [0.64375,0.65] was not reached. It verifies at depth 31 (logs/retry_leaf_v2abs.log). A full rerun with --maxdepth 32 exits 0: 59 leaves direct, 1562 after subdivision, 0 failed."}
- {"name": "Negative controls", "reached": true, "detail": "In relative mode, 10 tampered trees are rejected and the valid re-encoding P1 is accepted. In v2abs mode, tampers T1, T2, T3, T7 and T9 are rejected and P1 is accepted. The perturbed relaxation (strut bounds -0.08) has a FLOAT-feasible pose at theta 0.64. The checker rejects it (421 leaves fail in relative mode, 772 in v2abs mode) and the generator cannot close it (exit 2)."}
- {"name": "LaTeX manuscript", "reached": true, "detail": "tex/window_lemma.tex compiled to window_lemma.pdf with tectonic, 0 overfull boxes. It states every hypothesis, gives the reduction proposition, the slack-cell and W-cell lemmas, and the full theorem for all theta."}

## claims
- {"claim": "In b3's convention, a margin >= 0 means feasible. The existing relaxation R(theta;a,b,d) is therefore INFEASIBLE on the whole window, with FLOAT gap >= 0.054 (max margin -0.1536 at 0.45 to -0.0540 at 0.65). The task text's reading that it is 'feasible' was a sign mix-up.", "status": "FLOAT", "evidence": "Own FLOAT model (at E1 it gives margin 0 with O1,O15,O10,H8 active) with 800k samples + NM/Powell refinement at 21 thetas. It matches rev-b3's independent values -0.15355 and -0.054025.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/runs/float_window_grid.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/float/model_float.py"]}
- {"claim": "Window lemma: for every theta in [fl(0.45), fl(0.65)] and all 0<=a<=b<=d<=Sigma(theta), no pose of S7 is relaxed-feasible in R(theta;a,b,d).", "status": "VERIFIZIERT-EXAKT", "evidence": "treeWIN: 3241 nodes, 1621 leaves. The arb generator closes the tree. The independent checker (different arithmetic and code path) exits 0. A third check with v2's absolute-coordinate SAT/W exits 0 at depth 32. Node count, leaf counts and the volume identity all match. Negative controls are rejected and the valid re-encoding is accepted.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/runs/treeWIN.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/exact/check_window.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/logs/check_treeWIN.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/logs/check_treeWIN_v2abs_md32.log"]}
- {"claim": "Validity condition (V') off_R < 1/2 holds on [0.45,0.65] for all L in [f,U] and all chain shifts.", "status": "VERIFIZIERT-EXAKT", "evidence": "Checked with v2's validity_cover (2000 pieces). b3's validity_lemma.py (hash equal to b3's MANIFEST) also passes with NONTIGHT=1 EXT=1 and with YQGEN=1, in both arb and mpmath.iv, exit 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/logs/validity_lemma_window.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/logs/validity_lemma_window_yqgen.log"]}
- {"claim": "Human-proof parts in window_lemma.tex: the reduction to R(theta;a,b,d) (slacks ordered and <= Sigma; strut and slider bounds; monotonicity in L), the identities for Y^gen and X^cl, the slack-cell lemma, and the W-on-cell lemma.", "status": "BEWIESEN", "evidence": "Written out in the tex. They reuse v2's BEWIESEN Lemmas 3, 7, 8, 9, 16 and Remarks 5, 6. No adversarial review by a second agent yet.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/tex/window_lemma.tex"]}
- {"claim": "v2's Theorem 17 (E1's type without chain tightness: L>=U, with equality only for the E1 family) now holds for every block angle theta in (0,pi/2). This also covers the 2.2e-17 gap [0.65, fl(0.65)) that v2's trees do not contain.", "status": "VERIFIZIERT-EXAKT", "evidence": "Combines the window lemma with v2's certified trees NT_C (up to fl(0.45)), NT_A/NT_B and the local lemma (from fl(0.65)). The scope limits of v2 Section 11 are unchanged.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/tex/window_lemma.pdf"]}
- {"claim": "The earlier trees NT_D and NT_D7a/b failed for computational reasons, not because the relaxation is feasible: the naive interval enclosure of X_r on a 0.01 theta-box is about 60x too wide, and the chain slacks were treated as fuzzy intervals.", "status": "FLOAT", "evidence": "Naive radius 0.317 against a true slope |X_r'| <= 1.1 on [0.64,0.65]. With mean-value enclosures and slack cells the tree closes with 3241 nodes (earlier attempts were stopped at 1.4e7 nodes).", "files": []}

## open_issues
- No adversarial review of window_lemma.tex by a second agent yet.
- The scope limits are the same as v2 Section 11: exactly axis-parallel frame, strut squares at the block angle, E1's separation types, band hypothesis (P7a).
- The first v2abs run at the default depth 24 reported 1 failed leaf (depth limit only). The authoritative v2abs run is logs/check_treeWIN_v2abs_md32.log.

## cpu_hours_used
```
0.82
```

## key_numbers
- FLOAT max margin -0.1536 (theta 0.45) to -0.0540 (theta 0.65)
- treeWIN: 3241 nodes, 1621 leaves, generator 1.7 s, sha256 5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc
- checker: 1102 direct + 519 subdivided, 0 failed; v2abs depth 32: 59 + 1562, 0 failed
- NC perturb -0.08: 421 / 772 leaves rejected (relative / v2abs); FLOAT-feasible pose margin +0.016

## next_steps
- Have a second agent do an adversarial review of tex/window_lemma.tex together with exact/check_window.py.
- Merge the window lemma into pocket_theorem_v2 as bullet (C) / Theorem 17 for all theta, and cite this manifest.

## corrections_to_prior_work
- The task text says the relaxation is 'feasible' in the window with margin <= -0.054. In b3's convention this means INFEASIBLE with a gap of at least 0.054, so no extra obstructions were needed.
- v2's Theorem 17 claims all theta outside (0.45,0.65), but its trees start at fl(0.65) > 0.65. The real interval [0.65, fl(0.65)) of length 2.2e-17 was uncovered and is now covered by treeWIN.

## summary
This was the restarted attempt; I continued from STATE.md without redoing finished work. Task S1.5 was to close the open block-angle window theta in (0.45, 0.65) rad of the non-tight pocket theorem, which is v2's Theorem 17 (E1's type without chain tightness). The window is now CLOSED (VERIFIZIERT-EXAKT).

Step 1 (FLOAT). The task text reads the margin <= -0.054 as 'feasible', but that is a sign mix-up. In the b3/reviewer convention a margin >= 0 means feasible, so the existing relaxation (v2's NT_C relaxation, with the three chain slacks as explicit ordered parameters a<=b<=d<=Sigma) is infeasible on the whole window. Its best margin runs from -0.1536 at 0.45 to -0.0540 at 0.65, which gives the required margin of at least +0.005 in the lead's sense. The best pose is always E1's wedge {O1,O15,O10,H8}. No extra obstructions were needed.

The earlier trees NT_D and NT_D7a/b failed for computational reasons only. The naive interval enclosure of the slider bound X_r is about 60 times too wide on theta-boxes, and the chain slacks were handled as fuzzy intervals or as extra tree dimensions.

Step 2 (exact). The new generator (python-flint arb) makes three changes:
- quantities that depend only on theta are enclosed in mean-value form;
- the SAT tests use coordinates relative to the square's centre, anchored at the strut reference points;
- a slack-cell certificate uses the order a<=b<=d. Each obstacle depends on only one slack, and ordered cells without an obstacle are closed by v2's E1-branch test W.

With these changes the whole window closes with one tree: 3241 nodes, 1621 leaves, 1.7 s.

Verification:
- **Independent checker:** numpy outward rounding, mpmath.iv trig, automatic-differentiation derivatives, its own replay, slack-cell parsing and geometry. It verifies the tree with exit 0.
- **Third check:** v2's absolute-coordinate SAT/W geometry. The default depth limit 24 left one leaf unreached. A rerun at depth 32 verifies everything with exit 0; that leaf needs depth 31.
- **Validity condition (V'):** b3's validity_lemma passes in both libraries on [0.45,0.65].
- **Negative controls, all passed:** 10 tampered trees rejected in relative mode and 5 in v2abs mode; the valid re-encoding accepted. A perturbed relaxation with a FLOAT-feasible pose (margin +0.016) is rejected by the checker in both modes and cannot be closed by the generator.

Consequence: combined with v2's certified trees, Theorem 17 now holds for every block angle in (0, pi/2). This also covers a 2.2e-17 gap [0.65, fl(0.65)) that v2's trees missed; that is a correction to v2.

The manuscript is tex/window_lemma.tex and its PDF, with all hypotheses stated. The human-proof parts (reduction, identities, slack-cell lemma, W-on-cell lemma) are BEWIESEN, reusing v2's lemmas.

Open: an adversarial review by a second agent. The scope limits of v2 Section 11 still apply. RESULT.md, STATE.md and MANIFEST.json (61 files hashed) are written. About 0.82 CPU-h used out of the 15 CPU-h cap.
