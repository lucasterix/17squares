# Result: g7-methods-lit

## label
g7-methods-lit

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit

## gate_report
transferable:
- Localize, then certify. Every proof of a generic algebraic packing optimum (circles n = 10 with degree 18 in 1990; n ≤ 33 by 2021) is a global B&B that only localizes the optimizers, followed by a local argument. Our LOCAL/SEMI-E1 and word theorems are that endgame.
- Markót's tiling with group elimination. At most one centre per tile; 6×6 tiles on [1/2, L−1/2]² (exact) give C(36,17) = 8.6e9 raw patterns, similar to Markót's 1e10–1e12. Grow/Join by region counts, reuse of closed regions for every smaller L, and free-object handling for rattler 9 also carry over.
- Unavoidable sets with Stromquist refinement, i.e. counting at nodes. jlevy's PR #235 says the same: "the per-node bound must be a counting bound".
- Kleddamag charges (replayed by S8) and jlevy's BC-240.
- Kepler linear assembly / Hales–Kusner meet-in-the-middle over certified low-dimensional tables; B1 is the 1-D prototype.
- Exact certificates in a VIPR-like format.
- Partly: contact-graph enumeration (Musin–Tarasov used ipopt, a non-rigorous solver, in the last step) and Nagamochi rectangle capacities.

not transferable:
- SDP/Lasserre/θ and flag algebras for the global layer: sharp only in homogeneous spaces; level 17 would be needed.
- Generic interval CSP with free rotations: the state of the art is 3 unit squares in a circle (2019).
- Pure point-weight counting: proved ceiling 4.65625.
- Area scoring for a finite container.
- Formal verification now.

top-3 recommendations:
- R1: make the global cover target "every packing with L ≤ U lies in a word window" (SEMI-E1 0.03; Burns 0.1°; L3/M2/Cantrell). Give at least 90 % of CPU to the global phase (Markót: 91.6–96.7 %).
- R2: occupancy-first branching with non-disjunctive tests at the top of the tree: localized Kleddamag charges with a few class-tuned bundles, core exclusion, capacity caps, and exact corner/wall lemmas (the frozen charge collapses at corner cores). Use the separating-axis LP only at deep nodes. First measure the half-container pattern kill rate at U − 0.002 (≤ 2 CPU-h).
- R3: certify once a library of inequalities on ≤ 3 squares plus a wall; recombine per type by LP or hash-join; exact certificates with 2 checkers; formalization later.

## summary
G7 surveyed the proof technology for rigorous packing optimality and rated how it transfers to s17 = U. The survey was read-only web work over about 40 sources; files are in lit/ and sources.json. Derived numbers were re-checked exactly (numbers_check.py: 27 PASS, 5/5 negative controls, exit 0). CPU used: 0.001 h.

(a) Circle packing in a square is the only family where computer proofs scaled.
- Floating-point cell combinations with the method of active areas proved n = 10 (de Groot, Peikert, Würtz 1990; the optimum has a degree-18 minimal polynomial), n ≤ 20 (1992) and n ≤ 27 (Nurmela–Östergård 1999).
- Interval B&B proved n = 28–30 (Markót–Csendes 2005; 53/50/21 h) and n = 31–33 (Markót 2021; 26/61/13 CPU-h, 40–100 times faster).
- What made it feasible: pairwise constraints that depend only on distance (polygon active areas), a known incumbent as cutoff, and a tiling with at most one point per tile. Group elimination (symmetry bitsets, pattern rules, Grow/Join of half-squares by point count) cut 1.26e12 raw joins to 8.5e7 units at 2.6 ms each for n = 32. Reuse across cutoffs and handling of free points also helped. The global phase took 92–97 % of the CPU.
- With free rotations, rigorous interval B&B has reached only 3 unit squares in a circle (2019).

(b) Squares in squares. Every exact value (s(2..10), 13–16, 23–25, 34–36, 46–49, …) has a human proof by unavoidable point sets, nonavoidance lemmas and rectangle capacities (Göbel, Kearney–Shiu, Stromquist, Nagamochi, Friedman, Bentz). Only s(5) and s(10) are non-integer, both of degree 2. No proof handles a generic algebraic optimum (search-based). Stromquist's s(10) proof is the template for counting at nodes: tight counting forces a labelling, and refined point sets then give a contradiction.

