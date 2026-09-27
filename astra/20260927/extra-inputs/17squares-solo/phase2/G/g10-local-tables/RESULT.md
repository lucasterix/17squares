# RESULT g10-local-tables (final, attempt 3)

label: g10-local-tables
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables
wall-clock: attempt 1 20:01-21:05 (26 Sep), attempt 2 22:57-02:30, attempt 3 03:53-07:28 (27 Sep); each restart followed a usage-limit kill.
CPU: about 6.2 CPU-h of 8 (attempts 1+2 about 4.56 h; attempt 3 1.64 h, from the JSONL time fields plus checks).
No packing with side < U was found or computed (no ALERT).

## gate_report
tables certified=9 [T1 OCT (MacIver H), T2 WALL, T3 CHORD, T4 PAIR-LIN, T5 PAR2, T6 FORCE/EMPTY, T8 CORNER2 (max dist >= 0.87292, VERIFIZIERT-EXAKT), T9 TIGHT+CHAIN, T10 LOC/E1-window (mod LOCAL-E1); T7 = B1 chain lemma cited; no genuine 3-square table]; assembly LP: E1-type = exact at fixed angles (U to 4e-12, r<=0.25), certified tightening loss 1.9e-6 (r=.05,w=.01) / 1.4e-10 (r=w=.01), E1 windows certified r=w=0.03 (7 chains) and core positions 0.05 / angles 0.03 with non-core 0.1 + rattler any angle (47+47 chains), 0.04/0.05 open at 151 chains; Burns-type = separated from U (single chain w*=1/30 at r=1/20; r=0.1,w=0.01 with 1 pair split; certified accuracy <=1.3e-3), L3/M2/Cantrell/S007 likewise (w* 1/50..1/30, accuracy 7e-5..1.4e-3), 2w* windows open after ~200 chains; far profiles = all 69 KKT basins (gap 0.002-0.08, scaled references) separated: reach w* median 1/30 rad (gap<0.02), 1/20 (0.02-0.04), 1/12-1/8 (beyond), FLOAT law w* ~ 0.48 gap^0.57, r* 0.05-0.3 at w=0.01; window cost 1 / 26 / >800 chains at 1 / 2 / 3 w*; word-fixed reach only x1.67; 448 certificates, all accepted by the independent checker (after an EMPTY-leaf checker fix, negctl 10/10); verdict = YES locally (all 136 pairs at once, exact at fixed angles, accuracy 1e-6..1.4e-3 on boxes w<=0.02), NO as a global cover (reach a few degrees per square, ~1e13-1e23 angle cells): a deep-node/window certifier behind an angle- and word-localising top layer. CPU ~6.2 h of 8.

## What attempt 3 added
1. E1 windows from attempt 2's last queue: core centres +-0.05, core angles +-0.03, non-core 2,4,13 +-0.1/+-0.1, rattler 9 +-0.1 at any angle (two halves of the period): 47 + 47 chains, both closed; rattler +-0.3 rad: 72 chains, closed. The independent checker accepts all of them.
2. Reach scan over 69 KKT basins (gaps 0.002-0.080). The reference is the basin with its centres scaled by U/L_k. The angle reach w* at r = 1/20 has median 1/30 rad for gaps below 0.02, 1/20 for 0.02-0.04, 1/12 for 0.04-0.05 and 1/8 for 0.05-0.09 (maximum 1/5). FLOAT fit: w* ~ 0.48 gap^0.57. The position reach at w = 1/100 is 1/20 (Burns, M2) to 3/10 (far basins). 184 exact certificates, all accepted by the checker.
3. Anchoring artefact, found and removed. Boxes at the absolute basin poses close trivially when gap > r, because the wall rows alone force L >= about L_k - r. That first scan was discarded; its 83 certificates are valid but trivial and sit in certs/reach_unscaled/.
4. Window trees beyond the reach cost a lot. Basin 87: 1 chain at w*, 26 at 2w*, more than 800 at 3w* (budget-800 run open: 374 closed leaves, 1943 s). Basin 150 and Burns stay open at 2w* after about 200 chains. The splits are about half pair splits and half angle splits, and the angle splits fall on about 5 squares. FLOAT rule: cost grows at least like (W/w*)^6 between w* and 3w*.
5. Word-fixed reach (FLOAT study; conditional, so no certificates exported). All root-unforced pairs (104-133 of 136) are fixed to the basin's best separating option. The reach then gains only a factor of 1.67 (median; range 1-2.5): 1/20 for gaps below 0.011, 1/12 for 0.013-0.031, 1/8 up to 0.056, 1/5 beyond. So the reach is limited mainly by the angle-position linearisation, not by the choice of separating axes.
6. Checker fix. 2 of the 185 new certificates were first rejected because check_node.py crashed (KeyError) on a node certificate whose whole tree is an EMPTY leaf, i.e. a pair with no possible separating option; the primary writes no wall lines for such a node. The fix verifies that claim directly with the checker's own interval FORCE test. Negative controls 10/10 (far pair, enlarged box, bad index, moved square are all rejected by the intended checks). After the fix both certificates are accepted, and a regression run on 15 old certificates found 0 bad. Further negative controls on the new certificates: chain 10/10, tree 6/6.
7. The tex (tex/local_tables.tex, .pdf) has a new section on reach, window cost and the word-fixed study, generated tables, an updated verdict, and a remark on the SEMI-E1 status.

