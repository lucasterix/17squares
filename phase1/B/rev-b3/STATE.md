# rev-b3-pocket STATE (adversarial referee of b3-max-tilt)
Start: 2026-09-26 00:55 CEST, budget 90 min (deadline ~02:25).
## Done
- (starting) directory created
## Next
- read pocket_theorem.tex, model.py, pocket_bnb.py, check_tree.py
## 01:05 read tex, pocket_bnb.py, check_tree.py, tree headers
- tree domains/rloc/flags consistent with tex (A [32deg,0.75], B3 [0.75,0.8761], C [0.24,0.40], D [0.40,32deg], NT_A/B/C). No G leaves in C/D.
- FINDING-1 (candidate): check_tree.py verify_w computes W1 from the CHAIN-TIGHT closed forms g2=2t^2/(1-t^2), g3=t(t+1)^2/(1+t^2)
  regardless of mode. In NONTIGHT (L=U), EXT (clamped Xr), YQGEN (general Yq) modes the relaxation's W1 is LARGER
  (dW1/dL>0) -> checker checks a weaker inequality -> not an independent re-verification of W-leaves of NT_A/B/C (and C/D if clamping active).
- checker reads domain, rloc, mode flags from the tree JSON (no independent pinning).
## Next: E1 membership check (own code), W-leaf re-verification with correct W1, own relaxation margin search.
## 01:15
- code/rev_common.py (PT root isolation, Sturm count 1 in (3/8,1/2] re-checked with sympy), code/rev_wcheck.py (own arb, mode-correct W1).
- W-leaf re-verification with MODE-CORRECT W1 (runs/wcheck_*.log): ALL W leaves pass in C, D, B3, NT_A, NT_B, NT_C (exit 0).
  Leaves whose checker-side W1<0 relied on the tight closed form (not mode-correct): D 702/954, C 635/825, NT_A 4143/15248,
  NT_B 11414/184734, NT_C 2065/6229 -> all rescued by W2<0 or correct W1. => FINDING-1 = checker defect (minor), no invalid leaf.
- code/rev_relax_search.py: own FLOAT relaxation; E1 pose margin 0 (O1,O15,O10,H8 tight; H3 gap 0.0395; band 0.727/1.067) matches b3.
## 01:25
- rev_e1_membership.py (own clipping, 60 digits): E1 satisfies ALL hypotheses (F),(B),(C),(S),(P) (runs/e1_membership.log);
  equalities to 1e-60; slacks y15-5/2=0.113, band 0.727/1.067, P7b[3]=0.0406. Class non-vacuous (FLOAT-hochpraezise).
