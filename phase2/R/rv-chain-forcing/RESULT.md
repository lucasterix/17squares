# RESULT — rv-chain-forcing (adversarial review of chain_lemma_v2.tex and forcing_v2.tex)

label: rv-chain-forcing
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-chain-forcing
reviewer: Claude Fable 5.1 (different model from the author), 26 Sep 2026, 20:01-20:38 CEST (37 of 300 min used)
objects: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/tex/chain_lemma_v2.tex,
         /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/tex/forcing_v2.tex
numbering: the task's "Thm 5.4" is chain_lemma_v2 Theorem 4.5 (thm:equality); "forcing theorems 3.4 and 3.7" are
forcing_v2 Theorems 3.4 (thm:posforce) and 3.7 (thm:e1word); "tilted 2-stack" is chain_lemma_v2 Lemma 3.3 (lem:stack).

## gate_report
verdict=accepted (no fatal, no serious; minor repairs), fatal=0, serious=0, minor=3 (+4 cosmetic notes);
numeric soundness: 5800 families (4000 float + 1800 exact-rational; 51 501 squares; 3 555 overlapping float families,
extreme angles, wall snaps, tau in {0,1e-9,1e-6,0.05,0.5,0.999}), 89 428 evaluations of L(c+s) - chain_psi
(70 828 float incl. reflected class, 18 600 exact), violations=0 (float min slack -3.6e-15 = rounding; exact min slack = 0,
attained), agreement with b1's chainlib 3.6e-15, negative controls A-D violate (285/600, 6/600, 202/600, 9/600; exact
113/200), positive control 0/600; adversarial hill-climb (150 restarts x 250 steps, 1846 accepted moves, wall+square snapping): worst excess -2.05e-5 (never > 0), invalid-variant control reaches +0.556;
key findings = (1) forcing_v2: "minimum of F_L3 over 0<gamma<theta<90 deg is 4.5709 at (58,57)" is a 1-degree-grid
artefact, the infimum is 5/2+sqrt(17)/2 = 4.5615528 (boundary gamma->theta at theta=58.633 deg, not attained; interior
values <= 4.56203) because the L3 word degenerates to a type-(3,2,3) corner-turn chain (mirror of E1's (2,3,3)); appears in
three places incl. the "Changes in version 2" paragraph; (2) forcing_v2 Lemma 2.3(iii) "a tree is tight iff every
inequality used is an equality" needs "with positive coefficient" (the Cantrell word itself has alpha=0 at phi=pi/4;
same defect as B1-1, repaired in chain_lemma_v2 Thm 4.5 but not here); (3) chain_lemma_v2 Algorithm 4.7(1): "equality is
detected on the finite set" holds only for tight u-links with an edge-interior contact (a tight u-link needs no contact).
All proofs of both documents re-derived by hand line by line: the layered-chain lemma (Def 4.1/Thm 4.2), Thm 4.5 in its
v2 form, Lemmas 1.2-3.3, Cor 3.4, Prop 4.10, Thm 6.4; forcing_v2 Def 2.1/Thm 2.2, Lemmas 2.3, 3.1, 3.2, Thms 3.4, 3.7,
Props 3.11, 3.12 (both closed forms re-derived node by node). E1 data re-verified exactly by a third code path.
v1->v2 diffs read completely: only the documented repairs were made ("No other statement changed" holds).

## What was checked and how (all code in code/, data in runs/, logs in logs/, hashes in MANIFEST.json)
1. Hand re-derivation (no code) of every statement listed above; see "Findings" for everything that did not survive.
2. code/mychain.py — INDEPENDENT implementation of chain_psi: support functions from the four vertices (no omega
   formula), link value min(d.(z_i-z_j), (w_i+w_j)/2), Bellman-Ford value iteration (no sorting), float or exact Fractions
   (angles with rational tan(phi/2)). Differs from b1's chainlib.py in every step.
