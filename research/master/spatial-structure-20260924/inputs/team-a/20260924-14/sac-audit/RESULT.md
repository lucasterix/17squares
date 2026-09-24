<!-- Materialized by the Team A spawner from the worker's structured final output (wf_5b101f3c-16d). -->

# Result: sac-audit (non-author audit of the master's SHARED-ANGLE)

Overall: **All nine load-bearing items are SOUND and all required controls pass. I found no load-bearing objection, only five non-load-bearing wording notes (N1-N5).

The validity stage is now independently audited candidate. The registry status stays master-proof-audit-pending until master review.

There is no bound change: 461300/99853 < s_17 <= U. The contribution, conditional on admission, is:
- a proof ingredient for P2 (the shared-angle lemmas, a sound fixed-pose kernel and the degree <= 8 lemma);
- a method obstruction for pairwise-factorized orientation tests and mandatory-piece packings;
- uniform exclusion of the SAC17 domain. This domain is a 1e-8 neighbourhood of a non-packing, so it closes no class or residual.

Replay: `sac_audit.py` prints PASS 2913 and `sac_sample.py` runs the labelled sampling controls.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage of SHARED-ANGLE:** now an independently audited candidate. All nine load-bearing items are SOUND and all controls pass, with only the non-load-bearing wording notes N1-N5. The registry still reads master-proof-audit-pending.
- **Gain against the ACCEPTED scopes:** none by itself. It is a proof ingredient (common angle of one near-axis square across neighbours), a precisely scoped method obstruction, and a uniform local exclusion on the SAC17 rho = 1e-8 domain (not a packing domain).
- **Proposed decision:** hand it to the master for admission review. Integration follows the sac-decision below.

## Verdicts

