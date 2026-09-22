# AUDIT a-structural (adversarial, independent)

**STATUS: COMPLETE.** All 7 verification scripts finished; every sweep reports done/total and
exits non-zero on failure. Totals: t1 18/18, t2 17/17, t3 34/34, t4 4/4 (9/9 solves returned,
4 INCONCLUSIVE by time limit and counted as such), t5 7/7, t6 30/30, t8 ok, t9 ok.

**Target** `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/structural/REPORT.md`
**Auditor workdir** `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/audits/a-structural`
**Date** 2026-09-20. **Method** every step re-derived by hand; every number recomputed at 60 digits;
every geometric claim re-verified in exact `Q[sqrt2]` arithmetic; two independent computational
attacks on Theorem A (MILP, 35-variable global search).

---

## 0. HEADLINE VERDICT

| # | Claim | Verdict |
|---|-------|---------|
| 1 | Lemma 0 (vertical chord) | **GAP** — correct for `t>0`, ill-defined and self-contradictory at `t=0` |
| 2 | Lemma 1 (slice inequality) | **WRONG** — refuted inside the report's own S6 packing |
| 3 | Theorem W (wall contacts) | **SOUND** — Lemma 1 happens to be true at `y=1/2`; reason supplied |
| 4 | Theorem T1 (near-axis-parallel are few) | **SOUND**, two harmless overstatements |
| 5 | Lemma R15 | **SOUND** |
| 6 | **THEOREM A (headline)** | **SOUND** — statement and proof both survive every attack |
| 7 | Sharpness at `4+sqrt2/2` (S6) | **SOUND** — rebuilt exactly, independently |
| 8 | Theorem A_k (S6bis) | **SOUND**; its "optimality" REMARK is a **GAP** |
| 9 | Theorem A'' (S7) | **GAP** — Step 1'' is false as stated; conclusion survives, repair given |
| 10 | S11 proposed budget inequality | **WRONG** as stated (pointwise); fine a.e. |
| 11 | All computational claims (S6, S9, S10) | **UNVERIFIABLE as delivered** — no code shipped |

**The headline claim SURVIVES.** Theorem A is true, its proof is correct, the sharpness
constant `4+sqrt2/2` is right, and it is consistent with both the packing at `U` and the
proved tilt bound. I could not break it.

**But it does not move `G` at all.** See section 7.

---

## 1. DELIVERY: THERE IS NO CODE

`ls responses/structural/` returns `REPORT.md` and nothing else. The report asserts:

* S6: "verified by exact symbolic arithmetic (sympy, surds in sqrt2) ... 136 pairwise
  separating-axis tests ... routine subjected to adversarial tests";
* S9: transversal-line / lattice / ILP covering computations;
* S10(2): "brute force on 40000 multisets ... refining alpha to 60000 sample points";
* S10(3): a big-M MILP.

None of it exists. "Re-run their code" was impossible, so I **rebuilt every computation from
scratch**. Everything below is mine. Label for the report's own computational claims:
`UNVERIFIABLE`. (This is a process finding, not a mathematical one — my reconstructions
mostly *agree* with what they reported.)

My scripts, all with explicit PASS/FAIL, done/total coverage and non-zero exit on failure:

| file | what | exit |
|---|---|---|
| `exact_q2.py` | exact `Q[sqrt2]` arithmetic + exact separating-axis test + exact chords | lib |
| `t1_sat_and_sharpness.py` | adversarial SAT validation; exact rebuild of S6; Lemma 1 counterexample | 0, 18/18 |
| `t2_numerics.py` | every number in the report at 60 digits | 0, 17/17 |
| `t3_rigidity_and_step1pp.py` | exact Step-3 rigidity sweep; Step 1''/S11 counterexamples | 0, 34/34 |
| `t4_milp_rigidity.py` | MILP cross-check of Step 3 with mandated regressions | see S6 |
| `t5_search_thmA.py` | 35-variable global search for a counterexample to Theorem A | 0, 7/7 |
| `t6_Ak_construction.py` | exact verification of the A_k construction, k = 2..7 | 0, 30/30 |
| `t8` (inline, `t8_out.txt`) | Lemma 0 formula vs true chords; Theorem W chord identity | 0 |

Two of my own tests initially printed `NOT VERIFIED` because **my** expectations were wrong
(see S3.4 and S6). Both are recorded in place, not deleted.

---

## 2. THE SIXTH "OR-AS-AND" INSTANCE — FOUND

### 2.1 Lemma 1 is FALSE. Counterexample inside the report's own packing.

Lemma 1 (S2) states: *for every horizontal line `y=h`, `sum_i |Q_i cap {y=h}| <= L`.*