3. code/test_chain_float.py -> runs/test_chain_float_20260926.json, logs/float_4000.log (exit 0): 4000 random families,
   1-20 squares, L in [1,6.5], angles uniform/near-degenerate/large/negative, 35% wall snaps, overlaps allowed
   (3555 of 4000 families overlap), tau random; directions 0, pi/2, pi/4, random, 1e-9, pi/2-1e-9, face normals; both
   D4 classes: 70 828 evaluations, 0 violations, min slack -3.55e-15, max|mychain - chainlib| = 3.55e-15.
   Negative controls (must violate): A correction term dropped (tau=0.3) 285/600; B family declared in a container of
   side L-0.02: 6/600; C invalid bent coefficients (c+0.1, s+0.1): 202/600; D one square shifted +0.4 in x: 9/600.
   Positive control E (tau=0.3 WITH correction): 0/600.
4. code/test_chain_exact.py -> runs/test_chain_exact_7.json, logs/exact_1500.log (exit 0): 1500 rational families
   (9787 squares), tau=0, exact arithmetic, both classes, 3 rational directions each: 9000 evaluations, 0 violations,
   min slack exactly 0; six chain-tight examples (incl. the Remark 4.6 configuration at psi=0) give slack exactly 0;
   exact negative control (correction dropped, tau=1/2): 113/200 violations.
5. code/test_clusters_exact.py -> runs/test_clusters_exact.json (exit 0): 300 pathological exact families
   (coincident and near-coincident clusters, exact abutments), tau in {0, 1/1000, 1/2, 999/1000}: 9600 evaluations,
   0 violations, min slack 0.
6. code/adversarial_climb.py -> runs/adversarial_climb.json, logs/climb.log: hill-climb on the excess
   max_psi B_psi - L(c+s) over families with wall/square snapping (150 restarts x 250 steps, 1 846 accepted moves, 722 s wall): worst excess -2.05e-5, i.e. the climber approaches equality but never exceeds it; the same climber on the invalid variant (correction dropped, tau=0.2) reaches +0.556 (exit 0).
7. code/test_lemmas.py -> runs/test_lemmas.json (exit 0): Lemma 2.7 (20 000 pairs, 0 violations, min slack 2.3e-5);
   Lemma 3.3 (12 848 configurations, 0 violations, 2 972 exactly tight); Cor 3.4 with the chi(eta) term (11 103, 0);
   Lemma 3.2 both inequalities (10 000, 0/0); Thm 4.5: 674 families with B_psi = L(c+s) — every argmax certificate tree
   consists of tight inequalities only (0 failures); forcing_v2 Thm 3.7: 5 000 six-square configurations satisfying
   (H1)-(H4) with the exact angle pattern and minimal container: 0 violations of L(c+s) >= 3+2c+3s, 0 failures of the five
   forced separations; negative control (H2 broken: square 3 to the right of 6): 64/2000 violations.
8. code/e1word.py, code/e1_exact_check.py, code/e1_qt_identity.py -> runs/e1word_margins.json, e1_exact_check.json,
   e1_qt_identity.json (all exit 0): third independent path for Prop 6.3 / Cor 3.8. From e1_exact.json (K = Q[t]/(P_t)):
   (a) 100-digit evaluation: margins H1 = 1, H2 = 0.055799846575197219678, H3 = 0.871948073543497 / 0.723573233179620,
   H4 = 0.268158661659293 (agree with the tex to 1e-16); all eight candidate relations per chain pair; runner-ups as in the
   table (6-3: 6 <_e1 3; 0-14: 0 <_e1 14); (b) EXACT polynomial arithmetic mod P_t: y2=1/2, x6=1/2, y6-y2=1,
   u.z3-u.z6=rho, u.(z8-z3)=1, u.(z0-z8)=1, u.z14-u.z0=rho, x14=y14=L-1/2, L(c+s)=3+2c+3s, the angle pattern, and the strict
   inequalities (H1)-(H4) via rigorous enclosures on the isolating interval (width 7e-43); (c) sympy on the SOLUTION-file
   rational functions (eq:Lcs, eq:coords, transcribed here): the four link equalities and the identity vanish in Q(t).
   mychain at E1, psi=theta: defect 2.3e-97 with tau=1e-80 (with tau=0 the tight links are rejected because the exact
   gaps round to -3e-95: see cosmetic note C2); reflected class: defect 0.216 (the chain is in class Q1, as stated).
