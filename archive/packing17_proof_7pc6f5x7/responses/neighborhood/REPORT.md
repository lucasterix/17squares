# Neighbourhood analysis around the 17-square candidate at L = U
### worker: `neighborhood`.  Scripts: `/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/`
### Input data: `/Users/lucas/Documents/ChatGPT/maths/candidate_data.json` (60 significant digits)

**Headline.** I did not obtain the neighbourhood theorem, and I did not obtain a
refutation. What I did obtain, and what is new, is:

* **(N0)** a PROOF that the handed-over [STRESS] certificate is invalid — 9 of its 44
  multipliers sit on constraints that are not packing constraints;
* **(N1)** the correct local disjunctive description of the feasible set — exactly 22
  contact pairs, exactly 8192 separating-branch selections, with explicit margins
  and an explicit radius rho_0 = 1/250 inside which that description is exhaustive;
* **(N2)** first-order rigidity restored and strengthened: it holds on **every one** of
  the 8192 branch selections, with a valid stress;
* **(N3)** a **negative structural theorem**: at this configuration the classical
  second-order sufficient condition fails in *every* branch selection and for *every*
  admissible multiplier, because the weighted constraint Hessian restricted to the
  tangent space of the stressed-constraint manifold is a **multiplier-independent**
  form that always has a strictly positive eigenvalue. So "positive stress + negative
  semidefinite weighted Hessian" is a **capped certificate family** here, exactly as the
  weighted point sets are capped at 4.64. Do not spend a worker on it.
* **(N4)** identification of the only square with rotational freedom (square 9), a
  refutation of the claim that rotation is frozen on all 17 squares, and identification
  of the mechanism that freezes the other sixteen (container-corner and floor **cusps**,
  a |d theta| penalty, not a quadratic one);
* **(N5)** the mechanism that *does* handle (a) and (b) simultaneously — a
  **second-order LP** — together with the computation showing that the strongest
  second-order escape candidate (L decreasing like -0.0299 s^2 along an exact
  constraint manifold) is killed by it; and the precise statement of what is still
  missing.

Labels used: PROVED / COMPUTED_RIGOROUS (exact or interval) / COMPUTED (floating point,
reproducible, not certified) / CONJECTURED / REFUTED.

---

## 0. Exact constraint model (this is the object everything below refers to)

Configuration `z = (a_1,t_1,...,a_17,t_17,L) in R^52`, `a_i=(x_i,y_i)` centres, `t_i`
arbitrary real angles, `L>0`. Vertices
`P_{q,k} = a_q + r_{q,k}`, `r_{q,k} = (1/2)(e1 u_q + e2 v_q)`,
`u_q=(cos t_q,sin t_q)`, `v_q=(-sin t_q,cos t_q)`,
`(e1,e2)=(+,+),(-,+),(-,-),(+,-)` for `k=0,1,2,3`.

**Walls** (conjunction; smooth in every variable, no branch choice):
for every `q` and every `k`,
`P_{q,k,x} >= 0`, `P_{q,k,y} >= 0`, `L-P_{q,k,x} >= 0`, `L-P_{q,k,y} >= 0`.

**Pairs.** By the separating-axis theorem for convex polygons,
`int Q_i ∩ int Q_j = ∅` **iff** there is a *branch* `b=(o,m,q)` with `{o,q}={i,j}`,
`m in {0,1,2,3}`, `n_{o,m} = R(t_o) e_m` (`e_0..e_3 = +x,+y,-x,-y`), such that

    G_b(z) := min_{k=0..3} [ n_{o,m} . (P_{q,k} - a_o) ] - 1/2  >= 0.

So the pair condition is an **OR of 8 branches**, each an **AND of 4 smooth vertex
inequalities** `g(o,m,q,k) = n_{o,m}.(P_{q,k}-a_o) - 1/2 >= 0`. Weak separation
(`G_b = 0`) is allowed, which is what "boundary contact allowed" means. In the
closed form (`phi = t_o + m pi/2`, `chi_k = atan2(e2,e1)`)

    g = cos(phi)(x_q-x_o) + sin(phi)(y_q-y_o) + (1/sqrt2) cos(t_q + chi_k - phi) - 1/2,

which makes the derivatives below immediate.

**Derivatives** (FINITE-DIFFERENCE VERIFIED to 1e-17 at 24 random arguments,
script `fd.py`; this is the adversarial test of the formula, not of the candidate):

    grad: d/da_q = n,  d/da_o = -n,  d/dt_q = n . J r_{q,k},  d/dt_o = (Jn).(P_{q,k}-a_o)
    Hess: H[t_o,t_o] = -(g + 1/2),   H[t_q,t_q] = -c,   H[t_o,t_q] = H[t_q,t_o] = c,
          H[t_o,a_q] = Jn,  H[t_o,a_o] = -Jn,   all other entries 0,
          where c = n . r_{q,k},  J = rotation by +pi/2.
    Wall constraint: the only nonzero Hessian entry is H[t_q,t_q] = -n_wall . r_{q,k}.

Two consequences used repeatedly.
* At an **active** pair constraint `g=0`, `H[t_o,t_o] = -1/2` exactly.
* `h(psi) := (1/2)(|cos psi| + |sin psi|)` is the half-width of a unit square in a
  direction at angle `psi` to its own axes. It is **concave** on each interval where it
  is smooth (`h'' = -h`), with **upward kinks** at `psi ≡ 0 (mod pi/2)`:
  `h(psi) = 1/2 + |psi|/2 - psi^2/4 + O(|psi|^3)`.
  The `|psi|/2` term is the **cusp**: at a parallel edge-to-edge or flat-on-the-wall
  contact, tilting costs room at FIRST order. Away from the kinks the `-psi^2/4`-type
  term dominates and tilting FREES room at second order. Both phenomena occur here and
  the whole difficulty (b) is the competition between them.

---

## 1. PROVED. The handed-over equilibrium stress is not a valid certificate

**Statement N0.** Of the 44 constraints carrying positive multipliers in [STRESS],
exactly nine are not constraints of the packing problem. In the indexing of
`candidate_data.json["active"]` they are

