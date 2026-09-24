# PROOF.md: the si-20 free-disk argument (worker c14-si20-freedisk)

Plain text with formulas. No TeX engine was run. Every statement is a necessary condition in the direction
"configuration of the class ⟹ condition", unless it is stated as an exclusion.

## 0. Setting, constants, conventions

- Constants: `V = 11689/2500`, `s = 3937/4000`, `d = V − 4s = 3693/5000`, `γ = V − 4`, `ι = (1−s)/2`,
  `ε = 1/64`, `σ0 = 1 − d/64`, `EL = s + ι = 7937/8000`, `ER = 3s + d − ι = 147339/40000`,
  `MMIN = 1/128`, `MMAX = 41422/100000`, `R = 54310919/2^30`, `W0 = 5479/5000`.
- Squares are closed unit squares. Interiors are pairwise disjoint, and boundary contact is allowed. Chords are
  open. A packing at `L ≤ V` is treated as a packing in `[0,V]^2`, since only containment is used.
- **Class C14^c(H), H = {(1,1),(2,2)} (si 20).** Exactly three squares (the T squares) have unsigned tilt in
  `(1/64, π/4]`. The other fourteen (the A squares) have tilt `≤ 1/64`, and their core hole set is constantly
  `H`.
- **Fix** (MASTER_LEMMAS, master-accepted scoped C14 foundations): the core of cell `(k,l)` is
  `(p,p+s)×(q,q+s)` with `p ∈ [ks, ks+d]`, `q ∈ [ls, ls+d]`. The core is centred at the A square's centre
  `(X,Y) = (p+s/2, q+s/2)`, and every line through the open core meets the A square in an open chord of length
  `≥ 1` that contains the core chord (MASTER_LEMMAS, section "Cores and tokens").
- **Typing** (C14X.md sections 2–3, candidate: CONDITIONAL). The fat intervals of a T square lie in the live
  component `[EL, ER]`. Cell `0101` (both labels 1) gives `x − f/2 ≥ EL` and `x + f/2 ≤ 2s + d`, and the same
  in `y`. Cell `0202` gives `x − f/2 ≥ 2s` and `x + f/2 ≤ ER`, and the same in `y`. Here `f = w − γ(w²−1)`
  and `w = cos t + sin t`. Container (B1): `w/2 ≤ x, y ≤ V − w/2`.
- **Tilt parameter** `m = tan(t/2)`. Then `cos t = (1−m²)/(1+m²)` and `sin t = 2m/(1+m²)` exactly, and
  `t > 1/64` implies `m > 1/128`.

**The class 𝒦.** It consists of the tuples (14 A squares, T1, T2, D), where:
- the A squares have tilt `≤ 1/64` and cores satisfying Fix for `H`;
- T1 and T2 have tilt in `(1/64, π/4]`;
- T1 satisfies the 0101 typing rows and B1, and T2 satisfies the 0202 typing rows and B1;
- the 16 squares have pairwise disjoint interiors in `[0,V]^2`;
- D is an open disk of radius `1/2` with `D ⊂ [0,V]^2` and `D ∩ int Q = ∅` for all 16 squares.

The centre of D is written `p`.

**Reduction (Lemma 0).** Take a C14^c(H) packing that has T squares T1 in cell 0101 and T2 in cell 0202.
Let D be the inscribed disk of the third T square. Then the fourteen A squares, T1, T2 and D form an element
of 𝒦: D lies in the interior of the third square, which is interior-disjoint from the others and contained in
`[0,V]^2`. Uses: Fix, and typing (C14X, CONDITIONAL).

## 1. Consequences of Fix used for the A squares (all proved in MASTER_LEMMAS; re-derived here)

- **W1:** `ι ≤ p ≤ V − s − ι`.
- **W2:** two A squares in the same row satisfy `|ΔY| ≤ d` by Fix, so the S1 lemma gives `|ΔX| ≥ σ0`.
- **W+:** `p ≥ #(occupied cells left of k in row l)`, `p + s ≤ V − #(occupied right)`, and
  `p_b − p_a ≥ s + n`, where n is the number of occupied cells strictly between a and b in the row.
  The same holds for q along columns.

The **W+ boxes** are the longest-path bounds of this difference system (`fd_core.core_bounds`). Each chain is
included as a base row `X_b − X_a ≥ max(σ0, s+n)` (and the same in Y), which is valid in every element of 𝒦.

## 2. Lemma SL (slab): `Λ ≤ p_x ≤ V − Λ` and `Λ ≤ p_y ≤ V − Λ`, with `Λ = EL + 1843/5000`

Column 0 is full. For `x ∈ (d, ι + s)` every column-0 core `(p_0l, p_0l + s)` contains x, because
`p_0l ≤ d` (Fix) and `p_0l ≥ ι` (W1). So the vertical line at x meets the four column-0 A squares in four
pairwise disjoint open chords of length `≥ 1` inside `(0,V)`.