Take the report's **own** S6 sharpness packing at `L = 4+sqrt2/2` and the line
`h = 2 + sqrt2/2`. Four squares have that line as their **top** edge-line and four have it as
their **bottom** edge-line. Every one of the eight closed chords has length exactly 1:

```
h = 2.70710678   #squares with positive closed chord = 8
    sum of closed chords = 8   >   L = 4.70710678      VIOLATES Lemma 1
h = 3.70710678   sum = 8 > L                            VIOLATES Lemma 1
h = 1.70710678   sum = 4.70710678 = L                   (tight)
h = 1/2          sum = 4                                (ok)
```

(exact `Q[sqrt2]`, `t1_sat_and_sharpness.py` section C, 18/18 PASS, exit 0.)

The proof's failure point is explicit: *"both sides are continuous in h (Lemma 0)"*. For an
**axis-parallel** square `|Q_i cap {y=h}|` is `1` on `[y_0,y_0+1]` and `0` outside — **not
continuous**. So the "off a finite set + continuity" argument does not extend the inequality
to edge-lines, and at edge-lines it is simply false.

The REMARK in S2 is also false. It says: *"If two axis-parallel squares share a horizontal
edge line, their CLOSED chords on that line are non-degenerate and may be adjacent but never
overlapping; the statement is still true there."* They can and do **coincide** — the two
squares are separated in `y`, which puts no constraint at all on their `x`-chords.

**This is the sixth instance of the catalogued error.** The pair `(i,j)` is separated by the
`y`-branch (tight, gap 0 on that line); the argument nevertheless charges their `x`-extents to
a common budget on that line, i.e. it requires the `x`-branch to separate as well. The
separation **disjunction** is used as a **conjunction**.

### 2.2 The same error, again, in Theorem A'' Step 1''

Step 1'' (S7): *"If `x` lies in `C_i` for `k` indices `i`, then on the vertical line at
abscissa `x` there are `k` pairwise interior-disjoint chords of length `>= 1` inside a segment
of length `L`, so `k <= 4`."*

Exact counterexample (`t3`, section B): 16 axis-parallel unit squares in a 4x4 grid,
columns `[k,k+1]`, rows `[j,j+1]`, inside `[0,4.6]^2`. All 120 pairs verified
interior-disjoint by exact SAT. All tilts are 0, so all 16 belong to `A = {i : t_i <= delta}`
for any `delta >= 0`, and `C_i = [x_m, x_m+1]` because `ell(0)=1`. Then

```
#{ i : x = 1 lies in C_i } = 8        Step 1'' claims <= 4
```

and the eight chords are `{1}x[j,j+1]`, each occurring **twice** — column 0 contributes its
right edge, column 1 its left edge. `chord(col0row0) = chord(col1row0) = {1}x[0,1]` exactly.
The premise "`k` pairwise interior-disjoint chords" is false.

### 2.3 The same error a third time, in the S11 programme

S11 proposes, as the next step, *"Lemma 1 gives, for every `x`, `N(x) + c_1(x) + c_2(x) <= L`"*.
In the configuration above `N(1) = 8 > 4.6 = L`. The proposed inequality is **false
pointwise**. It is true for a.e. `x`, so the integrated version S11 actually uses survives —
but the report should not build the next theorem on a lemma it has already mis-stated twice.

### 2.4 Does the error propagate into the proved results? No — but only by luck.

I checked each use.

* **Theorem W** uses Lemma 1 on the line `y = 1/2`, and **Lemma 1 is actually true at that
  particular height**, for a reason the report does not give: the bad case needs two squares
  whose closed chords overlap, i.e. one entirely above and one entirely below the line, and
  nothing can lie below `y = 1/2` inside `[0,L]^2` (a unit square needs height `>= 1`). So no
  square has its **top** edge on `y = 1/2`, every chord there has its relative interior inside
  the square's interior, and `sum <= L` holds. Independently, every square meeting `y = 0` has
  `y`-projection `[0,w_i]` with `w_i >= 1`, so `1/2` is strictly interior to it. Verified
  numerically (`t8`): the chord at `y = 1/2` equals `sec t` for `2 sin t <= 1` and `1/sin 2t`
  otherwise, 0 mismatches in 20001 samples, minimum exactly `1`. **Theorem W is SOUND**; only
  its appeal to the over-general Lemma 1 is at fault.
* **Theorem A Step 4** is clean: it uses the **open** `x`-intervals `(x_m, x_m+1)`, so `x` is
  interior to each projection and the chord interiors lie inside the square interiors. No
  repair needed.
* **Theorem A'' Step 2''** is rescued by the report's own genericity. The only way to get
  `k >= 5` is `x` being simultaneously the left endpoint of one `C_i` and the right endpoint of
  another; the condition "no `p_i` lies in `a + s Z`" already forbids `a+ks = p_i`, and a
  right-endpoint-only coincidence is harmless (an edge of `Q_j` cannot meet `int Q_i`).
