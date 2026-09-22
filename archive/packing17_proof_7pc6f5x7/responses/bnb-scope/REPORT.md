# bnb-scope: a sound interval branch-and-bound for square packing, and an honest
# scope accounting for n = 17

Worker: bnb-scope.  WORKDIR `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/bnb-scope`.
Labels: **PROVED** / **COMPUTED_RIGOROUS** (exact or interval arithmetic) /
**COMPUTED_HEURISTIC** (floating point, sampling) / **CONJECTURED** / **REFUTED**.

> **This report does not prove G.**  It delivers (A) a sound, adversarially
> tested engine together with the reduction lemmas it uses, each proved, and
> (B) a measured, honest account of exactly how little of the 51-dimensional
> configuration domain that engine can exclude at n = 17, plus a cost
> extrapolation derived from measurements rather than from optimism.

---

## 1. The exact statements established

### 1.1 Statements about the geometry (inputs to the engine; all PROVED here)

**Lemma SEP (PROVED, §3.1; independently cross-checked exactly, §5.2).**
Let `Q = [-1/2,1/2]^2`, `S(a,θ) = a + R_θ Q`, `u_θ = (cos θ, sin θ)`,
`v_θ = (-sin θ, cos θ)`, `w(t) = |cos t| + |sin t|`.  For all `a_1,a_2 ∈ R^2`
and all real `θ_1, θ_2`:

    int S(a_1,θ_1) ∩ int S(a_2,θ_2) = ∅
      ⟺  ∃ o ∈ {1,2}, ∃ m ∈ {±u_{θ_o}, ±v_{θ_o}} :
             m · (a_{o'} − a_o)  ≥  ( 1 + w(θ_1 − θ_2) ) / 2 ,   o' = 3−o.

Quantifiers are unrestricted: arbitrary real angles, arbitrary centres; the
inequality is **weak**, so configurations in contact (equality) are separated,
i.e. admissible.

**Lemma ALG (PROVED, §3.2).**  With `θ_k ∈ [0,π/2]`, `t_k = tan(θ_k/2) ∈ [0,1]`,
`C_k = 1−t_k^2`, `S_k = 2t_k`, `D_k = 1+t_k^2`, `(dx,dy) = a_2 − a_1`, the eight
inequalities of Lemma SEP are equivalent to the eight **integer-coefficient
polynomial** inequalities

    ε ( C_1 dx + S_1 dy ) D_2 ≥ (1+t_1t_2)(1+t_1t_2+|t_2−t_1|)      (owner 1, axis u)
    ε (−S_1 dx + C_1 dy ) D_2 ≥ (1+t_1t_2)(1+t_1t_2+|t_2−t_1|)      (owner 1, axis v)
    ε (−C_2 dx − S_2 dy ) D_1 ≥ (1+t_1t_2)(1+t_1t_2+|t_2−t_1|)      (owner 2, axis u)
    ε ( S_2 dx − C_2 dy ) D_1 ≥ (1+t_1t_2)(1+t_1t_2+|t_2−t_1|)      (owner 2, axis v)

with `ε = ±1`.  In particular the whole separation predicate is **rational** in
the coordinates `(x_i,y_i,t_i)`; no transcendental function occurs anywhere in
the engine.

**Lemma CONT (PROVED, §3.3).**  `S(a,θ) ⊆ [0,L]^2 ⟺ w(θ)/2 ≤ x ≤ L − w(θ)/2`
and `w(θ)/2 ≤ y ≤ L − w(θ)/2`.  With `t = tan(θ/2)`, `w = (1+2t−t^2)/(1+t^2)`,
which is unimodal on `[0,1]` with `w(0)=w(1)=1` and max `√2` at `t=√2−1`.

**Lemma DIST (PROVED, §3.4).**  If `|a_1 − a_2| < 1` then the interiors meet.
(Every separating inequality forces `|a_1−a_2| ≥ (1+w)/2 ≥ 1`.)

**Lemma R1–R3 (PROVED, §3.5).**  (R1 relabelling) every admissible packing has a
relabelling with `x_1 ≤ … ≤ x_n`; (R2 dihedral) every admissible packing has a
`D_4`-image whose centre-centroid lies in `{0 ≤ Σy_i ≤ Σx_i ≤ nL/2}`, and
relabelling preserves the centroid, so R1 and R2 may be imposed simultaneously;
(R3) `R_{π/2}Q = Q`, so `θ_i` may be taken in `[0,π/2]`, i.e. `t_i ∈ [0,1]`.

**Lemma MONO (PROVED).**  Infeasibility at `L'` implies infeasibility at every
`L ≤ L'`.  (Used to justify running the engine at `L' = nextafter(L,+∞) ≥ L`,
so the floating-point container is never smaller than the intended one.)

### 1.2 The soundness theorem for the engine

**Theorem ENGINE (PROVED, §4.4; implementation adversarially tested, §5).**
If the engine reports `INFEASIBLE` for `(n, L)` then there is **no** admissible
packing of `n` unit squares in `[0,L]^2` — for arbitrary real angles, with
contacts allowed, and including every degenerate/touching configuration.
If the engine reports `BUDGET-EXHAUSTED` with excluded measure `κ`, then the
explicit finite union `X` of closed boxes it emitted satisfies: `X` contains no
admissible packing, and `μ(X) ≥ κ` (μ defined in §6.1).

### 1.3 The n = 17 results (this is the honest part)

**S1 (COMPUTED_RIGOROUS).**  At `L = 93/20 = 4.65`, the engine emitted (two
runs, two branching rules) `4 321 179` resp. `608 840` pairwise-disjoint boxes,
each proved to contain no admissible 17-square configuration, of total measure
`1.084 × 10^-19` resp. **`7.3855 × 10^-5`** of the configuration domain (240 s
each; the shallow-pruning branching rule is far better for measure, the uniform
one far better for reaching the hard configurations).  The best rigorous
excluded measure obtained at n = 17 is therefore `7.39 × 10^-5`.

**S2 (COMPUTED_RIGOROUS, elementary, no branch-and-bound).**  At
`L = 93/20` the *explicit closed-form* region

    E* := {∃ i : centre a_i ∉ [1/2, L−1/2]^2}  ∪  {∃ i≠j : |a_i − a_j| < 1}

contains no admissible packing, and `μ(E*) ≥ 1 − 2.836972 × 10^-6`
(exact rational computation, §6.2).  At `L = U − 10^-6`: `≥ 1 − 2.98489 × 10^-6`.
**The closed-form region beats the branch-and-bound by thirteen orders of
magnitude in measure.**  Measure is therefore a near-worthless progress metric
here, and I say so rather than reporting the 13 orders as progress.

**S3 (COMPUTED_RIGOROUS + COMPUTED_HEURISTIC normalisation).**  Define the
*depth-D exclusion region* `X_D` (§6.3): the union of the boxes pruned along
root-paths of length ≤ D of the engine's (deterministic) bisection tree.  Every
box of `X_D` is rigorously excluded (COMPUTED_RIGOROUS).  Measured by Monte
Carlo (COMPUTED_HEURISTIC) at `L = 4.65`:
`X_D` contains 3.8 % of the hard-core reference set `R` at `D = 100`,
31 % at `D = 130`, 54 % at `D = 160`, 96 % at `D = 190`, and **100 % of all
3000 samples by `D = 224`**; at `L = U − 10^-6` the same samples reach 99.8 %
at `D = 214` and 100 % by `D ≤ 300` (0 survivors).  All 60 locally overlap-minimal ("hard") configurations
found at `L = 4.65` are excluded, by depth `≤ 234`.

**S4 (COMPUTED_HEURISTIC, measured cost extrapolation, §7).**  Using the exact
identity `#leaves = E_{p∼μ}[ 2^{D(p)} ]` and 4000 uniform samples:
`#leaves ≈ 7.9 × 10^45` at `L = 4.65` and `≈ 3.0 × 10^45` at `L = U − 10^-6`
(these are tail-dominated, hence *under*-estimates).  At the measured engine
throughput for n = 17 (1.8 × 10^4 nodes/s) that is `≥ 10^34` years.

**S5 (REFUTED as a source of evidence).**  My own local overlap-minimisation at
`L = 4.65` found no packing (best squared-overlap penalty 2.22 × 10^-2 over 60
random starts).  This is **not** evidence that 4.65 is infeasible: the identical
search at `L = 4.6756 > U`, where a packing provably exists [E], also failed
(best penalty 4.15 × 10^-2).  The search has **zero** discriminating power and I
report it as such.  No packing at 4.65 was certified; its infeasibility remains
an open hypothesis, neither supported nor refuted by this work.

---

## 2. The proof obligation these statements support

* **Lemmas SEP, ALG, CONT, DIST, R1–R3, MONO** are infrastructure for **G**
  (and reusable by any other route): they turn "admissible packing" into a
  finite Boolean combination of polynomial inequalities with integer
  coefficients in 3n rational variables, with all quantifiers explicit and all
  boundary cases (contacts, degenerate placements, arbitrary real angles)
  decided the right way.
* **Theorem ENGINE** is a decision procedure for the *sub*-obligation
  **G(region)**: "no admissible packing of 17 unit squares in `[0,L]^2` has its
  configuration in the explicit region `X`".
* **S1–S3** are instances of **G(region)** with explicit `X`.
* **S4** is the honest verdict on whether iterating **G(region)** can ever reach
  **G**: with this mechanism, no.

**None of S1–S4 is G, and none of them implies G.**  All of them can be true
while a packing below `U` exists elsewhere in the domain; §8 says exactly what
additional theorem is missing.

---

## 3. Proofs of the geometric lemmas

### 3.1 Lemma SEP

*Support function.*  `R_θ Q = {α u_θ + β v_θ : |α|,|β| ≤ 1/2}`, so for a unit
vector `m`, `h_{S(a,θ)}(m) = m·a + (|m·u_θ| + |m·v_θ|)/2 = m·a + w(φ_m − θ)/2`,
where `φ_m` is the angle of `m` (use `|cos| + |sin|` and the evenness and
π/2-periodicity of `w`).

*Step 1.*  Put `C := S_1 + (−S_2)`.  Since `Q = −Q` and `R_θ(−Q) = −R_θ Q`, we
have `−S_2 = S(−a_2, θ_2)`, so `C` is a Minkowski sum of two unit squares: a
convex polygon.  `int S_1 ∩ int S_2 ≠ ∅ ⟺ 0 ∈ int S_1 − int S_2`.  The set
`int S_1 − int S_2` is open, convex, non-empty and its closure is `C`; for an
open convex set `U`, `int(cl U) = U`; hence `int S_1 − int S_2 = int C`.  So
`int S_1 ∩ int S_2 = ∅ ⟺ 0 ∉ int C`.

*Step 2.*  `0 ∉ int C ⟺ ∃` unit `m` with `h_C(m) ≤ 0`.  (⇐) is immediate.
(⇒) is the supporting/separating hyperplane theorem for the convex body `C` and
the point `0 ∉ int C`.

*Step 3 (the separating axis is an edge normal).*  The normal fan of a Minkowski
sum is the common refinement of the normal fans of the summands, so every edge
normal of `C` lies in `N := {±u_{θ_1}, ±v_{θ_1}, ±u_{θ_2}, ±v_{θ_2}}`.  Assume
`0 ∉ int C`.  If `0 ∉ C`, let `p` be the nearest point of `C` to `0`; then
`m := −p/|p|` satisfies `m·y ≤ m·p = −|p| < 0` for all `y ∈ C`, so
`h_C(m) = m·p` and `m ∈ N_C(p)`.  If `0 ∈ ∂C`, take `p := 0` and a supporting
normal `m ∈ N_C(0)` with `h_C(m) = 0`.  In both cases `p ∈ ∂C`, `m ∈ N_C(p)`,
`h_C(m) = m·p ≤ 0`.  If `N_C(p)` is a ray, `m` *is* an edge normal, done.
Otherwise `p` is a vertex and `N_C(p) = cone(n_1,n_2)` with `n_1,n_2 ∈ N` the
outward normals of the two edges at `p`; both satisfy `h_C(n_k) = n_k·p`.
Writing `m = αn_1 + βn_2` with `α,β ≥ 0` gives
`α(n_1·p) + β(n_2·p) = m·p ≤ 0`, so `h_C(n_k) ≤ 0` for some `k`.  Hence some
`m* ∈ N` has `h_C(m*) ≤ 0`.
*(A two-dimensional convex polygon has exactly two edges at each vertex, so
these are all the cases.)*

*Step 4 (evaluate).*  For `m = ±u_{θ_1}` or `±v_{θ_1}`,
`h_C(m) = m·(a_1−a_2) + w(0 or π/2)/2 + w(φ_m−θ_2)/2
        = m·(a_1−a_2) + (1 + w(θ_1−θ_2))/2`,
using `w(0)=w(π/2)=1` and that `w` is even and π/2-periodic.  So
`h_C(m) ≤ 0 ⟺ (−m)·(a_2−a_1) ≥ (1+w(θ_1−θ_2))/2`, and `−m` ranges over the same
four vectors.  Same computation for owner 2.  ∎

### 3.2 Lemma ALG

Weierstrass: `cos θ = C/D`, `sin θ = S/D`.  For `θ_1,θ_2 ∈ [0,π/2]`,
`Δ := θ_1−θ_2 ∈ [−π/2,π/2]`, so `cos Δ ≥ 0` and `w(Δ) = cos Δ + |sin Δ|`.  Now
`cos Δ = (C_1C_2+S_1S_2)/(D_1D_2)` and
`sin Δ = (S_1C_2−C_1S_2)/(D_1D_2)` with
`S_1C_2 − C_1S_2 = 2(t_1−t_2)(1+t_1t_2)`, and
`D_1D_2 + C_1C_2 + S_1S_2 = 2 + 2t_1^2t_2^2 + 4t_1t_2 = 2(1+t_1t_2)^2`.  Hence

    D_1 D_2 (1 + w(Δ)) = 2 (1+t_1t_2) ( 1 + t_1t_2 + |t_1−t_2| ).

Multiplying `m·(a_2−a_1) ≥ (1+w)/2` (with `m = u_{θ_1} = (C_1,S_1)/D_1`) by
`D_1D_2 > 0` and halving gives exactly the first displayed inequality of §1.1;
the others are identical computations.  Note `1+t_1t_2 > 0` always, so no sign
case-split is introduced. ∎

### 3.3 Lemma CONT

`S(a,θ) ⊆ {z : z·e ≤ c}` iff `h_{S(a,θ)}(e) ≤ c`; `[0,L]^2` is the intersection
of the four half-planes with normals `±e_1, ±e_2`; and
`h_{S(a,θ)}(±e_k) = ±a_k + (|cos θ|+|sin θ|)/2`. ∎
Unimodality of `w(t) = (1+2t−t^2)/(1+t^2)` on `[0,1]`:
`w'(t) = (2 − 4t − 2t^2)/(1+t^2)^2`, which vanishes only at `t = √2−1`, is
positive before and negative after. ∎

### 3.4 Lemma DIST

Each of the eight inequalities has the form `m·(a_{o'}−a_o) ≥ (1+w(Δ))/2` with
`|m| = 1` and `w ≥ 1`, hence implies `|a_1−a_2| ≥ 1`.  Contrapositive. ∎

### 3.5 Lemmas R1–R3

R1: the admissibility conditions are invariant under permuting indices; sort by
`x`.  R2: the isometry group of `[0,L]^2` is `D_4` (order 8); it maps admissible
packings to admissible packings at the same `L`, and acts on the centroid
`(Σx_i, Σy_i)/n` by the same linear action; the closed triangle
`T = {(X,Y) : 0 ≤ Y ≤ X ≤ L/2}` is a fundamental domain of that action on
`[0,L]^2` (area `L^2/8`, and every orbit meets it), so some `D_4`-image has its
centroid in `T`.  Relabelling does not move the centroid, so R1 may be applied
afterwards.  R3: `R_{π/2}Q = Q`, hence `S(a,θ+π/2) = S(a,θ)`; the engine uses
the closed range `t ∈ [0,1]` (i.e. `θ ∈ [0,π/2]`), a superset of a fundamental
domain, which is sound. ∎

---

## 4. The engine

Source: `bnb.rs` (one file, no dependencies); binaries `bnb` … `bnb5`
(`bnb5` = final).  Variables: `x_i, y_i ∈ [0,L]`, `t_i = tan(θ_i/2) ∈ [0,1]`,
`i = 1..n`; a *box* is a product of intervals in those `3n` coordinates.

### 4.1 Arithmetic

Interval arithmetic in `f64` with **outward rounding by one ulp after every
operation** (`nx_dn`/`nx_up` by bit manipulation).  Since IEEE-754 `+ − ×` are
correctly rounded, the true result of each endpoint operation lies within one
ulp of the computed value, so the widened interval encloses the true range.
All expressions evaluated are the **integer-coefficient polynomials of Lemma
ALG**, plus one interval absolute value (whose interval extension is exact), so
no transcendental evaluation ever enters a decision.

### 4.2 Pruning (all tests are "rigorous upper bound `< 0`", never `≤ 0`)

1. **Containment narrowing** (Lemma CONT): `x_i, y_i ← [w_min(T_i)/2, L−w_min(T_i)/2]`,
   where `w_min(T_i)` is a rigorous lower bound of `w` on the `t_i`-interval,
   computed at the two endpoints (legitimate by unimodality).  Empty ⇒ prune.
2. **Angle cut**: if `w_min(T_i) > 2·min(x_i^hi, L−x_i^lo, y_i^hi, L−y_i^lo)` ⇒ prune.
3. **Symmetry** (only in `prove` mode; Lemmas R1, R2): sort-narrowing on the
   `x_i`, and the two centroid inequalities.
4. **Pairwise separation** (Lemmas SEP+ALG): for each pair, evaluate the 8
   polynomial slacks over the box; if *all* 8 rigorous upper bounds are `< 0`,
   the pair overlaps at every configuration of the box ⇒ prune.
5. **Half-plane propagation**: if exactly one of the 8 disjuncts is possible on
   the box, that inequality must hold for every admissible configuration in the
   box; it is propagated to the centre intervals by rigorous interval division.

Because pruning requires strict negativity, a configuration in contact
(slack = 0) is **never** pruned; weak separation is handled correctly by
construction, not by an epsilon.

### 4.3 Branching

Choose the pair with the smallest maximum slack (the nearest to a proof of
overlap) and bisect the widest of its six variables; **unless** that width is
below one quarter of the globally widest variable, in which case bisect the
globally widest.  The fallback is not cosmetic: without it the search
*livelocks* on a near-contact pair with small positive slack and refines it to
`f64` resolution forever (measured: with the naive rule only 4/60 of the hard
n = 17 configurations were ever excluded; with the fallback, 60/60).

### 4.4 Proof of Theorem ENGINE

(i) By R1–R3 and CONT every admissible packing has a representative in the root
box.  (ii) The nominal bisection cells of the leaves cover the root box (each
node is split into two closed halves).  (iii) Each narrowing step preserves the
invariant "the current box contains every normalised admissible configuration of
the node's nominal cell": containment narrowing removes only configurations
violating CONT; symmetry narrowing removes only non-normalised ones; half-plane
propagation removes only configurations violating an inequality that Lemma SEP
forces.  (iv) Each prune test, applied to the narrowed box, certifies that the
narrowed box contains no admissible configuration: emptiness ⇒ CONT violated
everywhere; the angle cut ⇒ CONT violated everywhere; all-8-slacks-negative ⇒
by Lemma SEP the pair overlaps everywhere.  Hence the nominal cell of a pruned
leaf contains no normalised admissible configuration.  (v) If every leaf is
pruned, no normalised admissible configuration exists, hence (R1–R3) none at
all.  ∎  (In `scope` mode symmetry is switched off, so the pruned cells contain
no admissible configuration *at all*, not merely no normalised one — this is
what makes the measure statements of §6 meaningful.)

---

## 5. Adversarial testing of the decision procedure

The team lost time to an unsound exact sign routine; accordingly every component
here was attacked, not merely exercised on the instances of interest.

**5.1 Interval arithmetic vs. hostile inputs.**  2 × 10^6 random interval pairs
(including sign-straddling, zero-width, and near-cancelling ones) × 3 sample
points × 5 operations: **0 enclosure violations**.  `w_min`/`w_max` bracket
checked against `|cos|+|sin|` on 2 × 10^5 random `t`-intervals × 8 points:
**0 violations**.  (`./bnb5 selftest`.)

**5.2 Lemma SEP vs. an independent exact decision procedure.**  `exactcheck.py`
computes, in exact `Fraction` arithmetic, the intersection **area** of the two
rotated squares by Sutherland–Hodgman clipping of rational vertices (legitimate
because `cos θ, sin θ` are rational in `t`), and compares `area = 0` with the
8-inequality criterion.  30 000 rational instances drawn from five regimes
including the hostile ones — *exactly touching* along a normal, *concentric*
squares with different angles, *identical* squares, unit-offset lattices,
`t ∈ {0,1}` endpoints — gave **0 mismatches** (14 589 separated, 15 411
overlapping).

**5.3 Pruned boxes vs. exact arithmetic.**  500 boxes that the engine pruned
(300 at n = 5, L = 2.5; 200 at n = 17, L = 4.65) were re-examined in exact
rational arithmetic at 60 resp. 30 sample points each (both corners, midpoint,
random interior): **0 admissible configurations found inside a pruned box**.

**5.4 Witness tracking (the sharpest test).**  Five configurations were verified
**exactly admissible** (`Fraction` arithmetic, exact polygon areas): n = 2 at
L = 2 (touching); n = 4 at L = 2 (2×2 grid, *every* contact tight); n = 5 at
L = 2+1/√2 + 10^-9 with a tilted centre square (the `s_5` optimum);
n = 16 at L = 4 (4×4 grid, all contacts tight); n = 17 at L = 5.  In `wittrack`
mode the engine descends only into the child containing the witness, so the box
hugs the witness ever more tightly, down to `f64` resolution (depths 319, 636,
786, 2552, 2702).  Result: **0 prunes and 0 narrowings that cut the witness
away**, in every case.  This is exactly the degenerate, maximal-contact regime
where an epsilon-based implementation would fail.

**5.5 Feasible instances must never be declared infeasible.**  `prove` mode on
(n,L) = (2,2), (4,2), (5,2.71), (9,3), (16,4), (17,5) — all feasible:
every run ended `BUDGET-EXHAUSTED`, **never** `INFEASIBLE`.
n = 1 at L = 1 likewise (its feasible set has measure zero: `killed → 1` but the
run never completes, which is the correct behaviour).  n = 1 at L = 0.99 and
0.999: `INFEASIBLE`, correct.

**5.6 A bug found and fixed by this testing.**  `choose_var` crashed for n = 1
(no pairs).  Fixed.  It was a crash, not an unsoundness.

---

## 6. Validation, and what the engine can and cannot do

### 6.1 Validation where the answer is known

`s_2 = s_3 = s_4 = 2` (for `s_2` I also give an independent proof: if `L < 2`
then for any unit square in `[0,L]^2`, `|u·(c−a)| ≤ w(L−w)/2 ≤ (L−1)/2 < 1/2`
for the container centre `c`, so `c` is interior to *every* unit square in the
container, whence at most one square fits).  `s_5 = 2 + 1/√2 = 2.70710678…`
(known value from the literature; not proved here).

Complete infeasibility proofs produced by the engine (`prove` mode, exhaustive
tree, all leaves pruned):

| n | L | ε = s_n − L | nodes | time |
|---|------|--------|-------------|--------|
| 1 | 0.999 | 0.001 | 1.1e3 | <0.01 s |
| 2 | 1.9   | 0.1   | 2 742       | 0.00 s |
| 2 | 1.99  | 0.01  | 190 924     | 0.17 s |
| 2 | 1.999 | 0.001 | 18 064 025  | 16.7 s |
| 3 | 1.9   | 0.1   | 2 002       | 0.00 s |
| 3 | 1.99  | 0.01  | 72 052      | 0.13 s |
| 3 | 1.999 | 0.001 | 6 013 264   | 9.8 s  |
| 4 | 1.9   | 0.1   | 1 463       | 0.00 s |
| 4 | 1.99  | 0.01  | 55 503      | 0.15 s |
| 4 | 1.999 | 0.001 | 4 606 349   | 11.8 s |
| 5 | 1.5   | 1.207 | 23          | 0.00 s |
| 5 | 1.8   | 0.907 | 470         | 0.00 s |
| 5 | 1.9   | 0.807 | 14 291      | 0.07 s |
| 5 | 1.95  | 0.757 | 40 529      | 0.21 s |
| 5 | 1.99  | 0.717 | 86 090      | 0.45 s |
| 5 | 1.9999| 0.707 | 102 392     | 0.55 s |
| 5 | 2.02  | 0.687 | 300 586     | 1.74 s |
| 5 | 2.1   | 0.607 | 1 255 298   | 7.8 s  |
| 5 | 2.2   | 0.507 | 7 790 242   | 42.6 s |
| 5 | 2.3   | 0.407 | 37 692 173  | 222.8 s |

**How close we get.**  For n = 2,3,4 the engine proves infeasibility at
`L = 2 − 10^-3`, i.e. within `0.05 %` of the exact optimum, and the cost obeys
`N ∝ ε^(−1.95)` (measured ratios 69.6 and 94.6 for n = 2; 36.0 and 83.5 for
n = 3; 37.9 and 83.0 for n = 4).  Extrapolating, `ε = 10^-4` costs `≈ 1.5×10^9`
nodes (~25 min), `ε = 10^-5` about a day.

**Where it stops (n = 5).**  Beyond `L = 2` — where a 2×2 sub-packing first
exists and the problem becomes a genuine 15-dimensional continuum — the cost
grows by a measured factor **≈ 5.5 per 0.1 of `L`** (300 586 → 1 255 298 →
7 790 242 → 37 692 173 at L = 2.02, 2.1, 2.2, 2.3).  The best complete proof
obtained is **`s_5 ≥ 2.3`** (37.7 M nodes, 223 s), i.e. 85 % of the true
`s_5 = 2.70710678…`.  Extrapolating the measured rate to `s_5` gives
`≈ 4 × 10^10` nodes ≈ 2–3 days on one core; that is beyond the
15-minute-per-computation budget of this assignment, so **I did not prove
`s_5 > 2.3`**, and I claim only what the table shows.  The important point
for n = 17 is the *shape*: exponential in `L` at fixed n, with the exponent set
by the dimension of the continuum the engine must resolve.

(The earlier, unfixed branching rule failed completely here — 4.1 × 10^7 nodes
and 14 % of the measure at L = 2.0.  The 26 000× improvement came from the
anti-livelock fallback of §4.3, not from arithmetic.  This is worth recording:
the dominant cost factor in this engine is the branching rule.)

**The reach collapses with dimension — the decisive calibration for n = 17.**

| n | dim | best complete proof | as a fraction of `s_n` | next value tried |
|---|-----|---------------------|------------------------|------------------|
| 2,3,4 | 6–12 | `L = 1.999` | 0.9995 | — |
| 5 | 15 | `L = 2.3` | 0.850 | 2.4 (not finished) |
| 9 | 27 | (none above `L = 2`) | < 0.833 | 2.5 → 4.1 % of the measure in 200 s; 2.9 → 0.54 % in 300 s |
| 16 | 48 | (none above `L = 2`) | < 0.975 | 3.9 (s_16 = 4) → 0.49 % of the measure in 300 s |
| 17 | 51 | none | — | 4.65 → §6.2 |

For n = 17 the *required* fraction is `4.675529/4.675530 = 0.99999979` for `G`,
and `4.65/4.675530 = 0.99454` even for the 4.65 benchmark — three to six orders
of magnitude tighter, relatively, than what the engine achieves at n = 9.

### 6.2 The measure

**Definition (explicit).**  `μ` := the normalised product Lebesgue measure on
`D_n(L) = ([0,L]^2 × [0,1])^n` in the coordinates `(x_i, y_i, t_i)`, i.e.
`x_i, y_i` uniform on `[0,L]` and `t_i = tan(θ_i/2)` uniform on `[0,1]`,
independently.  In angle coordinates this is the density `(1/2)sec^2(θ/2)` on
`[0,π/2]`, so for every measurable `E`,
`(π/4)^n μ_θ(E) ≤ μ(E) ≤ (π/2)^n μ_θ(E)` where `μ_θ` is the θ-uniform measure.

**Closed-form exclusion (COMPUTED_RIGOROUS, exact rationals, `measure.py`).**
By CONT (with `w ≥ 1`) every centre lies in the reduced box `[1/2,L−1/2]^2`, of
relative area `((L−1)/L)^2`; partition that box into `6×6` half-open cells of
side `(L−1)/6`, whose diameter `(L−1)√2/6 = 0.8603 < 1` at `L = 93/20`, so by
DIST two centres in one cell force an overlap.  Hence

    μ(complement of E*) ≤ ((L−1)/L)^(2·17) · Π_{k=0}^{16} (1 − k/36)
                        = 2.658012e-04 × 1.067328e-02 = 2.836972e-06 .

So `μ(E*) ≥ 1 − 2.836972×10^-6` at `L = 93/20`, and `≥ 1 − 2.98489×10^-6`
at `L = U − 10^-6`.

**Branch-and-bound exclusion (COMPUTED_RIGOROUS).**  `scope` mode (no symmetry,
so the exclusions are unconditional) at `L = 4.65`, 240 s each:
* uniform-refinement branching: 4 321 179 pruned boxes, `μ = 1.084 × 10^-19`
  (mean prune depth ≈ 85), 4.3 × 10^6 nodes, 1.8 × 10^4 nodes/s;
* shallow-pruning ("most critical pair") branching: 608 840 pruned boxes,
  **`μ = 7.3855 × 10^-5`**, 4.8 × 10^6 nodes.

**Honest reading.**  `7.4 × 10^-5` versus a residual of `2.8 × 10^-6` left by
two lines of elementary argument: the branch-and-bound excludes a region 26
times *larger in measure* than the residual it would have to exhaust — but that
is the wrong comparison, because the two regions overlap almost entirely.  The
right comparison is that the closed-form region already has measure
`1 − 2.8 × 10^-6`, i.e. it excludes `1.3 × 10^4` times more of the domain than
the branch-and-bound does after 4.8 million nodes.  The structural reason is
that an axis-aligned box in 51 dimensions must be refined dozens of times before
any pair is forced to overlap (measured mean prune depth 85 with uniform
refinement).

### 6.3 A measure that is actually informative: the depth-D exclusion region

**Definition.**  The engine's branching rule is deterministic, so every
configuration `p` has a unique root-path.  Let `D(p)` be the depth at which
`p`'s path first enters a pruned box (`∞` if never) and
`X_D := ⋃ {pruned cells at depth ≤ D}`.  `X_D` is an explicit finite union of
boxes, each **rigorously** excluded; `p ∈ X_D ⟺ D(p) ≤ D`.

**Reference sets.**  (a) `R` := `{centres in [1/2,L−1/2]^2, all pairwise centre
distances ≥ 1}` — the residual set left by the closed-form argument S2; it
contains every admissible packing.  Uniform samples of `R` were produced by
hard-core Metropolis (`mcmc.py`; naive rejection is useless — the acceptance
rate is astronomically small), 3000 samples, all verified to satisfy the
constraints.  (b) 60 locally overlap-minimal configurations at `L = 4.65`
(`samples.py near`).  (c) 4000 uniform samples of `μ`.

**Measured (COMPUTED_HEURISTIC in the sampling, COMPUTED_RIGOROUS per box):**

| D | fraction of `R` in `X_D`, L=4.65 | L = U−1e-6 |
|-----|------|------|
| 100 | 0.038 | — |
| 118 | 0.194 | 0.13 |
| 130 | 0.313 | 0.28 |
| 160 | 0.540 | 0.52 |
| 190 | 0.962 | 0.93 |
| 204 | 0.989 | 0.987 |
| 214 | 1.000 (3000/3000) | 0.998 |
| ≤300 | 1.000 | 1.000 (3000/3000, 0 survivors) |

and 60/60 of the hard, overlap-minimal configurations are excluded by D ≤ 234.

**So the honest statement of scope is:** *the engine's depth-300 exclusion
region contains every one of 3000 uniform samples of the hard-core residual set
and every one of the 60 hardest configurations we could construct, at both
L = 4.65 and L = U − 10^-6 — but it is an object whose complete enumeration is
out of reach by ~40 orders of magnitude (§7), and the part of it we actually
enumerated has measure 10^-19.*

---

## 7. Measured cost extrapolation

**An exact identity.**  Let the (conceptual) complete tree have leaves `ℓ` at
depths `D_ℓ`.  A `μ`-random point falls in leaf `ℓ` with probability `2^{-D_ℓ}`,
so `#leaves = Σ_ℓ 1 = Σ_ℓ 2^{D_ℓ} 2^{-D_ℓ} = E_{p∼μ}[2^{D(p)}]`.  This is
estimable by Monte Carlo from the depth probe; because the estimator is
tail-dominated it **under**-estimates.

Measured with 4000 uniform samples (n = 17, maxdepth 300, all samples excluded):

| L | median `D` | max `D` | `E[2^D]` = #leaves |
|---|---|---|---|
| 4.65 | 102 | 163 | **7.9 × 10^45** |
| U − 10^-6 | 103 | 162 | **3.0 × 10^45** |

At the measured throughput `1.8 × 10^4` nodes/s (single core, n = 17), `10^45`
nodes is `5.6 × 10^40` s `≈ 1.8 × 10^33` years.  Parallelism, a 1000× faster
engine and a 10^6× better branching rule together move this by 9 orders of
magnitude out of the required ~40.

**Second, independent extrapolation (structural).**  Near a putative optimum the
engine must separate configurations whose worst slack is `O(ε)`, which needs
boxes of side `O(ε)` in the active directions.  [STRESS] proved that at the
candidate the motions with `dL = 0` form an explicit **8-dimensional** space.
Covering an 8-dimensional set of extent `c` with boxes of side `ε = 10^-6`
requires `≥ (c/10^-6)^8` boxes: with `c = 0.1` that is `10^40`.  This is a
*lower* bound on the leaf count at `L = U − 10^-6` and is independent of the
measured estimate; the two agree that the shortfall is 35–40 orders of
magnitude.

**Note on the direction of the cost.**  The cost at `L = 4.65` and at
`L = U − 10^-6` is essentially the same (`10^45.9` vs `10^45.5`): the bulk of
the tree is spent on the generic part of the domain, not on the optimum.  Only
the structural estimate distinguishes them.  So "run the benchmark 4.65 first,
then tighten" does **not** buy a cheaper first target.

---

## 8. How a proved result would enter G, and what is still missing

**How S1–S3 would enter.**  Under the assembly `(i)` normalised domain, `(ii)`
local exclusions, `(iii)` exclusion on the complement, the engine is exactly a
generator of `(ii)`/`(iii)`-type facts: every pruned box is a certified piece of
the complement.  A complete proof of **G** by this mechanism is the statement
"`X_D` ⊇ the whole normalised domain for some finite D", which is *true* for
some finite `D` whenever `L < s_17` (compactness: at every configuration some
slack is strictly negative, so some box around it is pruned) — but §7 shows the
required `D` makes the enumeration impossible by ~40 orders of magnitude.

**What a proved result does not give.**  Each of S1–S3 is of the form "no
admissible packing lies in this explicit region".  **Every one of them can be
true while a packing below `U` exists elsewhere**: they constrain a set of
measure `10^-19` (S1), or a set whose complement has measure `2.8 × 10^-6` (S2),
or a set that contains the particular 3060 configurations we sampled (S3).  None
of them touches the configurations we did not sample or enumerate.

**The additional theorem that is missing.**  To make a complete proof *finite*
one needs a reduction that collapses dimensions rather than bisecting them.
Concretely, one of:

1. **A contact-combinatorics classification with proof**: a proved finite list of
   contact graphs / active-set patterns such that every configuration with
   `L < U` is continuously deformable, within the admissible set, into one of
   them.  That converts 51 continuous dimensions into finitely many
   low-dimensional semialgebraic feasibility problems, each of which the present
   engine (or an exact CAD/Positivstellensatz certificate) can settle.  This is
   the theorem-strength gap; nothing in this report proves any part of it.
2. **A proved capacity decomposition**: regions `S_1..S_r` partitioning `[0,L]^2`
   and proved bounds `c_t` on the number of centres in `S_t`, with `Σ c_t < 17`.
   Each `c_t` is a *small* (3(c_t+1)-dimensional) infeasibility problem for the
   present engine.  This does **not** fall under [CEILING] (which caps weighted
   *point* sets, i.e. depth-≤1 fractional packings, at 4.64); a region-capacity
   LP is a different relaxation.  Whether its value can exceed 4.64 is open;
   I did not test it, and note only that the naive quadrant/cell decompositions
   are far too weak (a `1.1625`-cell already admits 4 centres, giving 64 ≫ 17).
3. **A proved angle-case split with a per-case certificate.**  [CEILING] forbids
   one global weighted point set above 4.64, but it does not forbid a *family*
   of point sets each valid on an explicit angle region.  Elementary instance
   proved here (COMPUTED_RIGOROUS): for `L < 5`, the 4×4 grid with spacing
   `L/5 < 1` is hit in the interior by every unit square whose angle satisfies
   `w(θ) < 5/L`, so **at most 16 of the 17 squares can have `w(θ_i) < 5/L`**;
   at `L = 4.65` that excludes the continuous region
   `{all θ_i ∈ [0, 4.50°) ∪ (85.50°, 90°]}` (μ-measure `≈ 10^-17`).  The
   mechanism is sound and case-splittable; the open question is whether a
   finite family of such certificates can cover all angle configurations while
   each stays below 17 points.

---

## 9. Exact remaining gap

* Proved lower bound on `s_17` contributed by this work: **none beyond the
  established baseline 4.5625**.  The engine's n = 17 output is a union of boxes,
  not a bound.
* The gap to `G` is: `G` asserts exclusion of the whole normalised domain at
  every `L < U`; this work excludes (rigorously, by branch-and-bound) a union of
  boxes of measure `7.39 × 10^-5` at `L = 4.65`, plus (elementarily) a
  closed-form region of measure `≥ 1 − 2.84 × 10^-6`.  The residual set of
  measure `≤ 2.84 × 10^-6` is where the entire difficulty sits; what the
  branch-and-bound certified is `10^4` times smaller than the closed-form
  exclusion and the two overlap, so the residual is essentially untouched.
* Cost to close the gap with this mechanism: `≥ 10^45` nodes measured,
  `≥ 10^40` nodes structurally — 35–40 orders of magnitude beyond feasible.
* `4.65` is **not** shown infeasible.  It remains a hypothesis; my local search
  has no discriminating power (S5) and certified nothing at 4.65.

## 10. Next materially different closing step

Stop bisecting the configuration space and start reducing it.  The single
highest-value next step is obligation 8.1: a **proved** deformation/contact-graph
classification theorem that replaces the 51-dimensional continuum by finitely
many low-dimensional active-set cases.  The engine in this directory is then
directly reusable as the per-case decision procedure — it is sound, exact,
adversarially tested, and handles arbitrary angles and contacts correctly — and
its measured cost curve (`ε^-1.95` at n ≤ 4, complete proofs within 0.05 % of
the optimum) shows it can finish cases of dimension ≲ 12.

## 11. Files

* `bnb.rs`, `bnb5` — engine (final).  `./bnb5 selftest`; `./bnb5 n L mode budget maxdepth timelimit [file]`,
  modes `prove | scope | scope-widest | wittrack | ptest`.
* `exactcheck.py` — exact rational separation criterion + exact polygon-area oracle.
* `witness.py` — witness construction/verification and exact verification of pruned boxes.
* `measure.py` — exact closed-form measure bounds.  `mcmc.py` — hard-core sampler.
* `samples.py` — near-feasible (overlap-minimal) configuration generator.
* `*.wit`, `hardcore17_465.txt`, `near17_465.txt`, `unif17_*.txt` — data.
* `series.log`, `scope*.log`, `unifprobe*.txt` — raw run logs.
