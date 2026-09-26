# Result: b2-chain-census

## label
b2-chain-census

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census

## milestones
- {"name": "B-M2 chain census + taxonomy delivered", "reached": true, "detail": "taxonomy.md (answers to (1)-(4), definitions, per-basin table of 86 basins below 4.70), census.json (194 records), MANIFEST.json (SHA-256 of 48 files). Wall-clock about 45 min of the 180 min budget."}
- {"name": "(1) best layered chain + slack for every basin", "reached": true, "detail": "Four chain grammars were run on all 191 catalogued basins with L <= 4.75, plus E1exact, BurnsF2 and one new level X000. C1 is straight with axis anchor blocks, C2 is straight with pinned anchors, C3 is multi-angle with corner turns, C4 is multi-angle with off-corner turns. Slacks are in census.json and out/table_below_4p70.md."}
- {"name": "(2) KKT stress decomposition", "reached": true, "detail": "Computed the max-support stress, all square-minimal translational (fixed-angle) and full (torque-balanced) L-stresses by MILP (enumeration exhausted in 85/86 and 86/86 cases), and the pocket decomposition alpha. Lemma 1 shows there are no cycles."}
- {"name": "(3) taxonomy of L-determining mechanisms", "reached": true, "detail": "Five classes: S straight 19, B forked/block-turn 12, G multi-group 7, n near-tight 11, N coupled networks 37 (below 4.70). L3, M2, Cantrell and 4.693989 are described explicitly (force graphs, figure out/mechanisms.svg|png)."}
- {"name": "(4) is slack < 0.01 for all basins below 4.70", "reached": true, "detail": "No, but almost. Best layered-chain slack is < 0.01 for 83/86. Exceptions: L3 4.678575 (0.0101), Cantrell 4.680125 (0.0263), 4.693989 (0.0730). Straight-only slack > 0.01 for 27/86."}
- {"name": "exact E1 chain identity", "reached": true, "detail": "The four chain links vanish identically as rational functions of t (sympy, exit 0)."}
- {"name": "exact Burns chain identity", "reached": false, "detail": "Only interval/high precision. Krawczyk certifies a unique exact solution of Burns's core contact system plus 4 pins in a box of radius 1e-70. Its L agrees with the quintic root to 91 digits and the chain identity is enclosed in [-1.1e-69, 1.1e-69]. Exact equality of the block angles is not proved."}