* **Theorem A'' Step 4''** is rescued by a fact the report does **not** state: within one
  cluster the bad coincidence is impossible, because `p_i = x` forces `x = min Core_k` while
  `p_j + ell_j = x` forces `x >= max Core_k`, and `min Core_k < max Core_k` since the core has
  positive length. Without this, Step 4'' does not follow from Step 1''.

**Verdict on A'': GAP.** The statement is (I believe) true and the numbers are right, but the
proof as written contains a false lemma and two unstated repairs.

---

## 3. THEOREM A — LINE BY LINE

Statement: for `4.5 <= L < 4 + sqrt2/2` no admissible packing of 17 unit squares in `[0,L]^2`
has 16 or more axis-parallel squares.

### 3.1 Step 1 — body SOUND, **heading FALSE**, and the heading is the origin of the S2 error
Body: `k` axis-parallel unit squares whose **open** `x`-intervals share a point pairwise
overlap in `x`-interior, hence pairwise have disjoint `y`-interiors (correct use of the
disjunction: the contrapositive, not the conjunction). `k` unit intervals with pairwise
disjoint interiors in `[0,L]` give `k <= L`, hence `k <= floor(L) = 4` for `4 <= L < 5`. No
genericity, no non-degeneracy. Correct.

Heading: *"STEP 1 (at most 4 axis-parallel squares **meet a vertical line**)"*. **That sentence
is false.** In the 4x4 grid of unit squares the vertical line `x = 1` is met by **8** of them
(four with `x`-interval `[0,1]`, four with `[1,2]`). Verified exactly in `t3` section B.
"Meet a vertical line" is the closed-interval statement; only the open-interval statement is
true.

This matters beyond pedantry: **the false heading is verbatim what Step 1'' of Theorem A''
asserts and uses** (S2.2). Theorem A survives because its Step 4 quotes the body (open
intervals); A'' does not, because its `C_i` are closed. The distinction between "shares an
interior point of the projection" and "meets the line" is exactly the disjunction/conjunction
distinction, and it is where this report's one real error lives.

### 3.2 Step 2 — SOUND
`alpha in (gamma,1)` is non-empty exactly because `gamma = L-4 < 1`, i.e. `L < 5`.
`alpha - 1 < 0` and `alpha + 4 > L` (from `alpha > gamma`) are both used and both hold; the
lattice points of `alpha + Z` inside `(0,L)` are exactly the four `alpha+i`. Every open
interval `(x_m, x_m+1)` has length exactly 1 with neither endpoint in `alpha+Z`, so it contains
exactly one lattice point, and that point lies in `(x_m,x_m+1) subset (0,L)`. At most 16.
The excluded `alpha` are at most 16 values — genuinely cofinite.

### 3.3 Step 3 — SOUND
`n_0(alpha) = #{x_m < alpha}` because `x_m >= 0 > alpha-1`. Monotone, integer-valued, equal to
4 off a finite set, hence constant on `(gamma,1)`; any `x_m` in that open window would force a
jump. Same for `alpha+1`, `alpha+2`. `[0,3+gamma]` minus the three open windows is exactly the
four clusters. **Boundary values `x_m = gamma` and `x_m = 1` are allowed and must be** — the
S6 sharpness packing has `x_m = 1+gamma, 2+gamma, 3+gamma`, all at cluster right endpoints.

I checked this **exactly** (not by sampling): `max_alpha n_i` is computed from breakpoints with
`Fraction` arithmetic, so each instance is decided exactly. `t3` section A, `L = 4.6755`:

```
perfect grid {0,1,2,3}x4                         in clusters, max n_i = 4
in-cluster spread incl. both endpoints           in clusters, max n_i = 4
one endpoint at 0.85  (window (gamma,1))         NOT in clusters, max n_i = 5   <- as predicted
one endpoint in (1+gamma,2)                      max n_i = 5
one endpoint in (2+gamma,3)                      max n_i = 5   <- the report only tested the first window
all 8 cluster endpoints, one at a time           in clusters, max n_i <= 4      (8 cases)
all 16 at cluster right edges                    in clusters, max n_i <= 4
randomized exact sweep, 4 adversarial families   40000/40000 decided, 0 counterexamples
```

Coverage 40000/40000, exit 0. Label: `COMPUTED_RIGOROUS` per instance, `COMPUTED_HEURISTIC`
as a universal claim. The hand proof is what carries it, and the hand proof is correct.

### 3.4 My own false alarm (recorded, not hidden)
My first version of the boundary test replaced a `0` by a `1`, producing cluster sizes
`3,5,4,4`, and got `max n_i = 5`; I had expected `<= 4`. **My expectation was wrong, the report
was right** — the multiset was no longer 4-per-cluster. The corrected test keeps the occupancy
and passes; the control case is retained in the script.

