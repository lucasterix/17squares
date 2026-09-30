# RESULT c1-2c-pilot (final, 30 Sep 2026 06:30)

Label: c1-2c-pilot. Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/C/c1-2c-pilot. No ALERT: no packing
below U was found or computed. CPU used: 3.7 CPU-h (cap 6). Wall time: 00:51 to 06:30. The Mac had a load of 30-46, so the pilot
processes (nice 20) got only 15-100 % of a core.

## Gate report
C1: root built=YES (runs/root_e1p: make_pattern_root 'BL,BR,TR,TL' '2,2,1,2' in the E1 chart; corner-zone side boxes
[D+W,T-D-W]; mx-normalisation top side square x<=T/2; warm rows + probe pre_lib; 24 atlas images inside) | nodes evaluated=
74 pipeline evaluations (20 capped LPs, 1 pre_lib root reduction, 53 cheap/leaf tests) + 2684 geometric node tests in 39 dives | max depth=
43 in the LP runs; guided geometric paths 43+63+13=119 (E1) and 40+34+4=78 (Burns) | depth where all classes single= not
reached from the root (root run stopped in the first LP at depth 18); the sub-runs start at single classes | closed by lemma/semi/
g10/lib/lp/empty= 0 / 8 (1 on the E1 path, 7 in tests) / 428 (416 in dives) / 11 / 2 (displacement test only) / 3; the LP closed
0/14 all-singleton basin-region nodes (M=need) |
residual= 2 gate residuals found, both closed with a few more splits (Burns cell after 4 angle halvings by g10; E1-adjacent cell
after a cut at E1-0.0275: SEMI inside, g10 outside); open stacks of the LP runs not evaluated | per-basin cost= geometric local
tree N_int (Knuth, 22 dives): Burns 267..3.3e4 (mean 6.8e3), M2 21..823, Cantrell 117..515, E1 219..1083; 4.4 CPU-s per node test,
i.e. 1.8 (geo-mean) to 6.9 (mean) CPU-h per arrival, Burns 16.6 CPU-h; with the LP phase +0.2 CPU-h per arrival; LP nodes 130-443
CPU-s | extrapolated 2c cost= ~1e2..1e4 CPU-h, central ~1e3 CPU-h with the recommended design (local 43/495/4e3 low/central/high +
top level 10..5e3, unmeasured); bnb2 as is >= 20x more expensive and non-terminating in the E1 region | dominant driver=
angle splits near the basins (sibling closed in 25 % of angle splits vs 72 % of position splits), the number of arrivals per basin,
and the cost of the top-level LPs (first LP > 19 CPU-min, int split branches 7-fold) | exact spot checks= g10 11/11, SEMI 6/6,
charge 4/4, all with negative controls rejected | design recommendations= (1) g10/SEMI first at every all-singleton node up to
(0.3, 45 deg) with no LP there; (2) split the E1 free squares as far as g10 needs, and cut the core at E1 +- rho; (3) positions
before angles, basin-centred angle cuts or containment in certified centred g10 boxes; (4) top level with precomputed weights
instead of LPs run to convergence; (5) fix bnb2._basins_in (chain upper bound).

## Summary
The pilot built the E1-pattern root as planned and extended a copy of bnb2 with our two leaf types.
- **Node order:** empty, Lemma C, SEMI search, g10 node test, library, capped LP.
- **Implementation:** the leaf tests run as external processes with timeouts; B2's split rules are applied.
- **Measurements:** the cost of step 2c, split into three regimes.

(1) **Top level (FLOAT).**
- The root is reduced with the probe weights: 253 CPU-s, 18 cuts, and 8 of 8 sampled cut-away pieces close cheaply.
- The first LP node, at depth 18 with interior n = 6, has objective 6.00000 = need from the first iteration, because E1 lies inside.
  It costs 54-139 CPU-s per iteration and had not converged after 19 CPU-min.
- A midpoint split of the interior class leaves all 7 children (k = 0..6) open under the probe weights.
- The top level is therefore expensive and not measured beyond this point.