9. code/words.py -> runs/words_check.json (exit 0): independent evaluator of certificate trees (rules R0-R3, widths from
   vertices, turn coefficients by solving the 2x2 system, node values affine in L); Cantrell and L3 trees reproduce the
   closed forms F_C and F_L3 to 2e-50 / 3e-50 on 300 random angles each. F_C(52.95411031 deg) = 4.68012531129167,
   F_C = U at 52.28946 deg (tilt 37.71054 deg), slope 0.39393/rad, F_C increasing on [45,90) with F_C(45 deg) =
   5/2+3/sqrt2 = 4.6213 (the word degenerates to the (2,3,3) chain at 45 deg, alpha=0). F_L3(B004) = 4.67857482711966,
   dF/dtheta = -0.05451, dF/dgamma = -0.30559, F_L3 = U at gamma = 36.70571 deg. Infimum over 0<gamma<theta<90 deg:
   1-degree grid gives 4.5709391 at (58,57) [the tex value]; boundary F_L3(theta,theta) = (3+3c+2s)/(c+s) has minimum
   4.56155281280883 = 5/2+sqrt(17)/2 at theta = 58.633 deg; F_L3(theta*, theta*-1e-4 rad) = 4.56161; interior grid
   minimum 4.56203 at (58.6, 58.55).
10. code/burns_check.py: q = 0.63785262957341, W = 4.677648294965133 is a root of the quintic (residual 0 at 60 digits),
    psi_B = 50.36811877244683788 deg, W(c+s)-(3+2c+3s) = 6e-61; chain identity at L=W: t = 0.4702245 -> 50.3681188 deg
    (second root 13.77 deg). code/catalogue_check.py -> runs/catalogue_check.json: Burns F2 data: defect 9.35e-12 at
    50.368 deg, class Q1; 194 catalogue basins: 0 violations (max chain-L = 1.8e-15), 40 chain-tight at 1e-8 with my
    coarser direction set (tex: 47 of 119 below 4.71 with refinement); FULL-RING slot-square geometry (forcing_v2 Remark
    4.6) confirmed for g in {0.4143, 0.45, 0.55, 0.65, 0.7}.
11. tex/chain_lemma_v1_to_v2.diff and forcing_v1_to_v2.diff read in full (65 + 75 changed lines): only the changes
    listed in the "Changes in version 2" paragraphs were made.

## Findings (severity, location, statement, evidence, fix)
F1 minor — forcing_v2.tex: "Changes in version 2" item (2); paragraph after Proposition 3.12; Section 6 (adapted
   taxonomy, "minimum over both angles 4.5709 < U"). Claim: the minimum of F_L3 over 0<gamma<theta<90 deg is 4.5709 at
   (58,57) deg. WIDERLEGT: the infimum is 5/2+sqrt(17)/2 = 4.561552812808830, not attained on the open domain, approached
   as gamma -> theta^- at theta = 58.633 deg (F_L3(theta,theta) = (3+3c+2s)/(c+s) = f_{3,2,3}(theta)); interior values are
   as low as 4.56203 (theta=58.6, gamma=58.55 deg). Reason: as gamma -> theta the two corner turns at square 5 lose their
   e2-component and the word degenerates to the type-(3,2,3) corner-turn chain 10 -> 5 -> 7 -> 1 -> 15 (x-arm {8,15}),
   the x<->y mirror of E1's (2,3,3) word, whose minimum over psi is the same number (chain_lemma_v2 Prop 4.10(iii)).
   The number 4.5709 originates in the review rev-b1-b4 (words_check.py, 1-degree grid) and was copied into v2.
   Consequence: the two-angle MAX-TILT problem for the L3 word has its worst case on the edge gamma = theta; the
   sentence "minimum 4.5709" understates the gap to U by a factor ~1.1 (U - 4.5709 = 0.1046 vs U - 4.5616 = 0.1140).
   No proved statement is affected. Fix: replace by "inf = 5/2+sqrt(17)/2 = 4.5616 (boundary gamma -> theta, theta =
   58.63 deg; the word degenerates to the (3,2,3) chain)".