| idx | label | branch value `G_b` at the candidate |
|---|---|---|
| 56  | `pair o1 m2 <- sq15 v2`  | -1 |
| 162 | `pair o10 m3 <- sq1 v3`  | -1 |
| 164 | `pair o10 m1 <- sq14 v1` | -1 |
| 176 | `pair o11 m3 <- sq9 v2`  | -1 |
| 223 | `pair o14 m0 <- sq5 v3`  | < 0 |
| 225 | `pair o14 m1 <- sq10 v1` | -1 |
| 238 | `pair o15 m0 <- sq1 v0`  | -1 |
| 259 | `pair o16 m3 <- sq6 v3`  | -1 |
| 272 | `pair o16 m0 <- sq14 v0` | < 0 |

*Proof.* Each is a vertex-on-edge-line incidence `g(o,m,q,k)=0` for a branch `(o,m)`
whose branch value `G_{(o,m,q)} = min_k g(o,m,q,k)` is strictly negative, i.e. the
edge-line does not separate the pair. Take idx 176. `o=11` is the axis-parallel square
at `(L-1/2,1/2)`, `m=3` gives `n=(0,-1)`, and the branch asserts
`-(P_{9,k,y} - 1/2) - 1/2 >= 0`, i.e. `P_{9,k,y} <= 0` for all four vertices `k` of
square 9. Square 9 is the axis-parallel square at `(3/2,1/2)`, its vertices have
`y in {0,1}`, so `G = -1`. As a function of `z` the listed vertex inequality reads
`(y_11 - 1/2) - P_{9,2,y} + O(t_11^2) >= 0`, which is FALSE on admissible packings
(lift square 9 off the floor while square 11 stays on it). A Farkas multiplier may only
be placed on an inequality valid on the whole feasible set. ∎

Of the 276 listed active constraints only **121** lie in a separating branch; **155**
are such spurious incidences. CONSEQUENCE: "no infinitesimal motion decreases L" was
**not** established by the handed-over certificate. (It is true; see N2.)

*This is the failure mode the task description calls (a), and it is not hypothetical:
it had already corrupted the stress that the team was treating as proved.*

---

## 2. COMPUTED_RIGOROUS. The true local structure, and the number 8192

All numbers below are from 60-digit evaluation at the exact candidate; every margin is
larger than `10^{-2}`, i.e. 58 orders of magnitude above the evaluation error, so the
classification is robust (an interval replay is still owed, see §7).

**Wall contacts: 15**, with tight vertices
`sq1 x>=0 [1,2]`, `sq1 y<=L [0,1]`, `sq2 x>=0 [1,2]`, `sq2 y>=0 [2,3]`, `sq5 x<=L [3]`,
`sq6 x>=0 [1,2]`, `sq9 y>=0 [2,3]`, `sq10 y<=L [0,1]`, `sq11 y>=0 [2,3]`,
`sq11 x<=L [0,3]`, `sq12 y>=0 [2,3]`, `sq14 x<=L [0,3]`, `sq14 y<=L [0,1]`,
`sq15 x>=0 [1,2]`, `sq16 x<=L [0,3]`  — 29 tight wall-vertex constraints.
Smallest *positive* wall margin: **0.5832845047** (`sq0`, `y<=L`).

**Contact pairs: exactly 22**, with their complete sets of tight separating branches:

```
 0-5  {(0,3,5),(5,1,0)}       0-8  {(0,2,8),(8,0,0)}     0-10 {(0,1,10)}
 0-14 {(0,0,14)}              1-7  {(7,1,1)}             2-6  {(2,1,6),(6,3,2)}
 2-9  {(2,0,9),(9,2,2)}       3-6  {(3,2,6)}             3-8  {(3,0,8),(8,2,3)}
 3-13 {(3,3,13),(13,1,3)}     3-15 {(3,1,15)}            4-8  {(4,1,8),(8,3,4)}
 4-16 {(4,3,16)}              5-16 {(16,1,5)}            7-8  {(8,1,7)}
 7-10 {(7,0,10)}              7-15 {(7,2,15)}            11-12{(11,2,12),(12,0,11)}
 11-16{(11,1,16),(16,3,11)}   12-13{(13,3,12)}
 6-9  {(6,0,9),(6,3,9),(9,1,6),(9,2,6)}         (CORNER contact)
 12-16{(12,0,16),(12,1,16),(16,2,12),(16,3,12)} (CORNER contact)
```
11 pairs with one tight branch, 9 with two, 2 with four:  **2^9 * 4^2 = 8192**.

**Three margins that make the description exhaustive.**
* smallest gap over the 114 non-contact pairs: **delta_0 = 0.02316130313** (pair 4-5;
  then 0.0240 at 4-13, 0.024052 at 9-13, 0.039469 at 3-7);
* largest *non-tight* branch value inside a contact pair:
  **-m = -0.05579984658** (pair 3-6, branch `(6,0,3)`);
* smallest positive wall margin 0.58328.

**WARNING, and a correction of a claim in circulation.** Eight further pairs have a
*tight branch* while being nowhere near contact, because two distant squares can have
edges on the same line: `1-9`, `2-16`, `6-11`, `12-14` (true gap **2.6755300936**),
`6-12`, `9-16` (**1.6755300936**), `9-15` (**1.1134601390**), `5-6` (**2.2671300000**).
Counting these as contact pairs, and imposing one of their tight branches, is the
(a)-error in its subtlest form: the pair is already separated with margin 2.68 by
another disjunct, so it imposes **nothing** on the local cone. Including them shrinks
the first-order cone and manufactures false rigidity conclusions (see §5).

**Lemma N1 (exhaustive local disjunction).** Set `rho_0 = 1/250`. Let `z` be admissible
with `|z - z*|_inf <= rho_0`. Then (i) all 114 non-contact pairs remain separated by the
branch that separates them at `z*`; (ii) for each of the 22 contact pairs, the branch
that separates `z` must be one of the listed tight branches; (iii) every wall constraint
with positive margin at `z*` stays positive. Hence

    F ∩ B_{rho_0}(z*)  ⊆  ∪_{c in {8192 selections}} F_c ,

where `F_c` is the *smooth* system consisting of all 4x4x17 wall vertex inequalities
together with the four vertex inequalities of the chosen branch of each contact pair.