- **1. Shared-corner support signs, weighted cancellation, common-sine elimination (incl. zero b)**: SOUND. Corner v=(sgn nx,sgn ny)/2 gives h_A(n) >= (w cos a + b sin a)/2 for every a, with <n,Jv> = b/2. The weighted inequality follows from W >= 0, cos a >= c* and |sin a| <= eps. The eliminated conditions (r_i >= -|b_i| eps, and (-b_j) r_i + b_i r_j >= 0 for b_i > 0 > b_j) are exactly nonemptiness of the 1-D relaxation, including b = 0 (r >= 0). b = 0 only for diagonal normals; at a zero coordinate both corner choices are valid. The relaxation is necessary but not sufficient, as the paper states. By Farkas it is equivalent to the whole weighted family. Note: None needed. Scope note for consumers: the rows are linear in centres only when the normals are fixed and their branches forced; otherwise a disjunction or enclosure is needed.
- **2. Sign monotonicity, strict deficits, contact at alpha=0**: SOUND. f' = -w sin a + b cos a has the sign of b on [-eps,eps] when |b|c* > w eps. The corner bound and the strict deficit give f(a) < f(0) = w, hence b a < 0. The strict deficit excludes a = 0, where h_A = w/2. Zero-coordinate normals make the hypothesis vacuous rather than contradictory. Note: Wording: Theorem 2 should restate |alpha| <= eps from the Section 2 set-up.
- **3. Inner reference-square containment under centre/frame perturbation**: SOUND. Projections of P=Q(p,u,1-6rho) onto the actual unit axes are at most 3rho/2 + (1-6rho)(1+3rho)/2 = (1-18rho^2)/2 < 1/2. The proof uses genuine unit frames (|e_k| = 1 and an orthonormal description of the square). It needs rho < 1/6, which holds for both rho = 1/8192 and rho = 1e-8. Note: The bound 1+3rho/2 on |<u,e1>| can be sharpened to 1. This is cosmetic.
- **4. All alternative SAT branches in both robust examples (moving-owned, tangent, wrong normal)**: SOUND. My own derivation: moving axes need 1/2 + h_P(m) >= K, since h_P(m) = ell*h_{R_a Q}(n) >= corner bound. Tangent directions need (1+ell)/2. The wrong normal has a negative projection. Proposition 3 margins reproduced exactly: 9525391/327680000, 86875279/327680000, 20469/20480, 1227601/1024000 and 973/1024000. For SAC17, n3 = -J(C,S) and n7 = (P,Q) are exact axes. All six exact margins per obstacle exceed the paper's rounded bounds (tightest: square-3 tangent, slack 0.0012; deficit about 9.56e-7 > 9e-7). No branch is forced by stressed contacts. Note: Wording: '(forceA)-(forceT) exhaust the other seven' also uses <n,d> > w rho, which is stated in the preceding sentence.
- **5. All 136 pair realizations of SAC17; centre 15; token table; wall margin**: SOUND. Frames are exactly unit. Centre 15 was reconstructed by my own elimination and equals the paper's formula and the JSON. All 136 pairs are disjoint by SAT and by exact clipping. Only (3,15) uses -phi and only (7,15) uses +phi. At the reference, -phi conflicts exactly with {7}, +phi exactly with {3}, and 0 with {3,7}, each with an exact interior witness. All 136 tex tokens give Delta > 1e-6, with minimum 1.5616e-6 at (3,15). The wall margin is exactly 187/25000000. Note: None.
- **6. Entire rho=1e-8 domain: exclusion and survival of pair realizations**: SOUND. Exclusion uses only squares 3, 7 and 15 through the inner-square lemma and forced branches, and needs no container. Survival: tilted vertices move at most 2rho and near-axis vertices at most rho; fixed unit normals have |nx|+|ny| < 3/2. Margins therefore drop by at most 6rho < 1.5616e-6 and walls by at most 2rho < 187/25000000. Unit frames are used where needed. Headroom: rho < eta/(3+w) ~ 2.27e-7. Sampling control (COMPUTED): 60 points, 8160 pairs and 1260 angle checks, all consistent. Note: None.
- **7. Eight-branch interval kernel, rational cosine contraction, E1V retention**: SOUND. The row equivalences for obstacle-owned and moving-owned branches are correct, the a0 cos relaxation is necessary, and the contraction 1 - T^2/(1+c) is valid. My independent kernel reproduces pass 1 [-0.000819331792, 0.00132699569] and an empty pass 2 for SAC17. E1V keeps t=0 for all ten near-axis squares. Proposition 3 is empty at pass 1. A randomized soundness control (COMPUTED) lost no feasible sine across 5131 feasible poses, including 690 active-contraction rounds. An empty output is a certificate; a nonempty output is inconclusive. The kernel applies to fixed poses only. Note: None. Consumers must not treat neighbours with variable angles as fixed obstacles.
- **8. At-most-eight-neighbours lemma**: SOUND. Distances >= 1 hold for all pairs, including neighbour-neighbour pairs, and distances >= sqrt2 impose no constraint. The bound cos(theta) <= 3/4 follows by monotonicity, and cos(3 beta) = -9/16 gives beta > 2pi/9. Both endpoints are sharp by exact controls. An exact union-over-box example has 10 > 8 neighbours, which shows the prohibition is necessary. The paper never applies the lemma over a box. Note: None.
- **9. Scope of the mandatory-piece obstruction**: SOUND. s0(1+eps) = 255905/256000 < 1. Since every pair realization contains the pieces, all mandatory pieces and the tilted squares are packed; I verified cores plus tilted squares directly. Conditions on those pieces alone cannot exclude the domain. The paper correctly claims no ban on moments or full-square constraints, no closure of the complement or of k=7, and no bound. Note: None. The S1-pass claim and the INPUT_PROBE result were outside this brief and were not audited.
- **Controls (E1V, E1, rho=1/8192 fixture, SAC17)**: SOUND. E1V is exactly feasible and legally retained. E1 and E1V lie outside the SAC17 exclusion, with relative-vector mismatch >= 1.2e-5 under all dihedral maps; this passes but is not a stress test. The rho=1/8192 fixture is excluded with margin 973/1024000, and its +-phi realizations have margin 2123/3277000. SAC17 passes the exact pair tests and fails the shared-angle test. Note: None.

## Report

FULL REPORT (identical to /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260924-14/sac-audit/REPORT.txt; the harness refused REPORT.md, so the report is REPORT.txt)

sac-audit: non-author analytic audit of SHARED-ANGLE / SAC17. Run 20260924-14, task A-20260924-015 revision 1 (queue revision 18, origin/main 7e38957). Worker: sac-audit (Team A). I am NOT an author of the audited material.

