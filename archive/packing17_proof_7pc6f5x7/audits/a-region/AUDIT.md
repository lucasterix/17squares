# AUDIT a-region — adversarial audit of `responses/region-exclusion`

Auditor: independent (audit agent `a-region`). Date 2026-09-20. STATUS: **COMPLETE**.

Target: `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/region-exclusion/REPORT.md`
and `.../region-exclusion/code/` (all 26 files read; every script that produces a reported number re-run).
Workdir: `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/audits/a-region`.

---

## 0. VERDICT TABLE

| # | claim | label claimed | verdict |
|---|---|---|---|
| 1 | L0 `|c-c'| >= 1` | PROVED | **SOUND** |
| 2 | L0' `|c-c'| >= (1+cos d+sin d)/2` | PROVED | **SOUND** |
| 3 | L0' Corollary: octagon disjointness oracle | PROVED | **SOUND** (independently cross-validated) |
| 4 | L1 `dist(0,Q) >= sin(2t)/2`, sharp at pi/4 | PROVED | **SOUND** |
| 5 | L2 five points in D(O,rho) | PROVED | **SOUND** |
| 6 | T1 corner exclusivity for r < 1/2 | PROVED | **SOUND** |
| 7 | T1 "**Radius 1/2 is optimal**" + its witness | (sharpness) | **WRONG** |
| 8 | T2 edge capacity 2 for r < 1-sqrt2/2 | PROVED | **SOUND as stated**, **GAP** as used |
| 9 | T3 interior capacity 4 for r < r_int | PROVED | **SOUND as stated**, **GAP** as used |
| 10 | **T1'' at r = 0.86** | COMPUTED_RIGOROUS | **SOUND** — independently re-proved |
| 11 | rho_2 = 0.87292460691286502425... | COMPUTED_HEURISTIC | **SOUND** (confirmed to all 38 printed digits) |
| 12 | **rho_2 PSLQ quartic** | COMPUTED_HEURISTIC | **WRONG / REFUTED** (degree is 12) |
| 13 | T4 capacity-LP validity | PROVED | **SOUND** |
| 14 | T4b escape from the CEILING | PROVED | **SOUND** |
| 15 | T5 witness `|S| = 33` | PROVED+COMP_RIG | **WRONG** number (`|S| = 43`); conclusion unaffected |
| 16 | T6 duality criterion | PROVED | **SOUND** |
| 17 | T6 collapse numbers / "NEGATIVE everywhere" | COMPUTED_HEURISTIC | **GAP** (and "negative everywhere" is false) |
| 18 | T7 headroom table | COMPUTED_HEURISTIC | **SOUND** (reproduces exactly) |
| 19 | §6 "~25% of X_L removed", COMPUTED_RIGOROUS | COMPUTED_RIGOROUS | **GAP** — label violation, not reproducible at r = 0.86 |
| 20 | headline "EXACTLY ZERO improvement at L in [4.40,4.60]" | (headline) | **GAP** — 4 samples, 1 grid, discs only |
| 21 | "no new lower bound; method fails beyond 0.8729" | self-reported | **SOUND** (and confirmed) |

---

## 1. T1'' — the headline PROVED claim: **SOUND**

### 1a. Replay of the target's prover
Rebuilt and re-ran `code/corner_bnb`. **Every reported box count reproduces exactly**, all with
`leaves=0` and `EXIT=0` (`replay_small_r.log`, `replay_086.log`):

| r | boxes (report) | boxes (replay) | leaves | exit |
|---|---|---|---|---|
| 0.45 / 0.50 / 0.60 / 0.70 | 8 513 / 47 629 / 194 331 / 493 729 | identical | 0 | 0 |
| 0.75 / 0.78 / 0.80 / 0.82 | 954 109 / 1 621 835 / 2 732 837 / 5 365 885 | identical | 0 | 0 |
| 0.86, tol 5e-4 and 2e-4 | 85 285 335 | 85 285 335 | 0 | 0 |
| 0.86, tol 1e-3 | (= `c086.log`) | 8 006 485, **UNRESOLVED** | >21 | 1 |

### 1b. Independent prover — `audit_bnb.c`, written from scratch
Deliberately different in **every** computational ingredient, so that a shared bug is impossible:

| | target `corner_bnb.c` | this audit `audit_bnb.c` |
|---|---|---|
| dist(0,Q) | max over 8 support directions | **min over the 4 EDGES of the exact squared segment distance** (edge length 1, so no division and no sqrt anywhere) |
| disjointness | Minkowski-octagon identity "all 8 facet offsets = (1+W(d))/2" | **support functions built from the actual normals** (that identity is *not* assumed) + a vertex-projection SAT |
| domain | box `a,b in [0,r]` | **disc `a^2+b^2 <= r^2`** (still complete: `a^2+b^2 <= dist^2`) |
| symmetry | none | WLOG `a1 <= a2` (relabelling) |
| unresolved leaves | up to 20 tolerated silently | **any leaf => FAIL, exit 1** |

```
PROVED r=0.860000000 boxes=147173829 leaves=0 (coverage 147173829/147173829 resolved, 0 unresolved)   exit 0
```

**T1'' at r = 0.86 is confirmed independently.** Since a square in `[0,L]^2` lies in the quadrant,
and the quadrant relaxation only enlarges the search space, the "every L >= 1, every corner" form
follows. The domain is complete (`Q ⊂ {x>=a} ∩ {y>=b}` gives `a,b <= dist <= r`; `Q(c,t)=Q(c,t+pi/2)`
makes `t in [0,pi/2]` exhaustive). The octagon identity is correct (checked by hand: `W=|cos|+|sin|`
has period `pi/2`, so all eight offsets equal `(1+W(d))/2`) **and** is cross-validated by my prover,
which does not use it and reaches the same verdict.

Negative controls on **my** prover (all must fail — all do, with non-zero exit codes):
`a1lo=-3` → `FAIL_BOXLIMIT` exit 2; `r=1.20` → `FAIL_BOXLIMIT leaves=4 081 861` exit 2;
`r=0.88` → `FAIL_BOXLIMIT leaves=1 998 946` exit 2; `r=0.87` → `FAIL_BOXLIMIT leaves=338 129` exit 2.

Their cross-checks replay: `xcheck.py` → 250 configs, 0 mismatches, max |dist diff| 5.009e-13 (report:
5.0e-13); `xcheck2.py` → 606 near-tangent evaluations, 0 false overlap claims (report: 606, 0).

One harmless observation: `distlow` omits the direction `n = -u`. That value is `<= 0` while `best`
starts at `max(a,b) >= 0`, and dropping a direction only weakens a **lower** bound. Conservative, sound.

### 1c. LATENT DEFECT in `corner_bnb.c` (not triggered by the reported runs)
```c
if(bw<tol){ nleaf++; ...; if(nleaf>20){ printf("UNRESOLVED ..."); return 1; } continue; }
...
printf("PROVED  no two interior-disjoint unit squares ...\n");
printf("boxes=%ld leaves=%ld\n",nbox,nleaf);
return 0;
```
With `1 <= nleaf <= 20` the program prints **`PROVED`** and exits 0 while holding up to twenty
**unresolved** boxes. This is exactly the acceptance rule "a timed-out or partial sweep must never
print success". It did not fire in any delivered or replayed run (all `leaves=0`), so no reported
result is tainted — but the guard is one changed tolerance away from a false PROVED.

### 1d. Write-up contradiction in §5
Line 126: *"The B&B does NOT close at r = 0.86, 0.87, 0.88, 0.90, 0.95 ... exactly as it must: these r
exceed rho_2 or are within reach of it."* Line 145: *"The B&B also closes at r = 0.86 ... so the PROVED
corner radius is r = 0.86."* Both cannot hold. The second is correct (0.86 < rho_2 = 0.8729); the first
is wrong reasoning left in place. Separately, the formal **statement** of THEOREM T1'' (lines 99–105)
is written with **0.85**, while §6, §7 and §8.1 all use 0.86.

---

## 2. rho_2: value CONFIRMED, minimal polynomial **REFUTED**

* Independent global search (`aud_rho2.py`; SLSQP run **once per separation branch** — 8 smooth NLPs
  instead of one nonsmooth max — accepting a solution only when an *independent* SAT test certifies
  disjoint interiors) → `0.872924606782571`, recovering the reported configuration as its `x<->y`
  mirror (17.0524 deg = 90 − 72.9479 deg).
* 120-digit solution of the criticality system →
  `rho_2 = 0.872924606912865024252727022259164674721724609920246790471805`.
  The report's 38 printed digits are **correct**.
* Exact elimination (sympy Gröbner, lex) of `(a, cos t, sin t)` from
  `c^2+s^2=1`, `r c = c^2+(1-a)s`, `r^2 = a^2+c^2`, `c s^2 + 2acs − a(1−a)c − a r s = 0`
  (the last is `dr/dt = 0` after implicit differentiation) gives the eliminant

  `(r-1)(r+1)(64 r^12 - 240 r^10 + 489 r^8 - 206 r^6 - 540 r^4 + 538 r^2 - 121)`

  The degree-12 factor is **irreducible over Q** (`sympy ... is_irreducible == True`) and has `rho_2`
  as a root (residual `1.0e-199` at 200 digits).

**Therefore `[Q(rho_2):Q] = 12` and `rho_2` satisfies no rational polynomial of degree 4.**

The report's quartic `154724420576 r^4 + 186818851683 r^3 + 26800729830 r^2 − 130050390498 r − 121002681550`
evaluated at the 200-digit `rho_2` gives **`-3.437274494e-46`**; with derivative scale `7.55e11` its
real root is a *different* algebraic number `4.6e-58` away. A genuine root would give `~1e-110` there.

**The report cites "residual 3.4e-46 at 80 digits" as evidence FOR the quartic. That number is the
refutation.** Their own `meas.py` and `meas2.py` print it (`P(rho_2)= 3.4372745e-46`) and it was read
as confirmation. This is error-catalogue pattern #2 in numerical dress: a failure signal read as success.

Cause, in `code/rho2.py`: `mp.dps=60`, `pslq(..., maxcoeff=10**12, tol=1e-45)`, and `break` at the
first degree that returns anything. A degree-4 relation with 12-digit coefficients consumes ~60 of the
~60 available digits — **zero confirmation margin** — so PSLQ returns a spurious relation and the loop
never reaches degree 12. My own PSLQ at **dps = 120, degree 4, maxcoeff 1e22 returns `None`**: no
quartic exists. (At dps=90 it returns a garbage relation with 19-digit coefficients — the same failure
mode, reproduced on demand.)

**VERDICT: REFUTED.** The `COMPUTED_HEURISTIC` / "NOT a proof" labelling is honest; the object is false
and the stated evidence is inverted.

---

## 3. T1 "Radius 1/2 is optimal" — **WRONG**, with a witness that overlaps

Report §2: *"SHARPNESS: `Q_1=[0,1]^2` and `Q_2=Q((1/2+sqrt2/2, 1/2+sqrt2/2), pi/4)` have disjoint
interiors, `|c_1-c_2|=1`, and `dist(0,Q_1)=0`, `dist(0,Q_2)=1/2`."*

Three independent failures (all verified numerically):

1. **`dist(0,Q_2) = 1.2071067811865475`, not 1/2.** `|c_2| = 1.70710678`, support of `Q(0,pi/4)`
   toward the origin `= 1/2`, so `dist = 1.20710678`. `Q_2` does not come near `D(0,1/2)` at all, so
   the pair does not witness anything about the closed disc of radius 1/2.
2. **The two squares OVERLAP.** No separating axis exists; `(0.95, 0.95)` is interior to both. Their
   **own Lemma L0'** kills it: for `d = pi/4`, `|c-c'| >= (1+cos d+sin d)/2 = 1.20710678 > 1`, while the
   witness has `|c_1-c_2| = 1`. The report's §2 sharpness example is refuted by the report's §4 lemma.
