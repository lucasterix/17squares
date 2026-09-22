# AUDIT — `responses/neighborhood` (T3a / N17, T1, C1.1, T2, and REPORT.md's N0–N8)

Independent adversarial audit, 2026-09-20. Auditor workdir: `audits/a-nbhd`.
Target: `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood`
— `REPORT.md`, `REPORT_ROTFREEZE.md`, `code/*.py`, top-level scripts.

Everything below was **recomputed from scratch** with my own atom/gradient/Hessian
implementation (`/private/tmp/.../scratchpad/aud_model.py`), finite-difference verified at
60 dps to `2.3e-41` (gradients) and `2.0e-41` (Hessians) at random arguments, before any of
their code was read for numbers. Their scripts were then re-run for comparison.

Labels: PROVED / COMPUTED_RIGOROUS / COMPUTED_HEURISTIC / CONJECTURED / REFUTED.
Verdicts: SOUND / GAP / WRONG / UNVERIFIABLE (default GAP when uncertain).

---

## 0. Headline

**The headline claim (Theorem N17, `eps = 3.5e-4`, square 9 left free) survives my attack,
as a conditional statement.** Its numbers replay exactly, its architecture is the correct
handling of the separation disjunction, and I could not falsify it. It is **not PROVED**:
it rests on 33 792 floating-point LPs, and its written proof still invokes a hypothesis
(H3) that is **false** at 11 of the 22 contact pairs. The master audit's four defects are
**two repaired, two not**.

The serious new finding is in the *other* file in the same directory: **REPORT.md's
Lemma N3 (multiplier independence) is WRONG**, with an explicit counterexample, and with it
the "for every multiplier" quantifier in its N4. The rotation-freezing file's Corollary
N17.2, which contradicts REPORT.md on exactly this point, is the one that is right.

---

## 1. What I verified independently (all reproduced)

| quantity | report | my recomputation | agree |
|---|---|---|---|
| tight wall atoms | 29 | 29 (squares 1,2,5,6,9,10,11,12,14,15,16) | yes |
| smallest positive wall margin | 0.5832845047 | 0.5832845047 (`sq0 x>=0 v3`) | yes |
| contact pairs | 22 | 22 | yes |
| tight-branch multiplicities | 11×1, 9×2, 2×4 → 8192 | identical | yes |
| square-9-free cells | 20 pairs, 27 walls → 1024 | identical | yes |
| `delta_0` (smallest positive pair gap) | 0.02316130313 (4-5) | 0.0231613031297 (4-5) | yes |
| `m'` (largest non-tight branch in a contact pair) | −0.05579984658 (3-6) | −0.0557998465752 (3-6) | yes |
| spurious "tight branch, big gap" pairs | 8, excluded | 8: (1,9),(2,16),(5,6),(6,11),(6,12),(9,15),(9,16),(12,14); gaps 1.11–2.68 | yes, **correctly excluded** |
| `Lip` | 9.440625 | valid on the eps-tube (true max `|grad|_1 = 8.1976` at `z*`, +2eps) | see §3 D4 |
| `m'/(2 Lip)` | 2.9553e-3 | 2.955305e-3 | yes |
| (H1)+(H2), all 1024 cells | hold, `M = 1023.116224` | hold, **1024/1024**, `M = 1023.116224` | yes |
| weighted mass `W` | ≤ 2792.0 (via 2232.106 × 1.2507) | **2756.955** computed directly with the correct weights | yes (theirs is a valid over-estimate) |
| `eps` | 3.5e-4 | `eps·W = 0.96493 < 1`; bound is `eps < 3.6272e-4` | yes |
| trace at the candidate | T2 formula | direct trace 1.439164586 = closed formula 1.439164586; L-row mass exactly 1 | yes, and matches [TRACE] |
| `eta_0` of C5.3 | 4.1284245890350207313 deg | 4.1284245890350207313 deg, `5/w(eta_0) = U` | yes |
| N0: stressed constraints on non-separating branches | 9 of 44 | **9 of 44**, same indices (56,162,164,176,223,225,238,259,272); 155 of the 276 active entries non-separating, 121 separating | yes |