*Proof.* For a vertex constraint `g`, on `|z-z*|_inf <= 1/10` the gradient 1-norm is
bounded by `2 + |a_q-a_o| + 2/sqrt2`. For any pair whose true gap is `<= 1/2` the two
squares are within distance `1/2` of each other, hence `|a_q-a_o| <= sqrt2 + 1/2`, so
the 1-norm is `<= 5.329`; for a pair with gap `> 1/2` use the crude bound
`|a_q-a_o| <= sqrt2 (L-1) <= 5.199`, 1-norm `<= 8.62`. A min of such functions is
Lipschitz with the same constant. Then `5.329 * rho_0 = 0.02132 < delta_0` gives (i) for
close pairs, `8.62 * rho_0 = 0.0345 < 1/2` gives (i) for far pairs,
`5.329 * rho_0 = 0.02132 < m = 0.05580` gives (ii), and `2.708 * rho_0 < 0.583` gives
(iii). ∎  *(COMPUTED_RIGOROUS modulo an interval replay of the three margins.)*

This is the explicit resolution of obstruction **(a)** *at the candidate point*. It is
not yet the resolution along the whole slider family — see §6 and §7.

---

## 3. COMPUTED. First-order rigidity on every one of the 8192 branch selections

**Statement N2.** For each of the 8192 branch selections `c`,
`e_L in cone{ grad g_k(z*) : k tight in F_c }`. Equivalently the LP

    min d_L   s.t.  grad g_k(z*) . d >= 0 for all tight k of F_c,  |d|_inf <= 1

has optimum exactly 0 — for all 8192. Script `a3.py`.

For the default selection the max-support multiplier has `|S| = 45` of the 62 tight
constraints, all `lambda_k > 0`, `min lambda = 0.00714816`, `sum lambda = 5.2363655`,
residual `|A^T lambda - e_L|_inf = 3e-16`. Over all 8192 selections: support size
41..45, `min lambda >= 0.0051569571`, `sum lambda = 5.236366` (constant — the value of
the dual LP), `dim ker A_S` between 7 and 11.

**ADVERSARIAL TEST of the decision procedure** (`a4.py`), as required. The LP returns
`-1` when the walls are dropped and `-1` when the pair constraints are dropped; deleting
any single one of seven particular tight wall constraints already produces a strict
descent direction (`W sq5 x<=L v3` gives `-0.2867`, `W sq15 x>=0 v1` gives `-0.2452`,
`W sq10 y<=L v0` gives `-0.2004`, ...); 28 of 30 random subsets of the tight set give
descent. So "optimum 0" is not a degenerate artefact of an over-determined LP.

Status: COMPUTED (floating point). To be PROVED it needs an exact replay over
`K = Q[t]/(P_t)`; see §7. *N0 is repaired: the first-order conclusion the team wanted
is true, and true in a much stronger form (all branches, not one), but the certificate
that was in the files did not establish it.*

---

## 4. COMPUTED. A negative structural theorem: the quadratic route is capped

Fix a branch selection `c`, let `S` be the support of a *relative-interior* multiplier
(the union of all multiplier supports; canonical), `A_S` the matrix of stressed
gradients, `Z` a basis of `ker A_S`, and `H_lambda = sum_k lambda_k grad^2 g_k(z*)`.

**Lemma N3 (multiplier independence).** For `d in ker A_S`, the number
`d^T H_lambda d` is the same for **every** multiplier `lambda` admissible in branch `c`.
*Proof.* `A_S` has full row rank, so `N = {g_k = 0, k in S}` is a manifold with
`T_{z*}N = ker A_S`. Let `z(s)` be a `C^2` curve in `N` with `z(0)=z*`, `z'(0)=d`. For
any admissible multiplier, `sum_k lambda_k g_k(z(s)) ≡ 0` on `N` (supp ⊆ S), and
Taylor-expanding with `sum lambda_k grad g_k = e_L` gives
`0 = s*0 + (s^2/2)(L''(0) + d^T H_lambda d) + O(s^3)`, so
`d^T H_lambda d = -L''(0)`, a geometric quantity. ∎

Write `Q_c := Z^T H_lambda Z` (well defined by N3), and let
`C_c = { d : grad g_k . d >= 0 for all tight k of F_c, d_L <= 0 }` be the critical cone
(by N2, `d_L = 0` and `grad g_k . d = 0` for `k in S` on `C_c`, so `C_c ⊆ ker A_S`).

**Statement N4 (SOSC is unavailable, in every branch, for every multiplier).**
For every one of the 8192 selections, `Q_c` has at least one strictly positive
eigenvalue (largest positive eigenvalue ranges from `+0.02256804` to `+0.31048235`
over the 8192), and
`max{ d^T H_lambda d : d in C_c, |d|=1 } >= 0`.
Consequently the classical second-order sufficient condition — which for
`min L s.t. g>=0` requires `d^T H_lambda d < 0` on `C_c \ {0}` — **fails in every
branch and for every admissible multiplier**. Moreover in **5120** of the 8192
selections the maximum over the cone is strictly positive.

**Why this matters, stated at the generality the coordinator asked for.** The Hessian
identities above are not special to 17 squares: for ANY `n`, ANY `L`, ANY admissible
configuration and ANY multiplier in the dual face, at an ACTIVE pair contact the
`(t_o,t_o)` entry of that constraint's Hessian is exactly `-(g+1/2) = -1/2`, and for the
active vertex of the other square `H[t_q,t_q] = -n.r_{q,k} = +h(psi) >= +1/2` (the
touching vertex is the minimiser of `n.(P-a_q)`, so `n.r = -h(psi)`). The positive
entries always outweigh the negative ones on the diagonal, so `trace H_lambda > 0` and
`H_lambda` is never negative semidefinite *on the full space*. That much is elementary
and does NOT by itself kill SOSC, because SOSC only asks for negativity on the critical
cone. What N4 adds, and what is needed, is the statement **on the critical cone**, which
is a genuine computation about this configuration. **Record the pair as a capped
certificate family, analogously to the weighted-point-set ceiling: no "positive stress +
negative (semi)definite weighted Hessian" certificate exists at this candidate.**

