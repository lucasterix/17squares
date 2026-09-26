# Result: rev-b3-pocket

## label
rev-b3-pocket

## verdict
accepted-with-repairs

## summary
Adversarial review of b3-max-tilt, the pocket / max-tilt theorem. Wall clock was 00:55 to 01:33 of the 90 minutes allowed. Everything is in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/rev-b3, with STATE.md and MANIFEST.json (68 SHA-256 entries).

Verdict: accepted-with-repairs. I found no refutation of the mathematics inside the stated class. The defects are in the verification tooling and in the Scope text.

What I checked:
1. Non-vacuity. E1 satisfies every hypothesis (F), (B), (C), (S), (P) in my own 60-digit check. The equalities hold to 1e-60. The slacks are: y15 - 5/2 = 0.113, band 0.727 / 1.067, P7b[3] = 0.0406.
2. Reduction lemmas. I checked all of them by hand (chain, struts, sliders, clamp, yqgen, relax, branch, LP, monoL) and found no gap.
3. Proposition exact. I re-derived it from scratch in sympy:
   - g2 = 2t^2/(1-t^2), g3 = t(t+1)^2/(1+t^2);
   - N1 has degree (5,2), N2 degree (4,4);
   - Res_w = -16 t^2 (t-1)^4 (t+1)^4 PT exactly.
   PT has only one real root in (0, t0], namely t0. Its other real roots (62.05 and 84.62 deg) give poses that are not relaxed-feasible.
