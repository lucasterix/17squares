# Adversarial audit of TEAM-B-R01-VOIDBUDGET

- Auditor: Team B worker `struct-void-adv`, round 20260922-01, checkout `codex/team-b`
  (HEAD 0270184, base c91f22d). Did not author the claim.
- Objects: `struct-void/VOID_BUDGET.tex`, `claim.json`, `REPORT.md`; the producer's
  `check_void_budget.py` was only read (one function, to explain a 0.004 table difference),
  never imported. All checkers here use my own exact kernel `adv_geom.py` (Fractions only).
- Overall verdict: **SOUND**. Lemmas 1-3, Remark 1, Theorem 4 and Corollary 5 hold as stated.
  I found no counterexample, exact or numerical. There are three cosmetic repairs (section 8),
  none of which changes a statement or a threshold.
- Scope: this is a certificate for the corollary's (thin) domain only. G stays open, and
  4.5625 is unchanged.

## 1. Verdicts

| Item | Object | Verdict |
|---|---|---|
| 1 | Lemma 2 (robust triangle): uniqueness, box step, Delta_sigma containment, beta | SOUND |
| 2 | Lemma 1 (axis-parallel corner triangle): far corner, rectangle, half bound, uniqueness | SOUND (sharp) |
| 3 | Lemma 3 (MW): section shift, 2 sum abs(J) bookkeeping, no double count with triangles | SOUND |
| 4 | Theorem 4 accounting: overlapping triangles, one near-axis square in several triangles, clean/untouched | SOUND (repair R1 is one missing sentence) |
| 5 | Corollary 5 constants v0, ve, psi(V,h*), thresholds, monotonicity in L | SOUND (exact recomputation matches) |
| 6 | E1 control (E1V, E1R): k = 0, m = 8, frame 2.72321, triangles 0.81114 | REPRODUCED exactly |

## 2. Item 1: Lemma 2 (robust corner triangle)

**Proof check, line by line**

- **Inclusion `Delta^- ⊆ Delta_sigma`.** For `|sigma| <= tau < t` both base angles
  `phi_A ∓ sigma` and `phi_B ± sigma` lie in (0, pi/2), because `t <= pi/4` and `tau < t`. A
  triangle on base e (on the side away from X) is the intersection of the two base-angle
  wedges, and the wedges are nested when the angles are. Correct.
- **Applying Lemma 1 in the rotated frame.** The frame of K is never parallel to e, since the
  relative angle lies in `[t - tau, t + tau]`, a subset of (0, pi/2). This gives
  `abs(K ∩ Delta^-) <= abs(K ∩ Delta_sigma) <= |Delta_sigma|/2 = sin(2 phi')/8` with
  `2 phi'` in `[2t - 2tau, 2t + 2tau]`, where `2t - 2tau > 0`. Hence `beta`. Correct.
- **The apex `O_sigma`.** The inscribed angle at B between O and `O_sigma` is `abs(sigma)`, so
  the chord on the Thales circle (diameter 1) is `sin(abs(sigma)) <= s`. Therefore
  `O_sigma` lies in `[-s, s]^2`. Since `min(a, b) = sin t > s`, `conv(A, B, O_sigma)` lies in
  `[-s, a] x [-s, b]`. Correct. `Delta_sigma` may leave the container, but it is only an
  auxiliary set; no area of it is ever counted.
- **Box step.** With `u_j = (cos sigma', sin sigma')` and `v_j = rot90(u_j)` (the leg
  directions `O_sigma -> A` and `O_sigma -> B`), and `-q` in `(s, 1 - 2s)^2`:
  `<-q, u_j> > s cos sigma' - (1 - 2s) s >= 0` holds iff `cos sigma' >= 1 - 2s`, which is
  true. Also `<-q, u_j> < (1 - 2s)(1 + s) <= 1`. The same holds for `v_j`. So
  `int K_j ⊇ k_j + (-1 + 2s, -s)^2`, a box of side `1 - 3s`. Correct.
