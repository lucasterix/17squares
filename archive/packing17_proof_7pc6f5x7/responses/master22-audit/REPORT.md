# Independent mathematical audit of the master's 22 Sep 2026 lemmas

Agent: `master22-audit`.  Brief: `jobs/M20260922_AUDIT.md`.
Material audited: `reviews/master_20260922/RESEARCH_LEMMAS.tex` and the repaired
local-radius argument in `reviews/master_20260922/ASSESSMENT.md`.
I was not an author of the earlier structural or cell reports and took nothing
from them on authority; every proof below is re-derived from `PROBLEM.tex`.
No file outside this directory was modified.

STATUS: COMPLETE.

Headline: **4 of the 5 brief items are SOUND; 0 REFUTED; 3 precise GAPs, all
repairable and all repaired here; plus a NINTH instance of the error-catalogue
mechanism found (error #6's closed-chord/edge-line trap, in Proposition
"budget"), with an exact five-square witness.**

--------------------------------------------------------------------------
## Summary table

| # | Object | Verdict |
|---|--------|---------|
| 1a | Lemma `lem:chord` | SOUND |
| 1b | Lemma `lem:intervals` | SOUND |
| 1c | Theorem `thm:robust` | SOUND (one false-as-written sentence, never used where false; exact replacement given) |
| 1d | Corollary `cor:one64` | SOUND — every rational constant re-verified exactly |
| 2 | Theorem `thm:cap` | SOUND — two load-bearing steps are stated elliptically and need one added sentence each; scope extended by me to non-uniform rectangular grids |
| 3 | Theorem `thm:hole` | SOUND; six-threshold reduction CORRECT and sharpened (no discrete side choices needed) |
| 4a | Proposition `prop:budget` | GAP — "generic" undefined; exact 5-square witness that the inner step fails at an edge-line |
| 4b | Two-square negative control | SOUND — re-verified symbolically; **new exact witness supplied at the Remark's own parameters (L0, s=3937/4000)** |
| 5 | Repaired local radius (ASSESSMENT.md) | SOUND as arithmetic and as a segment argument; GAP ×2 in the domain statement and in the unwritten sufficiency chain |

Nothing here changes the project position: s17 <= L_B exact, s17 >= 4.5625
certified, **G open**.  These lemmas do not close G and must not be presented
as doing so.

--------------------------------------------------------------------------
## Item 1. Chord cores, depth, lattice saturation, and the 1/64 threshold

### 1a. Lemma `lem:chord` — SOUND

Independent derivation.  Let the square have centre `(x0,y0)` and tilt
`t in [0,pi/4]`.  Its vertical-chord profile `c_Q` is the symmetric trapezoid
with base `w(t)=cos t+sin t`, plateau `cos t - sin t`, height `1/cos t` and
lateral slope `1/(sin t cos t)`.  At level `g` each lateral side loses
`g sin t cos t` of horizontal extent, so the superlevel width is
`w(t) - 2 g sin t cos t = w(t) - g sin 2t = f_g(t)`.  Level `g` is below the
plateau because `g<1<=1/cos t`, so the formula is valid on the whole range,
including the degenerate plateau at `t=pi/4` (`f_g(pi/4)=sqrt2-g>0`, so the
interval never collapses: **coincident endpoints do not occur**).

* Strictness: `{c_Q>=g}` is closed of width `f_g(t)`; on its **open** interior
  `c_Q>g` strictly, which is what the lemma claims.
* **Boundary contact / zero angle.**  At `t=0` the superlevel set at level
  `g<1` is the *closed* projection (the two extreme chords are full edges of
  length 1).  The lemma deliberately claims only an *open* interval of length
  `f_g(0)=1` and says "no assertion about continuity at its two endpoints is
  needed".  This is the correct dodge of catalogue error #6: every point of the
  chosen interval is in the **relative interior** of the projection, hence the
  vertical line meets `int Q`, hence the chord's relative interior lies in
  `int Q`.  Verified for a convex body: proj(int K) = int(proj K).
* **Negative angle / quarter turns.**  `theta -> -theta` is reflection in a
  vertical line: it preserves vertical chord lengths and the profile stays
  centred at `x0`.  `theta -> theta+pi/2` maps the square onto itself.  So the
  profile depends only on the tilt.  Correct.
* `ell'(t) = (cos t - sin t)(1-2 w(t))`: verified symbolically (sympy residual 0).
  On `[0,pi/4]`, `cos t - sin t >= 0` and `1-2w <= -1`, so `ell' <= 0`: `ell`
  is nonincreasing, with equality only at `pi/4`.
* `sin 2t = w^2-1` (residual 0) so `f_g = w - g(w^2-1)`, concave in
  `w in [1,sqrt2]`; a concave function attains its minimum at an endpoint, giving
  `min f_g = min(1, sqrt2-g)`.  Correct (and correct also at `g=0`).

### 1b. Lemma `lem:intervals` — SOUND