(c) jlevy: no commits since 25 Sep 08:00Z.
- Rung 0 is closed (T-036: 1.7e8 nodes, about 95 worker-h, a 2e-6 box).
- Rung 1 (H-112) was priced out: in exp-234 no box closed, only 62–67 % of the measure.
- PR #235: "the per-node bound must be a counting bound".
- X-045: no global normal form and no useful local-minimum cutoff.
- Kleddamag's s(11) > 31/8 leaves only 0.054 % to Trump's packing.

(d) SDP/Lasserre/θ bounds are sharp only in homogeneous spaces (spherical codes 2024; spherical polygons on SO(3) 2026) and in general need level α = 17. They do not transfer to the global layer. Two proofs show the pattern that does transfer: certified low-dimensional local tables, recombined by LP or hash-join.
- Kepler/Flyspeck: 2,771 tame graphs; 43,078 LPs checked formally in 15 h; more than 23,000 nonlinear inequalities in about 5,000 processor-h.
- Hales–Kusner pentagons: meet-in-the-middle over cluster tables, 60 h.

Formal verification is feasible later but not now (Lean sphere packing in dimension 8, Feb 2026; 174 TB of LRAT certificates streamed into Lean).

(e) Kleddamag states two limits: M/Γ ≥ 17 is a charge guarantee, not a side-bound theorem; and probes do not obstruct reweighting, new sites or other arguments. His work has no formalization and no human review. No new s(17) claim appeared after S7. All recent claims are lower bounds (up to 4.640020). There is no better packing, no claim that s17 = U, and no external local theorem.

Verdict (VERMUTUNG): a pure B&B is beyond the published state of the art. The largest geometric packing B&B trees have about 1e8 units, so M1's 1e10 per class is 50–100 times larger. The only route with precedent is localize-then-certify, with a counting-type node bound and certified local tables. Our local theory is an asset no other team has.

## milestones
- {"name": "A: (a) circle-packing survey with numbers", "reached": true, "detail": "Markot 2004/2005/2021, Szabo-Markot-Csendes survey, Nurmela-Ostergard 1999, de Groot et al 1990 (OEIS A281065), Montanher et al 2019. Markot 2021 n=32 step table fetched twice; per-step minutes sum exactly to the printed 3644.8 (numbers_check.py)."}
- {"name": "B: (b) squares-in-squares proofs and techniques", "reached": true, "detail": "Stromquist 2003 and Bentz 2010 read in full (local copies); Kearney-Shiu 2002, Nagamochi 2005, Friedman DS7 from abstracts and the survey. Proven values listed; no generic algebraic optimum found."}
- {"name": "C: (c) jlevy n=11 status, node bounds, priced-out items, certificate reach", "reached": true, "detail": "GitHub API: last commit 2026-09-25 08:00:35Z. Read PR #235 (verbatim quotes checked), exp-234 commit, X-045, CERTIFICATE-REACH.md, n-011.md, ideas.md (H-112), Kleddamag 11 repo."}
- {"name": "D: (d) 2014-2026 methods (SDP/Lasserre, flag algebras, interval, formal verification)", "reached": true, "detail": "de Laat-Vallentin 2015, Dostert et al 2021, Cohn-de Laat-Leijenhorst 2024, Oliveira-Spomer-Vallentin 2026, Razborov 2007, Flyspeck 2017 plus the 2024 retrospective, Hales-Kusner 2016, Musin-Tarasov 2015, empty hexagon ITP 2024, Szeider 2026, Lean sphere packing 2026, VIPR, LeanCert."}
- {"name": "E: (e) Kleddamag limits and recent s(17) claims", "reached": true, "detail": "Quotes from the local copy of METHOD.md; release list (v1.1.0 is latest); claim timeline from Green 2000 to 4.640020; Guzhou, Mira, MacIver and arXiv checked for new activity."}
- {"name": "F: deliverables", "reached": true, "detail": "RESULT.md (table a1-e2, R1-R6, 15 labelled claims), sources.json (39), numbers_check.py and .log (exit 0), lit/ (6 PDFs plus text), MANIFEST.json (SHA-256), STATE.md."}