### 3.5 Steps 4 and 5 — SOUND
Step 4: for `x in (k+gamma, k+1)` all four cluster-`k` squares have `x` in their **open**
`x`-interval, so four unit `y`-intervals with disjoint interiors plus `Q*`'s chord fit in
`[0,L]`, giving `chord_{Q*}(x) <= gamma`. (If `x` is an endpoint of `Q*`'s projection the chord
is a single point, since `t* > 0`; either way `<= gamma`.)

Step 5: by (0b) with `g = gamma in [1/2,1)`, `I* = {chord_{Q*} > gamma}` is an open interval of
length `w(t*) - gamma sin 2t* >= sqrt2 - gamma` by (0c). I re-derived (0c):
`f'(t) = (cos t - sin t)(1 - 2 g w(t))`, first factor `>= 0`, second `<= 1-2g <= 0`. Confirmed
numerically to 1e-61 over `g in [0.5,0.99]`. `I*` is an open interval meeting none of the four
open cores, hence contained in one component of the complement, each of length exactly `gamma`.
Contradiction iff `sqrt2 - gamma > gamma`, i.e. `L < 4 + sqrt2/2`. Correct.

### 3.6 A free strengthening the report missed
The hypothesis `L >= 4.5` exists only so that `(0c)` applies with `g >= 1/2`. For
`0 <= g < 1/2` one has `min_t (w - g sin 2t) = min(1, sqrt2-g) > g` anyway (verified over
`g in (0,0.5)`, worst slack `0.4162`). So **Theorem A actually holds on the whole range
`4 <= L < 4 + sqrt2/2`**, and likewise `A_k` on `k <= L < k + sqrt2/2`. Harmless, but it
matters for the A_k REMARK (S5 below).

### 3.7 Two independent computational attacks — both failed to break it

**(a) 35-variable global search** (`t5`): maximise `min(all 136 pairwise separations, all wall
clearances)` over 16 free axis-parallel squares plus one free tilted square. A configuration is
an admissible packing iff that value is `>= 0` (contacts allowed).

```
sanity:   exact S6 sharp configuration scores exactly 0                         PASS
objective validated: hand-built packings with STRICT slack score +0.02, +0.01   PASS
positive control L = 4.90 : search finds margin >= 0 (packing exists)           PASS
positive control L = 5.00 : search finds margin >= 0 (packing exists)           PASS

L = 4.707106780187  best margin -0.000000001   (Thm A deficiency +0.000000002)
L = 4.707100000000  best margin -0.000002669   (deficiency +0.000013562)
L = 4.700000000000  best margin -0.002619785   (deficiency +0.014213562)
L = 4.675530093605  best margin -0.031576688   (deficiency +0.063153375)   <- L = U
L = 4.600000000000  best margin -0.036319515   (deficiency +0.214213562)
L = 4.500000000000  best margin -0.207106781   (deficiency +0.414213562)
```

Coverage 7/7, exit 0. **No packing with 16 axis-parallel squares found anywhere below
`4+sqrt2/2`**, and the best margin degrades continuously to `-1e-9` at `1e-9` below the sharp
value — exactly the behaviour a sharp theorem predicts. Label `COMPUTED_HEURISTIC`: failure to
find is evidence, not proof; the positive controls establish that the search does find packings
when they exist.

**(b) MILP** — section 6.

---

## 4. SHARPNESS — INDEPENDENTLY REBUILT, EXACT

I rebuilt S6 from scratch in exact `Q[sqrt2]` (no floating point anywhere: signs of
`a + b sqrt2` decided by comparing `a^2` with `2b^2`).

First I validated my separating-axis routine adversarially (11 hostile cases, all PASS):
identical squares; exact edge contact; exact vertex contact; overlap `1/1000`; gap `1/1000`;
two 45-degree squares in exact edge contact and in `1/1000` overlap; 45-degree vs axis vertex
touch; a one-separating-axis case; a nested pair. **I also reproduced the specific test whose
expectation the report says it got wrong**: a 45-degree unit square at the origin against
`[7/10,17/10]x[-1/2,1/2]` **does** overlap. The report's correction was right.

Then, at `L = 4 + sqrt2/2`:

```
17 squares, 16 axis-parallel + one at 45 degrees             PASS
all 68 edges have length exactly 1                           PASS
all 17 contained in [0,L]^2 exactly                          PASS
overlapping pairs among all 136 (exact)                      0      PASS
```

So `s_17 <= 4 + sqrt2/2` and a packing with 16 axis-parallel squares **does** exist at
`4+sqrt2/2`: **the sharpness claim is confirmed and the constant cannot be increased.**

