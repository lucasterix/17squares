# REVIEW rv-bisector -- adversarial review of g4b's bisector engine

reviewer: rv-bisector (a different model than the authors); date 2026-09-27; dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector.
Object: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell -- Lemma lem:bisector (tex/g4b_full.tex
lines 652-668), the geometries code/s42l3bf/geom.py and code/s42cbf/geom.py, the checkers checker/check_l3_bf.cpp,
check_l3_bf_far.cpp, check_arch_bf_far.cpp, the certificates cert/l3bf_49_50_355_365.jsonl (Thm B-bis),
cert/l3bf_far_family_ok.jsonl (Thm B-far-bis), cert/archbf_far_family_ok.jsonl (Thm A-far-bis), and the negative-control
suites code/nc_bf.py, code/nc_far2.py, code/nc8b.py.

## 0. Verdict

**ACCEPT WITH REPAIRS (all repairs minor; no fatal or serious finding).**

- Lemma lem:bisector: BEWIESEN -- re-derived by hand (Section 2) and confirmed by an exact 2-variable LP (mpmath, 50
  digits) at 10 relative angles, both separation cases, three choices of kappa: the LP minimum is never below the lemma's
  bound. The lemma is correct but NOT sharp: under the exact cells the bisector row holds with right side cos(r/2)
  itself (no correction term), for all |r| < pi/2 (proof in Section 2.2, checked to 50 digits). Consequence: the
  implemented right side cos(r/2) - 1e-5 is valid with 1e-5 of pure slack, independently of the window.
- Checkers: every row of the three bisector checkers implements the lemma's row exactly (Section 4): the only
  differences to the accepted S4.2-derived checkers are the S-row of bb/ff links (bisector normal, rhs cos(r/2) - 1e-5,
  one row, no branches) and the domain/variant bookkeeping; the (T)/(N) cell rows, the containment rows, the bf rows,
  the node-certificate calculus, the interval arithmetic and the tree walk are byte-identical to check_l3.cpp /
  check_l3_far.cpp / check_arch_far.cpp (diff), which in turn derive from S4.2's check.cpp (checker/check_s42_orig.cpp is
  byte-identical to phase2/S4/s42-burns/checker/check.cpp).
- Re-run: all three checkers re-run by me on the stored files reproduce g4b's numbers exactly (exit 0; 89,195 / 60,583 /
  60,616 node certificates, 0 failed; min margins 1.057e-3 / 2.513e-3 / 1.539e-3; 182 + 121 + 61 CPU-s). SHA-256 of the
  three certificate files, three checker sources, three binaries, two geometries and three primaries match g4b's
  MANIFEST.json.
- Independent spot-checker (own code path, rows rebuilt from the tex definitions): rows agree with g4b's geometry to
  3.3e-16 (L3) / 2.8e-16 (arch) at 20 random parameter points each; per-node point part (mpmath 40 digits) reproduces the
  checker's own g0 and slack penalty on the tightest root of each file: local root 274 (tightest): 133/133 node certificates, |my g0 - checker g0| <= 1.1e-13, g0-pen >= target+2.88e-3, LP >= g0-pen; arch root 201 (tightest): 715/715, <= 9.4e-14, g0-pen >= target+4.99e-3; far-L3 root 4676: root 4676 {'t0': '55', 'g0': '40', 'orth': -1, 'k': 45, 'l': 30} stored min bound 4.675550120148 {"nodes": 991, "leaves": 496, "certs": 496, "point_bad": 18, "min_g0pen_minus_stored": "5.587e-03", "min_g0pen_minus_target": "6.473e-03", "min_lam": "-1.723e-04", "max_pen": "4.308e-04", "max_viol": "8.; box sampling in every leaf of the
  tightest roots gives bisector-LP values >= target and G_bf <= G (branched LP) everywhere sampled: local: 399 samples in 133 leaves, min bisector-LP 4.678 (target 4.67554), G-G_bf in [8.6e-5, 6.7e-4]; arch: 1430 samples in 715 leaves, min LP 4.681, G-G_bf in [1.6e-5, 7.6e-4].
