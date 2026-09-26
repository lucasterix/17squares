# Result: b4-forcing

## label
b4-forcing

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing

## milestones
- {"name": "B-M4 (1): precise forcing conjecture", "reached": true, "detail": "tex/forcing.tex Section 4. A mechanism is a certificate tree built from four rules: R0 wall, R1 propagation along a separation, R2 corner turn, R3 off-corner turn. Its level is the number of R3 turns, i.e. squares used as rigid 2D bodies. Stated forms: Conjecture 4.2, level 0 (B2's form), slack <= 0.01 below U+0.005, WIDERLEGT on FLOAT evidence. Conjecture 4.3 (a): every KKT packing with L<U+0.0074 is (1,11)-determined. 4.3 (b): every KKT packing with L<4.69 is (2,12)-determined. 4.3 (c): covering/forcing form. 4.3 (d): MAX-TILT per word. Status VERMUTUNG."}
- {"name": "B-M4 (2): rigorous weaker versions", "reached": true, "detail": "BEWIESEN: validity theorem for all mechanisms of any level; turn lemma; octagon lemma; link-forcing lemma; positional forcing theorem. E1-word chain forcing theorem: under open polyhedral conditions (H1)-(H4) on relative positions, L(c+s) >= 3+2c+3s, global in L, theta and absolute positions. Level-1 word bounds in closed form for Cantrell and L3. Usefulness lemma. FULL-RING without protrusions (given s(5)). Remark that Goebel's 4-point reduction fails with slots. SIX-TILT and full FULL-RING were NOT proved."}
- {"name": "B-M4 (3): targeted counterexample search", "reached": true, "detail": "Push-down from all 47 non-chain basins: 136 chains, all ending at E1 or Burns. Neighbouring-basin census around the non-chain basins: 692 samples. Chain-breaking census around the 24 chain basins: 411 samples. Together 1098 polished KKT endpoints, 855 below 4.70, 5 new levels. Strand C's E1-blind catalogue was classified too. No configuration below U, and no ALERT file."}
- {"name": "B-M4 (4): abort criterion applied", "reached": true, "detail": "The route is dead in its B1/B2 form (level-0 layered chains): Cantrell has L-U=0.0046 and level-0 slack 0.026; L3 has L-U=0.0030 and slack 0.0073-0.0101. By the usefulness lemma a slack above the margin makes a level-0 argument impossible near these two basins. Proposed replacement: a taxonomy by level (L0/L1/L2), which survives every test."}
- {"name": "direction-set artefact found and corrected", "reached": true, "detail": "B2's direction set (tilt-group mean angles) misses exact face normals by about 1e-3 deg, so tight links are rejected at tolerance 1e-7. Adding the exact normals makes B024 level-0 tight and B081 (4.698576, not C4-tight in B2) level-1 tight. All 87 items below 4.70 then become level-2 tight."}

