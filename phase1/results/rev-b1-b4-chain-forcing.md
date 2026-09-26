# Result: rev-b1-b4-chain-forcing

## label
rev-b1-b4-chain-forcing

## verdict
accepted-with-repairs

## issues
- {"severity": "fatal", "location": "b4 forcing.tex Sec. 4 (Conjecture 4.2 status 'WIDERLEGT, FLOAT'; sentence 'By Lemma 4.1, no argument that bounds the side through a level-0 mechanism alone can prove L>=U near Cantrell or near L3'); Sec. 6 verdict 'dead'; b4 route_assessment", "description": "b4's level-0 slacks (Cantrell 0.0263, L3 0.0101) are artefacts of the finite direction set D+ (axes plus face normals). By b4's own Definitions 2.1 and 2.4, sigma_0 is the supremum over level-0 mechanisms with ANY unit directions. With one extra direction that is not a face normal, level-0 mechanisms (rules R0, R1, R2 only) come below the margins L-U. Consequences: Cantrell and L3 do not refute Conjecture 4.2 (sigma_0 <= 0.01 for both). The usefulness-lemma conclusion is contradicted for both basins. The abort criterion's premise ('no chain of slack <= 0.01') is false for Cantrell and L3. b4 flagged exactly this caveat itself (Sec. 4, 'directions outside D(P) not excluded'); it materialised. Strength of evidence: FLOAT against FLOAT, the same level as b4's claim.", "counterexample_or_test": "Cantrell B006 (L=4.680125311, margin 0.004595): level-0 slack is 0.026349 with D+ (b4's value, reproduced). With an added 10 deg grid of directions it is 0.005576; with a 2.5 deg grid, 0.002428. A single extra direction of 27.5 deg gives 0.002428 through the link 6->16 (gap 0.0185, robust). A single extra direction of 27.12 deg (local refinement) gives 0.000677. L3 B004 (margin 0.003045): 0.010075 with D+, 0.004755 at 10 deg, 0.002314 at 5 deg, 0.001975 at 2.5 deg. The last uses a single extra direction of 132.5 deg through the link 13->11 (gap 0.0144). Trees are in runs/tree_B006_27.12.txt, tree_B006_27.5.txt and tree_B004_132.5.txt. Two independent code paths agree to 1e-10: (a) the vendored b4 DP with Dinkelbach re-selection (code/dinkelbach_level0.py, grid_fine.py, grid_refine.py); (b) my own value-iteration DP with bisection on G(L), using its own direction set without group means (code/my_level0.py, confirm_minimal.py). Validity controls: the E1 bound equals U (G=3e-14), and 10 dilated feasible packings give 0 violations (runs/validity_grid10.json)."}
- {"severity": "serious", "location": "b4 forcing.tex Sec. 5-6 (adapted taxonomy L0/L1/L2, 'Cantrell/L3 need one pinned square', Conjecture 4.3 evidence, 'survives every test'), b4 key_numbers", "description": "The taxonomy itself survives the 10 deg grid: no item becomes newly level-0 or level-1 tight. What does not survive are the slack magnitudes that motivated it. The claim that Cantrell and L3 need a 2D-pinned square in order to be useful is therefore unfounded. The thresholds U+0.0074 and 4.69 were fitted post hoc (B012 = U+0.00745 is the first failure by construction), and the evidence covers only KKT points in neighbourhoods of a biased catalogue. 'Survives every test' is overstated.", "counterexample_or_test": "runs/census_grid10_k1.json and census_grid10_summary.json cover 85 basins below 4.70, levels 0 and 1, comparing D+ with D+ plus a 10 deg grid. Tight counts are unchanged: L0 31, L1 77. Level-0 slack <= margin rises from 74 to 81 basins, and slack <= 0.01 from 68 to 81. For the 54 non-tight items the median ratio of level-0 slack (grid/D+) is 0.37. Examples: B009 5.96e-3 -> 4.93e-4, B010 1.85e-2 -> 4.89e-4, B056 1.00e-2 -> 8.5e-5. B012's level-1 slack of 1.48e-3 is unchanged."}
- {"severity": "minor", "location": "b4 Prop 3.10 and Sec. 4/6 ('reduce it for the Cantrell and L3 words to one angle bound each'; 'word bound, monotone in one angle')", "description": "F_L3 depends on two angles (theta, gamma) and decreases in both near L3, so MAX-TILT for the L3 word is a two-angle problem. In addition, all three words (E1, Cantrell, L3) are proved only for EXACT angle patterns: axis squares exactly 0, blocks at an exactly common angle, 45-deg squares exactly 45 deg. Any real proof near these basins needs B1-type loss terms. The closed forms themselves are correct.", "counterexample_or_test": "code/words_check.py: the tree evaluation equals the closed forms F_C and F_L3 to 1.8e-40. At L3, dF/dgamma = -0.3056 and dF/dtheta = -0.0545 per rad. The minimum of F_L3 over 0<gamma<theta<90 deg is 4.5709, at (58, 57) deg. The crossings 37.7105 deg (Cantrell tilt) and gamma = 36.7057 deg are reproduced."}
- {"severity": "minor", "location": "B1 chain_lemma.tex Theorem 5.4 (equality characterisation)", "description": "The literal 'only if' is false at psi in {0, pi/2}. There a bent rule c*a+s*b has a zero coefficient, so its wall rule need not be a contact. Every other lemma in B1 states equality only for 0<psi<pi/2. Fix: restrict to 0<psi<pi/2, or say 'every rule used with positive coefficient'.", "counterexample_or_test": "L=2, squares [0,1]x[0.5,1.5] and [1,2]x[0.5,1.5], psi=0. Then p_2+p'_2 = 2 = L(c+s), yet every certificate tree for p_2 contains the y-wall rule b=1/2 while y=1 (runs/b1_checks.json C)."}
- {"severity": "minor", "location": "B1 Remark 5.6 (relation to the fixed-angle LP) and claim 'chain-tightness is exactly a tree-shaped optimal dual'", "description": "The DP admits u-links between squares for which u is a face normal of neither (for example two axis squares), and for tau>0 it uses corrections min(0,g). Neither is a constraint of the fixed-separation-type LP. 'chain(P) <= LP(P)' therefore needs tau=0 and an LP augmented by all relations valid at P. Separately, 'L3, M2, Cantrell have none' holds only for B1's three-direction grammar: b4 finds M2 level-0 tight with D+, and my runs put L3/Cantrell level-0 slack below their margins. B1's route-assessment point 'against (5)' is weakened accordingly.", "counterexample_or_test": "runs/dag_check.json: M2 (B005) has level-0 slack 0.0 with D+."}
- {"severity": "minor", "location": "B1 Corollary 3.4, E1 numeric sentence", "description": "With eta=15 deg the hypotheses |alpha|<=eta and |alpha-beta|<=eta limit |beta| to <= 30 deg, but the sentence asserts the bound for beta in [-34.9, 44.2] deg. Numerically the inequality S >= c+2s still holds on that range (Delta=0), so this is a presentation fix only.", "counterexample_or_test": "401x401 grid with alpha in [-15,15] deg, beta in [-34.9,44.2] deg, delta in {alpha, beta}: min S-(c+2s) = 0.00107 at grid resolution, true minimum 0 at beta=0; no violation (runs/b1_checks.json D)."}
- {"severity": "minor", "location": "B1 Theorem 6.4 scope", "description": "The uniform ball (rho < 0.0278 for all six squares) excludes E1's own optimal slide family: square 2 slides +x by up to 0.0376 at L=U. With rho=0 the wall squares 2, 6 and 14 cannot rotate in place without leaving the container, so the admissible set is thin. Per-square radii, or b4's polyhedral (H1)-(H4) (which does contain the slide family), are the right form. Not an error.", "counterexample_or_test": "adv_t64b: of 6000 ball-constrained samples, 0, 0, 2 and 15 were valid for the four (rho, a) cases."}
- {"severity": "minor", "location": "b4 turnbudget.py back-trace; reported certificate sizes and levels", "description": "Back-pointers can form cycles; the memoised back-trace silently cuts them, so 'size' and 'n_exact' read-outs can be wrong. The bounds themselves stay sound, since they are least-fixed-point iterates. The DP also selects by value at L, which minimises (wfac-P1)*slack rather than slack, so reported slacks are only upper bounds. For the D+ runs checked, this had no effect: B000-B015 have acyclic DAGs, independent re-evaluation matches to 1e-15, and Dinkelbach leaves B004/B006 unchanged.", "counterexample_or_test": "With the 10 deg grid, a cycle appears at node (layer 0, direction index 1, square 14) for Cantrell (tree_verify.py raised)."}
- {"severity": "minor", "location": "B1 claim on classical proofs (label BEWIESEN); b4 'level infinity is always tight at KKT points'; b4 Cor 3.8 'equality along E1's one-parameter family'", "description": "Three wording or label problems. (1) A reading of external literature (Goebel's original not consulted) cannot be labelled BEWIESEN; it should be EXTERN/VERMUTUNG. (2) Tightness of tree-shaped certificates at every KKT point is not proved (general LP duals need not be tree-shaped; there is a turn-pair restriction), so it is FLOAT at most. (3) The Q(t) identities hold along the SOLUTION-file parametrisation, which is not a family of packings (the pocket fails for t != t0); this should be worded as an identity, not as equality along a family of packings.", "counterexample_or_test": "-"}
- {"severity": "minor", "location": "b4 Sec. 5 search design and abort bookkeeping", "description": "Search bias: all seeds come from the biased catalogue; push-down is monotone and funnels by design; both censuses sample only neighbourhoods of catalogued basins; strand C is the only blind input. The census 'abort candidate' was operationalised as (level-0 slack > 0.01 AND not level-1 tight), which already builds in the adapted taxonomy. 'No abort candidate' therefore must not be read as 'criterion not triggered'. b4 did apply the criterion conservatively and openly (it declared the level-0 form dead), but on artefactual evidence (issue 1).", "counterexample_or_test": "-"}