0. OBJECT, PINS, SOURCES, DISCLOSURE
Object: research/master/shared-angle-20260924/ at immutable main 7e38957 (SHARED_ANGLE.tex, REPORT.md, TEAM_A_NEXT.md, EXACT_REPLAY.json, SAC17_POSES.json, shared_sine.py, replay.py). `git diff 8043812 7e38957` is empty in that directory, so the input commit and main agree. The local copies in inputs/ are sha256-asserted by sac_audit.py: SHARED_ANGLE.tex 86a54deb...e2bff70, SAC17_POSES.json d8223b64...33834f, e1v.json 80517f41...bddc70. e1_rational_at_V_teamb.json (git show 49d4f23) has identical bytes. candidate_data_E1.json is 3928c7e5...7496f53.
Registry (control/claims.json at 7e38957):
- SHARED-ANGLE: master-proof-audit-pending. It lists no dependencies.
- E1: inherited-exact.
- accepted-master-audited: EXT461, WP147, CM9, F15, H16-R3, H16W105, S2, C14-FOUND, C14-O20-POINT, C14-SI20-FULL, FC1-RANK, AREA-M1X-S, RC1.
- candidate-master-integration-pending: RDZB, MOM, ER6.
- master-proof-audit-pending: GRID-DEFICIT.
The audited proofs use none of these claims as a premise. S2, F15 and C14 appear only in scope comparisons, and E1 appears only as a control.
Disclosure: I read the author's shared_sine.py and replay.py for information. I did not import, copy or run them. Every check uses my own code (sac_geom.py, sac_audit.py, sac_sample.py) with Fraction arithmetic only.
Process note: the run directory had no PLAN.md at audit time. I read WORKER_RULES.md, INTAKE.json, launch_sac.js and BRIEF.md instead.
Conventions: closed unit squares, container [0,L]^2, disjoint interiors, boundary contact allowed. eps=1/64 and c*=8191/8192. A frame (cos,sin) is a genuine unit vector.

1. VERDICTS PER LOAD-BEARING CHECK

ITEM 1: Shared-corner support signs, weighted cancellation and elimination. SOUND.
- Corner bound: R_a v = cos a v + sin a Jv. For the corner v=(sgn nx,sgn ny)/2 we get <n,v> = w/2 for either choice of sgn 0, and <n,Jv> = b/2. So h_A(n) >= (w cos a + b sin a)/2 for every real a.
- Weighted inequality: take lambda_i >= 0 and h_A(n_i) <= g_i. Then 2 sum lambda_i g_i >= W cos a + B sin a >= W c* - |B| eps. This uses W >= 0, cos a >= 1 - a^2/2 >= c* and |sin a| <= |a| <= eps.
- Relaxation: t = sin a solves b_i t <= r_i = 2g_i - w_i c*.
- Elimination: {|t|<=eps, b_i t <= r_i} is nonempty iff three things hold:
  - r_k >= 0 when b_k = 0;
  - r_i >= -|b_i| eps otherwise;
  - (-b_j) r_i + b_i r_j >= 0 whenever b_i > 0 > b_j (compare the bounds and multiply by b_i(-b_j) > 0).
  The stated iff is therefore correct, including b = 0.
- Zero b: b = 0 iff |nx| = |ny|. At a zero coordinate b = +-(the nonzero coordinate), and both sign choices are valid corners.
- Necessity versus sufficiency: the elimination is exact for the relaxation (1-D Helly). The relaxation itself is only necessary, because cos and sin are decoupled and one corner is used per normal. By Farkas, feasibility of the relaxation is equivalent to the whole weighted family.
- Scope note: the rows are linear in the centres only for fixed, forced normals.

ITEM 2: Sign monotonicity and strict deficits. SOUND.
- Let f(a) = w cos a + b sin a, so f' = -w sin a + b cos a. On |a| <= eps, f' >= b c* - w eps > 0 when b > 0, and f' <= w eps - |b| c* < 0 when b < 0. The hypothesis also forces b != 0.
- The corner bound and the hypothesis give f(a) <= 2h_A <= 2g < w = f(0). Hence b a < 0.
- Contact at a = 0: h_A(n) = w/2 there, so the strict deficit excludes a = 0. A non-strict deficit would give only b a <= 0, and the paper claims no more.
- Zero-coordinate normals such as (1,0) make the hypothesis vacuous, because h_A >= 1/2 = w/2 for every a.
- Theorem 2 tacitly uses |a| <= eps from the set-up of Section 2.

ITEM 3: Inner reference square. SOUND.
- For x in P = Q(p,u,1-6rho): |<p-c',e_k>| <= sqrt2 rho < 3rho/2, |<u,e1>| <= 1 and |<Ju,e1-u>| <= sqrt2 rho.
- So |<x-c',e_k>| <= (1-18rho^2)/2 < 1/2, and P lies in the interior of the actual square.
- The proof needs genuine unit frames. Component boxes are not frames, and the domain keeps unit frames.
- It needs rho < 1/6, which holds for both rho values used.