3. **The claim is refuted by the report's own T1''**: at most one square meets `D(v,0.86)`, and the
   exact threshold is `rho_2 = 0.8729`. `1/2` is the limit of *that proof*, not of the statement.

The theorem T1 itself (for `r < 1/2`) is **SOUND**; only the appended optimality claim and its witness
are wrong. Answering the task's question directly: **this "sharp" statement is not sharp in the stated
generality — it is not sharp at all.**

---

## 4. Capacity bounds used outside their stated qualifications

The task asked specifically whether any capacity bound is stated without its container/point
qualifications. Two real defects, both on the **strict** inequality in the hypothesis:

* **T2 is stated for `r < 1 - sqrt2/2` (strict).** `lp_exp.py` line 50 sets `redge = 1-np.sqrt(2)/2`
  and then builds edge groups with `<= redge` (a **closed** disc of exactly the excluded radius) and
  cost `kappa = 2`. At `r = r_edge` the proof gives `rho = 1` exactly and the contradiction
  `(2rho+1)(rho-1) >= 0` becomes an equality — the proof does **not** cover the endpoint.
* **T3 is stated for `r < r_int = 1/(2 sin(pi/5)) - sqrt2/2` (strict).** `lp_exp.py` builds interior
  groups with `<= rint` and cost `kappa = 4`. At `r = r_int` exactly, `rho = 1/(2 sin(pi/5))` and L2
  is satisfied with equality by the regular pentagon — again the endpoint is not covered.
  (The statement at the endpoint happens to be *true*: 5 centres would have to form a regular pentagon
  with adjacent distances exactly 1, forcing equal angles and unit axis-vector steps by L0', impossible
  around a 5-cycle. But that argument is nowhere in the report.)
