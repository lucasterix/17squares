# A-20260925-026 delivery: TRIANGLE-AREA (non-author adversarial audit)

- Object: `research/master/triangle-ports-20260925/TRIANGLE_PORTS.tex` at 36ab10e (RR-097). It is master-authored. Registry: master-proof-audit-pending.
- Accepted interval: 23099/5000 < s_17 <= U.
- All three lenses read the proof BEFORE the author's checks. tri-reduction did not open check_formulas.py or CHECKS.json at all.

| Lens | Path | Verdict |
|---|---|---|
| 1: reduction to the eight systems (decisive question 1) | `tri-reduction/` | 5/5 PROVED (SOUND) |
| 2: branch closures and constants (decisive question 2) | `tri-closures/` | 7/7 PROVED (SOUND) |
| 3: conditional global consequence (decisive question 3) | `tri-global/` | 3/3 PROVED (SOUND), plus one proposal N1 (UNVERIFIED, not a claim) |

## Lens 1: the reduction
- **thm:main:** correctly quantified. Collinear centres are impossible under the hypothesis. The sharpness example is exact.
- **lem:ports and lem:two:** re-derived. The thresholds are correct: coordinate >= 1 is weak, |other| < 1/2 is strict, and sqrt5/2 is strict. Heron gives 16*Delta^2 >= 4b - 1.
- **Adjacent distinct ports:** same and opposite ports are excluded.
- **Normalisation:** D = xt - yz is twice the area. Zero and negative offsets are excluded, and |q|,|r| < 120/791 < 4/25.
- **The eight systems:** the survivors are exactly A0/A1, B0/B1 and Cq/Cr. The support-sum identity and the reflection map are verified.
- **Converse on the enlarged box:** valid, including the absolute values.
- **Escape:** no configuration escapes the reduction.
- **Editorial gaps G1-G4:** positivity of D; the P-R sign estimate needs y,z > 0 and x,t < 9/8; the port reflection is superfluous; the reflection's action on frames should be written out.

## Lens 2: the closures
Verified by own derivation:
- prop:owner (both sine cases).
- The necessary signs q < 0 / r < 0 and U_R < 0.
- The budget identity D - 1 = e + f + ef - yz (exact).
- The constants 4/5 (525/641 at 4/25), 50/21 and 3/5 (255625/410881).
- Cq via eq:roughq (y <= 21/50 by an exact polynomial identity, y > 21/50 separately).
- B0-Cr: projection monotonicity, p' < -159/1282. q <= r reduces to Cq without circularity.
- B1-Cr: the rotated corner argument, ending in d < (125/168) d with d > 0. Every sign was checked.

Coverage: A1BjCq, A0BjCq, AiB0Cr and AiB1Cr give all 8 systems. All splits lie inside explicit branches, and every contradiction ends strictly.

Wording notes N1-N3: "less than" should be "at most"; h >= 1 on the box is used but not displayed; the monotonicity of (1-v)/(1+v^2) is asserted without derivation.

## Lens 3: the consequence
- **prop:global:** PROVED given thm:main.
  - Euler count f = 2n - b - 2 for an edge-to-edge simplicial triangulation. Hull area <= (L-1)^2, because the centres lie in [1/2, L-1/2]^2.
  - Precisions to add: the collinear case needs a separate short argument; the triangulation must be edge-to-edge (T-junctions break the count).
  - **b must not be replaced by the number of hull vertices.** Exact counterexample: the 3x3 grid, with n = 9, b = 8 and 4 hull vertices.
  - The proposition is sharp on k x k grids.
- **17-square corollary:** exact. 9189^2 = 84437721, so (L-1)^2 < 14 for L <= V. Hence b >= 5, and b >= 6 for L < 1 + 3sqrt6/2 (which is below U).
- **Missing premises:** M1 (a triangulation with all edges <= sqrt2) and M2 (b small). Without M2 the bound collapses to n <= L^2.
  - E1 fails M1 or has b >= 5, so the universal premise is false at U.
  - No scalar bound follows.
- **Next implication (one proposal, not a claim), N1:** a wall-frame / long-triangle ledger, for every packing with non-collinear centres and any triangulation:
  - n <= (L-1)^2 + 1 + sum over boundary centres of min{1/2, area(Q_p cap F)} + sum over triangles with an edge > sqrt2 of max{0, 1/2 - area}.
  - It needs a non-author audit if the master wants it.

## Objections and resources
- No FAILED or REPAIRABLE findings, so no resolver was necessary.
- All editorial gaps (G1-G4, N1-N3, the collinear/edge-to-edge precisions) are closable in one line each.
- Resources:
  - Workers: 03:36:42 to 03:43:58 UTC, about 1.2 CPU-s.
  - Spawner replay of both checkers: 1.2 CPU-s.
  - Total: about 7.5 min and under 3 CPU-s, against caps of 40 min, 3 CPU-min and 2 processes.
  - No mesh, search, census or old 48-start rerun.

## Relevance
- **Validity stage:** independently audited author proof. All three lenses are SOUND; master admission is pending.
- **Exact gain against ACCEPTED scopes:** zero. 23099/5000 < s_17 <= U is unchanged. TRIANGLE-AREA is a local three-body proof ingredient (partial theorem). It excludes no packing class, and E1 is untouched.
- **Remaining gap:** the global premises M1 and M2 (neither is proved for any class; the universal premise is false at U), long edges, and boundary populations.
- **Proposed decision:**
  - Admit TRIANGLE-AREA and its conditional prop:global with the editorial precisions: the edge-to-edge triangulation, the collinear case, b counting all boundary centres, and G1-G4 / N1-N3.
  - N1 is available as one concrete next geometric implication, subject to the master's decision.
  - No application campaign.
