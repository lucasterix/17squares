# STATE b3-max-tilt (B-M3 max-tilt / pocket theorem)
Start: 2026-09-25 22:35 CEST. Budget 180 min -> deliver by ~01:30.
## Done
- (nothing yet) dir created
## Next
- read BERICHT, results JSONs, E1 exact data, contacts.json

## Update 23:35
- code/model.py: reduced pocket model (chain-tight, struts 13/4/5 -> P3,P8,P0; sliders 15/10 -> Yq,Xr). Reproduces E1 to 1e-80 (check_e1.py). [VERIFIZIERT-HOCHPRAEZISE, not yet exact]
- FLOAT: relaxed pocket (obstacles O1,O15,O10,H3,H8,H0 + chain band) infeasible for th in [45,50.195) deg, F(th)~ +0.0187/deg above th0, zero at th0 (relax_float.py).
- FLOAT: Farkas multipliers of min th at E1 in (th,phi,cx,cy): lam=(P .0347, Q .4378, R .4294, 8 .0357) all >0 -> sharp.
- KEY: for fixed (th,phi) the E1-branch contacts are linear in centre -> 2D reduction W1(th,phi)>=0 (diagonal: (R-Q).e1'>=1), W2>=0. At E1: dW1=(2.224,-0.043), dW2=(1.259,0.517) per rad -> monotone local lemma.
- pocket boundary slope dL/dth=-0.098/rad, chain f'=+0.698/rad (FLOAT).
## Next
- rigorous arb B&B in 4D + local lemma on N; checker in mpmath.iv; exact W1=W2=0 mod PT.

## Update 23:21
- EXACT (exact_identities.py, exit 0): reduced model = E1 identically in t (chain, P3,P8,P0, Yq, Xr);
  W1(t0,w0)=W2(t0,w0)=0 mod PT; Res_w(N1,N2) = PT * (linear factors) -> the pocket system (2 eq in (t,w)) IS E1's degree-18 closing condition. [VERIFIZIERT-EXAKT]
- local_lemma.py (arb + mpmath.iv, exit 0): on N=[th0+-0.01]x[phi0+-0.02]: W1_th>0, W1_phi<0, W2_th>0, W2_phi>0, sin(phi-th)<0<cos; branch validity on R_loc (centre +-0.04). [VERIFIZIERT-EXAKT (interval, 2 libs)]
- pocket_bnb.py tree A (th in [32deg, 0.75rad]): 612195 nodes, closed; check_tree.py (numpy outward-rounded, independent) TREE VERIFIED. tree B (0.75..0.8761) running.
- Negative controls: NC1 (E1 nbhd w/o R_loc) & NC3 (th>th0) do NOT close, fail boxes float-feasible; NC2 (struts loosened 0.01, th<th0) does NOT close, fail box float-feasible (+6.9e-3). 
- BURNS (burns_pocket.py, sympy exact): pocket = "10 stacked on 4 (strut on K9=(L-1,2)) under top row": L cos^2 b >= 1+2cos b+2cos 2b. With chain f: Res gives (L-5)*(L^5-11L^4+41L^3-37L^2-81L+19) = Burns's quintic EXACTLY. g'(b_B)=-2.15/rad (steep). [VERIFIZIERT-EXAKT derivation of L_B from the pocket]
## Next
- finish tree B + check; checker NC (perturb) on tree B; LaTeX pocket_theorem.tex; MANIFEST.

## Update 23:40 (main results in place)
- THEOREM (chain-tight E1 type, th >= 32deg): th >= th0, L >= U, equality only E1 family. Proof = Lemmas chain/struts/sliders/relax/branch/LP (human) + Prop exact (sympy exact) + local lemma (arb+iv) + global cover (trees A, B3; independent checker TREE VERIFIED for A, B3, B2).
  - tree A [0.5585053606381855,0.75]: 612195 nodes, sha 51cda59e...; tree B3 [0.75,0.8761]: 580393 nodes, sha 5c3650ae...; tree B2 (older rule) 4849273 nodes closed+verified.
  - validity_lemma.py (VQ,VR,f'>0) PASS both libs. local_lemma.py PASS both libs. exact_identities.py PASS (exit 0).
- EXACT: Res_w(N1,N2) = -16 t^2 (t-1)^4 (t+1)^4 PT(t): pocket system = E1 closing condition.
- Diagonal sub-condition: g2=2t^2/(1-t^2), g3=t(t+1)^2/(1+t^2); g2^2+g3^2>=1 <=> th>=50.1709159621534 deg (U-2.94e-4).
- BURNS: Theorem B (human): L >= max(f,h) >= L_B, h = 1+(sc+s^2+3s+2c^2+2c)/(1+cs); Res gives quintic exactly; h decreasing for b<53.43deg.
- FLOAT: L_pocket(th) table (runs/pocket_region_float.json), slope -0.098/rad vs f' 0.698/rad.
- LaTeX: pocket_theorem.tex (no TeX installed here -> not compiled).
## Running
- checker negative control on tree B3 with struts loosened by 0.01 (runs/check_B3_nc.log), expected FAIL.
## Next
- MANIFEST.json (make_manifest.py), final report.

## Update 23:36
- multipliers_rigorous.py (arb 200 bits, exit 0): lam = (0.0346734729388, 0.437785792826, 0.429415808529, 0.0356694037345) all certified > 0.
- checker NC: tree B3 with struts -0.01 -> 853 H8 + 377 W leaves rejected, exit 1 (as required). [runs/check_B3_nc.log]
- tree B2 also TREE VERIFIED (runs/check_B2.log).
- NON-TIGHT extension (Theorem nontight in tex): L=U fixed (monotone in L, Lemma monoL), chain slack Sigma=(U-f)(c+s) as u-intervals, cert F (f>U).
  local_lemma NONTIGHT=1 PASS; validity NONTIGHT=1 TH_LO=0.65 PASS (fails below ~37.11 deg).
  Running: runs/treeNT_A.json [0.65,0.75], runs/treeNT_B.json [0.75,0.8761] (MAXN 8e6).
## Next
- when NT trees close: check_tree.py on them; recheck tight trees with final checker; MANIFEST; final report.

## Update 23:45
- NON-TIGHT trees closed + TREE VERIFIED: treeNT_A [0.65,0.75] 1201297 nodes; treeNT_B [0.75,0.8761] 1858737 nodes. Checker NC on treeNT_B (struts -0.01): 33 H8 + 179 W rejected, exit 1 (required).
- Final checker re-run on tight trees A, B3: TREE VERIFIED (check_A_final.log, check_B3_final.log).
- tex updated (Theorem nontight, stats, NC).
## Now trying (bonus): extend chain-tight theorem to th in [0.25, 32deg] with clamped Xr (vertex V1 of S0 when the +v face point leaves the segment) and unimodal f; cert G (f>U).

## Update 23:50
- EXT (small angles): clamped X_r (Remark clamp), unimodal f; validity EXT on [0.24,0.5585] PASS both libs.
  tree_C [0.24,0.40] 375381 nodes, tree_D [0.40,0.5585] 360507 nodes: closed, TREE VERIFIED (check_C.log, check_D.log).
  => Theorem main now: chain-tight E1 type => L >= U for ALL th; no configuration with th in [0.24 rad, th0).
- Running: checker NC on tree_D with struts -0.3 (expected FAIL).
## Next: MANIFEST, final report.

## Update 23:52 (FINAL)
- check_hypotheses.py: E1 satisfies all type hypotheses (non-vacuous); Burns F2 data satisfy (i)-(v).
- checker NC on tree_D (struts -0.3): 18858 leaves rejected, exit 1 (required).
- LaTeX: TeX pass OK (tectonic, cached resources, 8 pages, no undefined refs); PDF step blocked offline (missing cached Type1 fonts) -> deliver .tex only.
- MANIFEST.json generated (make_manifest.py).
## Final claims
- Theorem main (chain-tight E1 type, ALL th): L >= U, equality only E1 family; no config with th in [0.24 rad, th0). VERIFIZIERT-EXAKT (computer-assisted: trees C,D,A,B3 + local lemma + exact identities).
- Theorem nontight (chain order only, th >= 0.65 rad): L >= U. VERIFIZIERT-EXAKT (trees NT_A, NT_B).
- Theorem Burns word: L >= L_B (quintic), human proof. BEWIESEN.
- Pocket = closing condition: Res_w = -16 t^2 (t-1)^4 (t+1)^4 PT. VERIFIZIERT-EXAKT.
## Open
- frame tilts (needs LOCAL-E1), non-tight below 37.24 deg (3 can leave the column), other separation types / ring words, forcing the type.

## Update 00:15 (26.09.)
- tree_A / tree_B3 regenerated token-for-token by final pocket_bnb.py (runs/tree_*_regen.log).
- Non-tight extension below 0.65 rad: general Y_q (Remark yqgen: S15 above S6, S3 may leave column) + clamped X_r + unimodal f.
  treeNT_C [0.24,0.45] (fuzzy slack intervals): 1363363 nodes CLOSED, TREE VERIFIED (check_NT_C.log).
  treeNT_D [0.45,0.65] (fuzzy): FAILED at 6e6-node budget (fuzzy obstacles), stuck near th=0.628.
  FLOAT with explicit slacks: max slack <= -0.057 on [28.6,36.7] deg -> relaxation infeasible; fuzziness is the problem.
  Running: SLACKDIMS=1 (tau_1..3 as tree dims, cert S) on [0.45,0.55] (treeNT_D7a) and [0.55,0.65] (treeNT_D7b), MAXN 1.4e7.
- apply_nt_ext_tex.py FULL|PARTIAL prepared (dry-run OK).

## FINAL (00:56, 26.09.)
- Non-tight small-angle: treeNT_C [0.24,0.45] closed+verified; window (0.45,0.65) rad NOT closed:
  fuzzy tree treeNT_D stopped at 6e6 nodes, SLACKDIMS trees treeNT_D7a/b stopped at 1.4e7 nodes each (budget);
  FLOAT max-slack over pose+slacks <= -0.057 in the window (stuck boxes: -0.149, -0.062) -> VERMUTUNG closes
  (needs union-of-obstacles certificate or more budget).
- tex patched PARTIAL (apply_nt_ext_tex.py PARTIAL): Theorem nontight for th notin (0.45,0.65) rad.
- LaTeX TeX pass OK (9 pages, no undefined refs; PDF step blocked offline).
## Final status of claims
- Thm main (chain-tight E1 type, all th): L >= U, equality only E1 family; no config with th in [0.24 rad, th0). VERIFIZIERT-EXAKT.
- Thm nontight (chain order only; th notin (0.45,0.65) rad): L >= U. VERIFIZIERT-EXAKT.
- Thm Burns word: L >= L_B (quintic). BEWIESEN.
- Pocket = E1 closing condition (Res_w = -16 t^2 (t-1)^4 (t+1)^4 PT). VERIFIZIERT-EXAKT.
## Open / next
- close window (0.45,0.65) for non-tight (union certificates); frame tilts (LOCAL-E1); other ring words; forcing the type.
- 00:55 final checker (chunked) re-verified trees A,B3,C,D,NT_A,NT_B,NT_C: all TREE VERIFIED exit 0 (runs/final_check_*.log).
