<!-- Transcribed by the Team B spawner on 2026-09-25 from the capcut worker's final reply
(task notification); the worker's REPORT.md write was blocked by the harness. Author work,
not yet audited (adversary: ../capcut-adv/). -->

# capcut REPORT — B-20260925-014 rev 1 (queue revision 34), run 20260925-04

## 0. Inputs and conventions
- **Admitted inputs, used unconditionally:** the transfer identity, the wall-frame theorem, the boundary penalty, S2-i/S2-ii and TRIANGLE-AREA.
- **ALIGNMENT-RIGIDITY:** used only in Section 3(ii), labelled **[COND-AR]**.
- **Master Lemma capangle:** also unaudited, so I do not use it. I re-prove its obtuse-apex part as Lemma 1.
- **Cap:** a boundary edge e with ℓ_e > √2 whose unique triangle T_e has both other edges ≤ √2 and area < 1/2. The **apex** is the vertex opposite e. R is the set of all other triangles, and G_rem is the vertices and edges of R.
- **Setting:** P is a set of pairwise distance ≥ 1, not all collinear, and K = conv P. The triangulation is any edge-to-edge triangulation of K using every centre, including collinear boundary centres. Sections 2–3 do not use the Delaunay property.

## 1. Calibration gate (E1V, diagnostic)
**Input:** `teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`, sha256 80517f41…dc70. The working-copy bytes equal the HEAD blob. V = 11689/2500. Coordinates and rational frames are used exactly as given; no new construction is claimed.

**Legality recheck by `calibrate_v1.py` (exact):**
- c² + s² = 1 for every frame.
- All 68 corners lie in [0,V]².
- All 136 pairs of squares are separated by an edge-normal axis.
- All centre distances are ≥ 1.

**Triangulation:**
- Exact Delaunay by empty-circumcircle enumeration: all 680 triples tested with exact in-circle determinants.
- Tie rule: lift z_i = |p_i|² − δ^(i+1), which fans each cocircular empty polygon from its smallest index. No cocircular empty polygon occurs, so the rule is never invoked.
- Verified: triangle areas sum to the hull area; boundary edges are exactly the hull cycle including collinear centres; T = 2n − b − 2 = 22; no edge lies in more than two triangles; all 17 centres are used.

**Results:**
- b = 10. Boundary centres in counter-clockwise order: [6,2,9,12,11,16,14,10,1,15]. Interior centres: [0,3,4,5,7,8,13].
- **S_minus is empty.** Five boundary edges have ℓ² > 2:
  - (1,10), (1,15), (9,12) and (10,14) have both other edges ≤ √2, but their triangle areas are ≈0.734, 0.727, 0.746 and 0.727, all ≥ 1/2.
  - The triangle on (14,16) has another edge with ℓ² ≈ 2.207 > 2, so it is not a cap.
- **G_rem is the whole triangulation:** one component containing all 17 centres.
- **Orientation classes** (modulo π/2, compared exactly):

| Class | Frame (float angle, for information) | Centres |
|---|---|---|
| O1 | axis frame | 1, 2, 6, 9, 10, 11, 12, 14, 15, 16 |
| O0 | ≈ 50.195° | 0, 3, 4, 5, 8, 13 |
| O2 | ≈ 36.624° | 7 |

- **Mixed orientations occur inside the surviving component,** which has 17 mixed edges. For this packing E_rem = E, and the whole orientation-spread question falls on E_rem inside one component.

## 2. CUT: structure theorem
**Lemma 1 (the apex angle is obtuse; own proof).** Let the squared short sides be a, b ∈ [1,2] and the squared long side c > 2.
1. Suppose c ≤ a + b. Write H = 16Δ² = 2(ab + bc + ca) − a² − b² − c². Then ∂H/∂c = 2(a + b − c) ≥ 0.
2. Hence H ≥ H(a,b,2) = 4 + 4(s − 2) − (a − b)², with s = a + b.
3. Since min(a,b) ≥ 1, we have |a − b| ≤ s − 2, and (s − 2)² ≤ 4(s − 2) because s − 2 ≤ 4.
4. So H ≥ 4, i.e. Δ ≥ 1/2, which contradicts deficiency. Therefore c > a + b, and the apex angle is obtuse. ∎

**Theorem Z.** Suppose G_rem has two distinct components, and let C1 be one of them. Then there are boundary centres u and v such that:

- **(a)** uv is an interior edge (its relative interior lies in int K) and 1 ≤ |uv| ≤ √2.
- **(b)** T = (u,v,w) and T′ = (v,u,w′) are deficient caps on opposite sides of uv. T has apex u and long hull edge vw; T′ has apex v and long hull edge uw′. Both apex angles are obtuse.
- **(c)** K ⊂ H1 ∩ H2, where H1 and H2 are the closed supporting half-planes of the hull-edge lines ℓ1 = vw and ℓ2 = uw′.
  - dist(u, ℓ1) = 2Δ(T)/|vw| < 1/√2, and dist(v, ℓ2) < 1/√2.
  - The angles α = ∠uvw and β = ∠vuw′ satisfy sin α = 2Δ(T)/(|uv||vw|) < 1/√2, so α, β < π/4.
  - ℓ1 and ℓ2 meet at angle |α − β| < π/4. If they are parallel, K lies in a strip of width < 1/√2.
- **(d)** The chord uv cuts K into K_A ⊇ T and K_B ⊇ T′.
  - K_A contains an R-triangle with vertices in C1.
  - K_B contains an R-triangle in a component other than C1.
  - Each side contains at least four centres.

