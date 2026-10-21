<!-- Materialized by the Team A spawner from the worker's structured final output (wf_01e169cb-e13). -->

# Result: sn-audit (non-author audit of the master's SHORT-NEIGHBOUR)

Overall: **SOUND. No load-bearing objection. Five editorial repairs (E1-E5) change no statement; proofs for E2 and E3 are supplied in the report. All exact controls were recomputed with independent code and pass. Proposed decision: admit SHORT-NEIGHBOUR as a proof ingredient. No bound change: 461300/99853 < s_17 <= U. E1 is not excluded.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author analytic audit delivered for the master candidate SHORT-NEIGHBOUR (see the verdicts). Every item was re-derived, and the exact controls were recomputed with independent code (support-function SAT, exact box images, exact complex winding). Expository repairs are marked E1, E2 and so on; none is load-bearing.
- **What the theorem gives (if admitted):** a universal, count-free structural fact about EVERY unit-square packing. The short-neighbour graph (centre distance < sqrt5/2) has one neighbour per side cap at each endpoint, degree <= 4, no triangles, planarity with <= 2N-4 edges (<= 30 for N = 17), and quarter-turn winding constraints. It keeps WHICH side a neighbour occupies.
- **Controls:** E1V and the joint witness have the same 13 short edges and 6 components, and all 10 joint-witness overlaps lie BETWEEN components. So the missing information is inter-component; the skeleton alone does not exclude the joint witness.
- **Gain against the ACCEPTED scopes:** none by itself, since no coverage claim is made. It is a proof ingredient with a precise scope obstruction.
- **Proposed decision:** hand it to the master for admission. There is no census and no area campaign. A possible later consumer would need inter-component interaction information, which this theorem does not supply.

## Verdicts

