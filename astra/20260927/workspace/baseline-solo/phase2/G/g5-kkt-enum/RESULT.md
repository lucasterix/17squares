# Result: g5-kkt-enum (strand G5, wave G) -- KKT enumeration as an alternative global architecture

label: g5-kkt-enum
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g5-kkt-enum
note (English, all hypotheses explicit): tex/kkt_frameworks.tex, tex/kkt_frameworks.pdf
CPU used: ~3.5 CPU-h of 6 (two attempts; some first-attempt items estimated). No ALERT (nothing below U anywhere).

## Gate report
KKT route: n=5/6 validation = PASS as sampling, not as enumeration (FLOAT): minimum over 6392 / 1965 KKT samples equals
s(5)=2+1/sqrt2 (206 hits, unique G1 framework; exact stress mu=sqrt2/4, nu=1/8 VERIFIZIERT-EXAKT) and s(6)=3 (1884 hits,
75 distinct stressed frameworks); nothing below s(n) in 14837 KKT samples n=3..12; s(10) recovered (4 frameworks), s(12)
(117 frameworks), best known s(11) NOT found (0/818).
framework counts n=5..12 = realised G1 frameworks 49/95/102/58/111/348/311/153 (Chao1 78/198/180/82/228/903/769/525;
coverage 0.997 -> 0.49; FLOAT lower bounds) against admissible untyped candidates 2.3e4 and 1.5e6 at k=5,6 (exact labelled
21,807,220 and 8,685,902,436) and ~2e8, 2e10, 3e12, 6e14, 1e17 at k=7..11 (superset count).
extrapolation n=17 = realised frameworks ~1e3-1e4 (VERMUTUNG; observed 262 G1 frameworks on 166 levels) versus ~1e33
untyped / ~1e55 kind-typed candidates; step E4 adds >=100 k=16 and >=32 k=15 KKT points with L in (4.640020, U)
(61 + 24 distinct frameworks, closest 2.9e-4 below U) that each need a no-fit certificate.
key pruning = only wall pairing bites (marginal x3.9 -> x1.45 for k=3..6); all proven combinatorial conditions together
x9.3, 4.6, 2.8, 2.0 for k=3..6 (decreasing); realisability removes x1e3-1e5 already at k=5,6 = the algebraic solve itself.
verdict = NOT conceivable as a standalone global architecture (VERMUTUNG, every measurement agrees); keep the KKT lemmas
as pruning inside covering / word-theorem nodes.

## Theory (tex/kkt_frameworks.tex; hypotheses (H1)-(H3): closed unit squares, contact allowed, container [0,L]^2,
## signed angles, D4 normal form theta in (-pi/4, pi/4] for labels) -- all BEWIESEN unless marked
- Lemma dil (B2 Lemma 1): d_g in [1/2, sqrt2/2] (wall rows), [1, (1+sqrt2)/2] (pair rows).
- Prop kkt: every local minimiser admits a KKT stress for EVERY selection of separating pieces (MFCQ via dilation);
  stress polytope nonempty, bounded (lam_g <= 2L).
- Prop mech: KKT = frictionless compressive equilibrium of each square + Lambda_R + Lambda_T = 1.
- Prop global: F_x, F_y wall balance, F_x+F_y=1; virtual work sum lam d = L; per stressed component wall pairing and
  sum_C lam d = L (Lambda_R(C)+Lambda_T(C)) > 0; every vertex stress has a connected stressed graph; split virtual work.
- Prop cut (attachment lemma): squares attached by stressed rows to a single square only are unstressed; no square is a
  cut vertex of H_W.
- Prop flow: conserved directional flows; F_x>0 gives an L->R positive-flow path (same for y); F_y=0 possible (n=6, L=3),
  so "stress paths in x AND y" is not necessary.
- Prop local: >=2 contacts per stressed square; 2-force and 3-force members; parallel-force squares are first-order
  sliders. ">=3 non-concurrent contact lines" is NOT necessary: s(5) central square (exact), E1 sliders (FLOAT).
- Prop vertex: vertex stresses have independent rows, m <= 3s+1, connected, no square cut vertex; square polynomial system.
- Prop counts (new): one contact per pair (fixed selection); <=13 square neighbours (area); for vertex stresses
  e_sq + e_w <= m <= 3s+1, which implies the Euler bound without planarity; planarity holds for multiplicity-2 contact
  points and fails in general (3x3 grid at L=3: 28 > 24 edges).
- Prop const: L constant on connected components of KKT sets with fixed rows; finitely many algebraic KKT values
  (EXTERN: semialgebraic geometry).
- Prop rattler: s(n) = min over fully stressed KKT frameworks of k<=n squares beside which n-k squares fit.
- Prop budget: 2(L-sqrt2)/(1+sqrt2) <= sum_pairs lam <= L-1.
- Lemma descent: a uniform descent direction on a cell excludes KKT points (covering add-on; fails near every KKT point).

## Census (FLOAT unless marked)
- n=17 basins (194): all KKT (193 for all selections), 0 generic isostatic, first-order flexes 0-12 (186 positive),
  stress polytope dim 1-22, m-(3s+1) in [-6,16]; vertex stresses m in [10,52], s in [7,17], m-(3s+1) in [-15,0]
  (median -7) -> no Maxwell equality; min(F_x,F_y)=0.287; contacts per stressed square 2-6 (613 two-contact squares);
  VE 1893, EE 1606, VV 151, VW 388, EW 1773; 194 distinct G1, 171 G0, 163 levels; Burns level carried by 3 frameworks.
