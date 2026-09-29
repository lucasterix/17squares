# RESULT b2-crossover (29/30 Sep 2026, 20:20 - 23:44 CEST; finalised by the lead after the API outage)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover (STATE.md, RESULT.md, B2_FUER_CLOUD.md,
scripts/, code/ = copies of the frame-programme code, g10src/ + g10work/ = copies of the g10 engine and checker with all paths
redirected here, runs/, logs/, data/). No packing below U was found or computed (no ALERT).

## Gate report
B2: Burns largest charge-excluded box (p, a) = NONE. All Burns variants (main C181 and the 4 degenerate ones) give M - need = 0
at (0.002, 0.02 deg); main also at (0.0005, 0.01 deg) and with the full 27,904-feature system. So no box that contains Burns
is charge-excluded.

Local bnb2 on the Burns nbhd (+-0.05/+-1 deg, res 0.02/0.05 deg):
- 14 LPs / 45 evaluated nodes (34 reduction cuts), 2210 CPU-s, depth 44, 0 excluded on the path, 0 residual, closed? NO.
- Every real split leaves 2 non-excludable children, so >= 2^120 leaves remain to res.
- Partial exact replay: PASS, 34/46 leaves exact, 12 residual.

M2 / Cantrell / 4.683014: none is charge-excluded at (0.002, 0.02 deg) except 4.683014, which is excluded at (0.002, 0.25) and
(0.005, 0.05) only. Local runs: 4/5/4 LPs (23/27/31 cuts), about 565 CPU-s each, 0 excluded, not closed. 4.683014 fine root
(+-0.01/+-0.1, res_pos 0.004): 20 LPs, 1247 CPU-s, 0 excluded, not closed.

E1 control never excluded = YES: 8/8 charge nodes, 0/6 g10 sizes, 6/6 E1 variants in the all-variant g10 run.

Exact confirmations:
- charge 8/8 (two paths, identical integer surpluses; 16/16 NC FAIL);
- Burns tree replay 34/34 exact leaves (19 of them in two paths);
- g10 node certificates 37/37 (check_chain + two-path containment; NCs 37 + 37 + 36 rejected);
- g10 node test on all 137 stored tier-1 variants (runs/g10_allvar.jsonl): 130/130 non-E1 variants closed (mean 2.3 CPU-s), E1 0/7 (correct).

Verdict per basin (charge / type / neither):
- E1, L3: type (SEMI-E1, a3a) at (0.02, 1 deg); L3 also g10.
- Burns x5, M2, Cantrell, S007, X000, B012, 4.683014, 4.683018, 4.683507, 4.685293: charge NO, open types NO (localisation to
  0.05 deg infeasible), "type" = g10 CHAIN node test YES at (+-0.05, +-1 deg). One chain each, 0 extra B&B nodes.
- So the verdict is (ii) with the g10 geometric local certificate, and (iii) for the a3b open types.

Untyped levels needing new open types = none for 2c. B012, X000, 4.683014, 4.683018, 4.683507 and 4.685293 all close by one g10
chain at (+-0.05, +-1 deg). What is needed is a g10 leaf type in bnb_certify.

Recommended 2c parameters:
- res_pos = 0.05, res_deg = 1 deg (full widths) near non-E1 basins; res_pos = 0.02, res_deg = 1 deg on the 13 E1 core squares,
  with 2, 4, 9, 13 free.
- Test order: empty/Lemma C -> [all n=1, widths <= (0.1, 2 deg)] SEMI-E1 check (E1/L3) -> g10 node test -> library -> capped LP.
- No sign splits of classes with k0 = 0.

## Summary
The question was whether step 2c should close the neighbourhoods of the near-optimal atlas basins with the untied charge B&B
itself (i), or localise them finely enough for our type theorems (ii). Both, as posed, fail. A third route works cheaply.

**(i) Charge.** For nodes with 17 singleton classes the capped LP value is never above need. The trivial weight on one site
inside class 0's core gives M = need. So M - need = 0 means no weight vector of the feature system excludes the node.
- At the smallest tested box (p = 0.002, a = 0.02 deg, i.e. about 4 chain intervals) M - need = 0 for Burns (all 5 variants),
  L3, M2, Cantrell, X000 and B012.
  - For Burns it is also 0 at (0.0005, 0.01 deg) and with KEEP disabled (all 27,904 untied features).
  - By monotonicity no box containing these basins is excluded at any size.