If `|x − p_x| < 1/2`, the chord of D on that line is an open interval of length `2√(1/4 − (x−p_x)²)`. It is
disjoint from those four chords and lies in `(0,V)`. Hence `4 + 2√(1/4 − (x−p_x)²) ≤ V`, that is,
`|x − p_x| ≥ e* = √(1−γ²)/2`.

Since `p_x ≥ 1/2 > d − e*`, this gives `p_x ≥ ι + s + e*`. The value `e_r = 1843/5000` satisfies
`(2e_r)² ≤ 1 − γ²` (checked exactly), so `e_r ≤ e*`. The same argument applies to column 3 and to rows 0 and 3.
**PROVED.**

## 3. Lemma SYM: reduction to `F' = {Λ ≤ x ≤ y, x + y ≤ V}`

Let D be the reflection `(x,y) ↦ (y,x)` and H the half-turn `(x,y) ↦ (V−x, V−y)`.

- D maps cell `(k,l)` to `(l,k)`, fixes H, maps the 0101 rows to the 0101 rows and the 0202 rows to the 0202
  rows, and preserves Fix.
- H maps cell `(k,l)` to `(3−k, 3−l)` and exchanges the two holes. Fix is preserved, because
  `V − ks − s − d = (3−k)s` and `V − ks − s = (3−k)s + d`. The 0101 rows of T1 become the 0202 rows of its
  image, because `V − (2s+d) = 2s` and `V − EL = ER`. So after relabelling T1 ↔ T2 the image is again in 𝒦.

Tilts and signs change (D reverses orientation), but every element of 𝒦 is mapped into 𝒦. The group
`{id, D, H, DH}` has F (the triangle `x ≤ y`, `x + y ≤ V`) as a fundamental domain. Hence it suffices to exclude
`p ∈ F ∩ [Λ, V−Λ]^2 = F'`. **PROVED.**

## 4. Lemma RC (rank cut from H16-R3, master-accepted)

In 𝒦, if T1 and T2 both have width `≤ W0`, then all sixteen squares have width `≤ W0`: the A squares have
width `≤ 1 + 1/64 < W0`. H16-R3 then says no free disk of radius 1/2 exists, a contradiction.

The function `w(m) = (1−m²+2m)/(1+m²)` is increasing on `[0, √2−1]`, and `w(R) < W0` (checked exactly). So
in 𝒦, `max(m1, m2) > R`, and the tilt box `[MMIN, R]^2` is excluded. **PROVED** (uses H16-R3).

## 5. Lemma CL (clearance cases): a closed unit square Q and a point P with `dist(P, Q) ≥ ρ`

Let Q have centre c and edge normals `u = R_θ e1`, `v = R_θ e2`. Put `α = u·(P−c)` and `β = v·(P−c)`. Then
`dist(P,Q)² = max(|α|−1/2, 0)² + max(|β|−1/2, 0)²`. If `dist ≥ ρ`, one of the following cases holds:

- `|β| ≤ 1/2`: then `|α| ≥ 1/2 + ρ` (options E(±,u)).
- `|α| ≤ 1/2`: then `|β| ≥ 1/2 + ρ` (options E(±,v)).
- Both exceed `1/2`: with `sa = sign α`, `sb = sign β`, the vector `w = (sa α − 1/2, sb β − 1/2)` has positive
  entries and `|w| ≥ ρ`. Its angle lies in some sector `[φ_j, φ_{j+1}]` of the six sectors of `[0, π/2]`.
  These are bounded by the rational unit vectors `e_j = unit(t_j)`, `t_j ∈ {0, .1317, .268, .4142, .5774, .7673, 1}`,
  where `unit(t) = ((1−t²)/(1+t²), 2t/(1+t²))`.

  Membership in the sector is `det(e_j, w) ≥ 0` and `det(w, e_{j+1}) ≥ 0`. For the rational unit vector
  `b_j = unit(tb_j)` inside the arc, `e·b_j ≥ κ_j := min(e_j·b_j, e_{j+1}·b_j)` for every unit e in the arc,
  because `e·b_j` is the cosine of the angle to `b_j`, which is monotone on each side of `b_j`. Hence
  `b_j·w ≥ ρ κ_j` (options V(sa,sb,j)).

Each option is a conjunction of rows of the form `(R_θ n0)·(P − c) ≥ c0` with fixed rational `n0` and `c0`.
**PROVED.**

The same lemma applies with P a variable point: a T square contains the disk of radius 1/2 about its centre,
which gives the tilt-free rows `dist(z_i, A) ≥ 1/2`. The **circle version** `|P − z| ≥ r` uses 24 cones of 15°
with the same cone and tangent rows (`FRAME_0` has no rotation uncertainty).

## 6. Lemma SAT (separation), with the support bounds of S2

Two convex polygons with disjoint interiors are separated by a line parallel to an edge of one of them. For unit
squares with normals n this gives `g n·(z2 − z1) ≥ h1(n) + h2(n)` for some edge normal n and `g = ±1`.

