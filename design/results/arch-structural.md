# Result: arch-structural

## name
Frame-Chain-Pocket (FCP) structural reduction, lens arch-structural

## one_paragraph_pitch
Push every packing with L <= U into a frame-core normal form: four axis corner squares, a wall frame of 12-h axis squares with h in {1,2,3} holes, and a core of 5+h squares tilted 34-45 degrees. Then solve each of about 14 ring words separately. The endgame has a clean human-readable shape. I verified two things. First, E1 (U) and the runner-up, Burns (4.6776483), both saturate the same diagonal width-chain identity L(cos t + sin t) = 3 + 2cos t + 3sin t: exactly at t = 50.1950 deg for E1, and to 3e-15 at t = 50.3681 deg for Burns. Second, that function is strictly increasing in t there (0.70 per rad). So among chain-tight packings, minimising L is the same as maximising the block tilt that the rest of the packing (the 'pocket') allows. E1's pocket allows 39.805 deg and Burns's allows 39.632 deg. The same identity with 45-degree blocks gives s(5) = 2+1/sqrt2 and matches s(10) = 3+1/sqrt2, which is why this looks like the right human-style skeleton. Near E1 the landscape is a sharp first-order V: chain side 0.70 per rad, pocket side 0.10 per rad, and square 7's rotation +0.016/-0.30 per rad. The certificate at U is therefore a piecewise-linear 'two-wall' argument, not a Newton ball. The honest verdict: the chain breaks at the forcing step. Proving that every packing below U is in frame-core form needs margins of only 0.002 to 0.03, and the core (tilts near 40 deg) is invisible to every lattice/token tool. Those steps need heavy class-conditioned computation, and the ring words with margins of about 0.002 (Burns word h=1, E1 word h=2) need computer-assisted branch-and-bound.

## architecture
EMPIRICAL BASELINE (computed; scripts in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-structural/: pk.py, levels.py, census*.py, batch.py, tokens*.py, corners.py, anglelp.py, e1lp.py, burnslp.py; data census.json, batch.json, levels.json).
- I re-analysed 1,685 exact or rational packings from Team B's construction runs (git archive of origin/codex/team-b, read-only): 608 distinct feasible, 143 distinct levels below 4.692, with rattler detection by maximising clearance.
- Every margin below is a catalogue upper bound on a class minimum. It is evidence, not proof, and the true class minimum may be lower.

LEVEL 0: NORMAL FORM (human, standard).
- N1: by compactness an optimal packing P* exists; assume s17 = L* < U.
- N2: on an active separating-axis branch, Fritz-John gives a nonnegative contact stress. Unstressed squares are rattlers and are quotiented out; each keeps only a cavity certificate.
- N3: two-contact sliders become struts. E1's squares 4 and 13 are replaced by point-to-face-segment distance >= 1 (feet interior at +0.213 and -0.196).
- N4: the D4 action is used up later by the chain normal form. Choosing the diagonal, the end that carries the 2-stack, and the wall of the stack gives exactly 8 choices.

LEVEL 1: FAR-FIELD FORCING (margins 0.006 to 0.03; this is the bottleneck).
- CORNER-AXIS: each corner disc of radius rho2 = 0.87292 meets exactly one square, and it has tilt < 9 deg. No catalogued packing below 4.72 has an empty corner disc. The first tilted corner square appears at 4.68844 (margin 0.0129).
- TOKEN-RING: in the C13 lattice (s = 3937/4000, phases in D), no near-axis square owns one of the 4 interior tokens. It holds in every catalogued packing below 4.7071; the first violation is the cross 4+1/sqrt2 (margin 0.0316). Typical patterns (rows top to bottom):
  - E1: AA.A/Attt/AttA/AAAA (h = 2 holes, both next to one corner);
  - Burns: AAAA/AttA/.ttA/AAAA (h = 1);
  - L4 (4.67893): h = 2 at one corner;
  - L3, L5, L6 (4.67857, 4.68013, 4.68169): h = 3;
  - 4.68198: h = 4.
- HOLE-COUNT, 1 <= h <= 3: h = 0 (full ring) costs 4.7071, margin 0.0316; h >= 4 costs >= 4.68198, margin 0.0064. Team B's cons-frame census agrees: its loose-aware minimum hitting vector is 9:B4R3T3L3/c1111, and it gives these frame optima:
  | Frame size | Best L |
  |---|---|
  | 8 | 4.68198 |
  | 9 | 4.67857 |
  | 10 | U |
  | 11 | 4.67765 |
  | 12 | 4.7071 |
