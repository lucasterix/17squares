# b2-chain-census: layered chains and L-determining mechanisms of all catalogued basins (milestone B-M2)

Label `b2-chain-census`, 2026-09-25, budget 180 min. Directory `phase1/B/b2-chain-census/`.
**Status of everything below: FLOAT** unless a line says otherwise. Stronger items: Lemma 1 (BEWIESEN, proof in
Section 2); the E1 chain identity (VERIFIZIERT-EXAKT, Section 4.1); the Burns chain at an interval-certified exact solution
of its contact system (VERIFIZIERT, interval/Krawczyk, identity enclosed to 1e-69, Section 4.2).
Nothing here is a bound on s17. No configuration with side < U was produced (228 re-polishes included, minimum = U).

## 0. Answers in one page

1. **Best layered chain and its slack** (definitions C1-C3 in Section 3; per-basin table at the end and in
   `out/table_below_4p70.md`; all 192 basins <= 4.75 in `census.json`). Of the **86 basins below 4.70** (85 catalogued +
   one new level 4.682461 found by re-polishing the arch-structural census; 80 distinct L-levels):
   - 38 have a **tight** layered chain (slack <= 1e-6): 19 straight (class S), 12 block-turn (class B), 7 multi-group (class G);
   - 11 have a near-tight chain (1e-6 < slack <= 1e-4, class n);
   - 37 have **no** tight layered chain (class N); their best slack lies in [2.9e-4, 7.3e-2], median 4.3e-3.
   With *straight* chains only: 19 of 86 tight, 27 of 86 with straight slack > 0.01 (11 of the 41 below 4.69).
   If *off-corner* turns are allowed (grammar C4, exact turn rule), 84 of 86 become tight (exceptions 4.688090, which
   needs vertex-vertex disjunctions, and 4.698576): C4 is essentially the fixed-angle LP, which is tight at every KKT
   point, so the informative distinction is corner turns (C1-C3) versus off-corner turns.
2. **Mechanism via the KKT stress.** The stress polytopes are bounded (Lemma 1: no self-stresses, so the flow
   decomposition has no cycles, only wall-to-wall structures). The torque-balanced stress has a unique minimal support in
   78 of 86 basins, namely the whole stressed core (11-17 squares): **torque closure involves every load-bearing square**.
   The translational (fixed-angle) stress has 2-11 minimal load structures of 6-14 squares each.
   **E1 and Burns reproduce "chain + pocket" exactly:** E1 = the 6-square straight chain {2,6 | 3,8,0 | 14} (the unique
   smallest structure) plus two 10-square pocket structures through square 7 that run along the *other* block normal
   (140.195 deg) and square 7's normals (36.62/126.62 deg). In every torque-balanced E1 stress the chain carries at most
   alpha = 12.3 % of the virtual work (V-slope ratio of arch-structural predicts 0.10/(0.70+0.10) = 0.125).
   Burns: the same chain, pocket = two 8-square structures using both block normals, alpha = 9.5 %.
3. **Taxonomy** (Section 5), five classes S, B, G, n, N. For the basins without a tight straight chain:
   - **M2/L4 = 4.678926 (class B)**: a *forked diagonal chain*: 3 block squares + the TR corner square along the block
     normal u = 40.50 deg; its lower end (block square 3) is wedged by a horizontal push from the left wall (via axis square
     15) and a push along the other block normal 130.50 deg from the bottom row (block square 13 via axis squares 12, 11).
     Tight as a multi-angle chain with 2 corner turns, 8 squares. Same type: 4.681690 (both variants), 4.683028, 4.683484,
     4.686381, 4.688111, 4.688437, 4.688648, 4.689288, 4.692759, 4.696565.
   - **L3 = 4.678575 (class N, slack 0.0101)**: **two coupled parallel diagonal chains** along u = 49.59 deg (numbering of
     basin B004): chain A from the BL corner square 10 through the pocket square 5 (36.14 deg, where the chain turns) and
     block squares 7, 1 to the top-row square 15; chain B from the bottom-row square 11 through block squares 0, 6 to the
     right-column square 14. They are coupled at 11 (the pocket square's sideways thrust along 126.14 deg balances the
     horizontal component of chain B there) and close at the TR corner square 8 (10 squares). A second 12-square
     structure uses both block normals.
   - **Cantrell = 4.680125 (class N, slack 0.0263)**: an **arch**: two columns from the bottom corners (axis squares 10,4 and
     9,3) turn at the +-37.05 deg squares on the side walls and meet at the top-middle axis square 1; two mirror structures
     combine the 45 deg column with one side (9 squares each). No diagonal chain at all.
   - **4.693989 (class N, slack 0.0730, the largest)**: a *kinked* diagonal chain: BL 2-stack -> two 45 deg squares -> two
     43.36 deg squares (the last one in the TR corner); the 1.6 deg kink is braced by a small lateral push into the right
     column. Kinks at squares of a different tilt are invisible to C1-C3 (off-corner turn).
   - **Anchors**: every tight chain ends at two container corners reached through x/y wall chains. The square where the x/y
     chains feed into the tilted direction is an axis square (anchor block) for E1, Burns, the 38 deg family and all B/G
     chains, and a *pinned tilted square* (fixed by an x- and a y-chain) in 12 of the 19 straight-tight basins (44.3 deg
     family 4.688103, 4.690080, 4.692253, 4.694408, ...). Only E1, Burns and the 38 deg family (4.697765, 4.698453,
     4.698617) have the pure E1 composition corner square + 3 tilted + axis 2-stack.
4. **Is the chain slack small (< 0.01) for all basins below 4.70?** **No, but almost.** Best layered-chain slack is < 0.01
   for 83 of 86 basins; exceptions: **L3 4.678575 (0.0101, borderline)**, **Cantrell 4.680125 (0.0263)**, **4.693989
   (0.0730)**. It is exactly 0 for only 38 of 86. For *straight* chains the answer is clearly no: 27 of 86 have straight slack
   > 0.01 (max 0.073). Consequence (Section 6): a straight diagonal-chain lemma covers E1, Burns and a few families only; the
   next competitor levels (L3, M2, Cantrell) are fixed by other mechanisms (coupled chains, forked chain, arch).

## 1. Data and conventions

- Catalogue: `work/probe-structure/basins_all.json` (194 KKT basins, sha256 3d01c6c9...f1ef8, copied to `data/`);
  191 have L <= 4.75, 85 below 4.70 (79 distinct L-levels), 40 below 4.69. Ids `Bnnn` = rank by L. Basins with equal L
  but different stressed cores (Burns x3 = B001-B003, 4.6816895 x2, 4.6881034 x4) are kept separate.
