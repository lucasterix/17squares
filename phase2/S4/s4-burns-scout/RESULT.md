# RESULT p2-s4-burns-scout (S4.1: open-type Burns word, scouting)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout
Attempt 2 (restart). Attempt 1 ran 13:00-13:52 and was killed by the lead's session limit; its queued runs
(NLP A/B/C, common-box re-check, S4.2 prototype) finished at 14:56 and are evaluated here. Attempt 2: 15:10-16:45.
No float-feasible packing below U was found anywhere (no ALERT).

## Gate report

burns windows: per-direction min window = 0.449 deg (direction S14 rotated against the block, LP bound G with
cells; next 10+: 1.38 deg; explicit closed-form bound: 0.133 deg, same direction), common box = ~0.22 deg for G
(0.215 deg passes with U+8.1e-5, 0.230 deg fails with U-6.3e-5; heuristic worst-vertex search = upper estimate;
explicit bound: 0.046 deg); load-bearing = [L1 (3|14), pocket links L6-L11 (u-chain 14->11->10, 10 on 4, strut 9 on 13,
10 under 16), angle S14 vs block (1st order), S10+ (1st order), S10-, S16, S9-, S11, S13- (2nd order), S16
axis-parallel (dropping it opens the E1 family, L=U), cells (window size only)]; NOT load-bearing: chain links
L2-L5 (margin only), angles of S1, S3, S4, S6, S8 locally; S4.2 feasible = yes (Route C: chain/pocket split, tree
coordinates, handover pocket->chain at b = 50.5 deg, orthant pre-split, fixed-basis interval node test; window
w_rel = w_frame = 0.1 deg, I_b = [45, 58] deg); cost = float simulation ~6.2e3 nodes / ~6.8e4 branch tests /
~9 float CPU-min (sampled over the whole I_b, no node centre below U anywhere); rigorous arb version 1-3 CPU-h + second checker about the same, i.e.
2-6 CPU-h of the 15 CPU-h budget (0.15 deg: ~1e4-1e5 nodes; 0.2 deg: >= 1e5, at the edge). All window/cost
numbers FLOAT.

## Deliverables

(1) Formalisation (tex/burns_open.tex, Sections 2-3). The Burns word = 11 labelled squares
{3,14,1,4,6,8,11,10,9,13,16} with 11 links L1..L11 (7 parallel pairs with a disjunction of two candidate normals,
4 single-normal links). Each link is forced by an OPEN cell condition on its centre difference (B4 octagon lemma,
disjunctive form, Lemma 2.2, BEWIESEN). Open type T_B(W): block angles within w of a common b in I_b, frame tilts
within w, 11 cells; global in L and absolute positions. On T_B(W): L >= G = min over 128 branches of an explicit
23-variable LP (Prop 2.4, BEWIESEN), and explicit chain/pocket bounds with the actual angles (deviation lemma with
the cell width as lever arm, Prop 3.2, BEWIESEN) which reduce exactly to B3's f and h at common angles.
Margins of Burns in the open conditions (FLOAT, F2 data): L2 0.1271 (binding), L11 0.1473, L1 0.2664,
L4/L9 0.3329, L3/L7 0.866, L6 0.873, L5/L8/L10 ~1; cells contain the sup-norm ball r < 0.0635 (a = 0),
0.0534 (a = 0.5 deg), 0.0432 (a = 1 deg).

(2) Load-bearing hypotheses.
- Exact: h(b) > 4.6755301 > U for all b in [0, pi/2] (min h = 4.67565684 at 53.425 deg), VERIFIZIERT-EXAKT
  (sympy real roots + python-flint arb root isolation and 5504-box evaluation, negative control 4.6756569 fails in
  both paths, exit 0; code/hmin_exact.py, runs/hmin_exact.log). Hence in B3's Burns theorem L > U already follows
  from the pocket sub-word (L1, L6-L11); the chain links L2-L5 only raise the margin from 1.27e-4 to 2.12e-3.