**The mechanism (the |d theta| cusp), made explicit.** For the default branch selection
the spectrum of `Q_c` on the 7-dimensional `ker A_S` is
`(0,0,0,0,0,0, +0.02256804)` — six exact zeros, one positive eigenvalue, nothing
negative. The positive eigenvector `p` is orthogonal to all 17 unstressed tight
gradients except exactly two, and those two restrict to `ker A_S` as **exact negatives
of each other**:

    M[W sq1 x>=0 v1] = -0.81649658 p^T ,     M[W sq1 y<=L v1] = +0.81649658 p^T .

Square 1 is the axis-parallel square at `(1/2, L-1/2)`: it is **wedged into the
container corner** `(0,L)`, and its vertex `v1` IS that corner, carrying simultaneously
the constraint `x >= 0` and the constraint `y <= L`. On `ker A_S` those two read
`- d t_1 >= 0` and `+ d t_1 >= 0`. Hence

> **d t_1 = 0 on the critical cone, and therefore `d^T H_lambda d ≡ 0` on the critical
> cone** (maximum over the cone computed as `1.3e-31`).

That is the `|psi|/2` cusp of §0 doing its work: the *only* second-order-free motion
available is a rotation of the corner square, and a square wedged in a right-angled
corner cannot rotate at *first* order (turning it one way enters the left wall, the
other way enters the top wall). **The correct local modulus at this candidate is not
quadratic**, and asking for a quadratic estimate — which is what a Hessian certificate
is — is asking for the one thing that provably cannot be supplied.

---

## 5. COMPUTED / REFUTED. Rotational freedom: exactly one square is free

**Statement N5.** On the correct first-order cone
`C_c = {d : grad g_k . d >= 0 for the genuine tight k of selection c, d_L <= 0,
|d|_inf <= 1}`, the quantity `max |d t_j|` is **0 for every square j except j = 9**,
where the LP saturates the normalisation (`max |d t_9| = 1`), i.e. rotation of square 9
is unobstructed to first order. This holds for the default selection, for the selection
using branch `(9,1,6)` for the corner contact 6-9, and (sweep in progress, script
`h2.py`) for roughly three quarters of all 8192 selections; the remaining selections are
being checked.

**Explicit witness** (this REFUTES the claim, in circulation at the time of writing,
that rotation is frozen on all 17 squares). Square 9 is the axis-parallel square at
`(3/2,1/2)`, occupying `[1,2]x[0,1]`, with its whole bottom edge on the floor, square 2
to its left and square 6 touching only at the corner `(1,1)`. The motion

    d t_9 = +0.64618,  d a_9 = (+0.68965, +0.32309),   d z = O(10^-2) on squares 2,4,13,
    d L = 0, everything else 0

lies in `C_c`. Check the floor: `grad g(W sq9 y>=0, v2) . d = d y_9 - (1/2) d t_9 = 0`
and `grad g(W sq9 y>=0, v3) . d = d y_9 + (1/2) d t_9 = +0.64618 > 0`. Square 9 pivots
on its bottom-LEFT vertex and lifts its bottom-right vertex off the floor while sliding
right into the `0.024`-wide gap towards square 13. Contact 2-9 in branch `(2,0,9)` gets
gradients `+0.326` and `+0.97`. Nothing is violated. **Square 9 is an orientational
rattler.**

The false claim arose exactly from counting the eight non-contact pairs of §2 as
contacts; those spurious constraints pin `d t_9`. The intuition "rotating square 9 about
its centre drives a vertex through the floor" is correct and irrelevant: the cone allows
simultaneous translation, and rotation about a bottom vertex with a lift is feasible.
**A one-sided contact contributes an inequality, so the first-order object is a cone and
not a subspace, and adding spurious rows to it silently changes the answer.**

For the other sixteen squares the freezing is real, and it is always the cusp: a square
with a full edge on a wall has two vertex constraints on that wall whose `t`-gradients
are `+1/2` and `-1/2`, so rotation is pinned by their conjunction unless a compensating
translation exists, and for those sixteen no compensating translation exists inside the
cone.

---

## 6. COMPUTED. The correct mechanism — a second-order LP — and what it says

§4 shows that the usual second-order machinery cannot work. Here is the replacement,
which handles the OR-structure (a) and the degenerate/indefinite Hessians (b) at once,
and which correctly accounts for the **zero-multiplier active contacts** that both
previous attempts ignored.

A feasible arc through `z*` has the form `z(s) = z* + s d + (s^2/2) w + o(s^2)`, and
`g_k(z(s)) = s (grad g_k . d) + (s^2/2)( grad g_k . w + d^T grad^2 g_k d ) + o(s^2)`.
Hence feasibility to second order is: `grad g_k . d >= 0` for every tight `k`, and
whenever `grad g_k . d = 0` also `grad g_k . w + d^T grad^2 g_k d >= 0`.
Since `L(z(s)) = U + s d_L + (s^2/2) w_L` and `d_L = 0` by N2, the whole second-order
question is the **LP in `w`**

    SO(c,d) := min { w_L : grad g_k . w >= - d^T grad^2 g_k d  for all tight k
                           of F_c with grad g_k . d = 0 }.

`SO(c,d) < 0` is the exact condition for a second-order-descending feasible arc in
direction `d`. By LP duality `SO(c,d) >= 0` iff there is `mu >= 0` supported on
`K_c(d) = {tight k : grad g_k . d = 0}` with `sum mu_k grad g_k = e_L` and
`d^T H_mu d <= 0`. **Note that `mu` may use the zero-multiplier active constraints,
which `lambda` may not — that is exactly the extra strength over N4.**

**Statement N6 (the strongest second-order escape candidate, and its death).**
Take the selection `c*` that uses branch `(9,1,6)` for the corner contact 6-9 (and
`(5,1,0)`, `(6,3,2)`, `(8,2,3)`, `(16,2,12)` for 0-5, 2-6, 3-8, 12-16). For it,
`dim ker A_S = 9` and `Q_{c*}` has spectrum
`(-0.0686, 0,0,0,0,0, +0.02257, +0.03851, +0.11216)`.
Maximising over the critical cone gives a direction `d` with
`d^T H_lambda d = +0.05985771 > 0`, namely (essentially) the square-9 rotation of N5.
Along the exact manifold `N = {g_k = 0, k in S}` the container side therefore
**decreases**: Newton continuation on `N` (residual `<= 7e-15`) gives

