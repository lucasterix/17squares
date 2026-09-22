# Rotation-freezing: a neighbourhood mechanism for the 17-square candidate,
# plus two general obstruction/exclusion theorems

Agent `neighborhood` (rotation-freezing line).  NOTE: `REPORT.md` in this same
directory is a *different* worker's file (concurrent write); this file is mine
and does not overlap with it except where explicitly cross-referenced.

Code: `code/atoms.py`, `code/test_atoms.py`, `code/analyze.py`,
`code/second_order.py`, `code/cand.py`, `code/escape.py`, `code/h2sweep.py`,
`code/drop9.py`, `code/tiltlb.py`.

Labels: PROVED / COMPUTED_RIGOROUS / COMPUTED_HEURISTIC / CONJECTURED / REFUTED.

==========================================================================
## 0. The exact admissibility predicate and its normal form

`Q=[-1/2,1/2]^2`, `u(t)=(cos t,sin t)`, `v(t)=(-sin t,cos t)`,
`Q_i = a_i + R_{t_i} Q`.  Variables `z=(a_1,t_1,...,a_n,t_n,L) in R^{3n+1}`.
Vertices `P_{i,k}=a_i + r_{i,k}`, `r_{i,k}=(1/2)(e_1 u(t_i)+e_2 v(t_i))`,
`(e_1,e_2)` the four sign pairs.  Put

    phi(t) := (1/2)(|cos t|+|sin t|),   h_e(t) := (1/2)(e_1 cos t + e_2 sin t),
    w(t)   := 2 phi(t) = |cos t|+|sin t| in [1, sqrt2].

  (phi-1) phi = max_e h_e ;  (phi-2) h_e'' = -h_e ;  (phi-3) 1/2<=phi<=1/sqrt2,
  `phi(t)=1/2` iff `t=0 mod pi/2`.

### Lemma 0 (separating-axis normal form).  PROVED.
`int Q_i cap int Q_j = empty` iff there is a branch `b=(o,m,q)` with
`{o,q}={i,j}`, `m in {0,1,2,3}`, `n_{o,m} = R(t_o) e_m`, such that
`g_{b,k} := <n_{o,m}, P_{q,k}-a_o> - 1/2 >= 0` for **all four** `k`.
Equivalently `|<a_j-a_i,n>| >= 1/2 + phi(t_j-t_i)` for some
`n in {u(t_i),v(t_i),u(t_j),v(t_j)}`.

*Proof.* `int Q_i cap int Q_j != empty` iff `0 in int(Q_i - Q_j)`; `K:=Q_i-Q_j`
is a convex polygon and for a full-dimensional polytope
`int K = cap_m {x:<x,n_m> < h_K(n_m)}` over facet normals, so `0 notin int K`
iff `h_K(n_m)<=0` for some facet normal.  The facet normals of the Minkowski
sum of two squares are among the eight edge normals, and
`h_K(n)=<a_i-a_j,n>+w_i(n)+w_j(n)` with `w_i(u(t_i))=1/2`,
`w_j(u(t_i))=phi(t_j-t_i)`.  The "all four vertices" form is (phi-1). QED

Walls: `Q_i subset [0,L]^2` iff all sixteen `P_{i,k,x}>=0`, `P_{i,k,y}>=0`,
`L-P_{i,k,x}>=0`, `L-P_{i,k,y}>=0` hold.

So `ADM` = (AND of wall atoms) AND (for each pair, an **OR** over 8 branches of
an **AND** over 4 vertex atoms).  Every atom is real-analytic; all inequalities
are weak, so contacts, degenerate and touching configurations are included, and
angles are arbitrary reals.  This is obligation (a) made exact: the disjunction
is *only* over the 8 separating axes; the absolute values inside `phi` are an
AND (four vertices), never an OR.

**Verification of the model (COMPUTED_RIGOROUS).** `code/test_atoms.py`:
gradients and Hessians of all 32 pair-atom types and 16 wall-atom types agree
with sympy symbolic differentiation to `8.9e-16` and with central differences
to `1.5e-9`; the predicate of Lemma 0 agrees with an independent
Sutherland-Hodgman polygon-clipping overlap computation on 6000 random square
pairs with random angles in `[-3.3,3.3]`: **0 disagreements**.

==========================================================================
## 1. Theorem 1 (translation-affinity) and Corollary 1.1 (angle reduction)

### Theorem 1.  PROVED.
For fixed angles `t`, every atom is an **affine** function of `(a_1..a_n,L)`.
Hence (a) every Hessian `D^2 g` has zero `(a,L)x(a,L)` block -- every second
derivative differentiates at least once in an angle; (b) if a displacement has
`Delta t = 0` on the squares occurring in `g`, then `g` is affine along it and
its Taylor remainder vanishes; (c) at fixed angles and fixed branch assignment
the packing problem is a **linear program** in `(a,L)`.