- Relaxation (word LP, FLOAT): dropping L1 -> 4.1304; dropping any of L6..L11 -> 4.5616 (= min f); dropping any of
  L2..L5 -> 4.6756568 (= min h > U). Angle freed in [-45,45] deg: 14 -> 4.4171 (+34 deg), 4 -> 4.6041 (-35 deg),
  11/10/9/16 -> 4.5857, 13 -> 4.5947 (all < U, only far away); 1, 6, 8 -> min h; 3 -> L_B.
- Full 17-square NLPs (FLOAT, 53 runs, SLSQP + independent SAT overlap check): (A) one square frozen 1-3 deg off:
  all >= L_B + 4.4e-4; (C) S14/S10/S11 rotated +-0.5/1.5 deg relative to S4: all >= L_B + 1.58e-3; (B) type
  violations: strut 9 pushed off / rotated 25 deg and S11 axis-parallel relax back to Burns; S9 at block angle 4.7087,
  S10 off S4 4.6838, S10 axis 4.7213, S10 into the top row 4.7755, S14 axis 4.7071 (cross family), S1 axis 4.7275,
  S3 at block angle 4.7223; S16 at the block angle -> E1 family, L = U to 1e-10 (S16 joins the block at 50.195 deg,
  S14 goes to the pocket angle 36.62 deg). So "S16 axis-parallel" separates the Burns type from the E1 type.

(3) Loss rates and windows (FLOAT). Slopes at the crossing b_B = 50.368 deg: f' = +0.7046/rad, h' = -0.0741/rad
(weights lambda_f = 0.095, lambda_h = 0.905: the pocket carries 90% of every loss). Per-direction rates of min_b G
(per rad, +/-): 14 0.269/0.266 (window 0.449/0.453 deg), 10 0.080/0 (1.38/4.04), 11 0/0 (5.47), 16 0/0 (4.80),
9 -0.298/0 (>=11.46/5.05), 13 -0.247/0 (>=11.46/7.50), 1 -0.029/+0.029 (>=11.46), 3, 4, 6, 8: bound increases.
Without cells the windows shrink to 0.127-0.475 deg. Explicit bound (Prop 3.2): 14 0.133/0.138, 4 0.158/0.163,
11 0.258, 10 0.258/0.308, 16 0.310/0.260 deg. Common uniform box: G ~0.22 deg; explicit 0.046 deg (first-order
estimate 0.038). Worst sign pattern: 14, 6, 8, 16 one way, 1, 4, 11, 10, 9, 13 the other.
Target >= 0.1 deg per load-bearing direction: met by G (0.449) and by the explicit bound per direction (0.133);
the explicit bound misses it for the common box (0.046) -> Route C needed.

(4) Proof plan for S4.2 (tex Section 6).
- Split: G >= max(G_chain, G_pocket) (sub-LPs on L1-L5 resp. L1, L6-L11), exact f resp. h at common angles; at the
  worst vertices the split loses only 2e-6 (w = 0.1), 3e-6 (0.15), 4e-6 (0.2 deg); worst-vertex margins
  U+1.18e-3, U+7.0e-4, U+2.24e-4 (runs/split_check.json).
- Kinks: at common angles the optimal bases contain cell rows with zero dual and non-zero dual gradient (V-kinks
  of the LP value where a relative link angle or a frame tilt passes 0) -> a fixed-basis node test cannot pass on
  a node straddling a kink (first simulation, code/bb_sim.py, refines forever). Each sub-word is a tree, so in
  tree coordinates (b = phi_4, relative angles across block links, frame tilts) all kinks are coordinate
  hyperplanes; orthant pre-split removes them (pocket 2^7 = 128, chain 2^5 = 32 orthants).