**Acceptance data for my (H1)/(H2) sweep** (`aud_certs.py`, 40.1 s, single process):
coverage **1024 / 1024 cells, 33 792 LPs, zero solver failures**; worst
`|G^T lambda − e_L|_inf = 6.245e-16`; worst `|A x − b|_inf = 5.684e-14`; most negative
multiplier `0.0e+00`; smallest positive stress multiplier `4.984e-03`. Their own
`drop9.py` re-run: `1024/1024 in 38.9 s`, same `M`. Their `drop9w.py` re-run:
`W = 2232.106008`, as reported.

**Regression tests demanded by the task.**
* `d = 0` feasible in every tangent cone: yes — the cone LPs are homogeneous with
  box bounds `[-1,1]`, `d=0` is feasible by construction and the LP returns `success`
  in every call I made (no big-M, so the error-#3 failure mode cannot occur here).
* **Square 9 comes out ROTATING**: yes. On the critical cone of cell `c*` the only square
  with free rotation is 9 (`max d theta_9 = 1.0`, saturating the box; `max|d theta_j| = 0`
  for all `j != 9`). The exact [SQUARE 9 FREE] tangent `(dx,dy,dtheta) = (1/2,1/2,1)`
  satisfies every tight atom of `c*` to first order (`min grad·d = 0`, no violation).
  Sample of 120 of the 8192 full cells: 34 with no free rotation, 86 with only `theta_9`,
  0 with anything else — consistent with their 2048 / 6144 split.

---

## 2. Verdicts

| id | claim | verdict |
|---|---|---|
| L0 | separating-axis normal form (OR over 8 axes, AND over 4 vertices) | **SOUND** |
| T1 | translation-affinity; zero `(a,L)` Hessian block; LP at fixed angles | **SOUND** |
| C1.1 | `s_n = inf` over the angle torus of an LP value; 35-equation dual | **SOUND** (and correctly presented as a reduction, not progress) |
| T2 | `trace(sum lam_k D^2 g_k) >= 1/2` for every equilibrium stress | **SOUND** |
| C2.1 | "the classical SOSC is never available for square packing" | **GAP** — true only on the full tangent space; the prose around it commits the cone fallacy |
| T3a | rotation-freezing neighbourhood theorem | **GAP** — mechanism correct, (H3) false, `eps`-at-the-root defect unrepaired |
| T3b | transverse second-order variant under (H4) | **GAP** — Hoffman step asserted, not proved; unused |
| T5 | `L >= ceil(sqrt n)/max_i w(theta_i)` | **SOUND** but **dominated** by the established [TILT] bound |
| C5.3 | all tilts `<= 4.1284 deg` implies `L >= U` | **SOUND**, dominated (see §5) |
| N17 | the neighbourhood theorem at the candidate, `eps = 3.5e-4` | **GAP** — numbers replay, conclusion not falsifiable by me, but unproved and its proof text asserts a false hypothesis |
| N17.2 | the square-9 "second-order escape" is refuted | **SOUND** (float) — and it is the correct statement of the second-order necessary condition |
| 5.1 | contact structure, `m'`, `Lip` | **SOUND** at 60 dps (interval replay still owed, as they say) |
| 5.2 | only `theta_9` is ever first-order free | **GAP** — float LP; my 120-cell sample agrees, full sweep not replayed |
| 5.3 | (H1)+(H2) on all 1024 cells, `M = 1023.116224` | **SOUND** as COMPUTED_HEURISTIC; **not** exact (see §4) |
| **N0** (REPORT.md) | the handed-over [STRESS] certificate is invalid | **SOUND** — I reproduced 9/44 and 155/276 exactly |
| **N3** (REPORT.md) | `d^T H_lambda d` on `ker A_S` is multiplier-independent | **WRONG** — counterexample in §6 |
| **N4** (REPORT.md) | SOSC fails "for every multiplier", strictly `>0` on the cone in 5120 cells | **WRONG as stated** (conclusion survives by another route) |
| N2, N5 (REPORT.md) | first-order rigidity on all 8192; only square 9 rotates | **GAP** (float, consistent with my replay) |
| N6 (REPORT.md) | `d^T H d = +0.0599` is a geometric second-order decrease | **WRONG** — the number is multiplier-dependent (§6) |

---

## 3. The four master-audit defects: repaired or not

**(D1) (H3) demands every alternative branch be strictly unavailable — FALSE here.**
**NOT repaired in the statement; neutralised in the application.**
(H3) as written requires, for every pair in `A_1` and every branch other than the chosen
`B(i,j)`, a vertex atom `<= -m < 0` at `z*`. I recomputed every branch value: **11 of the
22 contact pairs have two or four simultaneously tight branches** (`G_b = 0` to `1e-60`),
i.e. 9 of the 20 square-9-free pairs. At each of them (H3) is false for *any* `m > 0`.
§5.4 of the report nevertheless asserts "**(H3) holds by (i)**" — that sentence is **false**.
What (i) actually gives is the weaker and sufficient statement "`z` lies in one of the 1024
cells", and because (H1)+(H2) are verified in **every** cell, step (0)'s *conclusion*
(`g_k(z,L) >= 0` for all `k in A_1(c)`) is available without (H3). So the architecture is
the right one — a case split over the disjunction, not a pretence that the disjunction is
trivial — but the theorem is applied outside its stated hypotheses and the report says the
hypothesis holds when it does not. Fix: delete (H3) from T3a and replace step (0) by
"assume `z in F_c`", then quantify over `c`.

**(D2) `eps` allowed to equal the root of `M c(eps) = 1`. NOT REPAIRED.**
T3a still reads `eps := min{ m/(2 Lip), the positive root of M(4.1392 + Lip e/2) e = 1, pi/8 }`
and step (2) then asserts "`M c(eps) < 1` by the choice of `eps`". At the root
`M c(eps) = 1` exactly, step (2) yields `r <= r`, and **the proof gives nothing**. T3a as
stated is therefore not proved. Harmless for N17, which uses a strictly smaller number
(`eps·W = 0.96493 < 1`, margin 3.5%), but the theorem statement is still wrong at its own
boundary case.

**(D3) mixed angular/translation remainder `2 r A` instead of `2 sqrt2 r A`. REPAIRED in the
text; the uncorrected constant SURVIVES IN THE CODE.**
I re-derived the remainder from my own Hessians:
`|Delta^T D^2 g Delta| <= (1/2 + Lip·eps + 3/sqrt2) r^2 + 2r·(2 sqrt2 A)`, hence
`|R_k| <= (1/4 + 3/(2 sqrt2) + Lip·eps/2) r^2 + 2 sqrt2 rA = (1.31066 + Lip·eps/2) r^2 + 2.82843 rA`,
and `c(eps) = (4.13909 + Lip·eps/2) eps`. The report's `1.3107`, `2.8285`, `4.1392` are
correct and rounded the safe way. **But** `code/drop9w.py` still weights pair atoms by
`3.311 = 1.3107 + 2` — precisely the pre-correction constant — and `code/consts.py` prints
`EPSILON = 2.950755e-04` computed from it. The report patches `drop9w` by a valid scaling
argument (`4.1409/3.311 = 1.2507`, `W <= 2792`), but `consts.py`'s printed `eps` is **not**
patched and is **not supported** by the report's own constants (the correct unweighted value
is 2.36e-4, which the report quotes). `drop9w.py`'s own last line prints
`sharpened eps = 4.4756e-04`, which is **larger than the true bound 3.63e-4** and would be
wrong if anyone used it. Stale-constant hazard, exactly the D3 defect, still shipped.