Independent derivation.  For `a in (d,s)` (`d=L-4s in [0,s)`) the points of
`a+sZ` lying in `(0,L)` are exactly `a, a+s, a+2s, a+3s`: `a>0`, `a+3s<4s<=L`,
and `a+4s>d+4s=L`.  An open interval `(p,p+s) subset [0,L]` contains exactly one
point of `a+sZ`, and that point is in `(0,L)`.  Hence 16 incidences distributed
over 4 points each carrying at most 4, i.e. exactly 4 each.
Writing `m_i` for the index of the lattice point in interval `i`, one has
`p_i in (a+(m_i-1)s, a+m_i s)`, so `#{p_i < a+ks} = #{i : m_i<=k} = 4(k+1)`
for `k=0,1,2`.  This counting function is nondecreasing in `a` and equals a
constant on a dense subset of `(d,s)`, hence is constant there; therefore **no**
`p_i` lies in `(ks+d,(k+1)s)` for `k=0,1,2`.  For `k=3` no argument is needed:
`p_i+s<=L` forces `p_i<=3s+d` outright.  With `p_i>=0` this gives
`p_i in U_{k=0..3} [ks,ks+d]` exactly.  Taking one generic `a` and using
`a in (d,s)` places `p_i` in cluster `m_i`, so each cluster holds exactly four.
Finally `ks<=p_i<=ks+d` gives `(p_i,p_i+s) ⊇ (ks+d,(k+1)s)`, so each core point
lies in >=4, hence exactly 4, of the intervals.  All steps verified.

Note the lemma is a statement about a *multiset*: coincident intervals are
harmless because the four squares realising a core point are still distinct.

### 1c. Theorem `thm:robust` — SOUND, with one sentence that is false as written

Independent derivation.  Negating the conclusion gives sixteen squares of tilt
`<= delta`.  Put `s=ell(delta)`; since `ell` is nonincreasing, each has a centred
open interval of length `s` on which its vertical chord is `>=1` and lies in the
relative interior of its projection.  At any point, chords with relative
interiors inside pairwise disjoint open squares are pairwise disjoint subsets of
a segment of length `L<5`, so at most `floor(L)=4` of the intervals cover any
point.  `s<=ell(0)=1` gives `4s<=4<L`, and the first hypothesis gives `L<5s`.
Lemma `lem:intervals` then makes every point of each core
`(ks+d,(k+1)s)` lie in exactly four selected intervals.

For the seventeenth square, Lemma `lem:chord` supplies an **open** interval `J`,
centred at its centre and contained in the relative interior of its projection,
of length `f_gamma >= min(1, sqrt2-gamma) = sqrt2-gamma`, on which its chord
exceeds `gamma=L-4`.  Here `1/2 <= gamma < 1/sqrt2` uses `9/2<=L<4+1/sqrt2`, and
`gamma > sqrt2-1` is what selects the endpoint `sqrt2-gamma`.  If some `x in J`
lay in a core, five chords with pairwise disjoint relative interiors inside a
segment of length `L` would total `> 4 + gamma = L`.  Contradiction, so `J`
misses all four cores.  The complement of the four cores in `[0,L]` is
`[0,d] u [s,s+d] u [2s,2s+d] u [3s,3s+d] u [4s,L]`: five closed components, each
of length exactly `d`.  An open interval of length `> d` fits in none, and
`sqrt2-gamma>d` is exactly `4s > 2L-4-sqrt2`, the second hypothesis.

**Line-specific defect.**  The sentence *"The remaining square consequently has
chord length at most gamma = L-4 there"* is **false as written**.  At an abscissa
`x` in a core that happens to be an endpoint of an axis-parallel seventeenth
square's projection, the chord is a full closed edge of length `1 > gamma`, and
the measure argument does not apply because that chord's relative interior lies
on the square's boundary, not in its interior.  This is precisely catalogue
error #6's mechanism.  The very next sentence ("This claim only uses chords
through interiors of projections") shows the author is aware, and the claim is
only ever *applied* at points of `J`, which are interior by construction.  So the
proof is sound; the statement is not.

Exact replacement sentence (preserves the proof verbatim):
> For every `x` in a core that lies in the relative interior of the remaining
> square's horizontal projection, that square's chord at `x` has length at most
> `gamma = L-4`.  (Only such `x` are used below, since `J` consists of interior
> points.)

### 1d. Corollary `cor:one64` — SOUND.  Every constant re-verified exactly.

* `ell(1/64) >= 1 - 1/64 - 1/8192 - 1/1572864 = 1548095/1572864`, from
  `cos x >= 1-x^2/2`, `sin x >= x-x^3/6`, `sin 2x <= 2x` (all valid for `x>=0`).
* `1548095/1572864 - 3937/4000 = 451/196608000 > 0`  (exact, matches the text).
* `L0 = 11689/2500 = 4.6756`;  `L0/5 = 11689/12500 < 3937/4000`  (exact).
* `(2L0-4-sqrt2)/4 < 3937/4000  <=>  sqrt2 > 2L0-4-4*(3937/4000) = 7071/5000`,
  and `(7071/5000)^2 = 49999041/25000000 < 2`.  The right-hand side equals
  `7071/5000` **exactly**, so the inequality is strict only because `sqrt2` is
  irrational-strictly above `7071/5000`; the text's phrasing is correct.
* `9/2 < L0 < 4+1/sqrt2` via `(7071/10000)^2 = 49999041/10^8 < 1/2`.
* **Arbitrary `L` below the target** is handled by enlarging the container to
  `L0`: an admissible packing in `[0,L]^2` with `L<=L0` is admissible in
  `[0,L0]^2` with the same tilts.  Valid for every `L<=L0`, including `L<9/2`.
* `1/64 rad = 0.8952465...` degrees; the text's `0.89525` is correct.
* No angle sampling occurs anywhere in this argument.  Confirmed.

**Exactly how tight this is (a bottleneck the reader must know).**  At `L0` the
binding threshold is `(2L0-4-sqrt2)/4 = 0.9842466094...`, while
`ell(1/64) = 0.9842573824...`.  The margin is `1.077e-5`.  Solving
`ell(delta) = (2L0-4-sqrt2)/4` gives
```
   delta_max(L0) = 0.01563561615 rad = 0.8958548 deg ,
```
so `1/64 = 0.8952466 deg` is within `6.1e-4` degrees of the method's ceiling.
The chord-core method as constructed **can never** reach the cap threshold
`delta_* = 5.3116153950133 deg`:

| L | binding threshold | delta_max |
|---|---|---|
| 4.5 | 0.900000000 | 5.523319 deg |
| (20+5 sqrt2)/6 = 4.5118446 | 0.902376609 | 5.395276 deg |
| 4.55 | 0.921446609 | 4.364153 deg |
| 4.60 | 0.946446609 | 2.999474 deg |
| 4.65 | 0.971446609 | 1.614733 deg |
| **4.6756** | 0.984246609 | **0.895855 deg** |
| 4.70710 = 4+1/sqrt2 | 0.999996609 | 0.000194 deg |

The two branches `L/5` and `(2L-4-sqrt2)/4` cross at `L=(20+5 sqrt2)/6`; above
that the second binds, and the theorem degenerates to vacuity exactly at
`L=4+1/sqrt2`.  **Consequence:** Theorem `thm:robust` and Theorem `thm:cap`
cannot be chained, because `delta_max(L0)=0.896 deg << delta_*=5.312 deg`.

--------------------------------------------------------------------------
## Item 2. The cell-family cap

### Verdict: SOUND.  Two load-bearing steps need one added sentence each.

**Reconstruction of the certificate** (done independently; nothing taken on
authority).  Centres of unit squares in `[0,L]^2` lie in `[1/2,L-1/2]^2`.  Split
that into an `m x n` uniform axis-aligned grid with `mn<=16`; with 17 squares
some cell holds two centres, say `i,j`, with difference `v`.  By the separating
axis theorem two convex polygons have disjoint interiors iff some edge normal
separates; for two unit squares at angles `theta_i,theta_j` the four edge normals
all require the same half-width sum `(1+w(theta_i-theta_j))/2`.  For a cell of
size `((L-1)/m) x ((L-1)/n)` and a unit normal `n`,
`|<v,n>| <= (L-1)(|n1|/m + |n2|/n)`.  Hence
```
  L >= 1 + ((1+w(theta_i-theta_j))/2) / max_over_the_4_normals(|n1|/m + |n2|/n),
```
and for `m=n=4` the denominator is `max(w(theta_i),w(theta_j))/4`, giving
`L >= 1 + 4 p(theta_i,theta_j)` and, over the unknown pair, `1 + 4 min_{i<j} p`.
This reproduces the paper's certificate exactly.

**The derivative.**  For same-sign representatives with `0<a<=b<=pi/4`,
`w(a-b)=cos(b-a)+sin(b-a)` and `max(w(a),w(b))=w(b)`, so
`p = (1+cos(b-a)+sin(b-a)) / (2(cos b + sin b))`.  Symbolic computation gives
```
  dp/db = [2 sin a - (cos b - sin b)] / (2(1+sin 2b))
```
(sympy: `dp / [2 sin a - (cos b - sin b)] = 1/(2(sin 2b + 1))`, exactly).  The
denominator is strictly positive, so the sign claim is **exact**, not asymptotic.
`d/db [2 sin a - cos b + sin b] = cos b + sin b > 0`, so the bracket is strictly
increasing: `p` decreases then increases in `b`, hence has **no interior
maximum** and is maximised at `b=a` or `b=pi/4`.  Correct.

**Endpoint values.**  `p(a,a) = sqrt2/(2 sin(a+pi/4)) = 1/w(a)`;
`p(a,pi/4) = cos(a)/2 + sqrt2/4 = 1/(2 sqrt2) + cos(a)/2`.  Both verified
symbolically.  `1/w(a) < 1/w(delta_*) = q` because `w` is strictly increasing on
`[0,pi/4]` and `a>delta_*`.  The second is `<= (1+1/sqrt2)/2 = 0.8535534 < q`,
and `U>4.6755` gives `q>0.918875`.  Correct.

**Two equal-sign representatives among three tilts.**  Three signed values in
`[-pi/4,pi/4]` with absolute value `>delta_*>0` are all nonzero, so two share a
sign; `p(-a,-b)=p(a,b)` because `w` is even.  Correct.

**delta_* is the SAME constant as the established tilt threshold.**  I computed
`w(delta_*)=1/q=4/(U-1)` and obtained
`delta_* = 0.0927051772426 rad = 5.3116153950133 deg`,
which is bit-for-bit the `delta*` of the accepted [TILT] result.  That is the
right coherence check: [TILT] says `L<U` forces >=1 tilt above `delta_*`; the cap
says the cell family dies as soon as >=3 tilts exceed `delta_*`.  The cell family
therefore has a window of exactly one or two large tilts.

**Sharpness, and why the cap has NO quantitative margin.**  A direct maximisation
gives `sup { p(a,b) : delta_* < a <= b <= pi/4 } = q`, approached as
`a,b -> delta_*+`.  So the certificate value approaches `U` from below but never
reaches it; **the deficit `U - (1+4 min p)` has infimum 0** over the capped
region.  Any future write-up must not claim a uniform gap.

**Rectangular domination.**  The identity
`c/m + s/n - (c+s)/4 = (c-s)(1/m-1/4) + s(1/m+1/n-1/2)` is exact (sympy residual
0).  With `m<=n` and `mn<=16` one has `m^2<=16` so `m<=4`, and
`1/m+1/n >= 2/sqrt(mn) >= 1/2`; with `c>=s>=0` every term is `>=0`.  Checked
against all 27 admissible `(m,n)` with `mn<=16` and randomised normals: 0
violations.