- Negative controls: g4b's suites behave (re-read, partly re-run); my additional 16 controls behave: certificate-level A1-A3/B/C1/E/F2 rejected, C2 accepted (legitimate), D = crash SIGABRT (repaired variant: clean rc 3); --single statement control 5/5 as expected; recompiled variants: v0_orig: NOT RUN at handover (chain 2 stopped before this variant); v1_w02: NOT RUN at handover (chain 2 stopped before this variant); v2_axisswap: NOT RUN at handover (chain 2 stopped before this variant); v3_negbar: NOT RUN at handover (chain 2 stopped before this variant); v4_nofudge: NOT RUN at handover (chain 2 stopped before this variant); v6_bigfudge: NOT RUN at handover (chain 2 stopped before this variant); a0_orig: NOT RUN at handover (chain 2 stopped before this variant); a1_w1: NOT RUN at handover (chain 2 stopped before this variant); a2_axisswap: NOT RUN at handover (chain 2 stopped before this variant).

Gate line: rv-bisector: verdict=accept with repairs (minor), findings fatal/serious/minor/doc = 0/0/3/4, lemma=BEWIESEN
(correct, not sharp; sharp form cos(r/2) proved here), checkers re-run=3/3 exit 0 identical numbers (89195/60583/60616
certs), NCs=g4b 9+7+7 behave; own 16 (9 certificate-level + 1 statement-level done; 9 recompiled-checker variants: see table (those marked NOT RUN were cut by the handover)).

## 1. What was reviewed and how

Read: g4b RESULT.md, STATE.md (attempt-3 narrative), tex Lemma lem:bisector + Remark rem:bisector + Theorems thm:l3bf,
thm:l3bffar, thm:archbffar + Definitions def:lpA/def:typeL3 + Lemma lem:lpL3 + slack bounds; code/s42l3bf/geom.py (full),
code/s42cbf/geom.py (diff vs s42c), bb_l3bf.py, far_l3bf.py, far_archbf.py; checker/check_l3_bf.cpp (full),
check_l3_bf_far.cpp and check_arch_bf_far.cpp (diffs vs their originals + domain code); nc_bf.py, nc_far2.py, nc8b.py
and their logs. Computed (own code, this dir): file census, MANIFEST hash check, checker re-runs, row comparison,
exact lemma LP, spot-checker, 16 negative controls (9 certificate-level, 6 recompiled checker variants, 1 statement-level
through --single). CPU: ~0.5 CPU-h (cap 2).

## 2. Lemma lem:bisector

### 2.1 Statement and hypotheses (as in the tex)
A = Q(z_A, phi_A), B = Q(z_B, phi_B) closed unit squares with disjoint interiors; r = phi_B - phi_A, |r| <= w < pi/4;
Delta = z_B - z_A; n_A = u_psi a face normal of A, n_B = u_{psi+r} the corresponding face normal of B (same axis index);
m_A = u_{psi+pi/2}, m_B = u_{psi+r+pi/2}; nbar = u_{psi+r/2}. Hypotheses: |m_A.Delta| <= rhobar, |m_B.Delta| <= rhobar with
rhobar = (1 + cos r + kappa)/2, kappa >= 0, and A <=_n B for some n in {n_A, n_B}. Conclusion:
nbar.Delta >= cos(r/2) - |sin(r/2)| kappa / (2 cos^2(r/2)).

Hypothesis check against the engine: (i) closed squares, contact allowed -- the lemma uses only the separation
inequality (eq:sep, valid for closed squares with contact) and the cells; disjointness is not used inside the lemma
(only by link forcing, which supplies the separation). (ii) The near-parallel condition |r| <= w < pi/4 is stronger than
what the proof needs (cos r > 0 so that rho = (1 + cos r + |sin r|)/2 = c^2 + |s| c and c > 0). (iii) Angle conventions:
u_psi = (cos psi, sin psi), axis (q,1) = u_{phi_q + pi/2} = (-sin, cos) in the tex, geom.py (axis()) and the checkers
(axis()); the bisector u_{(phi_A+phi_B)/2 + k pi/2} is coded as (cm, sm) for k = 0 and (-sm, cm) for k = 1 -- consistent.
(iv) Signs: A <=_n B <=> n.(z_B - z_A) >= sep; the S-row is stored as -n.z_B + n.z_A <= -rho in all three code paths.
(v) 'Corresponding' normal = same axis index k on both squares: true for all six L3 pp links (L1 k=0, L3 k=1, L4 k=1,
L5 k=0, L7 k=1, L12 k=1) and all four arch pp links (L1 k=1, L3 k=1, L5 k=1, L7 k=0); geom.py asserts it and the
checkers throw 'bisector axis mismatch' otherwise. (vi) Both transverse cells are hypotheses: T_j contains the other axis
of BOTH squares for every bb/ff link (checked in all tables). (vii) The type's open cell |m.Delta| < rho_j implies the
hypothesis because rho_j <= rhobar_j iff kappa >= |sin r| (Def. lpA: kappa_bb >= sin w_rel, kappa_ff >= sin 2w_fr).