- **1 Caps (Lemma 1, strict cap diameter)**: SOUND. Re-derived: dist(p_j,Q_i) >= 1/2 from the open inscribed disk and Q_i = cl int Q_i. Then (|x|-1/2)_+^2 + (|y|-1/2)_+^2 >= 1/4 with r^2 < 5/4 forces exactly one signed coordinate >= 1 and |transverse| < 1/2. This holds in the frame of EACH endpoint, with no container and all orientations. Two points of the cap {x>=1, x^2+y^2<5/4} lie in the disk of radius h = sqrt(R^2-1) < 1/2 around (1,0), so their distance is < 1. At r^2 = 5/4 the pair (1,+-1/2) sits at distance exactly 1, so strictness is needed. Note: None.
- **2 Degree <= 4**: SOUND. Every neighbour occupies exactly one signed port, and each port holds at most one neighbour because the strict cap diameter is < 1. Checked exactly on E1V and the joint witness: ports are valid in both endpoint frames and injective, and the maximum degree is 4 (vertex 8). Note: E1 (editorial): Lemma 2's formal statement should say 'at most one neighbour per signed port'. Theorem 4 cites that fact, and the proof already establishes it.
- **3 Triangle-free (Lemma 3 and Theorem 4)**: SOUND. SAT re-derived through the Minkowski sum K = R_iQ + R_jQ, whose facet normals are edge normals. This gives (2): r >= (1 + cos d + sin d)/2. Short edges then satisfy d < pi/6 (2sqrt5 < 3+sqrt3) and d < 3/10 (w(3/10) >= 2501/2000 > sqrt5-1). The three-frame common interval of length < pi/6 is verified: if d = a2 - a3 > eta, then d > pi/2 - eta > 2eta, a contradiction. Selected axes are < 2arctan(1/2) < pi/3 apart, while differently labelled axes are > pi/3 apart, so labels are consistent. Incident edges cannot share a signed port or use opposite ports (distance >= 2), so three pairwise-incident edges cannot be 2-labelled. Note: None. HEURISTIC exact-rational sampling found no legal all-short triple in 20000 samples.
- **4 Planarity, Euler, 2N-4, 3-degeneracy, N=17 <= 30**: SOUND. Diameter disks are empty by the parallelogram law (sum < 2 against >= 2). A crossing would give a convex quadrilateral with all angles < pi/2. T-junctions and collinear overlaps would put a centre inside a diameter disk. Every face boundary of a connected plane graph with a cycle contains a cycle, by the forest-frontier argument, so 2e >= 4f and e <= 2n-4. Trees have e = n-1. Disconnected graphs are handled by per-component summation. Average degree < 4 gives 3-degeneracy. Checked exactly on the data: no crossings and empty disks. Note: E2 (expository): the text's 'bridges ... do not create smaller faces' and 'connect by noncrossing bridge edges' are unproved remarks. The proofs are supplied in the report (forest-frontier lemma and per-component sum).
- **5 Orientation winding and face lifting**: SOUND. eps is unique in (-0.3,0.3). Closed-walk sums are in (pi/2)Z, and for <= 5 edges |sum| < 3/2 < pi/2, so nonzero winding needs >= 6 edges. The concave chord w(t) >= 1 + 4(sqrt2-1)t/pi with (2) gives sum(r-1) >= (sqrt2-1)|k|. Bounded face walks generate the integral cycle space, so the real lift is path independent. On the data, both 4-cycles have winding product exactly 1. Note: E3 (scope wording): 'bounded face' must mean a face of the component's own straight-line embedding, since other components may lie inside its faces.
- **6 Sharpness and contact controls**: SOUND. Own exact SAT, with rigid rational rotations (3/5,4/5), (5/13,12/13), (-8/17,15/17) and a translation applied to BOTH configurations; the author rotated only the degree-six one. The triangle (0,0),(1,0),(1/2,1) is legal with 3 zero-gap contacts. The weak graph has a triangle; the strict graph has none. The degree-six configuration is legal with 12 contacts; the weak graph has degree 6 and 6 triangles, the strict graph degree 2. So sqrt5/2 cannot be raised. Note: None.
- **7 Exact controls: triple, degree-5 star, E1V/joint witness, inter-component overlaps**: SOUND. Triple: squared distances 441/400 and 1737/1600 (twice). The exact box image at L-infinity radius 1/1000 gives squared distances in (1, 121/100). The auditor strengthening holds at radius 3/200 with distances still > 1. Star: exactly 5 spokes < 5/4, leaf pairs >= 16729/10000, all pairs > 1, robust at radius 1/1000. E1V (legal, L=11689/2500) and the witness (L=2337/500) share the same 13 edges and the six components {0,3,4,5,7,8,13},{1},{2,6,9,15},{10},{11,12,16},{14}. All theorem conclusions hold on both, and (2) holds on all 136 pairs. The witness has exactly 10 overlaps, all between components; every within-component pair is disjoint and all squares are contained. The E1 decimal graph is the same, with margin 0.003667. Note: E5: state that the triple neighbourhood is per-centre L-infinity radius 1/1000.
- **8 Scope**: SOUND. The TeX claims none of these: triangle-area >= 1/2, a common frame for arbitrary triples, bipartiteness, optimality, or a bound improvement. It explicitly denies independent-angle elimination on independent sets of E_*, since nonadjacent pairs in [sqrt5/2, sqrt2) still interact. It denies skeleton or embedding classification. The comparison claim is scoped to the joint witness and is verified. Note: E4: REPORT.md says the author checker verifies a common < pi/6 interval, but check.py tests only pairwise cos > 9/10. That needs an unstated but true circular Helly step. The auditor's direct exact check replaces it.

## Report

sn-audit: NON-AUTHOR audit of SHORT-NEIGHBOUR (master SHORT_NEIGHBOURS.tex and its exact controls)
Team A run 20260924-19, task A-20260924-016 revision 1 (queue revision 23, origin/main a47d209).
Worker sn-audit is not an author of the object. The harness refused a REPORT.md write, so this report is REPORT.txt. Labels: PROVED / COMPUTED_RIGOROUS / HEURISTIC as used in WORKER_RULES.md.

0. OBJECT, PINS, DEPENDENCY STATUS, DISCLOSURE
Object: research/master/short-neighbour-20260924/{SHORT_NEIGHBOURS.tex, SHORT_NEIGHBOURS.pdf, REPORT.md, TEAM_A_NEXT.md, check.py, CHECKS.json, MANIFEST.json}, read with `git show a47d209:<path>`. I re-verified all seven MANIFEST sha256 values. Every file is byte-identical at the dispatch input commit c67467717d79. Key hashes: tex edddd2a6..., check.py e9145158..., CHECKS.json df7e21e8....

Registry status (control/claims.json at a47d209, the only status source used here):
- SHORT-NEIGHBOUR: master-proof-audit-pending, dependencies [] (this is the object of the audit).
- E1: inherited-exact. It is used through E1V = research/master/spatial-structure-20260924/inputs/e1v.json (sha256 80517f41...). That file is byte-identical to Team B's 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json.
- JOINT-CEILING: accepted-master-audited. Its witness is research/master/joint-model-20260924/WITNESS_SIMPLE.json (sha256 1436aff5...).
- EXT461: accepted-master-audited. Together with E1 it gives the bounds 461300/99853 < s_17 <= U.
- Comparison only: SPATIAL-ELIM (accepted-master-audited).
- ORIENTATION-PATH is master-proof-audit-pending and is NOT used. Inequality (2) is proved inside the object, and I re-derived it below.