F2 minor — forcing_v2.tex Lemma 2.3(iii), parenthetical "(a tree is tight iff every inequality used in it is an
   equality)": false when a turn coefficient vanishes (alpha = 0 or beta = 0 are allowed by Def 2.1): the subtree with
   coefficient 0 contributes nothing, so its inequalities need not be tight. Concrete: the Cantrell word at phi = pi/4
   has alpha = (1-c/s)/sqrt2 = 0 (the tree still evaluates to 5/2+3/sqrt2), and the E1 word at theta in {0, pi/2}.
   This is the same defect as B1-1, repaired in chain_lemma_v2 Theorem 4.5 ("with positive coefficient") but not here.
   Theorem 3.7's own equality statement is correctly qualified ("for 0<theta<pi/2", "when c,s>0"). Fix: add "with
   positive coefficient" and restrict (ii)/(iii) to alpha, beta > 0 (as (ii) already does).
F3 minor — chain_lemma_v2.tex Algorithm 4.7 step 1: "if a tight certificate contains a u-link realised by a face-face
   or vertex-on-face contact, then psi in {phi_i mod pi/2} (Theorem 4.5), so equality is detected on the finite set".
   Theorem 4.5's last claim requires the contact point to be a relative-interior point of an edge; a tight u-link
   (g_u = 0) needs no physical contact at all (abutting projections of transversally distant squares) and a
   vertex-vertex contact gives no constraint on psi; then the maximising psi can lie off the finite set, and the
   golden-section refinement is a heuristic. Affects only the completeness of the COMPUTED chain(P) (FLOAT catalogue
   numbers: possibly under-estimated defects), never the validity of a bound. Fix: "if ... contact at an edge-interior
   point"; state that the computed value is a lower bound for chain(P).
C1 cosmetic — chain_lemma_v2 Remark 4.11: "(3,3,2) ... near U must sit at c+s ~ 1.17, psi ~ 11 or 79 deg": at L = U,
   c+s = 2/(U-3) = 1.1937 and psi = 12.6 or 77.4 deg.
C2 cosmetic — chain_lemma_v2 Prop 5.1, verification (3): "the DP of Algorithm 4.7 at 60 digits finds exactly this
   certificate with defect 1.7e-80" does not state the tolerance tau; with tau = 0 the exact chain gaps round to -3e-95
   (100 digits) and the tight links 6->3, 0->14 are rejected (defect 0.128); with tau = 1e-80 the defect is 2e-97. State tau.
C3 cosmetic — chain_lemma_v2 Remark 4.9 (more directions): "its value lies between chain(P) and the LP value" needs
   the qualifications of Remark 4.8 (tau = 0, augmented LP) for the upper comparison.