## claims
- {"claim": "Validity theorem: every certificate tree (rules R0 wall, R1 propagation under a separation, R2 corner turn, R3 off-corner turn with the exact support-function term) gives a valid lower bound on L. This holds for every family of unit squares in C_L that realises its separations; disjointness is not needed. The L-coefficient is <= 0. R3 is an identity at the turning square. R2 is tight iff both incoming directions are minimised at a common point.", "status": "BEWIESEN", "evidence": "Theorem 2.2 and Lemma 2.3 in forcing.tex, full proofs. Float check: 83 random feasible non-optimal packings, 249 evaluations, max(bound-L') = -0.0027. Negative controls fire: doubled R3 term 87/87, slop tolerance 0.05 87/87, fake side 79/87.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/tex/forcing.tex", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/tb_checks.json"]}
- {"claim": "Octagon and link-forcing lemmas, positional forcing theorem. Two squares with angles alpha, beta have disjoint interiors iff max_k |n_k . Delta| >= rho = (1+omega(alpha-beta))/2 over the four axes. If Delta lies in the open cell {|n.Delta|<rho for axes n not parallel to d, d.Delta > -rho}, then the separation along d is forced. Hence every word whose links run along face normals is realised under open conditions on centre differences.", "status": "BEWIESEN", "evidence": "Lemmas 3.1-3.2 and Theorem 3.4 in forcing.tex, built on B1's separating-axis lemma.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/tex/forcing.tex"]}
- {"claim": "E1-word chain forcing theorem. Take a packing of any L containing three exactly axis-parallel squares A2, A6, A14 and three squares T3, T8, T0 at a common angle theta in [0, pi/2]. If their centre differences satisfy the open conditions (H1)-(H4), then L(cos theta + sin theta) >= 3 + 2 cos theta + 3 sin theta. Equality holds iff the stated walls and contacts are tight.", "status": "BEWIESEN", "evidence": "Theorem 3.7 in forcing.tex, full proof. It is global: no condition on L, theta or absolute positions.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/tex/forcing.tex"]}
- {"claim": "E1 satisfies (H1)-(H4). Certified minimal slacks: 1, 0.0557998465, 0.8719480735, 0.7235732331, 0.2681586616. The chain gaps and the identity residual both enclose 0.", "status": "VERIFIZIERT-EXAKT", "evidence": "Two code paths agree: B1 local_forcing.py, and my e1word_margins.py. Mine encloses t0 in a rational interval of width 2e-70, checks the exact sign change of P_t with Fractions, and evaluates everything in mpmath interval arithmetic; exit 0. Negative control: shifting square 3 by +0.06 makes the check fail (exit 1).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/code/e1word_margins.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/e1word_margins.log"]}
- {"claim": "Cantrell word (level 1, 8 squares; the single off-corner turn is at side square 13): L >= F_C(phi), closed form in the orientation phi of the +-37 deg squares. L3 word (level 1, 10 squares; the off-corner turn is at floor square 11): L >= F_L3(theta, gamma), closed form.", "status": "BEWIESEN", "evidence": "Propositions 3.9 and 3.10, node values derived by hand. Sympy re-derivation agrees. At the data angles, F_C and F_L3 equal the sides to 1e-15; all separations hold with |gap| <= 5e-15 (verify_words.py, vertex projections, independent of the DP). Those numbers are FLOAT.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/code/cantrell_word.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/code/l3_word.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/verify_words.log"]}
- {"claim": "The Cantrell and L3 words have the same 'word + MAX-TILT' structure as E1. F_C is increasing in phi, and F_C = U at tilt 37.711 deg versus Cantrell's 37.046 deg (margin 0.665 deg). For L3, dF/dgamma = -0.306 per rad, and F_L3 = U at pocket-square angle 36.706 vs 36.139 deg (margin 0.567 deg).", "status": "FLOAT", "evidence": "mpmath evaluation of the closed forms.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/cantrell_word.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/l3_word.json"]}
- {"claim": "Usefulness lemma: if L >= U is proved near a packing P* only through a word's bound, then the word's slack at P* is at most L* - U. So level-0 chains cannot prove L >= U near Cantrell or near L3.", "status": "BEWIESEN", "evidence": "Lemma 4.1 (trivial). Its use rests on FLOAT slacks: Cantrell 0.026 > 0.0046, L3 >= 0.0073 > 0.0030.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/tex/forcing.tex"]}
- {"claim": "Level-0 forcing conjecture (B2's form: every basin below U+0.005 has a layered chain with slack <= 0.01) is false.", "status": "WIDERLEGT", "evidence": "FLOAT evidence only. Cantrell (U+0.0046) has level-0 slack 0.025-0.026 in every variant, in B2, in my census and in strand C's copies. Caveats: the packings are not exactly certified, and level-0 trees using directions outside the finite direction set are not excluded by the computation.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/tb_exactdirs.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/classify_C.json"]}
- {"claim": "Adapted forcing conjecture. (a) Every KKT packing with L<U+0.0074 is (1,11)-determined. (b) Every KKT packing with L<4.69 is (2,12)-determined. (c) Covering: a finite list of words of level <= 2 covers all packings with L<U+0.0074. (d) MAX-TILT holds for each word.", "status": "VERMUTUNG", "evidence": "FLOAT support for (a) and (b), using exact face normals: all 87 catalogued items below 4.70 are level-2 tight with <=12 squares (79 level-1). All 855 census endpoints below 4.70 are level-2 tight (<=13 squares; 12 below 4.69). Everything below U+0.0074 is level-1 tight with <=11 squares. (a) fails first at 4.682975 (B012, level 2). (c) and (d) are untested beyond KKT points.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/tb_exactdirs.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/census_exactdirs.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/summary.json"]}
- {"claim": "Push-down funnel: all 136 MBH push-down chains from the 47 non-chain basins (B2 classes N and n, including L3, Cantrell and 4.693989) end at E1 (95) or Burns (41). No endpoint lies below U.", "status": "FLOAT", "evidence": "search_push.py uses strand C's engine read-only, then SLSQP polish; aggregated by analyze.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/push_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/wide_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/summary.json"]}
- {"claim": "Neighbouring-basin censuses: 1098 polished KKT endpoints, 855 below 4.70, 5 new levels (4.689876, 4.693240, 4.694315, 4.697256, 4.699374, each within 1e-5 to 5e-4 of a catalogued level). Minimum side is U. The only levels below U+0.005 are E1, Burns, L3, M2 and Cantrell. There are no abort candidates (L<U+0.005, level-0 slack >0.01 and not level-1 tight). Strand C's 17 blind levels below 4.70 are all level-1 tight.", "status": "FLOAT", "evidence": "search_local.py (non-chain seeds and chain seeds), classify_C.py, analyze.py, census_exactdirs.py.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/local_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/chainbreak_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/classify_C.json"]}
- {"claim": "B2's direction set, which uses tilt-group means, creates spurious non-tight cases. With exact face normals, B024 (the vertex-vertex case) is level-0 tight, B081 = 4.698576 (not C4-tight in B2) is level-1 tight with 11 squares, and B072 is level-1 tight.", "status": "FLOAT", "evidence": "run_tb_exactdirs.py, odd_fix.py and odd_trace.py. For example, a 4.688103 variant has true normal 44.312967 deg but group mean 44.3124025 deg.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/tb_exactdirs.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/runs/odd_fix.json"]}
- {"claim": "FULL-RING cannot be reduced to Goebel's four points. For 3+sqrt2 < L < 4+1/sqrt2, a 45-deg square protruding by g/2 into a bottom slot avoids all four points (2,2), (2+g,2), (2,2+g), (2+g,2+g) and meets no ring square in an interior point. Without protrusions, FULL-RING follows from s(5).", "status": "BEWIESEN", "evidence": "Remark 4.6 (elementary l1-ball computation) and Proposition 4.5 (s(5) cited, EXTERN).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/tex/forcing.tex"]}