Disclosure: I read check.py for information only and did not import or execute it. Every verdict rests on my derivations below and on my own exact code, sn_audit_check.py. That code differs from the author's: it uses a support-function SAT (not vertex SAT), exact box images for the perturbation domains, an exact tangent criterion for the common frame interval, and exact complex-number products for the winding.
No TeX engine and no Lean were run. The TeX was checked structurally (braces, begin/end, refs resolve). The PDF text streams were compared with the TeX: all 407 prose words of length >= 7 and all key rational constants occur in the 4-page PDF.

Conventions audited. Squares are p_i + R_{a_i}Q with Q = [-1/2,1/2]^2. They are closed and their interiors are pairwise disjoint, so boundary contact is allowed. The family is finite, there is no container, and a_i is taken in R/(pi/2)Z. The edge set is E_* = {ij : |p_i - p_j| < sqrt5/2}, with a STRICT inequality. Every theorem in the object uses only pairwise interior-disjointness of the squares involved.

1. ITEM VERDICTS WITH DERIVATIONS

ITEM 1  Caps (Lemma 1; the strict cap diameter in Lemma 2). SOUND (PROVED).
- Distance to the square. The open inscribed disk of square j lies in int Q_j, so it misses int Q_i. Since Q_i = cl(int Q_i), this gives dist(p_j, Q_i) >= 1/2. In the frame of i this is (1): (|x|-1/2)_+^2 + (|y|-1/2)_+^2 >= 1/4.
- Some coordinate is at least 1.
  - If |x| <= 1/2, then |y| >= 1.
  - If 1/2 < |x|,|y| < 1, set a = |x|-1/2 > 0 and b = |y|-1/2 > 0. Then r^2 = a^2 + b^2 + a + b + 1/2 >= 5/4, because a + b >= sqrt(a^2+b^2) >= 1/2. This contradicts r^2 < 5/4.
- Exactly one signed coordinate. Two perpendicular coordinates both of absolute value >= 1 would give r^2 >= 2. So exactly one signed coordinate is >= 1, and the transverse coordinate satisfies t^2 <= r^2 - 1 < 1/4.
- Both endpoints. The hypotheses are symmetric in i and j, so every edge lies in one cap of EACH endpoint.
- Quantifiers: any two closed unit squares with disjoint interiors, any orientations, no container.
- Strict cap diameter. Take two points of {x >= 1, x^2+y^2 < 5/4} and let R^2 be the larger of their squared norms, so R^2 < 5/4. Then (x-1)^2 + y^2 <= R^2 - 1 = h^2 with h < 1/2. Their distance is at most 2h < 1, which contradicts centre distance >= 1.
- At r^2 = 5/4 the cap is closed and (1, +-1/2) are at distance exactly 1. The strict threshold is therefore needed.
- Remark (tightness, not an objection). The cap statement survives weakly at r^2 = 5/4, with |transverse| <= 1/2: when a, b > 0 we have a + b > 1/2 strictly. Only the one-per-port step needs strictness.

ITEM 2  Degree <= 4. SOUND (PROVED).
Each neighbour occupies exactly one signed port (item 1), and each port holds at most one neighbour (strict cap diameter < 1).
Editorial repair E1 (not load-bearing). The formal statement of Lemma 2 says only "degree at most four". Theorem 4 cites it for "at most one neighbour per signed port". The proof establishes the per-port fact, so the lemma should state it.

ITEM 3  Triangle-free (Lemma 3, Theorem 4). SOUND (PROVED).
(a) Inequality (2).
  - SAT re-derived. Let K = R_iQ + R_jQ, using int(K1+K2) = int K1 + int K2 for convex bodies with interior. Then int Q_i and int Q_j are disjoint iff p_j - p_i is not in int K.
  - int K is the strict intersection of the facet half-planes. Their normals are edge normals of the two squares.
  - So some facet inequality holds weakly: r >= 1/2 + (cos d + sin d)/2.
