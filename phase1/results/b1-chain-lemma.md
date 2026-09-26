# Result: b1-chain-lemma

## label
b1-chain-lemma

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma

## milestones
- {"name": "B-M1: layered-chain lemma formulated and proved in LaTeX (chain_lemma.tex)", "reached": true, "detail": "Theorem 5.2 proves L(cos psi + sin psi) >= max_i (p_i + p'_i) for every packing and every psi in [0, pi/2], so chain(P) <= L. The p_i come from DP potentials: wall rules, x/y-chains, the bent rule p >= c a + s b, and u-chains with exact min(0,g) corrections. Theorem 5.4 says equality holds iff a tight certificate tree exists. The .tex compiles without errors (tectonic -C, XDV only); producing a PDF needs fonts that are not in the offline cache."}
- {"name": "(a) u-separation, forcing at pair level, deviation loss", "reached": true, "detail": "Proved: an ordering is the same as a separating line (Lemma 2.1); the naive chain (Lemma 2.2); the separating-axis lemma for two squares via the Minkowski difference (Lemma 2.3); the same-angle dichotomy (Cor 2.4); the vertex-on-face criterion (Lemma 2.5); and the deviation lemma g_u >= cos(eps) g_n - |sin eps| T, with T <= w_m(A)+w_m(B) <= 2 sqrt2 when the squares touch (Lemma 2.6)."}
- {"name": "(b) cluster lemmas with nonzero tilts", "reached": true, "detail": "Bending by conic combination. Staircase lemma: h >= c m + s l + kappa'|sin beta| - (c+s)(1-cos beta). Tilted 2-stack in exact form S(alpha, beta, delta, Delta; psi), with delta a face normal of either square (SAT). V-shape corollary with chi(eta): c+2s is a strict local minimum in the tilts for every direction 0 < psi < 90 deg. At E1's direction with eta = 15 deg the slopes are 0.714 and 0.586 per rad."}
- {"name": "(c) container anchors", "reached": true, "detail": "Lemma 1.3: the container projects to [0, L(c+s)]; the corner square contributes (c+s) omega(phi)/2 + omega(phi-psi)/2; upper anchors follow from the global half-turn, which leaves every angle unchanged."}
- {"name": "(d) instances E1, Burns, s(5), s(10)", "reached": true, "detail": "E1: 9 tight inequalities; the 4 link equalities and the identity are identities in Q(t) (sympy), 80-digit residuals <= 2.6e-80, and the DP recovers the certificate. Burns: corner square 3 -> block 14,1,4 -> 2-stack 6/8, type (2,3,3) mirrored, tightness FLOAT (defect 9.36e-12 = L_F2 - L_B). Burns's chain identity is exact relative to its external parametrisation. s(5): type (2,2,1); s(10): type (3,3,1) on a packing constructed here; chain = L for both."}
- {"name": "(e) algorithmic chain value chain(P) for B2", "reached": true, "detail": "Definition 5.1, Theorems 5.2 and 5.4, Algorithm 5.5, implemented in chainlib.py (float or mpmath): chain_value(P,L,tol) returns the bound and ChainDP.explain returns the certificate. Types (Mx,My,k) via negctl_types.ctype. Catalogue preview: 47 of the 119 basins with L < 4.71 are chain-tight."}
- {"name": "(f) Goebel / Stromquist forcing analysis", "reached": true, "detail": "Stromquist 2003 read in full (unavoidable 10-point set, nonavoidance lemmas 1-6, conditional refinement, final contradiction at the centre). The s(5) proof was taken from Friedman's survey DS7 (4-point unavoidable set, lemmas L1-L3); Goebel's 1979 original was not consulted. What generalises to n=17 is written up, speculative parts labelled VERMUTUNG."}
- {"name": "Numerical sanity checks with negative controls", "reached": true, "detail": "T1-T7 plus the E1, Burns and local checks: 0 violations anywhere. Negative controls fire: dropping the correction term (60/60 basins give chain > L), violating containment (14/15), fake container side, and forcing outside the radius (4953/11099 failures)."}
- {"name": "Bonus: local forcing theorem at E1 (Section 6)", "reached": true, "detail": "Near E1 the chain relations are forced by disjointness alone whenever 2 rho + a(|d|+1) < m, e.g. (rho, a) = (0.005, 1.140 deg). The binding margin is 0.055799 (pair 6-3). An explicit local chain inequality with first-order loss terms follows."}
- {"name": "PDF of chain_lemma.tex", "reached": false, "detail": "xdvipdfmx fails only because font files are missing from the offline tectonic cache. The TeX pass itself is clean (build/mk.sh). Compile with pdflatex elsewhere to get a PDF."}