## open_issues
- The covering (forcing) half of Conjecture 4.3(c) is not proved or tested beyond KKT points. Theorem 3.4 reduces each word to open positional conditions, but no finite covering of {L < U+eps} exists.
- MAX-TILT is open for the Cantrell word (tilt <= 37.71 deg) and the L3 word (pocket-square angle <= 36.71 deg). B3 covers E1's word only under extra combinatorial hypotheses, and (H1)-(H4) do not imply them.
- The refutation of the level-0 conjecture is FLOAT. Cantrell and L3 are not exactly certified, and level-0 trees with directions outside the finite set D+ are not excluded.
- The DP finds a best (max-plus) tree, not a smallest one, so sizes (<=11, <=12) are upper bounds. Level counts are upper bounds on the true level. The thresholds 0.0074 and 4.69 are where the data change, not structural constants.
- SIX-TILT and full FULL-RING are not proved: only the no-protrusion case, plus the obstruction remark.
- B2's census numbers that used group-mean directions (C3/C4 non-tight cases at 4.688090 and 4.698576) should be recomputed with exact face normals.
- The catalogue remains biased. The censuses sample only neighbourhoods of catalogued basins; completeness is strand C's job.
- forcing.tex compiles to xdv only (offline tectonic cache lacks fonts); a PDF needs pdflatex elsewhere.

## summary
What was done (about 1h40 of the 150-min budget; all results in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing, SHA-256 of 51 files in MANIFEST.json; draft tex/forcing.tex, 359 lines, compiles without errors).

(1) Precise conjecture. A mechanism is a certificate tree with four rules: wall, propagation along a separation, corner turn, and off-corner turn (exact support-function mixing). Its level is the number of off-corner turns, i.e. squares used as rigid 2D bodies. B1/B2's layered chains are level 0, B2's C2 is level 1, B2's C4 is level infinity.
- The level-0 form tested by B2 is WIDERLEGT on FLOAT evidence: Cantrell has level-0 slack 0.026 at margin L-U = 0.0046.
- A new, rigorous usefulness lemma: a word helps near a basin only if its slack is at most L-U. So level-0 arguments are impossible near Cantrell and near L3 (slack >= 0.0073 at margin 0.0030).
- Strongest form compatible with the data (VERMUTUNG):
  - (a) KKT packings below U+0.0074 are determined by level <= 1 mechanisms on <= 11 squares;
  - (b) KKT packings below 4.69 are determined by level <= 2 mechanisms on <= 12 squares;
  - (c) a covering form and (d) a per-word MAX-TILT half, which together would prove s17 = U.

(2) Rigorous results (BEWIESEN unless noted):
- validity of every mechanism at any level;
- octagon lemma and link-forcing lemma: explicit open cells in the centre difference force a separation;
- positional forcing theorem;
- E1-word chain forcing theorem: (H1)-(H4) imply L(c+s) >= 3+2c+3s, global in L, theta and positions;
- E1 satisfies (H1)-(H4) with binding margin 0.0558 (VERIFIZIERT-EXAKT: interval code with exact P_t sign change, agreeing with B1; the negative control fires);
- closed-form word bounds for Cantrell (F_C) and L3 (F_L3), which reproduce the sides to 1e-15 (FLOAT). Both need a MAX-TILT bound: U would require 0.665 deg more tilt (Cantrell) and 0.567 deg more pocket rotation (L3);
- FULL-RING without protrusions, given s(5), plus an explicit slot square showing that Goebel's 4-point reduction fails.