* **"Two/Four is attained for all r >= 0"** is asserted right after "for any p in [0,L]^2". It is
  attained for *some* p, not for all: at a corner, T1'' gives capacity 1 for `r < 0.86`, and the
  four-square configuration needs `L >= 2` and `p` at distance `>= 1` from every wall. The container
  qualification is missing from the attainment half of both statements.

`diag.py`'s `kappa_disc` is otherwise **correct and correctly qualified**: the corner rule fires only
when `D(q,rho) ⊂ D(v, 0.85)` (so T1''(0.85) applies to the whole disc); the strip bound and the
`1/(2 sin(pi/m))` disc bound are each valid and combined with `min`, which is the right direction; and
`kappa = 10**6` is used honestly when nothing is known (rho = 1.25, 1.50), which makes those catalogue
entries vacuous rather than wrong.

`T4`'s `kappa` is defined via points in the **interior** of the squares, while `kappa_disc` bounds the
number of squares **meeting** the disc. That is the conservative direction (`interior point of S_k ⊂ D`
implies "meets D"), so it is sound.

---

## 5. Section 7 (T6/T7): the LP work

### 5a. What I verified that they did not report (acceptance items)
`aud_lp.py`, L = 4.6, four different grids. **`res.status` asserted `== 0` on every solve** (the
target's `diag.py` and `headroom.py` never look at it; only `lp_exp.py` prints it):

| grid (pts × placements) | LP value | sum(dual) | primal–dual gap | max(1−Ay)+ | min(lam) | max depth `A^T lam` | dual viol. |
|---|---|---|---|---|---|---|---|
| 30×30, 14 ang (900 × 7 512) | 17.571513 | 17.571513 | −7.1e−15 | 7.6e−15 | 0.0 | 1.000000000 | 8.4e−15 |
| 34×34, 14 ang (1 156 × 9 480) | 18.229236 | 18.229236 | 0.0 | 6.2e−15 | 0.0 | 1.000000000 | 1.2e−14 |
| 30×30, 24 ang (900 × 12 900) | 17.695780 | 17.695780 | 1.4e−14 | 1.9e−15 | −2.0e−14 | 1.000000000 | 3.8e−14 |
| 40×40, 18 ang (1 600 × 16 586) | 16.801587 | 16.801587 | −7.1e−15 | 1.2e−13 | −1.1e−14 | 1.000000000 | 7.9e−14 |

The dual **is** a genuine fractional packing to machine precision (non-negative, depth exactly 1). So
the input to the T6 duality criterion is numerically sound. Good — but it was never checked by the author.

The T6 **criterion itself is PROVED and correct**: adding a primal column adds one dual constraint, and
the dual optimum is unchanged iff some existing optimal dual satisfies it; exhibiting one dual that
satisfies *all* the new constraints simultaneously (which is what they do) is valid for adding many
columns at once. `headroom.py` and `lp_exp.py` replay **exactly** (`replay_headroom.log`, drops
0/0/0/+0.24777/+1.77168/+8.57151 and 0/0/+0.00492/+2.35448).

### 5b. Where it breaks — **GAP**
1. **"the measured slack `mu(hit R) − kappa(R)` is NEGATIVE everywhere" is false.** Their own table at
   L = 4.40 shows slack **0.0000**, and on the 34×34 and 40×40 grids I get `mu(hit D(v,0.85)) = 1.0`
   exactly at all four corners — slack **0**, i.e. the corner cut is **tight**, not slack. The
   conclusion ("no improvement") survives, because `<= kappa` is what the criterion needs; but the
   safety argument the report leans on — *"floating-point LP, tolerance ~1e-7, against slacks of
   0.06–0.08"* — is a property of one grid and evaporates on the next one.
2. **The grid LP value is not `nu*(L)` and swings with the grid**: 17.5715 / 18.2292 / 17.6958 /
   **16.8016**. §9 turns 17.5715 into a quantitative target — *"the odd-hole family must remove at
   least 3.3% of the fractional optimum at 4.6"*. On a 34×34 grid that figure is 6.7%; on a 40×40 grid
   the same quantity is **below 17** and the target is 0%. The "3.3%" is a grid artefact, not a
   mathematical target. (Refining the point set lowers the value — more `y` variables; refining the
   placement set raises it — more rows. Neither direction is controlled.)
3. **No coverage margin.** The covering constraint must hold for **every** placement in the continuum.
   Every delivered LP imposes it on a finite placement grid with no shrink margin. `gcap.py`'s
   docstring promises *"verifies coverage with a shrink margin so that a grid of placements certifies
   the whole continuum"* — **`gcap.py` is truncated at line 46**: the coverage verification does not
   exist, and the file is not even listed in §10.
4. **Over-generalisation in the headline.** Line 10–13 states *"fed with T1'' and with every other
   capacity theorem that is true, gives EXACTLY ZERO improvement over the point LP at L in
   [4.40,4.60]"*. What was computed: **4 sampled values of L**, **one** 30×30 point grid, **one**
   placement grid, and **disc** regions only, with a floating-point LP. §7 hedges once ("in its
   disc-region form"); the headline and the `***` display box do not. T4 admits arbitrary finite point
   sets — nothing here tests a non-disc region.
5. **`lp460.log` is not reproducible** from the delivered `lp_exp.py`: it records 10 938 placements and
   LP 18.53322 for `L=4.6 M=34 K=14`; the delivered code gives 9 480 placements and 18.22924. A
   different code version produced the logged number.

---

## 6. Section 6 (the "~25% of the domain removed") — **GAP**, and a label violation

* The stated closed formula `1 - sum_j C(4,j)·P(17,j)·p^j·(1-4p)^(17-j)` is **correct** (mutually
  exclusive corner events per square, valid since `L > 2r + sqrt2`).
* **The reported percentages do not come from it.** `meas2.py` reports `u4`, a **400 000-sample Monte
  Carlo** that draws 4 *independent* Bernoulli(p) per square — contradicting the mutual exclusivity the
  formula assumes. The two disagree by ~0.5 percentage points on every row (e.g. p = 0.02878: exact
  0.3044 vs reported 0.2980).
* The inner `p` is a **midpoint indicator Riemann sum** (600 angles × 500×500 cells) with no error bound.
* The whole block is labelled **`COMPUTED_RIGOROUS` up to quadrature error**. A Monte Carlo on top of an
  unbounded indicator quadrature is not rigorous, and no quadrature error is ever bounded. This is a
  direct violation of "never label sampling, finite grids or decimal arithmetic as rigorous".
* **The `r = 0.86` column is not reproducible from any delivered script.** `meas2.py` computes only
  `RC = 0.85` and `RC = 0.872924607`; `meas.py` computes only `RC = 0.85` at `L = 4.6755`. The `rho_2`
  column reproduces exactly (p = 0.02878/0.02814/0.02690, excl 0.2980/0.2881/0.2691); the "proved
  radius" column — the one the headline quotes — does not exist in the code.
* **The quantity itself is inert.** `E ∩ A_L = ∅` holds because **every** admissible packing already
  satisfies T1''. The 25% is a fraction of `X_L`, a product of legal *placements* dominated by wildly
  overlapping configurations. §8.5 says this bluntly and correctly; the HEADLINE (line 9) does not.

## 7. T5 — **WRONG number**

`|{(i/8, j/8) : i,j >= 0, (i/8)^2+(j/8)^2 <= 0.86^2}| = **43**`, not 33 (same count at 0.85). The
escape-factor conclusion (`kappa = 1 < |S|`, unbounded by refinement) is unaffected.

## 8. Sixth instance of the OR-as-AND error — **NONE FOUND**

I looked for it specifically and did not find one; I will not manufacture one.
Every disjunction in this target is handled correctly:
* the octagon oracle uses `max over the 4 axes >= (1+W(d))/2` — the OR, as a max;
* `always_overlap` proves overlap by requiring **all four** axes to fail to separate, comparing an
  **upper** bound on `max_k |<dc,n_k>|` with a **lower** bound on the offset — the correct negation;
* `corner2.py`'s SLSQP constraint is `max_k(...) >= 0`, and `adv2.py` makes the separating direction
  `phi` a free optimisation variable — both correct existential encodings;
* `T4b`'s `mu(int Q ∩ S_k != empty) <= sum_p mu(p in int Q)` is a union bound in the correct direction;
* the group column `(A[:,sel].sum(axis=1) > 0)` is an OR over the group's points, correctly.

Two structurally analogous inversions **are** present, and belong in the error catalogue:
* **the PSLQ residual read as confirmation instead of refutation** (§2 above) — catalogue #2;
* **`code/adv.log`**: `best r found = 1000000000.000000000 ... VIOLATION=no`. The sentinel `best=(1e9,None)`
  means the search found **nothing**; the harness printed it as a passing adversarial control.
  `adv2.py` keeps the same sentinel and the same print path, guarded only by `if z is not None`.
  (The `adv2.log` run did find real configurations, so that run is fine.)

## 9. Regression tests required by the acceptance rules

* **`d = 0` feasible in every tangent cone** — **N/A, stated with reason**: this target contains no
  tangent-cone model, no big-M disjunction and no equilibrium-stress LP. Nothing here can exhibit that
  failure. The nearest applicable substitute was run: the disjointness oracle was checked to *accept*
  genuinely separated configurations (250 random + 606 hostile near-tangent pairs, 0 false "overlap"
  verdicts), and my independent prover's four negative controls all correctly **fail** to prove.
* **Square 9 comes out ROTATING** — **N/A, stated with reason**: this target never models the 17-square
  contact graph, the 22 contact pairs, the 8192/1024 branch selections, or square 9. No model here can
  report square 9 frozen. (`square9_certificate.json` is untouched by this work.)

## 10. Coverage honesty (acceptance)

No delivered log prints success after a timeout or with `done < total`: all `PROVED` lines carry
`leaves=0`, the `UNRESOLVED` path returns 1, the box-limit path returns 2, and `c087b.log` honestly
records `ABORT box limit`. **But**: (i) `corner_bnb.c` *can* print `PROVED` with up to 20 unresolved
leaves (§1c); (ii) `diag.py` and `headroom.py` never assert `res.status`; (iii) §6 labels Monte Carlo
+ grid quadrature `COMPUTED_RIGOROUS`.

---

## 11. THE DECISIVE QUESTION

> **Can their result be true while an admissible packing with `L < U` exists elsewhere?**

**Yes — plainly, and for the strongest possible reason: T1'' excludes no packing whatsoever.**

T1'' is a *universal* constraint on pairs of interior-disjoint unit squares. **Every** admissible
packing, at every `L`, already satisfies it. `A_L ∩ E = ∅` is therefore true for the trivial reason
that `E` never contained an admissible packing in the first place. The excluded set is a region of
`X_L` (all 17-tuples of *legal placements*, overwhelmingly overlapping), not of `A_L`. Nothing in this
report reduces the set of candidate packings below `U` by one configuration, and the author says so.

**Additional theorem needed.** The report's own §8.5 proposes:
> *"every admissible 17-square packing in `[0,L]^2` with `L < U` has two squares within 0.86 of a common
> corner, or falls into one of finitely many explicitly excluded families"*

**That proposed bridge is vacuous in its first disjunct.** By T1'' itself, *no* admissible packing ever
has two squares within 0.86 of a common corner. So the disjunction collapses to its second half, and
the theorem reduces to "every admissible packing with `L < U` falls into one of finitely many
explicitly excluded families" — i.e. the entire obligation G, with T1'' contributing nothing to it.

What is actually needed is a **complete, certified case decomposition** of the 51-dimensional
configuration space at `L < U` in which T1'' appears as a *branch-pruning* rule inside an exhaustive
search (a normalisation that shrinks the enumeration, with a proof that the enumeration is exhaustive),
together with a certified *positive-width* exclusion for every branch. Region exclusion of a
measure-25% subset of `X_L` is not a step toward that unless the excluded set is shown to contain
admissible packings — and by construction it cannot.

The report's second claimed contribution, the **collapse of the capacity-cut family**, is a genuine and
useful negative result in direction, but as delivered it is a finite-grid, finite-sample,
floating-point observation at 4 values of `L` for disc regions only, stated in the headline as though it
covered a continuum of `L` and "every capacity theorem that is true". As a *proved* obstruction it does
not stand; as a *strong indication* that disc-shaped capacity cuts are worthless near `L = 4.6`, it does.

---

## 12. Files produced by this audit
```
AUDIT.md              this document
audit_bnb.c           independent rigorous interval B&B for T1''  (clang -O2 -o audit_bnb audit_bnb.c -lm)
audit_086.log         its r=0.86 run: PROVED, 147 173 829 boxes, 0 unresolved leaves, exit 0
aud_rho2.py/.log      independent per-branch global search for rho_2 (8 smooth NLPs, independent SAT filter)
aud_quartic.py/.log   120-digit rho_2, evaluation of the REPORT quartic, my own PSLQ at 90/120/160 dps
aud_minpoly.py/.log   exact Groebner elimination -> the true degree-12 irreducible minimal polynomial
aud_lp.py/.log        LP audit: solver status, primal/dual residuals, depth <= 1, cut slacks, 4 grids
replay_small_r.log    replay of the target's B&B at r = 0.45 ... 0.85
replay_086.log        replay at r = 0.86, tol 1e-3 / 5e-4 / 2e-4 / 1e-4
replay_meas2.log      replay of meas2.py
replay_xcheck.log     replay of xcheck.py       replay_xcheck2.log  replay of xcheck2.py
replay_headroom.log   replay of headroom.py     replay_lpexp.log    replay of lp_exp.py
```