- **Overlap.** The two boxes meet iff both coordinate differences are `< 1 - 3s`. We have
  `|dx| <= a + s` and `|dy| <= b + s`, and `max(a, b) + 4s = cos t + 4s < 1`. Correct. In the
  corollary's regime the slack is large: `cos t + 4 sin tau <= 0.8 + 0.0625`.
- `t(X) > tau` follows from the hypothesis, since `1 - cos tau <= 4 sin tau`. Correct.

**Exact attacks** (`attack_lemma12.py`, seeded; these are tests, not proofs):

- Owner X at 5 tilts from `t0` to 45 deg with `tan tau = 1/64`, and at 3 tilts with the
  stressed value `tan tau = 1/16`, where the hypothesis barely holds.
- Near-axis K at 5 rotations each, including near `+tau` and `-tau` (opposite signs). Each K
  has its far corner sampled in `Delta_sigma`, biased towards A, towards B and towards the
  midpoint of e, and is kept only if it is interior-disjoint from X and meets `int Delta^-`
  (exact separating-axis test).
- 7,007 such K; **764,291 pairs tested within the hypothesis, 0 interior-disjoint pairs.**
- The targeted extremal pairs (corners at distance 1e-3 from A and from B, all four sign
  combinations) all enter `int Delta^-`, and all overlap.
- 0 violations of Lemma 1 (far corner inside `Delta_sigma`, `<= |Delta_sigma|/2`) and 0
  violations of `beta`. The largest `abs(K ∩ Delta^-)/beta` seen is 0.9525, so `beta` is
  nearly attained.
- The box inclusion was checked exactly for 41 rational rotations with
  `abs(tan) <= 1/64`: 0 violations.
- Outside the hypothesis (information only): uniqueness still held in every sample. The
  hypothesis is sufficient, not sharp.

## 3. Item 2: Lemma 1 (axis-parallel case)

**Proof check**

- `O' = A + B` is at distance `ab <= 1/2` from the line AB, and its projection lies inside e,
  so `O'` is in `int X`. The open triangle `ABO'` is G, which lies in `int X`.
- The sliding argument gives `x1 <= a(1 - p_y/b) < a`. The choice of x is legitimate:
  `x > x0` because `p_x < a(1 - p_y/b)`.
- The corner `k = (x1, y1)` lies in Delta. Then `x0, y0 < 0` gives the rectangle
  `[0, x1] x [0, y1]`. AM-GM gives the bound `ab/4`.
- Uniqueness: `k` and `k'` both lie in `[0, a] x [0, b]` with `a, b < 1`.

**Triangles whose legs leave the container.** This cannot happen for the counted sets:
`Delta^-(X,e) ⊆ Delta(X,e) ⊆ bbox(X) ⊆ [0,L]^2`. Lemma 1 itself makes no reference to the
container. An edge e touching a wall changes nothing, because for `t > 0` no edge lies on a
wall.

**Sharpness.** Exact check: for `tan t = 3/4`, all 4 edges, with K's corner at the midpoint
of e, we get `abs(K ∩ Delta) = |Delta|/2` exactly, and K and X are interior-disjoint.

## 4. Item 3: Lemma 3 (MW mixed walls)

**Section shift.**
- On `[b, b + S]` the ends lie on the two edges through the lowest vertex, so the sections
  are nested increasing and contained in `I(b + S)`.
- On `[b + S, b + C]` both ends lie on edges with direction `(-S, C)`, so
  `I(y) = I(h) + kappa (h - y) d` as a translate.
- Hence `I(y) ⊆ I(h) + [0, kappa min(h - y, e)] d` and `abs(J) <= delta`.
- For `t = 0` the sections are constant, and `h < 1 <= b + 1`, so the edge case `h = b + 1`
  cannot occur.

**Bookkeeping.**
- `W(y) = W(h) ∪ [y, h) ∪ (L - h, L - y]`.
- The subtracted term is at least `sum_D |I_i(h) \ U_j I_j(y)|`, because the `I_i(h)` for i in
  D are interior-disjoint and contained in `W(h)`.