## claims
- {"claim": "Layered-chain theorem: for every family of unit squares in C_L (disjointness not needed), every psi in [0, pi/2] and 0 <= tau < 1, the DP potentials satisfy x_i >= a_i, y_i >= b_i, L - x_i >= a'_i, L - y_i >= b'_i, u.z_i >= p_i and L(c+s) - u.z_i >= p'_i. Hence L(c+s) >= max_i (p_i + p'_i) and chain(P) <= L.", "status": "BEWIESEN", "evidence": "chain_lemma.tex Thm 5.2 with a full inductive proof. Numerics: 299 random packings and 194 catalogue basins, 0 violations. Negative controls: dropping the correction gives chain > L for 60/60 basins; violating containment for 14/15.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chainlib.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/random_checks.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/negctl_types.json"]}
- {"claim": "Equality characterisation: L(c+s) = p_i + p'_i holds iff there is a certificate tree in which every wall rule is a contact and every link has gap <= 0 (for tau = 0: gap exactly 0). A u-link realised by a face or vertex-on-face contact pins psi to a face normal of that square, modulo pi/2.", "status": "BEWIESEN", "evidence": "chain_lemma.tex Thm 5.4.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex"]}
- {"claim": "Separating-axis lemma: two closed unit squares have disjoint interiors iff A <_n B for one of their 8 outer face normals n. Same-angle squares are u-ordered iff u.(z'-z) >= 1, and are disjoint iff max(|u.dz|, |v.dz|) >= 1.", "status": "BEWIESEN", "evidence": "Lemma 2.3 (Minkowski-difference proof) and Cor 2.4. T1: SAT agrees with an independent clipping-area test on 59992 random pairs, 0 disagreements. T7: 50000 same-angle pairs, 0 disagreements.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/check_random.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/check_more_lemmas.py"]}
- {"claim": "Deviation lemma: if A <_n B and u is at angle eps from n, then g_u >= cos(eps) g_n - |sin eps| T, where T = max |m.(b-a)|. If the squares touch, T <= omega + omega <= 2 sqrt2.", "status": "BEWIESEN", "evidence": "Lemma 2.6. T2: 22287 random separated pairs, 0 violations, minimal slack 2.4e-6.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/random_checks.json"]}
- {"claim": "Tilted 2-stack lemma: h_B(u) >= S = c omega(beta)/2 + s omega(alpha)/2 + s(omega(alpha-delta) + omega(beta-delta))/(2 cos delta) - s Delta tan delta + omega(beta-psi)/2. V-shape corollary: with Delta tan delta <= 0 the bound stays >= c+2s, and the first-order slopes (s + chi s)/2 and (2c - s + chi s)/2 tend to s and c > 0, so c+2s is a strict local minimum for every direction.", "status": "BEWIESEN", "evidence": "Lemma 3.3 and Cor 3.4. T3: 60000 samples, 0 violations, slack 0 when the hypotheses are tight. T3b: refined corollary on 156764 samples, 0 violations. Staircase lemma: 40000 samples, 0 violations.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/check_vshape2.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/check_more_lemmas.py"]}
- {"claim": "E1 is chain-tight: certificate stack(2,6) -> 3 -> 8 -> 0 -> corner 14 at psi = theta = 50.19504102023220494 deg, type (2,3,3), U(c+s) = 3 + 2c + 3s. The four u-link equalities and the identity hold identically in Q(t), t = tan(theta/2), not merely mod P_t. So the chain is a one-parameter family and t (hence U) is fixed by the pocket equations.", "status": "VERIFIZIERT-EXAKT", "evidence": "Two independent routes: sympy rational-function arithmetic, where every numerator is the zero polynomial; and an 80-digit mpmath reconstruction, where all 9 residuals are <= 2.6e-80. The DP at 60 digits finds exactly this certificate, defect 1.7e-80. All used contacts appear in contacts.json.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/check_e1.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/e1_chain_check.json"]}
- {"claim": "Burns's side W and block direction psi_B = 50.3681187724468378772 deg satisfy the chain identity W(c+s) = 3 + 2c + 3s exactly, relative to Burns's external parametrisation (q-quintic, W = 4 + 2/q - 1/q^2).", "status": "VERIFIZIERT-EXAKT", "evidence": "sympy: the W-quintic numerator and the squared identity both vanish mod P_q, and a 50-digit sign check confirms the unsquared identity (residual 1e-50). The parametrisation itself is external, from work/judge/checks.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/burns_exact_identity.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/burns_exact_identity.json"]}
- {"claim": "Burns's certificate: bottom-left corner square 3 -> block 14 -> 1 -> 4 -> square 6 on the right wall below square 8 in the top-right corner (a 2-stack at the upper end). Contacts: 3->14 V-E, 14|1 E-E (face overlap 0.127), 1|4 E-E, 4->6 V-E, 6|8 E-E. All inequalities are tight at the precision of the F2 data.", "status": "FLOAT", "evidence": "Defect L_F2 - chain = 9.36e-12, equal to L_F2 - L_B. The DP direction matches the forced angle to 1e-13 deg.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/check_burns.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/burns_contacts.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/burns_chain_check.json"]}
- {"claim": "Chain types: f_{Mx,My,k} has derivative ((My - Mx) + k(s - c))/(c+s)^2. Symmetric types (M,M,k) give L >= M + k/sqrt2 for every direction, which explains s(5) (2,2,1) and s(10) (3,3,1). The E1/Burns type (2,3,3) has minimum 5/2 + sqrt17/2 = 4.5616 at 31.37 deg, so it needs an extra angle (pocket) bound.", "status": "BEWIESEN", "evidence": "Prop 5.7 with an exact computation of the minimum.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex"]}
- {"claim": "Local forcing at E1. If six squares lie within rho (centres) and a (angles) of E1's chain squares 2, 6, 3, 8, 0, 14 with 2 rho + a(|d|+1) < m, then disjointness alone forces the chain relations. Examples: (rho, a) = (0, 1.389 deg), (0.005, 1.140 deg), (0.01, 0.891 deg), (0.02, 0.393 deg); rho < 0.0278 in any case. Any packing containing them then satisfies an explicit local chain inequality with first-order loss terms |sin eps| T.", "status": "BEWIESEN", "evidence": "Thm 6.4, proved given the margins of Prop 6.3. The margins are VERIFIZIERT-EXAKT: interval arithmetic on 1e-70 enclosures plus an independent float recheck give 0.999999, 0.055799, 0.871948, 0.723573, 0.268158. FLOAT sanity checks: 0 forcing failures inside the radius, 4953/11099 failures of pair 6-3 at (0.1, 0.1), and 0 violations of the inequality on 10863 valid perturbed configurations.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/local_forcing.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/margins_float_recheck.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/local_chain_check.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/local_forcing.json"]}
- {"claim": "Catalogue preview for B2: 47 of the 119 basins with L < 4.71 are chain-tight. Types: (2,3,3)/(3,2,3) x18, including E1, Burns (3 copies) and 4.688103; (2,4,0)/(4,2,0) x14, near-axis chains through roughly 45-degree squares; (4,4,1) x14 at 4 + 1/sqrt2 and above; (3,3,2) x1. Not tight: L3 (defect 0.0102), M2 (0.0117), Cantrell (0.0486), 4.681690 (3.1e-4).", "status": "FLOAT", "evidence": "negctl_types.py with tau = 1e-9 on basins_all.json. The catalogue is biased (BERICHT).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/results/negctl_types.json"]}
- {"claim": "Every local minimiser P has fixed-angle LP value equal to L(P). Chain-tightness is therefore exactly the existence of a tree-shaped optimal dual certificate (stress) of the bent-chain form.", "status": "BEWIESEN", "evidence": "Remark in Section 5: the LP's feasible points near P are packings, and a local minimum of a convex problem is global.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex"]}
- {"claim": "The classical proofs (s(5) as presented in Friedman DS7, and Stromquist's s(10)) never force a chain explicitly. They use unavoidable point sets, pigeonhole and conditional refinement. The diagonal structure appears only as tightness of a single-box lemma at the critical side: in s(5) the chain anchors (1,1) and (L-1,L-1) are unavoidable points at distance exactly 1.", "status": "BEWIESEN", "evidence": "The elementary facts are checked. The source papers are EXTERN: Stromquist EJC 10 (2003) R8 was read in full; for s(5) only the survey version was read, not Goebel's original. The reading of anchors as unavoidable points is interpretation (VERMUTUNG).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex"]}
- {"claim": "A k-link corridor lemma plus a pocket (MAX-TILT) bound would turn the chain into a proof of s17 = U in the chain-tight class.", "status": "VERMUTUNG", "evidence": "Programme statement in Section 7.3. The (2,3,3) chain alone gives only 4.5616.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex"]}
- {"claim": "Global forcing of a (2,3,3) certificate in every packing with L < U, and the pocket/MAX-TILT inequality.", "status": "OFFEN", "evidence": "Not attempted beyond the local theorem.", "files": []}