(2) **Basin regions with the charge LP (FLOAT).**
- Sub-roots with 17 singleton classes (+-0.1, +-2 deg) around Burns, E1 and a generic midpoint.
- The capped LP never excludes: 0/14 nodes, M = need, 130-443 CPU-s each, including the siblings of real splits that do not contain
  Burns, and the generic node.
- The reduction trims positions but no angles, and 26-31 coordinates remain above the leaf-test widths.
- g10 closes the generic node in 3.2 s and 5/5 displaced Burns cells.

(3) **Geometric local trees (no LP; g10/SEMI at every node).**
- 22 complete Knuth dives give internal-node counts:
  - Burns: 267..3.3e4 (mean 6.8e3 +- 3.8e3);
  - M2: 21..823;
  - Cantrell: 117..515;
  - E1: 219..1083.
- A node test costs 4.4 CPU-s.
- Guided paths close:
  - E1 by SEMI, once the core is at most 0.036 and 2 deg;
  - Burns by g10, after 4 extra angle halvings.
- The E1-adjacent residual closes with one cut at E1 - 0.0275: SEMI inside, and g10 closes every slab from offset 0.025.
  SEMI and g10 therefore overlap, and there is no gap.
- Siblings close in 72 % of position splits but only 25 % of angle splits.

**Extrapolation (VERMUTUNG).**
- Model: 24 basin images, 1-10 arrivals each.
- Local part: ~43 / 495 / 4e3 CPU-h (low / central / high).
- Top level: 10-5e3 CPU-h.
- Total: 1e2-1e4 CPU-h, central ~1e3 CPU-h, i.e. about 1.3 days on 32 vCPU.
- Knuth means from 2-8 dives are heavy-tailed and probably low.
- With the current bnb2 (LP at every node, g10 gated at (0.1, 2 deg), free squares never split) the E1 region does not terminate:
  either g10 never applies, or W ~ 2^75.

**Exact spot checks (VERIFIZIERT-EXAKT).**
- g10, 11/11: check_chain and two-path containment accept; target T+1/100, L_min 4.6198 and the enlarged node are rejected.
- SEMI, 6/6: paths A and B and the JS path accept; the shift and wrong-g controls fail, and r = 1/100 is refused.
- Charge, 4/4: bnb_certify and verify_untied.js agree on identical integer surpluses; the negative control on the E1 node fails.

**Bug found in the cloud's bnb2._basins_in.** bnb.init_worker overwrites iv['b'] with B/2, so the basin labels ignore the classes'
upper angle bound. This is bookkeeping only; the certificates are unaffected.

## Files
- C1_2C_PILOT_FUER_CLOUD.md: German one-page note.
- code/: c1bnb.py (driver), c1_geodive.py, c1_geo_analyze.py, c1_extrapolate.py, c1_disptest.py, c1_gaptest.py, c1_topsplit.py,
  c1_spotcheck.py, c1_spot_disp.py, c1_spot_extra.py, c1_evalnodes.py, make_subroot.py, events_to_cache.py, c1_analyze.py,
  plus copies of the cloud code (hashes in logs/code_sha256.txt).
- ext/: copies of the g10 engine and checker and of the a3a checker (B2 g10_nodebox with its output path redirected to ext/).
- runs/: root_e1p, dfs0, sub_burns, sub_e1, sub_gen(_lp), disp_burns(_wide), geo_* (dives), gaptest, semi_synth, topsplit.jsonl.
- spot/: spot_g10.jsonl, spot_semi.jsonl, spot_charge.jsonl and the per-check directories.
- logs/: run logs and extrapolate.txt.

## Milestones
1. Setup and root built: reached.
2. Prototype driver (B2 node order, SEMI and g10 as external leaf tests, c1 split rules, logging): reached.
3. Root run: partial. Root reduction and first LP measured; the first LP alone costs > 19 CPU-min, so the run was stopped.
4. Sub-runs for Burns, E1 and a generic node, with bnb2 plus LP: reached. Partial trees.
5. Geometric Knuth dives: reached. 39 dives (22 complete random ones plus guided paths), 4 basins plus E1.
6. Extrapolation: reached, VERMUTUNG.
7. Exact spot checks: reached. g10 11/11, SEMI 6/6, charge 4/4.
8. German note C1_2C_PILOT_FUER_CLOUD.md: reached.
9. Knuth estimate from the true root down to the leaves: not reached, because the top-level LPs are too expensive.