- Node test: basis from a float LP at the node centre, mean-value interval enclosure of g(p) = e_L^T B(p)^-1 r(p)
  and lambda(p) = -B(p)^-T e_L (python-flint arb_mat, 23x23), accept iff lower(g) - sum_{lambda_i<0} |lambda_i| S_i
  >= U + mu (rigorous slack penalty; S_i = slack bound of row i).
- Float simulation of that B&B (code/bb_tree.py, code/bb_tree_sample.py; complete subtrees of sampled
  (b-slab x orthant) initial nodes; 8.3-8.4 ms per float branch test).
  w_rel = w_frame = 0.1 deg: no node centre with a sub-LP value below U in any sampled subtree. The pocket is
  cheap for b <= 50.5 deg (mean <= 9 nodes per orthant, max 21, 16 samples incl. the all-plus/all-minus orthants)
  and expensive above (50.5-50.75: mean 28; 50.75-51: mean 49; the all-plus orthant of 50.75-51 took > 2300 nodes
  in a depth-first run); the chain is cheap for b >= 50.5 deg (mean 7.4, max 19; one node per orthant from 51 deg)
  and hopeless below (50.25-50.5: no subtree finished in 115 s; f - U <= 6.6e-4 there). Handover beta: pocket on
  b <= 50.5 deg, chain on b >= 50.5 deg (= b_B + 0.13 deg). Extrapolated for I_b = [48, 54] deg: pocket ~4.0e3 nodes
  (3.9e4 branch tests), chain ~7e2 nodes (4.2e3 tests), 8.3 / 6.2 ms per float branch test -> ~6 float CPU-min.
  Whole I_b = [45, 58] deg (sampled: pocket [45, 50] 8 per slab, chain [54, 58] 4 per slab; every orthant of
  pocket [45, 49] and chain [51, 58] closes at its root node): ~6.2e3 nodes, ~6.8e4 branch tests, ~9 float CPU-min,
  no node centre below U anywhere.
  w = 0.2 deg: pocket 50.25-50.5 mean 280 nodes/orthant (max 501), chain 50.5-50.75 mean >= 1038 (2000-node cap hit
  in half the samples) -> >= 1e5 nodes: 0.2 deg is at the edge (worst-vertex margin only U + 2.2e-4).
  w = 0.15 deg: pocket 49.75-50.5 mean 9.5/47/41 nodes per orthant (max 99); chain 50.5-50.75 mean 555 (cap hit
  once), 50.75-51 mean 3 -> feasible with a tuned handover (~50.6-50.7 deg), estimated 1e4-1e5 nodes.
  Rigorous version (arb node test ~10-30x float, a few times more nodes near the handover): 1-3 CPU-h at 0.1 deg,
  about the same for the second checker; recommended S4.2 window w_rel = w_frame = 0.1 deg (target met).
  Negative control of the simulation: oversized window w_rel = 0.8 deg on b in [50.25, 50.5]: all 16 sampled
  subtrees (incl. all-plus/all-minus orthants) reach a node centre with pocket value < U and are refused.
  Soundness check of the simulated node test (code/node_validate.py): for 232 accepted (leaf, branch) pairs of the
  pocket on [50.25, 50.5] and 83 of the chain on [50.5, 50.75] (w = 0.1), the pointwise weak-duality bound with the
  same basis at 3150 random interior points and vertices is >= U + 4.9e-4 everywhere (0 violations), the true LP
  is >= that bound (to 3e-15), and the float model is conservative by up to 4e-3 (pocket) / 1e-2 (chain).
- Type in tree form (what S4.2 should prove and S2 should use): hub angle b = phi_4 in I_b, |r_j| <= w_rel for the
  block links L2, L3, L6, L7, L8, frame tilts <= w_fr, 11 cells. It contains the absolute-window type with
  w = w_rel/2; one square rotated against the block by up to w_rel stays inside (per-direction target met).
- Human parts: Lemma forcing, Props LP / common / dev (now with the f/h identity written out), hmin (exact), split
  inequality; far b-range optionally by Prop dev + monotonicity of f and h (B3) instead of B&B.
