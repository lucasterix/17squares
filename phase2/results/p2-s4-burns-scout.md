# Result: p2-s4-burns-scout

## label
p2-s4-burns-scout

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout

## gate_report
burns windows: per-direction min window=0.449 deg (direction S14 rotated against the block; LP bound G with cells; next S10+ 1.38 deg; explicit closed-form bound 0.133 deg, same direction), common box=~0.22 deg for G (0.215 passes by U+8.1e-5, 0.230 fails by U-6.3e-5; worst-vertex search, so an upper estimate) and 0.046 deg for the explicit bound; load-bearing=[L1 (3|14), pocket links L6-L11 (14->11->10, 10 on 4, strut 9 on 13, 10 under 16), S14 vs block and S10+ (first order), S10-, S16, S9-, S11, S13- (second order), S16 axis-parallel (dropping it opens E1, L=U), cells (window size only)]; not load-bearing: chain links L2-L5 (margin only), angles of S1/S3/S4/S6/S8 locally; S4.2 feasible=yes (chain/pocket split, tree coordinates, handover at b=50.5 deg, window w_rel=w_frame=0.1 deg); cost=float simulation ~6.2e3 nodes / 6.8e4 branch tests / ~9 float CPU-min on I_b=[45,58] deg, rigorous arb run plus second checker estimated 2-6 CPU-h of the 15 CPU-h. Every window and cost number is FLOAT.

## summary
This is the restarted attempt. Attempt 1 (13:00-13:52) was killed by the lead's session limit. Its queued runs (NLP A/B/C, the common-box re-check and the S4.2 prototype) finished at 14:56 and are evaluated here. Nothing below U was found, so there is no alert.

(1) Formalisation. The Burns word is 11 labelled squares {3,14,1,4,6,8,11,10,9,13,16} joined by 11 links: 7 parallel pairs, each with a choice of two candidate normals, and 4 single-normal links. Each link is forced by an open cell condition on its centre difference, using the B4 octagon lemma in disjunctive form (BEWIESEN). The open type T_B(W) is defined by the block angles within w of a common b, the frame tilts within w, and the 11 cells. It places no condition on L or on absolute positions. On T_B(W), L >= G, where G is the minimum over 128 branches of an explicit 23-variable LP (BEWIESEN). There are also explicit chain and pocket bounds that use the actual angles (BEWIESEN). At common angles both reduce exactly to B3's f and h, and this identity is now written out by hand. Burns's margins in the open conditions are: 0.127 for L2 (binding), 0.147 for L11, 0.266 for L1 and 0.333 for L4/L9. The cells contain the sup-norm ball r < 0.0635.

(2) New exact fact. h(b) > 4.6755301 > U for every b (VERIFIZIERT-EXAKT: two independent code paths plus a negative control). So in B3's Burns theorem the pocket alone already gives L > U. The chain links L2-L5 only raise the margin from 1.27e-4 to 2.12e-3.
- **Relaxation:** L1 and L6-L11 are load-bearing (dropping one gives 4.1304 resp. 4.5616). Freed angles fall below U only far away (±34-45 deg).
- **Full 17-square NLPs (53 runs):** no run ends below L_B except one. Starting with S16 at the block angle runs into the E1 family (L = U exactly).

(3) Loss rates. At the crossing f' = +0.705/rad and h' = -0.074/rad, so the pocket carries 90% of every loss. For G the smallest per-direction window is 0.449 deg (S14 against the block), and the common uniform box is about 0.22 deg. The explicit bound gives 0.133 deg per direction but only 0.046 deg for the common box. The 0.1 deg target is met, so the abort criterion does not apply.

(4) S4.2 plan.
- **Split:** max(chain sub-LP, pocket sub-LP) loses at most 4e-6 at the worst vertices.
- **Kinks:** the LP value has V-shaped kinks where a relative link angle or a frame tilt passes 0. Because of them, a fixed-basis B&B in absolute coordinates cannot close nodes that straddle a kink. Each sub-word is a tree, so in tree coordinates all kinks become coordinate hyperplanes, and an orthant pre-split removes them.
- **Node test:** a fixed basis with a mean-value interval enclosure, plus a rigorous slack penalty for slightly negative duals.
- **Float simulation of the B&B at w = 0.1 deg (sampled subtrees):**
  - Handover pocket -> chain at b = 50.5 deg.
  - About 6.2e3 nodes and 6.8e4 branch tests on [45, 58] deg, about 9 float CPU-min.
  - No node centre below U anywhere.
  - Negative control: an oversized window is refused.
  - Empirical soundness: 3150 points checked, 0 violations.