## Summary
G10 tested R3, the Kepler / Hales-Kusner style assembly of certified local tables. The work ran over three attempts; the two restarts followed usage-limit kills.

Library. Nine certified tables on at most two squares plus walls: T1 octagon/SAT with MacIver's H; T2 wall; T3 certified chords of omega and H; T4 McCormick pair linearisation; T5 parallel-pair union PAR2; T6 FORCE/EMPTY option exclusion; T8 CORNER2; T9 bound tightening under the target cut with the CHAIN theorem; T10 localisation into LOCAL-E1. B1's chain lemma (T7) is cited. T8 CORNER2 says that of two squares in a quadrant, one has distance >= 0.87292 from the corner. It is VERIFIZIERT-EXAKT and improves the repo's proved 0.86. No genuine 3-square table was certified. At fixed angles, pair rows with exact disjunctive branching are already exact. With angle freedom the remaining loss is the angle-position linearisation, which triple rows do not remove.

Assembly. Node LPs over all 17 squares include all 136 pairs, with exact dual/Farkas certificates and an independent mpmath.iv checker.
- E1: the LP is exact at fixed angles. Certified tightening brings the loss to 1e-6..1e-10 near E1. E1 windows are certified (with LOCAL-E1) for the core within 0.03 in position and angle, and for core positions 0.05 with angles 0.03, the non-core squares within 0.1 and the rattler at any angle. This independently cross-checks SEMI-E1 (now proved by S1.3) on a restricted domain.
- Near-miss types (Burns, L3, M2, Cantrell, S007) are separated from U with certified accuracy 7e-5..1.4e-3.

New in attempt 3.
- Reach scan over 69 KKT basins. The references are scaled, because absolute-position boxes close trivially when gap > r. One chain closes boxes of all 17 squares with angle half-width w* of median 1/30 rad (gap < 0.02), 1/20 (0.02-0.04) and 1/12-1/8 beyond. FLOAT law: w* ~ 0.48 gap^0.57. The position reach is 0.05-0.3.
- Window trees beyond w* explode: basin 87 needs 1, 26 and more than 800 chains at 1, 2 and 3 w*.
- Fixing the word (all ambiguous pairs) gains only a factor of 1.67 in reach. The limit is the linearisation, not the combinatorics.
- 184 new scaled-reference certificates. The checker first crashed on 2 certificates whose root node tree is an EMPTY leaf. This was fixed, with negative controls 10/10 and a regression run. All 448 certificates are now accepted.

Verdict. Assembled local tables give node bounds that include all pairs, are exact, and are accurate to 1e-3 or better on boxes of a few degrees and a few hundredths. That makes them a strong deep-node/window certifier, but not a global cover: about 1e13-1e23 angle cells would be needed. The open problem is the top layer that localises angles and words. Together with the S2.3 and g8 NO-GO results, that is where the global effort must go.