- running: rev_relax_search.py tight (runs/relax_search_tight.log), rev_sample_leaves.py on A,B3,C,D (runs/sample_*.log)
## 01:15 (clock)
- rev_exact.py (own sympy from scratch): g2, g3 identities, deg N1=(5,2), N2=(4,4), Res_w = -16 t^2 (t-1)^4 (t+1)^4 PT EXACT; diagonal poly exact. -> Prop exact VERIFIZIERT-EXAKT (independent).
- rev_pt_roots.py: PT real roots -0.652, t0=0.46838, 0.6015 (62.05deg), 0.9103 (84.6deg): no other E1-branch closing point below th0; the two above are relaxed-infeasible anyway (FLOAT).
- sampling (own relaxation, FLOAT): tree_B3 20250 pts, tree_A 19752 pts: all certified leaves have margin<0 (W leaves max -8.7e-4). FLAGGED 0.
- relax search tight: max margin < -0.17 for th in [0.24,0.55] so far.
- running: nt_search_window.log (non-tight window 0.45..0.65 at L=U, explicit slacks)
## 01:22
- FINDING-2 (candidate, hidden assumption): hypothesis (B) for S5 is load-bearing. Scope remark in tex ("strut bounds generalise
  because a unit square has width >= 1 in every direction") is WRONG for strut 5: min over angles psi of max_{S5} v.z for S5 in the
  corner {x<=L, y>=2} is attained at psi=0 (axis-parallel): p0 >= -s(L-1)+3c+1/2 = P0 - (1-c)(1-s)  (-0.0834 at E1);
  width-only argument gives P0 - cs (-0.49). First-order: dX_r=+0.108, d(th_min) ~ -lam_R*cos(phi0)*0.108 ~ -2.1 deg (FLOAT estimate).
  -> testing with rev_s5axis.py (relaxation with axis-parallel S5).
- NT window search (own code, explicit ordered slacks, general bounds): max margin -0.154 (0.45), -0.134 (0.48), -0.116 (0.51), -0.100 (0.54) ...
- tight search: max margin -0.175..-0.017 for th in [0.24,0.86].
## 01:16 (clock)
- tight relaxation search DONE (runs/relax_search_tight.log, .json): max margin < 0 for all th in [0.24, th0), = 0 at th0 (E1 pose),
  +1.07e-4 at th0+1e-4: crossing exactly at th0, slope 1.067/rad (FLOAT, independent code) -> supports Thm main.
- NT window search DONE (runs/nt_search_window.log): max margin over pose+ordered slacks: -0.154 (0.45) ... -0.0576 (0.64), -0.054 (0.65).
  Consistent with b3's FLOAT claim (<= -0.057 in window) -> VERMUTUNG has independent FLOAT support; still not proved.
- running: s5axis_relax.log (relaxation with axis-parallel S5), full_nlp_e1.log (NLP baseline from E1)
## 01:20 (clock)
- S5-axis relaxation (runs/s5axis_relax.log): with S5 axis-parallel (P0 lowered by (1-c)(1-s)=0.0834) the relaxed pocket is FEASIBLE
  at th0 (margin +0.0169) and at 49.5 deg (+0.0139) -> the pocket forcing th>=th0 depends on (B) for S5 (FLOAT).
- full NLP (code/rev_full_nlp.py, own SLSQP with separating lines): from E1 -> stays at U (KKT); from E1 with S5 axis-parallel:
  initial overlap 4|5 (gap -0.133), converges to L=4.6776482950 = L_B (Burns basin, angle 50.3681). No config below U. No ALERT.
  => in the full packing the S4-S5 interaction (absent from the relaxation) blocks the naive axis-parallel S5; the scope remark
  "strut bounds generalise because width>=1" is false for S5 and a (B)-free version needs S4/S5 in the relaxation.
## 01:20 (clock)
- TAMPER T3 (runs/tamper_T3_*.json/.log): a 1-leaf tree ['R'] whose JSON rloc = whole domain -> check_tree.py exit 0 "TREE VERIFIED";
  same with true rloc -> exit 1. => checker trusts rloc/domain/mode flags from the JSON; must be pinned. I checked manually: all 7
  certificate trees have domain/rloc/flags matching the tex and local_lemma.py constants (OK).
- validity_lemma float endpoint coverage: last hi == TH_HI exactly for all 4 ranges (no ulp gap).
- running: rerun of b3 local_lemma (tight, NT) + validity_lemma (4 variants) -> runs/rerun_*.log; sampling NT trees -> runs/sample_treeNT_*.log
## 01:22 (clock)
- b3 scripts re-run by referee: local_lemma.py (tight, NONTIGHT=1) exit 0; validity_lemma.py (default, EXT, NT, YQGEN+EXT+NT) exit 0 (runs/rerun_*.log).
- NT_B sampling: 9008 pts x 8 slack patterns, all margins < 0 (W max -5.1e-4). FLAGGED 0.
- launched: code/rev_satcheck.py = THIRD implementation (own arb, own obstacle formulas, R pinned to local_lemma constants,
  domains pinned to tex) on all 7 certificate trees -> runs/satcheck_*.log
## 01:25 (clock)
- THIRD implementation (code/rev_satcheck.py; own arb, own obstacle derivation, vertex-projection SAT, R pinned to local_lemma
  constants, domain pinned to tex): tree_A, tree_C, tree_D, treeNT_A VERIFIED (exit 0). tree_B3: v1 (widest-first split, depth 8)
  left 17 leaves (16 O1 wide in cx; 1 W leaf 3e-5 below th0) -> FLOAT sampling shows O1 overlap >= 0.019 there; v2 (angles-first
  split in E1 branch, depth 12) -> tree_B3 VERIFIED exit 0 (runs/satcheck_tree_B3_v2.log). NT_B (old version) and NT_C running.
- S5-axis relaxation: pocket feasible down to ~48.1 deg (margin +0.006 at 48.5, -0.0014 at 48.0): f(48.1deg)~4.652 < U.
## 01:31 (clock) — all verification runs done
- satcheck (third implementation) VERIFIED all 7 trees: A, C, D, NT_A (v1), B3, NT_B, NT_C (v2 angles-first split) -> runs/satcheck_*.log
- rev_local.py (own forward-mode dual numbers over arb, own formulas): local lemma (M) on 50x50 of N and (V) on 8^4 of R_loc PASS,
  tight and NONTIGHT; W1(E1)=3e-61, W2(E1)=-4e-61 (60 digits) -> runs/rev_local_*.log
- rev_burns_mult.py: f-h identity exact; Res_t(chain, Q) = 272*quintic (b3's 1088*(L-5)*quintic = same with numerator -2tQ); beta_B=50.368118772 deg;
  multipliers FLOAT (own finite differences) = (0.03467,0.43779,0.42942,0.03567), slider share 92.5% -> matches b3.
- s5_psi_scan: min over S5 angle of the strut bound at psi=0; drop exactly (1-c)(1-s)=0.08340; width-only drop cs=0.4918.
## Verdict (draft): accepted-with-repairs (class theorem holds; checker W1 mode-blind + JSON-trust; Scope remark on (B)/S5 false; stale text)
## 01:31 (clock)
- all 7 trees re-verified with FINAL rev_satcheck code (v2 logs: runs/satcheck_*_v2.log; B3, NT_B v2; NT_C v2 original run).
- negative control of own third implementation: all strut bounds lowered by 0.01 (REV_PERTURB=-0.01) on tree_B3 -> FAILED leaves, exit 1 (as required)
  (runs/satcheck_tree_B3_NC_perturb-0.01.log). Unperturbed final code re-run on tree_C -> VERIFIED (sanity after the PERTURB edit).
## 01:36 MANIFEST.json regenerated; final report delivered via StructuredOutput. DONE.