| s | L(s) - U | predicted `-Q s^2/2` |
|---|---|---|
| 0.003 | -2.697031e-07 | -2.693597e-07 |
| 0.010 | -3.005158e-06 | -2.992885e-06 |
| 0.030 | -2.723174e-05 | -2.693597e-05 |
| 0.100 | -3.052645e-04 | -2.992885e-04 |

**This is a real second-order decrease of L along a real constraint manifold.** It is
NOT an escape: the same continuation shows the unstressed tight constraints go negative
at the same order (min slack `-4.0e-06` at `s=0.003`, true pair margin `-4.0e-06`), so
the arc leaves the feasible set. The second-order LP sees this exactly:

    SO(c*, d) = +0.05985771 > 0 .

i.e. `w_L` is forced *up*, not down. **The escape is killed, and the object that kills
it is a multiplier `mu` that uses the zero-multiplier contacts of squares 9 and 2.**

**Statement N7 (second-order rigidity, sampled).** A sweep over all 8192 selections,
sampling 16 extreme directions of each critical cone (vertices of
`{grad g . d >= 0, d_L <= 0, |d|_inf <= 1}` under random objectives; script `so2.py`),
gives `min SO(c,d) = -7.8e-12` — numerically zero, attained on slider directions, with
**zero** strictly negative cases. Status: COMPUTED (sampling, NOT exhaustive over the
faces of the cones).

**Statement N8 (no nonlinear escape found).** Independent hunt: 4000 random
perturbations of `z*` at scales `10^{-3.2}..10^{-1}`, each followed by SLSQP
minimisation of `L` over the branch system chosen adaptively at the perturbed point, and
then an exact admissibility re-check over all 136 pairs and 68 wall conditions. No
admissible configuration with `L < U` was produced; every run that converged returned
`L = U` to `10^{-15}` or a strictly larger value. Status: COMPUTED_HEURISTIC. This is
evidence, not proof, and it is weaker evidence than [SEARCH] already provides.

---

## 7. The five required items

**(1) The exact statement I establish.**

> **Theorem N (local disjunctive structure + first-order rigidity + Hessian ceiling).**
> Let `z*` be the candidate configuration of `candidate_data.json` at `L = U`, and let
> `rho_0 = 1/250`.
> **(N1)** For every `z in R^52` with `|z-z*|_inf <= rho_0` that is an admissible packing
> (17 unit squares, arbitrary real angles, weak separation and boundary contact allowed,
> all 136 pairs interior-disjoint, all 68 wall conditions), there is one of exactly 8192
> explicitly listed separating-branch selections `c` such that `z in F_c`, where `F_c` is
> the smooth system listed in §2. The 114 non-contact pairs, and the non-tight branches
> of the 22 contact pairs, may be discarded, with explicit margins
> `delta_0 = 0.02316130313` and `m = 0.05579984658`.
> **(N2)** For each of those 8192 selections, `e_L` lies in the convex cone generated by
> the gradients at `z*` of the tight constraints of `F_c`; equivalently, every `d` with
> `grad g_k(z*).d >= 0` for all tight `k` of `F_c` has `d_L >= 0`. No infinitesimal
> motion, in any branch, decreases `L`.
> **(N3/N4)** For each of those 8192 selections, and for **every** multiplier
> `lambda >= 0` supported on the tight constraints of `F_c` with
> `sum lambda_k grad g_k = e_L`, the quadratic form `d -> d^T (sum lambda_k grad^2 g_k) d`
> restricted to `ker A_{S_c}` is independent of `lambda` and has a strictly positive
> eigenvalue, and its maximum over the critical cone `C_c` is `>= 0` (strictly `> 0` for
> 5120 of the 8192). Hence there is **no** second-order sufficient certificate at `z*`,
> in any branch, for any multiplier.
> **(N5)** On the correct first-order cone, `max |d theta_j| = 0` for all `j != 9`, and
> `> 0` for `j = 9` (explicit witness in §5).
> Boundary cases: angles are arbitrary reals (nothing is assumed mod `pi/2`); separation
> is weak throughout (`G_b >= 0`, contacts permitted); degenerate/touching configurations
> are exactly the ones the analysis is about; the corner contacts 6-9 and 12-16, where
> four branches are simultaneously tight, are enumerated, not assumed away.
> N0 (the invalidity of the handed-over stress) is PROVED. N1 is COMPUTED_RIGOROUS
> modulo an interval replay of three margins. N2, N3/N4, N5 are COMPUTED (floating point
> LP and eigenvalue computations at a 60-digit configuration) and need an exact replay
> over `K`; none of them is PROVED as it stands.

**(2) The proof obligation it supports.** Sub-obligation of **G**: item (ii) of the
local-plus-global assembly, "proved local exclusions on the explicit neighbourhoods
`U_j`". N1 is the part of (ii) that says *what the neighbourhood's feasible set is*;
N2 is the first-order input to any exclusion; N4 is a **negative** result that tells the
team which certificate shape (ii) can NOT have. N0 is a correction to E/G bookkeeping:
a certificate the team was treating as established is not.

**(3) The new mechanism.** Three things, none of which was in the handed-over material.
(i) **Branch filtering by branch value, not by incidence** — a vertex on an edge-line is
an active constraint only if that edge-line's branch value `G_b = min_k g` is `>= 0`;
this reduced 276 "active constraints" to 121, 44 stressed to 35 valid, and 30 alleged
contact pairs to 22 real ones. (ii) **The cusp as a first-order device**: `h(psi)` has
an upward kink at `psi ≡ 0 (mod pi/2)`, which appears in the smooth vertex formulation
as *two active vertex constraints with opposite `t`-gradients*; their conjunction pins
rotation at first order and is what kills the one second-order-free direction (§4).
This is the non-quadratic modulus the task asked for, identified rather than assumed.
(iii) **The second-order LP `SO(c,d)`** (§6), which is the correct second-order test in
the presence of zero multipliers and a disjunctive feasible set, and which succeeds
exactly where the Hessian test provably cannot.