**(D4) a gradient bound at the base point is not a bound on the whole tube.
PARTIALLY repaired.** The remainder estimate is now genuinely a tube estimate: every
Hessian entry is bounded on the whole segment (`|(t_i,t_i)| <= 1/2 + Lip·eps` uses
`g_k(xi)`, not `g_k(z*)`), and the observation that pair atoms contain no `L` (so no bound
on `|Delta L|` is needed) is correct and load-bearing. **But** `Lip = 9.440625` is computed
from base-point data and declared to bound the atom gradients "on the unit ball round `z*`".
That is **false**: on the unit ball centres separate by up to 2 more, and the bound needed
is ≈ 10.198. On the actual `eps`-tube the true maximum is `8.197643 + 2eps = 8.19834`, so
`Lip` is valid **with margin 1.24** and every conclusion drawn from it survives. Defect is
real, quantitatively harmless, still needs the domain restated.

*(Minor, same family: T3a's hypothesis says `|a_i − a*_i| <= eps` "for all i" while its own
parenthetical says squares outside `Jhat` are "completely unrestricted in position and
angle". N17 uses the parenthetical reading — which is the one the proof supports — so the
statement is internally inconsistent but not wrongly applied.)*

---

## 4. The `eps = 3.5e-4` recomputation

Requirement (my derivation, matching theirs): `eps · max_{cell,j,sg} min_{mu} sum_k chat_k mu_k < 1`
with `chat_wall = 1/(2 sqrt2) = 0.35356` and `chat_pair = 4.1392 + Lip·eps/2 = 4.140852`
at `eps = 3.5e-4`.