## Milestones
- Library T1-T10 with proofs (tex): reached (attempts 1-2).
- CORNER2 at 0.87292, two code paths: reached.
- Assembly LP on E1 / Burns / near-miss / far data with exact certificates: reached.
- E1 windows (0.03; 0.05/0.03 with non-core 0.1 and rattler free): reached.
- Reach law over 69 basins (attempt 3): reached.
- Window cost growth and word-fixed study (attempt 3): reached.
- Independent checker on all 448 certificates, negative controls: reached (after the EMPTY-leaf fix).
- Genuine 3-square table: NOT reached.

## Corrections to prior work
- Attempt 2's report named slot/pocket confinement as the missing piece for SEMI-E1(0.03). S1.2b/S1.2c have since supplied it and S1.3 has proved SEMI-E1(0.03), so the E1 windows are now a cross-check, not a route.
- check_node.py could crash (a false rejection) on node certificates whose root tree is an EMPTY leaf. This is fixed in attempt 3; no earlier certificate had that form, as all 180 passed before the fix.
- A reach measured at absolute basin poses is meaningless when gap > r (translation anchoring). Use scaled references.

## Library (task 1)  -- tex/local_tables.tex (+ .pdf), all hypotheses explicit (closed squares, contact allowed, one D4 normal form, Pythagorean reference angles, rational boxes)
| id | statement (short) | vars | method / status | tight at E1 / Burns |
|---|---|---|---|---|
| T1 OCT | Q(zA,a), Q(zB,b) interior-disjoint iff some face normal n of A or B has n.(zB-zA) >= H(a-b) = (1+omega(a-b))/2 (MacIver H) | 3 | human (SAT), BEWIESEN | every contact (E1: 22 pair contacts, Burns: 12) |
| T2 WALL | Q(z,phi) in {x>=0} iff z_x >= omega(phi)/2 | 2 | human, BEWIESEN | every wall contact (E1 15, Burns 9) |
| T3 CHORD | certified chord underestimators of omega and H on angle intervals (concavity between kinks) | 1 | human + interval instances (arb / mpmath.iv), BEWIESEN + VERIFIZIERT-EXAKT | exact at the reference angle |
| T4 PAIR-LIN | McCormick+Taylor linearisation of option (p,k) on e in [a,b] (asymmetric form) | 6 | human, BEWIESEN | exact at w=0 |
| T5 PAR2 | non-disjunctive union of the two options of parallel squares (asymmetric form) | 6 | human, BEWIESEN | exact at w=0 |
| T6 FORCE / EMPTY | option exclusion on a box by interval evaluation; a pair with no possible option empties the box | 6 | human + interval, BEWIESEN | -- |
| T7 CHAIN (B1) | L(cos psi+sin psi) >= chain_psi(P) (phase 1, cited) | 1-D | BEWIESEN (phase 1) | tight at E1 and Burns; slack L3 0.0102, M2 0.0117, Cantrell 0.0486 (FLOAT); the 2-D assembly is exact at fixed angles and removes this slack |
| T8 CORNER2 | two interior-disjoint unit squares in a quadrant: max_i dist(0,Q_i) >= 21823/25000 = 0.87292 (rho2 = 0.8729246069 float) | 6 -> 2 | 2-D B&B over the angles with exact position elimination (Lemma SUPP); VERIFIZIERT-EXAKT (arb tree 215043 records + mpmath.iv replay, exit 0; negative control R=0.873 fails; FLOAT brute-force check of SUPP 2400 cases, 0 violations) | not tight (slack >= 0.127 at every corner of E1/Burns); improves the repo's proved corner radius 0.86 |
| T9 TIGHT + CHAIN theorem | box reduction under the target cut L <= T by exact duals; chains of reductions + node certificate / splits exclude L <= T on B0 | box | human, BEWIESEN; instances VERIFIZIERT-EXAKT | -- |
| T10 LOC (E1 window) | chain tree whose leaves are closed or localised into LOCAL-E1's chart ball (radius < 1/100) => no packing with L<U in B0 | box | BEWIESEN modulo LOCAL-E1 Thm A; instances VERIFIZIERT-EXAKT | -- |

No genuine 3-square table was certified. At fixed angles the pair assembly with exact disjunctive branching is already exact, so no triple row can improve it. With angle freedom, the word-fixed study shows the loss is the angle-position linearisation, which triple rows do not address. Candidate 3-square tables (CORNER3, the 2/9/13 pocket) are listed under open issues.