**REQUIRED ADDED SENTENCE (1).**  "Writing `c>=s>=0` for the larger and smaller
absolute components of an edge normal, its worst projection coefficient is
`c/m+s/n`" is a *non sequitur as written*, because the certificate's denominator
is a **maximum over the four normals**, and bounding an unknown normal from above
goes the wrong way for a domination claim.  The step is nevertheless correct, for
a reason the text omits: each square contributes a **perpendicular pair** of edge
normals, whose component pairs are `(|cos phi|,|sin phi|)` and
`(|sin phi|,|cos phi|)` — the two orderings.  Hence
`max over that square's two normals = c/m + s/n` is *attained*, and
`max_normals(m x n coefficient) >= max_i w(theta_i)/4 = max_normals(4x4
coefficient)`, which is what domination needs.  Add that sentence or the
inequality direction is unjustified.  (Had it been omitted in a certificate
rather than an obstruction proof, this would have been a ninth catalogue error.)

**REQUIRED ADDED SENTENCE (2).**  The theorem says "all axis-aligned rectangular
grids", but the proof only treats **uniform** grids (it uses the single number
`1/m`).  The extension is easy and I supply it: for column widths `w_1..w_m` and
row heights `h_1..h_n` summing to `L-1`, the valid bound is the **minimum over
cells**, i.e. the cell with the largest denominator; the cell
`(argmax_i w_i, argmax_j h_j)` has `w_i >= (L-1)/m` and `h_j >= (L-1)/n`, so its
denominator dominates the uniform one and the non-uniform bound is `<=` the
uniform bound `<=` the `4x4` bound.  With this sentence the theorem covers all
axis-aligned rectangular partitions into at most 16 cells, uniform or not.

### Exactly which LARGER families are NOT capped

The cap applies to, and only to, this family: *pigeonhole on an axis-aligned
rectangular partition of the common centre domain `[1/2,L-1/2]^2` into at most 16
cells, using one pair, the four edge normals of that pair, the max-over-axes
box estimate of `|<v,n>|`, and the minimum over all pairs (plus any interval/box
relaxation of it, which is pointwise dominated).*  The theorem proves **nothing**
about:

1. **Partitions with >=17 cells** combined with counting/occupancy or averaging
   (pigeonhole fails, so this is a different mechanism, not a weaker one).
2. **Non-rectangular or non-axis-aligned cells** — rotated grids, hexagonal or
   triangular cells, L-shaped cells, cells adapted to the container walls.
   (Non-uniform *rectangular* cells ARE capped, by my extension above.)
3. **More than two centres per cell** (3-in-a-cell arguments when there are <= 8
   cells, and the resulting 3-body separation conditions).
4. **Certificates that use the walls**: the cap fixes the common centre domain
   `[1/2,L-1/2]^2`.  A square of tilt `t` actually has its centre in
   `[w(t)/2, L-w(t)/2]^2`, which is strictly smaller for tilted squares; any
   certificate exploiting that is outside the capped family.
5. **Parametric / robust LP certificates and any multiplier certificate that
   couples several pairs simultaneously** (the residual-LP family).
6. **Branch and bound over placements**, the chord/slice arguments of Sections 1
   and 3, the tilt theorem, and the local KKT/multiplier certificates.
7. **The cell lemma restricted to an angle sub-domain** already excluded by other
   means: the cap is a statement about the certificate's *value* at angle vectors
   with >=3 tilts above `delta_*`; if such vectors are excluded elsewhere, the
   certificate is not being asked to handle them.

The theorem is an obstruction result about certificates.  **It is not a packing
theorem and must never be cited as excluding any configuration.**  The text says
this; the registry must too.

--------------------------------------------------------------------------
## Item 3. The moving missing cell

### Verdict: SOUND.  The six-threshold reduction is CORRECT and can be sharpened.

**Centred `s`-core containment.**  `w(t) ell(t) = w + w^2 - w^3 = 1-(w-1)^2(w+1)
<= 1` (sympy residual 0), and `s <= ell(delta) <= ell(t)`, so `s w(t) <= 1`.  An
axis-parallel square of side `s` centred at the square's centre has support
`(s/2) w(t) <= 1/2` in each edge-normal direction, and for points of the **open**
`s`-square the inequality is strict, so the open core lies in `int Q`.  Correct,
including `t=0` where `s<=1=w(0)^{-1}`.

**Exactly one lattice point per core, no duplicates.**  Each core's horizontal
interval is a centred open interval of length `s` in `[0,L]`, so for generic `a`
it contains exactly one of `a,a+s,a+2s,a+3s`; likewise vertically; so each core
contains exactly one grid point.  Two cores cannot contain the same point because
each core is inside the interior of a distinct packing square.  Correct.

**Row/column deficits.**  At most four core intervals cover any point (four unit
chords in a segment of length `L<5`), and the four column counts sum to 15, so
the multiset is `{3,4,4,4}`: exactly one deficient column `kappa(a)`, and by the
same argument in the other coordinate exactly one deficient row `lambda(b)`.
Since column `k` supplies exactly `n_k` *distinct* used grid points among the
four points of that column, every column but `kappa(a)` is fully used, and
likewise for rows; so the unique unused point is `(kappa(a),lambda(b))`.  The
two independent deficits are automatically consistent.  Correct.

**Monotonicity.**  `#{i : p_i < a+ks} = 4(k+1) - 1[kappa(a)<=k]` for `k=0,1,2`;
the left side is nondecreasing in `a`, so each indicator is nonincreasing, so
`kappa` is nondecreasing; values in `{0,1,2,3}` give at most three increases and
at most four constancy intervals.  Correct.