ITEM 4: Every alternative SAT branch in both robust examples. SOUND.
- SAT with contact follows from the Minkowski-difference argument.
- For A against P = Q(p,n,ell), I derived the exclusions myself:
  - Moving axes: h_P(m) = ell*h_{R_a Q}(n) >= ell(w c* - |b| eps)/2, using |<m,Jn>| = |<Jm,n>|. The centre projection is at most |dx| + eps|dy| + (1+eps)rho.
  - Tangent directions: h_A(Jn) + ell/2 >= (1+ell)/2, while the projection is at most |<Jn,d>| + w rho.
  - Wrong normal: <-n,p-a> < 0.
  - Deficit: h_A(n) <= w/2 - eta + (3+w)rho.
- The n-branch is forced by quantitative exclusion of the other seven branches, not by stressed contacts.
- Proposition 3 (rho = 1/8192): exact margins 9525391/327680000 and 86875279/327680000 (moving axes), 20469/20480 (tangent), 1227601/1024000 (wrong normal) and 973/1024000 (weighted). All are as stated.
- SAC17: n3 = (S,-C) = -J(C,S) and n7 = (P,Q) are exact axes of squares 3 and 7, with b3 ~ +0.12805 and b7 ~ -0.20601. The exact values (square 3, square 7) all exceed the paper's rounded bounds:
  - monotonicity: 0.10603 and 0.18413;
  - moving axes: 0.046862 and 0.25556; 0.68223 and 0.42429;
  - tangent: 0.65120 (slack 0.0012 over 13/20) and 0.94588;
  - wrong normal: 1.20420 and 1.19956;
  - deficit: 9.559e-7 and 9.560e-7.
  The identity <n_i,d_i> = (1+w_i)/2 - eta holds exactly.

ITEM 5: All 136 pair realizations of SAC17. SOUND.
- C^2+S^2 = P^2+Q^2 = 1 exactly.
- Centre 15 comes from my own elimination: a = (3808385952373721000715683075729/7616290340253973383878900000000, 9952581618251978569065208369337/3808145170126986691939450000000). It equals the Cramer formula in the paper and the JSON value.
- SAC17 equals E1V except for centre 15, which is shifted by (-2.413e-5, 7.29e-7).
- Conflicts at the reference:
  - angle -phi conflicts exactly with {7};
  - angle +phi conflicts exactly with {3};
  - angle 0 conflicts exactly with {3,7}.
  Each conflict has an exact interior witness point.
- All 136 pair realizations are disjoint by two independent methods: 8-axis SAT and exact convex clipping.
- All 136 tokens of the .tex table give Delta > 1e-6. The minimum is 1.5616e-6 at (3,15).
- The minimum wall margin is exactly 187/25000000.

ITEM 6: The entire rho = 1e-8 domain. SOUND.
- Exclusion: items 2 to 4 apply at every point of the domain. Only squares 3, 7 and 15 are used, and no container is needed.
- Survival of pair realizations: tilted vertices move at most 2rho and near-axis vertices at most rho. Fixed unit normals have |nx|+|ny| < 3/2, so each margin drops by at most 6rho = 6e-8 < 1.5616e-6.
- Walls drop by at most 2rho < 187/25000000.
- Robustness headroom: the deficit step needs rho < eta/(3+w) ~ 2.268e-7.

ITEM 7: Eight-branch interval kernel and rational cosine contraction. SOUND. An empty output is a certificate; a nonempty output is inconclusive.
- Both families of row equivalences are correct.
- The a0-relaxation is necessary.
- The contraction cos a >= 1 - T^2/(1+c), maximised with c, is valid.
- My independent kernel on SAC17 at a with obstacles {3,7}:
  - pass 1 gives [-0.000819331792, 0.00132699569], matching the paper;
  - pass 2 (1-c ~ 8.81e-7) is empty;
  - the run is also empty with all 16 obstacles;
  - each single obstacle leaves a nonempty set.
- E1V: t = 0 is retained for all ten near-axis squares in every pass.
- Proposition 3: empty at pass 1.
- Sampling soundness control (COMPUTED, not a proof): 5016 plus 115 exactly feasible poses, with 690 active contraction rounds. No feasible sine was lost.
- Scope: the kernel covers fixed poses only.