## open_issues
- Global chain forcing is open: that every packing with L < U (in the relevant class) contains a (2,3,3) certificate, or that other types force L >= U. The local theorem covers only an explicit neighbourhood: centres within <= 0.028 of E1's, angles within <= 1.39 deg. That is smaller than the LOCAL-E1-V box (centres +-0.06). Beyond it, the alternative relation 6 <_{e1} 3 (margin 0.0558) has to be branched on.
- The chain gives no first-order control of relative rotations inside the block: the loss |sin eps| T with T ~ 1.13-1.28 exceeds the width gain ~|eps|. That control must come from the pocket, i.e. MAX-TILT, which is open.
- Burns's certificate tightness is only FLOAT (F2 data). Its chain identity is exact only relative to the external parametrisation.
- The multi-direction DP (Remark 5.8) is not implemented. Catalogue chain values are float (tol 1e-9) and the catalogue is biased.
- No PDF was produced, because offline tectonic lacks the font files. The .tex compiles to XDV cleanly (build/mk.sh).
- Goebel's 1979 original was not consulted; the s(5) analysis rests on Friedman's DS7 survey version.
- The point-weight ceiling 149/32 cited in Section 7.3 is a repository result, not re-verified here.

## summary
Deliverable: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex, an English LaTeX draft of about 530 lines. It compiles cleanly to XDV; there is no PDF, because offline tectonic lacks the fonts. Supporting code, results, STATE.md and MANIFEST.json (SHA-256 of 35 files) are in the same directory.