- Second checker: independent re-implementation from the definitions (Rust/inari or C++/MPFI), own interval
  linear algebra, re-verifies every leaf; negative controls: box around a point with G < U (e.g. r6 = +0.6 deg at
  b_B, or the w = 0.25 deg common box) must be rejected, tampered leaf (basis row replaced, U -> L_B + 1e-4) rejected,
  domains hard-coded (T3-type tamper test).

## Files (all hashed in MANIFEST.json)
- tex/burns_open.tex (+ tables_*.tex, burns_open.pdf): definitions, Lemma forcing, Props LP / common / dev / hmin,
  numbers, load-bearing verdict table, S4.2 plan.
- code/word.py (word LP), margins.py, scan_dirs.py, devbound.py, relax_tests.py, hmin_exact.py, common_box*.py,
  nlp_tests.py, s42_proto.py, split_check.py, bb_sim.py, bb_tree.py, bb_tree_sample.py, tables*.py.
- runs/*.json, *.log, *.jsonl (all results above).

## CPU
Attempt 1 ~1990 s (scan_dirs 170+138, devbound 34, relax 277, common_box 246+174, NLP A/B/C 519+139+129, s42_proto 86,
misc ~80); attempt 2 ~670 s (common_box_dev 61, bb_sim 136, bb_tree DFS ~110 (killed), chain handover ~115 (killed),
samplers 15+41+4+14+4+57+45+18+20+9+25+4, node_validate 11, split_check 8, misc ~15). Total ~2700 s = 0.75 CPU-h
(cap 3).

## Corrections to prior work
- b3-max-tilt (FLOAT claim) "Burns's pocket wall is steep (-2.149/rad)": that slope belongs to the chain-tight form
  g. The pocket bound h of B3's own Theorem burns has h'(b_B) = -0.0741/rad (FLOAT), i.e. it is flat like E1's
  pocket (-0.098/rad); the 0.173 deg offset of the crossing along the chain curve is unaffected.
- This task, attempt 1: the common box 0.242 deg came from a non-monotone bisection with a heuristic worst-vertex
  search; the full-enumeration re-check gives ~0.22 deg (0.23 deg fails). Attempt 1's plan (one 128-branch LP B&B in
  absolute deviation coordinates, 1e3-1e5 nodes; Route H box 0.03 deg) is superseded: a fixed-basis B&B cannot pass
  across the V-kinks in absolute coordinates; use split + tree coordinates; Route H box is 0.046 deg.

## Open issues
- Every window and cost number is FLOAT. The common box of G (0.22 deg) is an upper estimate (heuristic worst-vertex
  search); the 0.1 deg tree-form window is supported by the sampled B&B simulation, not proved.
- The simulation models the interval overestimation by SAFE factors (1.10 on g, 1.02 on duals) and a curvature
  probe; the real arb enclosure may need more nodes, and subtree sizes are heavy-tailed near the handover.
- Infeasible branch LPs (none counted in the sampler) need Farkas certificates of the same fixed-basis form.
- Only b in [48, 54] deg was simulated ([45, 48] and [54, 58] extrapolated as one node per orthant).
- The NLP tests are local (SLSQP); they show no single-hypothesis escape below L_B except the E1 route.
- The boundary between T_B and the E1 type (S16 joining the block) must be covered by the E1 types in S2.

## Next steps
- S4.2: implement the arb node test in tree coordinates (pocket on b <= 50.5 deg, chain on b >= 50.5 deg,
  w_rel = w_fr = 0.1 deg, I_b = [45, 58] deg), write a certificate file per leaf (box, sub-word, branch, basis rows),
  second checker in Rust/inari or C++/MPFI from the definitions; negative controls as listed.
- Hand the tree-form type, the cell margins (0.127 binding) and the containment ball r < 0.0635 to S2.
- Optional: tune the handover for w = 0.15 deg if S2 needs wider windows.