- TILT-DICHOTOMY: every stressed square has tilt < 1 deg or >= 34 deg. The first stressed mid-tilt square is 21.6 deg at 4.68169 (margin 0.0062). Forcing the whole core into [10, 34] deg costs >= 4.7203.
- FULL-RING (h = 0): with 12 flush axis squares, the 5 core squares live in an (L-2)-box with slots of total width 4(L-4), and s(5) gives L >= 4+1/sqrt2. This is the one far-field lemma I consider human-provable: Goebel's argument plus a slot-intrusion depth <= g/2.
- Tools: TOKEN-RING and k >= 6 extend the repo's own k-program (ATC cores, C13/TKPG monotone indices, H16W105, CM9). The other lemmas need class-conditioned charging or branch-and-bound. Counting alone is 0.055 below U, 10x the margins needed here.

LEVEL 2: RING WORDS.
- Holes lie among the 8 non-corner perimeter slots. Modulo D4 there are 1 word with h = 1, 6 with h = 2 and 7 with h = 3: 14 words.
- Frame squares are one-dimensional sliders. Team B's Lemma FE says the frame exists iff a leftmost greedy on each wall avoids the core intrusion intervals, so the frame is eliminated given the core.
- Each word leaves a core problem CP(w): pack 5+h squares, tilts in [34, 45] deg, in the notched region, in dimension 18 to 24 instead of 51.
- Best known values per word:
  | Word | Best L |
  |---|---|
  | h = 1 | Burns 4.67765 |
  | h = 2, same corner | U (E1) and L4 4.67893 |
  | h = 2, split | >= 4.69656 |
  | h = 3 | 4.67857 (L3), 4.68013, 4.68169 |

LEVEL 3: CORE CLASSIFICATION (computer-assisted).
- For each word, branch over core angle boxes; with angles fixed and separating axes chosen, positions and L enter linearly.
- Solve fixed-angle branch LPs with robust dual certificates lifted to angle boxes, and enumerate core contact graphs.
- Prune with NOTCH, MULTI-NOTCH, SHORT-NEIGHBOUR (ports), TRIANGLE-AREA and FC1-RANK. WALL-ADAPTIVE-CORE is mandatory: 9 of E1's 10 axis-tilted contacts are corner contacts.
- Output: every word except E1's has min CP >= U + margin. Only interval lower bounds are needed there, because the margins are >= 0.002.
- In E1's word, the only configurations within 0.002 of U lie in the LOCAL-E1-V box.

LEVEL 4: CHAIN AND POCKET ENDGAME (sharp).
- The chain: corner square, the 3-row of the tilted block (face-to-face in direction u = (cos t, sin t)), then an axis 2-stack at the opposite corner. It gives L(c+s) >= 3 + 2c + 3s, with equality iff the chain is tight.
- E1: exact in K. Burns: residual 3e-15 with the same integers. None of L3, L4, L5, L6, 4.68198 or N satisfies any single-angle identity with coefficients <= 6.
- f(t) = (3+2c+3s)/(c+s) has its minimum at 31.37 deg (4.5616) and increases with slope 0.70 per rad. Values: f(45) = 4.62132, f(50.195) = U, f(50.368) = Burns.
- So for chain-tight types the problem becomes MAX-TILT: maximise the block tilt 90-t subject to the pocket fitting.
  - E1's pocket: square 7 at 36.62 deg, wedged against 1, 15, 10 and 8; allows 39.805 deg.
  - Burns's pocket: the 5-block wedged by frame squares on all sides; allows 39.632 deg.
- Fixed-angle landscapes confirm this V picture. Team B's E1S/FAM/SA/S2 maps plus my branch-LP maps show L* = f on the steep side and a shallow pocket curve beyond the kink:
  | Pocket | Slope beyond the kink |
  |---|---|
  | E1 | +0.0018 per deg |
  | Burns | +0.0013 per deg |
  | E1 stratum, coarse | 4.6774, 4.6795, 4.6818, 4.6843, 4.6870 at block tilts 40.8 to 44.8 deg |
- The same identity family gives the proved small cases:
  - s(5): single corner + one 45 deg square + single corner, L sqrt2 = 1 + 2 sqrt2.
  - s(10) = 3+1/sqrt2 matches 2-stack + 45 deg square + 2-stack, L sqrt2 = 1 + 3 sqrt2 (to verify against Stromquist).