C4 cosmetic — chain_lemma_v2 Lemma 3.2 proof: "omega(beta) >= cos beta + |sin beta| (equality)": equality only for
   |beta| <= pi/2; the lemma states no restriction on beta; the inequality and the lemma remain valid for all beta.
   (Also: Lemma 2.7's hypothesis A <_n B is not needed for its displayed inequality — harmless.)

## What holds (checked line by line; labels are mine)
- chain_lemma_v2 Theorem 4.2 (layered-chain lemma): BEWIESEN. The recursion is well founded for tau < 1 (admitted pairs
  have d.(z_i - z_j) >= 1 - tau > 0), every potential is a lower bound by induction (wall rules from containment, links
  from the identity d.(z_i-z_j) = (w_j+w_i)/2 + g >= lambda, bent rule from c,s >= 0), p_i + p'_i is added at the SAME
  square, the reflection rho is harmless, the sup over psi of valid bounds is valid; disjointness is never used.
  Numerically: 89 428 evaluations on 5 800 families (2/3 overlapping), 0 violations; exact arithmetic 18 600 evaluations.
- Theorem 4.5 (equality, v2 form): BEWIESEN. The slack decomposition u.z_i - p_i = sum(coefficient x slack) is exact;
  coefficients are 1 on u-links and c, s on the two arms of the (single) bent node; Remark 4.6's counterexample at psi=0
  is correct (recomputed exactly: p_2 + p'_2 = 2 = L). The contact -> psi claim is correct for edge-interior contacts.
- Lemma 2.7 (deviation): BEWIESEN (also without A <_n B). Lemma 3.2, Lemma 3.3 (tilted 2-stack; the algebra
  (c+s tan delta)x_B - s tan delta x_A + s y_A + ... re-derived; delta = alpha or beta gives 1 + omega(alpha-beta)),
  Corollary 3.4 (kappa = s / 2c-s, chi-concavity, sufficient condition |sin beta| <= (kappa+chi s)/(2c+s) valid when
  kappa + chi s >= 0, which is exactly when the condition is non-vacuous; E1 numbers 0.572/0.697 -> 34.9/44.2 deg;
  |beta| <= 2 eta = 30 deg is inside): BEWIESEN. Prop 4.10 (f' numerator (M_y-M_x)+k(s-c); 5/2+sqrt17/2 at 31.37 deg):
  BEWIESEN. Theorem 6.4 given Prop 6.3: BEWIESEN (Lemma 6.2's 2rho + a(|d|+1) bound and the telescoping identity checked;
  the (rho,a) table values recomputed: 1.389/1.140/0.891/0.393 deg, rho < 0.0279).
- Prop 5.1 (E1 chain-tight, identities in Q(t)) and Prop 6.3 / forcing_v2 Cor 3.8 (margins): VERIFIZIERT-EXAKT by a third
  code path (exact K-arithmetic, rigorous enclosures, sympy in Q(t)).
- forcing_v2 Theorem 2.2 (R0-R3 validity; m concave and positively homogeneous hence superadditive; closing identity
  m(d)+m(-d) = -(|d1|+|d2|)): BEWIESEN. Lemma 3.1 (octagon; gap = n.Delta - rho for face normals), Lemma 3.2 (forcing
  cell), Theorem 3.4 (posforce): BEWIESEN. Theorem 3.7 (E1 word, global in L and theta, exact angle pattern; equality
  statement correctly qualified): BEWIESEN; 5 000 random (H1)-(H4) configurations, 0 violations; H2 broken -> 64/2000.
- Props 3.11/3.12: every node value re-derived (turn decompositions, L-terms -cs / -tan theta / -c_g s_g, R3 extra terms
  cs and tan theta, coefficient ranges alpha >= 0 iff phi >= pi/4, theta > gamma): BEWIESEN as conditional bounds;
  closed forms confirmed to 1e-50 by an independent evaluator (the tex says "simplified with sympy").
- Section 5.2 Burns numbers: confirmed at 60 digits (FLOAT); the F2 tightness (defect 9.35e-12, class Q1) reproduced.

## Consequences for the programme
The global inequality L(cos psi + sin psi) >= chain_psi(P) for ANY finite family of unit squares in [0,L]^2 (disjointness
not needed, any tau < 1) stands, with an independent exact-arithmetic confirmation; the E1 tightness, the E1 word
forcing (Thm 3.7 with exact margins) and the two level-1 word bounds stand. Nothing found here changes a status label
of a proved statement. The only substantive correction is the L3 two-angle picture (F1): the L3 word's bound is
smallest on the degenerate edge gamma = theta where it IS the (3,2,3) chain, so a MAX-TILT theorem for the L3 word
must control gamma away from theta (at theta = 49.59 deg: F_L3(theta,theta) = 4.5879 < U) — the "0.567 deg more"
margin is the right local number but the global two-angle region reaches 4.5616.

## CPU and time
All runs single-threaded under nice -n 5; total CPU about 0.25 CPU-h (float 4000: ~90 s; exact 1500: ~190 s;
clusters: 138 s; climb: ~270 s; lemmas 9 s; catalogue 14 s; words 3 s; E1 checks 3 s). Wall clock used: 37 min of 300 (20:01-20:38 CEST).
No file outside this directory was written; nothing in /tmp; no subagents; no web.