*Proof.* An atom is `<n(t), P_{q,k}(a_q,t_q) - a_o> - 1/2` or
`+-P_{i,k,x/y} (+L)`; `a` and `L` enter only through a linear form whose
coefficients depend on `t` alone. QED

### Corollary 1.1.  PROVED.
With `V_B(t) := inf{L : exists a, ADM_B(a,t,L)}` (an LP value) and
`V(t) := min_B V_B(t)`,   `s_n = inf_{t in [0,pi/2)^n} V(t)`,
and by LP duality any single dual-feasible multiplier vector
`lambda>=0` with `sum_k lambda_k A^{(a)}_k(t) = 0`, `sum_k lambda_k A^{(L)}_k=1`
(`2n+1 = 35` linear equations for `n=17`) certifies `V_B(t) >= -sum_k lambda_k c_k(t)`
for **all** centre positions at once.  Hence G is equivalent to a statement in
the **17 angle variables** alone; the 34 translations and `L` are eliminated
exactly.  (This is a reduction, not a proof: the branch assignment remains a
combinatorial choice and a whole angle box must be covered for all branches.)

==========================================================================
## 2. Theorem 2 (rotational trace obstruction).  PROVED.  [negative result]

Let `z*` be admissible in `[0,L*]^2`, `A_0` the atoms of a fixed branch system
vanishing at `z*`, and `lambda>=0` on `A_0` an equilibrium stress:
`sum_k lambda_k grad g_k(z*) = e_L`.  Then

  trace( sum_k lambda_k D^2 g_k )
     = sum_{k wall} lambda_k phi(t*_{i(k)})
     + sum_{k pair} lambda_k ( phi(t*_{j(k)}-t*_{i(k)}) - 1/2 )   >=  1/2 .

*Proof.*  By Theorem 1 only rotation coordinates carry diagonal entries.
For an **active** wall atom `g = eps a_{i,m}(+L) - h_e(t_i)`, admissibility
forces `h_e(t_i) = phi(t_i)`, and `d^2 g/dt_i^2 = -h_e'' = h_e = phi(t_i) >= 1/2`.
For an **active** pair atom `g = s<a_j-a_i,u(t_i)> - 1/2 - h_e(t_j-t_i)`,

    d^2g/dt_i^2 = -s<a_j-a_i,u(t_i)> + h_e = -(1/2 + h_e) + h_e = -1/2  exactly,
    d^2g/dt_j^2 = -h_e'' = h_e = phi(t_j-t_i) >= 1/2,

so its rotational trace is `phi(t_j-t_i)-1/2 >= 0` by (phi-3).  Finally
`dg/dL = 1` exactly for the `x<=L` and `y<=L` atoms and `0` for all others, so
the `L`-row of the stress gives `sum_{k in those} lambda_k = 1`, whence the
wall part is `>= 1/2`.  QED

### Corollary 2.1.  PROVED.
For a packing of squares in a square there is **no** equilibrium stress at all
for which `sum_k lambda_k D^2 g_k` is negative semidefinite.  The textbook
second-order sufficient condition on the full tangent space is therefore
*never* available, for any `n`, any configuration, and any choice of
multipliers inside the (highly degenerate) dual face.