- campaign C: 519 entries, all KKT, 112 G1 (Chao1 195) on 42 levels; with basins 262 G1 on 166 levels;
  13167 polished endpoints on 4 levels show 8467 raw contact graphs (raw graph is not an invariant).
- small n (table in note): see gate report. At E1/Burns every sampled vertex stress uses the whole stressed set (16/11
  squares); at s(10) vertex stresses use 5-6 squares.
- candidate space: exact labelled counts ABCDE 624 / 90,832 / 21,807,220 / 8,685,902,436 (k=3..6; k<=4 re-checked by an
  independent brute force, 32 condition combinations, negative control, exit 0 -> VERIFIZIERT-EXAKT; k=5,6 single code).
  Superset with e_sq+e_w <= 3k+1 at k=17: 10^48.3 labelled, ~10^32.8 unlabelled untyped, 10^55 kinds, 10^113 full labels.
- E4 (rattler reduction): single deletions from the 33 lowest basins (547 runs): 152 below 4.640020, 100 in W, 289 >= U;
  in W 61 G1 (Chao1 115), 54 levels, closest 2.9e-4 below U; empty disc r_max in [0.316, 0.585], 28/100 >= 1/2;
  re-insertion of a unit square into all 28: min L17 = U, no alert. Double deletions (k=15, 300 runs): 32 in W,
  24 G1, 22/32 with r_max >= 1/2. Largest square of any orientation in the free region (exact SAT formula, grid+NM; controls E1 0.627, E1 minus rattler
  1.000): k=16 sigma* in [0.585, 0.983], never >= 1, 5/100 >= 0.95; the four configurations 2.9e-4 below U have sigma* 0.945-0.983
  but only 14 stressed squares (3 squares to exclude, rattlers movable). k=15: sigma* in [0.648, 1.024]; in one configuration
  (13 stressed, 0.028 below U) a unit square DOES fit, so single-square certificates fail; two-square re-insertion into the
  three best k=15 configurations always returned to L17 >= 4.682716 (no alert).
- algebraic degree of L (PSLQ, acceptance: factor residual < 10^-(dps-30); controls 6/6): E1 18, Burns 5 (all three
  frameworks), Cantrell 16, L3/M2/S007 >24 (no accepted relation); n<=11: 1,2,4,6,8,10, two classes >16; KKT systems need
  1-6 pinned flexes (positive-dimensional).

## Corrections to prior work (own strand)
- contact-grouping bug (first attempt) fixed, all samples/censuses recomputed: e.g. two-contact squares 552 -> 613,
  G0 frameworks 180 -> 171, n=5 G1 frameworks 118 -> 49.
- support-extraction bug in max_support (2/14599 samples) fixed.
- PSLQ acceptance: the first attempt's negative controls returned spurious degree-24 relations; rule tightened; E1 degree
  18 (coefficients = e1_exact.json) stands.
- comb_count condition E was labelled "planar Euler bound"; planarity is not proven in general, but E follows from
  Prop counts(c), so the counts stand.

## Verdict
A KKT-enumeration proof of s(17)=U is not conceivable as an independent architecture: candidate generation cannot be pruned
combinatorially (proven conditions x2 at k=6), realisability pruning is a configuration-space covering, per-framework
solving needs certified real solutions of ~100-variable systems with positive-dimensional components and L of degree up
to 18 and beyond 24, and E4 (k<17 frameworks just below U) reproduces the packing problem. Useful inside other
architectures: KKT exclusion of covering cells, attachment/flow/budget/local rules as constraints in word and pocket
theorems, L constant on slider/rattler families.

## Open issues
- All framework counts are sample-limited lower bounds (coverage falls to 0.49 at n=12); Chao1 is itself a lower-bound
  estimator; the n=17 extrapolation (~1e3-1e4 realised frameworks) is VERMUTUNG.
- Candidate counts k=5,6 are exact but single-code (k<=4 independently re-checked); the unlabelled division by k!*8 is an
  estimate; the k=17 superset ignores conditions A-D (factor ~2 at k=6).
- The E4 populations come from one construction (deletions from catalogued basins); the true populations of k<=16
  frameworks in (4.640020, U) are larger and unknown.
- Degrees > 24 (L3, M2, S007) are undetermined; PSLQ evidence is FLOAT even with the corrected acceptance rule.
- Planarity of stressed frameworks with multiple-point (VV) contacts is not settled (not needed: Prop counts(c)).
- Hypothesis "s(11) = 3.877084" is the best known value only; the sampler did not reach it.

## Next steps (recommendations to the programme)
- Do not invest in a global KKT enumeration for n=17.
- Give Lemma descent (KKT exclusion of cells with a uniform descent direction) and the stress-LP infeasibility test to G6
  as an add-on for the fixed-angle cell tree; measure node savings far from the basins.
- Use Prop cut / local / flow / budget as consistency constraints in the word and pocket theorems (Burns open type, SEMI-E1):
  e.g. a stressed square with two contacts is a 2-force member (slider), squares attached through one neighbour are
  unstressed.
- Use Prop const (L constant on KKT components) to handle slider/rattler continua in local theorems.
- If a rattler-reduction argument is ever attempted, out/window_pop*.jsonl and out/inscribed_k1*.json are ready-made test
  cases (the 4.675236 frameworks, 2.9e-4 below U, sigma* up to 0.983, 14 stressed squares).