- Plus `E1exact` (80-digit E1 from `work/probe-local-e1/e1.py`, paper numbering, copied to `src/e1_copy.py`) and
  `BurnsF2` (rational Burns packing dilated by 9.5e-12, `burns_F2_exact.json`).
- **arch-structural census** (`work/arch-structural/census.json`, 608 rows): 501 rows have L < 4.70; 273 lie on a
  basins_all level (1e-6). The other 228 (fixed-angle map points, constrained runs, ...) were re-polished with
  probe-structure's SLSQP polish (`src/archcheck.py`): 227 reach KKT points (full stress LP feasible), all on catalogued
  levels except **one new KKT level X000 = 4.682461120** (from `cons-lpx/exact/S971P_ref_4p68246112`, 2.6e-4 from the
  nearest catalogued level); one run (4.683779) did not reach a KKT point. No re-polish went below U (min = U).
- Square types: A = |tilt| <= 2 deg, T = |tilt| >= 20 deg, M = in between (signed tilt in (-45,45] in the frame of the
  catalogue file; all geometry uses the actual angles theta_i, nothing is folded per square).
- Contacts: tolerance 1e-7 (as probe-structure). Vertex-vertex contacts are disjunctive and are left out of the stress LP
  unless it is then infeasible (needed only in B024, B029, B041; flagged `disj_used`).

## 2. Stress polytopes and Lemma 1 (no cycles)

Variables z = (x_1..x_n, y_1..y_n, th_1..th_n, L); every active contact k gives a constraint g_k(z) >= 0 (vertex of one
square on an edge of another, or a vertex on a wall). KKT stresses: **P = {lam >= 0 : sum_k lam_k grad g_k = e_L}**
(force and torque balance of every square, total R+T wall force 1). Translational (fixed-angle) stresses:
**P_T = {lam >= 0 : same identity restricted to the x, y and L components}** (force balance only). P is a subset of P_T.

**Lemma 1 (BEWIESEN).** Hypotheses: n closed unit squares in [0,L]^2, every square's centre at distance >= 1/2 from each wall
(true for any square inside the container), g_k the vertex-on-edge / vertex-on-wall constraint functions above, evaluated
at a configuration where they are all active. Let v be the dilation field v = (x, y, 0, L) (centres and L scaled, angles fixed)
and d_k = grad g_k . v. Then d_k > 0 for every active k, and for every lam in P or in P_T:  **sum_k lam_k d_k = L.**
Consequently P and P_T are bounded (lam_k <= L/d_k), there is no nonzero lam >= 0 with sum lam_k grad g_k = 0 (no
self-stress, "no cycles"), and every stress is a convex combination of vertices (minimal-support stresses).

*Proof.* Wall rows: for the left wall g = x_i + (vertex offset)_x(th_i), so d = x_i >= 1/2 > 0 (the offset does not depend on
x, y, L; v has no angle component); for the bottom wall d = y_i > 0; for the right wall g = L - x_i - offset, d = L - x_i >= 1/2.
Pair rows: g = n_b(th_b).(c_a + R(th_a)e_k - c_b) - 1/2 with n_b the outward unit normal of the touched edge of b, and
square a lies on the outer side of that edge line (rows are only formed for separating edges). Since v fixes the angles,
d = n_b.(c_a - c_b) = n_b.(p - c_b) - n_b.(p - c_a) at the contact vertex p, and n_b.(p - c_b) = 1/2 (g = 0). The vertex p
minimises n_b.q over q in a (a is on the outer side and p is on the line), so -n_b.(p - c_a) = half-width of a in
direction n_b >= 1/2. Hence d >= 1 > 0. Finally, if A lam = e_L (or its x,y,L rows), take the
inner product with v: e_L.v = L and (A lam).v = sum lam_k d_k (v has zero angle part, so the torque rows do not enter). If
A lam = 0 the same computation gives sum lam_k d_k = 0 with all d_k > 0, hence lam = 0.  QED

So the "flow decomposition of the virtual-work identity" is the decomposition of a stress into vertices of P or P_T;
the weights w_j = (virtual work share) = sum_{k in structure j} lam_k d_k / L sum to 1. There are no cycles.
Also: at every KKT point P_T is nonempty, so **with the angles frozen, L is always determined by translational load
structures** (the fixed-angle LP is tight at every basin; "slack 0" in that sense is automatic). The question is the shape
of those structures and how many are needed to also balance the torques.

**Pocket decomposition (definition).** For a translational structure C (e.g. the chain),
alpha(C) = max { a : lam_F in P, mu in P_T supported on the rows inside C, lam_F >= a mu on those rows } (an LP). It is the
largest weight with which a translational stress of C can be split off a torque-balanced stress; by Lemma 1 it is also the
virtual-work share of that part. The remainder (lam_F - a mu)/(1 - a) lies in P_T and is the torque-closing ("pocket")
structure; its minimal sub-structures are listed per basin (`pocket_decomp` in census.json).

**Computations** (`src/cclib.py`, FLOAT): max-support stress (HiGHS LP), and **inclusion-minimal square sets that alone
carry an L-stress** (MILP with rigorous big-M L/d_k from Lemma 1, enumerated by no-good cuts in increasing size, "exhausted"
= all of them; 85 of 86 translational and 86 of 86 full enumerations below 4.70 exhausted, one hit the size cap).

## 3. Layered chains: definitions (all bounds are valid inequalities for every packing having the used separations)

For a unit vector d, a_i(d) = min over square i of d.p, b_i(d) = max, w_i(d) = b_i - a_i (= |cos| + |sin| of the relative
angle). "i precedes j in direction d" means b_i(d) <= a_j(d) (a separating line normal to d).

- **(C1) Straight chain with axis anchor blocks** (the E1 template, `best_straight_chain`, mixing without the bracket term).
  Direction u = (c,s), c,s >= 0 (and the mirror image for the other diagonal). Potentials pi_i(x), pi_i(y) = longest chains
  of preceding squares from the left/bottom wall; pi_i(u) = max(0, max_{j precedes i in u} pi_j(u)+w_j(u), c pi_i(x)+s pi_i(y));
  the same from the top/right (sigma). Bound: L(c+s) >= pi_i(u) + w_i(u) + sigma_i(u). For axis squares the mixing is exact,
  so an axis 2-stack in a corner contributes exactly c + 2s. Scanned over u in 0.01 deg steps + all face normals + local refinement.
- **(C2) Straight chain with pinned anchors**: as C1 but with the exact mixing
  pi_i(u) >= c pi_i(x) + s pi_i(y) + (c w_i(x) + s w_i(y) - w_i(u))/2 (exact because a_i(d) = d.c_i - w_i(d)/2 is affine in the
  centre): any square, tilted or not, whose position is fixed by an x-chain and a y-chain can anchor the u-chain.
