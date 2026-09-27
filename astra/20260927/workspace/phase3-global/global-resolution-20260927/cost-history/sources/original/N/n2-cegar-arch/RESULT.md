# RESULT n2-cegar-arch (Programme N): CEGAR proof architecture for s17 >= U

- **Label:** n2-cegar-arch
- **Directory:** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n2-cegar-arch
- **Wall clock:** 10:24-18:24 CEST, 27 Sep 2026. The last computation was launched at 16:17, inside the 75% rule.
- **CPU:** ~5.4 CPU-h of the 10 CPU-h cap: 5.00 h in logs/*.time, plus ~0.4 h interactive.
- **No ALERT.** No packing below U was found. The only packings found are the controls, at s(5) + 0.0099 and at s(6) + 0.01.
- **Documents:**
  - `DESIGN.md`: architecture, measurements, cost model, gates, verdict;
  - `tex/cegar_lemmas.tex` / `.pdf`: soundness lemmas and the n = 5 theorem;
  - `STATE.md`: step log with CPU;
  - `MANIFEST.json`: SHA-256 of every file.

## gate_report

**CEGAR, free-angle s(5)/s(6) reproof: PASS.**
- s(5) > 2697/1000 (eps 0.0101); the same holds at 2687/1000, 2657/1000 and 5/2.
- s(6) > 14/5 (eps 0.2).
- All of these are VERIFIZIERT-EXAKT. An independent exact checker accepts 2,430,983 resp. 6,698,297 Farkas leaves with 0 fails and exit code 0, and rejects 9/9 tampered certificates.
- Packings are found and verified in rationals at s(5) + 0.0099 and at s(6) + 0.01.

**Abstraction size / refinements:**

| | eps 0.05 | eps 0.02 | eps 0.01 |
|---|---|---|---|
| n = 5 cells | 25,027 | 46,263 | 57,209 |
| n = 5 refinements (splits) | 12,502 | 23,120 | 28,593 |
| n = 5 atoms | 224 | 305 | 342 |
| n = 5 learned clauses | 4,108 | 7,181 | 8,526 |

- n = 5: 23 cubes from 126 subsets; cells grow like ~eps^-0.5.
- n = 6: 16 cubes, 56,508 cells, 28,246 refinements, 280 atoms, 12,033 clauses.
- Outer-loop learning compresses the cell tree by only 1.005x, with and without generalisation.

**Ladder test T = 4.645: NOT closed.**
- **Per-cube geometric DFS:**
  - E1-pattern cube: floor of 2^29 splits, the same for T = 4.55 to 4.665; Knuth estimate ~1e13-1e15 cells.
  - Random surviving cubes: >= 2^20; Knuth 3e10-1e13.
  - At closure every square sits at ~22 deg and ~4 squares carry the refutation.
- **PB top layer** (tiles x signed classes, g8 nogoods, class counts, exact 4.645 charge tables): the deepest survivor has ratio 0.860 M with 5 LP bundles, 0.954 M after 1 survivor-targeted bundle, 0.969 M after 2. It is decelerating, and finer classes do not help.
- **Class-level CEGAR** (MIP master + lazy local geometric clauses), 40 CPU-min: 1,933 iterations, 1,880 clauses (mostly 3-5 squares), 53 survivors, no saturation.

**Cost model for n = 17:**
- Per-cube covering of the rung 4.645 needs ~8.4e7 cubes x ~4e11 cells ≈ 3e19 cells. That is >= 3e10 CPU-h even at 3 µs per cell (20x C++, 1000x CDCL(T)).
- An 80-core server delivers 7.0e5 CPU-h per year, so it falls short by 4-7 orders of magnitude.
- The full proof at U is worse: the slack at the window boundary is 5e-4 instead of 0.03.

**Verdict:**
- **NO-GO** for per-cube CEGAR / cube-and-conquer as the global architecture. The obstacle is structural: the disc floor x 1e8 cubes x global conflicts near the optima. It is not a hardware problem.
- **GO** for the certificate infrastructure: exact checker, format, and a Lean path for all local/endgame certificates.
- **OFFEN** (cheap next gates):
  - the class-level SAT/MIP master (gate G-S);
  - the PB cutting-plane counting ladder (gate G-P; 3.1% short at 4.645, so try T = 4.642 and class-aware bundles).

## summary

**What was built.** This strand designed, implemented and measured a CEGAR (counterexample-guided abstraction refinement) proof architecture for s17 >= U. It follows the SAT proofs of the empty hexagon (17,300 CPU-h, 180 TB LRAT, Lean-verified encoding), of Keller's conjecture in dimension 7 and of the Boolean Pythagorean triples. The components are:
- a Boolean skeleton:
  - 6x6 occupancy tiles, at most one centre each, D4 symmetry breaking;
  - rational orientation intervals in t = tan(theta/2), normal form [-45, 45] deg;
  - PB constraints from exact charge tables and the class-count theorems;
- a lazy geometric oracle. It solves one disjunctive LP per cell. Each pair's normal arcs are covered by a new tangent-pair cover, whose loss is second order, or by a chord cover, with offset h_min. The phase-1 duals serve as exact Farkas multipliers.
- CEGAR refinement;
- support-based nogoods with D4 closure;
- word windows as theory lemmas;
- a gzip-JSONL certificate format, an independent exact checker, and a Lean path.

The soundness lemmas are written up in `tex/cegar_lemmas.tex` (BEWIESEN).

**Small n.** With free rotations, s(5) > 2697/1000 (eps 0.0101) and s(6) > 14/5 are VERIFIZIERT-EXAKT. The checker accepts 2.43M resp. 6.70M Farkas leaves with exit code 0 and rejects 9/9 tampers. At s + eps the prover finds packings that are verified in rationals. For n = 5 the cost grows mildly with precision: 25k-57k cells for eps 0.05-0.01.

**Measured negatives (FLOAT).**
1. **Learning does not compress the outer refinement over continuous angles.** For n = 5 the counts are 25,027 cells with learning and 25,151 without (1.005x), and generalisation gives the same factor. Every split is forced by the parent's relaxed feasibility, so a learned nogood can never climb above the split level. Learning pays only in the inner disjunctive search: n1 measures ~1000x at n = 11 with fixed angles.
2. **Per-cube DFS at n = 17 has a floor.**
   - E1 cube: every dive needs >= 29 splits, from T = 4.55 to 4.665.
   - Random surviving cubes: >= 20 splits.
   - At closure all squares sit at ~22 deg, and the refutation uses ~4 squares.
3. **Charges are blind near the optima at 4.645.** The E1, Burns, L3 and M2 patterns sum to only 0.95-0.965 M.

**Cost model.**
- Per-cube covering of the rung 4.645 needs >= 3e10 CPU-h even with optimistic factors.
- An 80-core server gives 7e5 CPU-h per year, which is 4-7 orders of magnitude short.
- The full proof at U is harder still.
- Verdict: NO-GO for per-cube CEGAR as the global architecture; the bottleneck is structural, not hardware.

**Two SAT-type routes remain OFFEN.**
- **(a) Class-level master:** a MIP/PB problem over tiles x signed classes, with lazy local geometric clauses. This avoids the per-cube product. In 40 CPU-min it produced 1,880 clauses (mostly 3-5 squares) and 53 survivors (2.7%), without saturation.
- **(b) PB cutting-plane counting ladder:** the deepest survivor of counting x occupancy x classes rises 0.860 -> 0.954 -> 0.969 M over two survivor-targeted LP bundles. The loop is decelerating at a 3.1% deficit, and finer classes do not help.

If (b) closes at some T > 4.640020, the rung follows from exact tables plus a PB certificate (VeriPB/PBLean), with no geometric covering. That is the place where an 80-core server helps: bundle designs are embarrassingly parallel at ~5 CPU-min each.

**Recommendations.**
- Adopt the certificate infrastructure for all local/endgame certificates.
- Run gates G-P and G-S.
- Fund no global covering without a new top-layer idea.

## milestones

1. **Literature and precedents: reached.** Covered:
   - empty hexagon (17,300 CPU-h, 312,418 cubes, 180 TB LRAT, cake_lpr, Lean-verified encoding);
   - Pythagorean triples (800 cores x 2 days, ~200 TB DRAT, 68 GB compressed);
   - Keller 7 (~200 GB of proofs, 40-machine cluster);
   - LRAT streaming into Lean (174 TB);
   - PBLean;
   - lean-smt;
   - Flyspeck (via g7).
2. **Architecture design document: reached.** `DESIGN.md` sections 1-3 and 9-11: layers A0-A5, the CDCL(T)+CEGAR loop, learning, the proof format, checkers, the Lean path, parallelisation.
3. **Soundness lemmas in LaTeX: reached.** `tex/cegar_lemmas.tex` covers tile, container, separating face, h_min, chord cover, tangent-pair cover, Farkas with box, D4, and the soundness theorem; it compiles.
4. **Prototype with exact checker and negative controls: reached.**
   - `src/cegar.py`;
   - `src/check_proof.py` (independent code path);
   - `src/tamper.py`: 9/9 tampers rejected, the untouched certificate accepted.
5. **Small-n validation with free angles: reached.**
   - n = 5 at eps 0.0501, 0.0201, 0.0101, plus 5/2: exact PASS.
   - n = 5 at s + 0.0099: packing found.
   - n = 6 at 14/5: exact PASS.
   - n = 6 at 3.01: packing found.
   - The n = 6 run at eps 0.1 was stopped for budget.
6. **Measurements of abstraction size, refinements and learning: reached.** Atoms, clauses, splits, reuse by size and cube, the nolearn comparison, generalisation.
7. **n = 17 pilots and the ladder test at 4.645: reached; the ladder was not closed.**
   - Knuth pilots on E1, Burns and 3 random cubes, plus a T-scan.
   - DFS with learning; an inner-budget check.
   - Closure-width diagnostic.
   - PB layer: frozen and 7 LP bundles.
   - Class-level CEGAR.
8. **Cost model, gates and the 80-core answer: reached.** `DESIGN.md` sections 7, 8 and 10.

## claims

1. **[BEWIESEN]** Soundness theorem of the certificate format. The hypotheses are closed unit squares, disjoint interiors, contact allowed, and the normal form theta in [-45, 45] deg with t = tan(theta/2) in [-4143/10000, 4143/10000]. The lemmas are: tiles (<= 1 centre, injective assignment), container (r_min), separating face / octagon, h_min, chord cover, tangent-pair cover (valid if B_max < H), Farkas with a box, and the D4 action (t -> -t under reflection).
   - Files: `tex/cegar_lemmas.tex`, `tex/cegar_lemmas.pdf`.
2. **[VERIFIZIERT-EXAKT]** No packing of 5 closed unit squares exists in [0, 2697/1000]^2, i.e. s(5) > s(5) - 0.0101. The same holds for L = 2687/1000, 2657/1000 and 5/2.
   - `src/check_proof.py` is an independent code path using Fractions. It regenerates the geometry, re-proves every family code, and checks each Farkas leaf with a strictly positive margin, the cell-tree partition, nogood containment under D4, and cube coverage modulo D4.
   - At 2697/1000 it reports: 126 subsets in 23 orbits, 57,209 cells, 8,526 nogoods, 2,430,983 leaves, minimum margin 9.5e-7, 0 fails.
   - Exit code 0 was recaptured on a re-run (`logs/recheck_rc_n5_L2697.*`).
   - `src/tamper.py`: 9/9 tampered variants of the L = 5/2 certificate are rejected with exit 1, and the untouched one is accepted.
   - Files: `proofs/n5_L2697.jsonl.gz`, `proofs/n5_L2687.jsonl.gz`, `proofs/n5_L2657.jsonl`, `proofs/n5_L250.jsonl.gz`, `out/tamper_n5_L250/tamper_results.json`.
3. **[VERIFIZIERT-EXAKT]** No packing of 6 closed unit squares exists in [0, 14/5]^2.
   - The checker (exit code 0, captured) reports: 84 subsets in 16 orbits, 56,508 cells, 12,033 nogoods, 6,698,297 Farkas leaves, minimum margin 2.1e-7, 0 fails.
   - Files: `proofs/n6_L280.jsonl.gz`, `logs/check_n6_L280.stdout`.
4. **[FLOAT]** The negative controls "fail at s + eps" pass:
   - n = 5 at L = 2717/1000: a packing is found (corners at 0 deg, middle square at -45 deg), 2,901 cells, 19 CPU-s;
   - n = 6 at L = 301/100: a 2x3 axis-parallel packing is found at the root.
   - Both witnesses pass an exact rational octagon/container test with LP margins 0.0029 and 0.0025. That test is a single routine, so the label stays FLOAT.
   - Files: `out/t_n5_plus_opt.json`, `out/n6_L301.json`.
5. **[FLOAT]** Abstraction size and refinements for n = 5 (eps 0.05 / 0.02 / 0.01):
   - 23 cubes; 25,027 / 46,263 / 57,209 cells (~eps^-0.5); 314 / 681 / 999 CPU-s;
   - 224 / 305 / 342 atoms; 4,108 / 7,181 / 8,526 clauses, 83-86% of them with all 5 squares;
   - the optimal pattern accounts for 54-63% of all cells;
   - n = 6 at eps 0.2: 16 cubes, 56,508 cells, 280 atoms, 12,033 clauses, 2,228 CPU-s.
   - Files: `out/analysis_n5.jsonl`, `out/n5_L2657.json`, `out/n5_L2687.json`, `out/n5_L2697.json`, `out/n6_L280.json`.
6. **[WIDERLEGT]** The hypothesis that clause learning compresses the outer CEGAR refinement tree by at least 10x. For n = 5 at L = 2.657 the tree has 25,027 cells with learning and 25,151 without; generalisation to dyadic ancestors gives 2,525 against 2,537 cells at L = 2.5. Learning saves 17% of the oracle calls, not cells. The evidence is a measurement (FLOAT).
   - Files: `out/n5_L2657_nolearn.json`, `out/n5_L250_gen.json`, `out/n5_L250.json`.
7. **[VERMUTUNG]** Structural reason for claim 6: every split is caused by the parent being relaxed-feasible, so a nogood cannot be widened past the split level of the square just split. It is not a proof, because the relaxation is not exactly monotone under changes of the chord subdivision.
   - Files: `DESIGN.md`.
8. **[FLOAT]** Per-cube DFS at n = 17, T = 4.645, from Knuth dives without learning:
   - E1-pattern cube: minimum leaf depth 29 at T = 4.55 / 4.60 / 4.645 / 4.665; medians 36 / 36 / 37 / 38; Knuth means 6.3e12 / 3.0e13 / 7.6e14 (1.1e15 with PB) / 7.0e14.
   - Burns cube: depths 24-63, Knuth 6.5e16.
   - Random surviving cubes: minimum depth 20 / 22 / 23, Knuth 6.3e10 / 3.4e10 / 1.0e13.
   - Cost: 38-137 ms per oracle call.
   - A 10x larger inner node budget leaves the depths unchanged (UNK share 12% against 13%).
   - At closure: all angle intervals ~22 deg (median 21.6), median 2 box splits, refutation support median 4 squares.
   - Files: `out/p17_E1_knuth.json`, `out/p17_E1_knuth_pb.json`, `out/p17_E1_knuth_T455.json`, `out/p17_E1_knuth_T460.json`, `out/p17_E1_knuth_T4665.json`, `out/p17_Burns_knuth_pb.json`, `out/p17_rand0_knuth_pb.json`, `out/p17_rand1_knuth_pb.json`, `out/p17_rand4_knuth_pb.json`, `out/p17_E1_knuth_nl20k.json`, `out/closure_E1_T4645.json`, `out/p17_E1_dfs_pb.json`.
9. **[VERMUTUNG]** The floor of claim 8 is an artefact of per-cube DFS that splits one square at a time. Relaxations without orientation information are disc-limited and the survivors are disc-feasible, so all squares must be localised to about class resolution. A class-level master with learned local clauses avoids this product.
   - Files: `DESIGN.md`.
10. **[FLOAT]** Charge top layer at 4.645, orientation unknown. The tables are exact integers from path A (g9/S8 engine copy), but no path-B re-check was run, hence FLOAT.
    - Frozen Kleddamag v1.1.0 weights, split-transported: 0% kill; per-type minima down to 0.829 M/17 at the centre, so the frozen 17 Gamma_4.645 / M <= 0.829.
    - LP-optimised 'all' bundle: kills 41.9% of the 1.15e9 geometric survivors, leaving ~8.4e7 mod D4 (g8's exact histogram, a superset by monotonicity).
    - E1/Burns/L3/M2 cubes: charge sums 0.949 M at the root and 0.963-0.965 M at the basin angles.
    - Files: `out/bundle_Kfrozen_T4645.json`, `out/table_Kfrozen_T4645.json`, `out/table_T4645_n6_all.json`, `out/lp/T4645_n6_all_bundle.json`.
11. **[FLOAT]** PB cutting-plane ladder at 4.645 (HiGHS MIP with tiles x signed classes, 5,082 tile nogoods, class-count theorems):
    - the deepest survivor (min over survivors of max over bundles of sum/M) is 0.8596 with 5 bundles, 0.9543 with 6 and 0.9693 with 7;
    - 3x finer classes still give 0.9693;
    - the rung is not closed.
    - Files: `out/pb_ladder_T4645.json`, `out/pb_ladder_T4645_minmax.json`, `out/pb_ladder_T4645_minmax6_enum.json`, `out/pb_ladder_T4645_minmax7.json`, `out/pb_ladder_T4645_minmax7_sub3.json`, `out/table_T4645_n6_c0.json`, `out/table_T4645_n6_c1.json`, `out/table_T4645_n6_c2.json`, `out/table_T4645_n6_c3.json`, `out/table_T4645_n6_hinge.json`, `out/table_T4645_n6_hinge2.json`.
12. **[FLOAT]** Class-level CEGAR at 4.645, 2,400 CPU-s:
    - 1,933 master iterations;
    - 1,857 refuted by clauses from 3x3 neighbourhoods (sizes 2-6), 23 by full-oracle clauses (sizes 9-17);
    - 53 survivors, all UNK, with charge ratios 0.97-0.999;
    - no saturation.
    - Files: `out/class_cegar_T4645.json`.
13. **[VERMUTUNG]** Cost model. Per-cube covering of the rung 4.645 needs >= 3e10 CPU-h even at 3 µs per cell. With an 80-core server (7.0e5 CPU-h per year) that is 4e4-4e6 years. The full proof at U is harder, because the slack at the window boundary is ~5e-4 instead of 0.03.
    - Files: `DESIGN.md`.
14. **[VERMUTUNG]** Recommendation. The only SAT-type routes with a realistic chance are:
    - the PB cutting-plane counting ladder, with a certificate from exact tables plus VeriPB/PBLean;
    - the class-level master, if gate G-S passes.
    Neither reaches U without the endgame windows and a type-forcing top layer.
    - Files: `DESIGN.md`.

## key numbers

- n = 5 (s = 2.70711), exact: L = 2697/1000, 57,209 cells, 2,430,983 Farkas leaves, min margin 9.5e-7, search 999 CPU-s, check 492 CPU-s.
- n = 6 (s = 3), exact: L = 14/5, 56,508 cells, 6,698,297 leaves, min margin 2.1e-7, search 2,228 CPU-s, check 1,246 CPU-s.
- n = 5 cells vs eps: 25,027 / 46,263 / 57,209 for eps 0.05 / 0.02 / 0.01.
- Learning compression of the outer tree: 1.005x.
- n = 17, E1 cube at 4.645:
  - minimum leaf depth 29 (the same at T = 4.55 and 4.665);
  - Knuth ~7.6e14-1.1e15;
  - random cubes: minimum depth 20-23, Knuth 3.4e10-1.0e13.
- At closure: ~22 deg per square; refutation support 4 squares.
- Oracle cost at n = 17: 38-137 ms per call in Python.
- PB layer at 4.645:
  - frozen weights 0% kill; LP 'all' 41.9% kill, ~8.4e7 cubes mod D4;
  - deepest survivor 0.860 -> 0.954 -> 0.969 M.
- Class-level CEGAR: 1,933 iterations, 1,880 clauses, 53 survivors in 40 CPU-min.
- Rung 4.645 by per-cube covering: >= 3e10 CPU-h. An 80-core server gives 7.0e5 CPU-h per year.
- Precedents: empty hexagon 1.73e4 CPU-h / 180 TB; Pythagorean triples ~3.5e4 CPU-h / 200 TB.

## open issues

- **n = 6 at eps 0.1 not finished.** The run was stopped after ~1,000 CPU-s for budget; the partial log is kept. Only eps 0.2 was proved.
- **4.645 charge tables are single-path.** They come from path A only (the g9/S8 engine copy) without a path-B check. The MIP/PB results are float HiGHS runs without certificates, so all ladder statements are FLOAT.
- **Knuth estimates are heavy-tailed** and, by S2's validation, probably under-estimates. The floor statements rest on minimum depths over 110-400 dives.
- **Exit codes in queues 1-2 were not captured** (a bug: `$?` was overwritten by `$(date)`). The checks of n5_L2657 and n5_L2687 are therefore documented by their JSON output (`fails: 0`; the code exits 0 exactly when there are no fails). n5_L2697 and n6_L280 have captured exit codes 0.
- **Not implemented:**
  - angle variables with McCormick envelopes (second-order relaxation);
  - endgame windows as cell containment;
  - a second checker in another language;
  - Lean;
  - a PB solver with VeriPB logging;
  - class-aware hinge targets.
- **Gates G-S and G-P are OFFEN.**
- **The monotonicity used in claim 7 is not exact.**

## next steps

1. **Gate G-P.** Iterate the PB cutting-plane loop at T = 4.642 and 4.645:
   - class-aware LP targets (extend g9 lpopt to class vectors);
   - more wall/corner sites; 8x8 or 16x16 cells.
   Stop if there is no gain of >= 0.005 per 3 iterations. On an 80-core server, run bundle designs in parallel at ~5 CPU-min each.
2. **If the MIP becomes infeasible:**
   - verify all tables with path B;
   - solve the PB instance with a proof-logging PB solver (VeriPB format) and check it with VeriPB (and later PBLean);
   - together with g8's exact tile nogoods and g9's class-count theorems, this gives the new record s17 > T.
3. **Gate G-S.** Run `src/class_cegar.py` for >= 1e4 iterations with C++ or cvc5 inner solving. Measure the survivor rate and the depth at which survivors close.
4. **Use the n2 certificate format and checker** for all local certificates: SEMI-E1 remainder, pocket window, L3 valley, arch core. Write checker 2 in C++/Rust with GMP.
5. **Lean.** Formalise the lemmas of `tex/cegar_lemmas.tex` in Lean 4/Mathlib. The n = 5 certificate (2.4e6 leaves) is a realistic first reflective check.
6. **le6-cluster-cuts (wave E).** Cuts help the per-cube floor only if they act on cells whose orientation is still unknown. Measure against the 2^29 floor and the 22-deg closure scale.
7. **No CPU for global covering at n = 17** without R1/R2/R3 (`DESIGN.md` section 8).

## corrections to prior work

- **S8 RESULT, frozen-weight T-scan table, row T = 4.645 (placeholders).** The exact 6x6 per-cell tables at 4.645 (frozen, split transport) give per-type minima down to 0.829 M/17 (centre cells). Hence 17 Gamma_4.645 / M <= 0.829 (path A, FLOAT label). The collapse at 4.645 sits in the interior cells, not only in the corner cores near 0 deg.
- **The expectation that SAT-style clause learning compresses geometric covering** (implicit in the Programme N motivation) does not hold for the outer refinement over continuous parameters: measured 1.005x at n = 5. It holds for the inner disjunctive search (n1). The class-level master is the variant in which learning can act.
- **The interim floor "~2^29 per E1 cube"** cited in GLOBALPROGRAMM (wave E) is a property of per-cube, one-square-at-a-time DFS. At closure only ~4 squares carry the refutation, at ~22 deg resolution. Near-field cuts (le6) should therefore be judged on orientation-unknown cells or inside a class-level master.