- `abs(I_i(h) ∩ I_j(y)) <= abs(I_i(h) ∩ J_j(y))`, because chords at height h are
  interior-disjoint. The line `y = h` crosses every interior, since `b < h < b + C + S`.
- Summing over i in D counts each `J_j` at most once. The second `abs(J)` is the covering
  term. Together these give `2 sum abs(J)`.
- `∫_0^h min(h - y, e) dy = eh - e^2/2`, using `e <= h`. Correct.

**No double counting.** For i in D, `d_i` is void inside `I_i(h) x [0, h]`, which lies in
`T_b(h)`. Theorem 4 counts triangle void only in `U \ T`, and `T_w` and `U \ T` are
interior-disjoint. Within the lemma, `h g` and `d_i` live over disjoint x-sets
(`W(h) \ U I(h)` versus `I_i(h)`).

**Remark 1 (HALFVOID re-proof)** was re-derived:
- chord `(y - b)/(SC) <= (y/h) |I(h)|` for `y <= h <= S`;
- `sum |I(h)| <= L`;
- `∫ (L - 2y - min(yL/h, L - 2y)) dy = L^2 h / (2(L + 2h))`.

Correct.

**Exact attacks** (`attack_lemma3.py`, plus a coverage run in the same session):
- Configurations were built by dropping squares vertically until they touch the floor or an
  earlier square (exact Minkowski-difference drop heights). This produces contacts, leaning
  squares, non-apex bands (`e > 0`) and corner squares with `I(h)` outside `W(h)`.
- Mixed, mid, large and near-axis tilts; `h` in {0.3, 0.5, 0.6686, 0.7, 0.75, 0.9}. The
  hypothesis `h <= b + C` was checked exactly for each test.
- **383 (configuration, h) tests: 0 violations.** A further 490 tests (420 with some
  `e_i > 0`, 421 with non-D squares) also gave 0 violations; the minimum slack with
  `e > 0` is 0.0025.
- Remark 1: 68 all-apex tests, 0 violations.

## 5. Item 4: Theorem 4 accounting

**The accounting is correct.**
- Covered area of `U \ T` = `sum_i |X_i ∩ (U \ T)|`, because the squares are
  interior-disjoint.
- For near-axis `X_i`: `<= sum_C |X_i ∩ (Delta^- \ T)|`. Swap the sums. For each C at most one
  near-axis square has positive area (Lemma 2, whose owner is in the packing), and it covers
  at most `min(beta, |Delta^- \ T|)`.
- **Overlapping triangles** and **one square in several triangles** only make the subtraction
  larger. That is conservative, so no disjointness is needed.
- Tilted squares contribute `c_tilt` by definition.
- **Clean case:** a tilted square with positive area in `U \ T` must meet some `int Delta^-`,
  so it is that triangle's owner, which is impossible (the triangle lies across e). Hence
  `c_tilt = 0`.
- **Untouched case:** the near-axis cover is 0, so the min term can be dropped.

**"clean", "untouched" and "m" are well defined.**
- "clean" and "untouched" are properties of a single triangle in a given packing.
- Corollary 5 is an **existential** statement over families: the packing is excluded if
  *some* choice of k walls and pairwise interior-disjoint clean triangles satisfies the
  inequality. So m is simply the size of a chosen family, and the relevant maximum is finite
  (at most 68).
- Same-square triangles are disjoint, since they sit in distinct corners of `bbox(X)`.

**Exact attacks** (`attack_thm4.py`):
- The inequality `void(U \ T) >= |U \ T| - sum_C min(beta, |Delta^- \ T|) - c_tilt` was tested
  directly. T is four wall trapezoids of random heights and C is all triangles with
  `cos t + 4 sin tau < 1`. The min term is dropped only for triangles met by no square.
  Unions are computed by pruned inclusion-exclusion.
- **116 dense configurations** (60 mixed drops, 56 "valley" drops with near-axis squares
  dropped between tilted ones). 84 have overlapping triangles and 6 have a near-axis square
  inside 2 or more triangles. **0 violations.**

## 6. Item 5: Corollary 5 constants (`check_constants.py`, exact)

