# Adversarial audit of TEAM-B-R01-VOID2

- Auditor: Team B worker `struct-void2-adv`, round 20260922-01. I did not author the claim.
- Objects, all committed at `289bd28` (HEAD at audit time `66e9704`, working copy identical):
  `struct-void2/VOID2.tex` (sha256 of the committed bytes 3f38b589...), `claim.json`
  (d8361162...), `REPORT.md`, `check_void2.py` (a13a681e...), `sv2_kernel.py`, `sv2_regions.py`.
- Inputs: `struct-extremal/e1v_certificate.json` (e6198777...) and `lp-branch/e1_rational_at_V.json`
  (80517f41...), hashed on the committed bytes.
- Method: I checked every proof on paper, line by line. All computations use my own exact kernel
  (`adv_kernel.py`, Fractions only). I read the producer's code only to learn the parameters of
  its five pockets and two corners. I never imported it.
- **Overall verdict: SOUND-WITH-REPAIR.**
  - There is one genuine defect. As stated, Theorem 3 (i)/(ii) is FALSE, and the definition of a
    "clean corner" in Corollary 8 inherits the error. Exact counterexamples are given below,
    including eight such corners on E1V itself.
  - Lemma 1, where the argument lives, is correct. The statements built on it dropped one of its
    hypotheses: that the square is interior-disjoint from R1 and R2. The obstacle square that holds
    R1 (or R2) can therefore count as a "square with orientation in the window meeting K".
  - The repair is one clause (section 9). It changes no constant, no threshold and no E1V number.
- Everything else holds. Lemmas 1, 2 and 4, Corollaries 5 and 6, Theorem 7 (types U and W), the
  constants, the threshold table and Table 2 on E1V/E1R were all reproduced exactly.
- The negative control's corner enumeration is incomplete. E1 nevertheless stays outside every
  excluded domain.
- G stays open, and the recorded bound 4.5625 is unchanged.

## 1. Verdicts

| Item | Object | Verdict |
|---|---|---|
| 1 | Lemma 1 (support bound), eight-case separation, (1a)&(2h), (1h)&(2a), slits | SOUND |
| 1' | Lemma 2 (window), `abs(K0) = S^2 C/(S+C) = 36/175` | SOUND |
| 2 | Theorem 3 (i)/(ii) as stated | FALSE: exact counterexample A1. Repaired: SOUND |
| 2 | Theorem 3 area formulas (U), (S), and sharpness (iii) | SOUND |
| 2 | Theorem 3 hypothesis as verified on the E1V corners | SOUND (holders are flat and off the box; K void checked directly) |
| 3 | Lemma 4 (sealed pocket): component argument, chords, union bound | SOUND (one notational slip, R5) |
| 4 | Corollary 5 (TW), Corollary 6 (CT): constants 49/400, 1/8, 7/10, `g <= 1/100`; sharp 3/50, 3/25 | SOUND |
| 5 | Theorem 7 (charging) | SOUND for types (U) and (W). Type (K) needs the Theorem 3 repair |
| 6 | Corollary 8: kappa, kappa_s, pi_c, v0, ve, psi*, table, monotonicity | SOUND (exact recomputation) |
| 6 | Corollary 8: definition of a clean corner | DEFECTIVE: the proof fails for obstacle squares meeting the box. SOUND after repair R3; table unchanged |
| 7 | E1V/E1R accounting (Table 2) | SOUND: reproduced exactly, and every piece is certified <= its actual void |
| 7 | Squares entering the corner boxes (claimed {3,13} and {4,13}) | CONFIRMED |
| 7 | Negative control | Conclusion holds. The enumeration misses 4 valid corners (R4) |

## 2. Item 1: Lemma 1

**Proof check.** The proof works in the frame with `n = (c,s)`, `n^perp = (-s,c)`,
`R1 = [-w1,0] x [beta,p]` and `R2 = [alpha,q] x [-w2,0]`. I re-derived every support value.