- Only E1 needs exact algebra (the degree-18 field); every competitor needs only intervals.

WHERE THE HUMAN CHAIN BREAKS.
- Human-provable, in my judgement: Level 0, FULL-RING, the chain identity and its monotonicity, the word enumeration, and Lemma FE (Team B's statement, still to be audited).
- Probably not human-provable: the V-diagram interpretation is human, but its certification is computational. TILT-DICHOTOMY, HOLE-COUNT h <= 3, CORNER-AXIS and TOKEN-RING beyond tilt 1/64 all need class-conditioned computation.
- The core is lattice-blind. At about 40 deg its width exceeds 1/d = 1.354, so tokens, grids and chords see only the frame.
- Level 3 needs large certified branch-and-bound.
- The structural lens therefore contributes the normal form, the word list, the sharp endgame and the calibration, not a proof.

## key_lemmas
- {"name": "N-STRESS (normal form)", "statement": "If s17 < U, some optimal packing P* has an active separating-axis branch that carries a nonnegative Fritz-John stress. Unstressed squares (rattlers) can be deleted, keeping only a cavity condition. Two-contact sliders are equivalent, locally, to strut constraints dist(corner, face segment) >= 1.", "status": "known technique (rigidity and KKT); new for this setting", "proof_strategy": "Compactness; Fritz-John on each smooth branch of the finite union of branch sets; strut reduction as in the probe on E1 (feet at interior offsets 0.213 and -0.196).", "risk": "Degenerate Fritz-John (objective multiplier 0) on some branches, and rattler non-uniqueness. Burns's loose square spans tilts of about 39.6 to 45 deg, and in the float data E1's rattler 9 tilts up to about 4 deg. Every class statement must hold modulo rattlers."}
- {"name": "CORNER-CAPACITY (repo, accepted)", "statement": "At most one square meets D(corner, rho2), with rho2 = 0.8729246069... (degree 12).", "status": "accepted in repo", "proof_strategy": "Existing proof.", "risk": "Low. It is only the base for CORNER-AXIS."}
- {"name": "CORNER-AXIS", "statement": "At L <= U, each corner disc D(c, rho2) meets exactly one square, and that square has tilt < 9 deg (WLOG flush in the corner after the one-sided slide seen at E1's square 2).", "status": "new-plausible. Catalogue margin 0.0129: the first tilted corner square is at 4.68844. No packing below 4.72 has an empty corner disc.", "proof_strategy": "Condition on the corner square's pose. Use the corner stand-off dist(c, Q) >= sin(2 tau)/2 and wall-shadow quadratic loss, then run a corner-conditioned charging certificate or a pose-box branch-and-bound over the remaining 16 squares.", "risk": "The margin (0.013) is far below the counting gap (0.055), so conditioning may not gain enough. It may need geometric branch-and-bound in the conditioned class."}
- {"name": "TOKEN-RING", "statement": "For the C13 lattice (s = 3937/4000, phases (a, b) in D = [d, s]^2), no square of tilt <= tau0 owns one of the 4 interior tokens. So near-axis squares are frame squares.", "status": "new-plausible. It holds in every catalogued packing below 4.7071; the first violation is the cross 4+1/sqrt2 (margin 0.0316).", "proof_strategy": "Extend C13/TKPG. Near-axis cores own exactly one token and indices are monotone. If an interior token is owned, the perimeter ring has more than 1 hole on some wall, which forces tilted squares against walls. Combine with the H16W105-style free-disc argument and ATC cores. Start with tau0 = 1/64 rad, where token ownership is exact.", "risk": "Tokens are exact only up to about 0.9 deg and H16 grids up to 5.8 deg. Near-axis squares between 1 and 9 deg must be handled by TILT-DICHOTOMY, which is much harder."}
- {"name": "FULL-RING (h = 0 exclusion; k <= 5 closure)", "statement": "If 12 exactly axis-parallel, wall-flush squares occupy all 12 perimeter slots, then L >= 4 + 1/sqrt2. The consequence at L <= U: at most 11 near-axis squares, i.e. at least 6 wide squares.", "status": "new-plausible, human-provable. Catalogue: 12 or more near-axis squares give >= 4.7071067812 (margin 0.0316), Team B's N(12..16) result.", "proof_strategy": "Each wall row leaves slots of total width L-4 < 0.7071. A unit square entering a slot of width g reaches depth <= g/2 (a right-angle wedge). Reduce to Goebel's s(5) argument for 5 squares in an (L-2)-box with shallow notches. Cross-check by a small branch-and-bound over 15 dimensions.", "risk": "Moderate. Slot intrusions complicate Goebel's argument. The unconditional k <= 5 statement also needs TOKEN-RING to put the 12 squares into the frame."}
- {"name": "TILT-DICHOTOMY", "statement": "At L <= U every stressed (non-rattler) square has tilt < 1 deg or >= 34 deg.", "status": "new-speculative. Catalogue margin 0.0062: S007 at 4.68169 has a stressed 21.6 deg square. With the core confined to [10, 34] deg, Team B's K6/K7 strata give >= 4.7203 / 4.7366.", "proof_strategy": "Class-conditioned branch-and-bound: one square in the mid-tilt band, the rest free. Local angle-cost (linear, about 0.13 eps per Delaunay face) is far too weak on its own (budget about 2.5).", "risk": "High. This is the hardest far-field lemma and is essentially as hard as the original problem minus a 0.006 margin."}
- {"name": "HOLE-COUNT", "statement": "The number h of perimeter token slots not owned by frame squares satisfies 1 <= h <= 3 (frame of 9 to 11 squares).", "status": "new-speculative. Margins: h = 0 at 0.0316, h >= 4 at 0.0064 (4.68198). Consistent with the cons-frame census.", "proof_strategy": "h = 0 by FULL-RING. For h >= 4, a core of >= 9 wide squares must use more than 4 wall slots; use wall-shadow waste and corner-adjacency plus class-conditioned branch-and-bound.", "risk": "The margin of 0.006 is only reachable computationally."}
- {"name": "LEMMA-FE (Team B, frame elimination)", "statement": "Given the core, a flush axis frame with count vector (Gamma, m) exists iff no core intrusion meets an occupied corner cell and the leftmost greedy on each wall places m_w unit intervals that avoid the open intrusion intervals.", "status": "author-proved in teams/team-b/runs/20260924-05/cons-frame/LEMMA_FE.tex; not audited", "proof_strategy": "Audit the owner-map step. Use it to eliminate about 10 frame degrees of freedom in Level 3.", "risk": "Low to moderate: its bookkeeping at empty corners is an open audit item."}
- {"name": "DIAGONAL-CHAIN", "statement": "Suppose a packing has a corner square A at one corner, an axis 2-stack at the opposite corner, and 3 squares at common tilt with pairwise separating lines perpendicular to u = (cos t, sin t) between A's inner corner and the stack's inner corner. Then L(cos t + sin t) >= 3 + 2cos t + 3sin t, with equality iff the chain is tight.", "status": "Exact at E1 (known). New observation: Burns satisfies the same identity (residual 3e-15 at t = 50.36812 deg). No other catalogued level satisfies any small-integer single-angle identity.", "proof_strategy": "Project onto u once the combinatorial type is fixed; this part is trivial. The content lies in forcing the type, which is Level 3.", "risk": "Low as a lemma. The chain is a conclusion of the classification, not a forcing tool: it fails for L3, L4, L5, which are 0.003 to 0.005 above U."}
- {"name": "MAX-TILT (pocket theorem)", "statement": "Among chain-tight configurations in the E1 and Burns words, the block tilt satisfies 90-t <= 39.8049589798 deg (E1's value). Equality holds only for E1, its slider/rattler family and D4 images. Burns's pocket gives at most 39.632 deg.", "status": "new-speculative (this is the endgame)", "proof_strategy": "f(t) is increasing on t > 31.37 deg, so L < U with a tight chain requires block tilt > 39.805 deg. Show that each pocket type in the enumerated words is infeasible there, using fixed-angle branch LPs on tilt boxes. The measured pocket side rises about 0.0018 per deg (E1) and 0.0013 per deg (Burns).", "risk": "Enumerating pocket types is combinatorial. The difference between Burns and E1 is only 0.173 deg of tilt."}
- {"name": "LOCAL-E1-V", "statement": "On an explicit box around E1 (block tilt in [39.5, 41.2] deg, theta7 in [36.0, 41.5] deg, other angles within +-0.5 deg, centres within about 0.06 modulo rattler 9 and struts 4 and 13), L >= U. Equality holds only on the E1 family.", "status": "new-plausible", "proof_strategy": "Piecewise-linear two-wall certificate: the chain inequality (0.70 per rad), the pocket inequality (+0.10 per rad) and theta7 (+0.016/-0.30 per rad) are all first-order. Use fixed-angle branch LPs with robust duals on angle sub-boxes, plus an exact K certificate (degree 18) at the vertex, with strut reduction. My branch-LP map reproduces U at E1's angles exactly and gives these slopes.", "risk": "Individual angles for all 17 squares (not shared block angles) enlarge the box dimension. Face-face cusps need all branches. The box must reach the Burns-level sublevel set, which I measured as block [39.63, 40.97] deg and theta7 [36.2, 40.9] deg."}
- {"name": "COMPETITOR-BASINS", "statement": "Each known near-U basin is bounded away from U inside its word: Burns 4.6776483 (h = 1), L4 4.678926 (E1's word), L3 4.678575, L5 4.680125, L6 4.681690, and 4.681980.", "status": "numerically known (Team B and my rescan); proofs not started", "proof_strategy": "Interval branch-and-bound only, no algebra needed, since margins are >= 0.0021. Most delicate: Burns's 6 loose squares and a loose square spanning 39.6 to 45 deg.", "risk": "Incompleteness of the catalogue: search coverage is about 35 CPU-h, and n = 11 class searches were weak."}

## sharpness_at_U
EXACT MECHANISM AT U.
- E1 is the unique crossing of two monotone constraints on the block angle t (the 6-block's direction u = (cos t, sin t), t = 50.195 deg, i.e. unsigned tilt 39.805 deg).
- Chain (steep): squares 2 and 6 stacked on the left wall, 3-8-0 face-to-face along u, and square 14's inner corner give L(c+s) = 3 + 2c + 3s. This is exact in K, and f'(t) = +0.70 per rad = 0.0122 per deg.
- Pocket (shallow): square 7 at 36.624 deg is wedged against 1 and 15 (left column), 10 (top row) and 8 (block). Rotating the block toward 45 deg shrinks the pocket.
- My fixed-angle branch LP from E1 (frame at 0 deg, block angle shared, script e1lp.py) gives these costs:
  | Move | Cost |
  |---|---|
  | block tilt -0.02 deg | +2.44e-4 (chain) |
  | block tilt +0.1 deg | +1.78e-4 (0.10 per rad) |
  | theta7 +0.2 deg | +0.56e-4 (0.016 per rad, the weakest mode, matching the earlier 0.0135-0.015 estimates) |
  | theta7 -0.2 deg | +10.5e-4 (0.30 per rad) |
- Every direction is first-order, so the certificate is a linear V (a stress, i.e. a Farkas combination) and needs no second-order or Newton-ball argument.
- The sublevel set at the Burns margin (U + 0.0021) is anisotropic and large: block tilt in [39.63, 40.97] deg and theta7 in [36.2, 40.9] deg. So a local theorem needs an angular reach of about 0.02 to 0.08 rad, compared with the archived LOC radius of 6e-6. This is why I propose a box-valid piecewise-linear certificate (LOCAL-E1-V) instead of Kantorovich.

SLIDERS, RATTLER, CORNER SLIDE.
- Squares 4 and 13 are struts: replace them by point-to-face-segment constraints. They carry load, so they stay in the certificate.
- Rattler 9 (clearance about 0.01 to 0.07) is deleted, keeping a cavity check along the box.
- Square 2 can slide one-sidedly in +x off the BL corner. This is why the corner condition is stated 'WLOG' (Team B's word 10:B4R3T3L3/c1011 also attains U).

D4 IMAGES.
- The chain normal form uses D4 completely: diagonal x end carrying the 2-stack x wall of the stack gives 8 choices, so after normalisation E1 is unique.
- In normal form Burns has the same chain, with the 2-stack on the right wall at TR in the file's orientation.

COMPETITORS.
- Burns (4.6776482950): same chain identity (to 3e-15) at t = 50.368 deg. Its pocket is the 5-block wedged by frame squares on all sides (contacts 1-12, 1-13, 2-14, 3-6, 4-11). It has 6 loose squares, one of them spanning tilts from about 39.6 to 45 deg.
  - Burns's V: chain side 0.0123 per deg; pocket side +0.0013 per deg (0.075 per rad), from my LP (burnslp.py).
  - E1 beats Burns purely because its pocket tolerates a 0.173 deg steeper block tilt: f(50.368) - f(50.195) = 0.00212.
- FAM 4.6776718 (10 axis + 7 at a common 39.65 deg) is not chain-tight (deficit 3.5e-4).
- L3 4.67857, L4 4.67893, Cantrell 4.68013, S007 4.68169 and 4.68198 are not chain-tight and have multi-angle structure. They sit in other ring words (h = 2 split, or h = 3), except L4, which shares E1's word.
- Only E1 needs exact arithmetic. Every competitor needs interval lower bounds with margin >= 0.0021.

A CAUTION I CANNOT RESOLVE. The best counting bounds (4.6198 to 4.6200) are suspiciously close to f(45 deg) = 4.62132, the chain value with the pocket removed. Counting may see the chain but not the pocket. This is a testable hypothesis about the counting ceiling, not a result.

## computational_requirements
DONE HERE (under 1.5 CPU-h total, on a machine at load 70-95).
- Census of 1,685 exact or rational packings (608 distinct; 143 levels below 4.692 with rattler detection).
- Token patterns over 625 phases for E1 and Burns, and 49 phases per level.
- About 150 fixed-angle branch LPs (HiGHS, milliseconds to seconds each) for the E1 and Burns V-maps.
- Floats only; nothing here is certified.

LEVEL 0 and FULL-RING. Human proof. A confirming branch-and-bound over 15 dimensions takes CPU-minutes.

LOCAL-E1-V.
- Variables: 17 angles (10 frame angles near 0, block and 7 individual) plus 34 centres and L. Fix the angles per box and choose separating axes; positions and L are then an LP of about 60-150 rows. Robust duals are lifted over angle boxes using |d vertex/d angle| <= 1/sqrt2.
- Required box widths come from the slopes: about 0.02 deg on the chain side, 0.1-0.5 deg elsewhere, with larger shallow directions.
- Estimate 1e5-1e7 LPs at 2-10 ms, i.e. 1e3-1e5 CPU-s in floats, plus exact rational re-verification of about 1e4-1e5 critical duals (CPU-hours).
- The vertex certificate is in K (degree 18): seconds to minutes with the existing root_exact tooling.

LEVEL 3 (bottleneck).
- Per ring word: core of 6 to 8 squares with tilts in [34, 45] deg (11 deg windows each), frame eliminated by the Lemma FE greedy.
- Angle boxes: (11/0.5)^7 is about 2.5e9 in the worst case for h = 2 before pruning. Contact-graph and separating-axis disjunctions multiply this by 1e2-1e4 unless a rough relaxation is pruned first.
- Realistic after pruning: 1e7-1e9 LPs per word, i.e. 1e4-1e7 CPU-s per word; over 14 words, CPU-weeks to CPU-years.
- The tight words: h = 1 (Burns, margin 0.0021, 6 core squares, the best calibration target) and E1's h = 2 word (must hand off to LOCAL-E1-V).

LEVEL 1 FAR FIELD.
- TOKEN-RING and k >= 6 extend the C13 and H16 machinery. For scale, C13-T135 took 1.47M nodes and SI20 7.7M leaves; expect 1e8-1e9 leaves because the 5 tilted squares are large.
- TILT-DICHOTOMY, HOLE-COUNT and CORNER-AXIS: class-conditioned charging (weight LPs with 1e4-1e5 sites plus triples), CPU-days per class if feasible at all. The first job is the dual ceiling of each conditioned relaxation.

PRECISION AND TOOLS.
- Exact rational LP re-solve (SoPlex exact, or Fractions for small bases).
- Interval arithmetic (arb/FLINT) for angle-box lifting.
- K arithmetic (sympy/PARI) only at E1.
- Integer leaf counters with done == total checks, and negative controls (E1 at U - 1e-9 must fail; Burns word at 4.6776 must pass).

## milestones
- {"milestone": "M1: Structural ground truth. Rattler-aware ring-word and tilt census over Team B's full float pool (6,382 structures), including word assignment for every level below U+0.01. Identify Burns's algebraic system (chain plus wedge contacts) and verify its chain identity exactly. Exact V-slopes at E1 via an exact LP in K.", "value": "Fixes the finite list of words and competitors the proof must handle. Converts the 'same chain, different pocket' observation into exact facts.", "effort": "1-2 weeks, about 1 CPU-day", "kill_criterion": "Burns's chain identity is not exact; or a catalogued structure below U+0.006 violates TOKEN-RING or TILT-DICHOTOMY; or some E1 direction other than rattler, strut or corner slide has zero first-order slope."}
- {"milestone": "M2: LOCAL-E1-V. L >= U on the semi-global box (block tilt [39.5, 41.2] deg, theta7 [36, 41.5] deg, other angles +-0.5 deg, centres +-0.06 modulo rattler and struts), with a piecewise-linear branch-LP certificate and an exact vertex certificate in K.", "value": "The sharp endgame; indispensable for any route. Its radius is about 1e4 times the archived LOC (6e-6).", "effort": "1-2 months; 1e3-1e5 CPU-s plus exact re-checks", "kill_criterion": "More than 1e8 LPs are needed; or robust duals fail on angle boxes wider than 0.005 deg away from E1; or an unexpected second branch within the box comes within 1e-4 of U."}
- {"milestone": "M3: FULL-RING (human proof) plus TOKEN-RING for tau0 = 1/64 via the C13/TKPG extension. Together: at most 11 near-axis squares, and near-axis squares are frame squares.", "value": "First genuine far-field structure theorems with margin 0.03. Closes the repo's k <= 5 program in the E1-relevant direction.", "effort": "1-3 months", "kill_criterion": "A numerical packing below 4.70 with an interior near-axis square or a full ring (refutation); or the TOKEN-RING branch-and-bound projects above 1e9 leaves."}
- {"milestone": "M4: Level-3 calibration on the h = 1 word (Burns's word, 6 core squares): prove min CP >= U + 0.001 by certified branch-and-bound with Lemma FE frame elimination.", "value": "Shows the core classification is feasible on a word with a genuine 0.0021 margin, and yields the first word-level theorem.", "effort": "2-4 months, CPU-weeks", "kill_criterion": "Projected leaves above 1e11; or more than 1e5 distinct core contact graphs."}
- {"milestone": "M5: E1's word (h = 2 at one corner, containing U and L4 4.67893) handed off to LOCAL-E1-V; then the other 5 h = 2 words and 7 h = 3 words.", "value": "Completes the fine classification.", "effort": "6-18 months, CPU-months to CPU-years", "kill_criterion": "Any word's certified bound stalls below U after 10x the M4 budget."}
- {"milestone": "M6: Far-field forcing: TILT-DICHOTOMY, HOLE-COUNT h <= 3, CORNER-AXIS, via class-conditioned charging or branch-and-bound. Compute each class's dual ceiling first.", "value": "Needed to make Levels 2-4 exhaustive. Without it the architecture proves only 'optimal within the frame-core family'.", "effort": "6-24 months; unknown compute", "kill_criterion": "A class-conditioned relaxation's dual ceiling is below U + margin, which proves the method cannot close that class."}

## biggest_risks
- The far-field forcing (TILT-DICHOTOMY margin 0.006, HOLE-COUNT 0.0064, CORNER-AXIS 0.013) is the real bottleneck. These are statements about arbitrary configurations with margins 10x smaller than the 0.055 that counting reaches. The core (tilt about 40 deg, width 1.408 > 1/d = 1.354) is lattice-blind, so no token, grid or chord tool helps. Without these, the architecture proves only optimality within the frame-core family.
- Catalogue incompleteness. Every margin is an upper bound from roughly 35 CPU-h of searches (Team B), some of them E1-seeded or restricted; class searches at n = 11 hit their target 1 time in 122. An unseen basin with a different word, a mid-tilt stressed square, or an interior axis square below U + 0.006 would invalidate the word list and possibly the lemmas.
- Rattlers and sliders make class membership ill-defined. Burns has 6 loose squares, one of which spans about 39.6 to 45 deg of tilt. E1's rattler 9 tilts up to about 4 deg in float variants, and its square 2 slides off its corner. Frame counts, k and token patterns shift with them. Every theorem must be stated modulo rattlers, and a branch-and-bound must still account for their space.
- Level-3 combinatorial explosion: core contact graphs times separating-axis disjunctions times 14 words, with 6 to 8 angles in 11 deg windows at 0.02 to 0.5 deg resolution. Plausibly CPU-years.
- The normal form (exactly axis, flush frame squares) is justified only at optimal or KKT configurations. Degenerate Fritz-John multipliers and near-axis frame squares with a single wall vertex (tilt ε ≠ 0) need extra care, or a small-tilt parameter in the branch-and-bound.
- The E1-versus-Burns discrimination rests on 0.173 deg of block tilt, or 0.0021 in L. The pocket side has slope only 0.10 per rad (and 0.016 per rad in theta7), so certificates near E1 must hold on boxes of about 1 deg by 5 deg. Robust duals can degrade there.
- Process risk. The repo's history shows harness and verdict-logic errors dominate: substring VERIFIED, sign errors, and float underflow read as INFEASIBLE. Every certified leaf count needs independent replay.

## first_three_concrete_steps
- Build the rattler-aware ring-word and tilt-class census on Team B's full float pool. The 13 MB census_v1.json is excluded from git and must be regenerated from the cons-frame tools. Run targeted searches in the untested classes: an interior near-axis square below 4.7071, a stressed mid-tilt square below 4.682, h >= 4 below 4.682, and each of the 6+7 h = 2 and h = 3 words. Output a margin table per word and lemma, and flag any word below U + 0.003. Reuse pk.py, batch.py and tokens3.py in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-structural/.
- Turn the E1 V-diagram into exact form. In K (degree 18), solve the fixed-angle branch LP at E1 with struts 4 and 13 and rattler 9 removed. Compute the exact one-sided directional derivatives in the block angle, theta7 and each other angle (the float values are 0.70, 0.10, +0.016 and -0.30 per rad). Then certify a robust dual on a first angle box of radius 0.2 deg as the seed of LOCAL-E1-V. In parallel, extract Burns's exact contact system and verify its chain identity L(c+s) = 3+2c+3s at t = 50.368 deg exactly.
- Write the human proof of FULL-RING (12 flush axis squares imply L >= 4+1/sqrt2, via Goebel's s(5) with slot intrusion <= g/2), cross-checked by a 15-dimensional branch-and-bound. Then attempt TOKEN-RING at tau0 = 1/64 by reusing the C13-T135 and TKPG kernels: an interior token owned by a near-axis core implies a contradiction at L <= U. This is the first far-field structure theorem with a real margin (0.0316).

## probability_estimates
Truth: P(s17 = U) is about 0.85, in line with the other assessments.

| Milestone | Probability |
|---|---|
| Full proof of s17 = U via this architecture with heavy computation, within about 2 years | 3-5% |
| Full proof by pure human-style structure theorems | < 0.5% |
| M1 (census, exact Burns chain, exact E1 slopes) | 85% |
| M2 LOCAL-E1-V on the semi-global box | 50% |
| FULL-RING human proof | 60% |
| TOKEN-RING at 1/64 | 35% |
| TOKEN-RING up to 9 deg | 15% |
| M4 (h = 1 word certified) | 25% |
| M5 (all 14 words) | 10% |
| CORNER-AXIS | 20% |
| HOLE-COUNT h <= 3 | 10-15% |
| TILT-DICHOTOMY | about 10% |
| Complete far field (M6) | 5-10% |

Probability that the structural observations (shared chain for E1 and Burns; V-diagram; token ring) are artefacts of an incomplete catalogue:
- about 5% for the chain and V (they are verified directly on E1 and Burns);
- about 20% for TOKEN-RING and HOLE-COUNT as universal statements below U + 0.006.

## calibration_plan
Chain family on the proved cases:
- s(5) = 2+1/sqrt2. Reproduce it as the chain single corner + 45 deg square + single corner, L sqrt2 = 1 + 2 sqrt2. Re-derive Goebel's proof in FULL-RING language, which is the template for the h = 0 lemma.
- s(10) = 3+1/sqrt2. Check whether Stromquist's packing saturates L sqrt2 = 1 + 3 sqrt2 (2-stack + 45 deg + 2-stack; the value matches). Use his case split as the model for word enumeration.
- s(6) = s(7) = s(8) = 3. Use as regression tests for the Level-3 core branch-and-bound with frame elimination (small words, answers known).

n = 11 (open, gap 0.0021, same size as the E1-Burns gap):
- Apply the census, the token-ring words and the chain-identity search to the best n = 11 packings from the jlevy/squares data.
- Test whether the n = 11 optimum is a chain-plus-pocket crossing with a V-diagram.
- Benchmark LOCAL-V against jlevy's isolation radius (about 0.004).

n = 17 negative controls and targets:
- LOCAL-E1-V must fail at U - 1e-9.
- The Burns-word branch-and-bound must fail at 4.67764 and pass at U + 0.001.
- Every certified run reports integer leaf counts with done == total, and is replayed by an independent checker.