- `sin 2tau = 128/4097` and `cos 2tau = 4095/4097`; `sin 2t0 = 24/25` and `cos t0 = 4/5`.
- `ve = (24/25 - 128/4097)/4 = 23782/102425` and `v0 = ve - 1/8 = 87831/819400`. Both
  confirmed.
- `16 sin^2 tau = 16/4097 < 1/25`, so `cos t + 4 sin tau < 1` on `[t0, pi/4]`.
- `|Delta^-| >= ve`: the numerator is positive, `0 < cos 2tau <= 1`, and `sin 2t` is
  increasing on `[t0, pi/4]`. Also `beta <= 1/8` and `2 h*^2 <= 1`.
- `psi(V, h*) = 456763186303/375800000000 ≈ 1.215442220` and
  `V^2 - 17 = 30382721/6250000 = 4.86123536`.

**Thresholds, recomputed exactly:**

| k | least m1 | margin at m1 | margin at m1 - 1 |
|---|---|---|---|
| 4 | 0 | +0.000534 | – |
| 3 | 12 | +0.071 | -0.036 |
| 2 | 23 | +0.035 | -0.072 |
| 1 | 35 | +0.106 | -0.00135 |
| 0 | 46 | +0.069 | -0.038 |

All match the producer's thresholds. The k = 1 threshold misses 34 by only 0.00135, and the
k = 4 branch has margin 0.000534. Both are harmless because everything is exact.

**Monotonicity.** The derivative is `2L - k (h/2)(L^2 + 4hL)/(L + 2h)^2 >= 2L - 2h > 0`, since
the fraction is at most 1. Confirmed, and also checked on an exact grid of `[4, V]`. The
enclosure direction is correct: `f(L) <= f(V)` for `L <= V`, and the void bound is
`f(L) >= m1 v0 + m2 ve`.

## 7. Item 6: E1 control (`check_e1v.py`, exact, E1V and E1R give identical figures)

**Admissibility.** Both packings are admissible, checked exactly with my own separating-axis
code.

**k = 0.** Squares with `sin t < h*` in each strip:
- bottom: {2, 9, 11, 12}
- top: {0, 1, 7, 10, 14}
- left: {1, 2, 6, 15}
- right: {5, 11, 14, 16}

**Tilt classes.** Near-axis: {1, 2, 6, 9, 10, 11, 12, 14, 15, 16}. Tilt `>= t0`:
{0, 3, 4, 5, 8, 13}. Square 7 is below `t0`.

**Triangles.**
- 28 triangles satisfy `cos t + 4 sin tau < 1`; 11 of them are clean.
- **Clean with owner tilt `>= t0`: 8, pairwise disjoint.** Six are half-filled: 0/e1 by 14,
  0/e2 by 10, 3/e3 by 6, 4/e0 by 16, 13/e0 by 12, 13/e3 by 9. Two are untouched: 5/e0 and
  5/e1.
- The corollary value is `6 v0 + 2 ve = 1.107515`, against `4.861235`. **E1 lies outside
  every branch.** Every admissible family is a subfamily of these 8, so this is the maximum.
- Check for E1 itself (float, E1 at U, which differs from E1V by less than 1e-4 in
  position): the smallest intrusion into a touched triangle of a tilt `>= t0` square is
  0.01268 (22 of 24 are touched). The strip memberships are flush contacts. The
  classification therefore carries over, and E1 is outside too. The conditions are invariant
  under the square's symmetries.

**Frame (MW), all hypotheses true exactly:**

| wall | bound | actual void |
|---|---|---|
| bottom, h = 7/10 | 0.47273 | 0.47275 |
| top, h = h* | 1.10848 | 1.10849 |
| left, h = 3/4 | 0.50632 | 0.50634 |
| right, h = h* | 0.63567 | 0.66668 |
| **total** | **2.72321** | **2.75426** |

This reproduces the producer's figures.