- **R1, maximum of n.u.** It is attained at (0,p) and equals `ps`.
- **R1, minimum of n.u.** It equals `-w1 c + beta s`, which is `<= 0` because
  `beta tan(phi) <= beta tan(phi2) <= w1`.
- **R1, n^perp.u.** Its maximum is `w1 s + p c` and its minimum is `beta c`.
- **R2.** The values are `qc`, `alpha c - w2 s <= 0` (by (c) and `cot phi <= cot phi1`), `-alpha s`
  and `-qs - w2 c`.
- **Impossible cases.** Each of the five impossible cases per rectangle really contradicts the
  point z, using `z_x, z_y > 0` (which needs `alpha, beta >= 0`) and `z` in the open box.
- **Completeness.** The case split is complete, since {1a,1e,1h} x {2a,2e,2h} covers everything.
- **(1e) or (2e).** These give `m >= min(ps, qc) >= sc` by (a).
- **(1h)&(2h).** These give `1 <= beta c + alpha s <= alpha + beta < 1`.
- **(1a)&(2h).** Use `x_B >= s`, `n^perp.v_B = m' >= -alpha s`, and
  `m >= (x_B - alpha s^2)/c >= s(1 - alpha s)/c >= sc`, which is equivalent to `alpha <= s`.
  Correct.
- **(1h)&(2a).** This is symmetric, with `beta <= c`. Correct.
- **Separation step.** It is legitimate: for two rectangles, every edge normal also has an edge on
  the opposite side, so a separating axis always yields a separating line containing an edge.

**Exact attack** (`adv_void2_checks.py` B1; seeded tests, not proofs).

- **What is computed.** For fixed `(phi, m')`, the set of translates `m` for which X is
  interior-disjoint from R1 and R2 and meets the open box is a finite union of intervals. It
  comes from four separating axes, each giving half-lines in m. Its infimum is computed exactly.
- **Instances.** Windows, slits and rectangles are sampled at the extremes of (a)-(d):
  - `alpha = sin(phi1)`, `beta = cos(phi2)`, `w1 = beta tan(phi2)`, `p = cos(phi1)`;
  - critical offsets `m' = -alpha s` and `m' = beta c - 1` (the (2h) and (1h) boundaries).
- **Result.** 34,769 feasible cases gave **0 violations**. In 172 cases the infimum equals `sc`
  exactly (the (1a)&(2h) and (1h)&(2a) equalities).
- **Control.** With (b) violated (`alpha > sin(phi1)`), the same tester finds 59 violations
  (minimum -0.080). So the tester can see failures.
- **Scope.** No square with orientation in the window crosses its ladder line while it is
  interior-disjoint from R1 and R2.
- **Lemma 2.** The convexity of `x/sin + y/cos` is correct. The vertices (P,P), (S,0), (0,S) and
  the area are exact (B2).

## 3. Item 2: Theorem 3. The defect and its repair

**The gap.** Theorem 3 (i) says: "No square of the packing with orientation in [phi1,phi2] meets
K". Its proof applies Lemma 1, which assumes `int X ∩ int R_i = ∅`. The setting lets R1 and R2 lie
in any obstacle, including a square of the packing whose orientation is inside the window. That
square violates Lemma 1's hypothesis. Theorem 3 (ii), the (U) and (S) hypotheses, Theorem 7 type
(K) and the Corollary 8 clean-corner definition all carry the same omission.

**Exact counterexample A1** (`adv_corner_cex.py`): an admissible 2-square packing in `[0,6]^2`.

- **Frame.** Corner c = (3,3), frame = translation.
- **Square A.** A has orientation `n = (20/29, 21/29)` (tilt 43.6 deg >= t0) and
  `A = {-10/29 <= n.u <= 19/29, 0 <= n^perp.u <= 1}` in local coordinates.
- **Square B.** `B = [0,1] x [-1,0]`, local.
- **Rectangles.** `R1 = [-1/2,0] x [0,4/5]` lies in A and `R2 = [0,4/5] x [-1/2,0]` lies in B.
  So p = q = 4/5, w1 = w2 = 1/2 and alpha = beta = 0.