- **(C3) Multi-angle chain with corner turns** (`src/multichain.py`): directions = axes and both face normals of every tilt
  group; propagation in each direction; a turn at square i combines two incoming directions d1, d2 into any d in their cone:
  pi_i(d) >= alpha pi_i(d1) + beta pi_i(d2) + L(alpha m(d1) + beta m(d2) - m(d)), m(d) = min(0,d_x)+min(0,d_y). This is tight iff
  both incoming chains arrive at one common corner of square i. Potentials are affine in L; the final inequality is solved for L.
  (The exact-bracket version of C3 is also valid but numerically unstable in float; it is in `src/multichain_clamped_unused.py`
  and was NOT used.)
- **(C4) Multi-angle chain with off-corner turns** (`src/multichain_exact.py`): as C3 but with the exact turn rule
  pi_i(d) >= alpha pi_i(d1) + beta pi_i(d2) + (alpha w_i(d1) + beta w_i(d2) - w_i(d))/2 + L(...), valid at any point of the square;
  stabilised by slop-free propagation (subtract the float overlap) and turn pairs with angle(d1,d2) in [30,150] deg.
  Used only to show that allowing off-corner turns trivialises the notion (Section 6).
- **Slack** = L - bound. Tight: slack <= 1e-6 (catalogue configurations are feasible to ~1e-15 and contacts tight to
  ~1e-9; with the 1e-7 separation tolerance tight chains come out with |slack| <= 2e-8).

## 4. E1 and Burns: chain + pocket reproduced

### 4.1 E1 (U = 4.675530093604550951634...)
- **Exact (VERIFIZIERT-EXAKT, `src/exact_e1_chain.py`, exit 0, log `out/exact_e1_chain.log`):** with the SOLUTION-tex
  parametrisation of E1 (t = tan(th/2), centres as rational functions of t, as transcribed in e1.py) the four chain links
  (i) corner (1,2) of square 6 on the lower u-face of 3, (ii) 3|8 face to face, (iii) 8|0 face to face,
  (iv) inner corner (L-1,L-1) of 14 on the upper u-face of 0 hold **identically as rational functions of t** (hence in K),
  and sum to L(c+s) = 3 + 2c + 3s. The contact points lie inside the faces (tangential offsets 0.4274 and -0.1509, |.| < 1/2;
  face overlaps 0.872 and 0.724; 80 digits). Independent float re-derivation: the C1 scan finds exactly this chain at
  phi = 50.1950410202 deg with slack -1.8e-15, both on E1exact (paper numbering) and on the independently polished catalogue
  copy B000 (Team B numbering).
- **Translational structures (enumeration exhausted):** exactly three square-minimal ones: the chain {0,2,3,6,8,14}
  (6 squares, directions 0/90/50.195 only) and two 10-square pocket structures {1,3,4,7,8,11,12,13,15,16} and
  {0,3,5,7,10,11,12,13,15,16}, which use the other block normal 140.195 deg and square 7's normals 36.62/126.62 deg
  (turning at 7, resp. 5).
- **Full stress:** unique minimal support = all 16 non-rattler squares (no proper subset balances all torques).
- Independent re-check without MILP (`src/check_e1_structures.py`, plain LPs, `out/check_e1_structures.log`, CHECK_OK):
  each of the three structures carries a translational L-stress and no delete-one subset does; none of them carries a
  full stress; the 16-square core does and no delete-one subset does; the dilation identity sum lam_k d_k = L holds to
  4e-15 on 20 random vertices of P_T and of P (FLOAT).
- **Pocket decomposition:** max chain share alpha = 0.1231: every torque-balanced stress is at least 87.7 % "pocket"
  (virtual-work share). The fixed-angle V-slopes of arch-structural predict alpha = s_pocket/(s_chain+s_pocket)
  = 0.10/0.80 = 0.125 (FLOAT consistency check of the chain/pocket picture, not a proof).

### 4.2 Burns (4.677648294965133...)
- All three catalogue variants (B001-B003, stressed cores 11/15/16) and BurnsF2 contain the **same** straight chain
  (corner square + 3 tilted + axis 2-stack; C1 slack <= 7.4e-12; B003 even has two such chains, one per block normal).
- **High precision + interval certificate (`src/burns_hp.py pins`, exit 0, `out/burns_hp_pins.json|log`; VERIFIZIERT):**
  the stressed core (11 squares, 34 unknowns incl. L) has 44 active contact rows of rank 30 (a 4-dimensional flex:
  sliders); 30 independent rows (14 of the 18 chain rows among them; the 4 others are exact algebraic consequences:
  a second vertex on the same wall/edge line of axis-parallel squares) + 4 coordinate pins give a square system.
  Newton at 90 digits from F2 converges (residual 1e-90 on all 44 rows); a **Krawczyk test on a box of radius 1e-70
  succeeds** (K(X) inside X, width 6e-89): an exact solution exists and is unique in the box. There
  L = 4.67764829496513302001086524375556655194334025176425152634... and L minus the real root of
  W^5-11W^4+41W^3-37W^2-81W+19 is -8e-92 (Newton point); block angle 50.36811877244683787723691 deg; the chain identity
  L(c+s) - (3+2c+3s) is enclosed in [-1.1e-69, 1.1e-69] over the box. Not exact: equality of the three block angles
  (parallel faces in the face-face links 14|1, 1|4) is only certified to 1e-69 - the angle-equality rows are linearly
  dependent on the 30 contact rows at the solution (`burns_hp.py angles` stops with this message), so an exact proof needs
  Burns's algebraic system (open).
- Translational structures: the chain (6) + two 8-square pocket structures using **both** block normals, turning at a block
  square; full stress minimal support = the 11-square core; alpha = 0.095.

## 5. Taxonomy of L-determining mechanisms (86 basins below 4.70)

| class | definition | # < 4.69 (41) | # < 4.70 (86) | examples (L) | median alpha |
|---|---|---|---|---|---|
| **S** straight chain | C1 or C2 tight | 8 | 19 | E1 4.675530; Burns 4.677648 (x3); 44.3 deg family 4.688103 (x4); 4.690080; 38 deg family 4.697765, 4.698453, 4.698617 | 0.113 |
| **B** block-turn (forked) chain | C3 tight using only the two normals of the main block | 10 | 12 | **M2 4.678926**, 4.681690 (x2), 4.683028, 4.683484, 4.686381, 4.688111, 4.688437, 4.688648, 4.689288, 4.692759, 4.696565 | 0.412 |
| **G** multi-group chain | C3 tight using normals of a second tilt group | 6 | 7 | 4.683014, 4.683507, 4.683831, 4.685860, 4.688469, 4.688954, 4.691026 | 0.147 |
| **n** near-tight | best slack in (1e-6, 1e-4] | 4 | 11 | 4.687236 (2.4e-6), 4.688559, 4.688649, 4.689622, ... | 0.212 |
| **N** coupled networks | no layered chain within 1e-4 | 13 | 37 | **L3 4.678575 (0.0101)**, **Cantrell 4.680125 (0.0263)**, 4.681980 (0.0060), 4.681990 (0.0077), 4.682461 (new, 0.0011), 4.682716 (0.0088), 4.682975 (0.0060), ..., 4.693989 (0.0730) | 0.237 |