## Claims (status)
- Root built as specified; 24 atlas images lie inside. FLOAT (basin_match at tolerance 1e-9, correct chain).
- First LP node (depth 18): objective = need = 6 from iteration 0; 54-139 CPU-s per iteration; not converged after 19 CPU-min. FLOAT.
- The LP excludes 0/14 all-singleton nodes in basin regions (M = need). This includes 3 siblings without Burns and a generic midpoint
  node. FLOAT.
- g10 closes displaced and generic cells:
  - 5/5 Burns cells with one class displaced (others at +-0.05/+-1 deg);
  - the generic node in 3.2 s;
  - only 1/5 when the others are at +-0.1/+-3 deg.
  FLOAT; 11 closures were re-checked exactly.
- Geometric local trees (22 complete Knuth dives): N_int mean 2.8e3, median 583, geo-mean 739; 4.4 CPU-s per test. FLOAT.
- 2c cost with the recommended design: ~1e2-1e4 CPU-h, central ~1e3 CPU-h. With bnb2 as is, >= 20x more, and the E1 region does
  not terminate. VERMUTUNG.
- Exact spot checks with negative controls: g10 11/11, SEMI 6/6, charge 4/4. VERIFIZIERT-EXAKT.
- bnb2._basins_in ignores the classes' upper angle bound, because init_worker overwrites iv['b'] with B/2. Reproduced: a 10 deg
  square is accepted in a class with |theta| <= 1.72 deg, and the corrected chain rejects it. BEWIESEN (code fact), reproduced.
- The two gate residuals found close with a few more splits: Burns by g10 after 4 angle halvings; the E1 neighbour cell by a cut at
  E1 - 0.0275 (SEMI inside, g10 outside from 0.025). FLOAT.
- Midpoint split of the interior class at the top level: 14/14 children stay open under the probe weights. FLOAT.
- Gating g10 until all classes are <= (0.3, 30 deg), or never splitting the free squares, makes the E1 region non-terminating
  (W ~ 2^75, or no closure at all). FLOAT.
- The charge reduction before the geometric phase may enlarge the local tree: Burns mean 6.8e3 after charge, 1.5e3 without.
  VERMUTUNG (few dives).

## Open issues
- Top level unmeasured: how many arrivals per basin image, and the cost of the top LPs (> 19 CPU-min each; the interior split
  branches up to 7-fold).
- Heavy-tailed Knuth estimates from 2-8 dives per basin; only Burns, M2, Cantrell and E1 were sampled, out of 24 images.
- The geometric split rule and gates are prototypes, not bnb2 as is. There is no tree replay; bnb_certify has no g10 or SEMI leaf types.
- Generic regions at multi-square-class scales rely on charge alone and are unmeasured beyond the root.

## Next steps
1. Implement in bnb2: g10/SEMI first at every all-singleton node up to (0.3, 45 deg) with no LP there; split the free squares for
   g10; cut at the SEMI boundary; positions before angles.
2. Measure the top level on the server: pre_lib reductions plus interior and side splits; 20-50 LPs; count the arrivals per basin.
3. Run >= 20 Knuth dives per basin image for all 24 images, from real arrivals.
4. Add g10 and SEMI leaf types to bnb_certify, together with tree replay.
5. Fix the chain_ab in bnb2._basins_in.

## Corrections to prior work
- B2's gate for the leaf tests, "all n = 1 and widths <= (0.1; 2 deg)", together with "never localise 2, 4, 9, 13", is too
  restrictive. g10 closes displaced E1 cells whose free squares are as wide as 0.305/45 deg. With B2's gates the E1 region does not
  terminate.
- Cloud bnb2._basins_in: the basin labels of residual boxes are too permissive (bug above).
- SCHRITT2's remark (main node around E1 has LP value 6 = need) is confirmed at depth 18. It is not a correction.