4. Local lemma. My own forward-mode dual numbers over arb (no sympy.diff) pass (M) on a 50x50 subdivision of N and (V) on 8^4 boxes, both tight and non-tight. At E1, W1 and W2 vanish to 1e-61. b3's own local_lemma.py and validity_lemma.py (four variants) were re-run and all exit 0.
5. Third implementation of the trees. I wrote my own arb code with my own obstacle derivation and my own separating-axis test, with R_loc and the domains hard-coded from the tex. It re-verified every leaf of trees A, B3, C, D, NT_A, NT_B and NT_C (exit 0). As a negative control, lowering all strut bounds by 0.01 makes 25,223 leaves of B3 fail (exit 1).
6. FLOAT searches with my own relaxation code:
   - Chain-tight: the best margin is below 0 for every th in [0.24, th0). It is 0 exactly at th0 (E1's pose) and +1.07e-4 at th0 + 1e-4. The crossing is at th0 with slope 1.067/rad, and no pose steeper than E1 is feasible.
   - Non-tight window (pose plus ordered chain slacks, at L = U): the best margin runs from -0.154 to -0.054. This agrees with b3's FLOAT claim of at most -0.057, but the window stays VERMUTUNG.
   - About 100k sampled points inside certified leaves never gave a feasible pose.
7. Full 17-square NLP. Started from E1, it stays at U. Started from E1 with square 5 turned axis-parallel, it converges to L_B = 4.6776482950 (the Burns basin). No configuration below U was found, so no ALERT.

Repairs needed:
1. The independent checker's W test is mode-blind (serious for the chain of evidence). check_tree.py verify_w always computes W1 from the chain-tight formulas for g2 and g3. In the non-tight, clamped-X_r and general-Y_q modes the real W1 is larger, so the checker tests a weaker inequality. In 18,959 W leaves across trees C, D, NT_A, NT_B and NT_C, the checker's W1 < 0 held only with the wrong formula. With the correct W1 every W leaf is still valid (through W2 < 0 or the correct W1), so no leaf is actually wrong. But the claim "all trees re-verified by the independent checker" was not literally true until this review.
2. The checker trusts the tree file. It reads the domain, R_loc and mode flags from the tree JSON. A one-leaf tree ['R'] whose R_loc is the whole domain passes with exit 0. I confirmed by hand that the values in all 7 certificate trees are correct.
3. The Scope remark on (B) is false for square 5. The tex says the strut bounds generalise because a unit square has width at least 1 in every direction. For square 5 this gives only P0 - cs, which is 0.49 too low. The best bound over all angles of square 5 is at angle 0 (axis-parallel) and is P0 - (1-c)(1-s), i.e. 0.0834 lower. With that bound the relaxed pocket stays feasible down to about 48.1 deg, where f is about 4.652 < U. In the full packing, square 4 collides with the axis-parallel square 5 (overlap -0.133), and the NLP ends in the Burns basin. So (B) for square 5 carries real weight: dropping it needs square 4 in the model. b3's planned next step, where a type means ring word plus contact graph, must also fix the angle class of each strut square.
4. Stale text. The Scope bullet on (C) still calls the non-tight case open and says (P7b) must be replaced, which contradicts Theorem nontight. The bullet on angles says 30.2 deg where Lemma small uses 32 deg.

Accepted with those repairs:
- Theorem main (chain-tight E1 type, all angles): VERIFIZIERT-EXAKT inside the class.
- Theorem nontight outside (0.45, 0.65) rad: VERIFIZIERT-EXAKT, relying on my mode-correct W re-check and the third implementation.
- The Burns-word theorem (human proof checked; algebra redone: Res_t with Q is 272 * quintic, which matches b3's 1088(L-5) * quintic when the full numerator -2tQ is used).
- The multipliers (my FLOAT values match), the diagonal polynomial (exact) and non-vacuity.

The significance stays limited to the class: an exactly axis-parallel frame, square 5 at the block angle, a tight chain (or the chain order plus the open window), and the band hypothesis P7a (a region assumption with slack, not a contact).

## issues
- {"severity": "serious", "location": "b3-max-tilt/code/check_tree.py, verify_w (W1 = g3*cp + g2*sp - 1 with the chain-tight closed forms of g2, g3)", "description": "The independent checker's W test ignores the mode. In the NONTIGHT (L=U), EXT (clamped X_r) and YQGEN (general Y_q) modes the relaxation's W1 is larger than the chain-tight closed form, because dW1/dL > 0 and X_r^cl >= X_r. So the checker verified a weaker inequality than the certificate claims. The statement that every leaf was re-verified by the independent checker is therefore not true for these W leaves. No leaf is actually invalid.", "counterexample_or_test": "code/rev_wcheck.py (own arb, mode-correct W1), logs runs/wcheck_*.log. W leaves whose checker-side W1<0 held only with the tight formula: C 635/825, D 702/954, NT_A 4143/15248, NT_B 11414/184734, NT_C 2065/6229. All W leaves verify with the correct W1 or with W2 (exit 0). The third implementation in code/rev_satcheck.py confirms this."}
- {"severity": "serious", "location": "pocket_theorem.tex, Scope, bullet 'Common block angle (B)'", "description": "The claim that the strut bounds generalise because a unit square has width >= 1 in every direction is false for strut 5. P0 depends on square 5 sitting at the block angle in the corner formed by the top of square 16 and the right wall. The width argument alone gives only P0 - cs (0.49 lower). The exact minimum over square 5's angle is at angle 0 (axis-parallel) and is P0 - (1-c)(1-s), 0.0834 lower. With that bound the relaxed pocket is feasible well below th0, so (B) for square 5 carries weight. Removing it needs square 4 (and possibly more squares) in the relaxation. b3's planned type 'ring word + contact graph' must also fix the angle class of each strut square.", "counterexample_or_test": "runs/s5_psi_scan.log: argmin angle 0, drop 0.08340 = (1-c)(1-s). runs/s5axis_relax.log (code/rev_s5axis.py): relaxed margin +0.0169 at th0, +0.0061 at 48.5 deg (f=4.6559), -0.0014 at 48.0 deg. runs/full_nlp_s5axis.json (code/rev_full_nlp.py): with square 5 axis-parallel, squares 4 and 5 overlap (SAT gap -0.133) and SLSQP converges to L=4.6776482950=L_B (Burns), not below U."}
- {"severity": "minor", "location": "b3-max-tilt/code/check_tree.py main(): domain, rloc, nontight/ext/yqgen read from the tree JSON", "description": "The checker certifies whatever domain, R_loc and modes the JSON declares. Matching them to the theorem's D and to local_lemma.py's R_loc is a separate manual step. I checked it for all 7 certificate trees and they match.", "counterexample_or_test": "Tamper test: runs/tamper_T3_rloc_is_domain.json, a one-leaf tree ['R'] whose rloc equals the domain, gives check_tree.py exit 0 'TREE VERIFIED'. The same tree with the true rloc gives exit 1. My rev_satcheck.py hard-codes R_loc and the domains."}
- {"severity": "minor", "location": "pocket_theorem.tex, Scope bullets 'Chain-tightness (C)' and 'Angle range'", "description": "Stale or inconsistent text. The (C) bullet says a non-tight version needs a hypothesis replacing (P7b) and is OFFEN. That contradicts Theorem nontight, which keeps (P) unchanged; gaps between the strips simply carry no obstacle. The angle bullet says the clamped slider is used 'below 30.2 deg', while Lemma small and trees C, D use it on [0.24 rad, 32 deg].", "counterexample_or_test": "Text inspection."}
- {"severity": "minor", "location": "Theorem nontight, window (0.45, 0.65) rad", "description": "Still open (VERMUTUNG). My independent FLOAT search over the pose and explicit ordered chain slacks, using the weakest slider bounds at L=U, supports it: best margin -0.154 at 0.45, -0.0576 at 0.64, -0.054 at 0.65. This is consistent with b3's FLOAT figure (<= -0.057) but is not a proof.", "counterexample_or_test": "code/rev_nt_search.py, runs/nt_search_window.log"}
- {"severity": "minor", "location": "Definition of the type, and the summary/route assessment", "description": "The class is narrow, and some hypotheses are region assumptions rather than contacts: (F) exactly axis-parallel frame; (P7a) band, which has slack 0.727/1.067 and only encodes '7 is in the pocket'; (C) chain tightness is assumed in Theorem main. b3 acknowledges these. They limit the result to a class statement, and (B) for square 5 (issue 2) should be added to the list of load-bearing hypotheses.", "counterexample_or_test": "runs/e1_membership.log (slacks); the square-5 test above."}

## what_holds
- E1 lies in the class, so the class is not vacuous: every hypothesis (F),(B),(C),(S),(P) holds in my own 60-digit check (runs/e1_membership.log).
- The human reduction lemmas (chain, struts, sliders, clamped X_r, general Y_q, relaxation, branch, elimination of the centre, monotonicity in L) are logically correct; checked by hand, no gap found.
- Proposition exact, re-derived independently in sympy: g2 = 2t^2/(1-t^2), g3 = t(t+1)^2/(1+t^2); deg N1 = (5,2), deg N2 = (4,4); Res_w = -16 t^2 (t-1)^4 (t+1)^4 PT exactly; the diagonal polynomial is exact (runs/rev_exact.log). The only real root of PT in (0, t0] is t0.
- Local lemma: my own dual-number arb check passes (M) and (V), tight and non-tight; W1 and W2 at E1 are about 1e-61. b3's local_lemma.py and validity_lemma.py (all variants) re-run with exit 0.
- All 7 certificate trees (A, B3, C, D, NT_A, NT_B, NT_C) are re-verified leaf by leaf by an independent third implementation with R_loc and the domains pinned (exit 0). Its negative control, strut bounds -0.01 on B3, fails as required (25,223 failed leaves, exit 1).
- Every W leaf is valid with the mode-correct W1.
- FLOAT, own code: the chain-tight relaxed pocket is infeasible for all th in [0.24, th0), and the best margin crosses 0 exactly at th0 (E1 pose, slope 1.067/rad). No relaxed-feasible pose steeper than E1 exists.
- FLOAT: about 100k sampled points in certified leaves of all 7 trees never gave a feasible pose (all margins < 0).
- No configuration below U was found; the full 17-square NLP stays at U from E1 and goes to Burns's L_B from the axis-parallel-square-5 variant. No ALERT.
- The multipliers (0.03467, 0.43779, 0.42942, 0.03567) and the 92.5% slider share are reproduced in FLOAT. Burns algebra (f-h identity, the quintic via the resultant, beta_B = 50.3681187724 deg) is reproduced and the human proof checked.

## per_item
- {"item": "Theorem main (chain-tight E1 type, all block angles: L>=U; no configuration with th in [0.24 rad, th0); unsigned tilt <= 39.8049589798 deg)", "verdict": "accepted (within the stated class), VERIFIZIERT-EXAKT confirmed by a third implementation", "reason": "Lemmas checked by hand. Trees A, B3, C, D re-verified by own arb code with pinned domains and R_loc. Local lemma re-checked with own dual numbers. The FLOAT search agrees. Repairs needed: the b3 checker's W test for C and D, and the Scope text."}
- {"item": "Theorem nontight (chain order only, th outside (0.45,0.65) rad: L>=U)", "verdict": "accepted-with-repairs", "reason": "The b3 checker's W re-verification of NT_A, NT_B, NT_C used the wrong (chain-tight) W1. My mode-correct re-check and third implementation verify all leaves, and the NT local lemma passes with my own code."}
- {"item": "Non-tight window (0.45,0.65) rad infeasible at L=U", "verdict": "VERMUTUNG (FLOAT support confirmed)", "reason": "My independent search gives best margins from -0.154 to -0.054. Not proved."}
- {"item": "Prop exact: Res_w(N1,N2) = -16 t^2 (t-1)^4 (t+1)^4 PT; g2, g3 identities", "verdict": "accepted (VERIFIZIERT-EXAKT, independently re-derived)", "reason": "code/rev_exact.py from scratch, exact rational sympy."}
- {"item": "Multipliers all positive; minimal responsible set = whole reduced system", "verdict": "accepted within the type", "reason": "FLOAT values reproduced. Caveat: the type's hypothesis (B) for square 5 is itself load-bearing, as the square-5 test shows."}
- {"item": "Diagonal sub-condition th >= 50.1709 deg", "verdict": "accepted", "reason": "The degree-10 polynomial is re-derived exactly."}
- {"item": "Burns-word theorem L >= max(f,h) >= L_B", "verdict": "accepted (BEWIESEN)", "reason": "The human proof is checked. f-h and the resultant are reproduced (272 * quintic with Q; 1088(L-5) * quintic with the full numerator -2tQ)."}
- {"item": "Non-vacuity (E1 in the class)", "verdict": "accepted", "reason": "Own 60-digit check of every hypothesis."}
- {"item": "Scope remark: (B) can be dropped because the strut bounds generalise (width >= 1)", "verdict": "refuted", "reason": "False for square 5: the drop is (1-c)(1-s) = 0.0834 at best (cs = 0.49 with the width argument). The relaxed pocket is then feasible down to about 48.1 deg (FLOAT)."}
- {"item": "Independent checker check_tree.py as evidence", "verdict": "defective, repaired by this review", "reason": "verify_w ignores the mode, and the checker trusts the JSON domain, R_loc and flags (tamper test passes)."}

## independent_checks_run
- code/rev_e1_membership.py: E1 checked against all type hypotheses (own polygon clipping, mpmath 60 digits).
- code/rev_exact.py: sympy re-derivation of g2, g3, N1, N2, Res_w, the diagonal polynomial.
- code/rev_pt_roots.py: all real roots of PT and the corresponding W1=W2=0 poses evaluated in own relaxation.
- code/rev_wcheck.py: mode-correct arb re-check of all W leaves in 6 trees.
- code/rev_satcheck.py: third implementation re-verifying every leaf of all 7 trees with R_loc and domains pinned; negative control REV_PERTURB=-0.01 on B3 fails as required.
- code/rev_local.py: local lemma (M),(V) with own forward-mode dual numbers over arb, tight and NONTIGHT; W1=W2=0 at E1 to 1e-61.
- Re-ran b3 local_lemma.py (tight, NT) and validity_lemma.py (4 variants): all exit 0.
- Tamper test T3: fake one-leaf R tree with rloc = domain passes check_tree.py (exit 0); with the true rloc it fails.
- code/rev_relax_search.py: FLOAT global search (random sampling plus Nelder-Mead/Powell) of the chain-tight relaxed pocket at 23 angles in [0.24, th0+1e-3].
- code/rev_nt_search.py: FLOAT search of the non-tight relaxation at L=U over pose and ordered slacks, th in [0.45, 0.65].
- code/rev_sample_leaves.py: FLOAT sampling of about 100k points in certified leaves of all 7 trees (8 slack patterns for the NT trees).
- code/rev_s5axis.py and runs/s5_psi_scan.log: effect of hypothesis (B) for square 5 on the strut bound and on the pocket.
- code/rev_full_nlp.py: full 17-square SLSQP with separating-line variables from E1 and from E1 with square 5 axis-parallel (no configuration below U).
- code/rev_burns_mult.py: Burns algebra and FLOAT multipliers at E1.
