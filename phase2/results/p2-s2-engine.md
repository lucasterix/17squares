# Result: p2-s2-engine

## label
p2-s2-engine

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine

## gate_report
validation: estimator=Knuth (uniform child; Chen-SS at equal node budget as cross-check), N=10000, median ratio range=[0.892, 1.036] over 33 complete trees (n=5..10, 10..834598 nodes, R=40 repeats each; SS [0.900, 1.030]), worst quantiles q10=0.713 / q90=1.365, extremes min 0.577 / max 2.227 (all on n10_8x0_2x45_e2_v, relvar 2415); per-node ms n11=0.40 (fail-first) / 0.47 (violated-restricted fail-first) CPU at L=s11-0.002, 4.1/4.3 LP solves per node; n17=0.37 / 0.51 CPU at L=U-0.002 for E1, 3.7/4.2 LP per node (other n=17 profiles 0.31-0.55; wall about 1.5x CPU under load); wave-1 CPU estimate=5.7 CPU-h (21 configurations x 2 L x R=5 x N=1e4, violated-restricted rule, measured closure overheads; 1.1 CPU-h at R=1; 6.8 CPU-h for the plan's 4 L values; building the charge table is not included). All FLOAT. Validity limit: the validation reaches only 8.3e5 nodes and relvar 2.4e3. Outside the calibrated regime Knuth underestimates (median 0.63 at relvar/N in [1,3), 0.42 at [10,30)), and that is the direction that would give a false GO.

## summary
This was the restarted attempt (15:10 to 16:08). I stopped the orphaned batch2 because the job it was running was a duplicate: a deterministic control that had already failed. Then I finished S2.1.

Engine (engine.py, FLOAT):
- The formulation is the fixed-angle disjunctive one: octagon or square faces per pair, FBBT box propagation plus a HiGHS LP per node.
- Propagation: a pair with exactly one feasible face gets that face forced; a pair with none closes the node.
- Symmetry breaking uses three rules (S1-S3); their validity is proved in s2_engine_lemmas.tex/.pdf (Lemma 1, BEWIESEN).
- Deviation from the spec: fail-first counts faces that are feasible on the FBBT box, not LP-feasible faces. The faces of the chosen pair are checked by LP.
- A variant, failfirst_viol, branches only on pairs violated at a cold-started, deterministic LP vertex. On all 7 paired trees with at least 1000 nodes it gives 5.7-9.0x smaller trees and 2.6-25x smaller relvar, at 1.4x the per-node cost. I recommend it for wave 1.

Exact trees:
- 33 complete trees without packings for n=5,6,7,8 and 10, from 10 to 834,598 nodes. Every tree's negative control at s+1e-3 found a packing that passed the independent check.
- Correction to attempt 1: the optima I had given for two n=8 profiles were wrong, because verified packings exist below them. Corrected values (FLOAT): 4x0+4x45 has s=2+sqrt2, and 5x0+3x20 has s=3.2288031785.

Estimator validation (33 trees, R=40, final code):
- Knuth at N=1e4 has median ratio 0.892-1.036, q10 at least 0.713 and q90 at most 1.365.
- The ratio is governed by relvar/N, where relvar is the exact single-dive relative variance, computed by a bottom-up recursion (Lemma 2a).
- relvar grows with tree size: slope 0.93 in log-log for failfirst_viol (FLOAT; extrapolating it to wave-1 trees is VERMUTUNG).
- SS at equal budget is more robust at large relvar/N.
- The T3b failure from attempt 1 was a seed artefact: fresh-seed z-scores have mean 0.06 and s.d. 1.05. Seeding now uses SeedSequence.
- A live check through Engine.dive, the code path wave 1 uses, gives ratios of 0.79-1.08.

Adopted for wave 1: Knuth, N=1e4, R=5 repeats at the binding L values. A No-Go uses the Markov minimum bound (Lemma 2b, BEWIESEN): |T| > min/2 with confidence 97%. A Go counts only inside the calibrated regime: every repeat has maximum single-dive share at most 0.10 and sample relvar/N at most 0.03, max/min over the repeats is at most 3, and the estimate is at most 0.7e10. Otherwise the profile is undecided, which is not a Go.

Timing: 0.37-0.55 ms per node at n=17 and 0.40-0.47 ms at n=11 (CPU). None of the 6060 n=17 dives at U-0.002 or U-1e-4 ended in a packing, so there is no ALERT.

Profiles: E1, Burns, cross, S007, T4 and Trump11 are verified, with signed angles and their own float optima.

Design:
- Variants (b)-(e) have code interfaces, and test T7 passes for them.
- The ChargeTable query was fixed to use a sparse table, which cut its overhead from 7.25x to 1.39x.
- Measured overheads: (b) 1.30, (c) 1.08, (d) 1.39.

Tests: all pass. MANIFEST.json holds SHA-256 hashes of 138 files. CPU used: about 1.26 of 6 CPU-h.

Unfinished:
- the spec data for (b) and the table data for (d);
- aligning (c)'s anchoring with LOCAL-E1;
- a live SS driver;
- validation beyond 8.3e5 nodes.

## milestones
- {"name": "Engine (fixed-angle disjunctive cell tree)", "reached": true, "detail": "engine.py: FBBT+HiGHS node LP, B4-style propagation (one-face forcing, dead-pair closure, implied pairs), fail-first and failfirst_viol branching, symmetry rows S1-S3, dive/DFS/store, verify_packing (independent SAT), polish_L/profile_optimum; tolerances documented"}
- {"name": "Exact trees n=5,6,7,8 (+10) with negative controls", "reached": true, "detail": "33 complete trees (10..834598 nodes), leaf-type counts in results/exact_trees.md; all controls at s+1e-3 found verified packings; n=8 profiles re-done after the attempt-1 optima were refuted; n8_rand and one default-rule n=8 tree incomplete (caps)"}
- {"name": "Estimator validation (Knuth, N=1e4, R>=10)", "reached": true, "detail": "R=40 per N in {100,...,1e4}; exact relvar per tree; SS at equal budget; relvar/N calibration curve; observable-diagnostic calibration; live end-to-end check; T3b resolved"}
- {"name": "Timing n=11 and n=17 (per node only)", "reached": true, "detail": "results/timing.json and timing_failfirst_viol.json: 5 n=17 profiles x 2 L and Trump11 x 2 L, FBBT and exact-LP boxes; no size estimates reported"}
- {"name": "Wave-1 profiles verified", "reached": true, "detail": "profiles.json: E1, Burns, cross, S007, T4, Trump11 with signed normal-form angles, sources and own float optima (anchors reproduce catalogue L to <=4e-15 overlap)"}
- {"name": "Design of variants (b)-(e) and wave-1 CPU", "reached": true, "detail": "variants.py with WordClosure, BallClosure, ChargeTable (sparse-table query), chain_pairs; T7 tests; measured overheads; CPU estimate 5.7 CPU-h (2 L, R=5). Data builders for (b) and (d) are wave-1 work"}
- {"name": "Proof note, tests, manifest, RESULT.md", "reached": true, "detail": "s2_engine_lemmas.tex/.pdf (Lemmas 1-2), test_engine.py ALL PASS exit 0, MANIFEST.json (138 files), RESULT.md, STATE.md"}

## claims
- {"claim": "The symmetry-breaking rows S1 (x sorted inside each angle class), S2 (centroid of K* in the lower-left quadrant) and S3 (diagonal reflection, if applicable) keep at least one member of every orbit of packings at fixed angles.", "status": "BEWIESEN", "evidence": "Lemma 1 in s2_engine_lemmas.tex/.pdf, all hypotheses explicit: closed squares, boundary contact allowed, one normal form (-45,45]. Also checked numerically by test T2: 30 canonical packings, maximum row violation 6.7e-16.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/s2_engine_lemmas.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/s2_engine_lemmas.pdf"]}
- {"claim": "Knuth single-dive moments satisfy E[X]=|T| and E[X^2]=m2(root) by a bottom-up recursion. With R independent N-dive means, P[min_r Xbar_r >= k|T|] <= k^-R, which gives a rigorous probabilistic lower bound on the tree size (No-Go side).", "status": "BEWIESEN", "evidence": "Lemma 2 in s2_engine_lemmas.tex. The recursion is implemented in estimator.exact_moments and gave E[X]=T exactly on all 33 trees.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/s2_engine_lemmas.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/estimator.py"]}
- {"claim": "The engine's pair face data (octagon or square faces with offsets) agree with the true disjointness of the two squares.", "status": "FLOAT", "evidence": "T1: 20000 random pairs against Sutherland-Hodgman clipping, 0 mismatches. The octagon lemma itself is B4, phase 1.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/test_engine.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/logs/tests_final.log"]}
- {"claim": "33 complete exact trees without packings for fixed-angle profiles with n=5,6,7,8,10 at L=s-eps (10 to 834598 nodes). Every negative control at s+1e-3 finds a packing that passes the independent vertex-SAT check.", "status": "FLOAT", "evidence": "results/exact_trees.md and results/*.json; tree SHA-256 recorded; live-vs-stored replay 0 mismatches on every tree; controls have overlap <= 2.7e-15.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/exact_trees.md", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/trees"]}
- {"claim": "Corrected float optima of the n=8 test profiles: 4x0+4x45 has s = 3.414213562373095 (= 2+sqrt2 to 1e-15); 5x0+3x20 has s = 3.2288031784966913.", "status": "FLOAT", "evidence": "profile_optimum with the viol engine; the final DFS at s-1e-6 is complete (55249 and 40399 nodes); the polished packings pass verify_packing. See results/opt_n8_4x0_4x45.json and results/opt_n8_5x0_3x20.json.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/opt_n8_4x0_4x45.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/opt_n8_5x0_3x20.json"]}
- {"claim": "The attempt-1 optima 3.2817127641 (5x0+3x20) and 3.4748737342 (4x0+4x45) are wrong.", "status": "WIDERLEGT", "evidence": "The DFS at s-1e-2 and s-1e-3 found packings verified by verify_packing (overlap <= 6.7e-16). The trees are marked INVALID and excluded from the validation.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/n8_5x0_3x20_e2.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/n8_4x0_4x45_e2_v.json"]}
- {"claim": "Knuth's estimator with N=1e4 dives has median estimate/exact ratio in [0.892, 1.036] on all 33 trees (R=40), with q10 >= 0.713, q90 <= 1.365 and extremes 0.577 and 2.227. SS at equal node budget has median ratio in [0.900, 1.030].", "status": "FLOAT", "evidence": "revalidate.py gives results/validation_table.json/.md, computed with the final estimator code (SeedSequence seeds), after checking tree SHA-256 and E[X]=T.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/validation_table.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/validation_table.md"]}
- {"claim": "The ratio distribution is governed by relvar/N. The Knuth median of medians is 0.997, 0.969, 0.913, 0.831, 0.626, 0.603 and 0.418 for relvar/N in [0,.03), [.03,.1), [.1,.3), [.3,1), [1,3), [3,10) and [10,30). SS gives 0.998, 0.990, 0.948, 0.923, 0.809, 0.653 and 0.666 in the same bins.", "status": "FLOAT", "evidence": "Pooled over 125 (tree, N) points (curve in validation_table.json); RESULT.md section 3.3.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/validation_table.json"]}
- {"claim": "The exact relvar grows roughly like T^0.93 (failfirst_viol) or T^0.64 (failfirst). Extrapolated to wave-1 tree sizes, relvar would far exceed N=1e4, so plain Knuth medians there would be biased low.", "status": "VERMUTUNG", "evidence": "The log-log fits use 12 and 7 trees with T >= 1e3 (FLOAT data). The extrapolation to 1e10-node trees is not validated.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/validation_table.json"]}
- {"claim": "Go-regime rule: when every repeat has maximum single-dive share <= 0.10 and sample relvar/N <= 0.03, the observed median ratio is >= 0.89 and q10 >= 0.71.", "status": "FLOAT", "evidence": "Calibrated on 125 (tree, N) points (RESULT.md section 3.6 diagnostics table). The sample relvar underestimates the exact relvar: median sample/exact is 0.11 at relvar 2400.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/RESULT.md"]}
- {"claim": "failfirst_viol gives 5.7-9.0x fewer nodes and 2.6-25x smaller relvar than failfirst on all 7 paired trees with >= 1000 nodes; on the small n=5 pairs the factor is 0.8-1.2x.", "status": "FLOAT", "evidence": "Paired rows in validation_table.json.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/validation_table.json"]}
- {"claim": "Per-node CPU cost. n=11 (Trump, L=s11-0.002): 0.40 ms (ff) and 0.47 ms (viol), with 4.1 and 4.3 LP per node. n=17 (E1, U-0.002): 0.37 ms (ff) and 0.51 ms (viol), with 3.7 and 4.2 LP per node. The exact LP box costs 4.2-7.2 ms per node.", "status": "FLOAT", "evidence": "300 live dives per profile and L, time.process_time, loaded machine; results/timing.json and results/timing_failfirst_viol.json.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/timing.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/timing_failfirst_viol.json"]}
- {"claim": "Knuth sampling is unbiased; the attempt-1 T3b failure was a seed artefact.", "status": "FLOAT", "evidence": "T3a exact enumeration passes. 1200 fresh-seed z-scores have mean 0.060 and s.d. 1.045; 40 fresh 10-batch tests have mean -0.10 and s.d. 0.92. The failing configuration had 10/10 negative batches (p ~ 1e-3). Seeding switched to SeedSequence and T3b now passes.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/scratch/zscore.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/scratch/zscore2.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/estimator.py"]}
- {"claim": "Live wave-1 code path (Engine.dive, N=1e4, R=3) on trees of known size gives ratios 0.791-1.081.", "status": "FLOAT", "evidence": "results/livecheck.json. n10 (834598 nodes): 0.938, 1.069, 0.791; n8: 0.989, 1.081, 0.976; n7: 0.966, 0.943, 1.012; n6: 0.919, 0.898, 0.951.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/livecheck.json"]}
- {"claim": "No n=17 dive ended in a packing leaf at L=U-0.002 or U-1e-4. This covers 6060 dives over E1, Burns, cross, S007 and T4 under both rules. No ALERT.", "status": "FLOAT", "evidence": "dive_end_types in the timing JSONs.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/timing.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/timing_failfirst_viol.json"]}
- {"claim": "The wave-1 profiles, with signed normal-form angles, reproduce their catalogue optima. E1: 10x0, 6x-39.8049589797678, 1x+36.62378638344659, L 4.675530093604549. Burns: 11x0, 6x+39.63188122755317, L 4.677648294965133. Cross: 16x0, 1x45, L 4.707106781186546. S007: 9x0, 6x41.92759036707054, 1x37.40982849298279, 1x21.6009612978844, L 4.68168951856181. T4: 13x0, 2x+-34.3204085061, L 4.7285812997054375. Trump11: 6x0, 5x-40.1819372903297, L 3.877083590022815.", "status": "FLOAT", "evidence": "profiles.json anchors: catalogue configuration snapped to the profile, then LP-polished; verify_packing overlap <= 3.8e-15.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/profiles.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/profiles.py"]}
- {"claim": "Wave-1 CPU estimate. 21 configurations per L. With 2 L values: 5.7 CPU-h at R=5 and 1.1 CPU-h at R=1. The plan's 4 L values: 6.8 CPU-h. Measured closure overheads per dive: (b) 1.30, (c) 1.08, (d) 1.39, (e) <= 1.", "status": "FLOAT", "evidence": "wave1_cpu.py and overhead.py; results/wave1_cpu_estimate.json and results/variant_overhead.json. (b) and (d) were measured on worst-case dummies.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/wave1_cpu_estimate.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/results/variant_overhead.json"]}