* I minimised the **correctly weighted** mass (weights 0.3536 / 4.1409 ≥ the true ones) over
  all 1024 cells, all 16 squares, both signs: **`W = 2756.955071`** (worst case: cell 500,
  square 4, `sg = +1`). Coverage 1024/1024, zero failures, residual `<= 5.7e-14`,
  all multipliers `>= 0`.
* `eps·W = 3.5e-4 × 2756.955 = 0.96493 < 1` ✔. The admissible range is `eps < 3.6272e-4`.
* Their indirect route (minimise with the stale weight 3.311 → `W_old = 2232.106008`, then
  multiply by `4.1409/3.311 = 1.25065` → `<= 2792.0` → `eps < 3.5817e-4`) is a **valid**
  upper bound (the wall weight is unchanged and `1 < 1.25065`), and conservative relative to
  the direct value.
* The other two terms of the `min` are `m'/(2 Lip) = 2.955e-3` and `pi/8`; the multiplier
  mass binds, as claimed.

So **`eps = 3.5e-4` is correct**, conditional on the float LP certificates. Status:
COMPUTED_HEURISTIC upgraded to COMPUTED_RIGOROUS only when the 33 792 certificates are
replayed exactly over `K = Q[t]/(P_t)` with a **sound** sign test (their §6.4 says this, and
correctly repeats the `N(t)=(t-2/5)(t-49/100)` trap). Until then N17 is not PROVED, and the
inventory line "PROVED conditional on 5.1 + 5.3" should read **CONDITIONAL on two
floating-point computations**, since 5.3 is explicitly labelled COMPUTED_HEURISTIC in the
same table. That is a labelling inconsistency inside the report, not a mathematical error.

---

## 5. T5 / C5.3 are correct but dominated

`eta_0 = pi/4 − arccos(5/(U sqrt2)) = 4.12842458903502073 deg`, and `5/w(eta_0) = U` to 20
digits — reproduced exactly. Lemma 5.1, Lemma 5.2 and Theorem 5 are correct as written
(I checked the injection argument and the support-function containment).

But the established [TILT] result gives `L >= 1 + 4/w(delta)`, and
`1 + 4/w > 5/w` for every `w > 1`, so [TILT] is strictly stronger for every nonzero tilt: its
threshold is `5.31161539501 deg` versus C5.3's `4.1284 deg` (both agree at `delta = 0`,
where each gives `L >= 5`). C5.3 therefore **excludes a strictly smaller region** than a
result the team already had. The report presents it as new and does not compare. Not an
error; a duplication that should be recorded as superseded.

---

## 6. New finding: REPORT.md's Lemma N3 is WRONG, and with it N4/N6

REPORT.md N3 asserts that for `d in ker A_S`, `d^T H_lambda d` is the same for **every**
admissible multiplier, proving it by taking a `C^2` curve in `N = {g_k = 0, k in S}` —
which requires "`A_S` has full row rank".

1. **The hypothesis fails.** For cell `c*` (the one REPORT.md §6 uses): `|S| = 56`,
   `rank A_S = 47`, so the stress polytope has dimension **9**. For the default cell:
   `|S| = 54`, `rank = 46`, dimension 8. Worse, the hypothesis is *self-defeating*: if
   `A_S` had full row rank the multiplier supported in `S` would be **unique** and the lemma
   would be vacuous. It can never be both non-vacuous and proved this way.