## Assembly test (task 2)  -- src/assemble.py (primary), check2/check_node.py + check2/check_chain.py (checker)
LP per node box: variables = centres, angle offsets, L (every pair interface n.(z_j-z_i) is a linear function of them). Rows = WALL (T2/T3) for all 17 squares + PAIR-LIN / PAR2 rows of all FORCED pairs; unforced pairs by exact disjunctive branching (or omitted, a valid relaxation). Leaf bounds = exact Neumaier-Shcherbina dual bounds (Fractions) / Farkas; Lemma TIGHT chains; window trees with pair and angle splits.
- E1-type: at fixed angles the bound = U to 4e-12 for r <= 0.25 (the bound is exact; the equality is FLOAT). Plain loss ~ 5w^2 + 8.4wr (FLOAT). With tightening, loss 1.9e-6 (r=.05, w=.01) and 1.4e-10 (r=w=.01), and the tightened box shows exactly E1's degeneracies. 60/60 annulus boxes are closed. E1 windows (with LOCAL-E1 leaves): r=w=0.03 with 7 chains; core 0.03 + non-core 0.1 + rattler any angle with 45+47 chains; core positions 0.05 / angles 0.03 + non-core 0.1 + rattler any angle with 47+47 chains; r=w=0.04 and 0.05 are open at 151 chains.
- Burns-type and other near-misses (L3, M2, Cantrell, S007) are separated from U. Certified accuracy on r=0.05 boxes: Burns loss < 5.8e-4 (w=.01), M2 in [5.8e-4, 1.15e-3], L3 in [7.2e-5, 1.45e-4], Cantrell (w=.02) in [1.27e-3, 1.41e-3]. Single chains reach w* = 1/30 (Burns, M2, Cantrell, S007) and 1/50 (L3) at r = 1/20. Burns closes at r=0.1, w=0.01 with 1 pair split. The L3 window W=0.05 closes as a tree of 21 chains.
- Far profiles: Cross (4+1/sqrt2) closes at w=1/8 (scaled) / 1/12 (absolute, r<=0.2); F45, L4701, L4700, L4683b, L4688 close at w = 1/50..1/12. Over all 69 basins see the reach law above.

## Verdict (task 3)
Yes locally, no globally.
- The node bounds are global in the pairs: all 136 pairs and all walls in every node, certified exactly.
- They are accurate to 1e-6 to 1.4e-3 on boxes with angle half-width 0.01-0.02, enough to separate every near-miss type and every basin of the catalogue from U, and to certify E1 windows of radius 0.03.
- Reach: one chain handles angles of +-(1/50..1/5) rad and positions of +-(0.05..0.3). The cost grows at least like (W/w*)^6 beyond that (basin 87: 1, 26, >800 chains at 1, 2, 3 w*). Fixing the word gains only a factor of about 1.7.
- They are therefore a deep-node / window certifier after localisation, not a global cover. Covering the angle space alone would take about 1e13-1e23 such cells. With S2.3 (fixed-angle cell tree >= 1e14 nodes) and g8 (occupancy-first not viable as the top layer), the open problem sits in the top layer: pinning most angles (which squares are tilted, the others nearly axis-parallel) and the word before any box work.

## E1 windows and SEMI-E1
Certified (VERIFIZIERT-EXAKT instances; BEWIESEN modulo LOCAL-E1 Thm A): no packing of 17 unit squares in [0,L]^2 with L < U has a labelling where the 13 core squares are within 0.03 (centre, sup norm) and 0.03 rad of E1's poses, or within 0.05 (centres) and 0.03 rad (angles), provided squares 2, 4, 13 are within 0.1 / 0.1 rad and the rattler 9 is within 0.1 at any angle. SEMI-E1 at 0.03 has meanwhile been established by S1.3 (Theorems C, D; non-core squares free). These windows are an independent cross-check on their restricted domain, and they reach 0.05 in the core positions. Remark (tex): SEMI-E1 Thm C can replace LOCAL-E1 as the localisation target (radius 3/100). No certificate here uses that variant.