- **T vs A (Lemma S2 of ORBIT20, re-derived).** For n a normal of either square, the support half-width of the
  other square along n is `φ(Δ)/2`. Here Δ is the relative angle and `φ(Δ) = |cos Δ| + |sin Δ| ≥ W`, with
  W the lower bound computed in `Tilt._wlow`. Since φ is concave on `[0, π/2]`, it is minimised at the ends of
  `|σt − ψ| ∈ [t0 − ε, t1 + ε]`. The bounds use `cos ε ≥ 1 − ε²/2` and `sin ε ≤ ε`, and fall back to 1 when
  `sin t0 ≤ ε`. So `K = (1+W)/2`.
- **T vs T.** `K = 1/2 + φ_low/2`. Here φ_low is computed at the tilt-box corners. D = `σ1 t1 − σ2 t2` is
  monotone in each tilt, and φ is concave between consecutive multiples of `π/2`. The value 1 is used when D can
  vanish, which is decided by the signs of `sin D` at the corners.
- **A vs A.** `K = 1`.

**PROVED.**

## 7. Lemma ROT (realisation of a rotated row on a box)

The true orientation is `θ = θc + φ` with `|sin φ| ≤ smax` and `cos φ ≥ cmin`. For A squares: `θc = 0`,
`smax = 1/64`, `cmin = 1 − 1/8192`. For T squares: `θc = σ t(m_c)`, with smax and cmin given by the exact sines
and cosines of `t1 − t_c` and `t_c − t0`.

Put `n1 = R_θc n0` and `n1p = R_90 n1`. Then `(R_θ n0)·Δ = cos φ X + sin φ Y`, with `X = n1·Δ` and
`Y = n1p·Δ` linear. On a variable box, `X ∈ [Xl, Xh]` and `Y ∈ [Yl, Yh]`. The bounds are:

- `cos φ X ≤ X + (1−cmin) max(0, −Xl)`;
- `sin φ Y ≤ smax |Y| ≤ smax L(Y)`, where L is Y, −Y, or the chord of `|·|` over `[Yl, Yh]`.

Hence the condition `≥ c0` implies the exact linear row `X + smax L(Y) ≥ c0 − (1−cmin) max(0, −Xl)`, valid for
every configuration in the box. This keeps the rotation correlated between the two components of n: an earlier
interval-coefficient version lost about `|Δ|√2/64 ≈ 0.018` and was replaced. **PROVED.**

## 8. Certificates and the exclusion logic

**Job.** A job fixes:
- a p-box B with centre P and `ρ = 1/2 − h`, where `h² ≥` (half-diagonal)². Then every disk of radius 1/2
  centred in B contains the disk of radius ρ about P, so a free D centred in B gives `dist(P, Q) ≥ ρ` for
  every square Q;
- a cluster: a subset of the A squares and of `{T1, T2}`. Dropping squares weakens the system;
- for each T square in the cluster, a tilt box and a sign, or "tilt-free" (the T square is replaced by its
  inscribed disk).

**Variables and base system.** The variables are the A centres, in their W+ boxes, and the T centres, in their
B1 ∩ typing boxes taken in the weakest form over the tilt box. The base rows are the chains.

**Tree.** Branch nodes list all options of a disjunction (Lemmas CL, SAT). Spatial splits cover the parent box.
Leaves are one of:
- an empty box;
- an option with a row that is infeasible on the box;
- an exact Farkas combination `Σ_j min_{v∈box} S_j v_j > Σ y_i rhs_i` with `y ≥ 0`.

Every element of 𝒦 with `p ∈ B` and tilts in the job's boxes reaches a leaf whose rows it satisfies. That is a
contradiction.

**p-box closure.** For every sign pair, the union of the following covers `[MMIN, MMAX]^2` (checked by exact
elementary cells):
- the rank-cut box `[MMIN, R]^2` (Lemma RC);
- the strips of the single-T jobs (a T1 job with tilt box `[a,b]` and sign σ1 covers
  `{σ1} × [a,b] × {any σ2, m2}`);
- the boxes of pair jobs;
- the whole domain for tilt-free and A-only jobs.

**Global closure.** The p-boxes cover F' (exact elementary-cell test), and by Lemmas SL and SYM no element of 𝒦
exists. Consequently, CONDITIONAL on C14X typing: **no C14^c({(1,1),(2,2)}) packing at L ≤ V has T squares of
both cells 0101 and 0202.**

## 9. The final certificate (what was verified)

- **p-boxes:** 469 closed p-boxes (sides 1/8, 1/16, 1/32 and 1/64) cover F' (exact elementary-cell test). For each
  box:
  - the radius condition `(1/2 − ρ)^2 ≥ halfdiag^2` holds exactly;
  - for every sign pair, the union of the rank-cut box, the single-T strips and the all-tilt jobs covers
    `[MMIN, MMAX]^2`.
- **Job trees:** all 17,321 job trees were re-checked with exact rows re-derived from their headers: 2,413,019
  Farkas leaves and 15,279,793 dead-option leaves. The logs are out/verify_r01.log, out/verify_r2/*.log and
  out/verify_r3/*.log.
- **Conclusion:** by §§2–3, no element of 𝒦 exists. Hence, CONDITIONAL on the C14X typing, no C14^c(H) packing at
  `L ≤ V` has T squares of both cells 0101 and 0202.