*Proof.*
1. **Dual path.** Each component contains an R-triangle. Pick t1 in C1 and t2 in another component. Take a shortest path s_0 = t1, …, s_N = t2 in the dual graph, which is connected for a triangulated disk.
2. **Isolating the caps.** Let i0 be the last index with s_i ∈ R and V(s_i) ⊂ C1. Let i1 be the next index with s_i ∈ R. Then V(s_{i1}) ∩ C1 = ∅.
   - If i1 = i0 + 1, the two triangles would share an edge, so they could not lie in different components. Hence the triangles in between are caps T_1 … T_m with m ≥ 1.
3. **Each cap is crossed through its short edges.** The path is simple, and no edge lies in three triangles, so each T_j is entered and left through two distinct shared edges. The long edge is a hull edge in only one triangle, so these are the two short edges. Both contain the apex q_j.
4. **The apex changes somewhere.** q_1 lies in the entry edge shared with s_{i0}, so q_1 ∈ C1. q_m lies in the exit edge shared with s_{i1}, so q_m ∉ C1. Hence q_j ≠ q_{j+1} for some j.
5. **That shared edge joins two boundary centres.** The shared edge f is {q_j, y} with y an endpoint of e_j, and also {q_{j+1}, y′} with y′ an endpoint of e_{j+1}. So q_{j+1} = y and q_j = y′. Both are endpoints of hull edges, hence boundary centres. Set u = q_j and v = q_{j+1}.
6. **(a):** f lies in two triangles, so it is not contained in ∂K; its length bounds come from the short edges and unit separation.
7. **(b):** the two caps share f, so they lie on opposite sides; Lemma 1 gives the obtuse apices.
8. **(c):** use area = base × height / 2 with Δ < 1/2, |vw| > √2 and |uv| ≥ 1. In the frame u = (0,0), v = (c,0), ℓ1 has direction −α mod π and ℓ2 has direction −β.
9. **(d):** a dual step between the two sides must cross an edge contained in segment uv. That edge is f, because uv contains no other centre. The simple path crosses f once, from T_j to T_{j+1}. A triangle is determined by its three vertices, so s_{i0} ≠ T gives a fourth centre on side A, and likewise on side B. ∎

**Control (`control_zchord.py`, exact).** The master's side-eight six-square example matches Theorem Z and is not a counterexample to it:
- Z-chord (2,3) with |uv|² = 1.
- Caps (2,1,3) with apex 2 and (2,3,4) with apex 3.
- Both apex angles are obtuse, and the caps lie on opposite sides.
- dist² to the hull lines = 1/401.

E1V has no caps, hence no Z-chord.

**Proved:** G_rem is connected whenever no Z-chord as in (a)–(b) exists.

**OPEN:**
- Excluding Z-chords at n = 17, L ≤ V. The bound area(K) ≥ 4π − 2(L − 1) > 5.21 does not yet conflict with (c), because the angle between the lines is only bounded by π/4.
- No exact counterexample in the n = 17, L ≤ V domain is known.

## 3. Consumer test
- **(i) Unconditional:** with no Z-chord (for example E1V), G_rem is connected.
  - Every interior centre belongs to G_rem only by the master's candidate lemma (unaudited; not re-derived here).
  - Whether boundary centres belong to G_rem is OPEN.
- **(ii) [COND-AR]:** suppose one component contains two centres at orientation distance ≥ δ.
  - A simple path inside the component has ≤ 16 edges, so some edge has an orientation gap ≥ δ/16.
  - That edge lies in an R-triangle, so E_rem ≥ η(D, δ/16) with D ≤ √2(L − 1).
  - This charges no E_{T_e} of a selected cap, so the full E is not counted twice.
  - η is not evaluated, and the angular-spread theorem is missing: both OPEN.
- **(iii) With a Z-chord:** the differently oriented pair may lie in different components, and this route gives nothing for E_rem. The remaining gap is exactly the Z-chord exclusion. This is not a relabelling of the refuted unrestricted connectivity claim.

## 4. Review
- **Validity:**
  - Calibration: exact and replayable.
  - Lemma 1 and Theorem Z: complete author proofs, not yet audited. The adversary should check:
    - the simple-path and single-crossing step;
    - the step "shared short edge ⇒ the apex is an endpoint of the other cap's long edge";
    - the Lemma 1 algebra;
    - collinear boundary centres.
  - Section 3(ii) is conditional on A028.
- **Relevance:** partial structural theorem (task progress). It turns "is G_rem connected?" into one quantified local obstruction. No bound changes; the interval 23099/5000 < s17 ≤ U is unchanged.
- **Remaining gap:**
  1. Exclude Z-chords at n = 17, L ≤ V, or find an exact actual-packing Z-chord in that domain.
  2. Show that boundary centres belong to G_rem.
  3. Evaluate η and prove a spread theorem.
- **Continue or stop:** continue only with a new mechanism, for example a wedge-capacity bound using the four centres per side from (d). Otherwise stop the pilot. No broader scan.

## 5. Step status
| Step | Status |
|---|---|
| 1 Calibration | DONE |
| 2 Cut theorem | DONE as author candidate |
| 2 Z-chord exclusion at n = 17 | PENDING/OPEN |
| 3 Consumer test | DONE (conditional parts labelled) |
| Adversary | PENDING |

**Measured resources:** under 5 CPU-s, 1 process, 04:46:33Z to about 04:55Z.