- **Wider windows:** 0.15 deg needs a tuned handover (1e4-1e5 nodes); 0.2 deg is at the edge (>= 1e5 nodes).

CPU used: 0.75 CPU-h. The full write-up is in tex/burns_open.tex, the compiled PDF and RESULT.md.

## milestones
- {"name": "Restart: evaluate attempt-1 background runs", "reached": true, "detail": "NLP A/B/C, common_box_check, s42_proto read and integrated (STATE.md, tex tables)."}
- {"name": "(1) Burns word as open type with forcing cells and margins", "reached": true, "detail": "Definition of links/cells/T_B(W), Lemma forcing, Prop LP bound, explicit bounds (tex Sections 2-3); margins table (runs/margins.json)."}
- {"name": "(2) Load-bearing hypotheses: relaxation and full NLPs", "reached": true, "detail": "relax_tests.json plus 53 NLP runs (A/B/C); verdict table in tex Section 5; S16 at the block angle runs into E1."}
- {"name": "(3) Loss rates, per-direction windows, common box, target check", "reached": true, "detail": "LP and explicit bounds; 0.449 deg per direction and ~0.22 deg common box (G); 0.133 and 0.046 deg (explicit)."}
- {"name": "(4) Costed S4.2 proof plan", "reached": true, "detail": "Split, tree coordinates and orthant pre-split, node test with slack penalty; float B&B simulation over I_b=[45,58] with negative control and soundness check; second-checker spec."}
- {"name": "Exact: pocket bound h > U for all b", "reached": true, "detail": "hmin_exact.py: two paths plus negative control, exit 0 (VERIFIZIERT-EXAKT)."}
- {"name": "S4.2 rigorous certificate", "reached": false, "detail": "Out of scope for S4.1 (wave 1); plan and cost estimate delivered."}

