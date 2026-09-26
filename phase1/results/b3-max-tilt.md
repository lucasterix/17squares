# Result: b3-max-tilt

## label
b3-max-tilt

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt

## milestones
- {"name": "B-M3.1 Exact pocket system: variables, degrees of freedom, active constraints", "reached": true, "detail": "Reduced model (code/model.py): chain gives the u-positions and L=f(th); three struts give exact lower bounds for the transverse offsets (13 on the corner (L-2,1) of 12 gives P3; 4 on the corner (L-1,2) of 16 gives P8; 5 wedged on the top of 16 and the right wall gives P0). Two sliders then give the lowest top of 15 (Yq) and the rightmost left edge of 10 (Xr). This leaves 7's pose (phi,cx,cy) with 4 wedge contacts in 3 DOF, so th is fixed. All identities hold for E1 identically in t (sympy, exact_identities.py, exit 0)."}
- {"name": "B-M3.2 Exact 2-variable reduction and closing condition", "reached": true, "detail": "For fixed (th,phi) the 4 contacts are linear in the centre. Eliminating the centre gives W1>=0 (7 spans the gap rectangle diagonally) and W2>=0. W1=W2=0 at E1 exactly in K. Res_w(N1,N2) = -16 t^2 (t-1)^4 (t+1)^4 PT(t): the pocket system is exactly E1's degree-18 closing condition."}
- {"name": "B-M3.3 Pocket forces th>=th_E1 (chain-tight), exact/interval proof", "reached": true, "detail": "Theorem main (all angles): no chain-tight E1-type configuration has th in [0.24 rad, th0). Hence L>=U, with equality only for the E1 family. Proof: human lemmas, a local monotonicity lemma (arb + mpmath.iv) and B&B trees A, B3, C, D (about 1.93M nodes). All trees were re-verified by an independent numpy outward-rounding checker; negative controls pass."}
- {"name": "B-M3.3b (th,L)-plane, non-tight chains", "reached": true, "detail": "The relaxation is monotone in L, so the check is done at L=U with the chain slacks as intervals. Theorem nontight gives L>=U for all th outside the window (0.45,0.65) rad (trees NT_A, NT_B, NT_C verified). The window itself stayed open: the node budget ran out, although the FLOAT margin is <= -0.057 there."}
- {"name": "B-M3.4 Minimal responsible contact set", "reached": true, "detail": "All four wedge multipliers are certified positive by arb (lam=0.0347,0.4378,0.4294,0.0357). Every strut and slider feeding them is therefore necessary; nothing can be dropped. The two slider contacts carry 93% of the multiplier sum: the diagonal condition g2^2+g3^2>=1 alone gives th>=50.1709 deg."}
- {"name": "B-M3.5 Burns pocket", "reached": true, "detail": "Burns's pocket is one inequality: the second block row (10 on 4, 4 on the corner of 9) must fit under the top row, L cos^2 b >= 1+2cos b+2cos 2b. Together with the chain this gives exactly (L-5)*(L^5-11L^4+41L^3-37L^2-81L+19). General (non-tight) human theorem: L>=max(f,h)>=L_B."}
- {"name": "B-M3.6 Scope statement", "reached": true, "detail": "pocket_theorem.tex section 'Scope': frame exactly axis-parallel (OFFEN, needs LOCAL-E1), E1 separating lines as hypotheses, band hypothesis (P7a) needed (without it 7 escapes to the rattler cell), angle ranges as stated."}
- {"name": "B-M3.7 LaTeX draft + exact/interval checker + negative controls", "reached": true, "detail": "pocket_theorem.tex (TeX pass OK, 9 pages; the PDF step is blocked offline by missing cached fonts). check_tree.py is an independent checker. Negative controls NC1-NC3 on the primary B&B, checker NCs on B3, NT_B and D all fail as required. MANIFEST.json has 77 entries with SHA-256."}
- {"name": "Frame tilts / removal of type hypotheses", "reached": false, "detail": "Not attempted. This needs the full LOCAL-E1 system (strand A) and a type-forcing argument."}