2. **Explicit counterexample.** Take the exact [SQUARE 9 FREE] tangent
   `d = (dx_9, dy_9, dtheta_9) = (1/2, 1/2, 1)`, everything else 0, `d_L = 0`. Then
   `|A_S d|_inf = 0` (`d` lies in `ker A_S`, projection residual `1.5e-15`) and
   `min_k grad g_k · d = 0` over all 62 tight atoms, so `d` is in the critical cone. Yet

   | multiplier | residual | `d^T H_lambda d` |
   |---|---|---|
   | min-sum stress (`sum lam = 5.236366`) | 2.8e-16 | **+0.00000000** |
   | square-9-free stress (`sum lam = 5.236366`) | 3.1e-16 | **+0.00000000** |
   | relative-interior stress (support 56, `min_S lam = 7.148e-03`) | 4.0e-16 | **+0.00714816** |

   Same `d`, same cell, three admissible multipliers, two different values. N3 is false.
3. **Consequences.** N4's "for **every** admissible multiplier … has a strictly positive
   eigenvalue … strictly `>0` on the critical cone in 5120 of the 8192 selections" inherits
   the error: positivity is an artefact of *which* multiplier is used. For the square-9-free
   stress the form vanishes identically on the critical cone (all eigenvalues of `Z^T H Z`
   on `ker A_S` came out `<= 2.6e-16`). REPORT.md's §6 number `+0.05985771`, and its reading
   of it as the geometric quantity `−L''(0)`, are unsupported for the same reason.
   REPORT.md's own §4 (max over the cone `= 1.3e-31` for the default selection) already
   sits badly with the "strictly positive" framing.
4. **N4's conclusion nevertheless survives** by a cleaner argument the team already owns:
   the square-9 rattler is a *genuine finite motion* of the feasible set with `L` constant
   ([SQUARE 9 FREE]), so its tangent `d != 0` lies in every relevant critical cone with
   `d^T H_lambda d >= 0` for every multiplier — SOSC (which needs `< 0` on the cone) cannot
   hold at `z*`. That is a statement about *this* candidate's rattler, **not** a general cap
   on second-order certificates, and it must not be reported as one.
4b. **Where the positive number comes from.** `sweep.py`'s `maxsupp()` picks the multiplier
   by maximising `sum_k min(lambda_k, 1)`, which is *not* a relative-interior point: it
   returns supports of size 41–45 where the true union of supports is 54–56, and it happens
   to load the square-9 atoms. The cone it then uses is in fact the correct critical cone
   (the extra equalities are implied), so the `maxQ = 2.543e-01` in `sweep.log` is a correct
   value **for that one multiplier** — and 0 for the square-9-free one. The whole of N4's
   universality is carried by N3, and N3 is false.
5. **REPORT_ROTFREEZE 5.5 (N17.2) is the correct side of this disagreement**: the
   second-order *necessary* condition asks for `min` over the stress polytope, and that min
   is `<= 0` (indeed `= 0`, attained by the square-9-free stress). My replay confirms its
   argument: every `d` in the cone has `d theta_j = 0` for `j != 9`, every nonzero entry of
   `H_{lambda'}` carries an index `t_i` with `i != 9`, hence `d^T H_{lambda'} d = 0`.
   The two files in this directory contradict each other and only one of them is right; the
   directory ships both without flagging it.

---

## 7. Is the trace corollary overstated into "SOSC is never available"?  Partly — yes.

C2.1's formal sentence is guarded ("on the **full tangent space**"), and that much is a
correct corollary of T2 and matches [TRACE]. Three things around it are not:

* "The textbook second-order sufficient condition is therefore *never* available, for any
  `n`, any configuration, and any choice of multipliers" — the textbook SOSC is a condition
  on the **critical cone**, not on the full tangent space. As phrased, this reads as the
  false implication the task warns about.
* "**Do not spend further effort trying to make a weighted Hessian negative semidefinite; it
  is impossible.**" — false as guidance: negativity is only ever needed on a critical cone,
  and their own Theorem 3b is built on exactly that ((H4): `d^T H d <= −c|d|^2` on the cone
  `S`). The report notices the tension in §3b but leaves the blanket instruction standing.