(b) Short edges have d < 3/10.
  - Write w(d) = cos d + sin d. On a short edge, w(d) < sqrt5 - 1 < (1+sqrt3)/2 = w(pi/6). The middle inequality is 2sqrt5 < 3 + sqrt3, which is equivalent to 16/9 < 3.
  - Lower bound at 3/10: w(3/10) >= 1 - 9/200 + 3/10 - 27/6000 = 2501/2000.
  - 2501/2000 > sqrt5 - 1, since (4501/2000)^2 = 20259001/4000000 > 5.
  - The bounds cos t >= 1 - t^2/2 and sin t >= t - t^3/6 hold for all t >= 0.
  - w is strictly increasing on [0, pi/4], and 3/10 lies in that interval. So d < 3/10.
  - The sharp value is d* ~ 0.2778 rad, where w(d*) = sqrt5 - 1. The sampled maximum tan d = 0.2793 is consistent with it.
(c) Common interval for the three frames.
  - Choose eta < pi/6 larger than all three pairwise distances. Put a1 = 0 and a2, a3 in (-eta, eta).
  - Suppose a2 > 0 > a3 and d = a2 - a3 > eta. Then d lies in (eta, 2eta), inside (0, pi/2).
  - The circular distance is min(d, pi/2 - d) < eta. Since d > eta, this forces d > pi/2 - eta > pi/3 > 2eta, a contradiction.
  - In every other case the three reals lie in an interval of length <= eta < pi/6.
(d) Edge labels are consistent.
  - At an endpoint, the selected axis makes an angle <= arccos(1/r) < arccos(2/sqrt5) = arctan(1/2) < pi/6 with the edge line (1/4 < 1/3).
  - So the two selected axes are less than 2arctan(1/2) < pi/3 apart, as undirected lines.
  - A first axis and a second axis, from frames less than pi/6 apart, are more than pi/3 apart, because |Delta - pi/2| lies in (pi/3, 2pi/3).
  - Therefore both endpoints select the same label. The common interval (c) is what makes the names "first" and "second" global on the triangle. This step is load-bearing, and it is proved.
(e) The contradiction.
  - At a vertex, two triangle edges cannot use the same signed port (item 2).
  - They cannot use opposite ports of one axis either: their far endpoints would differ by >= 2 in that coordinate, but those endpoints are joined by an edge shorter than sqrt5/2 < 2.
  - So incident edges carry different labels. Three pairwise-incident edges cannot be coloured this way with two labels.
Quantifiers: any three unit squares with pairwise disjoint interiors, any orientations.

ITEM 4  Planarity and counting (Theorem 5). SOUND (PROVED), with expository repair E2.
Planarity.
- Empty diameter disks. By the parallelogram law, |z-a|^2 + |z-b|^2 = 2|z-m|^2 + |a-b|^2/2 <= |a-b|^2 < 2 for any z in the closed diameter disk. This contradicts |z-a|, |z-b| >= 1. So every edge's closed diameter disk contains no other centre.
- No proper crossings. A proper crossing gives a convex quadrilateral whose four angles are all < pi/2 (Thales), so their sum is below 2pi, which is impossible.
- No degenerate contacts. T-junctions, pass-throughs and collinear overlaps each put a centre inside a diameter disk.
- So the straight-line drawing is a plane embedding.
Counting (E2). The sentence "bridges are traversed twice and do not create smaller faces" is not by itself a proof that every face walk has length >= 4. Repair, proved here:
- Every face boundary contains a cycle. Let G be a connected plane graph with a cycle, and let B be the frontier of a face f. If B were a forest, R^2\B would be connected. The face f is open and closed in R^2\B, so f = R^2\B and G is contained in B. Then G would be a forest, a contradiction.
- Each face walk has length >= 4. The frontier cycle has length >= 4 (simple, triangle-free), and the walk traverses it.
- Euler. 2e >= 4f and n - e + f = 2 give e <= 2n - 4. For a tree, e = n - 1 <= 2n - 4 when n >= 3.
- Disconnected graphs. Use per-component summation instead of the unproved existence of non-crossing connecting arcs:
  - e_c <= 2n_c - 4 when n_c >= 3;
  - e_c <= 1 = 2n_c - 3 when n_c = 2;
  - e_c = 0 when n_c = 1.
  If some component has n_c >= 3, summing gives e <= 2n - 4. Otherwise e <= n/2 <= 2n - 4 for n >= 3.
- Bridges and disconnected graphs are therefore covered.
- 3-degeneracy: every subgraph on >= 3 vertices has average degree < 4.
- For N = 17: at most 30 short edges.