**Triangles.**
- Over the 11 clean triangles: `|U \ T| = 1.91906` and the actual void is 1.12919.
- Theorem 4 **as stated** (min term dropped for the two untouched triangles) gives
  **0.81520**. The producer's 0.81114 is reproduced exactly when the min term is also
  subtracted for the untouched triangles. That is a valid but weaker bound. Their Bonferroni
  correction is 0 here, since the 11 clean triangles do not overlap.
- Certified total: 3.53841 by the theorem as stated, versus the producer's 3.53435. Both are
  at most 4.86124.
- Decomposition: void in (all 28 `Delta^-`) minus T is 1.48019 (= 1.12919 + 0.35099), and
  "elsewhere" is 0.62679. Both reproduced.

## 8. Repairs (cosmetic; no statement or threshold changes)

- **R1 (Theorem 4 proof).** The step "`L^2 - n` is at least the sum of the region voids"
  needs every counted region to lie in `[0,L]^2`. It does, but the proof never says so. Add:
  "`Delta^-(X,e) ⊆ Delta(X,e) ⊆ bbox(X) ⊆ [0,L]^2`, and the trapezoids lie in `[0,L]^2`."
- **R2 (table in section 5 and REPORT).** The triangle row 0.81114 (total 3.53435) is the
  conservative variant: it keeps the min term for the untouched triangles 5/e0 and 5/e1.
  Theorem 4 as stated gives 0.81520 (total 3.53841). Either state that the row is
  conservative or update it. The obstruction arithmetic (1.32688 unexplained) changes to
  1.32283 if the row is updated.
- **R3 (wording).** "tilt >= 41.96 deg" rounds `asin(h*) = 41.9591 deg` upwards. The formal
  condition is `sin t >= h*`; say "about 41.96 deg".

## 9. What I tried that failed to break it

- Two near-axis squares of opposite tilt sharing `Delta^-`: impossible, with slack
  `1 - cos t - 4 sin tau >= 0.1375` in the corollary's regime.
- Triangles leaving the container: impossible (R1).
- An MW shift or `J` overlap exceeding `2 sum abs(J)`: none in 873 dense exact tests.
- Double counting of shoulder void with triangles: excluded by construction.
- Overlapping triangles, or one near-axis square in several triangles: the subtraction is
  only ever too large, never too small.
- Constant rounding: everything is exact.
- An E1 copy inside a branch: 1.1075 against 4.8612.

No admissible configuration violating Theorem 4 or Corollary 5 was found, and the proofs
close.

## 10. Remaining gap and caveats

- The corollary's domain is thin, and I did not check whether it is non-empty. A branch
  needs at least 12 pairwise-disjoint clean triangles of squares tilted at least 36.87 deg
  (k = 3), or at least 46 (k = 0).
- G stays open. Everything outside the thresholds, including all E1-like packings, is
  untouched.
- My randomized tests are tests, not proofs. The verdicts rest on the line-by-line proof
  checks above.
- Kernel note (honesty): my first E1V triangle run showed an impossible void (larger than
  the total) because of a bug in my own `clip_convex` with an empty clipper. After the fix
  (return empty) all figures agree with the producer's. All results above are post-fix.

## 11. Replay (run from the repo root; Python 3.12 stdlib)

```
python teams/team-b/runs/20260922-01/struct-void-adv/check_constants.py   # VERDICT: PASS (<1 s)
python teams/team-b/runs/20260922-01/struct-void-adv/check_e1v.py        # VERDICT: PASS (E1 outside every branch of Corollary 5) (~1 s)
python teams/team-b/runs/20260922-01/struct-void-adv/attack_lemma3.py     # 383 tests, 0 violations; 68 all-apex; VERDICT: PASS (~4 s)
python teams/team-b/runs/20260922-01/struct-void-adv/attack_thm4.py       # 116 configs, 0 violations; VERDICT: PASS (~18 s)
python teams/team-b/runs/20260922-01/struct-void-adv/attack_lemma12.py    # LEMMA12 FAILS: 0; VERDICT: PASS (~5 min)
```

`adv_geom.py` is the shared exact kernel (separating-axis test, convex clipping,
`Delta`/`Delta^-` construction). None of these scripts imports anything from `struct-void/`.