Cross-validation: the C1-tight set (axis anchor blocks) is exactly {E1, Burns x3, 4.697765, 4.698453, 4.698617}, which is
the set found independently by probe-structure's integer-coefficient identity search (chains2.py: E1, Burns and "three
basins near 4.6978-4.6986") and by arch-structural's chain_tight flag; the C2/C3-tight chains of the other S, B, G basins
have non-integer coefficients (pinned tilted anchors, turns), which is why those searches did not see them.

Common features (FLOAT):
- **Anchors**: every tight chain starts and ends at container corners, entered through x/y wall chains of 1-2 axis
  squares, or (class S via C2) through a tilted square pinned by an x- and a y-chain. No other anchor type occurs.
- **Chain length**: S chains have 5-6 squares in the u-part (corner/axis + 3-4 tilted + axis, or pinned tilted + 3 tilted
  + axis); two-tilted-square chains along almost-axis directions occur in 4.693320, 4.694819, 4.696469 (C2, 1.9-2.1 deg
  off axis). Class B chains have 7-8 squares with exactly 2 corner turns (one at an axis square, one at a block square).
- **Minimal translational structures**: smallest size 6 (straight chains), 8 (forked chains), 9-12 (coupled networks).
- **Pocket / torque closure**: in 78/86 basins the torque-balanced stress needs every stressed square; the best chain's
  maximal virtual-work share alpha ranges 0.003-0.85 (median 0.21). Low alpha (E1 0.12, Burns 0.095, 38 deg family
  0.01-0.06) = chain-dominated V with a steep chain side and a shallow pocket side; high alpha (M2 0.85) = the forked chain
  nearly balances the torques itself.