## open_issues
- The estimator validation reaches only trees with <= 8.3e5 nodes and relvar <= 2.4e3 (n <= 10). Its validity at wave-1 scale is unproven, and the relvar-growth extrapolation is VERMUTUNG.
- No live SS driver exists yet; SS is only validated on stored trees. It is recommended as the cross-check at the binding L values.
- Variant (b): the E1 pocket-type and Burns-word spec data (role cells, word inequalities) still have to be built from the B3/B4 code.
- Variant (c): BallClosure anchoring (E1 centred in [0,L]^2, C4 images) must be aligned with LOCAL-E1's anchored chart distance before r=0.01 counts as proven.
- Variant (d): the charge table is not computed (weights, grid, cell minima). The Kleddamag v1.1.0 download needs user approval. The control anchor at L=4.640020 is still open.
- Variant (e): the face-direction refinement (chain along the block direction) is not implemented.
- Incomplete trees: n8_rand (1.5e6-node cap, control also incomplete) and n8_4x0_4x45fix_e2 under the default rule (1559778 nodes at the 420 s cap, negative control not run).
- Dive lengths at L=4.640020 and 4.66 are not measured. The (b) and (d) overheads come from dummies.
- Node counts are exact integers of a float engine; nothing here is a certificate.

## cpu_hours_used
```
1.26
```