## claims
- {"claim": "Lemma 1: set v = dilation field (x, y, 0, L) and d_k = grad g_k . v for every active vertex-on-edge or vertex-on-wall row. Then d_k >= 1/2 > 0, and every stress lam in P (full KKT) or P_T (translational) satisfies sum lam_k d_k = L. So both stress polytopes are bounded, no nonzero self-stress exists (no cycles in the flow decomposition), and lam_k <= L/d_k is a valid big-M.", "status": "BEWIESEN", "evidence": "Proof written out in taxonomy.md section 2. Numerically consistent: min d_k = 0.5 over all rows of all basins, and the identity holds to 4e-15 on 20 random vertices of P and P_T for E1 (check_e1_structures.py, CHECK_OK).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/taxonomy.md", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/check_e1_structures.log"]}
- {"claim": "E1 contains the diagonal chain BL corner -> axis 2-stack {2,6} -> 3 -> 8 -> 0 -> corner square 14. In the SOLUTION-tex parametrisation (as transcribed in probe-local-e1/e1.py) all four link equations vanish identically as rational functions of t, and they sum to L(c+s) = 3+2c+3s. The contact points lie inside the faces (tangential offsets 0.4274 and -0.1509).", "status": "VERIFIZIERT-EXAKT", "evidence": "src/exact_e1_chain.py (sympy) exits 0; log in out/exact_e1_chain.log. Independent float re-derivation: the C1 scan finds this chain at phi = 50.1950410202 deg with slack -1.8e-15 on E1exact and on the independently polished catalogue copy B000.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src/exact_e1_chain.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/exact_e1_chain.log"]}
- {"claim": "Burns: a unique exact solution of the stressed-core contact system (30 independent rows plus 4 coordinate pins; the core has a 4-dimensional flex) exists in a box of radius 1e-70 around the 90-digit Newton point. There L = 4.677648294965133020010865243755566551943340251764..., which differs from the real root of W^5-11W^4+41W^3-37W^2-81W+19 by 8e-92, and L(c+s)-(3+2c+3s) is enclosed in [-1.1e-69, 1.1e-69] at block angle 50.3681187724468 deg.", "status": "FLOAT", "evidence": "src/burns_hp.py pins exits 0: Krawczyk K(X) lies inside X with width 6e-89 (mpmath.iv, one code path, not independently re-checked). All chain links are among the certified equations. The equal-angle rows are linearly dependent at the solution, so exact parallelism, and hence the exact identity, is not proved.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/burns_hp_pins.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src/burns_hp.py"]}
- {"claim": "E1's translational stress has exactly three square-minimal L-determining structures. The first is the 6-square chain {0,2,3,6,8,14}. The other two are 10-square pocket networks through square 7, along the other block normal 140.195 deg and 7's normals 36.62/126.62 deg. The torque-balanced stress has the unique minimal support of all 16 non-rattler squares.", "status": "FLOAT", "evidence": "MILP enumeration was exhausted. Plain-LP delete-one re-check (check_e1_structures.py, CHECK_OK): each structure carries a translational stress, no delete-one subset does, and none carries a full stress; the 16-core does and no delete-one subset does.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/census.json"]}
- {"claim": "In every torque-balanced E1 stress the straight chain can be split off with weight at most alpha = 0.1231 (virtual-work share), so the pocket structures carry at least 87.7%. This matches the V-slope ratio of arch-structural, 0.10/(0.70+0.10) = 0.125. For Burns alpha = 0.095.", "status": "FLOAT", "evidence": "Pocket-decomposition LP (definition in taxonomy.md section 2), run_census.py pocket_decomp.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/census.json"]}
- {"claim": "Among 86 basins below 4.70 (85 catalogued plus new level 4.682461): 38 have a tight layered chain (19 straight S, 12 forked/block-turn B, 7 multi-group G), 11 are near-tight (slack 1e-6..1e-4) and 37 have none (class N, best slack in [2.9e-4, 7.3e-2], median 4.3e-3). Below 4.69 (41 basins): S 8, B 10, G 6, n 4, N 13.", "status": "FLOAT", "evidence": "Chain grammars C1-C3 with 1e-7 tolerance (aggregate.py -> census.json). Tolerances 1e-6 and 1e-8 change no N assignment; only 5 S/n boundary flips (tolcheck.json).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/census.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/table_below_4p70.md"]}
- {"claim": "Chain slack < 0.01 does NOT hold for all basins below 4.70. The best layered chain has slack >= 0.01 exactly for L3 4.678575 (0.0101), Cantrell 4.680125 (0.0263) and 4.693989 (0.0730). With straight chains only, 27/86 basins have slack > 0.01 (max 0.073).", "status": "FLOAT", "evidence": "census.json fields best_chain_slack and best_straight_slack.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/census.json"]}
- {"claim": "Mechanisms of the next competitors. M2 4.678926 is a tight forked diagonal chain: 3 block squares plus the TR corner square along u = 40.5 deg, fed at a block square by a left-wall push and a u_perp push from the bottom row (8 squares, 2 corner turns). L3 4.678575 is two coupled parallel diagonal chains; one runs through the 36.14 deg pocket square, and they are coupled at a bottom-row square. Cantrell 4.680125 is a symmetric arch of two multi-angle chains (+-37.05 deg) meeting at the top-middle axis square. 4.693989 is a laterally braced kinked diagonal chain.", "status": "FLOAT", "evidence": "Minimal translational structures and their force graphs (src/showstruct.py); figure out/mechanisms.svg|png.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/mechanisms.png", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/taxonomy.md"]}
- {"claim": "The C1 straight chain with axis anchor blocks is tight for exactly E1, Burns (3 variants), 4.697765, 4.698453 and 4.698617. This is the same set probe-structure's integer-identity search found. The other straight-tight basins (44.3 deg family etc.) need a pinned tilted anchor square (C2).", "status": "FLOAT", "evidence": "census.json straight_axisanchor vs straight_pinned. Cross-check against probe-structure chains2.py and arch-structural batch.json chain_tight.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/census.json"]}
- {"claim": "In 78/86 basins below 4.70 the torque-balanced stress has a unique minimal support: the whole stressed core (11-17 squares). The translational stress has 2-11 minimal structures of 6-14 squares.", "status": "FLOAT", "evidence": "MILP enumerations with a rigorous big-M from Lemma 1.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/census.json"]}
- {"claim": "With off-corner turns allowed (grammar C4), the chain is tight for 84/86 basins below 4.70, including L3, Cantrell and 4.693989. The exceptions are 4.688090 (needs vertex-vertex disjunctions) and 4.698576 (0.0035). So the informative distinction is corner turns versus 2D-pinned squares.", "status": "FLOAT", "evidence": "src/multichain_exact.py, src/run_c4.py -> out/c4.json.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/c4.json"]}
- {"claim": "Re-polishing the 228 arch-structural census rows below 4.70 that are not on a basins_all level gives 227 KKT points. All lie on catalogued levels except one new level, 4.682461120 (class N, slack 1.1e-3). No configuration had side < U.", "status": "FLOAT", "evidence": "src/archcheck.py with probe-structure SLSQP polish and a full-stress LP KKT test (out/archcheck_w*.jsonl). The minimum re-polished L equals U, so no ALERT file was needed.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/archcheck_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/out/archcheck_w1.jsonl"]}

