# AUDIT — responses/bnb-scope (adversarial, independent)

Auditor workdir: `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/audits/a-bnb`
Target: `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/bnb-scope`
Labels used: PROVED / COMPUTED_RIGOROUS / COMPUTED_HEURISTIC / CONJECTURED / REFUTED.
Verdicts: SOUND / GAP / WRONG / UNVERIFIABLE.

**Headline verdict: the headline claim does NOT survive intact.**
The seven reduction lemmas are SOUND — I re-derived every one and stress-tested them
independently, and they are the most solid thing in the directory. The *engine's
soundness theorem is REFUTED as stated*: I exhibit an exactly-verified admissible
9-square packing for which the shipped final binary prints
`RESULT: INFEASIBLE`. Separately, the n = 17 headline measure is normalised to the
wrong reference box (off by 3762x), is not reproducible from the shipped final
binary at all, and the depth-probe underlying S3/S4 traces paths through boxes that
do not contain the sample points (0 of 460 checked).

---

## 0. Reproduction environment

- `rustc 1.98.1`; `DEVELOPER_DIR=/Library/Developer/CommandLineTools rustc -O -o bnb_rebuild src/bnb_orig.rs`
  (`src/bnb_orig.rs` is a byte copy of the target's `bnb.rs`).
- Rebuild is behaviourally identical to shipped `bnb5`: `5 1.99 prove` -> 86090 nodes,
  INFEASIBLE, both. All witness tests below were run against **both** binaries.
- `./bnb5 selftest` and `./bnb_rebuild selftest`: T1 = 0 enclosure violations,
  T2 = 0 bracket violations. **REPRODUCED.**
- Exit codes were checked on every invocation (error #2 of the catalogue). One of my
  own harness scripts silently produced 8 x `exit=101` with "0 INFEASIBLE"; caught by
  the exit-code check and rerun. No result below rests on a run that did not exit 0.

---

## 1. Verdicts on the reduction lemmas

### Lemma SEP — **SOUND**
Proof re-derived independently. `C := S_1 + (-S_2)` is a Minkowski sum of two unit
squares (using `Q = -Q`); `int S_1 - int S_2 = int C`; `0 notin int C` iff some unit `m`
has `h_C(m) <= 0`; the normal fan of a Minkowski sum is the common refinement, so the
supporting normal can be taken in `N = {+-u_1,+-v_1,+-u_2,+-v_2}`; the vertex case
`m = alpha n_1 + beta n_2`, `alpha,beta >= 0` forces `h_C(n_k) <= 0` for some `k`. All
steps check out, including the `0 in bdry C` case and the "exactly two edges at a
vertex" remark. Evaluation `h_C(m) = m.(a_1-a_2) + (1 + w(theta_1-theta_2))/2` verified.

*Cosmetic defect (not affecting the statement):* §3.1 Step 4 writes the conclusion as
`(-m).(a_2-a_1) >= (1+w)/2`; the correct rearrangement of `h_C(m) <= 0` is
`m.(a_2-a_1) >= (1+w)/2`. Because `{+-u,+-v}` is closed under negation the two are
equivalent as an existential statement, and the version in §1.1 — the one implemented —
is the correct one. Flagging it so it is not copied into a proof document verbatim.

*Independent cross-check (mine, stronger than theirs).* `indep_sep.py`: 52 392 exact
rational instances, `fractions.Fraction` only, criterion vs an exact
Sutherland-Hodgman polygon-intersection area oracle. Regimes: **392 exact-tangency
cases constructed along all 8 branches for 49 (t1,t2) pairs** including
`t in {0, 1, f64(sqrt2-1), 1/2, 3/7, 9/10, 1/100}` — i.e. both endpoints of the
t-range and the maximiser of `w` — each with an inward and an outward `10^-6` nudge
that must flip / must not flip the verdict; plus 40 000 random rationals over ten
denominators, plus identical / concentric / integer-lattice pairs.
**0 mismatches.** The weak (`>=`) inequality is handled correctly: every exact-tangency
case is classified *separated*.
Their own §5.2 test replayed: `exactcheck.py crit 30000` -> `mismatches: 0
(separated 14589, overlapping 15411)` — **exactly the reported numbers. REPRODUCED.**

### Lemma ALG — **SOUND**
I re-derived `D_1 D_2 (1 + w(Delta)) = 2 (1+t_1t_2)(1+t_1t_2+|t_1-t_2|)` from
`D_1D_2 + C_1C_2 + S_1S_2 = 2(1+t_1t_2)^2` and
`|S_1C_2 - C_1S_2| = 2|t_1-t_2|(1+t_1t_2)`. All four displayed forms are correct, and
both code sites (`pair_slack_max` lines 179-183 and `pair_prop` `forms[]` line 211)
implement exactly that set, with `eps = +-1` giving all 8. `1+t_1t_2 > 0` on `[0,1]^2`
so no sign case-split is hidden.
Validity requires `theta_k in [0,pi/2]` (so `cos Delta >= 0`); R3 supplies that and the
engine never lets a `t`-interval leave `[0,1]` (only bisection touches `t`, and
`mid in [lo,hi]`).

### Lemma CONT — **SOUND**
Support-function derivation correct. `w(t) = (1+2t-t^2)/(1+t^2)`,
`w' = (2-4t-2t^2)/(1+t^2)^2` vanishes only at `sqrt2-1` in `[0,1]`, `w(0)=w(1)=1`,
max `sqrt2`. The engine needs only a **lower** bound of `w` on a `t`-interval
(`w_min`), and for a unimodal increasing-then-decreasing function the minimum is at an
endpoint — so the two-endpoint rule is valid *in the direction used*. `w_max` (which
would be wrong at endpoints, and is guarded by the `TSTAR` test) is used only inside
`selftest`. No soundness exposure.

### Lemma DIST — **SOUND.** Each separating inequality has `|m| = 1` and rhs `>= 1`.

### Lemmas R1, R2, R3 — **SOUND** (the specific worry in my brief does not materialise)
- R1: permutation invariance; the sort-narrowing (bnb.rs:285-294) propagates
  `x_{i-1} <= x_i` forwards and backwards correctly.
- R2: `D_4` is the isometry group of `[0,L]^2`; the action on the centroid is the same
  affine action (centroid commutes with affine maps); `T = {0 <= Y <= X <= L/2}` has
  area `L^2/8` and meets every orbit (take `X' = min(X,L-X)`, `Y' = min(Y,L-Y)`, then
  swap). Relabelling fixes the centroid, so R1 and R2 compose.
  **Tested numerically** (`indep_sep.py`): 0 failures / 200 000 random centroids; and
  for the *joint* R1+R2 normalisation on whole configurations, 0 failures / 20 000
  random configurations of `n in [2,17]`, `L in [2,6]`. The engine's inequalities
  `sum y <= sum x <= nL/2` are exactly `n *` the claimed `T`.
- R3: `R_{pi/2} Q = Q`; `[0,pi/2]` is a closed *superset* of a fundamental domain, which
  is sound (not tight). Reflections send `theta -> -theta`, and `-theta mod pi/2` lands
  back in `[0,pi/2]`, so R2 and R3 compose.
- **Measure-preservation:** R2 is *not* measure-preserving — it is a reduction to a
  fundamental domain, so it shrinks the search space by ~8x and makes exclusions
  conditional on normalisation. The target handles this correctly by disabling
  `sym_relabel`/`sym_dihedral` in `scope` mode, which is the only mode in which measure
  statements are made (`bnb.rs:585-586`). No silent loss of configurations found.
- **General position:** none of R1-R3 assumes general position. Ties in `x` are allowed
  by the non-strict sort; the `D_4` domain is closed; contacts are never excluded.

### Lemma MONO — **SOUND**, and `let l = nx_up(l)` (bnb.rs:574) uses it in the correct
direction (prove for a container that is never smaller than the intended one).

### §6.1 elementary `s_2 >= 2` — **SOUND**
`|u.(c-a)| <= w(theta)(L-w)/2`, and `w(L-w)` is decreasing in `w` on `[1,sqrt2]` when
`L < 2` (its max is at `w = L/2 < 1`), so `<= (L-1)/2 < 1/2`; likewise for `v`; so the
container centre is interior to every unit square in the container. Correct.

---

## 2. The engine: what survives and what does not

### 2.1 Pruning and narrowing logic — **SOUND** (and no sixth or-as-and error)
I looked specifically for the catalogue's common thread. The separation **disjunction is
handled correctly in every place it appears**:
- `pair_slack_max` / `pair_prop` prune **only when all 8** rigorous upper bounds are
  `< 0` (`nalive == 0`), i.e. the negation of an OR. Correct.
- half-plane propagation fires **only when exactly one** disjunct is alive
  (`nalive == 1`), which genuinely implies that every admissible configuration in the
  box satisfies it. The interval division is in the right direction
  (`rhs >= 1 > 0`, `D >= 1`, so `r.lo` is a valid lower bound of `rhs/D`; `qq.lo` a valid
  lower bound of `(r - beta dy)/alpha` when `alpha.lo > 0`). Correct.
- `exactcheck.sep_criterion` and `samples.pair_slacks` both take the OR / the max over
  branches. Correct.
No instance of treating the disjunction as a conjunction was found anywhere in this
directory. **or_as_and: none found.**

Strict negativity means a contact (slack exactly 0) is never pruned — verified below.

### 2.2 Empirical soundness of pruning — **holds, on 136 engine runs**
I built 10 witnesses of my own, each verified **exactly** (Fraction arithmetic: exact
vertex containment + exact polygon-intersection area, and cross-checked against the
8-inequality criterion), deliberately sharper than the target's:
- `A6` — the **true `s_5` optimum** at `L =` the first f64 above the exact threshold
  `2 + 1/w(f64(sqrt2-1))`, i.e. `s_5 + ~4e-16`, with the centre square at
  `t = f64(sqrt2-1)` (the target backed off by `1e-9` on `L` **and** `1e-7` on the angle);
- `A7` — two squares both at `t = f64(sqrt2-1)` (`w = sqrt2`, the maximum, where the
  containment narrowing is tightest), tight `u`-axis contact, container tight in `y`;
- `A8` — `n = 9` at `L = 3`, all contacts and all walls tight (they never tested 9);
- `A10`/`A11` — mixed-angle pairs separated on **exactly one** of the 8 branches (the
  `nalive == 1` code path), with the tight branch owned by the axis square and by the
  tilted square respectively;
- `A1`,`A2`,`A3`,`A4`,`A12` — grid packings at `n = 2,4,16,17,16`.
Plus 40 random exactly-admissible configurations (`randfeas.py`, `n in {3,4,5,6,9}`,
random rational angles, container `L` taken as the *smallest* box that holds them).

Results:
- `wittrack` (descends only into the witness's child, to f64 resolution — depths reached
  319 / 636 / 784 / 1428 / 2520 / 2553 / 2702): **0 prunes, 0 narrowings that cut the
  witness away**, for `bnb5`, my rebuild, and also `bnb3` and `bnb4`.
- `prove` mode with witness attached, 45 s each, on 8 exactly-verified feasible
  instances (`n = 2,4,9,16,17,5,2,16`): **never `INFEASIBLE`**, 0 soundness failures.
  `A2n` (n=4, L=2) is the sharpest: the search **ran to completion**
  (`complete=true, killed=1.0, open=4.4266e-118`) and correctly printed
  `COMPLETE-BUT-NOT-ALL-KILLED`, not `INFEASIBLE`.
- `scope` mode with witness (full tree, `choose_var` branching), 40 random configs:
  0 soundness failures.
- **Rotation-freedom regression** (the available analogue of [SQUARE 9 FREE], see §5):
  square 0 of `R34` admits a genuine continuum of angles — 132 of 201 grid values of
  `t in [0,1]` keep the whole 9-square configuration exactly admissible — and 12 sampled
  members, each exactly verified, are never pruned or narrowed away. The engine does
  **not** freeze rotation.
- Their §5.3 replayed: `witness.py verifyprune` on `prune17.txt` (200 boxes x 30 exact
  sample points) and `prune5.txt` (300 x 60): **0 admissible configurations inside a
  pruned box. REPRODUCED.** I also dumped **600 fresh boxes from the shipped final
  binary `bnb5`** (`BNB_DUMP`, n=17 at 4.65 and n=5 at 2.5) and re-verified them exactly
  at 40 points each: **0 admissible configurations inside a pruned box.**

### 2.3 Theorem ENGINE, first half — **REFUTED AS STATED**

> "If the engine reports `INFEASIBLE` for `(n, L)` then there is **no** admissible
> packing of `n` unit squares in `[0,L]^2`."

**Counterexample.** `R34.wit` (in this workdir): 9 unit squares, angles
`t = (1/4, 1, 31/64, 3/4, 11/16, 3/4, 3/16, 0, 3/8)`, container
`L = 4.693283373623423`. Verified **exactly admissible** (Fraction arithmetic, exact
polygon areas, exact vertex containment) both at that `L` and at the engine's
`nx_up(L) = 4.6932833736234238`. Then:

```
$ ./bnb5 9 4.693283373623423 wittrack 100000000 4000 60 R34.wit
n=9 L=4.69328337362342385 mode=wittrack nodes=349066 pruned=0 killed=0.0 open=0.0
    complete=true maxdepth=1413 secs=1.14
RESULT: INFEASIBLE (no admissible packing of 9 unit squares in [0,4.693283373623424]^2)
```

Same output from my rebuild of the shipped `bnb.rs`. The defect is in the **success
predicate**, not in the pruning: `bnb.rs:620` declares `INFEASIBLE` iff
`st.complete && st.open == 0.0`, and `open` is accumulated as `open += 2f64.powf(logvol)`
with `logvol = -depth`. For a leaf at depth `>= 1075`, `2^-1075` **underflows to exactly
0.0** in f64, so an unresolved leaf contributes nothing and the partial search is
reported as a complete one. I confirmed the threshold precisely by sweeping `maxdepth`
on this instance:

| maxdepth | open | RESULT |
|---|---|---|
| 400 | 4.9569e-119 | COMPLETE-BUT-NOT-ALL-KILLED (correct) |
| 1000 | 1.1946e-299 | COMPLETE-BUT-NOT-ALL-KILLED (correct) |
| 1074 | 6.3240e-322 (subnormal) | COMPLETE-BUT-NOT-ALL-KILLED (correct) |
| 1200 | **0.0** | **INFEASIBLE (wrong)** |
| 1400 / 2000 / 4000 | **0.0** | **INFEASIBLE (wrong)** |

There is a **second, independent defect in the same predicate**: in `wittrack` mode the
non-witness child is `continue`d past (`bnb.rs:438-440`) without ever being added to
`open`, so `killed + open != 1` and the coverage accounting is structurally incomplete
in that mode. Either defect alone is enough to make the printed `INFEASIBLE` unreliable.

**Scope of the damage — stated fairly.**
- The *pruning* logic is sound; 136 engine runs on 50 exactly-verified feasible
  configurations produced 0 unsound prunes and 0 unsound narrowings.
- Every **published** `INFEASIBLE` in §6.1 was run with `maxdepth = 400` (`series.sh`,
  `n5_230.log`), where `2^-400 = 3.9e-121` cannot underflow. So the validation table is
  **not** invalidated by this. I replayed its hardest row: `./bnb5 5 2.3 prove ... 400`
  -> `nodes=37692173, complete=true, open=0, INFEASIBLE` — **exactly the reported node
  count. REPRODUCED.**
- But Theorem ENGINE is stated unconditionally and is the load-bearing claim for reusing
  this engine as a per-case decision procedure (§10). As stated it is **REFUTED**, and
  the fix is a one-line change (track `open` in log-space, or count unresolved leaves as
  an integer, and make `wittrack` mode refuse to print a verdict at all).

### 2.4 Theorem ENGINE, second half (`mu(X) >= kappa`) — **WRONG (normalisation)**
Root propagation narrows every centre coordinate from `[0,L]` to `[w_min/2, L-w_min/2]
= [0.5, L-0.5]`, so the tree partitions `([0.5,4.15]^2 x [0,1])^17`, **not** the
`D_n(L) = ([0,L]^2 x [0,1])^n` of §6.2. I instrumented the engine to print the root box
and its volume ratio:

```
$ ./bnb_audit rootbox 17 4.65 scope
  v[0] = [0.49999999999999956, 4.15000000000000213]   ... (all 34 centre coords)
ROOTVOL_RATIO = 2^-11.877365 = 2.658012e-4
```

`2.658012e-4` is bit-for-bit the `A` that `measure.py` computes for the containment
step. So `kappa` must be multiplied by `2.658012e-4` to become the `mu` of §6.2.
I also instrumented the accumulation of the *true* relative volume of every emitted box:

```
AUDIT: killed(engine, relative to POST-ROOT-PROPAGATION box) = 1.084204757831e-19
AUDIT: mu(union of emitted pruned boxes), relative to NOMINAL ([0,L]^2 x [0,1])^n
                                                             = 2.881829628525e-23
```

Consequences for §6.2's "Honest reading" paragraph, which is quantitatively wrong in
**both** directions it states:
- claimed `mu = 7.3855e-5` -> actual `mu = 1.9631e-8`;
- claimed "26 times *larger in measure* than the residual it would have to exhaust" ->
  actually **144 times smaller** than the residual `2.836972e-6`;
- claimed "the closed-form region excludes `1.3e4` times more" -> actually `5.1e7` times
  more.
- The branch-and-bound covers at most **0.69 %** of the residual set `R`.
The report's *conclusion* (measure is a near-worthless progress metric) is strengthened,
but three published COMPUTED_RIGOROUS numbers are wrong by 3762x.

### 2.5 S1 — **not reproducible from the shipped final artefact**
The report designates `bnb5` as final and `bnb.rs` as its source. Running all five
shipped binaries on the identical command line (`17 4.65 scope ... 60`):

| binary | killed | maxdepth reached |
|---|---|---|
| `bnb`, `bnb2` | 7.385701414138e-5 | 300 |
| `bnb3`, `bnb4` | **7.385512193044e-5** | 227 |
| `bnb5` (final, = `bnb.rs`) | **1.084204757806e-19** | 115 |
| `bnb5 scope-widest` | 4.995483649010e-36 | 140 |

`scope465_h1.log` (7.385512193044e-5) was produced by `bnb3`/`bnb4`, **for which no
source is shipped**. From the delivered source the best `kappa` at n = 17 is
`1.084e-19` (`mu = 2.88e-23`), not `7.3855e-5`. The report also mis-attributes the
branching rules: it credits `1.084e-19` to "uniform refinement" and `7.3855e-5` to
"most critical pair", whereas in `bnb5` the most-critical-pair rule (`scope`) gives
`1.084e-19` and uniform refinement (`scope-widest`) gives `4.995e-36`. Verdict on S1:
**WRONG** (normalisation) **+ UNVERIFIABLE** (no source for the binary that produced it).
`killed` is also saturated — identical to 13 significant digits at 60 s and at 240 s —
so the 608 840 boxes are dominated by a handful of shallow ones.

### 2.6 S2 — **SOUND, REPRODUCED**
I re-implemented the bound independently: `A = ((L-1)/L)^34 = 2.658012e-4`,
best cell count `m = 6` (m = 5 fails the `2*side^2 < 1` test),
`B = prod_{k<17}(1-k/36) = 1.067328e-02`, `rho <= 2.836972e-06`. Exact rationals,
matches `measure.log` digit for digit. The argument (CONT with `w >= 1`, then DIST on
cells of diameter `0.8603 < 1`) is correct.
*Caveat the report already concedes:* `E*` is `L`-independent in character — it is
equally true at `L > U`, so it contributes nothing toward `s_17`.

### 2.7 S3 — **WRONG as stated**
`probe()` (bnb.rs:545-563) selects the child by `pt[k] <= mid` where `mid` is the
midpoint of the **narrowed** box, and **never checks that `pt` is inside the box**. I
added `ptest2`, which tracks membership, and ran it on their own sample files:

| file | samples | in root box after root propagation | pruned **with the point still inside** | pruned on a **fictitious** path |
|---|---|---|---|---|
| `hardcore17_465.txt` (first 200) | 200 | 200 | **0** | **200** |
| `unif17_465.txt` (first 200) | 200 | **0** | **0** | **200** |
| `near17_465.txt` (all 60) | 60 | **0** | **0** | **60** |

In **0 of 460** cases does the box that gets pruned actually contain the sample point.
The hard-core samples do start inside the root box but are removed by a narrowing at a
median depth of order 15, while the recorded "exclusion depth" is 100-234. So
`X_D contains 100 % of R at D = 224` and `60/60 hard configurations excluded by
D <= 234` are **not** established; `p in X_D <=> D(p) <= D` (§6.3) is false as
implemented.

What *is* salvageable, and I state it because it is still worth something: in `scope`
mode a narrowing only removes configurations that violate CONT or a forced separation,
so every sample that leaves the box is **rigorously proved inadmissible** at that depth.
The honest statement is *"the propagator refutes every one of the 3000 hard-core samples
within a few dozen bisections"*, which says nothing about the measure of `X_D`.

Additional finding on the same data: **all 60 "locally overlap-minimal hard"
configurations violate Lemma CONT** (max containment violation 0.07 to 0.25; minimum
centre coordinate 0.1914 against the required 0.5). They are not near-packings; each is
refuted by an elementary two-line check. As evidence of difficulty they are worthless.
(`samples.py near` minimises a penalty that trades containment violation against overlap
and it landed on the containment side.)

### 2.8 S4 — **WRONG as stated**
Two independent failures.
(i) The identity `#leaves = E_{p~mu}[2^{D(p)}]` requires `P(p` falls in leaf `l) =
2^{-D_l}`. With narrowing active the two children partition the *narrowed* parent, not
the parent's nominal cell, so a `mu`-random point can belong to no leaf, and `D(p)` as
computed is not the depth of a leaf containing `p`.
(ii) The inputs are the fictitious depths of §2.7: **1 of 4000** samples in
`unif17_465.txt` and **0 of 4000** in `unif17_U.txt` lie in the root box at all.
I did reproduce their arithmetic from their own file (`median 102, max 163,
E[2^D] = 7.91e45` — matching the report), so the *computation* is faithful to the data;
the data is the problem.
The qualitative conclusion ("40 orders of magnitude out of reach") is very likely true
and the independent structural estimate `(0.1/10^-6)^8 = 10^40` is arithmetically right,
but it rests on the 8-dimensional [STRESS] claim, which is outside this audit's scope
and is itself an unaudited result. Label: CONJECTURED, not COMPUTED_HEURISTIC.

### 2.9 S5 — **SOUND**
An honest self-refutation and correctly labelled REFUTED-as-evidence: the same local
search fails at `L = 4.6756 > U` where a packing provably exists. I verified the two
penalty logs (`near.log` 2.221e-2 at 4.65, `nearU.log` 4.146e-2 at 4.6756). Good
practice; I have nothing to add except §2.7's finding that the configurations it
produced are not even contained in the container.

### 2.10 §8.3 angle-case-split instance — **SOUND but strictly weaker than [TILT]**
The mathematics is correct: a unit square at angle `theta` contains an axis-parallel
square of side `1/w(theta)`; if `1/w > L/5` that square's interior contains one of the
16 grid points `(kL/5, mL/5)`, `k,m in {1..4}` (an open interval of length `> g` inside
`(0,5g)` must contain an interior multiple of `g`); disjoint interiors + pigeonhole give
"at most 16 squares with `w(theta_i) < 5/L`". I verified the geometry and the numerics.

But the excluded region is a **strict subset** of what the proved [TILT] bound already
excludes:

| L | §8.3 excludes all `theta_i` below | [TILT] excludes all tilts up to |
|---|---|---|
| 4.65 | 4.4933 deg | **5.7970 deg** |
| U - 10^-6 | 4.1284 deg | **5.3116 deg** |

So §8.3 contributes **no new excluded region**. It is a legitimate illustration of the
case-split *mechanism*, and I agree with the report that [CEILING] does not forbid a
family of angle-indexed point sets — but the instance exhibited is subsumed.

### 2.11 §6.1 validation table — **partly UNVERIFIABLE as shipped**
Rows with logs reproduce exactly (`n=2,3,4` at 1.9/1.99/1.999 in `series.log`;
`n=5` at 1.9/1.95/1.99/2.3 in `n5_*.log`; my replay of `5 2.3` gives 37 692 173 nodes).
Rows `n=5` at `L = 1.9999, 2.02, 2.1, 2.2` — which are the **only** basis for the
"factor ~5.5 per 0.1 of L" growth rate, and hence for the `s_5` extrapolation — have
**no log file** and I did not replay them within budget. Note also that `series.log`
(produced by `bnb3`) shows `n=5` at `L = 2.0, 2.1, 2.2, 2.3` as BUDGET-EXHAUSTED, i.e.
the table mixes results from different binaries without saying so.

### 2.12 Minor: a presentation hazard
`n=1` at `L=1.0` (feasible) prints
`RESULT: BUDGET-EXHAUSTED excluded measure fraction >= 1.000000000000e0`
while `open = 1.83e-15`. The RESULT line is correct, but the displayed `killed` rounds
to a flat `1.0` for a *feasible* instance. Any downstream script that reads the number
rather than the verdict would conclude the domain was exhausted.

---

## 3. Acceptance-criteria checklist

- **Solver status / exit codes:** checked on every run. One harness bug of my own
  (8 x `exit=101` reported as "0 INFEASIBLE") caught and rerun.
- **Residuals / nonnegativity:** N/A (no LP or SDP in this artefact). The interval
  analogue — every prune requires a *strictly negative* rigorous upper bound on all 8
  slacks — was checked by reading and by exact re-verification of 1100 pruned boxes.
- **done/total coverage:** the engine reports it (`killed`, `open`, `complete`) and all
  timed-out runs in the target's logs print `BUDGET-EXHAUSTED`, not success. **One
  violation found:** the underflow of §2.3 lets a *partial* search print `INFEASIBLE`.
- **Regression — `d = 0` feasible in every tangent cone:** N/A, there is no LP/big-M
  model here. The faithful analogue — the unperturbed feasible configuration must never
  be excluded — was run on 50 exactly-verified configurations in 136 engine runs:
  **0 failures**.
- **Regression — square 9 ROTATING:** **not runnable** on this artefact. The engine has
  no rigidity model, and the candidate's other 16 squares' coordinates are not in
  `square9_certificate.json` or any file named in my brief, so I could not replay the
  `theta_9 = e, a_9 = (1+h(e), h(e)), 0 <= e <= 1/1000` family. I did **not** fabricate a
  pass. The available substitute (§2.2, rotation-freedom on `R34`) shows the engine does
  not freeze rotation: 132 of 201 grid angles for one square keep the 9-square
  configuration exactly admissible and none of the sampled ones is pruned.
- **Nothing labelled rigorous that is sampling / grid / decimal:** the target is mostly
  careful here; the exception is §6.3, where per-box rigour is correctly claimed but the
  *membership* of the samples in those boxes is asserted without basis (§2.7).

---

## 4. What continuous region is rigorously excluded for n = 17, and is it new?

1. `E*` (CONT + DIST), `mu >= 1 - 2.836972e-6`. **Correct, reproduced, elementary, and
   contributes nothing to `s_17`** — it holds verbatim at `L > U` where packings exist.
2. A union of at most ~6.1e5 axis-parallel boxes with `mu <= 1.9631e-8` (from `bnb3`/
   `bnb4`, no source shipped) or `mu = 2.8818e-23` (from the shipped `bnb5`). This is a
   genuine positive-measure continuous exclusion and the boxes are individually
   rigorous — but the union is **not recorded anywhere** (only 500 of them were ever
   dumped), so it exists only as "re-run the deterministic engine", and it covers at
   most **0.69 %** of the residual `R`.
3. The §8.3 angle region — **strictly inside the region the proved [TILT] bound already
   excludes**, at every `L` of interest.

So: **nothing here excludes any packing with `L < U` that [TILT] + [LB] did not already
exclude, and no new lower bound on `s_17` is produced.** The report says as much in §9
and I confirm it.

---

## 5. Decisive question

**Can their result be true while an admissible packing with `L < U` exists elsewhere?
Yes — plainly, and for every one of S1-S4.** Each is of the form "no admissible packing
lies in this explicit set", over sets of `mu`-measure `2.9e-23` to `2.0e-8` (S1),
a set whose complement still has measure `2.8e-6` and is exactly where the difficulty
sits (S2), or a set characterised only by 3060 sampled points whose membership is in any
case not established (S3). None of them touches the residual. `4.65` is not shown
infeasible, and the target says so.

**The additional theorem needed** is the one the report itself names in §8.1, and I
agree it is the right target: *a proved contact-combinatorics / active-set
classification* — a finite list of contact graphs (equivalently, of selections of tight
separating branches, one per contact pair, which is exactly the [CONTACTS] 8192 / 1024
branch-selection structure) together with a proof that every admissible configuration
with `L < U` can be continuously deformed within the admissible set into one of them.
That converts the 51-dimensional continuum into finitely many low-dimensional
semialgebraic feasibility problems. Two things must be proved, not assumed:
(i) the deformation retract exists and is onto the finite list — and it must respect the
**disjunction**: a pair with `h > 0` imposes nothing and must not be given a tight
branch (catalogue error #5);
(ii) the list is complete for *arbitrary real angles*, including tilts above the
5.3116 deg that [TILT] forces.
Only then is this engine reusable as the per-case decision procedure — and only after
the `open`-underflow defect of §2.3 is fixed, since that is precisely the regime
(deep, narrow, near-degenerate boxes) in which a per-case run would live.

---

## 6. Files produced by this audit

`src/bnb_audit.rs` (instrumented engine: `rootbox`, `ptest2`, true-volume accounting),
`bnb_rebuild`, `bnb_audit`, `mkwit.py` + `A*.wit`/`A*.L` (10 exactly-verified
witnesses), `randfeas.py` + `R??.wit`/`R??.L` + `randfeas.manifest` (40 random
exactly-verified configurations; **`R34` is the counterexample of §2.3**),
`indep_sep.py` (independent SEP/ALG and R1-R3 stress), `wittrack.log`, `wittrack34.log`,
`provefeas.log`, `randsweep.log`, `replay_n5_230.log`, `replay_scope465.log`,
`my_prune17.txt`, `my_prune5.txt`.