What is proved (BEWIESEN):
- The general layered-chain theorem (Thm 5.2). For any unit squares in [0,L]^2 and any direction psi in [0, 90 deg], dynamic-programme potentials give L(cos psi + sin psi) >= max_i (p_i + p'_i). The potentials are built from:
  - x- and y-chains from the walls;
  - a "bent" rule u.z >= c x + s y;
  - u-ordered chains, with exact correction terms.
- The equality theorem (Thm 5.4): chain(P) = L exactly when a certificate tree is tight. The theorem never uses disjointness; disjointness enters only through the forcing lemmas.
- Task (a), forcing and loss:
  - the separating-axis lemma for two squares;
  - the same-angle dichotomy;
  - the vertex-on-face criterion;
  - the deviation lemma, with loss g_u >= cos(eps) g_n - |sin eps| T.
- Task (b), clusters with tilts:
  - a staircase lemma that allows tilts;
  - an exact tilted 2-stack formula S;
  - a V-shape corollary: the stack bound c+2s is a strict local minimum in the stack tilts, for every direction.
- Task (c), container anchors.
- Task (e): chain(P) is defined algorithmically and implemented in chainlib.py for B2.
- Chain types: f_{Mx,My,k} has derivative ((My - Mx) + k(s - c))/(c+s)^2.
  - Symmetric types (s(5): (2,2,1); s(10): (3,3,1)) are sharp for every direction.
  - The E1/Burns type (2,3,3) has minimum 5/2 + sqrt17/2 = 4.5616. This is the precise reason n=17 needs a pocket (angle) bound.

What is verified exactly (VERIFIZIERT-EXAKT):
- E1 is chain-tight: stack 2/6 -> 3 -> 8 -> 0 -> corner 14. The four link equalities are identities in Q(t), not just mod P_t, so the chain is a one-parameter family and U is fixed by the pocket. Checked with sympy and at 80 digits; the DP recovers the certificate.
- Burns's chain identity holds exactly, relative to its external parametrisation.
- The forcing margins at E1.

New beyond the brief (Section 6): near E1, disjointness alone forces the five chain relations. The condition is 2 rho + a(|d|+1) < m, e.g. centres within 0.005 and angles within 1.14 deg. The binding margin is 0.0558 (pair 6-3). Under it, an explicit local chain inequality holds for every packing that contains these six squares.

Task (f): Stromquist's s(10) proof was read in full. It and the s(5) proof in Friedman's survey force the structure through unavoidable points, pigeonhole and conditional refinement, never through an explicit chain. In s(5) the chain anchors are unavoidable points, and the triangle lemma is tight exactly at the critical side.

Numerical checks (FLOAT): the lemmas were tested on random configurations, E1, Burns, s(5)/s(10) and the 194 catalogue basins, with 0 violations. The negative controls fire. On the catalogue, 47 of the 119 basins with L < 4.71 are chain-tight, including E1, Burns and the (4,4,1) family at 4 + 1/sqrt2. L3, M2 and Cantrell are not chain-tight.

No configuration below U was produced, so no alert was needed.

## key_numbers
- U = 4.675530093604550951634 (E1), theta_E1 = 50.19504102023220494 deg
- L_B = 4.677648294965133020 (Burns), psi_B = 50.3681187724468378772 deg (exact relative to external parametrisation)
- E1 residuals <= 2.6e-80; DP defect 1.7e-80; Burns F2 defect 9.36e-12 = L_F2 - L_B
- f_{2,3,3}: min 5/2 + sqrt17/2 = 4.5616 at 31.37 deg; f(45 deg) = 5/2 + 3/sqrt2 = 4.62132; derivative (1 + 3(s-c))/(c+s)^2 = 0.698 per rad at E1
- E1 forcing margins (conservatively rounded): 2-6 0.999999, 6-3 0.055799 (binding), 3-8 0.871948, 8-0 0.723573, 0-14 0.268158
- Local forcing radii 2rho + a(|d|+1) < m: (rho, a) = (0, 1.389 deg), (0.005, 1.140 deg), (0.01, 0.891 deg), (0.02, 0.393 deg); rho < 0.0278
- Burns forcing margins (FLOAT): binding 0.127 (14-1); a < 3.13 deg, rho < 0.0635 (about 2.3x E1)
- V-shape at E1 direction, eta = 15 deg: slopes 0.714 (beta > 0) and 0.586 (beta < 0) per rad; small-tilt limits s = 0.768, c = 0.640; bound >= c+2s for beta in [-34.9, 44.2] deg
- Catalogue: 47 of 119 basins below 4.71 chain-tight. (2,3,3)/(3,2,3) x18, (2,4,0)/(4,2,0) x14, (4,4,1) x14, (3,3,2) x1. Not tight: L3 0.0102, M2 0.0117, Cantrell 0.0486
- Sanity checks: SAT vs clipping 59992/0; deviation 22287/0; 2-stack 60000/0; V-shape 156764/0; staircase 40000/0; random packings 299/0; catalogue 194/0 (max chain - L = 1.8e-15); local inequality 10863/0

## next_steps
- B2: run chainlib.chain_value, or negctl_types.py part 2, on the full catalogue and the Team-B pool. Report defect, psi, type (Mx,My,k) and certificate for each basin. Add exact re-evaluation (mpmath or K) for the chain-tight basins below U+0.01.
- Implement the multi-direction DP of Remark 5.8 (D = all face normals, with conic rules). Test whether L3, M2 or Cantrell gain tree-shaped certificates; otherwise characterise their optimal stresses via the fixed-angle LP.
- Extend the local theorem to a branch-and-bound over separation types. Branch on the 6 <_{e1} 3 alternative (margin 0.0558) to reach the LOCAL-E1-V box (centres +-0.06, block tilt [39.5, 41.2] deg). Use the local chain inequality as a linear cut.
- Sharpen the deviation loss inside the block by using signed transverse offsets of the actual extreme vertices instead of T. This decides whether relative block rotations cost anything at first order.
- Pocket strand: formulate MAX-TILT (block tilt <= 39.805 deg for chain-tight packings of type (2,3,3)) in the ring words of E1 and Burns. The chain side is now proved.
- Attempt a k-link corridor lemma (k = 3) as the n=17 analogue of the triangle lemma L3, with anchors at (1,2) and (L-1,L-1).
- Compile chain_lemma.tex with pdflatex on a machine with a full TeX installation.

## route_assessment
Chain forcing is alive as a route, but only as the easy half. It is not a standalone proof strategy.

Evidence for:
(1) The chain inequality is now rigorous, general, algorithmic, sharp at E1 and Burns, and robust to tilts (V-shaped in the axis-square tilts for every direction).
(2) Near E1 it is forced by disjointness alone within an explicit neighbourhood (Thm 6.4). The certificate uses only 6 of the 17 squares, and the other 11 are irrelevant to it.
(3) The E1 link equalities are identities in Q(t). The problem therefore splits cleanly into a chain part, now proved, and a pocket part, which is open.
(4) Chain-tightness is common: 47 of 119 catalogue basins below 4.71, including E1, Burns and the 4 + 1/sqrt2 family. Symmetric types explain why s(5) and s(10) are sharp without any angle argument.

Evidence against:
(1) The E1/Burns type (2,3,3) alone gives only 4.5616, since its minimum sits at 31.37 deg. Reaching U needs the angle bound psi >= theta_E1, i.e. the pocket/MAX-TILT inequality, which is the hard and open part.
(2) Global forcing of the chain type is open. The classical proofs never force chains explicitly; they use unavoidable points and pigeonhole. Pure point-weight certificates have a reported ceiling of 4.65625 < U at n=17, so forcing would have to come from conditional branching.
(3) The E1 forcing margin is small: 0.0558 at the stack-block contact 6-3. The local forcing radius (centres <= 0.028, angles <= 1.39 deg) does not cover the LOCAL-E1-V box.
(4) The chain does not control relative rotations within the block at first order.
(5) Several near-U basins (L3 at U+0.003, M2, Cantrell) are not chain-tight, so the chain-and-pocket picture does not describe them.

Recommendation: use the chain as a cheap, exact, human-readable linear cut and node bound inside a separation-type branch-and-bound (five chain pairs, eight candidate relations each), together with the pocket strand. Do not pursue a standalone forcing proof.