## key_numbers
- Knuth N=1e4: median ratio [0.892, 1.036] over 33 trees; q10 >= 0.713, q90 <= 1.365; min 0.577, max 2.227 (FLOAT)
- SS at equal budget, N=1e4: median ratio [0.900, 1.030] (FLOAT)
- Largest exact trees: n10_8x0_2x45 at s10-1e-2 has 834598 nodes; at s10-1e-3, 816798 (relvar 2415/2422)
- Knuth median of medians by relvar/N: 0.997 (<0.03), 0.913 ([0.1,0.3)), 0.626 ([1,3)), 0.418 ([10,30)); SS: 0.998, 0.948, 0.809, 0.666
- relvar trend slope in log-log: 0.93 (viol), 0.64 (ff)
- Per-node CPU: n11 0.40 ms (ff) / 0.47 ms (viol); n17 E1 0.37 / 0.51 ms; 3.7-4.3 LP solves per node; LP box 4.2-7.2 ms per node
- Dive cost at n=17: 5.5-11.5 ms CPU; one N=1e4 estimate costs 55-115 s
- Corrected n=8 optima: 2+sqrt2 = 3.414213562373095 (4x0+4x45); 3.2288031784966913 (5x0+3x20)
- failfirst_viol vs failfirst: 5.7-9.0x fewer nodes, 2.6-25x smaller relvar
- Wave-1 CPU: 5.7 CPU-h (2 L, R=5), 1.1 (R=1), 6.8 (plan's 4 L)
- Measured closure overhead per dive: b 1.30, c 1.08, d 1.39 (was 7.25 before the sparse-table fix), e 0.84
- Live check (Engine.dive, N=1e4): ratios 0.791-1.081 on 4 trees
- No-Go bound: with R=5, |T| > min_r Xbar_r / 2 with probability >= 0.97 (Lemma 2b)

## next_steps
- S2.3 wave 1: run the protocol with rule failfirst_viol, N=1e4 and R=5 at U-0.002 and U-1e-4 (R=1 at 4.640020 and 4.66) for E1, Burns, cross, S007 and optionally T4, over variants (a)-(e). Report mean/min/max, maximum dive share and sample relvar/N. Apply the Markov No-Go bound and the calibrated Go-regime rule (estimate <= 0.7e10 only inside the regime).
- Write a live SS driver (types = depth x min(#children,3), representatives re-played by row stacks) and use it as the cross-check at the binding L values.
- Build the (b) type specs from the B3 pocket-type and B4 Burns-word code and test them on E1/Burns-near configurations.
- After the user approves the Kleddamag v1.1.0 download: compute the (d) min-charge table at L=U, then run the control anchor at 4.640020 (the root must close).
- Align (c) with LOCAL-E1's anchoring. Only r=0.01 is theorem-backed.
- Optional: extend the validation to trees of 1e6-1e7 nodes (n=9-10 with the default rule) to probe relvar/N near 1 at N=1e4.

## corrections_to_prior_work
- Attempt 1 (this label, 13:00-13:51): the n=8 profile optima 3.2817127641 (5x0+3x20) and 3.4748737342 (4x0+4x45) are WIDERLEGT, since verified packings exist below them. Corrected values are 3.2288031785 and 2+sqrt2. The four affected trees are excluded.
- Attempt 1: the T3b sampling failure was a seed artefact (seeds seed+7919r), not estimator bias. Seeding now uses SeedSequence, and all ratios were recomputed with the final code. The first-pass ratios in results/<case>.json are superseded by results/validation_table.json.
- Attempt 1: ChargeTable.box_min scanned the whole cell range, costing 7.25x per node; it now uses a sparse-table query (1.39x), checked against brute force by T7d2.
- Attempt 1: the variants.py docstring said (c) and (e) were unit-tested, but they were not. Test T7 now covers (b), (c), (d) and (e).
- Attempt 1 wave-1 CPU numbers used assumed closure overheads; they are replaced by measured ones (overhead.py).