## Files (all in the dir above; SHA-256 in MANIFEST.json)
- tex/local_tables.tex, tex/local_tables.pdf, tex/reach.tex (attempt 3), tex/gen_tables.tex (generated by src/gen_tables2.py from logs/*.jsonl), tex/verdict.tex.
- primary code: src/ratgeom.py, src/assemble.py, src/tighten.py, src/window_chain.py, src/e1_localise.py, src/e1_window.py, src/corner2_2d.py, src/accuracy.py, src/e1_tests.py, src/grid_chain.py, src/run_chain.py, src/configs.py (B<k>s scaled references, attempt 3), src/reach_scan.py, src/reach_scan2.py, src/reach_word.py, src/tree_stats.py (attempt 3), src/slot.py (partial), src/scan.py.
- independent checkers (no import from src/; mpmath.iv + Fractions): check2/check_node.py (EMPTY-leaf fix, attempt 3), check2/check_chain.py, check2/check_corner2.py; negative controls check2/negctl_node.py, negctl_chain.py, negctl_tree.py, negctl_localise.py, negctl_empty.py (attempt 3); check2/verify_all.py (--recheck-failed) -> logs/checks.jsonl.
- certificates: certs/node_*.json (12), certs/chain_symm/ (26), certs/chain2/ (83: chains, near-miss windows, E1 windows, localisation, window_B87s), certs/annulus_*.json (60), certs/reach/ (184, scaled references), certs/reach_unscaled/ (83, trivial artefacts, see above), certs/corner2_R08729.tree, certs/corner2_R087292.tree.
- logs (attempt 3): logs/reachs_r1_20.jsonl, logs/reachs_w1_100.jsonl, logs/reach_word_r1_20.jsonl, logs/window3.jsonl, logs/win3_*.log, logs/win4_*.log, logs/win5_B87s_800.log, logs/verify3.log, logs/negctl_empty_*.log, logs/negctl3_*.log, logs/regress_emptyfix.log.

## Status of claims (labels)
- BEWIESEN: T1-T6, T9 (TIGHT) and Theorem CHAIN (human proofs in tex, all hypotheses explicit).
- VERIFIZIERT-EXAKT: CORNER2 at R = 21823/25000; 448 node/chain/tree/localisation certificates (primary arb/Fractions, independent mpmath.iv/Fractions checker, all exit 0: node 12, chain_symm 26, chain2 83, annulus 60, reach 184, reach_unscaled 83); negative controls node 10/10, chain 10/10 + 10/10, tree 4/4 + 6/6, localisation 6/6, empty 10/10, root-choice guard 1/1.
- BEWIESEN modulo LOCAL-E1 Thm A (+ VERIFIZIERT-EXAKT instances): the E1 window statement above.
- FLOAT: loss fit 5w^2+8.4wr; bound = U to 4e-12 at fixed angles; rho2 = 0.8729246069; the reach law w* ~ 0.48 gap^0.57 and its medians (each closed box itself is exact); the cost rule (at least (W/w*)^6 up to 3w*); word-fixed reach (conditional runs).
- VERMUTUNG: that window cost keeps growing at least like (W/w*)^6 beyond the tested budgets.

## Open issues
- No genuine 3-square table (CORNER3, the joint 2/9/13 pocket) was certified.
- The reach law is FLOAT. The basins are phase-1 KKT points, not a complete list of combinatorial types.
- Window trees at 2w* (basin 150, Burns) and 3w* (basin 87) did not close within their budgets. Budget limits, not counterexamples.
- Both checkers are Python (arb vs mpmath.iv, different code paths). No third-language checker was written.
- The unscaled reach certificates (certs/reach_unscaled/) are valid (checker exit 0, 83/83) but trivial.

## Next steps
1. Top layer: an angle/word localisation mechanism (counting with class-tuned weights, axis-forcing lemmas) that hands boxes of angle half-width <= 1/30 (near-miss) to 1/8 (far) to this certifier.
2. Use the certifier as the deep-node closer inside that layer. Interface: box + target; it returns an exact chain / tree certificate.
3. Reduce the linearisation loss, which limits the reach even with the word fixed: second-order (secant/tangent) envelopes for n(e).z and angle-difference variables for parallel blocks.
4. A third checker in Rust/C++ for check_chain's arithmetic.