## claims
- {"claim": "Theorem main (pocket_theorem.tex Thm 'main'): every chain-tight configuration of E1's type has L>=U, for every block angle. The type is (F) exactly axis-parallel frame 1,6,12,14,15,16,10; (B) common block angle; (C) tight chain; (S) struts 13/4/5; (P) pocket separation types incl. 7 in the chain band. No such configuration has th in [0.24 rad, th0=50.1950410202 deg), so the unsigned block tilt is at most 39.8049589798 deg. Equality holds only for the E1 family (7, 15, 10 and p3, p8, p0 rigid; sliders 4 and 13 and squares 2, 9, 11 free).", "status": "VERIFIZIERT-EXAKT", "evidence": "Human reduction lemmas (chain, struts, sliders incl. clamped Xr, relaxation, branch, centre elimination). Exact sympy identities. Local lemma (monotone signs of W1, W2 on N; branch validity on R_loc) checked with arb and mpmath.iv. Validity lemmas with both libraries. B&B trees (arb, 80 bits): A [32deg,0.75] 612195 nodes, B3 [0.75,0.8761] 580393, C [0.24,0.40] 375381, D [0.40,0.5585] 360507. All replayed and re-verified by the independent numpy checker (exit 0, final_check_*.log). The final code regenerates trees A and B3 token for token. Negative controls pass (NC1-3; checker NC on B3 and D). The numpy checker assumes libm sin/cos/tan errors < 1e-12.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/pocket_theorem.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/pocket_bnb.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/check_tree.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/local_lemma.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/validity_lemma.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/tree_A.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/tree_B3.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/tree_C.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/tree_D.json"]}
- {"claim": "Theorem nontight: with only the chain order (no tightness), E1's type has L>=U for every block angle th outside (0.45,0.65) rad. Equality holds only for the E1 family.", "status": "VERIFIZIERT-EXAKT", "evidence": "Lemma monoL: the relaxation is monotone in L. The check is done at L=U, with U enclosed from the exact isolating interval of t0, and the chain slacks as intervals (budget Sigma=(U-f)(c+s)). Trees NT_A [0.65,0.75] 1201297 nodes and NT_B [0.75,0.8761] 1858737 nodes, plus a local lemma at fixed L=U (both libraries). NT_C [0.24,0.45] 1363363 nodes uses the general Yq (15 above 6, 3 may leave the column) and the clamped Xr. All re-verified by the checker; checker NC on NT_B fails as required.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/treeNT_A.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/treeNT_B.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/treeNT_C.json"]}
- {"claim": "Non-tight window th in (0.45,0.65) rad (25.8-37.2 deg): the relaxed pocket is infeasible at L=U for all chain-slack patterns.", "status": "VERMUTUNG", "evidence": "FLOAT: max slack over pose and explicit slacks is <= -0.057 across the window, and -0.149 / -0.062 at the boxes where the trees stopped. Interval trees did not close: the fuzzy-slack tree stopped at 6e6 nodes, the 7D trees with slacks as tree dimensions stopped at 1.4e7 nodes each. The cause is that no single obstacle overlaps 7 on the whole box.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/treeNT_D.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/treeNT_D7a.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/treeNT_D7b.log"]}
- {"claim": "The pocket is exactly E1's closing condition. W1(t0,w0)=W2(t0,w0)=0 in K=Q[t]/(PT), and Res_w(N1,N2) = -16 t^2 (t-1)^4 (t+1)^4 PT(t), where N1 has degree (5,2) and N2 degree (4,4) in (t,w). The reduced model (chain, P3, P8, P0, Yq, Xr) reproduces E1's coordinates identically in t. Column gap g2=2t^2/(1-t^2), top gap g3=t(t+1)^2/(1+t^2).", "status": "VERIFIZIERT-EXAKT", "evidence": "sympy rational arithmetic, exact_identities.py exit 0. Sturm count 1 for PT in (3/8,1/2].", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/exact_identities.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/e1exact.py"]}
- {"claim": "All four first-order multipliers of min th at E1 are positive: lam_P=0.0346734729388 (square 1), lam_Q=0.437785792826 (15), lam_R=0.429415808529 (10), lam_8=0.0356694037345 (vertex of 7 on 8). Hence each wedge contact, and each strut or slider feeding it, is necessary: the minimal responsible set is the whole reduced system.", "status": "VERIFIZIERT-EXAKT", "evidence": "arb, 200 bits, at the exact E1 enclosure; radii < 1e-12 (multipliers_rigorous.py exit 0). Necessity follows by the implicit function theorem.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/multipliers_rigorous.py"]}
- {"claim": "Diagonal sub-condition: in E1's branch, W1>=0 alone requires g2^2+g3^2>=1, i.e. t>=t*, where t* is a root of t^10+4t^9+7t^8-4t^7-2t^6-4t^5+10t^4+4t^3+t^2-1. This gives th>=th*=50.1709159621534 deg and f(th*)=U-2.936e-4.", "status": "VERIFIZIERT-EXAKT", "evidence": "The polynomial and the gap identities are exact (sympy). The numerical value of th* is FLOAT high-precision.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/diagonal_lemma.py"]}
- {"claim": "Burns-word theorem, in Burns's own frame: chain order from corner (1,1) of 3 through 14|1|4 to corner (L-1,L-2) of the 2-stack 6/8; 11, 10 on the +u side; 10 stacked on 4; strut 9 under 4; 10 below the top row. Then L>=max(f(b),h(b))>=L_B=4.67764829496513, the root of L^5-11L^4+41L^3-37L^2-81L+19, with h=1+(sc+s^2+3s+2c^2+2c)/(1+cs). Equality only at b_B=50.3681187724 deg. In the chain-tight case the pocket reads L cos^2 b >= 1+2cos b+2cos 2b.", "status": "BEWIESEN", "evidence": "Short human proof (pocket_theorem.tex Thm 'burns'). Exact sympy: f-h and f-g share the numerator factor t^5+2t^4-4t^3+4t^2+3t-2; Res gives 1088(L-5)*quintic; h decreasing for b<53.43 deg, f increasing for b>31.37 deg. Burns F2 data satisfy (i)-(v) (check_hypotheses.py).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/burns_pocket.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/burns_general.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/check_hypotheses.py"]}
- {"claim": "Non-vacuity: E1 satisfies every hypothesis of the chain-tight E1 type. Equalities hold to 1e-80; the strictly slack ones are the band margins 0.727 and 1.067 and (P7b) for 3 at 0.041.", "status": "FLOAT", "evidence": "60-digit evaluation (check_hypotheses.py).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/check_hypotheses.py"]}
- {"claim": "(th,L) picture: E1's pocket boundary L_pocket(th) has slope -0.098/rad against the chain slope +0.698/rad, crossing exactly at (th0,U). Burns's pocket wall is steep (-2.149/rad) and crosses the same chain curve 0.173 deg later. This is why E1 wins.", "status": "FLOAT", "evidence": "pocket_region.py (runs/pocket_region_float.json), w2d.py, burns_pocket.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/runs/pocket_region_float.json"]}
- {"claim": "Without the band hypothesis (P7a), the relaxation admits square 7 in the rattler's cell (about (1.55,0.55)) for every th.", "status": "FLOAT", "evidence": "relax_float.py, first run.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/code/relax_float.py"]}