- **Clean corner.** Only A meets the box `(1/64, 4/5)^2`, and its tilt is >= t0. K' lies in the
  container. So this is a clean corner in the sense of Corollary 8, and even a same-orientation
  one.
- **Failure.** A covers **0.090845** of K' (`abs(K') = kappa = 0.187392`, true void 0.096547). It
  also covers 0.108233 of `Tri(phi_A) ∩ {x,y > 1/64}` (area 0.228101 >= kappa_s).
- **Other orientations.** The same happens at orientations (3/5,4/5) and (4/5,3/5).
- **Scope.** Theorem 3 (ii) with window `[phi_A, phi_A]` fails in the same configuration, since
  (a)-(d) hold. Lemma 1 itself is not contradicted, because A overlaps int R1.

**On E1V itself** (`adv_corner_scan.py` computes the exact corner-point sets; `adv_corner_void.py`
measures coverage). Besides the valid corners, there are **8 classes of literal clean corners whose
holders are tilted squares meeting the box**:

| Frame | R1 holder / R2 holder | Squares meeting the box | Covered area of K' |
|---|---|---|---|
| (+,+) | 3/13 | {3,4,8,13} | 0.18738 of 0.18739 |
| (+,+) | 8/4 | {0,4,5,8} | 0.18738 of 0.18739 |
| (+,-) | 3/8 | {3,4,8,13} | 0.18738 of 0.18739 |
| (-,-) | 4/8 | {3,4,8,13} | 0.18738 of 0.18739 |
| (-,-) | 5/0 | {0,4,5,8} | 0.18738 of 0.18739 |
| (-,-) | 13/3 | {3,13} | 0.18738 of 0.18739 |
| (+,+) | 10/0 | {0} | 0.10239 |
| (-,+) | 14/0 | {0} | 0.08248 |

The first six are points on a flush interface of two same-orientation squares: K' is almost
entirely covered. So the claim "K' is void" of the Corollary 8 proof fails on an actual admissible
packing at L = V.

**Repaired statement** (R1 in section 9). Add to Theorem 3 (i): "... and `int X ∩ int R_i = ∅`,
i = 1, 2, i.e. X is not a square containing R1 or R2". Add to (ii), (U) and (S): "... and the
obstacles containing R1, R2 do not meet K".

- **Proof.** With the repair, the proof is literally the given one.
- **E1V check.** On E1V the 6 corner classes whose holders are off the box have K' and the kappa_s
  region **exactly void** (A8c).

**Area formulas and sharpness** (B2, exact).

- `abs(K0) = S^2 C/(S+C) = 36/175`, and `Tri(t0) ∩ Tri(pi/2 - t0)` has area 36/175.
- (S): `abs(K) = (sc/2)(1 - a/s - b/c)_+^2 >= sin(2 phi)/4 - a c - b s`, checked in 300 exact cases.
- (U): `abs(K) >= abs(K0) - (alpha + beta) S` (strip argument, correct).
- The ladder square has vertices (0,c), (s,0), (s+c,s), (c,c+s). It is admissible against
  `R1 = [-1,0] x [0,1]` and `R2 = [0,1] x [-1,0]`, and the void of `B_phi` is exactly
  `sin(2 phi)/4`, checked for 4 orientations.
- The voids of the two ladder configurations in `(0,S)^2` intersect exactly in K0.
- In (iii) the rectangles are unit squares, so a holder square is axis-parallel and has no
  orientation. The sharpness claim is therefore unaffected by the defect.

**How the hypothesis is verified on E1V.**

- C4 (and my A7, independently) takes the squares with positive-area intersection with the box
  `(alpha*, q) x (beta*, p)` of the frame built from the inscribed boxes of the flat squares 6/9
  and 16/12.
- They are exactly **{3,13}** and **{4,13}**. Their frame orientations coincide, giving a single
  orientation.
- The holders 6, 9, 16 and 12 do not meet the box: the slits are `alpha*, beta* = 1.52e-5`,
  including the overhang.
- (a)-(d) hold exactly, and K has zero-area intersection with all 17 squares.
- So the E1V corner values satisfy even the repaired hypothesis, and they are certified directly.

## 4. Item 3: Lemma 4 (sealed pocket)

**Verified.**

- Obstacle points are not in int Z, because `A = cl(int A)`. This holds for squares and for
  `R^2 \ (0,L)^2`.
- `gamma_j = O_j ∩ int Z` is an open chord with end points on ∂Z. A chord shorter than 1 joins
  adjacent edges (same edge, opposite edges and vertex cases all excluded). Its cap has area
  `uv/2 <= (u^2 + v^2)/4`.
- `M = int Z \ ∪ caps` is open and convex, and it misses ∂R. So either M lies in int R or M misses
  R. The union bound `abs(M) > abs(R)` excludes the first.
- The opening end points lie in obstacles, so an opening can never lie inside int Z.
- There is no gap for pockets touching the wall, for degenerate openings (g = 0), or for Z entirely
  inside R. The last is excluded because `abs(M) = 1 > abs(R)`.

**Notational slip (R5).** The last sentence sums `abs(O_j ∩ Z)` over closed squares. If O_j runs
along a common edge of two squares, then `sum_Z abs(O_j ∩ Z)` can exceed `abs(O_j)`. The argument
must use `abs(O_j ∩ int Z) = abs(gamma_j)`, which is what the cap bound gives. The statement stays
correct.

**Exact tests** (B3). 60 random contact pockets, with intruders whose vertex is pushed through M:
2,726 entering intruders, **0 violations**, 1,182 above 90% of the bound, maximum ratio
0.9999998 (the cap bound is nearly attained, as expected).

## 5. Item 4: Corollaries 5 and 6

**Corollary 5.**

- The CCW order of `0, p1, p2, v` holds: all turns are `>= 0`.
- Π lies in `{y >= 0}` and in `{(u-v).f^perp <= 0}`.
- The identities for `abs(Π)`, `abs(M)^2` and `abs(Π) - (abs(M)^2 + g^2)/4` hold (200 exact
  random cases).
- `max_b F = a^2 sin(2 delta)/4` at `b = a(s+c)`.
- Sharpness at tan delta = 3/4, a = 1/2: X, Y and Z are pairwise interior-disjoint, and
  `void(Π) = 3/50` exactly.

**Corollary 6.**

- `abs(M)^2 = 2a^2s^2 + 2gbs + g^2 <= 0.9999`, and the area condition is `<= 0.5195 + 0.02`.
- On an exact grid of 1,485 points (omega, a <= 7/10, g <= 1/100): maximum `abs(M)^2` 0.99414,
  maximum area term 0.5275, `b <= 0.99`, and the per-side bound `>= a^2 sin(2 omega)/4 - g/2`.
- Π+ and Π- are separated by the normal line through q0.
- `min(ā+^2 + ā-^2) >= 49/100`.
- `pi_c = (49/400)(24/25) - 1/1000 = 583/5000`.
- Central contact: X, Y, Z+ and Z- are pairwise interior-disjoint, and the void of `Π+ ∪ Π-` is
  exactly **3/25**.
- No hypothesis on other squares is needed, since Lemma 4 controls every intruder. Π lies in
  conv(points of X ∪ Y), which lies in `[0,L]^2`.

## 6. Item 5: Theorem 7 (charging)

- The pieces `P_k = R_k \ (T ∪ R_1 ∪ ... ∪ R_{k-1})` are pairwise disjoint and disjoint from the
  trapezoids.
- The covered area of `P_k`, a subset of `R_k`, is at most `min(c_k, abs(P_k))`.
- The regions lie in `[0,L]^2`, so the voids add up to at most `L^2 - n`.
- The wall bounds are voids of the trapezoids themselves (VOIDBUDGET, audited SOUND). No point is
  counted twice.
- Type (U) needs a clean triangle with a valid owner (Lemma 2 of VOIDBUDGET), with `c = 0` if the
  triangle is untouched. Type (W) needs `abs(A ∩ R) = 0` for the obstacles.
- Type (K) is sound only with the repaired Theorem 3 hypothesis (R2).
- Cosmetic: K is open while `R_k` is required to be compact. Use its closure; the boundary is null.

## 7. Item 6: Corollary 8

**Exact recomputation** (B6):

- `kappa = 36/175 - (6/5) eps + (7/4) eps^2 = 537289/2867200 = abs(K')`.
- `kappa_s = (6/25)(1 - 35 eps/12)^2 = 537289/2457600`. It is the minimum of the (S) area over 201
  exact orientations in the window, attained at the ends.
- `v0 = 87831/819400`, `ve = 23782/102425`, `pi_c = 583/5000`, and `pi_c > v0`, `kappa_s > kappa`.
- The table (k = 0..3, c in {0,1,2,4,6,8,10}) is **reproduced exactly**, including the corrected
  entry (k=2, c=1) = 21.
- `4 psi* = 4.86177 > 4.86124`.
- `L^2 - k psi(L,h*)` is increasing for k <= 4, since `d psi/dL <= h/2`.
- The clean-corner hypotheses (a)-(d) for both windows hold for p, q >= 4/5, w >= 1/2 and
  alpha, beta <= 1/64.

**Defect.** The clean-corner definition only asks that "every square meeting the box
`(eps0, 4/5)^2` has tilt >= t0". A tilted holder of R1 or R2 meets the box and passes. Then K' is
not void (A1; the eight E1V classes above). The proof step "By Lemma 1 and Lemma 2 no square of tilt
>= t0 meets K ⊇ K'" is false for the holder.

**Does this falsify Corollary 8 as stated?** Not on E1.

- `adv_cor8_family.py` builds every candidate feature on E1V/E1R:
  - 8 clean triangles;
  - 7 qualifying contacts;
  - 200 Corollary 5 pockets;
  - the sampled corner points of all 14 literal corner classes, in both kappa and kappa_s variants.
- It computes the exact maximum-weight pairwise interior-disjoint family, per component, by branch
  and bound, and verifies the result exactly.
- Result: **3.11801**, using 5 bogus kappa_s corners, which is below `V^2 - 17 = 4.86124`.
- With repaired corners only: 2.13431.
- The maximum is exact over the candidate set, but not over all continuous corner and pocket
  choices. The margin is 1.74, about eight corner values.
- No actual packing with L <= V is known in the literally stated domain. So the statement is not
  refuted, but it is **unproved as stated**. With R3 it is proved and the table is unchanged.

## 8. Item 7: E1V/E1R accounting and negative control

**Table 2** (`adv_e1v_accounting.py`) is recomputed with my own code throughout: my own MW
(VOIDBUDGET Lemma 3), clean triangles, corner frames and pocket geometry. The pocket geometry is
rebuilt from the definitions of Corollary 5, including the convex boundary order
`q0 -> p1 -> p2 -> v`. Results are **identical to 5 decimals** on E1V and E1R:

| Region | Certified | Actual |
|---|---|---|
| Walls (bottom/top/left/right) | 0.47273 / 1.10848 / 0.50632 / 0.63567 = 2.72321 | 2.75426 |
| 11 clean triangles | 0.81520 | 1.12919 |
| Corner 6/9 | 0.20976 | 0.20976 |
| Corner 16/12 | 0.18822 | 0.18822 |
| Pocket 15.1/3.2- | 0.11322 | 0.14647 |
| Pocket 3.2/7.0+ | 0.05829 | 0.05875 |
| Pocket 5.0/16.2+ | 0.02113 | 0.02607 |
| Pocket 15.1/3.2+ | 0.00187 | 0.00419 |
| Pocket 10.0/7.1- | 0.00118 | 0.07665 |
| **Total** | **4.13208 (85.00%)** | void in no region 0.26770 (E1R 0.26769) |

- Every piece is certified `<=` its actual void, and every piece's covered area is `<=
  min(c_k, abs(P_k))`.
- Every Corollary 5 hypothesis and every MW hypothesis (`h <= b + C`, no edge on `y = h`) holds
  exactly.
- Cosmetic: the "a = 1" of pocket 15|3 in Table 2 is the fraction a_frac. The actual a is t = 0.913.

**Negative control.**

- The printed numbers are reproduced: k = 0, m1 = 6, m2 = 2, 7 qualifying contacts worth 0.89275,
  pockets 0.33768, and a sum of 2.77519.
- **The corner enumeration is incomplete (R4).** In the repaired sense, E1V and E1R have **6** clean
  corner classes, not 2. The four extra ones are:
  - square 10 against the top wall;
  - the top wall against square 14;
  - the right wall against square 14;
  - the right wall against square 16.
  Each has its box met only by tilted squares (0, 5), and K' is exactly void there (A8c).
- There are also 8 classes that are clean only in the literal sense (section 3).
- E1 stays outside every domain: the best disjoint family is 2.13431 (repaired) or 3.11801
  (literal), below 4.86124.
- The general argument ("by Theorem 7, from any features") is valid for the repaired features only.
  At L = V the certified values of valid disjoint features cannot exceed `V^2 - 17`.

## 9. Repairs (exact text)

- **R1 (Theorem 3).**
  - (i): "No square X of the packing with orientation in [phi1,phi2] and
    `int X ∩ int R_1 = int X ∩ int R_2 = ∅` meets K."
  - (ii), (U), (S): add "and the obstacles containing R1, R2 do not meet K". This is automatic
    when they are the container complement or squares that do not meet the box
    `(alpha, q) x (beta, p)`.
- **R2 (Theorem 7, type K).** "an inner-corner region K of Theorem 3 whose (repaired) hypothesis
  holds".
- **R3 (Corollary 8).** A corner is clean if "R1, R2 as in Section 1 lie in obstacles that do not
  meet the box `(eps0, 4/5)^2`" (in addition to the existing conditions). The same applies to
  same-orientation corners. No constant or table entry changes. The E1V application satisfies R3.
- **R4 (negative control).** List the 6 repaired-clean corner classes of E1V/E1R. The conclusion
  is unchanged.
- **R5 (Lemma 4 proof).** Sum `abs(O_j ∩ int Z)`, not `abs(O_j ∩ Z)`.
- **R6 (cosmetic).** Close K in Theorem 7. Label a_frac in Table 2.

## 10. Replay (all exact; Python 3.12 standard library)

```
python teams/team-b/runs/20260922-01/struct-void2-adv/adv_corner_cex.py      # A1: 3 x "COUNTEREXAMPLE CONFIRMED" (<1 s)
python teams/team-b/runs/20260922-01/struct-void2-adv/adv_void2_checks.py    # B1-B6: "VERDICT (B-checks): PASS" (~40 s)
python teams/team-b/runs/20260922-01/struct-void2-adv/adv_e1v_accounting.py  # A7: Table 2 exactly, "A7  PASS"
python teams/team-b/runs/20260922-01/struct-void2-adv/adv_corner_scan.py     # A8: 14 corner classes per packing, 6 with holders off the box (~10 s)
python teams/team-b/runs/20260922-01/struct-void2-adv/adv_corner_void.py     # A8c: "PASS (repaired corners void, literal-only corners covered)"
python teams/team-b/runs/20260922-01/struct-void2-adv/adv_cor8_family.py     # A8b: 2.13431 / 3.11801 < 4.86124 (~3 min)
```

Files: `adv_kernel.py` (exact polygons, SAT, convex difference), `adv_regions.py` (triangles,
contacts, pockets, corner regions), plus the six scripts above.

## 11. Scope and remaining gap

- This audit certifies the repaired statements of VOID2 on their (thin) domains, and the E1V value
  4.13208 = 85.00%.
- Unaffected by the audit:
  - the producer's analysis that local forced-void lemmas cannot reach 100% on E1 (same-orientation
    interfaces);
  - the open question of the least unsigned-window corner void.
- G remains open.