ITEM 8: At most eight neighbours. SOUND.
- Pairwise distances are at least 1 for all pairs. Distance at least sqrt2 imposes no constraint.
- (r^2+s^2-1)/(2rs) <= 3/4 by monotonicity, since the partial derivative (r^2-s^2+1)/(2r^2 s) >= 0.
- cos 3beta = -9/16 < -1/2, so beta > 2pi/9.
- Both endpoints are sharp, shown by exact controls at distance 1 and at 1.414.
- An exact example (moving centre (x,0) with x in [0,9], neighbours (k,6/5)) has at most 2 relevant neighbours for each fixed x but 10 in the union over the box. The prohibition on union graphs is therefore necessary. The paper never applies the lemma over a box.

ITEM 9: Scope of the mandatory-piece obstruction. SOUND as scoped.
- s0(1+eps) = 255905/256000 < 1. The ten cores plus the seven tilted squares are packed at the reference, which I checked directly.
- Conditions on those pieces alone cannot exclude the domain.
- The paper does not claim a ban on moments or full-square constraints, a closure of the complement or of k=7, or a new bound. The S1 claim and the INPUT_PROBE result were outside this brief and were not audited.

2. CONTROLS
- E1V is feasible: containment and all 136 pairs pass by SAT and by clipping, and it is retained legally by the kernel. Team B's rational copy is byte-identical.
- E1 (at U) and E1V are outside the SAC17 exclusion: over all ordered triples and the 8 dihedral maps, the relative-vector mismatch is at least 1.208e-5 and 2.413e-5. This control passes but does not stress the theorem.
- The rho = 1/8192 fixture is excluded:
  - its +-phi realizations have margin 2123/3277000, and swapped angles overlap;
  - its S2-type margin is 1327/2048000;
  - its cores are disjoint and it fits in [0,4]^2;
  - the kernel is empty at the first pass.
- SAC17 passes the exact pair tests and fails the shared-angle test.
- Sampling control (COMPUTED, not a proof): 60 domain points with 8160 pair checks, all disjoint and contained. In 1260 angle checks, every tested angle of square 15 overlaps square 3 or square 7.

3. REPLAY (run from the sac-audit directory; never use -O)
- `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sac_audit.py` should print "SAC-AUDIT EXACT CHECKS PASS 2913".
- `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sac_sample.py` should print JSON with domain_points 60, pair_checks 8160, angle_checks 1260, feasible_poses 5016, segment feasible_poses 115, checked_rounds 690 and first_empty_lambda 19/20.

4. OBJECTIONS
There is no load-bearing objection. Wording notes:
- N1: the sentence "(forceA)-(forceT) exhaust the other seven branches" also relies on <n,d> > w rho.
- N2: Theorem 2 should restate |alpha| <= eps.
- N3: the Theorem 1 rows are linear in the centres only for fixed, forced normals.
- N4: the square-3 tangent slack is only 0.0012.
- N5: in Lemma inner, 1+3rho/2 can be replaced by 1.

5. RELEVANCE
- Validity stage: independently audited candidate. The registry status stays master-proof-audit-pending until master review.
- Bounds: unchanged, 461300/99853 < s_17 <= U (EXT461 accepted-master-audited, E1 inherited-exact).
- New proved content, if admitted:
  - the weighted inequality and its exact elimination;
  - the opposite-sign lemma;
  - the sound fixed-pose kernel;
  - the degree <= 8 lemma;
  - uniform exclusion of the Prop 3 and SAC17 domains.
- My argument, without a replay of each certificate, is that no accepted claim excludes the SAC17 domain:
  - its tilt profile equals E1V's up to rho, so CM9, H16-R3, F15, H16W105 and FC1-RANK pass;
  - S2 is implied by the 136 realizations;
  - the C14 claims need exactly three large tilts, and the domain has seven;
  - EXT461 and WP147 bound only L.
- The excluded set is therefore new, but it is a 1e-8 neighbourhood of a non-packing 2.4e-5 from E1V. It closes no class, no residual and no k=7 region.
- Proposed category, conditional on admission: proof ingredient (Fortschritt in Aufgabe P2) plus a method obstruction for pairwise-factorized orientation tests and mandatory-piece packings. It is not a breakthrough and not a bound improvement.
- Remaining gap:
  - a universal coverage bridge;
  - a residual consumer that shows a gain;
  - the kernel covers fixed poses only;
  - centre boxes need forced branches or enclosures;
  - the k>=4 complement, including k=7.
- Proposed decision: master may review for admission in this scope, and one bounded sac-decision consumer should follow, with no large cover. Stop if that consumer gives neither a new uniform box nor an exact same-model survivor.