- The rigid far levels S007, 4.683014, 4.683018, 4.683507 and 4.685293 (L - U >= 0.006, 0-1 rattlers) are excluded only at
  p = 0.002 (any a up to 1 deg; 4.683014 also (0.005, 0.05 deg)). Never at p >= 0.01.
- The charge system resolves overlaps of about 2e-3 with wall squeeze. The scaled basins overlap by 5.5e-4 (Burns) to 2.5e-3
  (4.685293).
- 8 FLOAT exclusions were re-certified exactly in two paths, with identical integer surpluses and 16/16 negative controls.

**Dynamics.** bnb2 runs rooted at the realistic 2c neighbourhoods (+-0.05, +-1 deg) never exclude a node on the basin path.
- The LP's domain reduction is useful: it trims about 2/3 of the position intervals to about 0.055. All cut-away pieces close
  without an LP (Burns: 19 by library weights, 15 empty).
- After that only real splits remain, and each leaves two basin-containing children. bnb2 first splits the signs of
  axis-parallel classes, where theta = 0 lies in both halves.
- LP cost is 100-186 s per node.
- Localising to the a3b open-type windows (about 2 chain intervals) would need at least 120 further real splits, i.e. at least
  2^120 leaves. Option (ii) with the open types is therefore infeasible.
- The Burns local tree was nonetheless replayed exactly: bnb_certify PASS, 34/46 leaves exact, 19 lib leaves also in JS.

**The route that works: g10 geometric CHAIN certificates as the node test.**
- The g10 engine (Lemma TIGHT + node LP with pair SAT/McCormick rows, walls and target cut L <= U_hi) runs directly on a
  bnb2 node.
- The node is scaled back to side L in [4.66001, T] (Kleddamag bound, EXTERN) and enclosed in a g10 box.
- One chain closes the centred (+-0.05, +-1 deg) node of every non-E1 tier-1 representative, 15/15, in 1-10 CPU-s. E1 fails,
  as it must.
- Larger or off-centre boxes close only partly: (0.05, 1) half-shifted 7/15, (0.05, 2) 7/15, (0.1, 1) 7/15, (0.1, 2) 0/15.
- Free rattlers are harmless: +-0.1 and +-10 deg closed for Burns, M2 (3 rattlers), Cantrell, X000 and B012. For Burns any
  rattler angle closes in two pieces.
- All tier-1 variants: 130/130 non-E1 variants closed by the g10 node test at the centred node box; E1 variants 0/7 (correct).
- Certificates are accepted by g10's independent checker, containment is verified exactly in two interval libraries, and the
  negative controls behave.
- The 12 residual leaves of the Burns tree lie exactly inside the root's g10 box, so the whole local tree is closed.
- E1 itself goes to SEMI-E1 (a3a checker): PASS for centred (0.02, 1 deg) and (0.01, 1.5 deg); FAIL for half-shifted 0.02 and
  for 0.05. The g10 test closes 7/8 E1-adjacent cells (one core square displaced 0.03-0.05 or 3 deg).

**Recommendation.** In 2c, near the basins:
- give up both the LP and the fine angular localisation;
- stop at all-singleton nodes of full width <= (0.05, 1 deg) (0.02 on the E1 core), or earlier when the test passes;
- hand them to the SEMI-E1 checker (E1/L3) or the g10 node test (all others);
- add the g10 chain certificate plus exact containment as a new leaf type in bnb_certify.
New open types for the untyped levels are not needed for 2c. Unmeasured: the global cost from the E1-pattern root down to such
nodes.

## Tables