**Threshold reduction: tested, and SHARPENED.**  I built legal 15-interval
families at `L0`, `s=3937/4000`, `d=0.7386` and computed `kappa` on a fine phase
grid, skipping non-generic phases.  Results:

| construction | max coverage | kappa | #jumps | jump sizes | nondecreasing | 3-threshold encoding exact |
|---|---|---|---|---|---|---|
| all endpoints in clusters | 4 | 3 -> 3 | 0 | - | yes | yes |
| one endpoint in core 0 | 4 | 0 -> 1 | 1 | [1] | yes | yes |
| endpoints in cores 0,1,2 | 4 | 0 -> 3 | 3 | [1,1,1] | yes | yes |
| **two endpoints of equal residue, cores 0 and 1** | 4 | **0 -> 2** | 1 | **[2]** | yes | yes |
| endpoint residue at the edge of `I` | 4 | 1 -> 1 | 0 | - | yes | yes |

So **simultaneous jumps really occur** (a jump of size 2, row 4) and **`kappa`
need not start at 0 or end at 3** (rows 1 and 5: `kappa == 3` and `kappa == 1`
identically).  A structural remark that makes the reduction airtight: `kappa`
changes only when some core left endpoint `p_i` has residue `p_i mod s` inside
`(d,s)`; Lemma `lem:intervals` forbids exactly that in the 16-interval case,
which is why the hole can move only when one square is missing.

