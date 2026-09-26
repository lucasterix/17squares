# Result: g7-methods-lit (Strand G7, technology transfer)

## label
g7-methods-lit

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit

## gate_report
transferable: (1) "localize, then certify" — every proof of a generic algebraic optimum in packing (circles n = 10, degree 18, 1990; n <= 33 by 2021) is a global B&B that only localizes all optimizers into small boxes, then a local argument; our LOCAL/SEMI-E1 and word theorems are exactly that endgame; (2) Markot's tiling (<= 1 centre per tile: 6x6 tiles over [1/2, L-1/2]^2 work for every L <= U and are the minimal square grid for L > 4.5356, exact) with group elimination (Grow/Join of region counts, pattern rules, symmetry, reuse of closed regions for all smaller L) and free-object handling (rattler 9); (3) unavoidable sets with Stromquist refinement (tight counting forces a labelling, then refine) = counting at B&B nodes; this is jlevy's conclusion too (PR #235: "the per-node bound must be a counting bound"); (4) Kleddamag charges (already replayed by S8) and jlevy's BC-240 local certificate (already in LOCAL-E1); (5) Kepler/Hales-Kusner assembly: certified low-dimensional local tables joined by LP or hash on interface variables (the B1 chain lemma is the 1-D prototype); (6) exact LP/Farkas certificates in a VIPR-like format with independent checkers (Flyspeck: 43,078 LPs formally checked in about 15 h). partly: contact-graph enumeration (Musin-Tarasov: about 1.5e9 plantri graphs; the final step used ipopt, which is not rigorous), Nagamochi-type rectangle capacities, Theorem-7-type local density caps.
not transferable: SDP/Lasserre/theta hierarchies and flag algebras for the global layer (bounded square container, only D4, 3-dof poses; the hierarchy converges only at level 17; sharp SDP cases are rare, spherical/homogeneous only); plain interval CSP B&B with free rotations (state of the art: 3 unit squares in a circle, 2019); pure point-weight counting (proved ceiling 4.65625 at n = 17); Delaunay/area scoring for a finite container; formal verification now (Flyspeck took 11 years; nonlinear parts cost 5,000 processor-hours).
top-3 recommendations: (R1) define the global cover target as "every packing with L <= U lies in a word window (SEMI-E1 r = 0.03, Burns 0.1 deg, L3/M2/Cantrell)" and plan >= 90 % of the CPU for the global phase (Markot 2021: 91.6-96.7 %); (R2) put occupancy-first branching with non-disjunctive per-unit tests at the top of the tree: centre tiles, localized Kleddamag charges with a few class-tuned weight bundles, core exclusion, region-count Grow/Join. Pair it with exact corner/wall lemmas, because the frozen charge collapses on corner cores near 0 deg (S8). Keep the separating-axis LP tree only at deep nodes. First measure the kill rate of half-container patterns at T = U - 0.002 (at most 2 CPU-h); (R3) Kepler-style assembly: a library of exact inequalities on at most 3 squares plus a wall (at most 9 variables), certified once; recombine them per combinatorial type by LP or meet-in-the-middle join, extending B1 from 1-D chains to 2-D region interfaces; emit exact certificates checked by two independent checkers and defer formalization.

## summary
Scope: literature and external-code survey (read-only web, about 40 sources), plus an exact re-check of every derived number (numbers_check.py: 27 PASS, 5/5 negative controls rejected, exit 0). CPU used: about 0.001 CPU-h.

(a) Circle packing in a square is the only packing family where computer proofs scaled. Early proofs used floating-point cell combinations with the method of active areas: n = 10 (de Groot, Peikert and Würtz 1990; the optimum has a degree-18 minimal polynomial), n <= 20 (1992) and n <= 27 (Nurmela and Östergård 1999). Rigorous interval B&B followed:
- Markót and Csendes 2005: n = 28, 29, 30 in 53, 50 and 21 h.
- Markót 2021: n = 31, 32, 33 in 26, 61 and 13 CPU-h, 40-100 times faster than 2005.

Markót 2021 uses a 6×8 tiling with 1e12-4e12 raw tile combinations, polygon active areas, bitset symmetry filtering, Grow/Join of half-squares by point counts, a local density cap (Theorem 7) and reuse across n (Theorem 6). For n = 32, 8.55e7 units were processed at 2.56 ms each, and the global phases took 91.6 % of the CPU. What made it feasible: pairwise constraints that depend on distance only, a known optimum as the cutoff, and group elimination.

With free rotations, rigorous interval B&B has reached only 3 unit squares in a circle (Montanher et al. 2019).

(b) Squares in squares. All proofs (Göbel; Kearney–Shiu 2002; Stromquist 2003; Nagamochi 2005; Friedman DS7; Bentz 2010) are human proofs built on unavoidable point sets, nonavoidance lemmas and rectangle capacities. Proven values:
- s(n) for n = 2–10, 13–16, 23–25, 34–36, 46–49, … (k² − 2, k² − 1 and k² for every k; k² − 3 only for k = 4 and 7);
- the only non-integers are s(5) = 2 + 1/√2 and s(10) = 3 + 1/√2.

No proof handles a generic algebraic optimum (VERMUTUNG, search-based). Stromquist's s(10) proof is the template for "counting at nodes": 10 unavoidable points force a labelling, and point substitution then gives a contradiction.

(c) jlevy's n = 11 programme has had no commits since 2026-09-25 08:00Z.
- Rung 0 is closed: T-036, 1.7e8 nodes, about 95 worker-h, a 2e-6 box.
- Rung 1 (H-112) was priced out: exp-234 closed no box, only 62–67 % of each box's measure.
- PR #235 concludes that the per-node bound must be a counting bound.
- X-045 (22 Sep) says no global normal form or classification has been proved. Its preferred route is "resource profiles force angle/role tubes".
- Kleddamag has s(11) > 31/8, which is 0.00208 (0.054 %) below Trump's packing.

(d) The strongest 2024–2026 SDP results are sharp exact bounds for spherical codes and, in 2026, for spherical-polygon packings via θ on SO(3). None applies to a bounded square container. Recent formal-verification advances are feasible later but are not on the critical path: Lean sphere packing in dimension 8 (February 2026), 174 TB of LRAT certificates streamed into Lean, and a Lean-verified encoding for the empty-hexagon result.

(e) Kleddamag's stated limits:
- "M/Γ ≥ 17 is a charge guarantee, not a side-bound theorem."
- Probes obstruct only the fixed charge, "not reweighting, changed sites, other feature families or other packing arguments".
- There is no formalization and no human peer review.

No new s(17) claim appeared after the S7 scan. The latest are Kleddamag's 4.640020 (26 Sep) and Guzhou's 4.62003 (25 Sep).

Implication for the race: both external teams are converging on "counting forces structure". Nobody has a global architecture at n = 11 or n = 17. Our local theory (LOCAL-E1, pocket, Burns word) is the asset nobody else has.

## Main table

Legend for the last column: YES / PARTLY / NO, with the reason.

| # | Technique | Source (URL, date) | What it proved | Scaling / cost | Transferable to n = 17 |
|---|---|---|---|---|---|
| a1 | Method of active areas + cell/tile combinations, floating point | de Groot–Peikert–Würtz 1990 (IPS report 90-12; OEIS A281065 https://oeis.org/A281065); Peikert et al. 1992; Nurmela–Östergård, DCG 22 (1999) https://link.springer.com/article/10.1007/PL00009472; history in Szabó–Markót–Csendes (2005) https://www.inf.u-szeged.hu/~pszabo/Pub/45survey.pdf | Circles in a square: n = 10 (optimum of degree 18), n ≤ 20, n ≤ 27 (computer-aided, float) | For n = 28 the old method needed about 1000× the n = 27 time ("several decades") | PARTLY. The n = 10 proof shows a computer B&B can settle a generic degree-18 optimum. Tiling transfers: at most one centre per tile of diameter < 1. Distance-only elimination does not: square overlap depends on angles. |
| a2 | Interval B&B, "reliable" | Markót 2004, Numer. Algorithms 37, https://link.springer.com/article/10.1023/B:NUMA.0000049472.75023.0a; Markót–Csendes, SIAM J. Optim. 16 (2005) 193–219, https://epubs.siam.org/doi/10.1137/S1052623403425617 | n = 28, 29, 30; optimum enclosures of width 2e-15 to 2e-14; free circles handled by machine-point substitution | 53 / 50 / 21 h (2005 desktop); 4.23e10 / 2.55e10 / 1.11e10 tile combinations | PARTLY. Architecture transfers: global phase, then result boxes, then local exactification. So do free-object handling (rattler 9) and the monotone cutoff. |
| a3 | Improved interval methods: polygon active areas, symmetry bitsets, tile-pattern matching, Grow/Join by half-square counts, Thm 6 (reuse across cutoffs), Thm 7 (≤ 9 points in any 0.5×0.5, from f₁₀*) | Markót, J. Glob. Optim. 81 (2021) 773–803, https://pmc.ncbi.nlm.nih.gov/articles/PMC8550790/ | n = 31, 32, 33; enclosures of width about 1e-15; structures of Graham–Lubachevsky and Boll et al. confirmed; 4 / 3 / 1 free points | 26 / 61 / 13 CPU-h at 1.73 GHz; raw combinations 4.24e12 / 2.25e12 / 1.09e12. n = 32: 8.55e7 processed units at 2.56 ms each; global phases 91.6 %; phase-2 joins reduced about 1.5e4× by pattern and symmetry filtering before B&B. 40–100× faster than 2005. The author expects n = 34, 35 at similar cost (not found published). | PARTLY. Group elimination and region counts transfer conceptually and are the key speed-up. The per-unit test must become charge- and core-based for squares. |
| a4 | Rigorous interval CSP with free rotations (sentinels, triangle tiling, GloptLab) | Montanher–Neumaier–Markót–Domes–Schichl, J. Glob. Optim. 73 (2019), https://pmc.ncbi.nlm.nih.gov/articles/PMC6394747/ | 3 unit squares in a circle (first open case) | 61 of 7,140 subproblems; 628 s for one instance | NO as the main method: it scales only to n = 3. YES as a warning. |
| b1 | Unavoidable point sets, nonavoidance lemmas, "duality" | Göbel 1979 (via Bentz); Kearney–Shiu, EJC 9 R14 (2002-02-11), https://www.combinatorics.org/ojs/index.php/eljc/article/view/v9i1r14; Friedman DS7 (2009), https://erich-friedman.github.io/papers/squares/squares.html; Bentz, EJC 17 R126 (2010-09-13), https://www.combinatorics.org/ojs/index.php/eljc/article/download/v17i1r126/pdf/ | s(2..9); s(6) = s(7) = 3; single values 14, 15, 24, 35 (Friedman); s(13) = 4 and s(46) = 7 (Bentz) | Human proofs; tight only at integer optima | YES as the ancestor of Kleddamag counting. None reaches a generic algebraic optimum. |
| b2 | Rectangle capacity: at most ab − (a+1−⌈a⌉) − (b+1−⌈b⌉) unit squares | Nagamochi, EJC 12 R37 (2005-07-30), https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r37 | s(k²−1) = s(k²−2) = k for all k ≥ 2 | Human proof | PARTLY. Useful for far-field strip and rectangle lemmas; loose at non-integer sides. |
| b3 | Stromquist refinement: 10 unavoidable points, so each box holds exactly one; point substitution; a 13-point set then gives a contradiction | Stromquist, EJC 10 R8 (2003-03-18), https://www.combinatorics.org/ojs/index.php/eljc/article/view/v10i1r8 | s(10) = 3 + 1/√2; s(11) ≥ 2 + 4/√5 = 3.7889; 45°-restricted optimum for n = 11 is 2 + (4/3)√2 | Human, no computer | YES as a template: tight counting forces a labelling, then refine. This is counting at B&B nodes (Layer B). Only degree-2 optima so far. |
| c1 | Weighted fractional unavoidable sets, threshold atoms, dilation limits (T-018 to T-033); Kleddamag adaptive parent-core certificate | https://github.com/jlevy/squares (packing/frontier/n-011.md; last commit 2026-09-25 08:00Z); https://github.com/Kleddamag/11-squares-certified-bound (2026-09-22) | s(11) ≥ 3.8269975 (first-party); s(11) > 31/8, gap 0.00208 = 0.054 % to Trump | Kleddamag: 12,028 angle intervals; budget 10,999,479,944; Γ = 999,962,528; checkers take tens of minutes | YES (already used: S8 replayed v1.1.0 at n = 17). |
| c2 | Fixed-angle LP cell tree (separating axes, inscribed cores, strong branching) | jlevy T-035/T-036 (2026-09-24), exp-234 (commit a42b0de), PR #235 (open, 2026-09-25) https://github.com/jlevy/squares/pull/235, ideas.md (H-112), X-045 (2026-09-22) | Trump optimal within F₆,₅ on a half-tangent box of width 2e-6 (rung 0). Rung 1 (H-112, full angle range) priced out. | About 1.7e8 nodes, 8.6e8 LPs, about 95 worker-h. Enclosure reach 2.93e-5 against BC-240's 4.04e-3. exp-234: 18 boxes, 3.5–4.0M nodes each, 62–67 % of measure closed, no trend; a-priori estimates 1e3–1e4× too low. PR #235: "the per-node bound must be a counting bound". | PARTLY. It confirms our S2 no-go for a plain LP tree at n = 17 (extrapolated 8e12–2e13 nodes). |
| c3 | BC-240 local isolation certificate (zero cones from exact stresses, face-LP modulus, second-order remainder) | jlevy BC-240/BC-382 | Trump isolated with radius 0.0040426 | 128 branches, 8,448 face LPs | YES (already the basis of LOCAL-E1; must be cited). |
| c4 | Certificate-reach analysis (obstruction families, ceilings) | jlevy packing/frontier/CERTIFICATE-REACH.md; PR #235 (BC-387) | Fractional reach 3.81 (n = 11) and 4.59 (n = 17); point-weight ceiling 4.65625 at n = 17; D4 point-atom ceiling 3.8288 at n = 11; capacity-one ceiling lemma (unreviewed) | — | YES. Use obstruction probes to price any counting variant before building it. |
| d1 | Kepler / Flyspeck: tame-graph enumeration + per-graph LP over linearized, interval-verified nonlinear inequalities ("linear assembly") + formal proof | Hales et al., Forum Math. Pi 2017, https://arxiv.org/abs/1501.02155; retrospective 2024-02-12, https://arxiv.org/abs/2402.08032 | Kepler conjecture (formal, 2014) | 2,771 tame graphs (2e7 intermediate, Isabelle, hours); >23,000 nonlinear inequalities (≤ 6 variables) in about 5,000 processor-h (rerun 9,370); 43,078 LPs formally in about 15 h | PARTLY. The pattern "finite type list + per-type LP over certified low-dimensional inequalities" fits our word/type structure; B1 is the 1-D prototype. Formal verification: later. |
| d2 | Delaunay-cluster area bounds + interval arithmetic + automatic differentiation + meet-in-the-middle (hash-join of cluster tables on interface variables) | Hales–Kusner, arXiv 1602.07220 (v2 2016-09-13), https://arxiv.org/abs/1602.07220 | Densest packing of regular pentagons, (5−√5)/3 (rotations allowed) | About 5,000 lines of OCaml; about 60 h on a quad-core 2.6 GHz | PARTLY. The MITM join of certified local tables transfers. Area scoring for a finite container with a degree-18 optimum does not. |
| d3 | Irreducible contact-graph enumeration + LP domain elimination | Musin–Tarasov, Exp. Math. 24 (2015), https://arxiv.org/abs/1410.2536 (also N = 13, 2012) | Tammes N = 14 (and 13) | About 1.5e9 plantri graphs; 173,207 + 2,822 survive LP step 1; iterative splitting; last survivors decided by ipopt (numerical, a rigor gap) | PARTLY (g5). Needs strong a-priori combinatorics. Squares add contact types, sliders and rattlers; every step must be exact. |
| d4 | SDP / Lasserre / θ hierarchies for packing graphs, with exact rounding | de Laat–Vallentin, Math. Program. 151 (2015), https://arxiv.org/abs/1311.3789; Dostert–de Laat–Moustrou, SIAM J. Optim. 2021, https://arxiv.org/abs/2001.00256; Cohn–de Laat–Leijenhorst 2024-03-25, https://arxiv.org/abs/2403.16874; de Oliveira Filho–Spomer–Vallentin 2026-04-23, https://arxiv.org/abs/2604.21451 | The hierarchy converges at level = α. Sharp exact bounds for several spherical codes; optimality for several spherical-polygon packings (θ on SO(3)) | Sharp cases are rare; needs homogeneous spaces and harmonic analysis | NO for the global layer. The container is bounded with only D4 symmetry, poses have 3 dof, level 17 would be needed, and there is no rigorous dual-verification pipeline for such kernels. PARTLY as theory: point-capture and intersecting-rule counting are clique-cover (LP) certificates, and θ of the same graph dominates them (VERMUTUNG for the infinite graph). |
| d5 | Flag algebras | Razborov, JSL 72 (2007) 1239–1282, doi 10.2178/jsl/1203350785; Lean formalization, arXiv 2607.23500 (2026-07) | Asymptotic extremal combinatorics | — | NO: no fixed-n geometry. |
| d6 | Exact LP/MIP certificates (VIPR) | Cheung–Gleixner–Steffy, https://arxiv.org/html/1611.08832v2; exact SCIP propagation, https://arxiv.org/html/2403.13567 (2024); CP 2026 black-box VIPR, https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2026.52 | Certified MIP optima | Checker in exact rational arithmetic | YES: certificate format for cell-tree branch disjunctions and Farkas/dual leaves, with independent checkers. |
| d7 | Formal verification of large computations | Empty hexagon: 17,300 CPU-h SAT + Lean-verified encoding, ITP 2024, https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITP.2024.35; Szeider 2026 (174 TB LRAT streamed into Lean), https://arxiv.org/abs/2607.00815; Lean sphere packing in dim 8, sorry-free Feb 2026 (final stages by Math Inc.'s Gauss), https://arxiv.org/abs/2604.23468; LeanCert (verified interval arithmetic), https://github.com/xiahongchi/leancert | Formal certificates at 1e14-byte scale | — | PARTLY / LATER. Formalize the reduction lemmas (B1, core inscribing, D4 normal form, compactness) and check certificate files with a verified checker once a full proof exists. |
| e1 | Kleddamag v1.1.0 universal charge certificate: point, weighted-threshold and intersecting-rule features over 2,048 angle intervals | https://github.com/Kleddamag/17-squares-certified-bound (2026-09-26 06:48Z); local copy phase2/external/kleddamag-v1.1.0 | s(17) > 232001/50000 = 4.640020 (S8: VERIFIZIERT-EXAKT) | M = 16,978,369,232; Γ = 998,727,933; surplus 5,629 | YES. Stated limits: "M/Γ ≥ 17 … is a universal charge guarantee, not a side-bound theorem". A probe with 17F < M obstructs the fixed charge but "does not obstruct reweighting, changed sites, other feature families or other packing arguments". No formalization, no human peer review. |
| e2 | Recent s(17) claims (all are lower bounds) | Green 2000: 4.4452; Burns Aug 2026: 4.4811; Massa 2026-08-21: 4.5058 (http://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html); anabologyco-maker Aug 2026: 4.57; jlevy T-019: 4.59; T-032: 4.6130; Kleddamag 2026-09-21: 4.619791; Guzhou R052 2026-09-25: 4.62002 / 4.62003; Kleddamag 2026-09-26: 4.640020 | No better packing (Bidwell 1998 stands); no claim that s17 = U; no external local or type theorem for E1 | The front moved +0.195 from 4.4452 (still the record in early August 2026) to 4.640020 by 26 Sep 2026 | Mira-acc idle since 2026-09-20; MacIver idle since 2026-08-10; arXiv (to 2026-09-23) has nothing on s(17). |

## Recommendations (concrete, for gx-synthesis)

**R1. Localize, then certify.**
- Evidence: no proof of a generic algebraic optimum has bounded the side down to the optimum globally. Circles n = 10 (degree 18) and n = 28–33 were all proved by localizing every optimizer into small boxes, followed by a local argument. The local phase took 3.3–8.4 % of the CPU in Markót 2021.
- For us: the global cover must prove only that every packing with L ≤ U + η lies in a word window. The windows are SEMI-E1 (r = 0.03 in normal form, if S1 certifies it), Burns (0.1°), and L3, M2, Cantrell once their word theorems exist.
- The required precision of the node bound is then set by the growth g(δ) at the window boundary. For E1, g(0.03) ≈ 5.4e-4 (FLOAT, S1.1).
- Budget ≥ 90 % of global-cover CPU for the global phase. Improve the node bound rather than the endgame.
- Every closed region at side U stays closed for all smaller sides (monotone cutoff, cf. Markót Thm 6). One tree at U therefore serves all targets.

**R2. Occupancy-first branching with non-disjunctive per-unit tests at the top of the tree.**
- Why: jlevy (T-036, exp-234, PR #235) and our S2 show that the separating-axis LP ignores unbranched pairs until about 20 pairs are fixed. Markót never branches on disjunctions: his combinatorial layer is tile occupancy (at most one point per tile), his eliminations act on all pairs and whole groups at once, and bitset joins cut raw combinations by about 1.5e4× before any B&B.
- Tiling for squares (VERIFIZIERT-EXAKT): a 6×6 grid on the centre domain [1/2, L−1/2]² has tile diameter < 1 for every L ≤ U, so each tile holds at most one centre. A 5×5 grid fails for L > 1 + 5/√2 ≈ 4.5355. There are C(36,17) = 8,597,496,600 raw patterns, at least 1,074,687,075 up to D4 — the same order as Markót's 1e10–1e12.
- Per-unit tests:
  - (i) Σ over occupied tiles of the localized min-charge > M. The S8 engine `min_charge(..., box)` computes it; it is additive, so Grow/Join by columns or halves works as a knapsack DP.
  - (ii) Core exclusion: every square must avoid the common core of each other square's current domain. This is the squares' analogue of active areas.
  - (iii) Local capacity caps from proven point-spreading optima, e.g. at most 4 centres in any open square of side √2 (m₅ = √2/2) and at most 8 in any open 2×2 (m₉ = 1/2).
  - (iv) Exact corner and wall lemmas. S8 found the frozen charge collapses exactly on corner cores near 0°, so frozen weights alone will not kill corner-occupied patterns.
- Use a small library of class-tuned weight bundles and take the maximum over bundles; each bundle is a valid inequality.
- First measurement (≤ 2 CPU-h, g6/gx): at T = U − 0.002, the kill rate of half-container patterns with k = 8, 9, 10 centres, under (a) the frozen S8 bundle and (b) 3–5 class-tuned bundles. Compare the node counts against the S2 LP tree on the validated n = 8 and n = 10 trees.
- Go criterion: surviving pattern groups ≤ 1e4 per class. Only survivors enter the LP cell tree.

**R3. Assembly of certified local tables (Kepler "linear assembly" / Hales–Kusner meet-in-the-middle).**
- Certify once a library of exact inequalities on at most 3 squares plus a wall (≤ 9 variables): pair and triple projection-width bounds, pocket and octagon bounds (MacIver H(δ)), wall and corner lemmas. Use interval or exact methods.
- Recombine per combinatorial type (word, wall pattern, tilt class) by LP (Kepler: 43,078 LPs) or by hash-join on discretized interface variables (pentagons: about 60 h in total).
- Extend B1 from 1-D layered chains to 2-D region interfaces: left and right halves, corner blocks, the pocket.
- Output exact certificates (VIPR-like: branch disjunctions, Farkas/dual leaves, charge sums) checked by two independent checkers in different languages. Defer Lean.

**Further, lower priority**
- (R4) Free-object handling as in Markót: once a hole is certified, replace the rattler's domain by a fixed pose.
- (R5) Keep monitoring counting: at n = 11 counting reached 0.054 % below the optimum within weeks. Expect external n = 17 counting to approach U. This does not prove s17 = U, which needs the equality and local analysis that only we have. Any external exact universal certificate at T can be plugged in as the far field below T.
- (R6) Do not invest in SDP/Lasserre or flag algebras for the global layer. At most, a paper note that θ dominates clique-type counting.

## milestones
- A (a) circle-packing survey with numbers: reached. Markót 2021 n = 32 step table was fetched twice; the per-step minutes sum to the printed 3644.8 (checked exactly).
- B (b) squares-in-squares proofs and techniques: reached. Stromquist and Bentz full texts read (local copies); Kearney–Shiu and Nagamochi from abstracts.
- C (c) jlevy n = 11 status, node bounds, priced-out items, certificate reach: reached. No commits after 2026-09-25 08:00Z; PR #235, exp-234, X-045 and CERTIFICATE-REACH read.
- D (d) 2014–2026 methods (SDP, flag algebras, interval, formal): reached. 12 sources.
- E (e) Kleddamag limits and recent claims: reached. Local METHOD.md quotes; claim timeline; repos of Mira, MacIver, Guzhou and Kleddamag checked.
- F Deliverables: reached. RESULT.md, sources.json (39 sources), numbers_check.py and .log, lit/ (6 PDFs with text extracts), MANIFEST.json, STATE.md.

## claims
Label convention: a result reported in the literature but not checked by us is OFFEN. Reported numbers (CPU, counts) are FLOAT. Our assessments are VERMUTUNG. Exact arithmetic in numbers_check.py is VERIFIZIERT-EXAKT.

1. VERMUTUNG (search-based): no published proof of an exact s(n) for unit squares in a square handles a generic algebraic optimum. The proven non-integer values are only s(5) = 2 + 1/√2 and s(10) = 3 + 1/√2 (degree 2). Evidence: Bentz 2010 intro list, Friedman DS7, Stromquist 2003, Kingbird via S7, arXiv listing to 2026-09-23.
2. OFFEN (published, not checked by us): computer-aided B&B proofs exist for generic algebraic optima in circle packing. Examples: n = 10 (minimal polynomial of degree 18; de Groot, Peikert and Würtz 1990) and n ≤ 33 (Nurmela–Östergård 1999; Markót–Csendes 2005; Markót 2021). Evidence: OEIS A281065, the Szabó et al. survey, PMC8550790.
3. FLOAT (reported numbers; derived arithmetic is VERIFIZIERT-EXAKT in numbers_check.py):
   - Markót 2021, n = 32: total 3644.8 min; the phases (1+2) take 91.6 %.
   - 85,462,259 processed units at 2.56 ms each.
   - Raw phase-2 joins of 1.258e12 were cut by more than 1e4× before B&B.
   - Totals for n = 31 / 33: 1554.3 / 772.8 min.
4. BEWIESEN (elementary): the centres of interior-disjoint unit squares are at distance ≥ 1 and lie in [1/2, L−1/2]². Each unit square contains the open disc of radius 1/2 about its centre; these discs are disjoint and contained in the container.
   - Corollary (BEWIESEN, given the classical point-spreading values m₅ = √2/2 and m₉ = 1/2, the latter due to Schaer 1965): any open axis-parallel square of side √2 contains at most 4 centres, and any open 2×2 square at most 8.
   - Proof: finitely many centres in an open square lie in a closed concentric square of side σ' smaller than its side. The best minimum distance of k points in such a square is σ'·m_k < 1 for k = 5 and 9, which contradicts distance ≥ 1.
5. VERIFIZIERT-EXAKT (numbers_check.py, two paths, exact U interval from e1_exact.json, 5 negative controls, exit 0):
   - the 6×6 grid on [1/2, L−1/2]² has tile diameter < 1 for all L ≤ U_hi;
   - the 5×5 grid has diameter > 1 at 4.640020 and at U, and is valid only for L < 1 + 5/√2 ≈ 4.5355;
   - C(36,17) = 8,597,496,600, and ⌈C/8⌉ = 1,074,687,075.
6. FLOAT (external, as reported), jlevy:
   - no commits after 2026-09-25 08:00:35Z (db3f5f3); PR #235 is open;
   - exp-234 priced out rung 1 (H-112): no box closed; 62–67 % of measure closed; "cost is in the centre enumeration";
   - PR #235: "the per-node bound must be a counting bound";
   - X-045 (2026-09-22): no global normal form or exhaustive classification has been proved, and no explicit useful local-minimum cutoff L exists.
7. OFFEN (externally claimed): Kleddamag s(11) > 31/8 (V4/C4 in jlevy's scale), gap 0.00208 (5.37e-4 relative), compared with 7.60e-3 at n = 17 (gap arithmetic VERIFIZIERT-EXAKT).
8. FLOAT (documentary, local copy): Kleddamag's METHOD.md states two limits.
   - A universal ratio M/Γ ≥ 17 is a charge guarantee, not a side-bound theorem.
   - An exact probe with 17F < M obstructs only that fixed charge, "not reweighting, changed sites, other feature families or other packing arguments".
9. VERMUTUNG (search-based): between the S7 scan (26 Sep, 11:20 UTC) and about 17:30 UTC on 26 Sep, no new s(17) claim, better packing or local theorem appeared (Kleddamag, Guzhou, jlevy, Mira, MacIver, arXiv).
10. VERMUTUNG (assessment): SDP/Lasserre/θ hierarchies and flag algebras are not transferable to the global layer for s(17).
11. VERMUTUNG: for the infinite pose graph, Lovász θ is at least as strong as any certificate built only from clique features (point captures, pairwise-intersecting rules). The finite-graph version, θ ≤ fractional clique-cover number, is classical. Weighted thresholds with budget > 1 are not clique features and are not covered.
12. VERMUTUNG (assessment): the transferable core is "localize then certify" + occupancy-first group elimination with counting per node + Kepler/MITM assembly of certified local tables.
13. FLOAT (reported), calibration of computer proofs:
   - pentagons: 60 h;
   - circles n = 31–33: 13–61 CPU-h;
   - jlevy T-036: about 95 worker-h;
   - Flyspeck nonlinear part: 5,000–9,370 processor-h;
   - empty hexagon: 17,300 CPU-h.

   Our round cap of 250 CPU-h is one to two orders of magnitude below the largest.
14. FLOAT (reported numbers) and VERMUTUNG (the comparison): the largest geometric packing B&B trees we found have about 1e8 units (Markót n = 32: 8.5e7 processed tile combinations; jlevy T-036: 1.7e8 nodes).
   - The M1 threshold of 1e10 nodes per class is therefore 50–100× beyond any published geometric packing B&B.
   - At our 0.45 ms per node it is about 1,250 CPU-h per class.
   - Only SAT-based proofs are larger, e.g. the empty-hexagon proof at 17,300 CPU-h.
   - Hence a Go at M1 needs a node bound that shrinks the tree by at least 1e3 relative to the plain LP tree (extrapolated to 8e12–2e13 nodes for one E1 angle profile, S7), not more CPU.
15. OFFEN (published, not checked): with free rotations, rigorous interval B&B has solved only 3 unit squares in a circle (Montanher et al. 2019). The first open case of squares in a circle is n = 4 (as of that paper).

## key_numbers
- Markót 2021: n = 31, 32, 33 in 26, 61 and 13 CPU-h (1.73 GHz); 6×8 tiling; 4.24e12, 2.25e12 and 1.09e12 raw combinations. For n = 32: 85,462,259 units at 2.56 ms each; global phases 91.6 %.
- Markót–Csendes 2005: n = 28, 29, 30 in 53, 50 and 21 h; 4.23e10, 2.55e10 and 1.11e10 combinations.
- Circles n = 10: optimum of degree 18, computer-aided 1990.
- Squares in a circle, free rotations, rigorous: n = 3 only (2019).
- Squares in a square, proven non-integer optima: s(5) = 2 + 1/√2 and s(10) = 3 + 1/√2 only.
- jlevy T-036: 1.7e8 nodes, about 95 worker-h, box width 2e-6. Rung 1: 18 boxes with 3.5–4.0M nodes each, 62–67 % closed.
- Kleddamag at n = 11: s(11) > 31/8, gap 0.00208 (0.054 %). At n = 17: 4.640020, gap 0.0355 (0.76 %).
- Flyspeck: 2,771 tame graphs; >23,000 inequalities in about 5,000 processor-h; 43,078 LPs in about 15 h.
- Musin–Tarasov N = 14: about 1.5e9 graphs, 1.76e5 left after LP step 1, ipopt at the end.
- Squares tiling (exact): 6×6 grid; C(36,17) = 8.597e9 patterns, ≥ 1.075e9 up to D4.
- Largest published geometric packing B&B: about 1e8 units (8.5e7 Markót n = 32; 1.7e8 jlevy T-036). M1's 1e10 per class is 50–100× beyond that.

## open_issues
- Full texts not read (paywalled): Markót–Csendes 2005 and Nurmela–Östergård 1999. The per-step tables of Markót 2021 were extracted only for n = 32; for n = 31 and n = 33 only the totals.
- The Hales–Kusner case counts were not extracted; only the method, the code size and the total time.
- de Laat–Vallentin computational levels were not extracted. The θ-dominates-clique-counting statement for infinite pose graphs is a VERMUTUNG.
- Search coverage: English web, GitHub, the arXiv API and blogs. Not checked: Google Scholar, social media, Chinese sources. Whether Markót published n = 34 and 35 after 2021 was not found (search-based).
- The Kingbird page fetch returned the Friedman survey content; the Kingbird n = 17 status is taken from S7 (24 Sep).
- R2 is not measured; the kill rates are unknown. S8's corner-core collapse makes frozen-weight kill rates likely poor. Class-tuned bundles cost LP time (PLAN v2: 5–13 min per LP).

## next_steps
- g6 or gx: run the R2 measurement (≤ 2 CPU-h): kill rate of half-container occupancy patterns at T = U − 0.002 with localized charges (frozen, and 3–5 class-tuned bundles), plus core exclusion and capacity caps. Compare with the S2 LP tree on the validated n = 8 and n = 10 trees.
- gx: adopt R1 as the formal target of the global cover. Use S1.1's g(δ) and the word windows to set node-bound precision requirements per region.
- g3 / g4: produce the exact corner and wall lemmas and the low-dimensional inequality library (R3). Test an LP assembly on the Burns, L3 and M2 near-basins.
- S3 manuscript: cite Stromquist 2003 (template), Markót 2021 (localize-then-certify precedent), jlevy BC-240 and Kleddamag v1.1.0.
- Re-run the S7 front check before G2 and before any publication. Watch jlevy BC-384 (the stronger per-node bound) and Kleddamag's releases.

## corrections_to_prior_work
- None substantive.
- Clarification: S7 reports that jlevy has had "no push after 2026-09-25 10:54Z". The GitHub API shows the last commit timestamp as 2026-09-25 08:00:35Z (merge db3f5f3), so 10:54Z is probably the push time. Either way, there has been no activity since.

## cpu_hours_used
0.001

## files
- /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/RESULT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/sources.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/numbers_check.py (+ numbers_check.log)
- /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/lit/ (Stromquist 2003, Bentz 2010, Szabó survey, Flyspeck, Musin–Tarasov, Hales–Kusner: PDF + text)
- /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/MANIFEST.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/STATE.md