## claims
- {"claim": "No published proof of an exact s(n) for unit squares in a square handles a generic algebraic optimum. The only proven non-integer values are s(5)=2+1/sqrt2 and s(10)=3+1/sqrt2, both of degree 2.", "status": "VERMUTUNG", "evidence": "Search-based. Sources: the proven-values list in Bentz 2010, Friedman DS7, Stromquist 2003, Kingbird status via S7, arXiv listing up to 2026-09-23.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/lit/bentz2010_s13_s46.txt", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/sources.json"]}
- {"claim": "Computer-aided B&B has proved generic algebraic optima for circles in a square. Examples: n=10, whose optimum has a degree-18 minimal polynomial (de Groot-Peikert-Wurtz 1990), and n<=33 (Nurmela-Ostergard 1999; Markot-Csendes 2005; Markot 2021).", "status": "OFFEN", "evidence": "Published results, not checked by us. Sources: OEIS A281065, Szabo-Markot-Csendes survey, PMC8550790.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/lit/szabo_survey_circlepacking.txt"]}
- {"claim": "Markot 2021, n=32 (as reported): 3644.8 min in total. Phases 1+2 take 91.6%. 85,462,259 units were processed at 2.56 ms each. 1.258e12 raw phase-2 joins were cut by more than 1e4x before B&B. Totals for n=31 and n=33 are 1554.3 and 772.8 min.", "status": "FLOAT", "evidence": "The step table was fetched twice from PMC8550790 and the totals are consistent. The derived arithmetic was checked exactly in numbers_check.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/numbers_check.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/numbers_check.log"]}
- {"claim": "Centres of unit squares with disjoint interiors are at distance >= 1 and lie in [1/2, L-1/2]^2. Hence, using the classical values m5=sqrt2/2 and m9=1/2 (Schaer 1965), any open square of side sqrt2 contains at most 4 centres and any open 2x2 square at most 8.", "status": "BEWIESEN", "evidence": "Each square contains the open disc of radius 1/2 about its centre; these discs are disjoint and inside the container. A finite point set in an open square lies in a closed concentric square of side s' smaller than its side, and s'*m_k < 1 for k=5 and k=9. Written out in RESULT.md, claim 4.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/RESULT.md"]}
- {"claim": "On the centre domain [1/2, L-1/2]^2, a 6x6 grid has tile diameter < 1 for every L <= U, so each tile holds at most one centre. A 5x5 grid fails for L > 1+5/sqrt2 = 4.5355, in particular at 4.640020 and at U. The raw occupancy count is C(36,17) = 8,597,496,600, which is at least 1,074,687,075 up to D4.", "status": "VERIFIZIERT-EXAKT", "evidence": "numbers_check.py uses two paths: Fraction arithmetic with the exact U interval from e1_exact.json, and mpmath/math.comb. 5 negative controls are rejected; exit 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/numbers_check.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/numbers_check.log"]}
- {"claim": "jlevy, as reported: no commits after 2026-09-25 08:00:35Z (db3f5f3); PR #235 is open. exp-234 priced out rung 1 (H-112, the full angle range): no box closed, 62-67% of the measure was closed, and the commit says the cost is in the centre enumeration. PR #235 says verbatim: 'the separating-axis LP reaches any target until about twenty pairs are fixed, so the per-node bound must be a counting bound'. X-045 (2026-09-22): no global normal form or exhaustive classification is proved, and no explicit useful local-minimum cutoff exists.", "status": "FLOAT", "evidence": "GitHub REST API: commits, PR #235 body (verbatim quotes re-fetched), commit a42b0de, and the raw X-045 file. All read-only.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/sources.json"]}
- {"claim": "Kleddamag claims s(11) > 31/8 using 12,028 intervals, budget 10,999,479,944 and Gamma = 999,962,528. The gap to Trump's packing is 0.00208 (5.37e-4 relative); at n=17 the relative gap is 7.60e-3.", "status": "OFFEN", "evidence": "External claim, rated V4/C4 by jlevy; we did not replay it. The gap arithmetic was checked exactly in numbers_check.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/numbers_check.log"]}
- {"claim": "Kleddamag's own stated limits (METHOD.md, local copy): a universal M/Gamma >= 17 is 'a universal charge guarantee, not a side-bound theorem'. An exact probe with 17F < M obstructs only that fixed charge and 'does not obstruct reweighting, changed sites, other feature families or other packing arguments'. There is no proof-assistant formalization and no human peer review.", "status": "FLOAT", "evidence": "Documentary claim, read in phase2/external/kleddamag-v1.1.0/bounds/4.640020/METHOD.md and README.md. The release list shows v1.1.0 (2026-09-26 06:48Z) as the latest.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/external/kleddamag-v1.1.0/bounds/4.640020/METHOD.md"]}
- {"claim": "Between the S7 scan (2026-09-26 11:20 UTC) and about 17:30 UTC, no new s(17) claim, better packing, or external local/type theorem appeared. All recent claims are lower bounds, up to 4.640020.", "status": "VERMUTUNG", "evidence": "Search-based. Checked: Kleddamag releases, Guzhou commits (latest 2026-09-25 16:50Z), jlevy, Mira-acc (latest 2026-09-20), MacIver (latest 2026-08-10), the arXiv API, and the Burns and Massa blogs.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/sources.json"]}
- {"claim": "SDP/Lasserre/theta hierarchies and flag algebras do not transfer to the global layer of s(17). The container is bounded with only D4 symmetry, poses have 3 degrees of freedom, and level 17 would be needed. Sharp SDP results exist only in homogeneous spaces, and there is no rigorous dual-verification pipeline for such kernels.", "status": "VERMUTUNG", "evidence": "Assessment based on de Laat-Vallentin 2015, Dostert et al 2021, Cohn-de Laat-Leijenhorst 2024 and Oliveira-Spomer-Vallentin 2026.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/RESULT.md"]}
- {"claim": "On the infinite pose graph, Lovasz theta is at least as strong as any certificate built only from clique features (point captures and pairwise-intersecting rules). Weighted thresholds with budget > 1 are not covered.", "status": "VERMUTUNG", "evidence": "For finite graphs this is the classical inequality theta <= fractional clique-cover number. The extension to topological packing graphs was not checked.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/RESULT.md"]}
- {"claim": "The largest published geometric packing B&B trees have about 1e8 units (Markot n=32: 8.5e7; jlevy T-036: 1.7e8). M1's 1e10 nodes per class is 50-100x beyond this, about 1,250 CPU-h at 0.45 ms per node. A Go therefore needs a node bound that shrinks the tree by at least 1e3 against the plain LP tree, not more CPU.", "status": "VERMUTUNG", "evidence": "The input numbers are reported (FLOAT): Markot 2021, jlevy via S7, and S2's 0.45 ms per node. The comparison is our own assessment.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/RESULT.md"]}
- {"claim": "Calibration of comparable computer proofs, as reported: pentagon packing about 60 h; circles n=31-33 13-61 CPU-h; jlevy T-036 about 95 worker-h; Flyspeck nonlinear part 5,000-9,370 processor-h; empty hexagon SAT proof 17,300 CPU-h. Flyspeck checked 43,078 LPs formally in about 15 h and has 2,771 tame graphs. Musin-Tarasov started from about 1.5e9 plantri graphs, 176,029 survived the first LP step, and ipopt was used for the last survivors.", "status": "FLOAT", "evidence": "Hales et al 2017 text (local copy), Hales-Kusner 2016 text (local copy), Musin-Tarasov 2015 text (local copy), ITP 2024 abstract.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/lit/hales2017_flyspeck.txt", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/lit/hales_kusner2016_pentagons.txt", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/lit/musin_tarasov_2015_N14.txt"]}
- {"claim": "With free rotations, rigorous interval B&B has solved only 3 unit squares in a circle (Montanher, Neumaier, Markot, Domes, Schichl 2019): 61 of 7,140 tile subproblems, using GloptLab.", "status": "OFFEN", "evidence": "Published result, not checked by us (PMC6394747).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/sources.json"]}
- {"claim": "The transferable core for s17 = U is three parts. First, localize, then certify: the global cover only has to reach the word windows, and the endgame is our exact local theorems. Second, occupancy-first group elimination with a counting-type bound at each node. Third, Kepler/meet-in-the-middle assembly of certified local tables.", "status": "VERMUTUNG", "evidence": "Synthesis of rows a1-a3, b3, c2, d1 and d2 of the RESULT.md table.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g7-methods-lit/RESULT.md"]}