- **What determines L in class N**: the smallest translational structures are 9-12-square networks combining the block
  normals with normals of 1-2 extra tilted squares (family of the smallest structure among the 48 n/N basins: "one block
  normal + other" 31, "both block normals + other" 14, "other only" 3). They contain turning squares at which the incoming
  forces act at *different* points of the square (off-corner turns), so no chain of grammar C1-C3 reproduces them. The
  observed shapes are: two parallel chains coupled through a shared frame square (L3), arches of two multi-angle chains
  meeting at a frame square (Cantrell), kinked chains braced laterally (4.693989), and chains that bend at a pocket square
  (the "other" normals are almost always those of a 34-38 deg pocket square or of a second block).
- **Robustness** (`src/tolcheck.py`, `out/tolcheck.json`): recomputing C1-C3 with separation tolerance 1e-6 and 1e-8 (and a
  0.02 deg direction grid) changes no N-class assignment; 5 basins with slack 1e-6..1e-5 flip between S/B and n.

**Figure** `out/mechanisms.svg` (PNG preview `out/mechanisms.png`, made by `src/figure.py`): force networks of the smallest
translational structures for E1 (orange = diagonal chain BL->TR, teal = pocket network along the anti-diagonal through
square 7), M2 (forked chain), L3 (coupled chains) and Cantrell (orange = arch, teal = one mirror structure).
Line width ~ contact force (FLOAT). In E1 the chain (u = 50.2 deg) and the pocket network (u_perp = 140.2 deg, via 7)
cross: E1 is a crossing of a straight diagonal chain with an anti-diagonal multi-angle network.

The per-basin table for all 86 basins below 4.70 follows (sorted by L; the first 41 rows are the basins below 4.69;
"blk1"/"blk2" = uses one/both face normals of the main tilt group, "+other" = normals of further tilt groups).

| id | L (FLOAT) | ax/tilt/mid | main tilt groups | slack straight (anchor / pinned) | slack multi-angle | class | best-chain dirs (non-axis) | min transl. structures (size:family) | alpha |
|---|---|---|---|---|---|---|---|---|---|
| B000 | 4.6755301 | 9/7/1 | -39.805×6, 2.667×1, 36.624×1 | 0 / 0 | 0 | S | 50.195 | 6:blk1 10:blk1+other 10:blk1+other | 0.123 |
| B001 | 4.6776483 | 11/6/0 | 39.632×5, 42.324×1 | 0 / 0 | 0 | S | 39.632 | 6:blk1 8:blk2 8:blk2 | 0.095 |
| B002 | 4.6776483 | 8/8/1 | -39.632×7, -40.558×1, 16.259×1 | 0 / 0 | 0 | S | 140.368 | 6:blk1 8:blk2 9:blk2 | 0.095 |
| B003 | 4.6776483 | 9/8/0 | -39.632×7, 41.512×1 | 0 / 0 | 0 | S | 50.368 | 6:blk1 6:blk1 8:blk2 | 0.095 |
| B004 | 4.6785748 | 9/8/0 | -40.406×7, 36.139×1 | 1.0e-02 / 1.0e-02 | 1.0e-02 | N | 36.139, 49.594, 126.139 | 10:blk1+other 12:blk2+other | 0.029 |
| B005 | 4.6789264 | 10/7/0 | 40.501×4, -42.013×1, 42.083×1 | 1.2e-02 / 1.2e-02 | 0 | B | 40.501, 130.501 | 8:blk2 8:blk1+other 11:blk2+other | 0.847 |
| B006 | 4.6801253 | 9/8/0 | 45×3, -37.046×2, 37.046×2 | 5.3e-02 / 4.9e-02 | 2.6e-02 | N | 45, 52.954, 142.954 | 9:blk1+other 9:blk1+other 9:other | 0.048 |
| B007 | 4.6816895 | 8/8/1 | 41.928×6, -3.484×1, 21.601×1 | 2.9e-02 / 3.1e-04 | 0 | B | 41.928, 131.928 | 8:blk2 8:blk2 9:blk1+other | 0.353 |
| B008 | 4.6816895 | 9/8/0 | 41.928×6, 21.601×1, 37.41×1 | 3.0e-02 / 8.2e-03 | 0 | B | 41.928, 131.928 | 8:blk2 8:blk2 9:blk1+other | 0.207 |
| B009 | 4.6819799 | 8/9/0 | 41.091×6, -35.931×2, 43.166×1 | 6.7e-02 / 7.9e-03 | 6.0e-03 | N | 41.091, 43.166, 131.091, 133.166, 144.069 | 9:blk1+other 9:blk1+other 10:blk2+other | 0.637 |
| B010 | 4.6819902 | 8/9/0 | 41.123×6, -35.934×2, 43.592×1 | 6.6e-02 / 7.7e-03 | 1.8e-02 | N | 41.104, 41.132, 43.592, 133.592 | 9:blk1+other 9:blk1+other 10:blk2+other | 0.759 |
| X000 | 4.6824611 | 9/8/0 | -43.132×7, 36.148×1 | 1.1e-03 / 1.1e-03 | 9.3e-03 | N | 36.148, 46.868, 126.148 | 10:blk1+other 10:blk1+other 11:blk2+other | 0.046 |
| B011 | 4.6827164 | 8/9/0 | 41.008×5, -42.854×2, -38.329×2 | 6.7e-02 / 8.8e-03 | 1.6e-02 | N | 41.008, 47.146, 131.008, 137.146 | 9:blk1+other 10:blk2+other 10:blk2+other | 0.713 |
| B012 | 4.6829751 | 9/8/0 | -43.132×6, 37.568×1, 44.085×1 | 1.1e-02 / 1.1e-02 | 6.0e-03 | N | 37.568, 44.085, 46.868, 127.568, 134.085, 136.868 | 9:blk2+other 10:blk1+other 11:blk2+other | 0.021 |
| B013 | 4.6830139 | 10/7/0 | 39.776×3, 40.744×2, 20.481×1 | 6.7e-03 / 6.7e-03 | 0 | G | 39.776, 129.776, 130.744 | 8:blk1+other 9:other 9:other | 0.017 |
| B014 | 4.6830178 | 10/7/0 | 39.776×4, 20.481×1, 40.715×1 | 9.8e-03 / 9.8e-03 | 3.7e-04 | N | 39.776, 40.715, 129.776 | 9:other 9:other 10:blk2+other | 0.624 |
| B015 | 4.6830283 | 9/8/0 | 42.501×4, 37.758×2, -43.228×1 | 2.5e-02 / 2.5e-02 | 0 | B | 42.501, 132.501 | 8:blk1+other 8:blk2 11:blk2+other | 0.127 |
| B016 | 4.6834838 | 9/8/0 | 42.684×5, -43.349×1, 20.58×1 | 1.9e-02 / 5.1e-03 | 0 | B | 42.684, 132.684 | 8:blk2 8:blk1+other 9:blk1+other | 0.472 |
| B017 | 4.6835075 | 10/7/0 | 39.789×4, 20.778×1, 38.673×1 | 4.6e-02 / 4.6e-02 | 0 | G | 38.673, 39.789, 128.673 | 9:blk1+other 9:blk1+other 10:blk2+other | 0.147 |
| B018 | 4.6838313 | 10/6/1 | -42.821×4, -43.144×1, -4.696×1 | 8.8e-03 / 8.8e-03 | 0 | G | 43.44, 137.179 | 8:blk2 8:blk1+other 12:blk2+other | 0.605 |
| B019 | 4.6852933 | 11/6/0 | -45×3, -36.372×1, 36.372×1 | 3.4e-02 / 3.4e-02 | 4.1e-03 | N | 36.372, 45, 53.628, 126.372, 135, 143.628 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.049 |
| B020 | 4.6858600 | 8/8/1 | -44.453×6, -44.841×1, 8.543×1 | 3.1e-02 / 4.3e-03 | 0 | G | 36.066, 126.066, 135.547 | 9:blk2+other 9:blk1+other 9:blk1+other | 0.354 |
| B021 | 4.6863806 | 10/7/0 | 43.746×4, -44.079×1, 26.343×1 | 2.7e-02 / 2.7e-02 | 0 | B | 43.746, 133.746 | 8:blk1+other 8:blk2 11:blk2+other | 0.126 |
| B022 | 4.6872360 | 9/8/0 | -43.84×2, -42.432×2, -37.083×2 | 5.1e-02 / 2.4e-06 | 1.8e-02 | n | 47.568, 52.917, 136.16, 137.568, 142.917 | 8:blk2+other 10:blk1+other 10:blk1+other | 0.212 |
| B023 | 4.6877074 | 9/8/0 | -39.869×4, 42.943×2, 25.551×1 | 1.9e-02 / 1.5e-02 | 3.2e-04 | N | 34.264, 42.943, 50.131, 124.264, 140.131 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.261 |
| B024 | 4.6880895 | 8/9/0 | 44.308×5, 43.835×2, 44.584×1 | 2.7e-02 / 8.6e-03 | 1.3e-01 | N | 43.835, 133.835 | 12:blk2+other 13:blk2+other | 0.264 |
| B025 | 4.6881034 | 9/8/0 | 44.313×6, 44.205×1, 44.422×1 | 5.4e-02 / 0 | 0 | S | 44.313 | 6:blk1 8:blk2 8:blk2 | 0.257 |
| B027 | 4.6881034 | 9/8/0 | 44.313×7, 44.97×1 | 5.9e-02 / 0 | 0 | S | 134.313 | 6:blk1 8:blk2 8:blk2 | 0.257 |
| B026 | 4.6881034 | 7/10/0 | -44.313×8, -44.543×1, -39.679×1 | 3.2e-02 / 0 | 0 | S | 45.687 | 6:blk1 8:blk2 9:blk2 | 0.257 |
| B028 | 4.6881034 | 8/9/0 | 44.313×8, 42.757×1 | 1.3e-02 / 0 | 0 | S | 44.313 | 6:blk1 6:blk1 8:blk2 | 0.257 |
| B029 | 4.6881112 | 8/9/0 | 44.315×5, 43.091×2, -44.49×1 | 5.8e-02 / 3.0e-05 | 0 | B | 44.315, 134.315 | 8:blk2 8:blk1+other | 0.717 |
| B030 | 4.6883285 | 8/9/0 | 40.548×5, 40.765×2, -34.311×1 | 1.9e-02 / 1.5e-02 | 9.7e-03 | N | 40.548, 55.689, 145.689 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.266 |
| B031 | 4.6884374 | 9/8/0 | 44.412×7, -44.566×1 | 5.0e-02 / 6.6e-03 | 0 | B | 44.418, 134.418 | 8:blk2 8:blk1+other 9:blk2+other | 0.733 |
| B032 | 4.6884692 | 9/8/0 | 44.428×5, -44.934×1, -44.573×1 | 7.2e-03 / 1.4e-03 | 0 | G | 44.428, 135.427 | 8:blk2 8:blk1+other 12:blk2+other | 0.730 |
| B033 | 4.6885588 | 8/9/0 | 43.605×5, -43.884×2, 42.588×2 | 5.7e-02 / 5.1e-06 | 1.5e-02 | n | 42.588, 43.605, 132.588, 133.605 | 8:blk2+other 10:blk1+other 10:blk1+other | 0.176 |
| B034 | 4.6886478 | 8/9/0 | 44.484×7, -44.614×1, -44.351×1 | 3.7e-02 / 5.5e-05 | 0 | B | 44.484, 134.484 | 8:blk2 8:blk1+other 9:blk2+other | 0.730 |
| B035 | 4.6886492 | 8/9/0 | -43.824×5, -41.73×2, 43.903×2 | 5.6e-02 / 4.8e-06 | 9.8e-03 | n | 46.169, 48.27, 136.169, 138.27 | 8:blk2+other 10:blk1+other 10:blk1+other | 0.241 |
| B036 | 4.6889539 | 8/9/0 | 44.579×4, 44.209×3, -44.684×1 | 4.0e-02 / 4.9e-03 | 0 | G | 44.579, 135.316 | 8:blk2 8:blk1+other 11:blk2+other | 0.127 |
| B037 | 4.6892884 | 8/9/0 | -44.681×5, -44.17×3, 44.76×1 | 4.8e-02 / 4.5e-03 | 0 | B | 45.319, 135.319 | 8:blk1+other 8:blk2 11:blk2+other | 0.154 |
| B038 | 4.6896218 | 8/9/0 | 43.871×4, -44.425×3, 42.265×2 | 5.6e-02 / 1.2e-06 | 1.1e-02 | n | 42.265, 43.872, 132.265, 133.872 | 9:blk2+other 10:blk1+other 11:blk2+other | 0.107 |
| B039 | 4.6898573 | 10/7/0 | -43.333×4, 43.648×2, -36.406×1 | 6.2e-02 / 6.2e-02 | 7.9e-04 | N | 46.667, 53.594, 133.648, 136.667 | 8:blk2+other 10:blk1+other 10:blk1+other | 0.014 |
| B040 | 4.6900796 | 10/7/0 | -44.097×5, -43.312×2 | 3.3e-02 / 0 | 6.4e-03 | S | 45.903 | 6:blk1 8:blk1+other | 0.313 |
| B041 | 4.6904141 | 10/7/0 | -45×2, -43.862×2, 45×2 | 3.3e-02 / 3.3e-02 | 4.2e-03 | N | 35.567, 45, 125.567, 135 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.024 |
| B042 | 4.6910264 | 10/6/1 | 41.15×4, -44.254×1, 11.427×1 | 3.6e-02 / 3.6e-02 | 0 | G | 37.293, 127.293, 131.15 | 9:blk1+other 10:blk1+other 10:blk1+other | 0.058 |
| B043 | 4.6913365 | 10/7/0 | 41.519×4, -34.034×1, -29.347×1 | 6.3e-02 / 6.3e-02 | 3.3e-03 | N | 41.519, 55.966, 131.519, 145.966 | 10:blk1+other 12:blk2+other 12:blk2+other | 0.264 |
| B044 | 4.6914755 | 8/9/0 | -43.663×3, 34.938×2, 39.19×2 | 5.0e-02 / 6.8e-03 | 3.0e-03 | N | 0.06, 27.245, 46.337, 124.938, 136.337 | 9:blk1+other 9:other 10:blk2+other | 0.280 |
| B045 | 4.6914764 | 8/9/0 | -43.746×3, 34.962×2, 39.183×2 | 5.0e-02 / 6.8e-03 | 3.4e-03 | N | 27.262, 124.962, 136.254 | 9:blk1+other 9:other 10:blk2+other | 0.279 |
| B046 | 4.6918533 | 7/10/0 | 44.527×3, -44.281×2, -44.175×2 | 5.3e-02 / 3.3e-03 | 2.0e-03 | N | 44.527, 45.719, 45.825, 134.527, 135.719 | 9:blk1+other 9:other 10:blk1+other | 0.280 |
| B047 | 4.6920507 | 9/8/0 | -45×2, -38.749×2, 45×2 | 4.4e-02 / 1.9e-02 | 4.3e-03 | N | 45, 54.694, 152.505 | 8:blk1+other 10:blk2+other 10:blk1+other | 0.108 |
| B048 | 4.6921965 | 8/9/0 | -45×5, 42.947×2, 27.609×1 | 6.2e-02 / 1.9e-02 | 4.0e-03 | N | 35.283, 45, 125.283, 132.947 | 8:blk1+other 10:blk2+other 10:blk1+other | 0.113 |
| B049 | 4.6922528 | 9/8/0 | -43.863×6, 28.897×1, 34.774×1 | 4.9e-02 / 0 | 4.1e-03 | S | 46.137 | 6:blk1 10:blk1+other 12:blk2+other | 0.074 |
| B050 | 4.6924422 | 10/7/0 | -43.505×5, -44.695×1, -43.824×1 | 5.7e-03 / 5.7e-03 | 1.2e-03 | N | 45.305, 46.495, 135.305, 136.495 | 8:blk2+other 10:blk1+other 12:blk2+other | 0.050 |
| B051 | 4.6924914 | 7/10/0 | -41.68×3, -43.325×2, -41.323×2 | 4.4e-02 / 7.5e-03 | 2.1e-02 | N | 48.295, 136.675, 138.295, 138.332 | 9:blk1+other 9:other 10:blk2+other | 0.289 |
| B052 | 4.6926452 | 7/10/0 | -34.229×2, 41.481×2, 41.749×2 | 4.2e-02 / 5.4e-03 | 1.4e-02 | N | 44.163, 131.749, 133.127, 134.163 | 9:blk2+other 9:blk1+other 10:blk1+other | 0.200 |
| B053 | 4.6927593 | 8/9/0 | -44.32×6, 42.965×2, 23.469×1 | 3.3e-02 / 5.4e-06 | 0 | B | 45.68, 135.68 | 8:blk2 9:blk1+other 9:blk1+other | 0.126 |
| B054 | 4.6929558 | 8/9/0 | -43.862×4, -35.593×2, 43.28×2 | 4.6e-02 / 1.2e-05 | 5.9e-03 | n | 46.138, 54.407, 151.969 | 9:blk1+other 10:blk2+other 10:blk1+other | 0.264 |
| B055 | 4.6931127 | 9/8/0 | -45×3, -35.127×2, -28.492×1 | 3.3e-02 / 3.1e-02 | 1.0e-02 | N | 45, 54.873, 151.508 | 9:blk1+other 10:blk2+other 10:blk1+other | 0.270 |
| B056 | 4.6931206 | 8/9/0 | -45×3, -35.126×2, 43.48×2 | 4.5e-02 / 3.3e-06 | 1.0e-02 | n | 45, 54.874, 151.502 | 8:blk1+other 9:blk1+other 10:blk2+other | 0.003 |
| B057 | 4.6931543 | 10/7/0 | -44.802×3, 44.541×3, 43.88×1 | 5.5e-03 / 5.5e-03 | 2.0e-05 | n | 44.541, 45.198, 134.541, 135.198 | 8:blk1+other 10:blk1+other 13:blk2+other | 0.252 |
| B058 | 4.6933199 | 8/9/0 | -39.05×2, 38.149×2, 39.341×2 | 4.4e-02 / 0 | 9.1e-03 | S | 87.880 | 9:other 9:other 10:blk1+other | 0.719 |
| B059 | 4.6933219 | 8/9/0 | -39.134×2, 38.059×2, 39.325×2 | 4.4e-02 / 1.2e-06 | 1.1e-02 | n | 38.059, 44.364, 50.866, 128.059, 129.325, 134.364, 140.866 | 9:other 9:other 10:blk1+other | 0.718 |
| B060 | 4.6933269 | 8/9/0 | 39.323×3, -39.121×2, 38.066×2 | 4.6e-02 / 3.0e-04 | 9.8e-03 | N | 38.066, 50.879, 128.066, 130.832, 140.879 | 9:blk1+other 11:other 12:other | 0.723 |
| B061 | 4.6933283 | 8/9/0 | 39.308×3, -39.195×2, 37.984×2 | 4.6e-02 / 2.9e-04 | 1.1e-02 | N | 37.984, 39.308, 44.372, 50.805, 127.984, 129.308, 134.372 | 9:blk1+other 9:blk1+other 12:blk2+other | 0.722 |
| B062 | 4.6939889 | 9/8/0 | 45×4, -43.356×2, 43.356×2 | 7.3e-02 / 7.3e-02 | 7.3e-02 | N | 135 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.101 |
| B063 | 4.6944080 | 8/9/0 | -43.634×6, -32.181×1, 32.917×1 | 4.5e-02 / 0 | 4.0e-03 | S | 136.366 | 6:blk1 10:blk1+other 10:blk1+other | 0.122 |
| B064 | 4.6944989 | 8/9/0 | 44.648×4, -41.728×2, -36.098×1 | 3.8e-02 / 1.0e-02 | 3.5e-04 | N | 44.648, 55.251, 134.648, 149.535 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.219 |
| B065 | 4.6945529 | 8/9/0 | -43.618×7, 33.912×1, 34.277×1 | 4.9e-02 / 0 | 4.0e-03 | S | 136.382 | 6:blk1 10:blk1+other 11:blk2+other | 0.113 |
| B066 | 4.6946104 | 8/9/0 | -43.653×4, -43.819×2, 34.282×2 | 5.0e-02 / 1.8e-02 | 4.0e-03 | N | 34.282, 46.347, 124.282, 136.347 | 10:blk1+other 10:blk1+other 12:blk2+other | 0.237 |
| B067 | 4.6948194 | 7/10/0 | 39.077×3, -41.129×2, 35.663×2 | 4.1e-02 / 0 | 9.2e-04 | S | 178.021 | 9:blk1+other 9:blk1+other 9:blk1+other | 0.065 |
| B068 | 4.6950132 | 7/10/0 | 44.634×4, -41.608×2, -34.708×2 | 3.8e-02 / 2.0e-06 | 6.1e-04 | n | 44.634, 55.292, 134.634, 149.652 | 9:blk1+other 9:blk1+other 9:other | 0.232 |
| B069 | 4.6962299 | 8/9/0 | 45×4, 43.202×2, -34.634×1 | 3.3e-02 / 2.1e-02 | 4.3e-03 | N | 45, 55.366, 135, 145.366 | 8:blk1+other 9:blk1+other 10:blk1+other | 0.103 |
| B070 | 4.6962530 | 8/9/0 | -44.514×4, -43.396×1, -41.173×1 | 6.0e-02 / 0 | 7.9e-03 | S | 45.486 | 6:blk1 10:blk2+other 10:blk2+other | 0.040 |
| B071 | 4.6964119 | 8/9/0 | -43.205×3, -45×2, 45×2 | 3.3e-02 / 3.3e-02 | 4.3e-03 | N | 34.604, 45, 124.604, 135 | 8:other 9:blk2+other 10:other | 0.104 |
| B072 | 4.6964689 | 7/10/0 | 44.11×4, -34.303×2, 43.295×2 | 4.2e-02 / 0 | 6.9e-02 | S | 1.920 | 9:blk1+other 9:other 9:blk1+other | 0.290 |
| B073 | 4.6965649 | 10/6/1 | 43.33×5, 19.425×1, 37.781×1 | 2.4e-02 / 2.4e-02 | 0 | B | 43.33, 133.33 | 8:blk2 9:blk2+other 9:blk2 | 0.597 |
| B074 | 4.6966869 | 7/10/0 | 44.124×4, 43.278×3, -34.275×2 | 4.2e-02 / 4.8e-06 | 2.5e-02 | n | 44.127, 55.725, 145.725, 146.375 | 9:blk1+other 9:blk1+other 10:other | 0.026 |
| B075 | 4.6971102 | 9/8/0 | 41.565×5, -35.557×2, 37.025×1 | 1.1e-02 / 1.1e-02 | 6.9e-03 | N | 37.025, 41.565, 127.025, 131.565 | 12:blk2+other 12:blk2+other 12:blk2+other | 0.098 |
| B076 | 4.6972467 | 7/10/0 | -42.212×3, -44.347×2, 39.316×2 | 5.0e-02 / 4.2e-06 | 7.4e-03 | n | 45.653, 134.223, 135.653 | 9:blk2+other 9:other 9:other | 0.132 |
| B077 | 4.6975825 | 9/8/0 | -45×3, 35.024×2, 45×2 | 7.9e-02 / 2.6e-02 | 8.0e-03 | N | 35.024, 45, 89.925, 125.024, 135 | 10:blk2+other 12:blk2+other | 0.046 |
| B078 | 4.6977652 | 9/8/0 | 38.066×5, -39.471×2, 38.975×1 | 0 / 0 | 0 | S | 128.065 | 6:blk1 8:blk2+other 10:blk2+other | 0.063 |
| B079 | 4.6984531 | 8/9/0 | 38.014×6, -40.03×3 | 0 / 0 | 0 | S | 128.014 | 6:blk1 10:blk2+other 10:blk2+other | 0.010 |
| B080 | 4.6985659 | 7/10/0 | 41.971×6, -43.578×2, 34.852×1 | 4.4e-02 / 8.2e-03 | 1.4e-02 | N | 41.971, 46.422, 136.422 | 8:blk2+other 10:blk2+other 12:blk2+other | 0.208 |
| B081 | 4.6985759 | 9/8/0 | 39.258×4, -42.459×2, -44.581×1 | 6.6e-02 / 1.0e-02 | 8.2e-03 | N | 37.792, 47.541, 127.792, 135.419, 137.541 | 12:blk1+other 12:blk2+other 12:blk1+other | 0.332 |
| B082 | 4.6986166 | 8/9/0 | -38.002×7, -44.236×1, -24.808×1 | 0 / 0 | 0 | S | 141.998 | 6:blk1 12:blk2+other 12:blk2+other | 0.036 |
| B083 | 4.6987540 | 9/8/0 | 39.265×3, -44.867×2, -42.513×2 | 4.4e-02 / 1.5e-02 | 9.5e-03 | N | 35.533, 45.133, 47.487, 125.533, 135.133, 137.487 | 12:blk1+other 12:blk2+other 13:blk1+other | 0.353 |
| B084 | 4.6998334 | 7/10/0 | 42.505×6, -43.046×3, 34.295×1 | 5.0e-02 / 2.7e-03 | 2.5e-02 | N | 1.795, 34.295, 42.505, 46.954, 91.795, 132.505, 136.954 | 8:blk2+other 10:blk2+other 12:blk2+other | 0.278 |

## 6. Consequences for chain forcing (strand B) - assessment

- **For E1 and Burns the chain is real and exact**, and it is the *unique* smallest translational structure (6 squares).
  But in the torque-balanced stress it carries only 12 % (E1) / 9.5 % (Burns) of the virtual work: the pocket structures
  (10 resp. 8 squares) carry the rest. "Chain + MAX-TILT" is consistent with this: the chain gives the steep side of the V,
  the pocket the shallow side; alpha = 0.123 is the float image of the slope ratio.
- **The straight chain is not the universal mechanism** even near U: of the 6 lowest levels (U, Burns, L3, M2, Cantrell,
  4.681690) only U and Burns are straight-chain-tight; M2 and 4.681690 are forked chains (2 corner turns), L3 and Cantrell
  are coupled networks with best layered slack 0.010 and 0.026. Below 4.70 only 19/86 basins are straight-tight.
- Every basin that is not straight-tight lies at least 0.0030 above U (L3 is the lowest). So a diagonal-chain lemma plus a
  pocket inequality remains a sensible *local* tool (E1/Burns word); global chain forcing would need the grammars S, B, G and a
  description of the coupled networks N (37 of 86 basins, including L3 and Cantrell), whose minimal objects have 9-12 squares.
- **Corner turns versus off-corner turns.** Off-corner turns (exact mixing at every square, grammar C4) make the notion
  approach the fixed-angle LP, which is tight at every KKT point (Section 2). The useful distinction is corner turns (both
  incoming chains wedge the turning square at one common point: a one-point transfer, still a projection argument) versus
  off-corner turns (the turning square is pinned by contacts at two different places and acts as a rigid 2D body).
  (The first clamped float attempt, `src/multichain_clamped_unused.py`, was unstable and is not used.)
- **C4 test (done):** with off-corner turns (`src/run_c4.py`, `out/c4.json`) the chain is tight for 84 of 86 basins below
  4.70, including L3, Cantrell and 4.693989 (exceptions: 4.688090, whose stress needs vertex-vertex disjunctions, slack
  0.041; 4.698576, slack 0.0035; 8 runs hit the sweep cap while already tight). So "there is a tight chain" becomes
  almost automatic once turns may happen anywhere on a square; the classes S/B/G versus N measure whether L is fixed by
  chains that change direction only at one-point corner wedges, or whether some square must act as a 2D-pinned rigid body
  (off-corner turn). For chain forcing: the N networks need an argument that pins a square in two directions (a small 2D
  sub-problem), not just 1D projection chains.

## 7. Caveats and open items

- All census numbers are FLOAT (HiGHS LPs/MILPs, numba DPs in double precision, contact and separation tolerance 1e-7).
  Class boundaries at 1e-6/1e-4 are conventions; near-tight slacks 1e-6..2e-5 (class n) may be genuine tiny gaps.
- The catalogue is biased (E1-seeded / symmetric searches, 46 of 96 low basins from cons-sym); the census inherits this.
  The arch-structural cross-check added one level (4.682461); no search for new basins was done.
- Chain grammars C1-C3 are sufficient conditions for "tight"; a class-N basin may have a tight chain of a richer grammar.
  The fixed-angle LP structures (always tight) are the ground truth, and they are listed per basin in census.json.
- Burns: interval-certified to 1e-69 but not exact (Section 4.2). E1: exact.
- One basin above 4.70 (B145, 4.7226) raised an exception after the pocket decomposition in pass 1; its chain data (pass 2)
  are complete. Three basins below 4.70 (B024, B029, B041) needed both vertex-vertex disjuncts in the stress LP.
- Minimal-support enumeration is by square sets; row-level minimal stresses inside one square set are not enumerated.

## 8. Files (all under `phase1/B/b2-chain-census/`, SHA-256 in `MANIFEST.json`)

- `census.json`: one record per item (E1exact, BurnsF2, 191 basins, X000): slacks of C1/C2/C3, chain sequences, class, stress
  cores, all square-minimal translational structures (directions, turning squares), full minimal supports, pocket
  decompositions (alpha, pocket squares, their minimal structures).
- `out/census_table.txt` (all rows), `out/table_below_4p70.md` (86 rows, included above), `out/exact_e1_chain.log`,
  `out/check_e1_structures.log`, `out/burns_hp_pins.json|log`, `out/burns_hp_angles.log`, `out/tolcheck.json`,
  `out/mechanisms.svg|png` (figure), `out/c4.json` (C4 slacks).
- Raw: `out/census_raw_w0.jsonl`, `out/census_raw_w1.jsonl` (pass 1), `out/chains2.jsonl` (pass 2),
  `out/archcheck_w0.jsonl`, `out/archcheck_w1.jsonl` (re-polished arch-structural rows), `out/census_extra.jsonl`,
  `out/chains2_extra.jsonl` (X000).
- Code: `src/cclib.py` (rows, polytopes, MILP, C1/C2), `src/multichain.py` (C3), `src/run_census.py`, `src/run_chains2.py`,
  `src/archcheck.py`, `src/run_extra.py`, `src/aggregate.py`, `src/tolcheck.py`, `src/multichain_exact.py` (C4), `src/run_c4.py`, `src/showstruct.py` (force graphs of the
  minimal structures, used for the L3/M2/Cantrell/4.693989 descriptions), `src/exact_e1_chain.py`, `src/check_e1_structures.py`,
  `src/burns_hp.py`, `src/figure.py`, `src/e1_copy.py` (copy of probe-local-e1/e1.py).
- Reproduce: `python src/run_census.py out/census_raw_w0.jsonl 0 2 4.75` (and worker 1); `python src/run_chains2.py
  out/chains2.jsonl`; `python src/archcheck.py out/archcheck_w0.jsonl 0 2` (and 1); `python src/run_extra.py`;
  `python src/aggregate.py`; `python src/exact_e1_chain.py` (exit 0); `python src/burns_hp.py pins` (exit 0).