## key_numbers
- th0 = 50.195041020232204944 deg = 0.87606873397666564003 rad; unsigned block tilt 39.8049589798 deg; phi0(7) = 36.62378638344658932 deg
- U = 4.6755300936045509516341... = (t0+1)(t0+5)/(1+2t0-t0^2), t0 = 0.46838145952353194204
- Res_w(N1,N2) = -16 t^2 (t-1)^4 (t+1)^4 PT(t)
- gaps: g2 = 2t^2/(1-t^2) (column), g3 = t(t+1)^2/(1+t^2) (top row)
- multipliers lam = (0.0346734729388, 0.437785792826, 0.429415808529, 0.0356694037345), all > 0 (arb)
- grad W1 = (2.2241, -0.0430), grad W2 = (1.2593, 0.5173) per rad at E1 (chain-tight); at fixed L: dW1/dth = 0.2816, dW2/dth = 0.0616
- diagonal sub-condition: th* = 50.1709159621534 deg, U - f(th*) = 2.936e-4
- pocket slope E1 -0.098/rad vs chain +0.698/rad; Burns pocket -2.149/rad vs chain +0.705/rad
- Burns: b_B = 50.3681187724468 deg, t_B root of t^5+2t^4-4t^3+4t^2+3t-2, L_B = 4.67764829496513302 root of L^5-11L^4+41L^3-37L^2-81L+19
- f = U at th = 0.242916 rad (13.918 deg); f minimum 4.5615528 at 31.367 deg
- B&B trees: A 612195, B3 580393, C 375381, D 360507 (chain-tight); NT_A 1201297, NT_B 1858737, NT_C 1363363 (non-tight): all closed and re-verified; NT_D and NT_D7a/b hit their node budgets