## claims
- {"claim": "Link forcing, disjunctive form. If two closed unit squares have disjoint interiors and the centre difference lies in the open cell F_j (|m.Delta| < rho for the non-candidate axes, n.Delta > -rho for the candidate normals), then they are separated along one of the candidate face normals.", "status": "BEWIESEN", "evidence": "Proof from the B4 octagon lemma, written out in tex Lemma lem:force.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/burns_open.tex"]}
- {"name_placeholder_removed": true, "claim": "Every packing in the open Burns type T_B(W) (11 squares, block angles within w of a common b, frame tilts within w, 11 cells; no condition on L or on positions) has L >= G(Phi), the minimum over 128 branches of an explicit 23-variable LP.", "status": "BEWIESEN", "evidence": "tex Prop prop:lp: the packing is feasible for the LP of its realised branch.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/burns_open.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/word.py"]}
- {"claim": "Explicit generalised chain and pocket inequalities with independent angles (deviation lemma with the cell width as lever arm). At common angles with psi=b they equal B3's f(b) and h(b) exactly.", "status": "BEWIESEN", "evidence": "tex Lemma lem:dev and Prop prop:dev; the f/h identity is now derived by hand in the proof; numerical cross-check < 1e-12 at 5 angles (code/devbound.py).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/burns_open.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/devbound.py"]}
- {"claim": "h(b) > 4.6755301 > U for all b in [0, pi/2]; min h = 4.67565684 at 53.425 deg.", "status": "VERIFIZIERT-EXAKT", "evidence": "Path 1: sympy exact real roots. Path 2: python-flint arb root isolation plus 5504-box adaptive arb evaluation. Negative control 4.6756569 fails in both paths. Exit code 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/hmin_exact.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/hmin_exact.log"]}
- {"claim": "In B3's Burns theorem (exact angle pattern), L > U already follows from the pocket hypotheses (L1, L6-L11). The chain links 14|1|4|6/8 (L2-L5) only raise the margin from 1.27e-4 to L_B-U = 2.12e-3.", "status": "BEWIESEN", "evidence": "B3's pocket inequality L >= h(b) (BEWIESEN in B3) combined with the exact claim h > U; tex Prop prop:hmin.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/burns_open.tex"]}
- {"claim": "Margins of Burns in the open cell conditions: L2 0.127059 (binding), L11 0.147275, L1 0.266441, L4/L9 0.332893, L3/L7 0.866, L6 0.873, others ~1. The cells contain the sup-norm ball r < 0.0635 at angle deviation 0.", "status": "FLOAT", "evidence": "margins.py on Burns F2 data; agrees with B1's burns_margins.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/margins.json"]}
- {"claim": "Per-direction windows of min_b G (cells on): smallest 0.449/0.453 deg (S14 +/- against the block, rate 0.27/rad); S10+ 1.38 deg (0.080/rad); S10- 4.04, S16 4.80, S9- 5.05, S11 5.47, S13- 7.50 deg (second order); S1, S3, S4, S6, S8 harmless (>= 11.46 deg or the bound increases). Without cells the minimum window is 0.127 deg.", "status": "FLOAT", "evidence": "scan_dirs.py with rates at 1e-5, 1e-4 and 1e-3 rad agreeing, and bisection on the window.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/scan_dirs_cells.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/scan_dirs_nocells.json"]}
- {"claim": "Common uniform box (all 11 deviations at once, b free): about 0.22 deg for G (0.215 deg gives U+8.07e-5, 0.230 deg gives U-6.28e-5 at the worst vertex found, with full 128-branch enumeration). For the explicit bound it is 0.046 deg.", "status": "FLOAT", "evidence": "Worst-vertex search plus coordinate descent. This is a heuristic, so the result is an upper estimate of the true box.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/common_box_check.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/common_box_dev.json"]}
- {"claim": "At the crossing b_B = 50.368 deg: f' = +0.7046/rad and h' = -0.0741/rad. The minimax weights are lambda_f = 0.095 and lambda_h = 0.905, so the pocket carries 90% of every loss.", "status": "FLOAT", "evidence": "Closed-form derivatives evaluated numerically.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/scan_dirs_cells.log"]}
- {"claim": "Relaxation of the word LP: dropping L1 gives 4.1304 and dropping any of L6-L11 gives 4.5616 = min f (both load-bearing); dropping any of L2-L5 gives min h > U. With one angle freed in [-45, 45] deg, S14, S4, S11, S10, S9, S16 and S13 drop below U only far away (+34, -35, about ±45 deg); S1, S3, S6 and S8 never do.", "status": "FLOAT", "evidence": "relax_tests.py (LP, all branches).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/relax_tests.json"]}
- {"claim": "Full 17-square NLPs started from Burns with one hypothesis violated (53 runs: frozen absolute angles, relative rotations, type-violating starts) never end below L_B. The one exception: with S16 started at the block angle the NLP ends in the E1 family at L = U (S16 joins the block, S14 moves to 36.62 deg). No endpoint lies below U.", "status": "FLOAT", "evidence": "nlp_tests.py (SLSQP with separating-line variables); every endpoint re-checked by an independent SAT overlap test.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/nlp_A.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/nlp_B.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/nlp_C.jsonl"]}
- {"claim": "Replacing G by the split max(chain sub-LP, pocket sub-LP) loses only 2e-6, 3e-6 and 4e-6 at the worst vertices for w = 0.1, 0.15 and 0.2 deg. The worst-vertex margins are U+1.18e-3, U+7.0e-4 and U+2.24e-4.", "status": "FLOAT", "evidence": "split_check.py; the minimum over b is taken on a grid with refinement.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/split_check.json"]}
- {"claim": "At common angles the optimal LP bases contain cell rows with zero dual but nonzero dual gradient. The LP value therefore has V-shaped kinks where a relative link angle or a frame tilt passes 0, and a fixed-basis node test cannot close a node that straddles a kink. In tree coordinates (b = phi_4, relative angles across block links, frame tilts) all kinks are coordinate hyperplanes.", "status": "VERMUTUNG", "evidence": "Observed failure in bb_sim.py (absolute coordinates). Dual-gradient diagnostics show each kink tied to a link relative angle or a frame tilt. The orthant-split B&B in tree coordinates then closes everywhere (FLOAT).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/bb_sim.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/bb_tree.py"]}
- {"claim": "Float simulation of the S4.2 B&B at w_rel = w_frame = 0.1 deg (pocket for b <= 50.5 deg, chain for b >= 50.5 deg, I_b = [45, 58] deg): about 6.2e3 nodes, 6.8e4 branch tests and 9 float CPU-min, with no node centre below U. Negative control (w_rel = 0.8 deg) is refused. Soundness check: 3150 points, 0 violations. At 0.15 deg the handover must be tuned (1e4-1e5 nodes); at 0.2 deg it needs >= 1e5 nodes.", "status": "FLOAT", "evidence": "bb_tree_sample.py (complete subtrees of sampled b-slab x orthant nodes, extrapolated) and node_validate.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/bb_tree_sample.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code/node_validate.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/node_validate_pocket_w0.10_b50.25-50.50.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/tables_bb.tex"]}
- {"claim": "S4.2 (open-type Burns theorem on the tree-form window 0.1 deg, with a second checker) can be done in about 2-6 CPU-h, inside the 15 CPU-h budget.", "status": "VERMUTUNG", "evidence": "Extrapolated from the float simulation, assuming an arb node test at 10-30x the float cost plus extra nodes near the handover.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/burns_open.tex"]}