## open_issues
- Exact Burns chain identity: only interval-certified to 1e-69. The equality of the three block angles (parallel face-face links) needs Burns's algebraic contact system.
- Class boundaries (tight <= 1e-6, near-tight <= 1e-4) are conventions. Five basins with slack 1e-6..1e-5 flip between S/B and n under a change of tolerance or grid.
- Three basins below 4.70 (B024, B029, B041) needed both vertex-vertex disjuncts in the stress LP, so their stress data are less reliable. B145 (4.7226, above 4.70) threw an exception in pass 1.
- The catalogue is biased (cons-sym / E1-seeded). The census only re-analyses known KKT points plus the 228 arch-structural re-polishes. Completeness is strand C's job.
- C3 corner-turn grammar vs C4 off-corner grammar: C4 is almost always tight, so it is uninformative. No intermediate grammar (for example 2D pinning of at most one square) was tested.
- Minimal supports are enumerated by square sets, not row-level vertices. The torque-balanced decomposition into P_T vertices is only characterised via alpha for the best chain.

## summary
What was done. For every catalogued KKT basin (191 with L <= 4.75 from probe-structure's basins_all.json), plus the 80-digit E1, the rational Burns F2 packing and one new level found by re-polishing the arch-structural census, I computed two things.

(a) The best layered chain, under four grammars:
- C1: straight chain in a direction u, anchored at container corners through axis anchor blocks (DP on potentials; this reproduces the 2-stack contribution c+2s exactly);
- C2: straight chain with pinned tilted anchors;
- C3: multi-angle chain whose turns happen at a corner shared by the incoming chains;
- C4: multi-angle chain with turns anywhere on a square.

(b) The KKT mechanism. I computed the max-support stress (vertex-vertex contacts treated as disjunctions), then enumerated all inclusion-minimal square sets carrying a full (torque-balanced) or translational (fixed-angle) L-stress. The MILP big-M is rigorous. The pocket decomposition alpha is the largest weight with which a chain can be split off a torque-balanced stress.

Proved (BEWIESEN, Lemma 1): with the dilation field v, every active row has d_k = grad g_k . v >= 1/2, and every stress satisfies sum lam_k d_k = L. So the stress polytopes are bounded and the flow decomposition has no cycles, only wall-to-wall structures.

Exact (VERIFIZIERT-EXAKT): E1's four chain links are identically zero as rational functions of t.

Burns (FLOAT, interval): Krawczyk certifies an exact solution of its core contact system within 1e-70. Its L matches the quintic root to 91 digits, and the chain identity is enclosed to 1e-69. Exact equality of the block angles is still open.

Results (FLOAT):
- E1 and Burns reproduce "chain + pocket". In E1 the 6-square straight chain is the unique smallest translational structure. The pocket consists of two 10-square networks through square 7 along the anti-diagonal block normal 140.2 deg. The torque-balanced stress needs all 16 non-rattler squares, and the chain can carry at most alpha = 12.3% of the virtual work, close to the V-slope ratio 0.125. Burns: same chain, alpha = 9.5%.
- Below 4.70 (86 basins) the classes are:
  - S, straight-tight: 19 (E1, Burns x3, the 44.3 deg family, the 38 deg family);
  - B, forked/block-turn: 12, including M2 and 4.681690;
  - G, multi-group: 7;
  - n, near-tight: 11;
  - N, no tight corner-turn chain: 37, including L3 (0.0101) and Cantrell (0.0263).
- Answer to (4): the best layered-chain slack is < 0.01 for 83/86 basins. The exceptions are L3, Cantrell and 4.693989 (0.073). Straight-only slack exceeds 0.01 for 27/86 basins.
- What fixes L without a straight chain:
  - M2: a forked diagonal chain, wedged at a block square from the left wall and from the bottom row along u_perp;
  - L3: two coupled parallel diagonal chains, one through the pocket square, coupled at a bottom-row square;
  - Cantrell: a symmetric arch of +-37 deg chains meeting at the top-middle square;
  - 4.693989: a kinked, laterally braced chain.
- Anchors are always container corners reached through x/y wall chains.
- With off-corner turns (C4), 84/86 basins become tight, so C4 is essentially the fixed-angle LP. The real content is corner turns versus 2D-pinned squares.
- Cross-check: C1-tight = {E1, Burns, three 38-deg basins}, exactly the set that probe-structure's integer-identity search found.
- Of the 228 re-polished arch-structural rows, all but two land on catalogued levels: one reaches a new level (4.682461) and one never becomes KKT. No side < U appeared.

Unfinished: an exact Burns identity; an intermediate grammar between C3 and C4; row-level vertex decomposition of the torque-balanced stress.

## key_numbers
- U = 4.675530093604550951634 (E1): chain {2,6|3,8,0|14} exact; alpha_E1 = 0.1231 (V-slope prediction 0.125)
- Burns L = 4.6776482949651330200108652437555665519433402517642... (Krawczyk radius 1e-70; minus quintic root = -8e-92); block angle 50.3681187724468 deg; alpha_Burns = 0.095
- Basins below 4.70: 86 (80 levels): S 19, B 12, G 7, n 11, N 37; below 4.69: 41: S 8, B 10, G 6, n 4, N 13
- Best layered-chain slack >= 0.01 only for L3 4.678575 (0.0101), Cantrell 4.680125 (0.0263), 4.693989 (0.0730)
- Straight-chain slack > 0.01 in 27/86 basins below 4.70 (11/41 below 4.69); N-class best slack in [2.9e-4, 7.3e-2], median 4.3e-3
- Full-stress unique minimal support = whole stressed core in 78/86 basins; translational minimal structures: 2-11 per basin, 6-14 squares
- C4 (off-corner turns): tight for 84/86 basins below 4.70
- New KKT level from arch-structural re-polish: 4.682461120 (class N, slack 1.1e-3); min re-polished L = U
- M2 4.678926: forked chain, 8 squares, 2 corner turns, alpha 0.847; L3: 10-square coupled chains; Cantrell: 9-square arch

## next_steps
- Exact Burns chain identity: derive Burns's algebraic contact system (degree-5 L) and verify the block-angle equalities and chain links in the number field.
- Formalise the three sharp grammars as lemmas: DIAGONAL-CHAIN (S; for E1/Burns/38-deg family), FORKED-CHAIN (B; the M2 family), and a coupled-chain / 2D-pinning lemma for the N networks (9-12 squares).
- Combine the S-class chain with MAX-TILT: every non-straight-tight basin lies >= 0.0030 above U, so the E1/Burns word plus a pocket inequality is the natural local route. Measure the margin by which the B/N mechanisms exceed U under perturbation.
- Define an intermediate grammar (corner turns plus at most one 2D-pinned square) and test whether it closes class N with small structures.
- Feed the class labels and minimal structures to strand C (E1-blind search) as a completeness check: any new basin below 4.69 should be classified with this pipeline (run_census.py + run_chains2.py).

## route_assessment
Chain forcing is alive as a LOCAL route, not as a global mechanism.

Evidence for:
- The E1 and Burns chain is exact (E1: VERIFIZIERT-EXAKT; Burns: interval to 1e-69).
- It is the unique smallest translational structure of both.
- The two lowest catalogued levels are exactly the straight-chain-tight ones.
- Every basin that is not straight-tight lies at least 0.0030 above U (L3 is the lowest).
- The V-slope picture is quantitatively consistent with the stress decomposition (alpha 0.123 vs 0.125 predicted).

Evidence against a global chain-forcing theorem:
- In the torque-balanced stress the chain carries only about 12% (E1) or 9.5% (Burns). The pocket dominates and involves every load-bearing square (unique full support = whole core in 78/86 basins).
- Only 19/86 basins below 4.70 are straight-tight.
- The next three competitor levels are fixed by different mechanisms: M2 by a forked chain, L3 by coupled chains, Cantrell by an arch.
- 37/86 basins need off-corner turns, i.e. 2D pinning of a square, with minimal networks of 9-12 squares.
- Allowing off-corner turns makes almost everything tight (84/86), so no single 1D projection grammar captures L globally.

Recommendation: use DIAGONAL-CHAIN plus MAX-TILT inside the E1/Burns word, with the 0.003 margin to L3, and handle the other words by other means (fixed-angle LP / branch-and-bound).