A further consistency check that the sharpness is genuine rather than coincidental: on the
line `h = 1 + sqrt2/2` the exact chord sum is `4 + g = L` **exactly** — four axis squares
contribute `1` each and the 45-degree square contributes exactly `g = gamma`. That is Step 4 /
Step 5 holding with equality at the critical value, which is precisely what a sharp theorem
must look like. (`t1_sat_and_sharpness.py`, section C.)
The self-contained hand proof in S6 is also correct (an interior point of `Q*` has one of the
two `L1` terms `< g/2`, hence lies in the open cross, which no axis square meets).

`t6` extends the same exact verification to `A_k` for `k = 2..7` (30/30 PASS, exit 0), so
`s_{k^2+1} <= k + sqrt2/2` for those `k` as claimed.

---

## 5. THE REMAINING CLAIMS

### Lemma 0 — GAP
Formula verified against directly computed chords: max error `2.2e-13` over
`t in [1e-4, pi/4]`, `|s| <= 0.75`. Correct for `t > 0`. **At `t = 0` it is ill-posed**: the
ramp branch is `(w/2-|s|)/(S C)` with `S C = 0`, and at `|s| = w/2 = 1/2` case 1 gives
`sec t = 1` while case 3 gives `0`; the true closed chord is `1`. Consequence (0a) ("the
superlevel set is an OPEN interval") also fails at `t = 0`, where `{h > g}` is the **closed**
interval `[-1/2,1/2]` for `0 <= g < 1`. The report's standing hypothesis is `t in [0,pi/4]`, so
`t = 0` is admitted and must be excluded or treated. Nothing downstream is damaged (Step 5
applies (0a) only to `Q*`, which has `t* > 0`), and this same `t=0` degeneracy is the root of
the Lemma 1 failure in S2.1.

### Theorem T1 — SOUND, two overstatements
Steps (i)-(iii) are correct; the inscribed-square support-function argument, the
`floor(B+1)` per-point bound and the lattice-point minimisation all check out.
* The text says the minimum number of lattice points in an open interval of length
  `(L-1)+sigma` "equals `floor(B+1)` when `B+1` is not an integer and `B+1` when it is". When
  `B+1` **is** an integer the true minimum is `B`, i.e. `floor(B+1) - 1`. Since the quantity is
  used as an **upper** bound on the count, overstating it only weakens the result — the stated
  bound `floor(B+1)^2` remains valid. Harmless.
* The corollary is written `max_i t_i > delta_1(L)`. The argument (`floor(B+1)^2 >= 17`) gives
  only `>=`: at `B = 4` exactly, `floor(B+1)^2 = 25 >= 17` and there is no contradiction.
  Strictness does follow for `L < U` strictly, which is the case of interest; at `L = U` it
  should be `>=`.
* Validity range should read `1 + 2 sqrt2 <= L <= 5` (`4/(L-1) <= sqrt2`), written with a
  strict `<`.

Numbers reproduced at 60 digits: `4/(U-1) = 1.0882783974371558...`,
`delta_1 = 0.09270517724260166665...` rad `= 5.311615395013322...` degrees, sign change
bracketed in `[0.0927051772426016, 0.0927051772426017]`. **All agree with the report.**

### Lemma R15 — SOUND
`n_0 = #{x_m < alpha}` is right; `n_i <= 4` by Step 1; `n_i >= 3` from the sum; `F in {3,4}`
monotone therefore at most one jump, and a *double* `x_m` in the window would jump `F` by 2 and
break `n_0 <= 4`, so "at most one" holds **with multiplicity**. `F_1 = 15-(n_2+n_3) in [7,9]`
and `<= 8` gives `{7,8}`; `F_2 = 15-n_3 in {11,12}`. Part (c) is arithmetic. Correct.
Not used by any proved result; it is groundwork for S11.

### Theorem A'' — GAP (see S2.2, S2.4)
Everything except Step 1'' checks: `C_i` is the closed interval of length
`ell(t_i) = w - sin 2t`; `ell` is strictly decreasing (`ell' = (cos-sin)(1-2w) <= 0`, verified
on a 2e5 mesh); the choice of `s`, the assignment to the smallest lattice point in
`(p_i, p_i+ell_i)`, `k_i in {0,1,2,3}`, the cluster rigidity, the core lengths
`ell+4s-L > 0`, the component lengths `L-4s` and `L-3s-ell`, and the final condition
`4s > 2L-4-sqrt2` are all correct. The optimality of the level `c = 1` in the REMARK is also
correct: the general condition is `w(delta) + c(1 - sin 2delta) > (2L-sqrt2)/4`, increasing in
`c`. Every number reproduced:

```
crossing L = (20+5sqrt2)/6 = 4.511844635310912540668074
L = U       delta < 0.01567005976715439718976786 rad = 0.8978282893757004 deg   binding (2L-4-sqrt2)/4
L = 4.6     delta < 0.05235068868269695900894637 rad = 2.9994735161218189 deg
L = 4.5625  delta < 0.07024135920144652592603184 rad = 4.0245334295052962 deg
L = 4.5     delta < 0.09640010973030230110829352 rad = 5.5233194321443423 deg   binding L/5
```

17/17 checks, exit 0. Verdict **GAP** only because the written proof routes through a false
lemma; I give the two repairs in S2.4 and believe the statement.

### Theorem A_k — SOUND; its REMARK is a GAP
The exclusion argument transfers verbatim (`floor(L)=k`, `k` lattice points, `k` clusters,
`k+1` complement components each of length `gamma`, contradiction `sqrt2 - gamma > gamma`).
Constructions verified exactly for `k = 2..7`.

The REMARK claims A_k "says exactly: that cross packing is **OPTIMAL AMONG ALL PACKINGS** of
`k^2+1` unit squares having `k^2` axis-parallel squares". **It does not**, as stated: A_k is
only asserted for `L >= k + 1/2`, while area forces only `L >= sqrt(k^2+1)`. For `k = 4` the
band `L in [sqrt17, 4.5) = [4.1231, 4.5)` is **not covered** by the theorem as written. The gap
closes with the strengthening in S3.6 (the theorem is in fact valid for `L >= k`), which the
report does not claim. **GAP, repairable.**

---

## 6. MILP CROSS-CHECK AND THE MANDATED REGRESSIONS

`t4_milp_rigidity.py`: 16 axis-parallel unit squares in `[0,L]^2`, `L = 4.6755`, disjunctive
separation, 614 rows x 512 cols, 480 binaries, HiGHS, 300 s per solve.

**Regression R1 ("d = 0 is feasible", error-catalogue item 3).** The known 4x4 grid solution is
checked row by row against the assembled matrix **before** any solve: `0 of 614` rows violated,
`0` bound violations. The big-M sign (`a.d - M z >= -M` form, written here as
`x_i + 1 - x_j + M z <= M`) is therefore correct and a solver "infeasible" cannot be an
artefact of a flipped constraint.

**Regression R2 (error-catalogue item 2).** Every solve prints its HiGHS status code; status
`1` (time limit) is reported as **INCONCLUSIVE** and never counted as success. `"VERIFIED"` is
never matched as a substring; the script exits non-zero on any failure.

Results, transcribed from the completed run in `t4_out.txt` (process exited, exit code 0):

```
 1  unconstrained                     status 0  OPTIMAL/FEASIBLE   cluster occupancy [4,4,4,4]
 2  x_0 = 0            (allowed)      status 0  OPTIMAL/FEASIBLE   cluster occupancy [4,4,4,4]
 3  x_0 = gamma=0.6755 (allowed)      status 0  OPTIMAL/FEASIBLE   cluster occupancy [4,4,4,4]
 4  x_0 = 0.85         (FORBIDDEN)    status 1  TIME LIMIT         INCONCLUSIVE
 5  x_0 = 0.8378       (FORBIDDEN)    status 1  TIME LIMIT         INCONCLUSIVE
 6  x_0 = 1            (allowed)      status 0  OPTIMAL/FEASIBLE   cluster occupancy [4,4,4,4]
 7  x_0 = 1.6755       (allowed)      status 0  OPTIMAL/FEASIBLE   cluster occupancy [4,4,4,4]
 8  x_0 = 1.83775      (FORBIDDEN)    status 1  TIME LIMIT         INCONCLUSIVE
 9  x_0 = 2.83775      (FORBIDDEN)    status 1  TIME LIMIT         INCONCLUSIVE

coverage: 5/9 solves matched the prediction; 4 INCONCLUSIVE (time limit); 0 contradicting
PASS  solves that CONTRADICT Theorem A Step 3: 0
PASS  feasible solutions whose x endpoints violate the 4-clusters-of-4 structure
      (of 5 feasible solves): 0
COVERAGE: 4/4 assertions passed; failures: none        exit 0
```

**9 of 9 solves returned.** 5/5 allowed pins FEASIBLE **as predicted**; 4/4 forbidden pins
**INCONCLUSIVE (time limit)** — counted as neither success nor refutation;
**0 contradicted Theorem A Step 3.**

This reproduces exactly what the report itself found in S10(3) — a floating-point B&B cannot
certify the infeasibility in reasonable time — and the report was right to label its own MILP
INCONCLUSIVE and to refuse to use it. **I likewise claim nothing from the forbidden pins.**
The proof of Step 3 rests on the hand argument (S3.3), not on this.

**Positive content**: *every* feasible solution HiGHS returned has its 16 `x`-endpoints in the
four clusters `[k, k+gamma]` with exactly 4 in each — an independent confirmation of Step 3 on
the packing problem itself, not on the combinatorial abstraction.

**My own false alarm, recorded.** My first draft pinned `1.0 + (GAM+1)/2 - 0.5 = 1.33775` and
labelled it "1.8378". `1.33775` lies in cluster 1 = `[1, 1.6755]`, i.e. it is **allowed**, and
HiGHS correctly returned FEASIBLE; the script printed `*** CONTRADICTS Theorem A Step 3 ***`.
**My pin was wrong, Theorem A was not.** Corrected to the true window midpoints `1.83775` and
`2.83775`. The episode is exactly catalogue item 2/3 in miniature and is left in the script as
a comment.

**Other mandated regressions.**
* *`d = 0` feasible in every tangent cone* — **not applicable**: this report contains no
  tangent cone, no LP/SDP, no equilibrium stress and no linearisation. The nearest analogue,
  R1 above, passes.
* *Square 9 comes out ROTATING* — **not applicable**: the report contains no model of any
  specific candidate packing and makes no statement about square 9, so it cannot report square
  9 frozen. For completeness I read
  `reviews/master_live_audit_20260920/square9_certificate.json`: `derivative_at_zero` has
  `dtheta9 = 1`, i.e. **rotating**, `dL = 0`, strict pair margins `> 1/100`.

  Checked for conflict rather than asserted: A'' at `L = U` says at most **15** squares have
  tilt `<= 0.8978 deg`. The packing at `U` has 10 exactly axis-parallel squares, and square 9
  may sit anywhere in `[0, 1/1000] rad = [0, 0.0573 deg]`, i.e. it may also be a small-tilt
  square. That gives 11 small-tilt squares, so A'' forces **at most 4 of the remaining 6** to
  have tilt `<= 0.8978 deg`. No contradiction, and this is a genuine (if modest) consequence
  of A'' for the candidate packing — **not** something I verified against packing data, which
  I do not have.

---

## 7. THE DECISIVE QUESTION

> **Can their result be true while an admissible packing with `L < U` exists elsewhere?**

**Yes. Plainly, and by a wide margin.** Theorem A is true and excludes nothing that anyone
expects to contain a counterexample to `G`.

1. **The interesting configurations are not in `R_16`.** The known packing at `L = U` has
   **10** axis-parallel squares, hence 7 tilted. `10 <= 15`, so Theorem A does not even touch
   it — no contradiction, and no information. Any hypothetical packing below `U` would be at
   least as tilted.

2. **The excluded set is astronomically thin.** `R_16(delta)` = "at least 16 of the 17 tilts
   are `<= delta`". With angles uniform, `P(t_i <= delta) = 4 delta / pi`, so the relative
   measure of `R_16(delta)` in the angle torus is

   ```
   Theorem A  (delta = 0)      : 0            (measure zero: 16 exact angle equalities)
   A'' at L = U   (0.015670 rad): 1.05e-26
   A'' at L = 4.5625 (0.070241): 2.61e-16
   A'' at L = 4.5    (0.096400): 3.99e-14
   ```

   At `L = U` the theorem removes about one part in `10^26` of the angle space, and none of the
   position space. The report's own S8 says this honestly ("Theorem A is TRUE and a packing
   below U may still exist outside `R_16`"; "BEST RIGOROUS LOWER BOUND ON `s_17` OBTAINED HERE:
   none beyond the 4.5625 baseline"). I confirm both statements. **`G` is untouched.**

3. **Consistency with `[TILT]`.** No conflict, and the two are genuinely independent.
   `[TILT]`/T1 forces **one** square with tilt `> 5.3116 deg` at `L < U`; A'' forces **two**
   with tilt `> 0.8978 deg`. Crucially, **T1 can never force two** (`t9_out.txt`): that would
   need `floor((L-1)w(delta)+1)^2 <= 15`, i.e. `w(delta) < 3/(L-1)`, and

   ```
   L = 4.5      need w(delta) < 0.857142857143   but w >= w(0) = 1   impossible
   L = 4.5625   need w(delta) < 0.842105263158                        impossible
   L = U        need w(delta) < 0.816208798078                        impossible
   L = 4.70711  need w(delta) < 0.809256430169                        impossible
   ```

   (`3/(L-1) <= 1` for every `L >= 4`.) So Theorem A/A'' does add something the tilt bound
   cannot produce — the *count* 2 rather than 1. That is the real content of this work, and
   it is correct.

4. **Consistency with the packing at `U`.** Theorem A forces `<= 15` axis-parallel squares at
   `L = U`; the known packing has 10. Consistent, and no information extracted. A'' at `L = U`
   additionally forces at most 15 squares of tilt `<= 0.8978 deg`; with 10 exactly
   axis-parallel and square 9 free in `[0, 0.0573 deg]`, that leaves at most 4 of the other 6
   below `0.8978 deg`. That is a real but very weak constraint on the candidate, and it is the
   *only* thing any of these theorems says about it.

5. **What is still missing.** Exactly what the report says, and I could not improve on the
   statement: an exclusion valid on the **complement** of `R_16` for `L < U`, i.e. of the
   strata `R_15 \ R_16`, `R_14 \ R_15`, ..., `R_0 \ R_1`.

   **The additional theorem needed**, in increasing order of difficulty:

   * *immediate next milestone* — **"15 near-axis-parallel + 2 tilted is impossible for
     `L < U`"**: a version of the Step-3 column rigidity that survives two tilted squares.
     Lemma R15 is a correct fragment of this (it shows the rigidity degrades by exactly one
     endpoint per window), but the budget inequality S11 proposes to finish it with is **false
     as stated** (S2.3) and must be reformulated for a.e. `x` before it can be used.
   * *what `G` actually requires* — an exclusion covering the stratum with **7 or more** tilted
     squares, since that is where the packing at `U` itself lives. No argument in this report,
     and no obvious extension of it, reaches that stratum: Steps 2-3 need `16` (or `k^2`)
     squares to saturate `4` lattice points, and the whole mechanism collapses as soon as two
     or more squares fail to contribute a unit chord.

**Summary of the position after this audit.** Theorem A: correct, sharp, genuinely new,
independently reconfirmed exactly. Theorem A'': correct statement, proof needs two repairs.
Lemma 1 and the S11 budget inequality: false as stated. Contribution to `G`: **none**, and the
report says so itself. Nothing here lowers or raises any bound on `s_17`; the only
unconditional numerical fact added is the upper bound `s_17 <= 4 + sqrt2/2`, which I verified
exactly and which is anyway weaker than the known `s_17 <= U`.

---

## 7bis. WHAT I DID **NOT** CHECK

Stated so that nothing here is taken for more than it is.

* I did not verify the packing at `L = U` itself, nor its "10 axis-parallel squares" — that
  datum was given to me and I used it only for consistency, never as an input to a proof.
* I did not verify the degree-18 polynomial, its irreducibility, or the root isolation for `U`;
  I used the decimal value supplied. No sign of a polynomial at an algebraic number was needed
  anywhere in this audit, so `exactsign.py` was not exercised.
* The MILP infeasibility cross-check is floating-point branch and bound and, where it timed
  out, it is `INCONCLUSIVE` — I claim nothing from it. The proof of Step 3 is the hand proof.
* The global search (`t5`) is a heuristic lower bound on a maximum. Its failure to find a
  packing is evidence only; the positive controls bound how much weight that evidence carries.
* The 40000-instance rigidity sweep is exact **per instance** but finite: it is not a proof of
  the universal statement, only a failed attempt to falsify it.
* S9 (transversal/lattice/ILP bounds) I did not reproduce at all. It is labelled
  `COMPUTED_HEURISTIC` in the report, is not used in any proof, and I take no position on it.

---

## 8. RECOMMENDED CORRECTIONS TO THE REPORT

1. **Delete or restate Lemma 1.** Correct statement: *for every line, the closed chords of
   squares whose projection has that line strictly interior have pairwise disjoint interiors,
   so their lengths sum to `<= L`; consequently `sum_i |Q_i cap {y=h}| <= L` for all but at
   most `34` values of `h`.* Delete the REMARK, which is false.
2. **Fix the heading of Theorem A Step 1.** "At most 4 axis-parallel squares meet a vertical
   line" is false (8 do, at a shared edge-line); the true statement is "at most 4 have that
   abscissa in the **interior** of their `x`-projection". This one-word slip is the origin of
   the Lemma 1 error and of Step 1''.
3. **Restate Step 1''** with the genericity it needs, and add the intra-cluster argument that
   Step 4'' silently uses (S2.4).
4. **Exclude `t = 0` in Lemma 0**, or state the closed-chord convention there explicitly.
5. **Weaken T1's corollary** to `max_i t_i >= delta_1(L)` at `L = U` (it is `>` for `L < U`),
   and fix the `B+1`-integer sentence and the validity range.
6. **Fix the A_k REMARK**: either restrict the optimality claim to `L >= k+1/2`, or prove the
   `L in [k, k+1/2)` case (it is true — S3.6 — and cheap).
7. **Do not build S11 on Lemma 1.** State the budget inequality for a.e. `x`.
8. **Ship the code.** Nothing in S6, S9, S10 is reproducible as delivered.
9. Note in S5 that Theorem A holds for `L in [4, 4+sqrt2/2)`, not just `[4.5, ...)` — only the
   upper endpoint is sharp.