### Static crossover (runs/static*.jsonl, data/static_table.md; 94 node evaluations, LP CPU 2193 s)
| basin | L-U | max overlap of scaled basin | smallest box: M-need | largest charge-excluded centred box | half-shift | g10 one chain (0.05,1)c / h / (0.05,2)c / (0.1,1)c |
|---|---|---|---|---|---|---|
| E1 (control) | 0 | 0 | 0 (8 boxes) | none | - | no / no / no / no |
| Burns C181 | 0.002118 | 5.5e-4 | 0 at (0.0005,0.01); full KEEP 0 | none | - | OK / no / OK / no |
| Burns deg43/32/38/41 | 0.002118 | 5.5e-4 | 0 | none | - | OK / no / OK / OK |
| L3 | 0.003045 | 7.8e-4 | 0 | none | - | OK / no / no / OK |
| M2 | 0.003396 | 8.8e-4 | 0 | none | - | OK / no / no / no |
| Cantrell | 0.004595 | 1.19e-3 | 0 | none | - | OK / no / OK / OK |
| S007 (C485) | 0.006160 | 1.59e-3 | -4 | (0.002, 1.0) | 1/2 | OK / OK / OK / no |
| X000 (local_w0_284) | 0.006931 | 1.79e-3 | 0 | none | - | OK / OK / no / OK |
| B012 | 0.007445 | 1.92e-3 | 0 | none | - | OK / OK / no / no |
| 4.683014 | 0.007484 | 1.93e-3 | -17 | (0.002, 0.25), (0.005, 0.05) | 2/2, 1/2 | OK / OK / no / no |
| 4.683018 | 0.007488 | 1.93e-3 | -13 | (0.002, 0.1) | 2/2 | OK / OK / no / no |
| 4.683507 | 0.007977 | 2.05e-3 | -11 | (0.002, 1.0) | 1/2 | OK / OK / no / no |
| 4.685293 | 0.009763 | 2.52e-3 | -62 | (0.002, 1.0) | 2/2 (empty) | OK / OK / no / no |

Notes:
- Controls: BurnsC0.001 and C0.002 (Burns compressed about the centre, overlaps 1.75e-3 and 3.0e-3, no wall squeeze) are not
  excluded; BurnsC0.005 is excluded (-7). Random / hiL / ladder nodes are 'empty' (trivial wall artefact at p = 0.002).
- LP time per node: 24-35 s at p <= 0.01; 33-50 s at (0.005, 1); 65-110 s at (0.02-0.05, 0.5-1); full KEEP 174 s;
  excluded nodes 2-7 s.

### Dynamic (bnb2 verbatim via scripts/bnb2_launch.py, NPAR 1, nice 15, HiGHS threads 1)
| run | root | res_pos/res_deg | LPs | evaluated (cuts) | CPU-s | depth | excluded on path | open: empty / lib / need LP |
|---|---|---|---|---|---|---|---|---|
| dyn_burns | +-0.05, +-1 | 0.02 / 0.05 | 14 (113-186 s) | 45 (34) | 2210 | 44 | 0 | 15 / 19 / 12 |
| dyn_m2 | +-0.05, +-1 | 0.02 / 0.05 | 4 | 25 (23) | 564 | 24 | 0 | 14 / 9 / 3 |
| dyn_cantrell | +-0.05, +-1 | 0.02 / 0.05 | 5 | 30 (27) | 570 | 29 | 0 | 15 / 12 / 4 |
| dyn_4683014 | +-0.05, +-1 | 0.02 / 0.05 | 4 | 33 (31) | 562 | 32 | 0 | 14 / 17 / 3 |
| dyn_4683014f | +-0.01, +-0.1 | 0.004 / 0.05 | 20 (43-70 s) | 20 (0) | 1247 | 19 | 0 | 0 / 0 / 21 |

Deepest Burns node: position widths 0.035-0.1, angle widths 1-2 deg, 0/17 classes at res.

## Claims
See the structured result (RESULT is the same object).

## Files
- scripts/:
  - nodes_b2.py (class builder), static_eval.py / staircase.py (bnb2.evaluate verbatim);
  - cert_single.py (exact, two paths + NCs), make_local_root.py, bnb2_launch.py + b2patch.py, sample_open.py, tree_stats.py;
  - g10_nodebox.py (node test), g10_contain_exact.py (exact containment, arb + mpmath.iv), verify_nodecerts.py;
  - g10_rattler_test.py, g10_e1_displaced.py, g10_all_variants.py, semi_nodes.py, penetration.py, rattlers.py.
- runs/:
  - static_*.jsonl, cert/ (exact single-node certificates), cert_single.jsonl;
  - dyn_* (bnb2 run dirs), dyn_burns_replay (cert/ + js/);
  - g10_nodetest.jsonl, nodecert_verify.jsonl, g10_allvar.jsonl, g10nodes*/ (node JSONs), semi/ (a3a checker requests/results).
- g10work/:
  - certs/b2 (fixed-reference chains), certs/nodes (node chains), certs/negctl;
  - logs (checker outputs), check2 (checker copy).
