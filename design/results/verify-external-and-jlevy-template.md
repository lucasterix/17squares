# Result: verify-external-and-jlevy-template

## label
verify-external

## what_was_done
Everything was read-only. I made no changes to the lucasterix repo; I only read claims.json and the SOLUTION tex in place.

**Sources read.** Primary sources were fetched through the GitHub API (gh api, raw contents, commits, releases, Actions runs, PRs, trees) and WebFetch/WebSearch. Documents read from jlevy/squares (main at db3f5f31, 2026-09-25, plus open PR #235 branch claude/n17-guzhou-r052-intake):
- SYNOPSIS.md: the "n = 11, End to End" and "Cell Decomposition" sections
- packing/cases/trump11/isolation-theorem.md (BC-240)
- the fixed_angle_tree.py docstring
- exp-231, exp-232, exp-234
- the reviews rung0-certificate-contract (09-23), rung0-closed-tree (09-24), bc241-closure (09-24) and n17-guzhou-r052 (09-25, PR branch)
- explorations X-045, X-046, X-047
- session-158
- frontier/n-017.md, n-011.md, RESULTS.md (T-035/T-036 rows) and CERTIFICATE-REACH.md
- the atlas translation-escape screen
- the PR #235 body and plan-2026-09-25-after-r052-planning.md

Other sources:
- **Guzhou0806/n17-square-packing:** commit log, README, R042/R043/R050 READMEs, verification/R052.json.
- **Kleddamag/17-squares-certified-bound:** repo metadata, commit, tag, release, verify_upper.py.
- **DRMacIver/square-packing-research:** fetched all 117 .lean files (85,027 lines), grepped them for sorry/admit/axiom, read Core.lean, Basic.lean, Reciprocal/Proof.lean and LEAN-CHECK.md, and checked the Actions runs.
- **Burns:** blog post via WebFetch; coordinates JSON via jlevy's retained copy.
- **Other repos:** ahyangyi/17squares, Mira-acc/17squares, franciscouzo, griffcass, evand, tokoharu (READMEs and trees).
- **Searches:** Kingbird catalogue page, Manifold market, arXiv API query, GitHub repo/code search, web searches.

**Computations** (pure Python 3.14 with Fraction/Decimal; numpy and scipy are not installed; each run took seconds):
- rational values of all claimed bounds and the R052 surplus
- independent check of Burns' JSON: separating-axis overlap test, and the quintic root bisected to 50 digits
- transfer-strip and tube widths from f(θ) ≥ f(α)/(cos δ + sin δ)
- the wall-count bound for n=17
- extrapolation of rung-0 cell-tree cost from n=11 to n=17

**Scratch files:** /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/verify-external/. They hold SYNOPSIS.md, isolation-theorem.md, exp-23x md files, the review md files, X-04x md files, plan-after-r052.md, rev-r052.md, burns-alt.json, tes.json, the maciver/*.lean copies and tree.txt.

Total wall time was about 1 hour, mostly network. No heavy CPU was used.

## findings
- (A1) VERIFIED: Guzhou0806/n17-square-packing commit 3bf1095c68 (2026-09-25T05:07:19Z) publishes R052: s(17) > 231001/50000 = 4.62002. Its data: 15,721 angle intervals, 18,585 points, 4,504 threshold groups (4,080 2-of-3 and 424 3-of-5), surplus 17*999426274093 - 16990246659579 = 2. I recomputed the surplus.
- (A1) VERIFIED: R042 is at commit b1e060ea39 (2026-09-23T10:46:41Z): s(17) > 115325/24963 = 4.6198373593. Also R043 = 461300/99851 = 4.6198836 (2026-09-23T15:57Z) and R050 = 4613000/998509 = 4.6198883 (2026-09-24T19:19Z).
- (A1) UPDATE to the assessment: R052 is no longer unreplayed. jlevy/squares PR #235 (opened 2026-09-25T09:53Z, still open and unmerged at 10:54Z) retained R052 and ran all four replay modes: Python full sweep 904 s and Node/BigInt 674 s, about 26 CPU-min, with both ledgers reproduced exactly. A Fable-max review found no defect, and R052 is rated V4/C3. It is not C4: both sweeps are one event-cell method and jlevy's native engine refused it at its memory ceilings. The 'Kleddamag unpublished 4.62001' remains hearsay.
- (A2) VERIFIED: Kleddamag/17-squares-certified-bound was created 2026-09-21T13:16:39Z. Commit a499e2c was made at 13:15:37Z and release v1.0.0 published at 13:18:55Z, claiming s(17) > 461300/99853 = 4.6197910929. jlevy's review review-2026-09-21-n17-kleddamag-461300-99853.md was committed 2026-09-21T18:30:37Z (commit 8163b6b; follow-ups 18:37Z and 18:49Z). It records a full two-checker replay that reproduced RESULT.json byte for byte, no blocking defect, and V4/C3. Kleddamag has not pushed since 09-21.
- (A3) VERIFIED at source level: DRMacIver/square-packing-research (created 2026-08-08, last push 2026-08-10T13:30Z; Lean build CI success at 9e2cd597). CenterAreaLemma/Reciprocal/Proof.lean states center_area_lemma_reciprocal: for three UnitSquare with PairwiseInteriorDisjoint interiors and NonObtuseTriangle centres, triangleArea >= 1/2. The definitions in Core.lean are faithful: closed unit square by orthonormal normals, disjoint interiors, the three squared-side inequalities, and the shoelace area. The 117 .lean files (85,027 lines) contain no 'sorry', 'admit' or axiom declarations. I did not rebuild the Lean project, and CI success alone would not exclude sorry warnings.
- (A3) VERIFIED implication: the repo's TRIANGLE-AREA part 1 says three disjoint unit squares with pairwise centre distances <= sqrt2 have centre-triangle area >= 1/2. This follows in one line: centre distance >= 1 is itself formalized in MacIver's repo as disjoint_unit_squares_center_distance_ge_one, so every side lies in [1, sqrt2] and c^2 <= 2 <= a^2+b^2 (non-obtuse). The counting corollary n <= (L-1)^2 + b/2 + 1 is an extra elementary Euler/Pick step under the repo's triangulation hypothesis. MacIver's equality case (paper Prop 9.1) is not formalized.
- (A4) VERIFIED: Burns' post (dated 'August 5, 2026 · Sam Burns') reports side 4.677648294965133 with 11 axis-parallel squares and 6 at 39.63188°. My independent check of the coordinates JSON: all corners in [0,W]^2 with min 0 and max exactly W. The minimum pair gap is -1.8e-15 (float noise), with 25 pairs within 1e-6. q = sin(theta) = 0.63785262957341214549 is a root of 5q^5+5q^4+3q^3-3q^2-3q+1, which gives theta = 39.631881227553 deg. W = 4+2/q-1/q^2 = 4.67764829496513302001, satisfying W^5-11W^4+41W^3-37W^2-81W+19 = 0 to 1e-46. W - U = 0.00211820136058207. The side is degree 5, while E1's is degree 18.
- (A5) VERIFIED as far as searchable: no public claim of s17 = U and no packing below U as of 2026-09-25. Sources checked: Kingbird page (still Bidwell 1998, 4.67553009360455; the Sep-2026 improvements concern other n); jlevy's R052 fact-check table of 2026-09-25; Guzhou R052 README ('no claim of ... optimality'); Kleddamag ('exact minimum remains open'); Mira ('No global proof of Bidwell optimality is claimed'); Manifold market open at 41% YES; arXiv API (no s(17) paper); GitHub repo and code search. One unchecked item: a Medium popular article, which returned HTTP 403.
- (B) VERIFIED, jlevy n=11 decomposition as of 2026-09-24/25. The bracket is 31/8 < s(11) <= U = 3.877083590..., a gap of 0.0020836 (0.054% of U). The plan has four layers.
- (B) Layer 1, counting: Kleddamag's 31/8 certificate, V4/C4. No counting certificate can reach U; Kleddamag's certificate has core collar 3.26e-9, so it has no headroom.
- (B) Layer 2, local theorem: BC-240, discussed in the next findings.
- (B) Layer 3, the ladder of restricted-orientation families. Rung 0 is six axis squares plus five at Trump's tilt within 1e-6 in half-tangent, now DONE. Rung 1 (H-112) is 6+5 at any common tilt. Rung 2 is axis plus one angle at every multiplicity. Rung 3 (H-113) is two orientations. Rung 4 is three orientations and is the first to meet the far region.
- (B) Layer 4, the far region: the rest of the 11-dimensional angle space. It is UNPRICED; it depends on the unmeasured constants c and V(eps) (H-239).
- (B) Other n=11 ingredients: the cutoff composition theorem and the finiteness of local-minimum values (X-045, semialgebraic), and 'at most 3 squares per wall' on [31/8, U].
- (B) Far-region exclusions actually available at n=11: only Stromquist's Theorem 3 (0/45 deg profile, side >= 3.885618 = U+0.008534) and free transfer strips from f(theta) >= f(alpha)/(cos d + sin d). The strips are all squares within 1.8465 deg of the axes, and within 0.1263 deg of the 0/45 pattern. Proposed but unwritten: angle-profile counting certificates (idea 239, H-a), a two-class parent-core certificate closing one rung-1 box at 20 deg (BC-389, planned 09-25), and a coarse rotational-core search. X-046 prices a settlement by search at 'between a week and never'.
- (B) VERIFIED, BC-240 local theorem, statement and constants. Chart: anchored and labelled, 33 coordinates (x, y, theta per square), side fixed at U, sup norm. Clause 1: any labelled packing in [0,U]^2 within rho of z* equals z*. Clause 2: side s' <= U within rho forces s' = U. Clause 3: sigma >= -C||v||^2. Constants: rho_row = 808514697/2e11 = 0.0040426, rho_uniform = 0.0023089, C_row = 12.873, K = 4972105219/5e8 = 9.944. Caps: box 1/64, inactive-feature gap 0.0058755, symmetry 1/16.
- (B) VERIFIED, BC-240 method. Exact witness in Q(u), degree 8. Active set: 20 wall rows plus 22 pair rows, a 42x33 matrix; 512 raw branches collapse to 128 derivative-distinct. Every branch has an exact positive stress lambda_b with A_b^T lambda_b = 0 and rank 33, so all cones are zero (exp-013). Modulus: kappa_b = min over ||w||=1 of max_j -(A_b w)_j, computed by 66 face LPs per branch, 8,448 per pass, with float proposals and exact rational decisions; min kappa is 0.011480 (uniform) and 0.0040426 (row-weighted). rho = min(2kappa/K, caps). Hessian sign conditions are never used, which avoids the SOSC obstruction noted in the repo's SOLUTION.tex.
- (B) VERIFIED, BC-240 cost and certification. Radius generator 350-475 s, capture_radius 446-510 s, tangent replay 11 s. BC-241 source-distinct checker (37 s, 3 falsifying mutations refused); closure review BC-382 on 2026-09-24. Residuals: no retained per-face witnesses, a single-source gap cap, and no --replay mode. The BC-240 launch timestamp was 2026-09-06T03:31Z.
- (B) VERIFIED, T-035/T-036, registered 2026-09-24T20:36Z (commit 8ff67a2). The instrument (fixed_angle_tree.py):
- Tilted squares are replaced by an inscribed rational square core that is valid over the angle window.
- The side is minimized by an LP per partial separating-axis assignment.
- Branching is on the most-overlapped pair, with strong branching over 6.
- Symmetry rows handle the quarter-turn centroid quadrant and within-class order (Z/4 x S6 x S5).
- Leaves carry an exact rational dual bound > U_hi, an exact Farkas certificate, or a Trump-degenerate enclosure within rho, which is closed by BC-240 clause 1.
- An independent reader verifies the tree.
- (B) VERIFIED, T-035/T-036 size and cost. 1.70e8 nodes, 8.6e8 float LP solves and 139,441,005 records: 119,556,859 leaf certificates (21.8M dual-bound, 97.7M Farkas), 19.9M branch nodes and 3 Trump-degenerate leaves. Smallest certified margin 6.04e-10; enclosure reach 2.93e-5, far inside rho. The tree is 7.8 GB. Four producer runs took 38,177 s of wall on 8-10 workers; I COMPUTED about 98 core-hours from those walls. The reader took 2,414 s on 10 workers. The result was about 1000-10^4x X-046's estimate. Ratings: T-035 V4/C5, T-036 V3/C2.
- (B) VERIFIED, rung-1 pricing (exp-234, 2026-09-24). 18 boxes (6 to 43.5 deg, widths 1e-4 to 1e-2) at a cap of 150k nodes per subtree: none closed. Each box stopped with about 2/3 of its measure closed after 3.5-4.0M nodes, with no trend in width or tilt, so the cost lies in the fixed-angle centre enumeration.
- (B) VERIFIED, jlevy's own statement of what is missing (PR #235 plan, 09-25). The separating-axis LP 'ignores every unbranched pair': leaves sit at depth 19-21 of 55 pairs, and the best LP value is within 1e-6 of target at every expanded node. So a useful per-node bound 'must price all pairs at once, which is a counting bound'. BC-384 narrows to parametric-in-tilt certificates or per-square counting; second-order dual bounds, the descent filter, symmetry reduction and warm starts are retired. Idea 246 (a second-order-exact larger ball) would save only about 3 refinement levels per side. No dimension-reduction lemma exists; H-121 (angle merging) is 'the conjecture restated'.
- (B) VERIFIED, n=17 status in jlevy's plan (09-25). R052 is saturated: 14,986 of 15,721 rows lie within relative 1e-3 of Gamma, and reweighting can buy at most about +0.0014.
- (B) CONJECTURE (unreviewed jlevy lemma, BC-387; I checked the argument and believe it is correct): if 34 unit squares with a triangle-free overlap graph fit in [0,S]^2, then no point or capacity-one-threshold certificate proves s17 > S. Two superimposed copies of E1 give such a family at U, so the counting ceiling lies in (4.62002, U]. A first-party n=17 producer is deferred unless that ceiling is >= 4.64.
- (B) VERIFIED: nobody has started a local-optimality or isolation certificate for Bidwell's E1.
- jlevy's n-017.md says 'the complete packing has not yet been independently verified here'. Its atlas screen on Kingbird's coordinates marks E1 NOT rigid, with 2 movable squares: one translates 0.0715 along (-1,1)/sqrt2, and one tilted square slides 0.0712 along its own edge direction (0.6402, -0.7682).
- Kleddamag has only an exact rational upper-packing check at side 4675530093604551/10^15 (verify_upper.py).
- Guzhou, Mira, ahyangyi, Fort and Burns work only on lower bounds or constructions. Squarl's 'isolation' is ML terminology.
- The only local certificate known is the private lucasterix repo's archived LOC, with radius 6e-6.
- COMPUTED (exact, elementary): n=17 wall lemma. Two squares touching one wall have along-wall centre separation >= eta = (1/2)sqrt(1+2sqrt2) = 0.97832. Five squares on one wall would need side >= 1+4eta = 4.913 > U, so at most 4 squares touch any wall at L <= U. E1 is tight: 4 squares on the left wall.
- COMPUTED (float, matches jlevy's n=11 1.8465 deg): n=17 free axis strip. If all 17 tilts lie within 4.1284 deg (0.072055 rad) of a common frame, side >= 5/(cos d + sin d) >= U. This is subsumed by the repo's k <= 2 exclusion. Tube widths from competitor margins: Burns' 11+6 basin (U+0.002118) gives only 0.0260 deg; Cantrell's 4.68012531 gives 0.0563 deg. The n=11 analogue, from Stromquist's U+0.008534, is 0.1263 deg: 5x wider.
- COMPUTED (float): relative counting gap. At n=11 it is (U - LB)/U = 0.054%; at n=17 it is 0.0555/4.6755 = 1.19%, about 22x larger. At n=11 the nearest other minimum is U+0.0085 (+0.0096 and +0.0172 by census). At n=17 the near-U landscape is crowded: U+0.0021 (Burns), U+0.0046 (Cantrell), and others up to about U+0.0065.
- CONJECTURE/extrapolation: rung-0 cost at n=17 for F_{10,6,1} at E1's angles (t0, w0 within 1e-6), using jlevy's own per-square factor 6-7, is 1.7e8 x 6^6..7^6 = 7.9e12..2.0e13 nodes. Using the n=5 to n=11 ratio of 9.5 per square it is about 1.3e14. That means 136 pairs versus 55 and 35 LP variables versus 23. At n=11 throughput (about 1.7e6 nodes per core-hour) this is roughly 5e6 to 1e8 core-hours: infeasible without a counting-type per-node bound.

## implications_for_proof
- The jlevy n=11 architecture is the only worked template. It has four parts:
- a counting lower bound;
- an exact local isolation theorem, which is the terminal leaf;
- exact cell-tree theorems for restricted orientation families, closed by dual or Farkas leaves plus a capture leaf;
- far-region profile theorems.
Even at n=11 it has closed only rung 0 ('Trump optimal at its own angle'). Rung 1 and the far region are open and unpriced. A solo n=17 proof must expect every layer to be harder.
- What transfers directly, with no n-specific content:
- the cell-decomposition theorem: fixed angles plus separating-axis choices give an LP;
- the rotational/inscribed core relaxation with exact rational half-tangent geometry;
- exact rational leaf certificates checked from float proposals, with an independent reader;
- the symmetry rows: Z/4 quadrant plus within-class order, which for E1 become Z/4 x S10 x S6;
- the cutoff composition theorem and the finiteness of local-minimum values;
- the angular transfer inequality, with its free strips and tubes;
- the incircle wall lemma: at most 4 squares per wall at n=17.
- BC-240 does NOT transfer verbatim. Trump is fully rigid: all 128 branch cones are zero, rank 33, no rattlers. E1 has rattler 9, sliders 4 and 13, and an infinitesimal motion of square 2 (SOLUTION.tex: squares 2, 4, 9 and 13 admit infinitesimal motion); jlevy's screen also finds 2 finite slides. So clause 1 (fixed-side isolation) is FALSE for E1 in the full 51-coordinate chart. The E1 local theorem must be stated on a quotient: rigid-part coordinates only, rattler dropped, and sliders replaced by strut or point-to-face constraints. It must be proved there by the same zero-cone, face-LP modulus and second-order remainder chain. If the quotient critical cone is still nonzero (the assessment reports {+x slide of square 2}), first-order sharpness fails. A genuinely second-order argument is then needed, the analogue of jlevy's unbuilt idea 246.
- The E1 local theorem itself is computationally cheap once formulated. It has about 512 derivative-distinct branches and about 45-48 quotient coordinates, so about 45-50k face LPs per pass, perhaps an hour of CPU, in exact arithmetic over the degree-18 field K, where the repo already replays certificates in seconds. This should be done first. Its radius (expected order 1e-3 if the repo's sharpness of about 0.0135 and K of about 10 hold; this is a conjecture) sets the terminal-leaf size for everything else.
- The 'optimal at its own angle' analogue (T-036 for F_{10,6,1} with (t, w) frozen) is out of reach with jlevy's relaxation: extrapolated at 1e13-1e14 nodes. jlevy concluded independently (09-25) that per-node bounds must be counting bounds that price all pairs at once. So n=17 needs class-conditioned or parent-core counting certificates inside cells, the hybrid of R052 machinery and cell trees. It should not attempt a straight port.
- The far region at n=17 is far larger than at n=11 in relative terms. Counting stops 1.19% below U, versus 0.054% at n=11, so any angle-profile certificate must gain about 0.0555 in side per excluded class. The near-U landscape is crowded: Burns U+0.0021 with a transfer tube of only 0.026 deg, and Cantrell U+0.0046. The repo's k-class exclusions are genuine far-region profile theorems of exactly the kind jlevy lacks, but they reach only low-tilt classes.
- Use jlevy's capacity-one ceiling lemma (unreviewed) to price the counting route cheaply. Search for triangle-free overlap families of 34 unit squares at 4.63 to 4.65. If such a family exists at S, no point or capacity-one certificate can pass S, which bounds how much of [4.62, U] counting can ever remove. This complements the repo's point-weight ceiling of 4.65625.
- Treat R052 (4.62002) as the external counting input. It was replayed at V4/C3 by jlevy on 2026-09-25, on an unmerged PR. Do not spend effort pushing counting: R052 is saturated, with at most +0.0014 from reweighting.

## proposed_lemmas
- {"name": "WALL4-17", "statement": "For every packing of 17 unit squares in [0,L]^2 with L < 1 + 2*sqrt(1+2*sqrt2) (about 4.913), in particular for L <= U, at most 4 squares touch any one wall (vertex contacts included).", "evidence": "An elementary computation: eta = (1/2)sqrt(1+2sqrt2) = 0.97832, 1+4eta = 4.9133 > U. It is the n=17 analogue of jlevy X-045's n=11 'at most three per wall'. E1 attains 4 on the left wall (squares 1, 2, 6, 15).", "proof_idea": "A square touching a wall has its centre at distance in [1/2, sqrt2/2] from that wall. Incircles of radius 1/2 are disjoint, so centre distance is >= 1. The along-wall separation is then >= sqrt(1-(sqrt2/2-1/2)^2) = eta. Five squares need an along-wall extent of 4eta + 1 > L.", "difficulty": "easy"}
- {"name": "AXIS-STRIP-17", "statement": "If every square's orientation mod pi/2 is within d of a common frame angle, with cos d + sin d <= 5/U (d <= 0.072055 rad = 4.1284 deg), then the side is >= U, strictly unless d is at equality.", "evidence": "The jlevy/X-045 angular transfer inequality f(theta) >= f(alpha)/(cos d + sin d), together with s_axis(17) = 5 (at most 16 axis-parallel unit squares fit at L < 5). My float computation reproduces jlevy's n=11 value of 1.8465 deg with the same formula.", "proof_idea": "Rotate the whole configuration to the frame. Each square contains the axis-parallel square of side 1/(cos d + sin d) concentric with it. Rescale, and apply the grid bound 5.", "difficulty": "easy (subsumed by the repo's k<=2 exclusion, but useful as a machine-checkable tube primitive)"}
- {"name": "CAP1-CEILING (jlevy BC-387, unreviewed)", "statement": "If N = 34 unit squares (arbitrary angles) fit in [0,S]^2 so that no three of them pairwise overlap (a triangle-free overlap graph), then no certificate using point atoms and capacity-one threshold atoms (2-of-3, 3-of-5) with strict inner cores proves s(17) > S.", "evidence": "Stated in jlevy's plan-2026-09-25-after-r052-planning.md on the PR #235 branch. I re-derived the argument. Two copies of E1 give such a family at U, and R052 refutes one at 4.62002.", "proof_idea": "Cores triggering the same capacity-one atom pairwise share a site, so they pairwise overlap. In a triangle-free family each atom is therefore triggered by at most 2 squares. Summing charges gives N*Gamma <= 2M < 34*Gamma.", "difficulty": "easy to prove; the pricing search for families at 4.63 to 4.65 is a moderate computation"}
- {"name": "E1-QUOTIENT-ISOLATION (target, BC-240 analogue)", "statement": "Let R be E1's rigid subassembly, all squares except rattler 9 and sliders 4 and 13, with sliders encoded as strut or point-to-face distance constraints between their neighbours. There is an explicit rho > 0 such that every 17-square packing at side <= U whose R-coordinates (anchored, labelled, sup norm) lie within rho of E1's has side exactly U and coincides with E1 on R.", "evidence": "The template is BC-240, whose method is fully documented. Repo assessment inputs (not re-verified by me): 8192 raw / 512 distinct branches, 43 positive multipliers on 62 rows, and after strut elimination a critical cone of {+x slide of square 2} with sharpness about 0.0135. SOLUTION.tex rem:sliders confirms that squares 2, 4, 9 and 13 have infinitesimal motions. jlevy's screen confirms E1 is not rigid.", "proof_idea": "Enumerate the active branches exactly in K. Find a positive stress and full rank on the quotient, or else resolve the residual one-sided slide of square 2 by its coupling with rattler 9's hole. Compute the modulus by face LPs, with exact vertex checks. Bound the second-order remainder per row on a box. Take rho = min(kappa^row, gap cap, box cap). Add a source-distinct checker and mutation controls, as BC-241 does.", "difficulty": "moderate-to-hard (formulation for the non-rigid squares is the real work; the computation is about 1 CPU-hour)"}
- {"name": "TUBE-17", "statement": "If an exact cell-tree theorem shows side >= U + mu on a fixed orientation pattern Theta (a closed box with margin mu > 0), then every packing whose orientations lie within d of Theta, with cos d + sin d <= 1 + mu/U, has side >= U. For Burns' 11+6 family at its own angle (mu = 0.002118) this gives d = 0.02596 deg.", "evidence": "X-046's tube statement combined with my float computation.", "proof_idea": "The angular transfer inequality applied to the box's closed bound.", "difficulty": "easy (but the resulting tubes at n=17 are 5x thinner than at n=11)"}

## open_issues
- jlevy PR #235 (R052 at V4/C3, the n=17 plan, the capacity-one lemma) was open and unmerged at the time of checking. The capacity-one ceiling lemma is explicitly unreviewed there, and BC-386 (native C4 for R052, about 15 CPU-h) and BC-387 (ceiling pricing) had not run.
- Whether E1's quotient (rattler removed, sliders as struts) has a zero first-order critical cone. The assessment reports a residual {+x slide of square 2}; I did not recompute it because numpy and scipy are unavailable here and it was out of scope. If the cone is nonzero, a BC-240-type first-order radius does not exist and a second-order argument is needed.
- The count of non-rigid squares differs by source: jlevy's translation screen on Kingbird coordinates finds 2 movable squares, while SOLUTION.tex lists 9 (rattler) and 4 and 13 (sliders), plus an infinitesimal motion of 2. This is probably a placement or scope difference, but it is unreconciled.
- I did not rebuild MacIver's Lean project. 'Sorry-free' rests on a full-text scan of all 117 files plus CI 'Lean build: success'.
- The per-square cost factor for the cell tree (6-7 per jlevy, 9.5 from the n=5 to n=11 ratio) is itself soft, so the n=17 rung-0 estimate of 1e13-1e14 nodes is order-of-magnitude only.
- The n=17 constants c (side lost per radian of box width) and V(eps) (sublevel volume), which price any verified far-region search, are unmeasured, as they are at n=11.
- One popular Medium article titled 'optimal packing of 17 squares' could not be fetched (HTTP 403). It is presumably colloquial, but it is unchecked.

## summary
**Part A: all five claims hold at the primary sources.**
1. **Guzhou bounds.** R052 claims s(17) > 231001/50000 = 4.62002 at commit 3bf1095c68, 2026-09-25T05:07Z; I recomputed its surplus of 2. R042 claims 115325/24963 = 4.6198374 at 2026-09-23T10:46Z.
   - **Update:** the assessment says no one has replayed R052. That is outdated. jlevy's open PR #235 (09:53Z on the 25th) replayed it: both full sweeps reproduced the source ledgers exactly (about 26 CPU-min), a review found no defect, and it is rated V4/C3. The PR is not merged.
2. **Kleddamag.** v1.0.0 (461300/99853) was released 2026-09-21T13:18Z. jlevy's replay review was committed at 18:30Z the same day.
3. **MacIver's Center-Area Lemma.** The Lean statement center_area_lemma_reciprocal is faithful. A scan of all 117 .lean files found no sorry, admit or axiom, and the Lean build CI passed on 2026-08-10. I did not rebuild it. The lemma implies the repo's TRIANGLE-AREA: all pairwise distances lie in [1, √2], so the triangle is non-obtuse. Centre distance ≥ 1 is itself formalized in MacIver's repo.
4. **Burns.** His post of 5 Aug 2026 gives side 4.677648294965 with 11 axis-parallel squares and 6 at 39.6319°. I checked the coordinates independently. The side is degree 5 algebraic, U + 0.0021182.
5. **No proof and no better packing** exist publicly, as far as I could search.

**Part B: the jlevy n=11 template.** The bracket is 31/8 < s(11) ≤ U, a gap of 0.0021.
- **Local theorem (BC-240).** A labelled, anchored 33-coordinate sup-norm chart. Exact positive stresses with rank 33 on all 128 derivative-distinct branches show every first-order motion cone is zero. The modulus comes from 8,448 face LPs (κ = 0.01148) and a second-order remainder bound (K = 9.944), giving radius ρ = 0.0040426.
- **Rung 0 (T-035/T-036).** An exact cell tree over separating-axis choices, with inscribed rotational cores and symmetry rows. Leaves are rational dual-bound or Farkas certificates, or Trump-degenerate leaves closed by BC-240. Cost: 1.7e8 nodes and 1.2e8 leaf certificates, about 98 core-hours, a 7.8 GB tree, checked by an independent reader.
- **Rung 1 and the far region.** Rung 1 was priced out on 24 Sep. The far region is unpriced; only Stromquist's theorem and transfer strips exist there.
- **Missing ingredient, in jlevy's own words:** a per-node bound that prices all pairs at once, which means a counting bound. There is no dimension-reduction lemma.

**Local-optimality work on Bidwell's packing (E1).** Nobody has started a local-optimality or isolation certificate. jlevy records E1 as not rigid and not yet exactly verified.

**What transfers to n=17:**
- **Transfers:** the machinery and the generic lemmas: the cell LP, cores, certificates, symmetry rows, the cutoff theorem, and the transfer strip. At n=17 all tilts within 4.128° of a common frame force side ≥ U, and at most 4 squares touch any wall.
- **Does not transfer:**
  - BC-240's fixed-side isolation is false at E1, because of the rattler, the sliders and square 2's infinitesimal motion. It needs a quotient chart and possibly a second-order argument.
  - Rung 0 at E1's frozen angles extrapolates to 1e13–1e14 nodes.
  - The counting gap is 1.19% of U, versus 0.054% at n=11.
  - The competitors near U are much closer: Burns sits 0.0021 above U, so the angular tube he excludes is only 0.026° wide, versus 0.126° from Stromquist's family at n=11.
- **Recommended order:**
  1. Prove the quotient local theorem for E1 first. It is cheap to compute and fixes the size of the terminal leaf for everything else.
  2. Price the counting ceiling with jlevy's capacity-one lemma, which is unreviewed; I re-derived its argument and it looks correct. It says a triangle-free family of 34 squares fitting at side S blocks every point or capacity-one counting certificate at S.
  3. Build class-conditioned per-node counting bounds rather than porting the cell tree as is.