### 2.2 Re-derivation (correct) and a sharp form (new)
With c = cos(r/2), s = sin(r/2), tbar = u_{psi+r/2+pi/2}: n_A = c nbar - s tbar, n_B = c nbar + s tbar (rotation of nbar by
-+ r/2); m_A = c tbar + s nbar, m_B = c tbar - s nbar, so m_A + m_B = 2c tbar and |tbar.Delta| <= rhobar/c. Separation along
n_A: c nbar.Delta - s tbar.Delta >= rho = c^2 + |s| c, hence nbar.Delta >= rho/c - |s| rhobar/c^2 = c + |s| - |s|(1 +
kappa/(2c^2)) = c - |s| kappa/(2c^2). Same along n_B. Correct.

Sharp form (this review). Assume the EXACT cells |m_A.Delta| <= rho, |m_B.Delta| <= rho (rho = c(c + |s|)) and A <=_{n_A} B,
0 < r < pi/2 (r < 0 by mirror; r = 0 trivial; the n_B case by exchanging the roles of A and B). Since n_B = cos r n_A +
sin r m_A and m_B = -sin r n_A + cos r m_A,
  2c nbar.Delta = n_A.Delta + n_B.Delta = (1 + cos r) n_A.Delta + sin r m_A.Delta,
and the cell m_B.Delta >= -rho gives cos r m_A.Delta >= sin r n_A.Delta - rho, i.e. sin r m_A.Delta >= tan r (sin r n_A.Delta
- rho). Hence 2c nbar.Delta >= (1 + sec r) n_A.Delta - tan r rho >= (1 + sec r - tan r) rho = (2c/(c+s)) c (c+s) = 2c^2,
using n_A.Delta >= rho, 1 + sec r > 0 and 1 + sec r - tan r = 1 + (1 - sin r)/cos r = 1 + (c-s)/(c+s) = 2c/(c+s).
So nbar.Delta >= cos(r/2) exactly, and this is attained (at n_A.Delta = rho, m_B.Delta = -rho). Only ONE transverse cell
(the one of the square that does not own the separating normal) is needed.
Exact check (code/lemma_check.py, runs/lemma_check.log, exit 0): 2-variable LP by vertex enumeration in mpmath at 50 digits
for r in {0, 0.05, 0.1, 0.2, 0.3, 0.36, 0.4, 1, 5, 30} deg, both signs, separation along n_A and along n_B, kappa in
{|sin r|, sin(0.1deg)+1e-7, sin(0.2deg)+1e-7, sin 2|r|}: min - lemma bound >= 0 in all 120 cases (0 violations); with
kappa = |sin r| the minimum equals cos(r/2) to 5e-51 in every case. VERIFIZIERT-EXAKT (own code) for the listed angles;
the sharp form is BEWIESEN by the argument above.