**(4) The exact evidence.** §1 is a proof by exact evaluation with an explicit
counterexample configuration for the invalid constraint. §2 is 60-digit evaluation with
margins `>= 2.3e-2`. §3 is 8192 LPs with residual `3e-16`, plus a 5-part adversarial
test of the LP itself. §4 is an eigen-decomposition with six eigenvalues at the `1e-17`
level and one at `+2.2568e-2`, plus the exact rank-one identity
`M[W sq1 x>=0 v1] = -M[W sq1 y<=L v1]` on `ker A_S`. §5 is an explicit motion vector with
its constraint gradients written out. §6 is a Newton continuation matching the predicted
`-Q s^2/2` to three digits at four step sizes, and an LP giving `SO = +0.0599`.
**Precise falsification delivered:** the handed-over [STRESS] certificate (N0), and the
claim that rotation is frozen on all 17 squares (N5).

**(5) How a proved result would enter, and what is still missing.**
N1 + N2 would be the first two lemmas of a local exclusion on `U_1 = B_{rho_0}(z*)`:
they reduce "admissible near `z*`" to a finite disjunction of smooth systems, each with
a first-order rigidity certificate. N4 says the third lemma cannot be "the weighted
Hessian is negative definite on the critical cone", so it would have to be the
second-order LP of §6 plus a growth estimate. **What is missing is the neighbourhood
theorem itself.** Specifically:

* **(M1) Exhaustiveness.** N7 samples 16 directions per cone. A proof needs
  `SO(c,d) >= 0` for *every* `d` in *every* `C_c`. `SO(c,d)` depends on `d` only through
  the face `K_c(d)` and the quadratic vector `d^T grad^2 g_k d`, so the correct object is
  a copositivity test per face of each cone — an interval branch-and-bound in dimension
  7..11 per selection, 8192 selections. Not done.
* **(M2) Strictness.** `SO >= 0` is only compliance with a second-order *necessary*
  condition; it does not give `L >= U`. Because `SO = 0` on the slider directions, no
  uniform modulus is available at `z*` alone. The estimate the structure actually
  supports is a **linear** (sharp, non-quadratic) growth transverse to the slider family:
  with `lambda_min > 0` on the stressed set, `sigma` the least singular value of `A_S`
  on `ker(A_S)^perp`, and the cusp bound `|d t_1| <= C(|x| + |Delta|^2)`, one gets
  `L - U >= lambda_min sigma |x| - C|x|^2 > 0` for `0 < |x| <= rho_1`, where `x` is the
  component of `z - proj_M(z)` transverse to the family `M`. Writing that argument out
  requires M3.
* **(M3) The family M and uniformity along it (obstruction (c)).** I have *not*
  constructed `M`. The evidence that it exists and is at least 6-dimensional is the six
  exact zero eigenvalues of `Q_c` and the explicit slider directions (square 2 sliding
  along the floor, square 9 rattling with 3 dof including rotation, squares 4 and 13
  translating along the common tilt direction `u`). `M` is compact (the sliders close
  gaps of size `0.0232`, `0.0240`, `0.0241`). The branch structure changes at the
  boundary of `M`, where a new contact forms; those boundary strata are extra
  neighbourhoods `U_2,...,U_m` and none of them has been analysed. **This is the
  obstruction that defeated me**, together with M1.
* **(M4) Symmetry bookkeeping (obstruction (d)).** Not done. `U_1` as stated covers
  exactly the configurations within `rho_0` of the single labelled tuple `z*`. The
  `8 x 17!` images under the container's dihedral group and relabelling are covered by
  the corresponding transported neighbourhoods; since `L` and admissibility are
  invariant under that group action, a proof for `U_1` transports verbatim, but the
  *statement* must say so and the union of images is then `8 x 17!` sets, not one.
* **(M5) Exactness.** N2, N4, N5, N6, N7 are floating point. The gradients and Hessians
  lie in `K = Q[t]/(P_t)`, so an exact rational/number-field replay of the LPs and the
  eigen-structure is feasible and is owed before any of these is labelled PROVED. The
  margins in N1 need an interval (arb) replay. Note the trap the team already hit: a
  sign test must not be replaced by endpoint evaluation on an isolating interval
  (`N(t)=(t-2/5)(t-49/100)` is positive at `3/8` and at `1/2` and negative at the root).
  My §2 classification does not use any sign test of that shape — it compares 60-digit
  quantities to thresholds `>= 2.3e-2` — but the exact replay must still use a sound
  procedure.

**Be explicit, as instructed.** Everything above can be true while a packing with
`L < U` exists elsewhere. N1-N5 say nothing whatever about configurations outside
`B_{1/250}(z*)` and its symmetric images; that complement is the entire content of
obligation (iii) of the assembly, and it is untouched. Even a completed local exclusion
on `U_1,...,U_m` would leave G open. The additional theorem needed is a proved exclusion
of `L < U` on the complement of the union of the `U_j`, for all `L` in the strip
`(U - epsilon, U)` as well as below it — and [CEILING] has already removed the
weighted-point-set family as a way to get it.

---

## 8. Completed sweeps (added after §7 was drafted)

### 8.1 Rotational freedom: the exact count and its exact cause

**Statement N5' (COMPUTED, sweep complete, script `h2.py`).** Over **all 8192** branch
selections, and for each of the 17 squares and both signs, the LP

    max  +/- d theta_j   s.t.  grad g_k(z*).d >= 0 for all tight k of F_c,
                               d_L <= 0,  |d|_inf <= 1

returns 0 for every square `j != 9` in every one of the 8192 selections, and returns the
box bound 1 for `j = 9` in exactly **6144** of them. So sixteen of the seventeen squares
are rotationally frozen at first order in every branch, and square 9 is an orientational
rattler in three quarters of the branches.

**Statement N5'' (COMPUTED, script `h2b.py`) — the exact cause.** `max |d theta_9|`
depends on the branch selection ONLY through the branch chosen for the corner contact
6-9, and not at all on the branch of 2-9 or of any other pair:

| branch chosen for 6-9 | `max\|d theta_9\|` |
|---|---|
| `(6,0,9)`  (square 9 right of square 6's right edge-line `x=1`)  | 1 (free) |
| `(6,3,9)`  (square 9 below square 6's lower edge-line `y=1`)     | **0 (frozen)** |
| `(9,1,6)`  (square 6 above square 9's upper edge-line)           | 1 (free) |
| `(9,2,6)`  (square 6 left of square 9's left edge-line)          | 1 (free) |

`2048 = 8192/4` selections freeze it, `6144` do not, which is exactly the observed count.

*Geometric reading, and it is again the cusp.* Square 9 occupies `[1,2]x[0,1]` and has
its whole bottom edge on the floor, so its two bottom vertices carry `y>=0` with
`t`-gradients `+1/2` and `-1/2`. Under branch `(6,3,9)` its two TOP vertices carry
`y <= 1` with `t`-gradients `-1/2` and `+1/2`. The square exactly fills a slot of height
one, so the floor-and-ceiling conjunction pins `d theta_9 = 0` — the same
`h(psi) = 1/2 + |psi|/2 + ...` cusp as at square 1's container corner, now between a
wall constraint and a pair constraint. Under branch `(6,0,9)` the binding pair is the
two LEFT vertices with `x >= 1`, and a simultaneous translation `d x_9 > 0` relieves
them, so rotation survives. **This is precisely obstruction (a) having real content: the
infinitesimal rigidity of a square genuinely depends on which disjunct is chosen, and
averaging or intersecting the disjuncts gives the wrong answer in both directions.**

### 8.2 The second-order LP theorem, with full quantifiers

> **Theorem N6 (second-order exclusion test; COMPUTED, sampled — see the status note).**
> Let `z*` be the candidate, `c` one of the 8192 branch selections, `T_c` the set of
> constraints of `F_c` that are tight at `z*`, and
> `C_c = { d in R^52 : grad g_k(z*).d >= 0 for all k in T_c, d_L <= 0 }`
> (by N2, `d_L = 0` on `C_c`). For `d in C_c` put
> `K_c(d) = { k in T_c : grad g_k(z*).d = 0 }` and
>
>     SO(c,d) := min { w_L : w in R^52,  grad g_k(z*).w >= - d^T grad^2 g_k(z*) d
>                                         for every k in K_c(d) }.
>
> **(i) [unconditional, PROVED]** If there exists a twice-differentiable arc
> `s -> z(s)`, `s in [0,s_0)`, with `z(0)=z*`, `z(s) in F_c` for all `s`, and
> `L(z(s)) < U` for all `s in (0,s_0)`, then with `d = z'(0)` and `w = z''(0)` one has
> `d in C_c` and either `d = 0`, or `SO(c,d) <= w_L <= 0`. Contrapositive: if
> `SO(c,d) > 0` for every `d in C_c \ {0}` then no such arc exists in branch `c`.
> **(ii) [LP duality, PROVED]** `SO(c,d) >= 0` if and only if there is
> `mu >= 0` supported on `K_c(d)` with `sum_k mu_k grad g_k(z*) = e_L` and
> `d^T (sum_k mu_k grad^2 g_k(z*)) d <= 0`. The multiplier `mu` may use the
> **zero-multiplier** active contacts, which the equilibrium stress `lambda` may not;
> that is exactly the strength of this test over the Hessian test of N4.
> **(iii) [COMPUTED]** Sampling 16 extreme directions of each `C_c` (vertices of
> `{grad g.d >= 0, d_L <= 0, |d|_inf <= 1}` under random objectives), over all 8192
> selections — 131072 LP pairs — gives `min SO(c,d) = -7.8e-12`, i.e. numerically zero,
> attained only on slider directions, with **zero** strictly negative instances.
> **(iv) [COMPUTED, the sharp instance]** For the selection using branch `(9,1,6)` for
> 6-9, the direction `d` maximising `d^T H_lambda d` over `C_c` has
> `d^T H_lambda d = +0.05985771 > 0` and produces a genuine second-order DECREASE of `L`
> along the exact manifold `{g_k = 0 : k in S_c}` (Newton continuation, residual `7e-15`:
> `L - U = -2.697e-7, -3.005e-6, -2.723e-5, -3.053e-4` at `s = 0.003, 0.01, 0.03, 0.1`,
> matching `-d^T H_lambda d * s^2/2` to three digits). The arc is nevertheless infeasible:
> the unstressed tight constraints go negative at the same order. The second-order LP
> detects this exactly, returning `SO(c,d) = +0.05985771 > 0`.

**What N6 does NOT give.** (α) (iii) is a *sample*, not a proof: `SO(c,·)` is constant
on the relative interior of each face of `C_c`, so a proof requires a face-by-face
copositivity test (equivalently, an interval branch-and-bound in dimension 7..11 for
each of the 8192 cones). (β) Even `SO(c,d) >= 0` for all `d` is only compliance with a
second-order *necessary* condition and does not imply `L >= U`; the strict version
`SO(c,d) > 0` is what (i) needs, and `SO = 0` holds on the slider directions, so no
uniform strict bound exists at `z*` and the modulus must be measured transverse to the
family `M`. (γ) `C^2` arcs do not exhaust the feasible set: a complete argument must
either bound the feasible set by such arcs (it is semialgebraic, so curve selection
applies, but the degree/uniformity bookkeeping is not done) or replace the arc argument
by the quantitative estimate of §7 (M2). (δ) Everything is floating point.

### 8.3 Status of the background computations at the time of writing

* branch-and-stress sweep over all 8192 selections: **complete** (§3, §4).
* rotational-freedom sweep over all 8192 selections: **complete** (§8.1), 6144 free.
* second-order LP sweep: 7250 of 8192 selections at the time of writing, worst
  `SO = -7.8e-12`, zero negatives; no change in the verdict across the sweep.
* nonlinear escape hunt (4000 random starts, adaptive branch map, exact admissibility
  re-check): no admissible configuration with `L < U` beyond solver tolerance
  (`10^{-12}` with margins of the same size, i.e. noise).
* explicit extent of the family `M` at `L = U` exactly: **not finished**; this is
  obstruction (c) and it is the main thing I did not deliver.

---

## 9. Final status of the sweeps, and a handoff note

### 9.1 All sweeps complete

* **First-order (script `a3.py`).** 8192/8192 selections, `min d_L = 0` in every one.
* **Stress + Hessian (script `sweep.py`).** 8192/8192. Support size 41..45, all
  multipliers strictly positive, `min lambda >= 0.0051569571`, `sum lambda = 5.236366`
  (the dual LP value, constant across selections, matching the coordinator's independent
  exact-over-`K` computation), `dim ker A_S in {7,...,11}`, number of strictly positive
  eigenvalues of `Q_c` in `{1,...,5}`, largest positive eigenvalue in
  `[0.02256804, 0.31048235]`. **Never negative definite; never even negative
  semidefinite on the critical cone.**
* **Rotational freedom (script `h2.py`).** 8192/8192. Only square 9 is ever free, and in
  exactly **6144** selections (`= 3/4 * 8192`); frozen in exactly the **2048** selections
  that separate the corner contact 6-9 by branch `(6,3,9)`.
* **Second-order LP (script `so2.py`).** 8192/8192 selections x 16 extreme cone
  directions = 131072 LP pairs. `min SO(c,d) = -7.80456924e-12` (numerically zero),
  **0 strictly negative instances**. The minimiser is a pure slider direction (square 2
  sliding, squares 4 and 13 translating along the common tilt `u`, square 9 rattling),
  with `d_L = 0`, i.e. an `L`-preserving motion, exactly as expected.
* **Nonlinear escape hunt (script `hunt.py`).** 4000 random perturbations at scales
  `10^{-3.2}..10^{-1}` + SLSQP + exact admissibility recheck: best `L` below `U` is
  `3.0e-12`, with admissibility margins `-4.3e-12` of the same size, i.e. solver noise,
  not a packing. **No escape found.**
* **Explicit extent of the family `M` at `L=U` (script `fam.py`).** NOT FINISHED. This
  is obstruction (c) and is the main thing I did not deliver.

### 9.2 Things I am NOT claiming, stated plainly

* I did not prove a neighbourhood theorem. There is no `U_1,...,U_m` with a proof that
  every admissible configuration in them has `L >= U`. What exists is the correct local
  description (N1), first-order rigidity on every branch (N2), a proof that the standard
  second-order certificate cannot exist (N4), and a second-order test that is satisfied
  on every direction sampled (N6/N7) but has not been verified exhaustively and, even
  if it were, would not by itself give `L >= U`.
* I did not find a refutation. The one genuine second-order descent along an exact
  constraint manifold (§6, `L - U ~ -0.0299 s^2`) is infeasible at the same order and is
  correctly rejected by the second-order LP.
* **Which of (a)-(d) defeated me: (c), together with the exhaustiveness half of (b).**
  (a) is solved at the candidate point, with explicit margins and the exact count 8192.
  (b) is solved in the sense that the correct modulus is identified (cusp/linear, not
  quadratic) and the correct test is identified (the second-order LP), and the negative
  half of (b) is *proved*: the quadratic certificate provably does not exist here.
  What defeats me is (c): every statement above is anchored at the single point `z*`,
  and the family `M` of `L=U` configurations generated by the sliders — square 2 along
  the floor, square 9 with all three degrees of freedom, squares 4 and 13 along the
  common tilt direction — is at least 6-dimensional, compact, and has a boundary at
  which the contact set and hence the branch structure CHANGES. A neighbourhood theorem
  must be a theorem about a tube around all of `M`, with constants uniform along `M` and
  a separate analysis at each boundary stratum, and I have none of that. (d) is
  untouched beyond the observation that `L` and admissibility are invariant under the
  container's dihedral group and relabelling, so any statement about `U_1` transports to
  `8 x 17!` images and the union of those images is what a final statement must name.
* Everything numerical here is floating point at a 60-digit configuration and must be
  replayed exactly over `K = Q[t]/(P_t)` before being called PROVED, except N0 (§1),
  which is a proof.

### 9.3 Handoff: the certificate format for the fixed-angle / angle-box route

Since the coordinator asked for this and it is two lines of algebra, here it is, stated
correctly, as a contribution to someone else's line of work rather than a claim of mine.

Write every constraint in the closed form of §0. Then for a pair constraint

    g = n(phi).(a_q - a_o)  +  [ (1/sqrt2) cos(t_q + chi_k - phi) - 1/2 ],
        phi = t_o + m pi/2,

and for wall constraints `g = x_q + (1/sqrt2)cos(t_q+chi_k)` resp.
`g = L - x_q - (1/sqrt2)cos(t_q+chi_k)` (and the `y` analogues). In all cases

    g  =  (linear in the 34 centre coordinates and in L, with coefficients depending
           only on the angle vector t)  +  (a function of t alone).

So **at fixed angles the packing problem is a disjunctive LP** in `(a,L)`, and
`s_17 = inf over the 17-torus of the mixed-integer-LP value`. For an ANGLE BOX `B`, a
box-uniform dual certificate can be built as follows. Fix a reference angle `tbar in B`
and a branch assignment `sigma`; find `y >= 0` dual-feasible at `tbar`, i.e.

    sum_k y_k (d g_k / d a)|_{tbar} = 0 ,   sum_k y_k (d g_k / d L) = 1 .

For `t in B` the centre-gradient sum is no longer zero but equals some `r(t)` with
`|r(t)|_1 <= C_B` computable by interval arithmetic (`C_B = O(diam B)`, since the
coefficients are `cos`/`sin` of the angles). Then for every admissible `(a,L,t)` with
`t in B` obeying branch assignment `sigma`, using `0 <= sum_k y_k g_k` and
`a in [0,L]^{34}`:

    0 <= sum_k y_k g_k = L + r(t).a + B_y(t) ,   |r(t).a| <= |r(t)|_1 L <= C_B L ,

hence   **L >= -B_y(t) / (1 + C_B)   >=   ( min_{t in B} -B_y(t) ) / (1 + C_B) =: c(B)** ,

with `min_{t in B} (-B_y(t))` again an interval-arithmetic evaluation of an explicit
trigonometric polynomial. This is exactly certifiable: `y` rational, `C_B` and the
minimum by `arb`. The remaining work is (1) choosing `y` per branch assignment — the
number of assignments is the real cost, and the disjunctive step must cover them all,
e.g. by taking `y` supported on constraints that are valid in EVERY assignment (wall
constraints and the "max over the 8 branches" surrogate `sum_b` relaxations), and (2)
covering the torus. **Warning, from the two errors this round: the surrogate used to
cover all branch assignments must be an inequality VALID for every assignment, i.e. a
lower bound for the max over branches, not the min; getting that backwards is the same
OR-as-AND mistake in a third costume.** Note also that the reduction to 17 angle
variables is not itself new — "fix the orientations and the packing LP is linear" is the
standard reason square-packing is attacked by MILP — so it should be presented as the
setup for the box certificate, not as a theorem.