**SHARPENING (repair of the Remark's parametrisation).**  The Remark says "at
most three thresholds for each of `kappa` and `lambda` ... and finitely many
choices for skipped function values".  The discrete side choices are
unnecessary.  Put
```
   t_j = inf { a in I generic : kappa(a) >= j }   (inf of the empty set := s),
   j = 1,2,3,     so that   d <= t_1 <= t_2 <= t_3 <= s .
```
Then `kappa(a) = #{ j : t_j <= a }` at every generic `a`.  Coincident thresholds
encode simultaneous jumps (`t_j=t_{j+1}` is a jump of size 2), `t_j=d` encodes
"`kappa >= j` throughout", and `t_j=s` encodes "`kappa` never reaches `j`".  This
encoding reproduced `kappa` exactly in every case in the table, including the
size-2 jump and both endpoint cases.  **Conclusion: exactly six ordered real
parameters, in the closed box `d <= t_1 <= t_2 <= t_3 <= s` and likewise for
`lambda`, with no discrete branching at all.**  With six placement parameters
for the two remaining squares this is a clean 12-parameter semialgebraic
feasibility problem at fixed `(L,s)`.

**Scope, stated exactly.**  Theorem `thm:hole` needs FIFTEEN selected squares of
tilt `<= delta`.  Combined with Corollary `cor:one64` (>=2 tilts `> 1/64` at
`L<=L0`), the covered case is exactly *fifteen tilts `<= 1/64` and two arbitrary
squares*.  It says nothing when three or more squares have tilt `> 1/64 rad
= 0.895 deg`, which is the overwhelming majority of angle space.  The Remark's
own caveats ("necessary condition, not an equivalence"; "a feasible relaxation
witness would not be a seventeen-square packing") are correct and must be kept.
The `s=3937/4000` choice at `L0`, `delta=1/64` is legitimate: `s<=ell(1/64)`,
`4s=3.937<L0<4.92125=5s`, `4<L0<5`.

The Remark's exact-polygon test is also correctly stated: on a rectangle where
`(kappa,lambda)` is constant, `int Q_j - (ks,ls)` must miss the rectangle's
interior for every forbidden `(k,l)`.  (Generic phases are dense, and the
translate is open, so "misses the generic phases" upgrades to "misses the
interior".)

--------------------------------------------------------------------------
## Item 4. The chord budgets and the exact two-square negative control

### 4a. Proposition `prop:budget` — GAP.  NINTH instance of the catalogue mechanism.

The counting is right: `sum_j c_j(a+ks) <= L - n_k` gives
`ceil(sum_j c_j - gamma) <= 4-n_k = d_k` and `sum_k d_k = 16-m = r`.

**The gap.**  The word "generic" is never defined in the document.  In
Lemma `lem:intervals` and Theorem `thm:hole` it means only "no core endpoint lies
in `a+sZ`".  Under that reading **the inner step is false**, and the proof's own
parenthesis ("away from the finitely many exceptional edge lines") is doing
undeclared work.  This is exactly catalogue error #6 - closed chords on an
edge-line - reappearing in a statement rather than a conclusion.

**Exact witness (five squares, all rational, fully inside the container).**
Take `L = 11689/2500`, `s = 3937/4000`, `d = 3693/5000`, `gamma = 1689/2500`,
and the axis-parallel unit squares with centres
```
   A  = (13/10, 2)      spans x in [4/5, 9/5]
   B  = (23/10, 2)      spans x in [9/5, 14/5]
   S1 = (9/5, 1),  S2 = (9/5, 3),  S3 = (9/5, 4)      (the "selected" squares)
```
All five lie in `[0,L]^2` and have pairwise disjoint interiors (verified: every
pair differs by at least 1 in `x` or in `y`).  Take the phase
`a = 9/5 - s = 3263/4000 = 0.81575`, which lies in `I = (0.7386, 0.98425)`.  At
probe `k=1` the abscissa is `x = a+s = 9/5`.  There:
* `S1,S2,S3` have cores containing `x` (their centres have `x`-coordinate `9/5`),
  so `n_1 >= 3` and their chords are honest interior chords of total length 3;
* `A` and `B` each have `x = 9/5` as an **endpoint** of their projection, so
  `c_A(9/5) = c_B(9/5) = 1` and the two closed chords are the **same segment**
  `{9/5} x [3/2,5/2]`;
* the true occupied vertical length is `3 + 1 = 4 <= L`, perfectly admissible,
* but `sum_j c_j(9/5) = 2 > L - n_1 = 4189/2500 = 1.6756`.

The inner inequality of the proof fails, and the ceiling term at this single
probe is `ceil(2 - 1689/2500) = 2 > r`.

**Repair (preserves the full valid scope).**  Replace "for generic `a in I`" by:

> for every `a in I` such that no `a+ks`, `k=0,1,2,3`, is an endpoint of the
> horizontal projection of one of the `r+1` non-selected squares, and no core
> endpoint lies in `a+sZ`

This excludes at most `4(r+1) + 15` additional values of `a`, so the conclusion
still holds off a finite set and every downstream use is unaffected.  Note that
Theorem `thm:hole` does **not** need the strengthening (it only ever uses cores,
which are interior), so the relaxation of the Remark is untouched.

### 4b. The two-square negative control — SOUND, and extended.

I re-verified the master's witness with an independent symbolic checker
(`sympy`, `sqrt2` kept exact; no floating point in the decision).  At
`L=467/100`, `s=1`, `d=gamma=67/100`, squares at 45 degrees with centres
`(69/50,69/50)` and `(229/100,229/100)`:

* both inside `[0,L]^2`: yes;
* disjoint interiors: the 45-degree edge normal gives `(91/100) sqrt2 = 1.28693
  >= 1`: yes;
* `{c_1 > gamma} = (343/200 - sqrt2/2, 209/200 + sqrt2/2) = (1.00789, 1.75211)`
  and `{c_2 > gamma} = (1.91789, 2.66211)`; the first starts strictly right of 1
  and the second ends strictly left of `2+gamma`, both from `sqrt2 < 143/100`;
* **both budgets hold on the ENTIRE phase interval** `a in (gamma,1)`.  I checked
  this exactly, not by sampling, via two closed conditions: (i) the maximum of
  `c_1+c_2` anywhere is `max(sqrt2, 2 sqrt2 - 91/50) = sqrt2 <= 1+gamma`, so no
  ceiling term can reach 2; (ii) the four per-probe firing sets
  `{a in I : c_1+c_2 > gamma at a+ks}` are pairwise **disjoint** as exact
  intervals.  Only probe `k=1` ever fires, so the sum is `<= 1 = r` for every
  phase.  The text's per-probe reasoning (`k=0`: second chord vanishes; `k=2`:
  first vanishes; `k=3`: both vanish; `k=1`: constant sum `2 sqrt2 - 91/50 <
  sqrt2`) is correct, and the "both profiles positive" region is exactly
  `(1.58289, 2.08711) subset [69/50, 229/100]`, so the constant-sum formula is
  the right one there.  Horizontal case identical by the diagonal symmetry.
* the coupled violation at `a=17/25`, `b=99/100` (both in `I`): `P_(1,0)` lies in
  `int Q_1` and `P_(2,1)` lies in `int Q_2`, each with
  `|dx|+|dy| = 69/100 < 1/sqrt2` (since `(69/100)^2 = 4761/10000 < 1/2`), and the
  two grid indices are distinct.  Two distinct grid points interior to remaining
  squares contradicts Theorem `thm:hole`.
* it is **only a relaxation witness**: two squares, not seventeen; no claim about
  `s_17` follows, and none is made.  Confirmed.

**Scope defect found, and repaired.**  The witness lives at `(L,s) = (467/100, 1)`,
i.e. at `delta = 0` (since `s <= ell(delta)` and `ell(0)=1` force `delta=0`),
whereas the Remark proposes running the relaxation at
`(L0, s) = (11689/2500, 3937/4000)` with `delta = 1/64`.  The separation is
therefore demonstrated at a *neighbouring* parameter point, not at the proposed
one, and it does not transfer verbatim (at `s=3937/4000` one checks
`|a+s-b| >= d = 0.7386 > 1/sqrt2` for all `a,b in I`, so no 45-degree square can
contain the master's index pair `(1,0)`).  I supply a witness at the Remark's own
parameters:

> **New negative control at `L0 = 11689/2500`, `s = 3937/4000`, `gamma = 1689/2500`,
> `d = 3693/5000`, `I = (0.7386, 0.98425)`.**
> Two 45-degree unit squares with centres
> `Q_1 = (71/100, 57/50)` and `Q_2 = (129/100, 67/20)`,
> and phase `a = b = 3/4 in I`.
> * both inside `[0,L0]^2`;
> * disjoint interiors: `|du+dv| = 279/100 = 2.79 >= sqrt2`;
> * **vertical budget holds for every `a in I`**: max probe total is
>   `2 sqrt2 - 29/25 = 1.66843 <= 1+gamma = 1.6756`, and only probe `k=0` ever
>   fires;
> * **horizontal budget holds for every `b in I`**: the supports are disjoint in
>   `y`, so the max probe total is `sqrt2 <= 1+gamma`; the firing sets are probe
>   `l=0` on `b in (0.77066, 0.98425)` and probe `l=3` on `b in (0.7386,
>   0.76655)`, which are **disjoint** (the exact condition is
>   `3s + gamma - sqrt2 >= 221/100`, i.e. `sqrt2 <= 28367/20000 = 1.41835`);
> * **coupled violation**: at `a=b=3/4` the two *distinct* grid points
>   `P_(0,0) = (3/4, 3/4)` and `P_(0,1) = (3/4, 6937/4000)` both lie in
>   `int Q_1`, with `|dx|+|dy| = 43/100` and `2537/4000` respectively, both
>   `< 1/sqrt2`.
> Verified symbolically end to end (script `check_witnesses.py` in this
> directory; `sqrt2` kept exact throughout).

This witness is in one respect **stronger** than the master's: the coupled
condition is violated by a *single* remaining square covering two grid points, a
failure mode the separate budgets are structurally blind to (they only see chord
lengths, never which grid cell a square sits over).

--------------------------------------------------------------------------
## Item 5. The repaired local-radius argument in ASSESSMENT.md

### Verdict on the two claimed repairs: SOUND.  Two precise GAPs elsewhere.

I reconstructed both constants from scratch and they come out **exactly** right,
which is strong evidence that the intended argument is the one below.

**The interpolation segment.**  The `l_inf` ball of radius `eta` about the base
point is convex, so the whole segment from the base point to any point of the box
stays in the box.  Every bound used is therefore a bound on *coordinates*, not on
feasibility, and none of them requires the interpolated configuration to be an
admissible packing.  This is exactly the defect that needed repairing, and the
repair is correct.

* **`D = 7`.**  For a vertex `P_q = a_q + R_{theta_q} v` with `|v| = 1/sqrt2` and
  a centre `a_o`, admissibility of the *base* configuration puts both centres in
  `[1/2, L-1/2]^2`, so
  `|P_q - a_o| <= sqrt2 (L-1) + 1/sqrt2 = sqrt2 L - 1/sqrt2`.
  Moving both centres by at most `eta` per coordinate adds `2 sqrt2 eta`; rotating
  `v` by at most `eta` adds `eta/sqrt2`.  Total extra `= (2 sqrt2 + sqrt2/2) eta
  = (5 sqrt2 / 2) eta`, **exactly** the term in ASSESSMENT.md and in
  `replay_local.py`.  With `sqrt2 < 10/7` and `L <= U < 46756/10000`:
  `sqrt2 U + (5 sqrt2/2) eta < 6.67946 < 7`.  Verified.
* **`Lip = 12`.**  For a pair constraint
  `g = <a_j + R_{theta_j} v_j - a_i, R_{theta_i} n> - 1/2` the coordinate
  derivatives are bounded by `sqrt2` (each centre, in `l_1`), `1/sqrt2`
  (`theta_j`) and `|P_j - a_i| <= D` (`theta_i`), so
  `||grad g||_1 <= 2 sqrt2 + 1/sqrt2 + D = D + 5 sqrt2/2 < 7 + 25/7 = 10.571 < 12`.
  **Exactly** the code's `D + F(5,2)*s2 < Lip`.  This genuinely proves the
  constant `12` instead of printing `12.034214` and choosing `12`, which was the
  stated defect.  Since `|g(x)-g(y)| <= ||grad g||_1 ||x-y||_inf`, `Lip` is a valid
  `l_inf` Lipschitz constant on the whole box.
* **`C = 8`.**  The constraint is affine in the centres and in `L`, so the Hessian
  has nonzero blocks only in the angles and the angle-centre cross terms:
  `|d2/dtheta_i^2| <= D`, `|d2/dtheta_j^2|, |d2/dtheta_i dtheta_j| <= 1/sqrt2`,
  and the `theta_i`-centre rows have `l_1` norm `<= sqrt2` each.  With `r` the
  largest angular increment and `eta` the coordinate radius (`r <= eta`),
  `(1/2)|h^T H h| <= (1/2)[D + 3/sqrt2 + 4 sqrt2] eta r
   = (1/2)[D + 11 sqrt2/2] eta r < (1/2)(104/7) = 52/7 = 7.4286 < 8`.
  **Exactly** the code's `F(1,2)*(D + F(11,2)*s2) < C`.  Wall constraints have
  second derivative at most `1/sqrt2` in the single angle and no cross terms, so
  they satisfy the same bound a fortiori; and the `L` dependence is affine, so it
  contributes no remainder.  All correct.
* **Rational comparisons.**  `s2 = 10/7` with `s2^2 = 100/49 > 2`, i.e. `s2` is an
  **upper** bound for `sqrt2`, and it appears with a positive coefficient in every
  place it is used (`D`, `C`, `Lip` bounds).  All five assertions in
  `replay_local.py` are in the safe direction.  `M C eta = 1024*8*6e-6 =
  768/15625 = 0.049152 < 1/2` and `Lip*eta = 7.2e-5 < 1/40`.  Verified.
* **Why `Lip*eta < 1/40` matters.**  The 129 unavailable branches have an atom
  `< -1/20` at the base point; `Lip*eta < 1/40` keeps every such atom
  `< -1/20 + 1/40 = -1/40 < 0` throughout the box, so those branches stay
  unavailable.  Margin is a factor ~350; comfortable.
* **Square 9 does not appear in any retained constraint.**  This is a side
  condition the Hessian and Lipschitz bounds silently need (square 9's increments
  are NOT bounded by `eta`).  I verified it independently by instrumenting a copy
  of the replay in my scratch directory (the review directory was not touched,
  and the root-isolation dependency was stubbed out because it is irrelevant to
  the pair list).  The 20 retained pairs are
  `(0,5) (0,8) (0,10) (0,14) (1,7) (2,6) (3,6) (3,8) (3,13) (3,15) (4,8) (4,16)
   (5,16) (7,8) (7,10) (7,15) (11,12) (11,16) (12,13) (12,16)`
  and the 27 retained walls involve squares `1,2,5,6,10,11,12,14,15,16`.
  **Square 9 occurs in none of them.**  Good.

### GAP 5.1 — the domain statement does not bound `L` or constrain square 9

ASSESSMENT.md says "square 9 and L free", but the constant `D=7` is derived from
`sqrt2 U`, i.e. it silently assumes `L <= U` **and** that square 9's centre is in
`[1/2,L-1/2]^2` (i.e. `Q_9 subset [0,L]^2`).  With `L` literally free, or square 9
literally free in `R^2`, `D=7` is false and `Lip` and `C` collapse with it.

Repair (with the slack quantified, so it costs nothing): state the domain as
> the `l_inf` box of radius `eta = 6e-6` in the 48 coordinates of the sixteen
> squares other than square 9, together with any `L <= 5` and any square 9 with
> `Q_9 subset [0,L]^2`.

At `L <= 5` the bound is `sqrt2*5 - 1/sqrt2 + (5 sqrt2/2) eta = 6.3640 < 7`, so
`D=7`, `C=8` and `Lip=12` all survive unchanged, with room.  The regime actually
used (`L <= L_B < U`) is far inside this.

### GAP 5.2 — the sufficiency chain is nowhere written down

`replay_local.py` lines 220-228 contain **five rational assertions among the
constants and nothing else**.  The script never re-derives `D` from the geometry,
never bounds a Taylor remainder, and never applies `M C eta < 1/2` or
`Lip eta < 1/40` to any constraint.  So the replay certifies the **internal
consistency** of the constants, not the **radius claim**.  The step from
"`M C eta < 1/2` and `Lip eta < 1/40`" to "no admissible packing with `L < L_B`
in this box" exists only as the single sentence "The branchwise lemma from the
previous master review now applies with square 9 omitted", and that lemma is not
reproduced in the audited material.

This is a real gap for the audit as commissioned: **I can certify the constants
and the segment argument, and I cannot certify that they close the local
exclusion, because the closing inequality is not in the material I was given.**
The precise missing statement is:

> a displayed inequality of the form
> `0 <= sum_s mu_s g_s(x) <= <target, x - x0> + M C eta r` for every `x` in the
> box, together with the bootstrap that turns the 32 centre-coordinate targets
> and the `L` target into `r = 0`,

with `M`, `C`, `eta` as above.  Until that is written and replayed, the local
result should stay labelled MASTER_PROVED_AWAITING_AUDIT for the *closure*, even
though the *constants* and the *segment bound* are now audited.

--------------------------------------------------------------------------
## Ninth instance of the catalogue mechanism

Found: **Proposition `prop:budget`** (Item 4a).  It is error #6's exact
mechanism - two *closed* chords lying on the same edge-line double counted -
resurfacing in the statement of a new lemma while the proof quietly excludes it.
Exact five-square witness above; the fix is a one-line strengthening of the word
"generic" and costs no scope.

Two near misses worth recording because they are the same disease in remission:
* Theorem `thm:robust`'s sentence "the remaining square consequently has chord
  length at most `gamma` there" is false at edge-line abscissae; the proof never
  uses it there.  Wording repair given.
* Theorem `thm:cap`'s "worst projection coefficient" sentence replaces a
  **maximum over the four normals** by an upper bound on one unknown normal.  It
  is rescued only by the fact that each square's two normals realise both
  component orderings.  That sentence must be added, or the same substitution in
  a *certificate* (rather than an obstruction) would be a genuine
  disjunction-as-conjunction error.

--------------------------------------------------------------------------
## Consequence for G, stated honestly

These lemmas do **not** close G and do not improve `s_17 >= 4.5625`.

* Corollary `cor:one64` excludes, for every `L <= 4.6756`, every admissible
  17-square packing with at most one tilt exceeding `1/64 rad = 0.8952 deg`.  In
  the 17-dimensional tilt box `[0,pi/4]^17` that set has positive measure but
  relative measure below `17 (1/64)/(pi/4))^16 ~ 1.2e-27`.  It is a genuine
  continuous exclusion and it is a very thin one.
* Theorem `thm:cap` excludes no configuration whatsoever; it retires a family of
  certificates.
* Theorem `thm:hole` excludes no configuration; it produces a 12-parameter
  necessary-condition problem, for the sub-case of exactly fifteen tilts below
  `1/64`, which is itself only part of the complement.
* The negative controls (the master's and mine) show that the natural cheap
  relaxation of that problem - the two separate chord budgets - is strictly
  weaker, at both the master's parameters and the parameters actually proposed.

Remaining complement after this round: all `L < U` configurations with three or
more tilts above `1/64 rad`, together with the fifteen-plus-two case not yet
decided by the missing-cell problem; and, outside the tilt stratification, the
5 excluded angle boxes, the `6e-6` local box, and the `>=16` axis-parallel family
remain the only positive-measure removals.  **G is open.**

--------------------------------------------------------------------------
## Files in this directory

* `REPORT.md` - this report.
* `check_item1.py` - exact rational verification of every constant in Lemma
  `lem:chord` and Corollary `cor:one64`, plus the `delta_max(L)` table.
* `check_item2.py` - symbolic derivative/endpoint identities for `p(a,b)`,
  `delta_*`, the sharpness computation, and the `m x n` domination sweep.
* `check_item3.py` - structured stress tests of `kappa` (0/1/3 jumps, a size-2
  simultaneous jump, endpoint values) and the three-threshold encoding.
* `check_witnesses.py` - exact symbolic checker for the two-square negative
  controls (master's witness and the new one at `L0`, `s=3937/4000`), and the
  five-square edge-line witness against `prop:budget`.

Every script is self-contained, uses exact rational or symbolic arithmetic for
all decisions, prints its own pass/fail, and touches no file outside this
directory.