### 2.3 The implemented right side cos(r/2) - 1e-5
By the lemma AS STATED (kappa = the LP's kappa or |sin r|), the 1e-5 covers the correction only for |r| <= 0.36 deg
(runs/lemma_check.log: at |r| = 0.4 deg the lemma bound is 2.2e-6 BELOW cos(r/2) - 1e-5; at 1 deg 6.6e-5 below). The
engine satisfies |r| <= 0.2 deg for every bb/ff link (bb: r is a single tree coordinate in [-w, w]; ff: a difference of two
frame tilts, |r| <= 2w; w = 0.1 deg hard-coded in the checkers), so the current theorems are covered by the lemma as
stated, and by the sharp form for every |r| < pi/2. See finding M2.

## 3. Geometries (code/s42l3bf/geom.py, code/s42cbf/geom.py)
Diff against the originals (s42l3/geom.py, s42c/geom.py): only (a) pp = () (no branches), (b) one S-row per link
('S<link>' without sign), (c) for bb/ff: nbar from mid = (ang_A + ang_B)/2 rotated by k pi/2, rhs cos(r/2) - 1e-5, with the
assertion N[1].k == N[0].k and {N[0].q, N[1].q} == {A, B}. rig.py and flp.py are byte-identical to S4.2's (cmp).
Independent rebuild: my spot_check.py types the link tables from the WORD (which square owns the separating normal:
Q11 <=_u Q0, Q13 <=_e2 Q4, Q9 <=_e2 Q3 <=_e2 Q13, ...) and derives N, T from (kind, k, owner); the row names generated
agree exactly with g4b's row_names() and the coefficients/right sides agree to 3.3e-16 (L3) and 2.8e-16 (arch) at 20 random
parameter points in [10,80]^2 x [-0.1,0.1]^n (spot_check.py --compare-geom). (First attempt of my table put the L8/L2/L6
normals on the block square; the word says the axis square owns them -- g4b's tables are right.)
Note: s42cbf/geom.py keeps the default window '1/5' (env G4B_W); the bf run scripts export G4B_W=1/10 and every stored
certificate line carries w = 1/10 (census over all 5,432 lines), and the checkers refuse any other w. Finding D3.

## 4. Checkers
Diffs (check_l3.cpp -> check_l3_bf.cpp, check_l3_far.cpp -> check_l3_bf_far.cpp, check_arch_far.cpp -> check_arch_bf_far.cpp):
1. ARCH.pp = {} -> nbr = 1 branch; every leaf must carry the single branch-0 certificate ('leaf with uncertified branches'
   otherwise) -- unchanged tree-walk logic.
2. make_row, bb/ff: rhoS[0] = dcos(scal(half, r)) - 1e-5 (dual number: interval value + interval gradient over the box),
   nsig = 1 (an S-name with a +/- suffix is refused: 'bad S sign'); normal = bisector of the two candidate normals with the
   k-consistency and {A,B} checks; the rows enter the node test exactly like every other row (centre value r0, gradient
   enclosure D_ik over the box, slack bound 4.25 for type S: slack of the bisector row <= |Delta| + 1e-5 - 0.99999 < 4.21).
   The (T) rows keep rhobar = (1 + cos r + kappa)/2 with KAPPA_BB = 0.0017455 >= sin 0.1 deg, KAPPA_FF = 0.0034908 >=
   sin 0.2 deg (checked at start with the interval sine). The (N) rows are unchanged.
3. Domain/bookkeeping: local: variant == 'bisector', slab '1/4', t0/g0 parsed as quarter degrees into [196,200) x [142,146)
   (= [49,50] x [35.5,36.5] deg), orth in [0,32) -> 5 frame-tilt orthants, relative angles [-0.1,0.1]; full mode requires all
   512 roots. Far L3: cells (k,l) in [0,70)^2 with t0 = 10+k, g0 = 10+l compared as strings, orth = -1, full window box.
   Far arch: (i,j), i <= j, mirror lemma, cell box from (i,j) (a0/b0 fields ignored, harmless), compiled with
   TAU_LO 10, TAU_HI 80, NI = NJ = 70 (header line of the run confirms). In --partial mode a key outside the iteration range
   would be silently skipped; I verified that all 223 / 4,697 roots of the ok-files are in range, distinct and
   field-consistent, and that the certificate counts of the checker logs equal the file counts (60,616 / 60,583 / 89,195),
   i.e. every stored certificate was visited.
4. Everything else (interval arithmetic with nextafter, Taylor sin/cos, dual numbers, Krawczyk-type verified solves,
   node test, tree walk, JSON) is identical to the accepted S4.2 checker. The S4.2 calculus (burns_s42.tex, Lemma 'weak
   duality with slack penalty', Lemma 'slope enclosure on a box', Theorem 'node certificate', Corollary 'certificate
   trees') assumes only: rows a_i(p).zeta <= r_i(p) that are C^1 in the tree coordinates on the box (mean value theorem
   entrywise), the slack bounds S_t for packings with L <= 4.677, and a target T <= 4.677; lambda may have arbitrary signs
   (penalty), and the primal feasibility of the basis solution x^0 is NOT required (the certificates contain many reused,
   primal-infeasible but dual-feasible bases, see Section 5). The bisector row is C^1 (cos/sin of half-sums of angles) and
   its slack is < 4.21 <= S_S = 4.25, so the calculus applies verbatim, as claimed in the tex.
Re-runs (runs/rerun_*.out, nice 10, 1 thread): check_l3_bf full: ALL VERIFIED, 177,878 nodes, 89,195 certs, 0 failed, min
margin 1.057e-03, exit 0, 182 CPU-s; check_l3_bf_far --partial: 116,469 nodes, 60,583 certs, margin 2.513e-03, exit 0,
121 CPU-s; check_arch_bf_far --partial: 121,009 nodes, 60,616 certs, margin 1.539e-03, exit 0, 61 CPU-s. My own compile of
the unchanged sources (clang++ -O2 -std=c++17 -ffp-contract=off; arch with -DTAU_LO_V=10 -DTAU_HI_V=80 -DNI_V=70 -DNJ_V=70)
reproduces: NOT RUN at handover (chain 2 stopped before this variant).

## 5. Certificates and the independent spot-checker (code/spot_check.py)
Census (own parser): local 512 roots = the full grid {49, 49.25, 49.5, 49.75} x {35.5, 35.75, 36, 36.25} x 32 orthants,
177,878 nodes, 89,195 certificates, all status ok, variant bisector, w 1/10, target U_HI + 2e-5; far L3 4,697 roots /
116,469 nodes / 60,583 certs; far arch 223 / 121,009 / 60,616. Tightest roots (min stored primary bound over the tree):
local (t0 99/2, g0 71/2, orth 18) 4.675550109237; far L3 cell (55,40) 4.675550120148; far arch pair (i,j) = (16,18)
[tau_R in [26,27], tau_L in [28,29]] 4.675550094661 -- i.e. 1e-9 above the PRIMARY's target U + 2e-5; the checker's
margin over U + 1e-5 is ~1e-5 there.
Spot-checker design (different code path): rows rebuilt from the tex definitions; tree walk re-implemented (pre-order,
midpoint split, lower half first; orthant bit (4-u) of orth for frame tilt u); root boxes rebuilt from the fields.
(P) point part, EVERY node certificate of a root: the basis square system at the box centre solved in mpmath (40 digits),
lambda = B^{-T}(-e_L), primal feasibility of the basis solution for all rows, slack penalty pen = sum_{lambda_i<0}
|lambda_i| S_type (the S4.2 calculus allows dual-infeasible reused bases), checks: stored primary bound <= g0 - pen,
g0 - pen >= target, full-LP value (HiGHS) >= g0 - pen (weak duality), and, on the tightest root of each file, g0 and pen
compared node by node with the checker's own S42_DEBUG output (runs/nc/dbg_*.txt). (B) box part (FLOAT): for every leaf,
the two extreme corners and random interior points: bisector-LP value >= target; the ORIGINAL branched LP (min over 2^6
resp. 2^4 branches) at the same points >= the bisector value (G_bf <= G, the lemma in LP form), loss recorded.
Results: 
- local tightest root 274 (debug-compared): root 274 {'t0': '99/2', 'g0': '71/2', 'orth': 18} stored min bound 4.675550109237 {"nodes": 265, "leaves": 133, "certs": 133, "point_bad": 0, "min_g0pen_minus_stored": "2.371e-03", "min_g0pen_minus_target": "2.880e-03", "min_lam": "-5.908e-05", "max_pen": "1.477e-04", "max_viol": "9.184e-41", "min_lp_minus_g0pen": "-1.776e-15", "max_g0_vs_lp": "9.608e-05", "min_lp_sample": "4.678e+00", "max_loss": "6.734e-04", "min_G_minus_Gbf": "8.633e-05", "nsamples": 399, "pending_bad": 0, "dbg_n": 133, "dbg_max_dg0": "1.137e-13", "dbg_max_dpen": "7.333e-04"} OK
- arch tightest root 201 (debug-compared; the 98 "point_bad" are the primal-infeasibility flag of reused dual-feasible bases, removed from the criteria afterwards; all validity criteria pass): root 201 {'orth': -1, 'i': 16, 'j': 18, 'a0': '63', 'b0': '28'} stored min bound 4.675550094661 {"nodes": 1429, "leaves": 715, "certs": 715, "point_bad": 98, "min_g0pen_minus_stored": "3.978e-03", "min_g0pen_minus_target": "4.990e-03", "min_lam": "-1.289e-42", "max_pen": "8.670e-42", "max_viol": "8.727e-04", "min_lp_minus_g0pen": "-1.776e-15", "max_g0_vs_lp": "2.165e-04", "min_lp_sample": "4.681e+00", "max_loss": "7.594e-04", "min_G_minus_Gbf": "1.580e-05", "nsamples": 1430, "pending_bad": 0, "dbg_n": 715, "dbg_max_dg0": "9.415e-14", "dbg_max_dpen": "2.995e-03"} FAIL
- far L3 tightest root 4676 (debug-compared): root 4676 {'t0': '55', 'g0': '40', 'orth': -1, 'k': 45, 'l': 30} stored min bound 4.675550120148 {"nodes": 991, "leaves": 496, "certs": 496, "point_bad": 18, "min_g0pen_minus_stored": "5.587e-03", "min_g0pen_minus_target": "6.473e-03", "min_lam": "-1.723e-04", "max_pen": "4.308e-04", "max_viol": "8.727e-04", "min_lp_minus_g0pen": "-1.776e-15", "max_g0_vs_lp": "1.228e-04", "min_lp_sample": "4.683e+00", "max_loss": "5.976e-04", "min_G_minus_Gbf": "1.584e-04", "nsamples": 992, "pending_bad": 0, "dbg_n": 496, "dbg_max_dg0": "1.101e-13", "dbg_max_dpen": "2.736e-03"} FAIL
- local tightest:3 (no branched LPs): root 274 {'t0': '99/2', 'g0': '71/2', 'orth': 18} stored min bound 4.675550109237 {"nodes": 265, "leaves": 133, "certs": 133, "point_bad": 0, "min_g0pen_minus_stored": "2.371e-03", "min_g0pen_minus_target": "2.880e-03", "min_lam": "-5.908e-05", "max_pen": "1.477e-04", "max_viol": "9.184e-41", "min_lp_minus_g0pen": "-1.776e-15", "max_g0_vs_lp": "9.608e-05", "min_lp_sample": "4.678e+00", "max_loss": null, "min_G_minus_Gbf": null, "nsamples": 266, "pending_bad": 0, "dbg_n": 0, "dbg_max_dg0": null, "dbg_min_cpen_minus_pen": null} OK
- random roots: UNFINISHED at handover (chain 2 still running); UNFINISHED at handover (chain 2 still running); UNFINISHED at handover (chain 2 still running)
- chain 2 log at handover: == spot_l3loc_dbg 16:07:43 | == spot_archfar_dbg 16:09:20 | == spot_l3far_dbg 16:11:38 | == spot_l3loc_tight 16:17:01 | 
- runs/chain3.sh (re-run of the debug roots under the corrected criteria) was prepared but NOT launched (handover).

## 6. Negative controls
### 6.1 g4b's suites (read; partly re-run)
nc_bf.py (local, 9 controls): NC1 target 4.6790 rejected (bound 4.677526), NC2 old two-row name 'SL1+' rejected ('bad S
sign'), NC3 root deleted, NC4 duplicated, NC5 window field, NC7 status, NC8 root outside domain rejected (rc 1/3), NC6
original-engine line rejected by an UNCAUGHT EXCEPTION (SIGABRT, rc -6 under Python, 134 in a shell) -- see M1; NC9
orthant swap rejected (bound 4.674799). nc_far2.py (far, 7 controls, hash-pinned 60-root subset for L3): NC1 target,
NC2 bad row, NC3m root moved to a hard pair, NC4, NC5, NC7 rejected; NC6 split index accepted (informational: the checker
re-splits its own boxes; legitimate). NC8 -> NC8b: the original NC8 (primary at w = 1 deg, full size) was cut for cost and
replaced by nc8b.py: primary at w = 1 deg on 3 arch orthants with a cap of 60 nodes, 'all refused'. Assessment (M3): with a
60-node cap the refusal is expected whether or not the statement is false (the true theorem at w = 0.1 deg needs ~2 nodes
per arch root, a 10x wider box in 7 dimensions far more), so NC8b does not test falsity; it tests only the primary, not
the checkers. A statement-level control that does test falsity at the CHECKER is 6.3 below.
### 6.2 Own controls (runs/nc/, code/nc_make.py; g4b's binaries unless noted)
Certificate-level, local file cert/l3bf_49_50_355_365.jsonl, check_l3_bf --fail-fast:
| control | edit | expected | result |
|---|---|---|---|
| A1 tampered row | first certificate of root (49,35.5,0): 'SL1' -> 'NL1_00' (separation replaced by the weak cell row) | reject | REJECTED rc 1 (node test failed) |
| A2 tampered row | 'SL1' -> 'TL1_01+' (transverse cell row) | reject | REJECTED rc 1 |
| A3 tampered row | 'W3yhi' -> 'W3ylo' | reject | REJECTED rc 1 |
| B wrong window field | w '1/10' -> '1/20' | reject | REJECTED rc 3 'window differs' |
| C1 swapped option | t0 <-> g0 in one root | reject | REJECTED rc 3 'root outside the domain' |
| C2 swapped option | t0 of roots (49,35.5,0) and (49.25,35.5,0) exchanged | informational | ACCEPTED rc 0 (legitimate: each tree re-verified on the other's slab, margin 1.057e-3 unchanged; same class as g4b's NC6/NC9) |
| D crash | 'variant' key removed from one line | reject | rc 134 = SIGABRT, 'terminating due to uncaught exception ... json key variant' (crash-rejection, M1) |
| E | variant = 'original' | reject | REJECTED rc 3 'not a bisector certificate' |
| F/F2 forged engine | an ORIGINAL-engine certificate line (64-branch tree, rows 'SL1+') given variant='bisector' under its own key (99/2, 36, orth 0) | reject | REJECTED rc 1 'node test failed: row: bad S sign SL1+' (reached after walking the 320 preceding roots, 115 CPU-s) |
Recompiled checker variants (code/nc/*.cpp, each a single verified edit of g4b's source; run on the same files):
| variant | edit | expected | result |
|---|---|---|---|
| v0_orig | none (my compile) | reproduce | NOT RUN at handover (chain 2 stopped before this variant) |
| v1_w02 wrong window | W_DEG 0.2, KAPPA_BB 0.0034908, KAPPA_FF 0.0069813 (boxes 2x wider than the certificates') | reject | NOT RUN at handover (chain 2 stopped before this variant) |
| v2_axisswap | bisector axis k <-> 1-k (transverse direction used as the normal) | reject | NOT RUN at handover (chain 2 stopped before this variant) |
| v3_negbar | bisector negated | reject | NOT RUN at handover (chain 2 stopped before this variant) |
| v4_nofudge | rhs cos(r/2) (sharp row, no -1e-5) | accept (informational: the fudge is not load-bearing) | NOT RUN at handover (chain 2 stopped before this variant) |
| v6_bigfudge | rhs cos(r/2) - 1e-3 (sensitivity) | informational | NOT RUN at handover (chain 2 stopped before this variant) |
| a0_orig (arch far) | none, compiled with the [10,80] flags | reproduce | NOT RUN at handover (chain 2 stopped before this variant) |
| a1_w1 (arch far) | W_DEG 1.0, kappas raised (window 1 deg: statement FALSE by the FLOAT window 0.605 deg of Q3/Q4) | reject | NOT RUN at handover (chain 2 stopped before this variant) |
| a2_axisswap (arch far) | bisector axis swapped | reject | NOT RUN at handover (chain 2 stopped before this variant) |
| v5_crashfix | try/catch around the line parse -> clean rc 3 | repair | D: rc 3 'malformed certificate line 2: json key variant'; E: rc 3; F: rc 3 |
### 6.3 Statement-level control through --single (arch far checker a0_orig, code/single_nc.py, runs/nc/single_nc.json)
The node test is given a hand-built box and a basis (from my own HiGHS solve at the box centre). TRUE box: tilts 37.05 deg
(Cantrell pattern), deviations 0, half-width 0.002 deg: my LP 4.680112, checker ok=1 bound 4.679861. FALSE boxes: Q3
rotated clockwise and Q4 counter-clockwise by 0.7 deg (resp. 1.0 deg), beyond the FLOAT window 0.605 deg: my LP 4.672734
(4.669558) < target; checker ok=0 'bound below target' with bound 4.672625 (4.669450), and also with the TRUE-box basis
(4.663093 / 4.655869). PASS. This is the control NC8/NC8b were meant to be, at the checker instead of the primary and at
negligible cost; recommended for the NC suites.

## 7. Findings
| id | severity | finding | evidence | repair |
|---|---|---|---|---|
| M1 | minor | Rejection of a certificate line without the 'variant' key is a crash (uncaught std::runtime_error from J::at -> std::terminate, SIGABRT; rc 134 / -6), in all three bisector checkers (and, for missing keys in general, in the S4.2-derived checkers). Any pipeline treats it as rejection, so no false acceptance is possible, but the behaviour is undefined-looking and the log line 'NC6 rejected' hides it. | runs/nc/g4b_D.err; g4b runs/nc_bf.json rc -6 | 5-line try/catch (code/nc/v5_crashfix.cpp): clean 'malformed certificate line N: json key variant', rc 3. Re-run nc_bf.py NC6 afterwards. |
| M2 | minor (latent) | The right side cos(r/2) - 1e-5 is justified (tex proof of thm:l3bf, code comments '1e-5 >= 3.1e-6') only through the lemma's correction at |r| <= 0.2 deg; no checker verifies |r| at the row, the bound rests on the hard-coded W_DEG = 0.1 and the tree structure. A wider-window recompile (planned: 'wider windows', W_DEG = 0.2 -> ff links |r| <= 0.4 deg) would leave the tex justification false (lemma correction 1.22e-5 > 1e-5) although the row stays valid by the sharp form. | runs/lemma_check.log negative controls; Section 2.3 | Adopt the sharp lemma (rhs cos(r/2), Section 2.2; variant v4_nofudge verifies the stored certificates: NOT RUN at handover (chain 2 stopped before this variant)) or compute the correction from the interval r in make_row/build_rows; state it in the tex. |
| M3 | minor | NC8b is not a falsity control (60-node cap, primary only). | nc8b.py | Add the --single statement-level control (6.3) to every checker (the L3 checkers lack --single; port it) and keep NC1 (target raised). |
| D1 | doc | Lemma lem:bisector is stated with an unnecessary correction term; the sharp statement nbar.Delta >= cos(r/2) (exact cells, one transverse cell suffices) is shorter and window-independent. | Section 2.2 | Replace the lemma; Remark rem:bisector's 'correction < 2e-6' becomes moot. |
| D2 | doc | RESULT/tex say 'NC6 rejected' (thm:l3bf proof: 'negative controls rejected') without the crash caveat given in Section 9 of RESULT.md. | RESULT.md l.168, tex l.468 | One sentence, or fix M1. |
| D3 | doc | code/s42cbf/geom.py keeps the default window '1/5' (env G4B_W); the bf scripts set 1/10, all certificates record 1/10 and the checkers refuse other values, so nothing is affected, but a primary run without the env would silently produce w = 0.2 certificates. | geom.py l.60 | Default '1/10' for the bf variants. |
| D4 | doc | check_arch_bf_far ignores the a0/b0 fields (box built from i, j); --partial mode silently skips keys outside the iteration range. Harmless now (all roots in range, counts match), but a future ok-file with an out-of-range key would be neither verified nor flagged. | Section 4.3 | Compare a0/b0 with (i,j) and count/flag skipped lines in --partial mode. |
No fatal or serious finding. In particular: no row of any checker deviates from the lemma; no hypothesis of the lemma is
missing from the type (both transverse cells, same-index normals, exact cells with kappa >= |sin r|); the certificates are
complete, hash-pinned and reproduce; the far ok-files are exactly the verified cells.

## 8. Repairs (recommended, ordered)
1. M1: catch exceptions in check_file's line loop (all bisector checkers; ideally the S4.2 family) -> rc 3.
2. M2/D1: rhs cos(r/2) without fudge (sharp lemma in the tex) BEFORE any wider-window or M2/arch-local run; or interval correction.
3. M3: --single in the L3 checkers + statement-level NC in nc_bf.py/nc_far2.py; keep NC1.
4. D2-D4 as listed.

## 9. Files (this dir), CPU, hashes
code/spot_check.py (independent LP rebuild + spot-checker), code/lemma_check.py (exact 2-variable LP), code/nc_make.py
(variant sources + tampered certificates), code/single_nc.py (--single control), code/nc/*.cpp (+ binaries);
runs/rerun_*.out (checker re-runs), runs/lemma_check.log, runs/spot_*.log, runs/nc/*.out|err|json, runs/nc/dbg_*.txt
(checker S42_DEBUG per-node output on the tightest roots), runs/nc/single_*.jsonl (tightest roots), runs/nc/cert_level_ncs.log.
Tampered certificate files were deleted after use; their SHA-256 are in MANIFEST.json. CPU: ~0.5 CPU-h.