* "The concurrent worker's finding that `H_lambda` restricted to `ker(A_S)` is positive
  semidefinite of rank one is not an accident …: Theorem 2 shows a positive direction must
  exist for every stress" — **non sequitur** (`diag(2,−1)` has positive trace and is negative
  definite on `d_1 = 0`), and **factually false here**: for the square-9-free stress in cell
  `c*`, `Z^T H Z` on `ker A_S` has all eigenvalues at the `1e-16` level, i.e. it is not
  rank-one positive at all.

Second-order routes **on cones** remain open; nothing in this directory closes them.

---

## 8. Sixth instance of the OR-as-AND error?

**I did not find one in the rotation-freezing line.** Positive evidence:

* the 22 contact pairs are detected by `h = max_b G_b == 0`, the right test; the **8**
  pairs that have a tight branch while being separated with slack (gaps 1.11–2.68) are
  **excluded**, so error #5 is not repeated;
* the atoms used are only the *vanishing* atoms of *tight* branches of *genuine* contact
  pairs — no analogue of error #4 (I checked: all 92 of them lie on branches with `G_b = 0`);
* the disjunction at multi-branch contacts is handled by a **case split over all 1024 cells**
  with (H1)+(H2) verified in each, which is the OR done correctly — not by intersecting
  branches (which would be the sixth instance);