ITEM 5  Orientation winding and face lifting (Theorem 6). SOUND (PROVED), with scope clarification E3.
- Signed differences. eps_ij is unique in (-0.3, 0.3), and eps_ji = -eps_ij.
- Short cycles. Around any closed walk the sum of eps is 0 mod pi/2. With m <= 5 edges it is below 3/2 < pi/2 in absolute value, so k = 0. A nonzero winding therefore needs m >= 6.
- Length budget. w is concave, so w(t) >= 1 + 4(sqrt2-1)t/pi on [0, pi/4]. Combined with (2) and d = |eps|, this gives r - 1 >= 2(sqrt2-1)|eps|/pi. Summing gives (3): sum(r - 1) >= (sqrt2 - 1)|k|.
- Face lifting. The bounded face boundaries of a connected plane graph generate its integral cycle space. If eps sums to zero on each face walk (length <= 5), it sums to zero on every closed walk. The lift is then path independent, and its edge differences are exactly eps.
- E3. "Bounded face" must mean a face of the component's OWN straight-line embedding. Other components can lie inside its faces, and a face of the whole drawing can have a disconnected frontier. Read this way, the claim is correct.
- The text correctly infers no small total angle range.

ITEM 6  Sharpness and contact controls. SOUND (COMPUTED_RIGOROUS, own exact SAT).
- Legality. (0,0),(1,0),(1/2,1) and the degree-six configuration are legal. They have 3 and 12 exact zero-gap contacts respectively.
- Squared distances are {1, 5/4} for the triangle and {1, 1, 5/4, 5/4, 5/4, 5/4} for the degree-six configuration.
- The weak graph (<=) has a triangle, and degree 6 with 6 triangles, respectively. The strict graph has no triangle and degree <= 2.
- Rotations. The results are identical after rigid rotation by (3/5,4/5), (5/13,12/13) and (-8/17,15/17) plus translation (7/3,-11/7), for BOTH configurations. The author's script rotates only the degree-six one.
- So sqrt5/2 cannot be raised.
- Degree 4 and girth 4 are attained in the strict graph by the legal packing E1V. Vertex 8 has four short neighbours, and there are two 4-cycles.

ITEM 7  Exact controls. SOUND (COMPUTED_RIGOROUS, own code; author CHECKS.json agrees, information only).
(a) Rational triple.
  - Squared distances are 441/400, 1737/1600 and 1737/1600, all in (1, 5/4).
  - Each centre may move independently within L-infinity radius rho. The pair difference then ranges over exactly the box of radius 2rho, so the min and max below are exact.
  - rho = 1/1000:
    - min squared distances are 17161/15625 and 1079933/10^6 (both > 1);
    - max squared distances are 276677/250000 and 1091333/10^6 (both < 121/100 < 5/4).
  - The author's bounds 26/25, 53/50, 3/1000 (|Delta| <= 2sqrt2/1000) and 11/10 are re-verified.
  - Theorem 4 excludes every orientation on the whole box. The common orientation satisfies (2), since (2) then needs only r >= 1.
  - Auditor strengthening, same mechanism and dependency (Theorem 4). The exclusion also holds for every centre choice within L-infinity radius 3/200 and all orientations, with all distances still > 1:
    - min squared distances 2601/2500 and 40077/40000;
    - max squared distances 11673/10000 and 46917/40000.
    For radius 1/40 the all-angle exclusion alone holds (max squared distances 97/80 and 1973/1600).
(b) Degree-five star.
  - Spokes have squared lengths 121/100, 12181/10000, 6073/5000 (twice) and 12181/10000, all < 5/4.
  - The minimum leaf-to-leaf squared distance is 16729/10000 >= 5/4, and all pairs are > 1.
  - So E_* is exactly the 5-leaf star, and Lemma 2 excludes it for every orientation.
  - This is robust on the rho = 1/1000 box.
(c) E1V (L = 11689/2500) and the joint witness (L = 2337/500).
  - Common structure. Both have exact unit frames and the same 13 short edges: 0-5, 0-8, 2-6, 2-9, 3-8, 3-13, 4-5, 4-8, 4-13, 6-15, 7-8, 11-12, 11-16. Both have the six components {0,3,4,5,7,8,13}, {1}, {2,6,9,15}, {10}, {11,12,16}, {14}.
  - Theorem conclusions all hold on both:
    - maximum degree 4, no triangle;
    - ports valid in both endpoint frames, and injective;
    - (2) on all 136 pairs;
    - max tan d on edges = 55155908954134143914344/228488710207619201516367 (about 13.57 deg) <= 3/10;
    - empty diameter disks, no crossings, 13 <= 30 edges, 3-degenerate;
    - both fundamental 4-cycles (3-8-4-13 and 4-8-0-5) have winding product exactly 1;
    - each component's frames lie in an interval shorter than pi/6, by the exact tangent criterion.
  - All squares are contained, and E1V has no overlap.
  - Joint witness overlaps. It has exactly ten overlaps: 0-10, 0-14, 1-7, 3-6, 3-15, 4-16, 7-10, 7-15, 9-13, 12-13.
    - All ten are between different components.
    - Every within-component pair has disjoint interiors, including all 13 edge pairs.
    - The tilted set equals the large component.
  - Conclusion. The witness satisfies every conclusion of the theorem, and each of its components is a legal subpacking. The text's sentence "neither the new skeleton nor even full exact within-component separation removes that witness" is verified.
