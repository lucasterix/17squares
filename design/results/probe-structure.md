# Result: probe-structure

## label
probe-structure

## summary
I built a structural census of near-optimal 17-square packings and used it to test candidate structure lemmas. The data came from all 4 branches of lucasterix/17squares (main, team-a, team-b, team-b-wip), read-only via git cat-file, plus Bidwell/E1 (jlevy witness), Burns's 4.677648 coordinates, and my own search that was never seeded from E1 (E1-blind).

I re-polished everything with one SLSQP (sequential quadratic programming) model: exact unit squares with separating lines. I then certified first-order stationarity with a float LP over contact rows; vertex–vertex contacts are treated as disjunctions, and the LP returns the maximum-support stress. Squares carrying stress are 'stressed'. Squares not carrying stress are 'loose'.

Pipeline:
- 20,860 extracted configurations;
- 16,532 feasible with L ≤ 4.75;
- 1,657 stationary points (KKT, i.e. first-order optimality conditions hold), grouped into 194 basins;
- 96 basins below 4+1/√2, 40 ≤ 4.69, 6 ≤ 4.68.

**Headline pattern.** Every basin below 4+1/√2 = 4.70711 has 6–10 squares tilted ≥ 34° and 7–11 squares tilted ≤ 2°. At most 3 squares are in between (0 in 50 of 96). The tilted squares form one or two stress-carrying clusters. The largest cluster has ≥ 5 squares, arranged roughly as three rows of a common frame at 36–45°. The stressed core has ≥ 11 squares.

At exactly 4+1/√2 the 'cross' family appears. It contains packings with only 1–5 tilted squares and stressed cores of 7–16 squares.

**Class-constrained searches.** I forced ≥ 12 squares to tilt ≤ 0.9°, ≤ 20° or ≤ 30°, from 10 low seeds (59 jobs). None went below 4.707107. This agrees with Team B's cons-class, which found N(12..16,W) bottoming at 4.707107.

**Conjectures.**
- SIX-TILT: every packing with L < 4+1/√2 has ≥ 6 squares with tilt > 20°. The class minimum would be exactly 4+1/√2, a margin of 0.0316 over V.
- SEVEN-TILT: every packing with L < 4.677648 has ≥ 7 squares tilted > 30°. The class "≤ 6 big tilts" contains Burns, and a local search starting from E1 (forcing one of its tilts ≤ 35°) gives 4.68338.

**Not structure lemmas.** These fail in the data:
- "≥ 9 axis-parallel squares below 4.70": 8 at Burns (4.677648), 6 at 4.69983.
- "All 4 corners occupied": 2 corners in a Burns variant.
- b ≥ 10: fails.
- A closed wall ring: fails.
- Common-angle group ≥ 3: fails at 4.68724.
- ≤ 1 tilted square on a wall: fails at 4.678575.

**Robustness warning.** Local minima are not sublevel sets. In E1's basin, a load-bearing axis square can tilt about 80°·√(L−U) (2.6° at δ = 1e-3, 7.6° at δ = 1e-2). The rattler tilts up to 7–8° even at L ≈ U. The tilted squares stay ≥ 32° up to δ = 0.0245. So any "axis-count" lemma needs a tolerance that grows with L−U, or should use width or big-tilt counts instead.

**Chain identity.** E1 and Burns satisfy the same width chain, L(cos τ + sin τ) = 3 + 3cos τ + 2sin τ (τ = 39.805° and 39.632°).

**Caveats.** My E1-blind MBH (monotonic basin hopping, ~800 local optimizations) never beat 4.70711. The catalogue is therefore essentially Team B's, and it is biased: 46 of 96 low basins were first found by cons-sym and 14 by E1-local runs.

## what_was_done
All work is in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/probe-structure/. It runs in a venv there (numpy, scipy, numba). The machine was shared, with load 40–75.

(1) Extraction: extract.py walks every .json/.jsonl blob on main, origin/codex/team-a, team-b and team-b-wip via git cat-file (read-only) and parses any 17-square object. Output is raw.jsonl: 20,860 configurations in 9 s. screen.py applies an SAT (separating-axis) overlap check; dedupe.py yields uniq_repo.jsonl with 3,238 distinct configurations at L ≤ 4.75. External inputs are in ext/: the jlevy n-017 witness and frontier .md, and Burns's rounded coordinates (burns.json).