## what_holds
- B1 Theorem 5.2 (layered-chain lemma): chain(P) <= L for EVERY finite family of unit squares in C_L, for every psi in [0, pi/2] and every tau < 1; disjointness is not needed. The proof was checked line by line. Potentials are lower bounds on actual coordinates by induction; lambda_d = min(d.dz, (w_j+w_i)/2) <= d.dz; the recursion is well founded; the reflection rho is harmless; a sup of valid bounds is valid. The 'chain value' definition is a genuine lower bound.
- B1 Lemmas 1.2, 1.3, 2.1-2.6, 3.1-3.3 and Corollary 2.4 were checked by hand. The Corollary 3.4 inequalities hold (algebra re-derived; kappa = s or 2c-s; chi-concavity argument valid). Proposition 5.7 was re-derived: derivative numerator (My-Mx)+k(s-c); minimum 5/2+sqrt17/2.
- B1 Proposition 6.3 margins, independently recomputed by vertex projection at 60 digits: 2-6 1.0; 6-3 0.0557998465751972 (runner-up 6 <_{e1} 3); 3-8 0.871948073543497; 8-0 0.72357323317962; 0-14 0.268158661659293; distances 1.0, 1.3006, 1.0082, 1.0375, 1.2232. All agree with the B1 table and b4 Cor 3.8.
- E1 chain-tightness: all nine residuals <= 1.3e-60 (own code). The five chain relations are identically 0 in Q(t) (own sympy run on the e1.py transcription).
- B1 Theorem 6.4 (local forcing and local chain inequality): Lemma 6.2's perturbation bound and the telescoping argument were checked. Adversarial tests found no violation: 2445 valid configurations in which the forced relations hold, 0 violations, Nelder-Mead minimum slack 0.022.
- b4 Theorem 2.2 (validity of every mechanism, any level), Lemma 2.3, Lemmas 3.1-3.2 and Theorem 3.4: proofs checked (superadditivity of m, the R3 identity, the closing step).
- b4 Theorem 3.7 (E1-word forcing): proof checked, valid for every L and theta within the exact angle pattern; vacuous at theta in {0, pi/2}. 3406 random hypothesis-valid configurations plus 12 optimisation runs gave 0 violations.
- b4 Propositions 3.9 and 3.10: every node value re-derived by hand; my own tree evaluation equals the closed forms to 1.8e-40; U-crossings 37.7105 deg and gamma = 36.7057 deg reproduced.
- b4 Remark 4.6 (FULL-RING slot square avoiding Goebel's four points for g > sqrt2 - 1): geometry re-checked.
- b4's D+ numbers are reproduced exactly: Cantrell 0.026349, L3 0.010075, and the level tightness of B000-B015. Tight-level counts are robust to a 10 deg grid (L0 31/85, L1 77/85, unchanged).
- No configuration below U was produced by any of my computations. They produce only lower bounds and six-square configurations, so no ALERT was needed.

## summary
Referee result: B1's mathematics is correct and needs only minor repairs; B4's theorems are correct, but its central verdict that the level-0 route is dead is refuted (FLOAT evidence, the same level as B4's own claim).

**B1 (chain_lemma.tex)**
- Theorem 5.2 is valid: the chain value is a lower bound on L for every family of unit squares in the container, even without disjointness.
- The proofs of Lemmas 2.3-3.3, Corollary 3.4, Proposition 5.7 and Theorem 6.4 all check out.
- Two checks were redone with my own code:
  - E1 forcing margins (vertex projection, 60 digits): 0.0557998465751972 binding, then 0.268158661659293, 0.72357323317962, 0.871948073543497 and 1.0.
  - E1 chain identities: zero in Q(t) (sympy).
- Adversarial searches against Theorem 6.4 found no violation.
- Repairs needed:
  - Theorem 5.4's "only if" fails literally at psi = 0 or 90 deg; I have an explicit two-square counterexample.
  - The LP-relation remark and the "L3, M2, Cantrell have none" statement hold only for B1's three-direction grammar.
  - A numeric sentence in Corollary 3.4 goes beyond its own hypotheses (the inequality still holds numerically).
  - The claim about the classical proofs is a literature reading and should not be labelled BEWIESEN.

**B4 (forcing.tex)**
- Theorems 2.2, 3.4 and 3.7 and Lemmas 3.1-3.2 are correct. Theorem 3.7 is global in L and theta, but only for exact angle patterns.
- The Cantrell and L3 closed forms match my own tree evaluation to 1.8e-40.
- **Main finding:** B4's level-0 slacks (Cantrell 0.0263, L3 0.0101) come from its finite direction set (axes plus face normals). B4's own Definition 2.1 allows any directions. Adding one direction that is not a face normal gives:

| Basin | Margin L-U | B4 level-0 slack | Extra direction | New level-0 slack |
|---|---|---|---|---|
| Cantrell | 0.004595 | 0.0263 | 27.5 deg (robust link, gap 0.0185) | 0.002428 |
| Cantrell | 0.004595 | 0.0263 | 27.12 deg (refined) | 0.000677 |
| L3 | 0.003045 | 0.0101 | 132.5 deg (link gap 0.0144) | 0.001975 |

  - Two independent code paths agree to 1e-10: B4's DP (vendored copy, with a Dinkelbach re-selection step), and my own DP with bisection and a different direction set.
  - Validity controls pass: the E1 bound equals U, and 10 dilated feasible packings give no violations.
- **Consequences for B4:**
  - Conjecture 4.2 is not refuted by Cantrell or L3.
  - The conclusion "no level-0 argument can work near Cantrell or L3" is contradicted.
  - The abort verdict "dead in level-0 form" rests on this artefact. The criterion was applied openly, but on artefactual evidence.
- **Census over 85 catalogue basins below 4.70 with a 10 deg grid:** the tightness levels are unchanged (L0 31, L1 77). Level-0 slacks drop by a median factor of 0.37 and by up to 100x; slack is at or below the margin for 81 of 85 basins, up from 74.
- **Further overstatements in B4:**
  - "One angle bound each": F_L3 depends on two angles, dF/dtheta = -0.055, and its minimum over the domain is 4.571.
  - Conjecture 4.3's thresholds were fitted to the data, and the census is biased.
  - "Level infinity always tight at KKT points" is not proved.
  - Back-pointer cycles can corrupt the size and level read-outs.

**Unfinished**
- A tightness census with grids finer than 10 deg.
- Refinement for L3 (stopped for time).
- Exact or interval re-evaluation of the new level-0 certificates; like B4's numbers, they are FLOAT.

All files are in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/rev-b1-b4 (STATE.md, MANIFEST.json with 53 SHA-256 hashes, code/, runs/). The key files are code/my_level0.py, code/confirm_minimal.py, runs/tree_B006_27.12.txt, runs/tree_B004_132.5.txt and runs/census_grid10_summary.json.

## independent_checks_run
- code/dinkelbach_level0.py: B4 DP (vendored copy) plus Dinkelbach re-selection; Cantrell and L3 level-0 with D+ and with a 10 deg grid (runs/dinkel_B006.json, dinkel_B004.log)
- code/my_level0.py + run_my_level0.py: independent level-0 DP (own vertex projections, own direction set, value iteration with bisection on G(L)); reproduces 0.026349/0.005576 (Cantrell) and 0.010075/0.004755/0.002314 (L3) (runs/my_level0_*.json)
- code/grid_fine.py and grid_refine.py: 2.5 deg grid and local direction refinement; Cantrell 0.002428 -> 0.000677, L3 0.001975 (runs/gridfine_*.json, refine_B006.json)
- code/confirm_minimal.py: own DP restricted to axes, face normals and the incumbent's directions confirms 0.0024280, 0.0019749 and 0.0006770 (runs/confirm_*.json)
- code/print_tree.py: human-readable level-0 trees with every link gap recomputed (runs/tree_B006_27.5.txt, tree_B006_27.12.txt, tree_B004_132.5.txt)
- code/validity_grid.py: grid-augmented bound on E1 (= U, G = 3e-14) and on 10 dilated feasible packings (0 violations) (runs/validity_grid10.json)
- code/census_grid.py: 85 catalogue basins below 4.70, levels 0 and 1, D+ versus D+ plus 10 deg grid (runs/census_grid10_k1.json, census_grid10_summary.json)
- code/tree_verify.py + dag_check.py: back-pointer DAG acyclicity and independent re-evaluation of B4 certificates for B000-B015 (runs/dag_check.json); cycle detected with grid directions
- code/b1_checks.py: E1 margins for all 8 candidate relations of the 5 chain pairs (60-digit vertex projection), E1 nine-residual tightness, Theorem 5.4 psi=0 counterexample, Corollary 3.4 range scan (runs/b1_checks.json)
- code/e1_qt_identity.py: sympy check that the five E1 chain relations are identically 0 in Q(t) (runs/e1_qt_identity.json)
- code/words_check.py: independent node-by-node evaluation of the Cantrell and L3 word trees against the closed forms; monotonicity, U-crossings, 2-angle dependence and domain minimum of F_L3 (runs/words_check.json)
- code/adv_tests.py, adv_t64b.py, adv_t64c.py: random and Nelder-Mead adversarial searches against b4 Theorem 3.7 and B1 Theorem 6.4(i)/(ii) (runs/adv_tests.json, adv_t64b.json, adv_t64c.json)
- Hand re-derivation of the proofs of B1 Theorems 5.2, 5.4, 6.4, Lemmas 2.3-3.3, Corollary 3.4, Proposition 5.7; b4 Theorem 2.2, Lemma 2.3, Lemmas 3.1-3.2, Theorems 3.4 and 3.7, Propositions 3.9-3.10, Remark 4.6

## per_item
- {"item": "B1 Thm 5.2 layered-chain lemma (chain(P) <= L for every packing)", "verdict": "accepted", "reason": "The proof is correct and needs neither disjointness nor tau=0. My independent level-0 DP (a larger grammar) passes the validity controls."}
- {"item": "B1 Thm 5.4 equality characterisation", "verdict": "accepted-with-repairs", "reason": "The literal 'only if' fails at psi in {0, pi/2} because of zero-coefficient branches; there is an explicit two-square counterexample."}
- {"item": "B1 Lemmas 2.1-2.6 (SAT, same-angle dichotomy, vertex-on-face, deviation)", "verdict": "accepted", "reason": "Proofs checked. The Minkowski-difference SAT argument and the deviation bound are correct."}
- {"item": "B1 Lemmas 3.1-3.3, Cor 3.4 (bend, staircase, tilted 2-stack, V-shape)", "verdict": "accepted-with-repairs", "reason": "The algebra was re-derived and is correct. The E1 numeric sentence in Cor 3.4 exceeds its eta=15 deg hypotheses, although the inequality still holds numerically. Strictness needs Delta tan delta <= 0 or small |Delta|."}
- {"item": "B1 Prop 5.7 chain types", "verdict": "accepted", "reason": "Derivative and minimum 5/2 + sqrt17/2 re-derived."}
- {"item": "B1 Prop 5.8 E1 chain-tight, identities in Q(t)", "verdict": "accepted", "reason": "Independently re-verified: sympy identities are all 0, and 60-digit residuals are <= 1.3e-60. This is a property of the parametrisation, not a family of packings."}
- {"item": "B1 Remark 5.6 (LP, tree-shaped dual; L3/M2/Cantrell have none)", "verdict": "accepted-with-repairs", "reason": "'chain <= LP' needs tau=0 and an augmented LP. The non-tightness statements are specific to B1's grammar (M2 is level-0 tight in b4)."}
- {"item": "B1 Prop 6.3 margins at E1", "verdict": "accepted", "reason": "Independent 60-digit vertex-projection recomputation matches every digit shown (binding margin 0.0557998465751972)."}
- {"item": "B1 Thm 6.4 local forcing + local chain inequality", "verdict": "accepted", "reason": "Proof checked and no adversarial violation found. Scope caveat: the uniform ball excludes E1's own slide family."}
- {"item": "B1 claim 'classical proofs never force a chain' (BEWIESEN)", "verdict": "not-established", "reason": "This is a literature interpretation (Goebel's original not consulted); the label should be EXTERN/VERMUTUNG."}
- {"item": "b4 Thm 2.2 validity of mechanisms; Lemma 2.3", "verdict": "accepted", "reason": "Proof checked. m is superadditive, the R3 identity is exact and the closing step is correct."}
- {"item": "b4 Lemmas 3.1-3.2, Thm 3.4 (octagon, link forcing, positional forcing)", "verdict": "accepted", "reason": "Proofs are correct given B1's SAT lemma."}
- {"item": "b4 Thm 3.7 E1-word forcing; Cor 3.8", "verdict": "accepted", "reason": "Proof correct and margins independently reproduced; no adversarial violation. It requires the exact angle pattern (measure zero); the 'equality along E1's one-parameter family' wording needs fixing."}
- {"item": "b4 Props 3.9/3.10 Cantrell and L3 words", "verdict": "accepted-with-repairs", "reason": "Closed forms correct (tree = closed form to 1.8e-40). The claim that each reduces to 'one angle bound' is overstated for L3, which is two-angle (min F_L3 = 4.571)."}
- {"item": "b4 Lemma 4.1 usefulness", "verdict": "accepted", "reason": "The lemma is trivially true, but its application to Cantrell and L3 is refuted (next items)."}
- {"item": "b4 Conj 4.2 status 'WIDERLEGT (FLOAT)'", "verdict": "refuted", "reason": "Level-0 mechanisms with one non-face-normal direction reach slack 0.000677 (Cantrell) and 0.001975 (L3). Both are <= 0.01, so these basins do not refute the conjecture. Two independent code paths agree."}
- {"item": "b4 'no level-0 argument can prove L>=U near Cantrell or L3' / abort verdict 'dead in level-0 form'", "verdict": "refuted", "reason": "Level-0 slack is below the margin at both basins (0.000677 < 0.004595 and 0.001975 < 0.003045), including robust variants with positive link gaps (0.002428 and 0.001975). The abort premise was a direction-set artefact."}
- {"item": "b4 Conj 4.3 and L0/L1/L2 taxonomy", "verdict": "not-established", "reason": "Tightness levels survive a 10 deg grid, but the motivating slack magnitudes do not. Thresholds are post hoc, the evidence covers only KKT points near a biased catalogue, and parts (c) and (d) are untested."}
- {"item": "b4 search results (nothing below U, funnel to E1/Burns)", "verdict": "accepted", "reason": "Accepted as FLOAT with local and biased coverage. They do not support global statements."}
- {"item": "b4 Prop 4.5 / Remark 4.6 FULL-RING", "verdict": "accepted", "reason": "The slot-square geometry was re-checked. Prop 4.5 is trivial given s(5) (EXTERN)."}