## key_numbers
- U = 4.675530093604551, L_B = 4.677648294965133, buffer L_B-U = 2.1182e-3, b_B = 50.3681 deg
- min h = 4.67565684 at 53.425 deg (min h - U = 1.27e-4, VERIFIZIERT-EXAKT for > 4.6755301)
- f'(b_B) = +0.7046/rad, h'(b_B) = -0.0741/rad, lambda_h = 0.905 (FLOAT)
- cell margins at Burns: L2 0.1271 (binding), L11 0.1473, L1 0.2664, L4/L9 0.3329; containment ball r < 0.0635 (FLOAT)
- per-direction window of G: 0.449 deg (S14 vs block), 1.38 deg (S10+); without cells 0.127 deg (FLOAT)
- explicit bound per-direction min 0.133 deg (S14); common box 0.046 deg (FLOAT)
- common uniform box of G ~0.22 deg: 0.215 deg -> U+8.07e-5, 0.230 deg -> U-6.28e-5 (FLOAT)
- relaxation: drop L1 -> 4.1304, drop any of L6-L11 -> 4.5616, drop any of L2-L5 -> 4.6756568 (FLOAT)
- NLP: 53 runs, min over non-E1 endpoints L-L_B = +4.44e-4; S16 at block angle -> L = U (E1) (FLOAT)
- split loss at worst vertices <= 4e-6; worst-vertex margin U+1.18e-3 at w = 0.1 deg (FLOAT)
- Route-C float simulation at 0.1 deg: ~6.2e3 nodes, 6.8e4 branch tests, 8.3 ms per float test, ~9 CPU-min, handover at 50.5 deg (FLOAT)
- CPU used 0.75 CPU-h of the 3 CPU-h cap

## open_issues
- Every window and cost number is FLOAT. The ~0.22 deg common box of G comes from a heuristic worst-vertex search (upper estimate). The 0.1 deg tree-form window is supported by the sampled float B&B, not proved.
- The float node test models interval overestimation with SAFE factors and a curvature probe. The real arb enclosure may need more nodes. Subtree sizes are heavy-tailed near the handover: the all-plus orthant of the pocket on [50.75, 51] took more than 2300 nodes.
- Infeasible branch LPs need Farkas certificates of the same fixed-basis form. The sampler did not count them.
- The window is defined in tree form (relative link angles). It contains the absolute-window type only with w = w_rel/2, so S2 must use the same form.
- The NLP tests are local (SLSQP).
- The boundary between T_B and the E1 type (S16 joining the block) has to be covered by the E1 types in S2.

## cpu_hours_used
```
0.75
```

## next_steps
- S4.2: implement the arb node test in tree coordinates (pocket on b <= 50.5 deg, 16 branches, 8 parameters; chain on b >= 50.5 deg, 8 branches, 6 parameters; orthant pre-split; w_rel = w_frame = 0.1 deg; I_b = [45, 58] deg), writing a certificate per leaf (box, sub-word, branch, basis rows).
- Second checker as an independent re-implementation from the definitions (Rust/inari or C++/MPFI) with its own interval linear algebra. Negative controls: a box around a point with G < U must be rejected, a tampered leaf must be rejected, and domains must be hard-coded.
- Hand S2 the tree-form type definition, the cell margins (0.127 binding) and the containment ball r < 0.0635.
- Optional: tune the handover for w = 0.15 deg if the S2 covering needs wider windows.

## corrections_to_prior_work
- b3-max-tilt FLOAT claim 'Burns's pocket wall is steep (-2.149/rad)': that slope belongs to the chain-tight form g. The pocket bound h of B3's own Theorem burns has h'(b_B) = -0.0741/rad (FLOAT), i.e. it is flat like E1's pocket (-0.098/rad). The 0.173 deg crossing offset along the chain curve is unaffected.
- This task, attempt 1: the reported common box of 0.242 deg came from a non-monotone bisection. The full-enumeration re-check gives about 0.22 deg (0.23 deg fails).
- This task, attempt 1: the S4.2 plan of a single 128-branch LP B&B in absolute coordinates (1e3-1e5 nodes) and a Route H box of 0.03 deg is superseded. The fixed-basis test cannot pass across the V-kinks there; use the chain/pocket split in tree coordinates instead. The Route H box is 0.046 deg.