## open_issues
- The non-tight window th in (0.45,0.65) rad is not closed. It is VERMUTUNG with a FLOAT margin of at least 0.057; it needs a certificate for unions of obstacles or a larger budget.
- Frame squares are assumed exactly axis-parallel. Removing this needs tilt variables in the local and global analysis, i.e. LOCAL-E1 (strand A). At first order the positive full KKT stress says small tilts cannot lower L.
- The type hypotheses (the separating lines of E1's contacts, band hypothesis P7a, 15 above 6) are assumed. Forcing the type from an arbitrary packing with L<U is the open bulk of the programme.
- The second checker uses numpy sin/cos/tan plus a 1e-12 allowance: rigorous modulo libm accuracy. The primary B&B and the local lemma use arb (rigorous), the local lemma also mpmath.iv.
- The LaTeX was not compiled to PDF: tectonic's offline cache lacks Type1 fonts. The TeX pass succeeds (9 pages, no undefined references).
- tree_B.json, tree_B2.json, treeNT_D.json and treeNT_D7a/b.json are aborted, superseded or unclosed attempts kept for the record; the certificates are A, B3, C, D, NT_A, NT_B, NT_C.

## summary
b3-max-tilt (B-M3): E1's pocket is now understood exactly inside E1's combinatorial type, and the max-tilt statement is proved there, computer-assisted.

Reduction. In E1's D4 normal form (2-stack 2/6 bottom-left, 14 top-right, angles ccw mod 90), the chain 6-corner|3|8|0|14-corner gives L >= f(th), with equality iff the chain is tight. Three struts give exact lower bounds for the block's transverse offsets:
- 13 on the corner (L-2,1) of 12;
- 4 on the corner (L-1,2) of 16;
- 5 wedged on the top of 16 and the right wall.
The sliders 15 (resting on 3) and 10 (resting on 0) then fix the widest possible column gap g2 = 2t^2/(1-t^2) and top gap g3 = t(t+1)^2/(1+t^2), with t = tan(th/2). All these identities hold for E1 identically in t (exact sympy).

Square 7 is wedged by four contacts: the corners of 1, 15 and 10 on three of its faces, and its vertex on 8's face. For fixed (th, phi) these are affine in 7's centre. Eliminating the centre leaves two conditions W1 >= 0 (7 spans the gap rectangle diagonally) and W2 >= 0. Exactly, W1 = W2 = 0 at E1 in K, and Res_w(N1,N2) = -16 t^2 (t-1)^4 (t+1)^4 PT(t): the pocket system is precisely E1's degree-18 closing condition.

Theorems (pocket_theorem.tex).
1. Chain-tight E1 type, any block angle: L >= U, with equality only for the E1 family. No such configuration has th in [0.24 rad, th0), so the unsigned block tilt is at most 39.8049589798 deg.
   - Proof ingredients: human reduction lemmas; exact identities; a local monotonicity lemma on a box around (th0, phi0), checked with arb and mpmath.iv; interval B&B trees A, B3, C, D (about 1.93M nodes, arb, separating-axis, branch-elimination and container certificates).
   - Every leaf was re-verified by an independent numpy outward-rounding checker.
   - Negative controls behave as required: E1-neighbourhoods never close, a loosened pocket does not close, and the perturbed checker rejects leaves.
2. Non-tight chains (chain order only): the relaxation is monotone in L, so it is evaluated at L = U with the chain slacks as intervals. L >= U holds for all th outside (0.45, 0.65) rad (trees NT_A, NT_B, NT_C verified). The window itself did not close within the node budgets (6e6 fuzzy, 2 x 1.4e7 with slacks as tree dimensions). FLOAT gives a margin of at least 0.057 there, so it stays VERMUTUNG.
3. Burns word: its pocket is one inequality — the second block row (10 on 4, 4 on the corner of 9) must fit under the top row: L cos^2 b >= 1 + 2cos b + 2cos 2b. With the chain this yields exactly (L-5)(L^5-11L^4+41L^3-37L^2-81L+19). The general (non-tight) version L >= max(f, h) >= L_B has a complete human proof.

Minimal responsible contacts: none can be dropped. The four wedge multipliers are certified positive: lam = (0.0347, 0.4378, 0.4294, 0.0357). The struts and sliders feeding them are therefore also necessary. The two slider contacts carry 93% of the multiplier sum: the diagonal condition g2^2 + g3^2 >= 1 alone gives th >= 50.1709 deg, i.e. U - 2.9e-4.

Why E1 beats Burns: Burns's pocket is a steep wall (-2.15/rad), E1's a shallow one (-0.098/rad). Both meet the same chain curve f, and E1's crosses it 0.173 deg earlier.

Scope:
- The frame must be exactly axis-parallel.
- E1's separating lines are hypotheses, including the band hypothesis. Without it, 7 escapes to the rattler cell in the relaxation.
- Nothing in the type is forced from an arbitrary packing.

All files and certificates are hashed in MANIFEST.json (77 entries). The LaTeX passes TeX; PDF generation is blocked offline.

## next_steps
- Close the non-tight window (0.45,0.65) rad: a certificate that 7 meets a union of obstacles (O1 with O10, O15 with H3), or a larger budget with slacks as tree dimensions.
- Add frame-square tilt variables (1, 10, 15, 6, 12, 14, 16) with epsilon-boxes to the relaxation and the local lemma; connect with strand A's LOCAL-E1.
- Do the same exact pocket analysis for the other catalogued words (L3, L4/M2, Cantrell, 4.6817...). As for Burns, each should give a one- or two-line pocket inequality, and each word gets a class bound.
- Weaken the type hypotheses (P7a-c), (P15), (P10) to pure disjointness plus ring-word data, so that 'type' means ring word + contact graph.
- Combine with b2-chain-census: enumerate the chain types/words and attach a pocket theorem to each.
- Human write-up of the local lemma's sign conditions (derivative bounds on the small box N).

## route_assessment
The chain/pocket endgame is alive, and within the types studied it now carries exact proofs.
- The E1 pocket is exactly the degree-18 closing condition.
- E1 is proved optimal in its chain-tight type for all angles, and in its non-tight type outside one angle window.
- Burns's value comes out exactly from a one-line pocket inequality with a human proof.
- The cost was small (about 7M B&B nodes in total, minutes of CPU).

What limits it as a global route:
- Everything is conditional on the combinatorial type: separating lines of about 17 contacts, exactly axis-parallel frame, 7 in the pocket band.
- Getting from an arbitrary packing with L<U to such a type is the unsolved bulk, with inter-word margins of only about 0.002 (Burns vs E1).
- Frame tilts need LOCAL-E1.

Verdict: chain forcing works well as the sharp final layer of a type-by-type programme. It turns each ring word into an exact and cheap class bound. It does not by itself touch the far-field type-forcing problem.