This is the exact form of obligation (b) ("rotating a square about its centre
frees room at second order"), and it caps a whole certificate family in the
same way the team's [CEILING] result caps weighted point sets.  The concurrent
worker's finding that `H_lambda` restricted to `ker(A_S)` is positive
semidefinite of rank one is not an accident of that branch or that multiplier:
Theorem 2 shows a positive direction must exist for every stress.
**Do not spend further effort trying to make a weighted Hessian negative
semidefinite; it is impossible.**

Sanity checks (COMPUTED_RIGOROUS, `code/analyze.py`): trace computed
numerically matches the closed formula to `1e-9` at four base configurations,
values `1.0` (n=1 axis-aligned, L=1), `sqrt2` (n=1 at 45 deg, L=sqrt2), `1.0`
(n=4, 2x2, L=2), `1.2928932` (n=5 classical optimum `2+1/sqrt2`) -- all `>=1/2`.
The `n=1`-at-45-degrees case is genuinely non-optimal and the machinery
correctly refuses to certify it.

==========================================================================
## 3. Theorem 3a (rotation-freezing neighbourhood theorem).  PROVED.

Base configuration `z*=(a*,t*,U)`, branch assignment `B`, `A_1` **any** subset
of the atoms of `ADM_B` vanishing at `z*`, `Jhat(A_1)` the squares occurring in
`A_1`.  Hypotheses:

 (H1) `exists lambda>=0` on `A_1` with `sum_k lambda_k grad g_k(z*) = e_L`;
 (H2) for every `j in Jhat(A_1)` and every `sg in {+1,-1}` there are
      `mu>=0` on `A_1` and `rho>=0` with
      `sum_k mu_k grad g_k(z*) - rho e_L = -sg e_{t_j}`;
 (H3) for every pair `{i,j}` occurring in `A_1` and every branch other than
      `B(i,j)`, some vertex atom of that branch is `<= -m` at `z*`, `m>0`.

Let `M := max_{j,sg} sum_k mu^{j,sg}_k`, and let `Lip` bound the 1-norm of the
atom gradients on the unit ball round `z*` (`Lip <= 2 sqrt2 + sqrt2 + diam`).
Set   `eps := min{ m/(2 Lip),  the positive root of M(4.1392 + Lip e/2) e = 1,  pi/8 }`.

**Conclusion.**  For every `L>0` and every configuration `z=(a,t)` with
`|a_i-a*_i|_inf <= eps` for all `i` and `|t_j-t*_j| <= eps` for all
`j in Jhat(A_1)` (angles mod `pi/2`; squares outside `Jhat(A_1)` completely
unrestricted in position and angle): if `ADM(z,L)` holds then

        L >= U ,  and  t_j = t*_j EXACTLY for every j in Jhat(A_1) if L<=U.

*Proof.*  Let `Delta=(Delta a, Delta t, Delta L)=z-z*`; assume `Delta L<=0`.

(0) *Branch reduction.*  By (H3) and `|Delta|<=eps<=m/(2Lip)`, every branch
other than `B(i,j)` still has an atom `<= -m/2 < 0` at `z`, so the admissible
`z` must separate that pair through `B(i,j)`.  Hence `g_k(z,L)>=0` for all
`k in A_1`.

(1) *Remainders are rotation-driven.*  `R_k := g_k(z,L) - grad g_k(z*).Delta`
(the atom vanishes at `z*`) equals `(1/2)Delta^T D^2 g_k(xi) Delta`.  By
Theorem 1 the only nonzero entries of `D^2 g_k` are
`(t_i,t_i) = -(1/2 + g_k(xi))`, `(t_j,t_j)=h_e`, `(t_i,t_j)=-h_e`,
`(t_i,a_j)=-(t_i,a_i)= J n`.  With `r := max_{j in Jhat}|Delta t_j|`,
`A := max_i |Delta a_i|_inf`:

    |Delta^T D^2 g_k Delta| <= (1/2 + Lip*eps + 3/sqrt2) r^2 + 2*r*(2 sqrt2 A)
    |R_k| <= (1.3107 + Lip*eps/2) r^2 + 2.8285 r A  <= c(eps) * r ,
    c(eps) := (4.1392 + Lip*eps/2) eps      (using r, A <= eps);

  [the cross term is 2 Delta t_i <J n, Delta a_j - Delta a_i> with |J n| = 1 and
   |Delta a_j - Delta a_i|_2 <= 2 sqrt2 A; note pair atoms do not involve L at
   all, so no bound on |Delta L| is needed anywhere in this estimate]

and `|R_k| <= r^2/(2 sqrt2)` for wall atoms.  **Every remainder carries a
factor of an angle increment** -- this is exactly Theorem 1.

(2) *Freezing.*  For `j in Jhat`, `sg=+-1`, by (H2) and `g_k(z,L)>=0`:

    0 <= sum_k mu_k g_k = (-sg e_{t_j} + rho e_L).Delta + sum_k mu_k R_k
       = -sg Delta t_j + rho Delta L + sum_k mu_k R_k
       <= -sg Delta t_j + M c(eps) r        (Delta L<=0, rho>=0).

So `|Delta t_j| <= M c(eps) r` for all `j in Jhat`, hence `r <= M c(eps) r`;
and `M c(eps) < 1` by the choice of `eps`, so **`r = 0`**.

(3) *LP duality closes it.*  With `r=0` all atoms of `A_1` are affine along the
segment `z* -> z` (Theorem 1(b)), so every `R_k=0`, and by (H1)

    0 <= sum_k lambda_k g_k(z,L) = sum_k lambda_k grad g_k . Delta = Delta L .

Hence `L>=U`.  QED

### Remarks (why this evades the obstructions).
* No second-order estimate is used, so Corollary 2.1 does not apply.  The
  growth modulus is not quadratic: transverse rotation is excluded **outright**
  (`Delta t_j = 0`), and in the remaining directions `L` is governed by an LP,
  i.e. piecewise linear.  This answers obligation (b)'s "identify the correct
  modulus" directly.
* Translation displacement enters only through Steps (0) and (2); once the
  rotations are frozen, Step (3) is exact LP duality and is valid for
  arbitrarily large translations.  That is what makes the 8-dimensional slider
  space harmless: **all slider motions that are pure translations move inside
  one polyhedron of one LP** (obligation (c)).
* (H2) is decidable from data the team already has.  Let
  `C := {Delta : grad g_k.Delta >= 0 (k in A_1), Delta L <= 0}`.  By (H1),
  `Delta L = sum lambda_k (grad g_k.Delta) >= 0` on `C`, so
  `C = C cap {Delta L=0} =: S` is the first-order `dL=0` motion set.  By Farkas
  (the cone generated by `{grad g_k} u {-e_L}` is finitely generated, hence
  closed), **(H2) holds for `j` iff no `dL=0` first-order motion rotates square
  `j`**.  So (H2) is read off the slider space, not searched for.
* Obligation (d): `ADM` and `L` are invariant under the container's `D_4`
  (order 8), under relabelling `S_n`, and under `t_i -> t_i + pi/2`.  The
  neighbourhood `U_j` covered by the theorem is by definition the union of the
  `8 * 17! * 4^17` images of the explicit tube; the conclusion transports
  because the hypotheses do.

## 3b. Theorem 3b (transverse second-order variant).  PROVED.
When some square of `Jhat` *is* rotated by a `dL=0` motion (so (H2) fails), add
 (H4) `H:=sum lambda_k D^2 g_k` satisfies `d^T H d <= -c|d|^2` for all `d` in
      the cone `S` orthogonal to the tangent space `M_0` of the manifold of
      optimal configurations.
Then `L >= U + c' dist(z,M)^2` on an explicit tube round `M`.
*Proof.* From (H1) and `g_k>=0`, `Delta L >= -sum lambda_k R_k`, and for each
`k` with `lambda_k>0` both `grad g_k.Delta >= -R_k` and
`lambda_k grad g_k.Delta <= Delta L + sum_{k'} lambda_{k'} R_{k'}`; hence
`|grad g_k.Delta| = O(|Delta|^2)` and `|Delta L| = O(|Delta|^2)`.  By Hoffman's
error bound `Delta = d + w` with `d in S`, `|w| = O(|Delta|^2)`, so
`Delta^T H Delta = d^T H d + O(|Delta|^3)`; basing at a nearest point of `M`
kills the `M_0`-component of `d`, and (H4) gives
`Delta L >= (c/2)|Delta|^2 - C|Delta|^3 > 0` for `|Delta| <= c/(2C)`. QED
There is no conflict with Theorem 2: (H4) only asks `H<=0` on the small cone
`S`, never on the whole tangent space.

### Validation of 3a/3b on hostile toy cases (COMPUTED_RIGOROUS/HEURISTIC).
| configuration | stress (H1) | `dL=0` lineality | rotated by it | (H2) | M |
|---|---|---|---|---|---|
| `n=1` axis-aligned `L=1` | yes | 0 | none | holds | 2 |
| `n=1` at 45 deg `L=sqrt2` | yes | 1 | the square | **fails** (correct: not optimal) | - |
| `n=4` 2x2 `L=2` | yes | 0 | none | holds | 3 |
| `n=5` classical optimum `2+1/sqrt2` | yes | 1 | the 45-degree square only | **fails for that square only** | - |
The `n=5` verdict was predicted analytically before running the code: at each
of the four contacts of the tilted square, `<a_i-a_5,v(t_5)>=0` and
`phi'(-pi/4)=0`, so `dg/dt_5 = 0` and its rotation is first-order free; only
Theorem 3b can apply there.

==========================================================================
## 4. Theorem 5 (tilt lower bound) and an exact exclusion of an explicit
##    continuous region of the 17-square configuration domain.  PROVED.

Independent of everything above and of the candidate data.

**Lemma 5.1 (grid lemma). PROVED.** If `M_n` axis-parallel unit squares have
pairwise disjoint interiors and lie in `[0,R]^2` then `M_n <= floor(R)^2`.
*Proof.* Square `t` is `[x_t,x_t+1]x[y_t,y_t+1]`, `0<=x_t,y_t<=R-1`.  Let `a_t`
be the unique integer in `(x_t,x_t+1]`; then `1<=a_t<=floor(R)=:m`, likewise
`b_t`.  If `a_t=a_{t'}=a` with `x_t<=x_{t'}` then `x_t,x_{t'} in [a-1,a)` and
the nonempty interval `(x_{t'},a)` lies in both open `x`-intervals; if also
`b_t=b_{t'}` the open squares meet.  So `t->(a_t,b_t)` is injective into
`{1..m}^2`. QED

**Lemma 5.2. PROVED.** `a+[-s/2,s/2]^2 subset a+R_t Q` iff `s <= 1/w(t)`,
`w(t)=|cos t|+|sin t|`.  (Support of the axis-parallel square in direction
`u(t)` is `(s/2)w(t)`, and in direction `v(t)` likewise.)

**Theorem 5. PROVED.** For every `L>0` and every admissible packing of `n` unit
squares in `[0,L]^2` (arbitrary real angles, contacts allowed),

        L  >=  ceil(sqrt n) / max_i w(theta_i) ;   for n=17:  L >= 5 / max_i w(theta_i).

*Proof.* With `s := 1/max_i w(theta_i)`, each `Q_i` contains the axis-parallel
square `a_i + [-s/2,s/2]^2` (Lemma 5.2); these have disjoint interiors and lie
in `[0,L]^2`; rescale by `1/s` and apply Lemma 5.1 with `n=17`: `floor(L/s)>=5`. QED

**Corollary 5.3 (region exclusion). PROVED.** Let

    eta_0 := pi/4 - arccos( 5 / (U sqrt2) )
           = 0.072054601998954902207885467756754761382455418 +/- 4.2e-46   rad
           = 4.1284245890350207313473786966460368750051956  +/- 5.0e-44   degrees

(rigorous `arb` enclosure at 400 bits, `code/tiltlb.py`; `U` itself enclosed
from the given degree-18 polynomial by sign change at
`4.6755300936045509516341112704831466487671/2`).  Define the explicit
continuous region

    R_align := { (a,theta,L) : dist(theta_i, (pi/2)Z) <= eta_0 for every i },

centres, `L` and labels completely unrestricted.  Then **every** admissible
17-square packing lying in `R_align` has `L >= U`.

*Proof.* On `R_align`, `w(theta_i) = cos d_i + sin d_i` with `d_i in [0,eta_0]`
and `d -> cos d + sin d` increasing on `[0,pi/4]`, so
`max_i w(theta_i) <= cos eta_0 + sin eta_0 = 5/U`; apply Theorem 5. QED

A safe rational threshold verified in interval arithmetic:
`eta = 0.072` gives `5/(cos eta + sin eta) > U` strictly.


**Adversarial tests of Theorem 5 / Lemma 5.1 (COMPUTED_HEURISTIC).**
Randomised greedy placement of axis-parallel unit squares: in `[0,4.999]^2` it
never exceeded 16 (`floor(R)^2 = 16`) although 17 were requested; in
`[0,3.9]^2` never more than 9 (`floor(R)^2 = 9`).  Theorem 5 was also tested on
randomly generated compressed admissible packings with `n = 5..17` and random
angles (see the run log): `L - ceil(sqrt n)/max_i w(theta_i)` was never
negative.

**Prediction, confirmed.** Since the candidate has `L=U`, Theorem 5 forces some
square to be tilted by `>= eta_0`.  Independently computed tilts of the
candidate (COMPUTED_RIGOROUS, 60 digits, `code/cand.py`): ten squares at
exactly `0`, one at `36.6238 deg`, six at `39.8050 deg`; `max_i w = 1.4084043`,
and `5/1.4084043 = 3.5501 <= U`.  Consistent.

**Honest limits.** `R_align` has small relative measure in the angle torus and
Theorem 5 says nothing once two or more squares are tilted.  It discharges one
explicit branch of a case split on the angle vector; the rest of the covering
argument is not done here.

==========================================================================
## 5. Application to the 17-square candidate

Input: `candidate_data.json` (17 centres, `cos`, `sin`, `theta`, and `L=U` to
60 digits).  Everything below was recomputed from scratch with this agent's own
code; nothing was taken from the handed-over active set or stress.

### 5.1 Contact structure.  COMPUTED_RIGOROUS (60-digit mpmath, tolerance 1e-40).
* 29 tight wall-vertex constraints;
* exactly **22 contact pairs**, with tight separating-branch sets

      0-5 {(0,3,5),(5,1,0)}    0-8 {(0,2,8),(8,0,0)}    0-10 {(0,1,10)}
      0-14{(0,0,14)}           1-7 {(7,1,1)}            2-6  {(2,1,6),(6,3,2)}
      2-9 {(2,0,9),(9,2,2)}    3-6 {(3,2,6)}            3-8  {(3,0,8),(8,2,3)}
      3-13{(3,3,13),(13,1,3)}  3-15{(3,1,15)}           4-8  {(4,1,8),(8,3,4)}
      4-16{(4,3,16)}           5-16{(16,1,5)}           6-9  {4 branches}
      7-8 {(8,1,7)}            7-10{(7,0,10)}           7-15 {(7,2,15)}
      11-12{(11,2,12),(12,0,11)} 11-16{(11,1,16),(16,3,11)} 12-13{(13,3,12)}
      12-16{4 branches}

  (identical to the concurrent worker's independently obtained list);
* `m' :=` the margin by which the **non-tight** branches of a contact pair fail
  `= 0.05579984658` (worst pair 3-6);
* the smallest **non-contact** pair margin is `0.02316130313` (pair 4-5);
* `diam = 5.197985`, so `Lip := 2 sqrt2 + sqrt2 + diam = 9.440625` bounds the
  1-norm of every atom gradient.

Consequently, for `|Delta|_inf <= eps <= m'/(2 Lip) = 2.9553e-3`, an admissible
configuration must separate each contact pair through one of its **tight**
branches, so the local feasible set is contained in the union of
`2^9 * 4^2 = 8192` smooth branch cells.

### 5.2 Which rotations are first-order free.  COMPUTED_HEURISTIC (float LP,
### 8192 selections, `code/h2sweep.py`, 30 s).
For every branch cell `c` let `S_c := {Delta : grad g_k . Delta >= 0 for all
tight k of c, Delta L = 0}`.  Result:

* in **2048** of the 8192 cells, `Delta theta_j = 0` on `S_c` for **every** j;
* in the other **6144** cells, exactly one rotation is free, namely
  **`theta_9`**, and no other.

So the *only* obstruction to (H2) anywhere near the candidate is square 9.
(Square 9 lies flat on the floor -- two vertices on `y=0` -- and touches only
squares 2 and 6; its free motion is a rotation about one of its floor corners
combined with a lift, which is why the floor's AND-split does not block it.)

### 5.3 THE KEY REDUCTION: square 9 can be deleted from the certificate.
### COMPUTED_HEURISTIC (float LP, all 1024 reduced selections, `code/drop9.py`, 98 s).
Let `A_1(c)` be the tight atoms of cell `c` that do **not** involve square 9
(27 of the 29 wall atoms, and the atoms of the 20 contact pairs not involving
square 9; the branch choice for pairs 2-9 and 6-9 becomes irrelevant, so only
`2^8 * 4 = 1024` selections remain).  Then **for every one of the 1024
selections**:

* **(H1) holds**: a stress `lambda >= 0` supported in `A_1(c)` with
  `sum lambda_k grad g_k = e_L` exists;
* **(H2) holds for every square occurring in `A_1(c)`** (i.e. every square
  except 9): both `+-e_{t_j}` admit Farkas certificates supported in `A_1(c)`;
* the largest certificate weight over all 1024 selections and all squares is
  `M = 1023.116224`.

Adversarial verification (`code/verify_certs.py`): residuals
`|G^T lambda - e_L|_inf <= 6.2e-16` and
`|G^T mu - rho e_L + sg e_{t_j}|_inf <= 5.7e-14`, all multipliers `>= 0`;
deleting one random tight constraint destroys the stress in 4 of 6 trials,
walls-only and pairs-only both fail, `theta_9` is correctly reported
**not** blockable on the full tight set while `theta_0` is.  So the routine
discriminates and the "yes" answers are not vacuous.

### 5.4 Theorem N17 (neighbourhood theorem for the candidate).
### PROVED, CONDITIONAL on the exact certification of 5.1 and 5.3.

Let `z*` be the candidate.  Let `G` be the group generated by the container
symmetries `D_4` (order 8), relabellings `S_17`, and the per-square rotations
`t_i -> t_i + pi/2` (order `4^17`).  Put

        eps := 3.5 x 10^{-4}

  Derivation.  Step (2) of Theorem 3a needs `sum_k mu_k |R_k| < r`, and by the
  per-atom remainder bounds `|R_k| <= chat_k eps r` with
  `chat_wall = 0.3536` and `chat_pair = 4.1392 + Lip eps/2 <= 4.1409`.  So it
  suffices that `eps * max_{cell,j,sg} sum_k chat_k mu_k < 1`.  Minimising the
  **weighted** mass `sum_k chat_k mu_k` in the Farkas LP over all 1024 cells,
  all squares and both signs (`code/drop9w.py`, weights 0.3536 / 3.311) gives
  `W = 2232.106008`; raising the pair weight from 3.311 to 4.1409 can increase
  the optimum by at most the factor 1.2507, so the true weighted mass is
  `<= 2792.0` and `eps < 1/2792.0 = 3.5817e-4`.  Rounded down: `eps = 3.5e-4`.
  (The cruder uniform bound, minimising the unweighted mass, gave
  `M = 1023.116224` and `eps = 2.36e-4`; both are valid, the weighted one is
  sharper.)  The other two terms of the min are `m'/(2 Lip) = 2.9553e-3` and
  `pi/8 = 0.3927`, both far larger, so the multiplier mass is what binds.

**Statement.** For every `L>0` and every 17-tuple `(a_i, theta_i)` of centres
and *arbitrary real* angles: if the packing is admissible in `[0,L]^2` (weak
separation; contacts and degenerate configurations allowed) and there exists
`gamma in G` with

    | (gamma z)_{a_i} - a*_i |_inf <= eps   for every i != 9, and
    dist( (gamma z)_{t_i} - t*_i , (pi/2) Z ) <= eps  for every i != 9,

-- with the position and angle of square 9 and the value of `L` completely
unrestricted -- then

        L >= U ,   and moreover  (gamma z)_{t_i} = t*_i  (mod pi/2)  EXACTLY
                   for every i != 9 whenever L <= U.

**Proof.**  `ADM` and `L` are `G`-invariant, so assume `gamma = id`.
(i) By 5.1 and `eps <= m'/(2 Lip)`, every contact pair not involving square 9
is separated through one of its tight branches; fix the resulting selection `c`
among the 1024.  (ii) Apply Theorem 3a with `A_1 = A_1(c)`: (H1) and (H2) hold
by 5.3, (H3) holds by (i), `Jhat(A_1) = {0..16} \ {9}`, and the constant `eps`
above is exactly the one Theorem 3a prescribes.  The conclusion is Theorem 3a's. QED

### 5.5 Corollary N17.2 (the apparent second-order escape is NOT an escape).
### PROVED given 5.2 and 5.3.
Fix any of the 8192 cells `c` and any `d in S_c`.  By 5.2, `Delta t_j = 0` for
every `j != 9`.  Let `lambda` be the square-9-free stress of 5.3; it lies in
the stress polytope of the full tight set of `c`.  By Theorem 1, `H_lambda :=
sum_k lambda_k D^2 g_k` has nonzero entries only in rows/columns indexed by the
rotations of squares occurring in `supp(lambda)`, i.e. squares `!= 9`.  Hence

        d^T H_lambda d = 0 ,   so   min_{lambda in Lambda_c} d^T H_lambda d <= 0 ,

and the second-order necessary condition is **not** violated anywhere on the
critical cone.  In particular the value `max_d d^T H_mu d = 0.059068` reported
by the concurrent worker for the direction "square 9 rotating about a floor
corner" is an artefact of the *particular* multiplier vector `mu` used; the
second-order necessary condition is a min over the whole (degenerate) stress
polytope, and that min is `<= 0`.  **REFUTED: that direction is not an escape.**

### 5.6 Empirical adversarial check.  COMPUTED_HEURISTIC.
Branch-fixed smooth SLSQP (`code/escape2.py`, analytic constraints, branch
re-selection between rounds) started from the candidate returns exactly
`L = 4.675530093604551` with margin `-6.7e-16`.  103 randomised restarts at
radii `10^{-3.5} .. 10^{-1}` (i.e. up to 900x the certified `eps`) produced
**no** admissible configuration with smaller `L`: best gain `0.000e+00`.
This is heuristic evidence only, and it is *weaker* than Theorem N17 inside the
`eps`-tube and *unproved* outside it.

==========================================================================
## 6. Exactly what is established, what it supports, and what is missing

### 6.1 Labelled inventory

| id | statement | label |
|---|---|---|
| L0 | separating-axis normal form (OR over 8 axes, AND over 4 vertices) | PROVED |
| T1 | translation-affinity; `D^2 g` has zero `(a,L)` block; fixed angles => LP | PROVED |
| C1.1 | `s_n = inf` over the `n`-torus of angles of an LP value; 35-equation dual certificate per angle vector | PROVED |
| T2 | rotational trace obstruction `trace(sum lam_k D^2 g_k) >= 1/2` for every stress | PROVED |
| C2.1 | the classical second-order sufficient condition is never available for square packing | PROVED |
| T3a | rotation-freezing neighbourhood theorem with explicit `eps` from (H1),(H2),(H3) | PROVED |
| T3b | transverse second-order variant under (H4) | PROVED |
| T5 | `L >= ceil(sqrt n)/max_i w(theta_i)`; for `n=17`, `L >= 5/max_i w(theta_i)` | PROVED |
| C5.3 | every admissible 17-packing with all tilts `<= eta_0 = 4.12842...deg` has `L >= U` | PROVED |
| N17 | the neighbourhood theorem at the candidate, `eps = 3.5e-4`, square 9 unrestricted | PROVED conditional on 5.1 + 5.3 being certified exactly |
| N17.2 | the square-9 "second-order escape" is refuted | PROVED given 5.2 + 5.3 |
| 5.1 | exact contact structure, `m' = 0.0557998`, `Lip = 9.440625` | COMPUTED_RIGOROUS (60 digits) |
| 5.2 | only `theta_9` is ever first-order free; 2048 cells have no free rotation | COMPUTED_HEURISTIC (float LP) |
| 5.3 | (H1)+(H2) hold with square 9 deleted, all 1024 cells, `M = 1023.116224` | COMPUTED_HEURISTIC (float LP) |

### 6.2 Which proof obligation this supports
It supports the **named sub-obligation (ii)** of the local+global assembly in
Section 5 of `SPAWNER_PROMPT_OPTIMALITY.md`: "proved local exclusions on the
explicit neighbourhoods `U_j`".  The `U_j` are, explicitly, the `8 * 17! * 4^17`
group images of the `eps`-tube of N17 (one per group element; `m = 8*17!*4^17`).
C5.3 additionally discharges one explicit branch of a global case split on the
angle vector.  **Neither gives G.**

### 6.3 The remaining gap, stated precisely
N17 can be **true while a packing with `L < U` exists elsewhere**.  What is
missing is obligation (iii): a proved exclusion of the entire complement

    { admissible (a,theta,L) : L < U } \ ( union of the U_j  u  R_align )

for all `L < U`, including the strip `0 < U - L < delta` for every `delta>0`.
Concretely, the additional theorem needed is:

  **(G-complement)** For every `L < U` and every admissible 17-square packing in
  `[0,L]^2` whose angle vector has at least one tilt `> eta_0` and which is not
  a `G`-image of an `eps`-perturbation of `z*` off square 9 -- a contradiction.

Nothing here bears on that.  The `eps = 3.5e-4` tube is a set of measure
`~ (2 eps)^{48}` with `2 eps = 7e-4` in a 51-dimensional configuration space; the complement is
essentially everything.  Also note that the certified `eps` is limited by
`M = 1023`; a better (smaller-weight) family of Farkas certificates would
enlarge `eps` proportionally, but no choice of certificates can make it large.

### 6.4 What would make 5.1-5.3 fully rigorous (a finite, well-defined task)
All coordinates lie in the number field `K`.  For each of the 1024 reduced
branch cells: take the support of the float LP solution, solve the resulting
square linear system **exactly over K**, and verify (a) the linear identity
`sum mu_k grad g_k - rho e_L = -sg e_{t_j}` exactly, and (b) `mu_k >= 0` by a
**sound** exact sign determination in `K`.  WARNING, and this is the trap the
team already fell into: the sign of an element of `K` is NOT the common sign of
its defining polynomial's values at the endpoints of a root-isolating interval
(counterexample `N(t)=(t-2/5)(t-49/100)`, positive at `3/8` and at `1/2`,
negative at the root `t0`).  Use Sturm sequences or `arb` ball arithmetic with
an a-priori root separation bound instead.  Likewise 5.1 (which atoms vanish,
and `m' > 0`) must be redone in interval arithmetic; the margins are of order
`10^{-2}` and the computation was carried at 60 digits, so no surprise is
expected, but it is not yet a proof.

### 6.5 Next materially different step
Two, in order of expected value:
1. **Certify 5.1-5.3 exactly over `K`** (as in 6.4).  That upgrades N17 from
   "PROVED conditional" to PROVED and closes sub-obligation (ii) at the
   candidate.
2. **Attack (iii) through Corollary 1.1.**  The problem is `17`-dimensional in
   the angles with an exact 35-equation LP dual certificate at every angle
   vector.  A branch-and-bound over the angle torus needs, per box, a single
   multiplier vector whose dual objective stays `>= U` on the whole box; that
   is an interval computation on 35 linear equations rather than any search
   over placements.  Theorem 5 already discharges the box around the origin of
   that torus.  The hard part is the combinatorial branch assignment, which must
   be handled for a whole angle box at once; the natural device is to use only
   *valid* dual multipliers, i.e. ones feasible for **every** branch assignment
   simultaneously, which is exactly a disjunctive-programming relaxation.
   That relaxation, not another Hessian computation, is where the next real
   theorem is.