(2) Polish: polish.py is SLSQP minimizing L over poses plus a separating line (phi, c) per near pair, with analytic Jacobian and optional wall cut and theta bounds. run_polish_repo.py polished all 3,238 (~53 min wall, 8 procs) into polished_repo.jsonl. predup.py leaves 1,685 distinct configurations (pd_repo_all.jsonl).

(3) Stress/KKT: stress.py builds contact rows (vertex-on-edge with a touching separating axis; vertex–vertex contacts skipped as disjunctive unless needed). It solves an LP for a KKT stress (A^T lam = e_L, lam ≥ 0) and a maximum-support stress (HiGHS). This gives the stressed and loose squares. Checks: E1 has 58 rows and 52 with positive multipliers; the only unstressed square is rattler 9, which also has clearance 0.00999 in the rattle test (rattle.py). Burns has 6 loose squares.

(4) Invariants: invariants2.py computes tilt profile, n_axis, k, corner occupancy, per-wall counts (all squares and stressed), convex-hull boundary count b, tilted contact components, common-angle groups, sorted widths, and corner arms. Output is inv2_repo_all.jsonl and inv2_mbh.jsonl, ~1 min. basins2.py builds basins keyed on (L within 3e-7, stressed tilt multiset); outputs are basins_all.json, basins_all_table.txt and thresholds_all.txt (lowest violating basin for each of ~150 properties). stats.py → stats_out.txt has invariant ranges per threshold and tilt histograms. lowtable.py → lowtable_out.txt covers the lowest 30 basins. chains.py and chains2.py test integer width-chain identities; frame.py computes wall coverage.

(5) E1-blind generator: mbh.py / mbh2.py do random starts in 4 modes, a quick numba-penalty descent, then monotonic basin hopping with SLSQP. Four processes ran 45 min: 31 chains × 25 hops (mbh_run*.jsonl).

(6) Sublevel sensitivity: sens.py maximizes each square's tilt (both signs) subject to L ≤ U+δ for δ in {1e-3, 2.5e-3, 5e-3, 1e-2, 0.0245}, starting from E1. That is 204 SLSQP runs (sens_E1.jsonl); the δ = 0.0445 level is missing and δ = 0.0245 is partial.

(7) Class-constrained minima: class_mbh.py forces a chosen set of squares to tau ≤ alpha with theta bounds, polishes, and runs 4–5 MBH hops inside the class. Classes covered: k ≤ 5; ≤ 5 squares > 20°; ≤ 5 squares > 30°; ≤ 4 squares > 30°; ≤ 6 squares > 35°. Seeds are the 10–12 lowest basins; 59 jobs in total (class_runs_batch1.jsonl, class_runs2.jsonl). I also read Team B's cons-class REPORT via git show for comparison.