## open_issues
- The full texts of Markot-Csendes 2005 (SIAM) and Nurmela-Ostergard 1999 were not read (paywalled). For Markot 2021, per-step tables were extracted only for n=32; for n=31 and n=33 only the totals and phase splits from a single fetch.
- Hales-Kusner case counts and de Laat-Vallentin computational levels were not extracted. The claim that theta dominates clique-type counting on infinite pose graphs is a VERMUTUNG.
- Search coverage is limited to the English web, GitHub, the arXiv API and blogs. Google Scholar, social media and Chinese sources were not checked. No publication of Markot n=34/35 after 2021 was found (search-based).
- The Kingbird fetch returned the Friedman survey content, so the n=17 Kingbird status is taken from S7 (24 Sep).
- R2 is unmeasured. S8's corner-core collapse (frozen charge near 0 at corner cores near 0 deg) makes kill rates with frozen weights likely poor. Class-tuned bundles cost LP time (PLAN v2: 5-13 min per LP), so the number of bundles and pattern groups decides feasibility.

## cpu_hours_used
```
0.001
```

## key_numbers
- Markot 2021 (circles): n=31/32/33 took 26/61/13 CPU-h at 1.73 GHz. 6x8 tiling; 4.24e12/2.25e12/1.09e12 raw tile combinations. For n=32: 85,462,259 processed units at 2.56 ms each; global phases 91.6%.
- Markot-Csendes 2005: n=28/29/30 took 53/50/21 h; 4.23e10/2.55e10/1.11e10 tile combinations; enclosures of width 2e-15 to 2e-14.
- Circles n=10: the optimum has a degree-18 minimal polynomial; computer-aided proof from 1990.
- Squares in a circle with free rotations, rigorous: n=3 only (2019).
- Squares in a square, proven non-integer optima: only s(5)=2+1/sqrt2 and s(10)=3+1/sqrt2.
- jlevy T-036: 1.7e8 nodes, about 95 worker-h, box width 2e-6. Rung 1: 18 boxes, 3.5-4.0M nodes each, 62-67% of measure closed.
- Kleddamag: s(11) > 31/8, gap 0.00208 (0.054%); s(17) > 4.640020, gap 0.0355 (0.76%).
- Flyspeck: 2,771 tame graphs; more than 23,000 nonlinear inequalities in about 5,000 processor-h; 43,078 LPs in about 15 h.
- Musin-Tarasov N=14: about 1.5e9 graphs, 176,029 left after LP step 1, ipopt used at the end.
- Squares tiling (exact): a 6x6 grid is minimal for L > 4.5355; C(36,17) = 8,597,496,600 patterns, at least 1,074,687,075 up to D4.
- Largest geometric packing B&B trees: about 1e8 units. M1's threshold of 1e10 per class is 50-100x beyond that.