(d) Negative control E1.
  - The 60-digit E1 decimals, read as exact rationals, give the same 13 edges and components.
  - min |r^2 - 5/4| = 0.003667, so the graph is far from the threshold.
  - No exclusion stated in the object contains E1 or E1V.
Sampling (HEURISTIC, not evidence of truth; sn_stress_sample.py, deterministic, exact rationals):
- 20000 short pairs, of which 1301 are legal: no Lemma-1 or Lemma-3 failure.
- 10000 lens triples and 10000 near-axis triples: no legal triple with all three edges short.

ITEM 8  Scope. SOUND.
- The TeX asserts none of the following: a triangle-area >= 1/2 bound, a common frame for arbitrary triples, bipartiteness, optimality, or an improved unrestricted bound.
- It explicitly denies independent-angle elimination on independent sets of E_*. Nonadjacent pairs at distances in [sqrt5/2, sqrt2) can still interact; sqrt2 is twice the circumradius.
- It says it does not classify skeletons or embeddings, and it scopes the comparison to the joint witness.
- Minor E4. REPORT.md says the author checker verifies a common < pi/6 frame interval. check.py tests only pairwise cos > 9/10. That implies the interval via an unstated but true circular Helly step. My direct check replaces it.
- E5. The triple neighbourhood is a per-centre L-infinity box of radius 1/1000. Say so explicitly.

2. OBJECTIONS
No load-bearing objection was found. Editorial repairs E1-E5 change no statement. E2 and E3 come with the proofs above. No objection is left open.

3. REPLAY (from the worktree root; never python -O)
- /opt/homebrew/bin/python3 teams/team-a/runs/20260924-19/sn-audit/sn_audit_check.py
  Last line: "SN-AUDIT EXACT CONTROLS: ALL PASS". It writes SN_AUDIT_CHECKS.json (deterministic, sha256 ca292489..., under 1 s).
- /opt/homebrew/bin/python3 teams/team-a/runs/20260924-19/sn-audit/sn_stress_sample.py
  Last line: "STRESS SAMPLE: no counterexample (sampling only)". It writes SN_STRESS_SAMPLE.json (about 47 s).
Both scripts use only the standard library and read-only `git show`.

4. RELEVANCE
Validity stage: independently audited candidate. This non-author audit finds it SOUND with editorial repairs E1-E5. The registry status stays master-proof-audit-pending until master acts.

Exact gain against ACCEPTED scopes.
- SPATIAL-ELIM (accepted-master-audited) gives planarity, degree <= 8 and 5-degeneracy for the < sqrt2 graph at fixed centres.
- SHORT-NEIGHBOUR adds, for every finite unit-square family with no container:
  - directional ports and degree <= 4;
  - triangle-freeness;
  - e <= 2N - 4 (at most 30 edges for N = 17) and 3-degeneracy;
  - the winding/length budget;
  - two explicit all-angle centre-domain exclusions (the triple box and the 5-star).
- None of this changes a bound, closes a tilt class, or gives coverage at L <= V. The bounds remain 461300/99853 < s_17 <= U.
- E1 and E1V attain degree 4 and 4-cycles, so these statements cannot be sharpened in those directions without excluding E1.

Remaining gap.
- No skeleton or embedding classification.
- No control of the interfaces between components. The joint witness at 2337/500 < U satisfies every skeleton conclusion and all within-component geometry; all its overlaps are between components.
- No triangle-area bound, no bipartiteness, and no exclusion of short 5-cycles.

Proposed decision: admit SHORT-NEIGHBOUR as a proof ingredient (German label: Fortschritt in Aufgabe Struktur/Interface), folding E1-E3 into the TeX. No new computation. The interface question stays with B-011. E1 remains unexcluded.