## findings
- COMPUTED(float): dataset funnel. 20,860 configurations extracted from 4 repo branches. 18,316 are feasible (max SAT overlap ≤ 1e-6). 16,532 have L ≤ 4.75. These dedupe to 3,238, polish to 1,685 distinct results, and 1,657 of those pass the KKT stress LP. The result is 190 basins (≤ 4.75), plus 19 from my E1-blind MBH that merge into 194 overall. Counts by threshold: 6 basins ≤ 4.68, 40 ≤ 4.69, 85 ≤ 4.70, 96 < 4+1/√2, 132 ≤ 4.72, 191 ≤ 4.75. The 28 LP failures were non-converged points. One at 4.681135 was Burns plus 7.9e-4 slack; it re-polishes to 4.677648.
- COMPUTED(float): lowest distinct KKT values: U = 4.6755301, then 4.6776483 (Burns family, several stressed-core variants), 4.6785748, 4.6789264, 4.6801253 (Cantrell), 4.6816895, 4.6819799, 4.6819902, 4.6827164, 4.6829751, 4.683014, 4.683018, 4.683028, 4.683484, 4.683508, 4.683831, 4.685293, 4.685860, 4.686381, … Then a large cluster at 4.68810 and a family at 4+1/√2 = 4.7071068 with dozens of variants.
- COMPUTED(float): tilt profile of all 96 basins with L < 4+1/√2.
- #(tilt ≥ 34°) ∈ [6, 10]; #(tilt > 30°) ≥ 6 and #(tilt > 20°) ≥ 6 in every basin.
- #(tilt ≤ 2°) ∈ [7, 11]; n_axis (tilt < 1°) ∈ [6, 11].
- k = #(tilt > 1/64 rad) ∈ [6, 11].
- #(2° < tilt < 34°) ∈ {0: 50 basins, 1: 40, 2: 5, 3: 1}.
- Max tilt ≥ 39.47°; the j-th largest tilt is ≥ (39.5, 38.0, 36.8, 36.8, 36.4, 34.0) for j = 1..6.
- w6 ≥ 1.388 and Σ(w_i − 1) ≥ 2.45; FC1-RANK value 4.12–4.13 (useless).
- Below 4.69: #(≥ 34°) ∈ [6, 10], #(≤ 2°) ∈ [7, 11], stressed mid-range tilts ≤ 1.
- COMPUTED(float): first violation of each property, as the lowest basin L where it fails.
- Big-tilt counts: #(tau>30)≥6, #(tau>20)≥6, #(tau>25)≥6 and k≥6 all first fail at 4.7071068. #(tau>35)≥6 fails at 4.6913365. #(tau>X)≥7 fails at Burns 4.6776483. Max tilt > 39° holds up to 4.7086725; > 35° holds up to 4.7285.
- Axis counts: n_axis ≥ 9 fails at 4.6776483 (Burns variant with 8); ≥ 8 fails at 4.6881034; ≥ 7 fails at 4.6998334.
- Corners: axis squares in ≥ 3 corners fails at 4.6776483; ≥ 2 corners fails at 4.6881034.
- b ≥ 10 fails at U itself (E1 variant with the rattler off the wall); b ≥ 9 fails at 4.6776483.
- Clusters: largest stressed tilted cluster ≥ 5 holds up to 4.7071; ≥ 6 fails at Burns. Stressed tilted squares form a single connected cluster until 4.6838313.
- Angle groups: largest common-angle group ≥ 4 fails at 4.6801253 (Cantrell: 3@45°, 2@−37°, 2@37°); a basin at 4.6872360 has max group 2.
- Stressed tilted squares touching a wall: ≤ 1 fails at 4.6785748.
- Stressed core ≥ 11 squares holds up to 4.7071; cores of 7 appear at 4.7071.
- COMPUTED(float): E1 stress. With disjunctive vertex–vertex contacts removed, E1 has 58 contact rows (62 when they are included, matching the repo's 62). 52 rows can carry positive stress, and all squares except rattler 9 are stressed (16-square core). The rattle test gives square 9 a clearance of 0.00999, and it can be made axis-parallel. In repo exports at L = U the rattler appears with tilts up to 7.41°, so at L = U itself n_axis ∈ {9, 10} and k ∈ {7, 8}.
- COMPUTED(float): Burns 4.677648294965133. The width W satisfies the quintic W^5 − 11W^4 + 41W^3 − 37W^2 − 81W + 19 = 0 (from Burns's file). Only 11 squares carry stress: 5 tilted at 39.632° and 6 axis squares. The other 6 are loose, one of them a tilted square at 39.6° that cannot be rotated to axis-parallel in place. Forcing it axis-parallel and re-optimizing jumps to 4.7071. Its variants at the same L have 6–9 tilted squares and 2–4 axis corners.
- COMPUTED(float, residual < 2e-6): E1 (τ = 39.805°) and Burns (τ = 39.632°) satisfy the same diagonal width chain, L(cos τ + sin τ) = 3 + 3cos τ + 2sin τ. Three basins near 4.6978–4.6986 (τ ≈ 38°) satisfy it too. No integer chain with coefficients ≤ 6 fits the other 85 basins below 4.7071.
- COMPUTED(float): shape of the tilted cluster. In its own frame, the tilted squares of every low basin occupy about 3 rows spaced ≈ 1 apart. E1's rows hold 2-3-2 squares (7), Burns's 2-3-1 (6); 3-3-2 and 3-3-3 are common. The frame angle is 36–45°.
- COMPUTED(float): wall frame. Across the 96 basins below 4.7071, flush axis squares cover 6–15 units of the ≈ 18.7 perimeter. The largest single wall gap ranges 0.84–4.70 and there are 4–9 gaps in total. E1 covers 12 units (3 per wall). There is no consistent closed ring.
- COMPUTED(float): E1 sublevel sensitivity. I maximized each square's tilt individually subject to L ≤ U+δ (SLSQP from E1; these are lower bounds on the true maxima).
- Load-bearing square 1 reaches 2.6°, 4.1°, 5.4°, 7.6° and 12.9° at δ = 1e-3, 2.5e-3, 5e-3, 1e-2, 0.0245 (≈ 80°·√δ).
- The rattler reaches 8.0° at δ = 1e-3 and 13.7° at δ = 1e-2.
- The minimum number of squares with tau < 1° across solutions falls to 7 at δ = 5e-3.
- The smallest tilt of an E1-tilted square is 35.3°, 34.9°, 34.0°, 32.4° and 32.0° at δ = 1e-3 … 0.0245; #(tau > 25°) stays ≥ 7 throughout.
- COMPUTED(float, heuristic upper bounds on class minima; 59 constrained MBH jobs from 10 seeds): the best found in each class was:
- k ≤ 5 (≥ 12 squares at tilt ≤ 0.895°): 4.707107;
- ≤ 5 squares > 30°: 4.707107;
- ≤ 5 squares > 20°: 4.707107;
- ≤ 4 squares > 30°: 4.707107;
- ≤ 6 squares > 35°: 4.677648 (Burns is already in this class).
From E1 the costs were: forcing 2 tilts ≤ 30°, 4.7188; forcing 3 tilts ≤ 30°, 4.7133; forcing 12 squares axis-parallel, 4.7213; forcing one tilt ≤ 35°, 4.6834. This agrees with Team B's cons-class (git show of its REPORT): N(11,W) bottomed at 4.677648 and N(12..16,W) at 4.707107.
- COMPUTED(float): my E1-blind MBH (31 chains × 25 hops, SLSQP, 4 procs × 45 min) found nothing below 4.70711. 19 of 31 chains ended exactly at 4+1/√2, a very strong attractor. There were only 6 distinct values ≤ 4.76 (4.707107, 4.719274, 4.728581, 4.731035, 4.742342, 4.755342). In those minima the stressed core is 7–16 squares and there are 1–5 loose squares.
- VERIFIED (by reading the code path, not independent): the source mix of the 96 low basins, by the first variant found, is cons-sym 46, cons-e1local 14, cons-obst 8, cons-infl 8, cons-frame 6, cons-lpx 5, cons-free 4, cons-pt 3, other 2. The catalogue is therefore biased toward symmetric-release and E1-seeded searches.
- CONJECTURE: the class 'at most 5 squares tilted > ~9–30°' has minimum side exactly 4+1/√2. It is attained by the cross family, which exists with 1–5 tilted squares and cores of 7–16 squares. The class 'exactly 6 big tilts' has minimum 4.677648 (Burns). E1 is the unique known packing below 4.677648, and it has 7 big tilts.

## implications_for_proof
- A clean three-way profile split by the number m of big tilts (tilt ≥ 20–30°; the W = 9.03° width threshold of CM9/cons-class behaves the same):
- m ≤ 5: conjectured minimum 4+1/√2, margin 0.0316 over V.
- m = 6: contains Burns at 4.677648, margin 0.0021 over V.
- m ≥ 7: contains E1; its Burns variants with tilted loose squares are also at 4.677648.
The m ≤ 5 exclusion at L ≤ V is the natural next global target after the repo's k ≤ 2 result, and its margin is ~15× larger than the Burns gap.
- Do not build lemmas on raw counts of axis-parallel squares, corner occupancy, a closed wall ring, the boundary count b, or common-angle-group sizes. All vary across near-U basins (Burns variants: 2–4 axis corners, 8–11 axis squares, b = 7–8). In sublevel sets, axis squares tilt like 80°·√(L−U). Use big-tilt counts or width thresholds with a tolerance that grows with L−U.
- Orientation space is effectively bimodal near optimality: 7–11 squares within 2° of axis, 6–10 above 34°, ≤ 3 in between. In E1's basin up to δ = 0.0245, per-square extremes stay ≤ ~14° or ≥ 32°. In an angle branch-and-bound, boxes with more than ~3 squares at mid-range tilt should be cheap to kill, so certificate effort should go to the two modes.
- Near-U packings have 0–6 loose (unstressed) squares: E1 has 1 (the rattler), Burns has 6. A local E1 theorem must quantify over rattler 9's pose (tilt up to ~7.4° at L = U). Global exclusion arguments should be stated for the load-bearing core (≥ 11 squares below 4+1/√2), not for all 17 squares.
- E1 and Burns share the width chain L(c + s) = 3 + 3c + 2s. The two best basins differ in how the pocket pins τ (39.805° vs 39.632°), not in the chain. A directional width/strip inequality along the tilted frame, coupled with the pocket, is the natural sharp mechanism covering both, and it separates them by only 0.0021.

## proposed_lemmas
- {"name": "SIX-TILT", "statement": "Every packing of 17 unit squares in [0,L]^2 with L < 4+1/√2 has at least 6 squares with tilt > 20°. The stronger form needs tilt > 30°; the data even supports ≥ 34°. Equivalent class form: the minimum side over packings with at most 5 squares of width > 2289/2000 (tilt 9.03°) is exactly 4+1/√2.", "evidence": "All 96 KKT basins below 4.70711 have ≥ 6 tilts ≥ 34°. The minimum j-th largest tilt for j = 1..6 is (39.5, 38.0, 36.8, 36.8, 36.4, 34.0). The first violating basins are cross-family packings at exactly 4.7071068, with k = 1..5. 59 class-constrained MBH jobs from 10 low seeds bottomed at 4.707107 for the classes k ≤ 5, ≤ 5 squares > 20°, ≤ 5 squares > 30° and ≤ 4 squares > 30°; from E1 the cost is ≥ 4.7133. Team B's cons-class (about 600 random or class starts plus cap homotopies) found N(12..16,W) minimum 4.707107. All evidence is numerical and search-based, and the catalogue is biased toward cons-sym and E1-local runs.", "proof_idea": "Class-conditioned certificate at L = V restricted to profiles with ≤ 5 wide squares. Twelve or more squares are then near-axis (≤ 9°), so the H16/C13 near-grid machinery (valid up to 5.8°–17°) plus translate/grid stabbing applies to them. The ≤ 5 wide squares need a parent-angle catalogue. The target margin is 4.7071 − 4.6756 = 0.0316, versus the brittleness margin of ~1e-4 in current certificates. A first step: prove the 12 near-axis squares cannot sit on a 4×4-type grid in side < 4+1/√2 unless ≥ 6 cells are displaced.", "difficulty": "hard, but much easier than OPT; probably months of certified computation extending the k ≤ 4 exclusions"}
- {"name": "SEVEN-TILT (Burns gap)", "statement": "Every packing with L < 4.677648294965… (the root of W^5 − 11W^4 + 41W^3 − 37W^2 − 81W + 19) has at least 7 squares with tilt > 30°. Consequently, at L ≤ V only the m ≥ 7 profile class survives.", "evidence": "E1 is the only known KKT basin below 4.677648 (7 squares at ≥ 36.6°). Class run '≤ 6 squares > 35°': seeding from Burns is already in the class at 4.677648, and forcing one E1 tilt ≤ 35° gives 4.68338. Team B's cons-class N(11,W) minimum is 4.677648. Burns's L-determining core has only 5 tilted squares, and its 6th tilted square is loose but cannot be made axis-parallel in place.", "proof_idea": "This needs a sharp local analysis of the Burns family: an 11-square stressed core plus 6 loose squares, degree-5 algebraic W. Combine it with a class-conditioned global exclusion of m = 6 away from Burns. The margin to V is only 0.0021, so this is essentially a second local-optimality theorem (Burns-local), analogous to the E1-local one.", "difficulty": "very hard (0.002 margin; requires exact local certificates around Burns and its loose-square variants)"}
- {"name": "BIMODAL-ORIENTATION (local-min form)", "statement": "At every local minimum of the side with L < 4+1/√2: at least 7 squares have tilt ≤ 2°, 6–10 have tilt ≥ 34°, and at most 3 have tilt in (2°, 34°). Sublevel form, E1 basin only: in the connected component of {L ≤ U+δ} containing E1, with δ ≤ 0.0245, each square stays ≤ ~14° or ≥ 32°.", "evidence": "The mid-range count over 96 basins is {0: 50, 1: 40, 2: 5, 3: 1}. Stressed mid-range squares are ≤ 1 for L < 4.69. The E1 sublevel data comes from 204 single-square extremizations (a lower bound on the true extremes, not joint).", "proof_idea": "Not a proof target on its own. Use it as a branch-and-bound pruning heuristic and to choose angle-box refinements. A rigorous version would say that any square with tilt in (15°, 30°) costs a linear amount of side, via a width-chain or strip argument along its own frame.", "difficulty": "medium as a heuristic; hard as a theorem"}
- {"name": "TILTED-CLUSTER", "statement": "For L < 4+1/√2, the stress-carrying tilted squares form at most 2 contact-connected clusters, and the largest has ≥ 5 squares. It lies in about three rows of a common frame at angle 36–45°, and the largest common-angle group within it has ≥ 3 squares below 4.68 (only ≥ 2 up to 4.7071).", "evidence": "The largest stressed tilted cluster has 5–10 squares over all 96 basins, with 1–2 components; the single-cluster property first fails at 4.6838313. The frame-coordinate plots show a 3-row brick pattern in all 40 basins below 4.69. The largest angle group falls to 2 at 4.6872360, so the common-angle part is weak.", "proof_idea": "A combinatorial consequence of SIX-TILT plus a 'no isolated tilted square' lemma: an isolated tilted square between axis squares wastes ≥ c area per unit tilt (the repo's CAP-LINEAR constant 1/32 is too weak; needs about 0.1). Mostly a guide for enumerating contact graphs in a computer-assisted proof.", "difficulty": "hard"}
- {"name": "LOAD-BEARING-CORE", "statement": "Every KKT packing with L < 4+1/√2 has a stressed core of ≥ 11 squares, so at most 6 loose squares. In the cross family at 4+1/√2 the core can shrink to 7.", "evidence": "Maximum-support stress LP over all 96 basins: n_stressed ∈ [11, 17], with 11 attained by the Burns core. At 4.7071 cores of 7–16 squares occur.", "proof_idea": "Descriptive. Use it to restrict local-optimality certificates to the core and to quantify over loose-square poses separately (E1 rattler; Burns's 6 loose squares).", "difficulty": "n/a (structural bookkeeping)"}

## open_issues
- The catalogue is not complete. The low basins come almost entirely from Team B's searches: 46 of 96 first found by cons-sym and 14 by E1-local. My E1-blind MBH (~800 local optimizations) never got below 4.7071. An independent large E1-blind campaign (hundreds of CPU-hours) is needed before SIX-TILT or SEVEN-TILT can be trusted.
- Class-constrained minima are heuristic upper bounds: few trials (2 per seed and class), 4–5 hops, and 10 seeds. The encoding also fixes in advance which squares may stay tilted. 'Class minimum = 4+1/√2' is plausible but only weakly tested for k ≤ 5 (best found from these seeds 4.7213 vs 4.7071 for the known cross family).
- Sublevel sensitivity covers E1 only, and extremizes one square at a time (local SLSQP). Joint statements, such as the minimum number of squares with tilt ≥ 30° over the whole sublevel set, were not computed; the δ = 0.0445 level did not finish.
- KKT verification is a float LP with contact tolerance 1e-7, not exact. Stationary points may be saddles rather than minima. The stressed and loose split depends on how vertex–vertex (disjunctive) contacts are treated.
- Basin identity is keyed on (L, stressed tilt multiset). Distinct contact graphs with equal L and tilts would be merged, and loose-square variants of one basin (e.g. Burns: stressed cores of 11, 15 and 16) are listed separately.
- Corner, wall, b and frame invariants depend on where loose squares sit. I report them for the representative variant only.