## next_steps
- g6/gx: run the R2 measurement (at most 2 CPU-h). At T = U - 0.002, measure the kill rate of half-container occupancy patterns (k = 8, 9, 10) under localized charges, using the frozen S8 bundle and 3-5 class-tuned bundles, together with core exclusion and capacity caps. Compare against the S2 LP tree on the validated n=8/10 trees.
- gx: adopt R1, i.e. the global cover target is the word windows. Derive the node-bound precision needed per region from S1.1's g(delta) and the window radii.
- g3/g4: produce exact corner and wall lemmas and a library of inequalities on at most 3 squares plus a wall (R3). Pilot an LP assembly on the Burns/L3/M2 near-basins.
- S3 manuscript: cite Stromquist 2003 (template), Markot 2021 (precedent for localize-then-certify), jlevy BC-240 and Kleddamag v1.1.0.
- Re-run the S7 front check before G2 and before any publication. Watch jlevy BC-384 (the stronger per-node bound) and new Kleddamag releases.

## corrections_to_prior_work
- No substantive corrections.
- Clarification: S7 reported jlevy as having no push after 2026-09-25 10:54Z. The GitHub API gives the last commit timestamp as 2026-09-25 08:00:35Z (merge db3f5f3); the difference is push time versus commit time. Either way there has been no activity since.