* the LPs assert solver status, there is no big-M anywhere, and `d = 0` is feasible in every
  cone by construction (errors #2 and #3 not repeated).

The closest thing to a sixth instance is **(H3) itself**: it is a hypothesis that *demands*
the disjunction be trivial at every contact pair, and the report asserts it holds when it
provably does not. The consequence is contained only because the application silently uses
the case split instead. That is a latent trap: anyone who applies T3a as stated at a
multiple-contact configuration will produce a false theorem.

---

## 9. Adversarial falsification attempts on N17

**Test 1 — force one frozen angle off the candidate value.** For `delta in {±1e-4, ±3.4e-4}`
and each `j in {0,2,4,6,8,11,13,16}`, fix `theta_j = t*_j + delta` and minimise `L` by SLSQP
(analytic Jacobians, branch re-selected between rounds) over everything else inside the tube,
square 9 and `L` free. Best achievable `L` over all `j`:

| `delta` | best admissible `L` | `L − U` | at square | margin |
|---|---|---|---|---|
| +1.0e-4 | 4.675530604666513 | **+5.11e-07** | 4 | −1.2e-15 |
| −1.0e-4 | 4.675531916909965 | **+1.82e-06** | 4 | −8.9e-16 |
| +3.4e-4 | 4.675531833393467 | **+1.74e-06** | 4 | −8.3e-16 |
| −3.4e-4 | 4.675536519235513 | **+6.43e-06** | 4 | −3.6e-15 |

Every forced angle perturbation **costs** container side, and the cost is **linear in
`|delta|`** (slope ≈ 5.1e-3, the same at 1e-4 and 3.4e-4, and sign-dependent). This is a
direct, independent corroboration of the theorem's own claim that the modulus is not
quadratic but a one-sided cusp, and of the conclusion `Delta t_j = 0` exactly when `L <= U`.

**Test 2 — 1580 random restarts inside the tube with square 9 kicked by `0.02`.** Four runs
returned `L` below `U`, by `3.9e-13`, `5.6e-13`, `5.7e-12`, `3.4e-11` — but each has a
**negative** true separation margin (`−5.3e-13`, `−1.1e-12`, `−9.5e-12`, `−6.3e-11`). In
every case the gain is `≈ 0.53 × |margin|`, far inside the exact sensitivity bound
`sum lambda = 5.236` per unit of uniform constraint relaxation. These are infeasible points
at SLSQP tolerance, **not counterexamples**; no configuration with margin `>= 0` and `L < U`
was produced.

**Test 3 — frozen-angle LP** over translations (Theorem 1 route, 10× the tube, square 9
free): `min dL = 0`, i.e. `L >= U`, the primal side of (H1). Their own `escape2.py`
(restarts to 900× `eps`) also found nothing, reproducing §5.6.

No counterexample. Combined with the certificate replay, I regard N17's *statement* as very
likely true, and its *status* as conditional-on-floats.

---

## 10. Run log (all runs completed; no partial sweep is reported as a success)

```
aud_model.py    FD check: |grad err| 2.3e-41, |Hess err| 2.0e-41           (8 random args)
aud_struct.py   22 contacts, 8192/1024 cells, delta_0/m'/Lip as in §1
aud_certs.py    1024/1024 cells, 33792 LPs, 0 failures, 40.1 s
                res(H1) 6.245e-16, res(H2) 5.684e-14, min multiplier 0.0
                M = 1023.116224, W = 2756.955071, eps < 3.6272e-4
aud_n3.py       |S|=56 rank 47 (c*), |S|=54 rank 46 (default) -> N3 hypothesis FAILS
                5.2 sample 120/8192 cells: 34 frozen, 86 only theta_9, 0 other
aud_dbg.py      counterexample to N3 (table in §6)
aud_misc.py     T2 closed formula = direct trace = 1.439164586; L-row mass = 1
                eta_0 = 4.1284245890350207313 deg; [TILT] threshold 5.31161539501 deg
aud_n0.py       276 active = 29 wall + 247 pair; 155 non-separating; 121 separating;
                9 of the 44 stressed multipliers on non-separating branches
aud_attack2.py  TEST 1 (4 deltas x 8 squares): every forced angle offset RAISES L,
                linearly in |delta| (slope 5.1e-3)
                TEST 2 (1580 restarts): 4 sub-U points, all with negative margin,
                gain = 0.53 x |margin| << sum(lambda) x |margin| -> not counterexamples
                TEST 3 frozen-angle LP over translations: min dL = 0
their drop9.py  1024/1024 in 38.9 s, M = 1023.116224            (reproduces)
their drop9w.py W = 2232.106008                                  (reproduces)
their consts.py EPSILON = 2.950755e-04                           (stale constant, see D3)
their a3.log    8192/8192, min dL = 0, 0 negatives               (full coverage)
their h2.log    8192/8192, square 9 rotates in 6144 cells        (full coverage)
their so2.log   8192/8192 x 16 sampled directions, worst -7.8e-12 (sampling, labelled)
their sweep.log 8192 cells, maxQ over cone up to 2.543e-01       (one multiplier only, §6)
```

No run of mine printed a success line with `done < total`, and no sweep was cut off by a
timeout. Their `drop9.py` would print `ALL (H1)+(H2) HOLD : True` even after hitting its
720 s guard (the `nofail` flag is not cleared on timeout) — it did not trigger here
(1024/1024 in 38.9 s) but the script is one slow machine away from reporting a partial
sweep as a success. `drop9w.py` has the same shape (`partial after N combos`, then prints
`W` regardless).

---

## 11. The decisive question

**Can their result be true while an admissible packing with `L < U` exists elsewhere?
YES — plainly, and by a huge margin.**

N17 constrains 16 of the 17 squares to a box of side `2 eps = 7e-4` in 48 of the 51
configuration coordinates around **one** labelled configuration, then transports by
`8 · 17! · 4^17 ≈ 5e25` group images. It says nothing about: configurations where any one
of those 16 angles is off by more than `3.5e-4`; the boundary strata where a slider closes
one of the `0.0232 / 0.0240 / 0.0241` gaps and the contact graph changes (REPORT.md's
unbuilt family `M`, its M3); or any packing with `L < U` anywhere else in the domain. The
report says exactly this in its §6.3, which is to its credit.

**The additional theorem needed** (their (G-complement), which I endorse as the right
formulation): *for every `L < U`, every admissible 17-square packing in `[0,L]^2` whose
angle vector has at least one tilt `> eta_0` and which is not a `G`-image of an
`eps`-perturbation of `z*` off square 9 leads to a contradiction* — including the strip
`0 < U − L < delta` for every `delta > 0`. The only route in this directory that could
scale to it is **C1.1 + branch-independent dual multipliers** (a disjunctive-programming
relaxation over the 17-dimensional angle torus, with interval-certified 35-equation duals
per box). Nothing here bears on `G`, and the `eps`-tube result cannot be enlarged into it:
`eps` is capped by the certificate mass `W ≈ 2757`, and no choice of Farkas certificates
makes `1/W` large.