(3) Search (FLOAT):
- 136 push-down chains from all 47 non-chain basins all ended at E1 or Burns.
- Two neighbouring-basin censuses gave 1098 KKT endpoints, 855 below 4.70 and 5 new levels.
- Strand C's blind catalogue was classified as well.
- Nothing below U. No new level below U+0.005. No abort candidate.

(4) Abort criterion: the route is dead in its level-0 form. The adapted taxonomy L0/L1/L2 survives every test.

A direction-set artefact was found and corrected: group-mean angles missed exact normals. After the fix, all 87 catalogued items below 4.70 are level-2 tight, including B024 and 4.698576.

## key_numbers
- U = 4.675530093604550951634; E1-word margins (certified): 1, 0.0557998465, 0.8719480735, 0.7235732331, 0.2681586616
- Level-0 slack: Cantrell 0.0263 at margin L-U = 0.0046; L3 0.0073-0.0101 at margin 0.0030
- Catalogue items below 4.70 (exact face normals), tight at level 0/1/2/3: 33/79/87/87 of 87; max certificate size 12
- Census: 1098 polished KKT endpoints, 855 below 4.70 (local 531, chainbreak 324); level-1 tight 463+323; level-2 tight 855/855; 5 new levels 4.689876, 4.693240, 4.694315, 4.697256, 4.699374
- Push-down: 136/136 chains end at E1 (95) or Burns (41); min polished side = U; no ALERT
- Cantrell word: F_C = U at tilt 37.711 deg vs 37.046 deg (0.665 deg); slope 0.394/rad
- L3 word: dF/dgamma = -0.306/rad, dF/dtheta = -0.055/rad; F_L3 = U at gamma = 36.706 vs 36.139 deg (0.567 deg)
- Conjecture thresholds: (1,11) below U+0.0074 (first failure B012 4.682975, level 2); (2,12) below 4.69
- Validity check: max(bound - L') = -0.0027 over 83 non-optimal packings; negative controls 87/87, 87/87, 79/87
- FULL-RING slot obstruction holds for g = L-4 > sqrt2 - 1, i.e. L > 4.4142

## next_steps
- Prove MAX-TILT for the Cantrell word (tilt of the +-37 deg squares <= 37.71 deg) and the L3 word (pocket square) with B3's machinery (2D reduction plus arb branch-and-bound). Both are one-angle problems with margins of about 0.6 deg, larger than E1-vs-Burns (0.173 deg).
- Formulate the covering conjecture 4.3(c) as a computer-checkable statement: enumerate words of level <= 1 up to 11 squares, and test on non-KKT sublevel samples (strand C path points) whether every packing with L < U+0.0074 realises one.
- Recompute B2's census with exact face normals, since the group-mean artefact affected its C3/C4 verdicts.
- Exact certification of Cantrell's packing (rational dilation plus exact SAT) together with an all-direction bound on level-0 trees, to upgrade the level-0 refutation from FLOAT.
- FULL-RING: case analysis for slot squares (the depth <= g/2 bound together with a modified unavoidable set).

## route_assessment
Chain forcing is dead in its B1/B2 form (level-0 layered chains) and alive only in an adapted form.

Against the level-0 form:
- Cantrell (U+0.0046) has level-0 slack 0.026 in every variant.
- L3 (U+0.0030) has level-0 slack 0.0073-0.0101.
- By the usefulness lemma, no level-0 chain plus pocket argument can prove L >= U near either basin. This is FLOAT evidence, but robust: the slacks exceed the float error by six orders of magnitude.

For the adapted form (mechanisms with at most one or two squares used as rigid 2D bodies):
- Every catalogued item and every census endpoint below U+0.0074 is level-1 tight, on at most 11 squares.
- Everything below 4.70 is level-2 tight once exact face normals are used.
- Cantrell's and L3's level-1 words have closed-form bounds with the same 'word bound monotone in one angle + MAX-TILT' structure as E1, with angular margins 0.665 and 0.567 deg.
- Push-down from every non-chain basin funnels into E1 or Burns.
- Every word, including the level-1 ones, is forced by open positional conditions (proved), and the E1 word by explicit global polyhedral conditions that E1 satisfies with margin 0.0558.

Against the adapted form:
- Level infinity is always tight at KKT points, so the level is informative only because levels 1-2 are not always tight (68 of 531 and 1 of 324 census endpoints need level 2).
- The covering statement a proof needs is untested beyond KKT points.
- MAX-TILT is proved only for E1's word, and only under extra hypotheses.

Recommendation: continue with the level-graded taxonomy. Pursue E1/Burns (L0) together with Cantrell and L3 (L1) as a four-word endgame, each word with its own one-angle MAX-TILT problem.
