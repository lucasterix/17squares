# REPORT — the monotone missing-cell relaxation is FEASIBLE, and so is its
# natural chord-budget strengthening

master22-missing-cell, 2026-09-22.
Certificates: `cert/` (run `cert/REPLAY.sh`; log in `cert/replay.log`, 117 lines,
exit 0). Two independent verifiers (separating axes; polygon clipping) agree.
All decisions use exact rational / algebraic arithmetic. No float, no sampling,
no solver status, no optimiser is load-bearing anywhere in this report.

---------------------------------------------------------------------------
## 0. VERDICT

**OUTCOME (ii). The twelve-parameter relaxation HAS an exact rational
feasible witness. It is therefore INCAPABLE of excluding the fifteen-near-axis
class, and it does NOT force a third tilt > 1/64 for L <= V.**

Worse for the programme: I then built the strongest chord invariant that the
same theorem supports (**M+**, section 6, PROVED), showed it refutes the first
witness, and then produced a **second exact witness satisfying the relaxation
AND M+ simultaneously**. So the obvious repair also fails.

Coverage is total, not sampled: both witnesses have
`int(Q_j) cap (J x J) = empty`, so the relaxation's implication is vacuously
true for **every** (a,b) in I^2 — generic or not — and for **every** admissible
choice of the six thresholds. Nothing is skipped and there are no degenerate
phase rectangles to excuse.

---------------------------------------------------------------------------
## 1. EXACT CONSTANTS  (cert/mc.py)

    V     = 11689/2500        s   = 3937/4000        gamma = V-4 = 1689/2500
    g    := V - 4s = 3693/5000          h := 5s - V = |I| = 4913/20000
    I     = (g, s) = (3693/5000, 3937/4000),      g + h = s   [verified]

Layout of [0,V]. Put C_k := I + ks (k=0..3), J := C_0 u C_1 u C_2 u C_3.
Then **[0,V] \ J is exactly five closed gaps G_i = [is, is+g], i=0..4, each of
length exactly g**, and 5g + 4h = V. (G_4 = [4s,V] has length V-4s = g.)

Two exact inequalities carry the whole report.

* **(A)  g > 1/sqrt2.**  2g^2 = 13638249/12500000 > 1.  Margin 0.0314932...
* **(B)  sqrt2 - gamma > g**, i.e. gamma + g = 2V-4-4s = 7071/5000 < sqrt2,
  because 2*5000^2 = 50000000 > 49999041 = 7071^2. Margin 1.3562373e-5.

Both are verified as integer comparisons; no truncated decimal is compared
against anything.

---------------------------------------------------------------------------
## 2. EXACT REFORMULATION OF THE RELAXATION  (no loss)

As (a,b) runs over I^2, the probe (a+ks, b+ls) runs over exactly the open box
R_kl := C_k x C_l, bijectively. Hence the relaxation's condition is equivalent to

    for each (k,l):   proj_x(int Q_j cap R_kl) - ks  is contained in cl{a: kappa(a)=k}
                      proj_y(int Q_j cap R_kl) - ls  is contained in cl{b: lambda(b)=l}

Writing X_k := union over l of (proj_x(int Q_j cap R_kl) - ks) (j=1,2), and
Y_l dually, and noting that the closures of the kappa-level sets are exactly
the four consecutive intervals cut out of cl(I) by alpha_0<=alpha_1<=alpha_2:

> **The relaxation is feasible for a given (Q_1,Q_2) if and only if the four
> sets X_0,X_1,X_2,X_3 can be separated in order (sup X_k <= inf X_{k'} whenever
> k<k' and both are nonempty), and likewise Y_0,...,Y_3.**
> The thresholds then exist automatically inside cl(I); no threshold search is
> needed, and threshold endpoints are covered because any separating point of
> cl(I) is admissible (repeats and endpoints are allowed by the brief).

In particular, if `int Q_j cap (J x J) = empty` for j=1,2 then every X_k and
every Y_l is empty and the relaxation holds vacuously.

**Negative-control sanity check** (cert/nc.py). The master's L=467/100, s=1,
tilt-pi/4 pair at (69/50,69/50), (229/100,229/100): interiors disjoint
(2d^2 = 8281/5000 >= 1, d = 91/100); at a = 17/25, b = 99/100 the exact strict
test 2(|dx|+|dy|)^2 < 1 gives hits (j,k,l) = (1,1,0) and (2,2,1), forcing
kappa(a) = 1 and kappa(a) = 2. INFEASIBLE, exactly as the master states. My
formalisation therefore reproduces the control, and nowhere is the condition
weakened back to independent x and y budgets — X_k and Y_l are extracted from
the SAME boxes R_kl, so the simultaneity is retained.

---------------------------------------------------------------------------
## 3. WITNESS 1 — EXACT, CERTIFIED (cert/w1.py)     [status: COMPUTED_RIGOROUS]

Rotation frame u = (3/5, 4/5), v = (-4/5, 3/5): a 3-4-5 rotation, so all
vertices are rational. Tilt t has cos t = 4/5, sin t = 3/5,
w(t) = 7/5, tilt = 36.8698...deg (comfortably > 1/64 rad = 0.895 deg).

    Q1 centre p1 = (27071/20000, 27071/20000)  =  (s + g/2 ,  s + g/2)
    Q2 centre p2 = (11689/5000 , 11689/5000 )  =  (2s + g/2, 2s + g/2)

    Q1 vertices  (25071/20000,41071/20000) (41071/20000,29071/20000)
                 (29071/20000,13071/20000) (13071/20000,25071/20000)
    Q2 vertices  (11189/5000,15189/5000)   (15189/5000,12189/5000)
                 (12189/5000,8189/5000)    (8189/5000,11189/5000)

    thresholds   alpha_0=alpha_1=alpha_2 = beta_0=beta_1=beta_2 = s  (in cl(I))
                 giving kappa == lambda == 0.  ANY other choice also works.

Certified by exact rational separating-axis tests (4 axes per pair; SAT with
both polygons' edge normals is complete for convex polygons):

* Q1, Q2 contained in [0,V]^2 — all eight vertices checked in range.
* int Q1 cap int Q2 = empty — separation along u equals 7s/5 = 27559/20000
  = 1.37795 >= 1 (strict slack 7559/20000).
* **int Q_j cap R_kl = empty for all j in {1,2} and all 16 pairs (k,l)** —
  32 tests, every one separated.

Hence no probe point ever lies in either interior: the relaxation's hypothesis
is never satisfied, so its conclusion is never required. FEASIBLE.

### Why: the exact obstruction

A unit square of tilt t centred at a gap-cross centre (is+g/2, ms+g/2) lies in
the cross (G_i x R) u (R x G_m) as soon as **w(t) * g >= 1**: each excluded
quadrant {|X|>=g/2, |Y|>=g/2} has support value (g/2)w(t) >= 1/2 against the
appropriate edge normal, and the four normals +-u, +-v cover the four quadrants.
By (A), t = 45deg already gives w g = sqrt2 g > 1; the rational 3-4-5 tilt gives
w g = (7/5)(3693/5000) = 25851/25000 > 1.

**So the entire obstruction is the single exact inequality  V - 4s > 1/sqrt2.**
At the master's control scale (L = 467/100, s = 1) one has g = 67/100 < 1/sqrt2,
no such square exists, and the control duly fails the grid condition. At the
real scale s = 3937/4000 the gaps have grown past 1/sqrt2 and the barrier is gone.

---------------------------------------------------------------------------
## 4. WHAT THE RELAXATION LOSES

It is a purely NEGATIVE condition: "if a remaining square contains a probe, the
probe must be the missing cell". It never asserts that a remaining square
contains any probe, and the missing cell need not be covered by anything — it
may be a genuine hole. So any pair of squares that simply misses the probe
lattice satisfies it, carrying no information at all.

Concretely it forgets:
1. that the fifteen cores EXIST and are disjoint, hence consume vertical and
   horizontal length on the probe lines;
2. the coupling between the column index k and kappa on the OCCUPIED lines
   (Prop. budget in RESEARCH_LEMMAS uses only a summed ceiling, which discards
   which column is deficient);
3. that Q_1, Q_2 have tilt > delta (immaterial here: both witnesses have tilt
   36.87 deg);
4. the compatibility of the core-to-cell assignment as the phase (a,b) moves.

Items 1-2 are exactly what M+ below repairs. Item 4 is the surviving hard part.

---------------------------------------------------------------------------
## 5. AUDIT OF THE MOVING-MISSING-CELL THEOREM (thm:hole) — I CHALLENGED IT

I checked every step of the master's proof before using it. Findings:

SOUND. Specifically verified:
* s w(t) <= 1 for the core to sit inside a tilt-t unit square: the support of the
  centred axis-parallel s-square against u is (s/2)w(t), and
  w(t) l(t) = 1 - (w-1)^2 (w+1) <= 1 with s <= l(delta) <= l(t). Correct.
* Exactly four probes a, a+s, a+2s, a+3s lie in (0,L) for a in I: a-s < 0
  because a < s, and a+4s > L because a > L-4s. Correct, and it needs BOTH
  4s < L and L < 5s, which hold: 3.937 < 4.6756 < 4.92125.
* n_k <= 4 from four disjoint chords of length >= 1 inside [0,L], L < 5. Correct.
* sum n_k = 15 because each core's open horizontal interval has length EXACTLY s
  and so meets a+sZ exactly once for generic a. Correct.
* The monotonicity identity #{i: p_i < a+ks} = 4(k+1) - 1{kappa(a)<=k}: the p_i
  are fixed, the left side is nondecreasing in a, so {a: kappa(a)<=k} is a
  down-set and kappa is nondecreasing. Correct.
* The missing probe lies in the deficient column and the deficient row, hence has
  index (kappa(a), lambda(b)) — the product structure is genuinely proved, not
  assumed.

ASSUMPTIONS WORTH STATING LOUDLY:
* It needs FIFTEEN squares of tilt <= delta. With only fourteen it says nothing.
* kappa, lambda are defined only at generic a, b, with one-sided limits at the
  finitely many exceptional values. The relaxation's threshold encoding is a
  faithful (indeed slightly generous) superset of that.

WHAT SURVIVES IF thm:hole FAILS. My section-3 and section-7 witnesses are bare
geometric objects — two squares, exact rational vertices, exact disjointness and
exact non-intersection with 16 boxes. Their verification uses no packing theory
whatsoever. **The negative conclusion (the relaxation is feasible, hence useless
for excluding the class) is unconditional**; if thm:hole failed, the relaxation
would not even be a necessary condition and the conclusion would be a fortiori.
By contrast **M+ (section 6) DOES depend on thm:hole** and must be withdrawn if
the audit breaks it.

---------------------------------------------------------------------------
## 6. THE STRONGER INVARIANT M+  (PROVED, modulo thm:hole)

> **Invariant M+.** Let a packing satisfy the hypotheses of thm:hole with
> L = V, s = 3937/4000, delta = 1/64, and let Q_1,Q_2 be the two non-selected
> squares with vertical chord profiles c_1, c_2 and horizontal profiles
> c^H_1, c^H_2. Then for generic a in I and every k in {0,1,2,3},
>
>     k != kappa(a)  ==>  c_1(a+ks) + c_2(a+ks) <= V - 4 = gamma
>     k  = kappa(a)  ==>  c_1(a+ks) + c_2(a+ks) <= V - 3
>
> and dually in b with lambda. The kappa here is the SAME kappa as in the
> relaxation's grid condition.

*Proof.* At x = a+ks with k != kappa(a) the column is full: exactly four cores'
horizontal intervals contain x, and on each such interval that square's vertical
chord has length >= 1 (Lemma chord, since s <= l(t)). Chords of distinct packing
squares at a common x have disjoint relative interiors and all lie in [0,V], so
the total is <= V. Four of them are >= 1 each, leaving <= V-4 for c_1 + c_2. If
k = kappa(a) only three cores are present, leaving <= V-3. []

M+ is **strictly stronger** than Prop. budget of RESEARCH_LEMMAS: the ceiling
sum only says "at most one column may be deficient", while M+ says **which**
column — and pins it to the same monotone kappa the grid condition constrains.
That is the coupling the relaxation throws away.

> **Theorem A (M+ is never vacuous).** For every unit square Q contained in
> [0,V]^2, the set F_Q := {x : c_Q(x) > gamma} is an open interval, contained in
> the interior of Q's horizontal projection, of length
> f_gamma(t) = w(t) - gamma sin 2t >= min(1, sqrt2 - gamma) = sqrt2 - gamma.
> By (B), sqrt2 - gamma > g. Every component of [0,V] \ J is a closed interval
> of length exactly g, and F_Q is a connected subset of [0,V]; an interval of
> length > g cannot fit in one of them. Hence **F_Q cap J is nonempty**: there
> are a in I and k with a+ks in F_Q, and then M+ forces kappa(a) = k.

So unlike the relaxation, M+ always says something about both remaining squares.
That makes the section-7 witness genuinely informative rather than degenerate.

> **Theorem B (structure of a grid-avoiding square).** If Q is a unit square in
> [0,V]^2 with int Q cap (J x J) = empty then
> (i) c_Q(x) <= g for every x in J, so {c_Q > g} lies inside ONE gap G_i, whence
>     f_g(t) = w - g(w^2-1) <= g, equivalently **w(t) >= 1/g = 5000/3693**;
> (ii) i is in {1,2,3}: i in {0,4} would need w + f_g <= 2g, i.e.
>     g w^2 - 2w + g >= 0, and this quadratic is negative at both w=1 (-0.5228)
>     and w=sqrt2 (-0.61263), hence on all of [1,sqrt2]. Excluded.
> (iii) the horizontal projection of Q contains BOTH C_{i-1} and C_i entirely.

> **Theorem C (one-sidedness threshold).** In the situation of Theorem B, F_Q
> has length f_gamma > g and so leaves G_i. If it leaves on BOTH sides it
> contributes to S_{i-1} points arbitrarily close to sup I and to S_i points
> arbitrarily close to inf I; since i-1 < i, monotonicity of kappa would force
> s <= g, false. Therefore F_Q must leave G_i on one side only, which requires
> f_gamma + f_g <= 2g, i.e.
>
>     7071 w^2 - 10000 w + 315 >= 0   <=>   w(t) >= w_1 := (5000 + sqrt(22772635))/7071
>                                                     = 1.38199239285906889...
>
> Hence: **a remaining square that avoids the probe lattice must have
> w(t) in [w_1, sqrt2], i.e. tilt in [45deg - 12.25402666deg, 45deg]
> = [32.7459...deg, 45deg].**

(Compare the weaker (i): w >= 1/g gives only tilt >= 28.22deg.)

Witness 1 has w = 7/5 = 1.4 >= w_1, so Theorem C does not exclude it — but
witness 1 is centred in its gap-crosses, hence two-sided, hence dead by
Theorem C's monotonicity argument. Exactly that is confirmed numerically:

**M+ REFUTES WITNESS 1** (cert/mtest.py, exact):
    E_x := {c_1+c_2 > gamma} = (488919/500000, 1356756/500000)
    S_0 = (488919/500000, 3937/4000)      S_1 = (3693/5000, 3937/4000)
    S_2 = (3693/5000, 186253/250000)      S_3 = empty
    Phi_x(a) >= 2 on TWO intervals of exact length 1603/250000 = 0.006412 each
    (a positive-length violation, not an endpoint artifact); and
    sup S_0 = 3937/4000 > 3693/5000 = inf S_1 violates monotonicity of kappa.

---------------------------------------------------------------------------
## 7. WITNESS 2 — SATISFIES THE RELAXATION **AND** M+ (cert/w3.py)
                                                    [status: COMPUTED_RIGOROUS]

Same 3-4-5 frame u=(3/5,4/5), v=(-4/5,3/5); the squares are shifted off the
gap-cross centres by delta = 1/125 along the diagonal, into different gap-crosses
(1,1) and (3,3), so that each F is one-sided in the sense of Theorem C.

    Q1 centre = (27231/20000, 27231/20000) = (s+g/2+1/125,  s+g/2+1/125)
    Q2 centre = (66281/20000, 66281/20000) = (3s+g/2-1/125, 3s+g/2-1/125)

    Q1 vertices (25231/20000,41231/20000) (41231/20000,29231/20000)
                (29231/20000,13231/20000) (13231/20000,25231/20000)
    Q2 vertices (64281/20000,80281/20000) (80281/20000,68281/20000)
                (68281/20000,52281/20000) (52281/20000,64281/20000)

    thresholds  alpha = (3693/5000, 4/5, 3937/4000) = beta,  all in cl(I),
                ordered; this realises kappa = lambda = 1 on S_1, 2 on S_2.

Certified exactly:
* contained in [0,V]^2; int Q1 cap int Q2 = empty (SAT, exact);
* **int Q_j cap R_kl = empty for all j and all 16 (k,l)** -> relaxation satisfied
  vacuously, total coverage;
* **M+ in x**: E_x = (492919/500000, 868631/500000) u (1469169/500000, 1844881/500000),
    S_0 = empty
    S_1 = (3693/5000, 188253/250000)          [= (0.7386, 0.753012)]
    S_2 = (484919/500000, 3937/4000)          [= (0.969838, 0.98425)]
    S_3 = empty
  pairwise disjoint, and sup S_1 = 188253/250000 <= 484919/500000 = inf S_2, so
  Phi_x <= 1 everywhere and kappa is nondecreasing. NO violation.
* **M+ in y**: identical sets T_1, T_2 (both centres lie on the diagonal and a
  square's horizontal and vertical chord profiles coincide). NO violation.
* deficient-column bound: max_x (c_1+c_2) = 5/4 = 1.25 <= V-3 = 4189/2500. OK.

Note this witness is NOT degenerate for M+: by Theorem A it cannot be, and indeed
S_1, S_2 are nonempty intervals of positive length. M+ genuinely constrains it
and is genuinely satisfied.

**Consequence: adding the full per-column chord budget, with the correct
kappa/lambda coupling, does NOT close the fifteen-near-axis family either.**

---------------------------------------------------------------------------
## 8. THE EXACT REMAINING BOTTLENECK

Both witnesses evade the invariant the same way: **they never touch the probe
lattice at all.** Every invariant derived from
  (a) the grid condition (a negative statement about probes), and
  (b) chord budgets on probe lines (which bound c_1+c_2 from ABOVE)
is satisfied by a configuration whose two squares hide inside the gap-crosses.
Both kinds of statement are upper bounds on what the remaining squares may do;
neither ever demands that they do anything.

**The missing ingredient is a LOWER bound: a statement forcing the two remaining
squares to cover something.** The fifteen cores plus two unit squares must leave
no room for a 16th disjoint core, and the four cores on a full column pin their
chords around the points b, b+s, b+2s, b+3s. That is where a positive obligation
can come from, and it is the only place I found.

Precise next statement to attack (CONJECTURED, not proved here):

> On a full column x = a+ks (k != kappa(a)) the four core chords are disjoint
> intervals of length >= 1 containing b, b+s, b+2s, b+3s respectively; so the
> free set on that line has <= 5 components of total length <= gamma, each
> component PINNED between consecutive points of b+sZ. As b sweeps I these five
> windows translate rigidly while the two remaining squares' chords stay fixed.
> Quantifying "a fixed interval must lie inside a rigidly moving window for all
> b in I" is what forces the remaining squares to be thin exactly where the
> container needs them to be fat.

I did NOT prove this and it must not be used. What I can say exactly is the
negative half already proved above (Theorems A-C), which any such attempt
inherits.

---------------------------------------------------------------------------
## 9. STATUS TABLE

| # | statement | status |
|---|-----------|--------|
| 1 | The twelve-parameter relaxation is FEASIBLE; witness 1 is exact and certified over the whole continuum | COMPUTED_RIGOROUS |
| 2 | The obstruction is exactly V-4s > 1/sqrt2 (2(V-4s)^2 = 13638249/12500000 > 1) | PROVED |
| 3 | Negative control (L=467/100,s=1) is infeasible; formalisation reproduces it | COMPUTED_RIGOROUS |
| 4 | thm:hole audited step by step; sound; M+ depends on it, witnesses do not | SOUND |
| 5 | M+ per-column chord budget coupled to kappa/lambda | PROVED (given thm:hole) |
| 6 | Theorem A: M+ is never vacuous (f_gamma >= sqrt2-gamma > g) | PROVED |
| 7 | Theorem B: grid-avoiding square has w >= 5000/3693 and gap index in {1,2,3} | PROVED |
| 8 | Theorem C: a grid-avoiding remaining square needs w >= (5000+sqrt(22772635))/7071 | PROVED (given thm:hole) |
| 9 | M+ refutes witness 1 on a set of exact length 1603/250000 | COMPUTED_RIGOROUS |
| 10| Witness 2 satisfies the relaxation AND M+ in both axes | COMPUTED_RIGOROUS |
| 11| The pinned-window lower-bound invariant | CONJECTURED — do not use |

**s_17 position unchanged: s_17 <= L_B exact, s_17 >= 4.5625 certified, G open.
This round removes NO domain; it removes a PLAN.**

---------------------------------------------------------------------------
## 10. INDEPENDENT CROSS-CHECK (cert/independent.py)

Because the error catalogue is about trusting one's own code, both witnesses were
re-verified by a SECOND implementation sharing no code path with the first:
exact Sutherland-Hodgman clipping plus shoelace area, instead of separating axes.

    witness 1 :  area(Q1)=1, area(Q2)=1, both inside [0,V]^2,
                 area(Q1 cap Q2) = 0,
                 total exact area((Q1 u Q2) cap (J x J)) = 0   (all 32 cells)
    witness 2 :  identical results

For convex bodies, area(A cap B) = 0 is equivalent to int A cap int B = empty,
so each method is independently conclusive, and they agree. The squares really
are unit squares (area exactly 1), which also rules out a mis-scaled frame.

### Disjunction check (hunting the ninth instance of the common thread)
The relaxation's condition is an IMPLICATION whose hypothesis is a DISJUNCTION
over j in {1,2} and over the 16 pairs (k,l). I did not collapse it: every one of
the 32 (j,k,l) hypotheses is tested separately and each is shown FALSE, so the
implication holds for each disjunct individually. Conversely, in the negative
control the two hits (1,1,0) and (2,2,1) are reported as a CONJUNCTION of two
separately-true hypotheses demanding contradictory kappa values — which is why
the control is infeasible. Neither direction treats OR as AND.
The M+ tests likewise report the violating set of a as an explicit interval with
exact rational endpoints and positive length, never as an isolated point.
