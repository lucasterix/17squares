# Team A cross-audit of Team B's directional-transversal family (worker `xaudit-b-dtl`, run 20260923-01)

Auditor: Team A worker `xaudit-b-dtl`. I did not write any audited object.
Checkout: `17squares-team-a`, branch `codex/team-a`. Git was used read-only.

## 0. Inputs, provenance, import disclosure

| Object | Producer commit | Internal audit read | Files read (via `git show`) |
|---|---|---|---|
| DTL-DRAFT audit | `532630f` | `6714775` (`dtl-audit-adv/AUDIT.md`) | `dtl-audit/{AUDIT.md, DTL_REPAIRED.tex, claim.json}`; archived draft `archive/.../r4_20260922/family-E2/{lemma.md, cert_e1_univ.py}` |
| TEAM-B-R01-DTLCOMMON | `532630f` | `6714775` | same |
| TEAM-B-R01-DTLC (+ remark P4) | `f01df2d` | `3979743` (`dtl-coupled-adv/AUDIT.md`, repaired `claim.json`) | `dtl-coupled/{COUPLED.tex, claim.json, witness_*.json}`; `PROPOSED_SHARED_EDITS.md` P4 at `49d4f23` |
| Methods for the P4 audit | `c91f22d4` (RP3/RP4), `4973931` (MP6/MP7) | Team A `../../20260922-01/RP4_AUDIT_VERDICT.md` | `CHORD_CORE_THEOREM.tex`, `ADJACENT_CHORD_THEOREM.tex` (worktree copies are byte-identical to those commits; checked with `shasum`), FC1 `archive/.../r2_20260922/family-D/FIVE_CHAIN.tex` |

Copied data (in `inputs/`, git blob hashes equal the producer blobs):
`witness_E1class_L465.json` (`ed60a98`), `witness_E1class_anchored.json` (`29b956a`),
`e1_rational_at_V.json` (`961547f`, at `49d4f23`), `e1v_certificate.json` (`6975ffc`, at `49d4f23`).

**Imports.** None. I did not import or run any Team B checker or any master checker. I read
Team B's `.tex`, `.json` and `.md` files and the archived `cert_e1_univ.py` as text/data.
All decisions below come from my own code (`rperp_kernel.py`, `check_dtlc.py`, `check_dtl.py`,
`tex_structure.py`) in exact rational arithmetic. Floats appear only in printed labels.
No TeX engine exists here, so the `.tex` files were checked only structurally
(`tex_structure.py`: environments balanced, braces balanced, `$` even, no undefined `\ref`).

**Conventions (PROBLEM.tex).** Closed unit squares `Q_i = a_i + R_{theta_i}[-1/2,1/2]^2` in
`[0,L]^2` with pairwise disjoint interiors; boundary contact allowed. Chords are *interior*
chords (open segments), so they vanish on supporting lines. `fold(t) = dist(t, (pi/2)Z)`,
`w(a) = cos a + sin a`, `lambda(a,h) = w(a) - h sin 2a`, `V = 11689/2500`.

---

## 1. DTL-DRAFT audit (Team B `dtl-audit`, `532630f`)

### 1.1 Chord profile in a general direction, with signed angles — SOUND

Own derivation. Let the line normal be `u = (cos phi, sin phi)`, `u' = (-sin phi, cos phi)`, and
let `psi = theta - phi` (signed). A point `c + r u + s u'` lies in `int Q` iff
`|r cos psi + s sin psi| < 1/2` and `|-r sin psi + s cos psi| < 1/2`. The substitutions
`psi -> psi + pi/2` (swaps the two constraints up to sign) and `psi -> -psi` (equivalent to
`s -> -s`) leave the length of the `s`-interval unchanged, so the chord at offset `r` depends
only on `a = fold(theta - phi)` and `|r|`. With `C = cos a >= S = sin a >= 0`: the two
`s`-intervals have lengths `1/S` and `1/C`; for `|r| <= (C-S)/2` the second lies inside the first
(chord `1/C`); for `(C-S)/2 <= |r| < w/2` the overlap is `(w/2 - |r|)/(SC)`; it is empty for
`|r| >= w/2`; `a = 0` gives chord 1 on `|r| < 1/2`. In the draft's coordinate
`t = c - m_Q = r + w/2` this is exactly Team B's Lemma (Fact 1).

The point of the signed reading is that `a = fold(theta - phi)` is **not** a function of
`fold(theta)` unless `phi` lies in `(pi/4)Z` (then `fold(-theta - phi) = fold(theta + phi) = fold(theta - phi + 2phi) = fold(theta - phi)`
because `2 phi` is a multiple of `pi/2`). Exact check (`check_dtl.py` Part 1): 3925 comparisons of the
formula and the window `m_Q + [h S C, w - h S C]` (both endpoints, and `1e-9` outside them) against
exact polygon chords, nine Pythagorean square angles of both signs times nine line directions,
including breakpoints `t in {0, S, C, w}`: 0 mismatches. The unsigned reading
`fold(fold(theta) - phi)` disagrees with the exact chord in 1135 of them.

### 1.2 Window shift, open/closed, Facts 2 and 3, container profile — SOUND

The window must be translated by the square's lowest support value `m_Q`; it is closed for
`a > 0` and the open interval `m_Q + (0,1)` for `a = 0` (supporting lines carry chord 0).
Fact 2 needs `rho < lambda` strictly only because of the open `a = 0` window (Team B's C1:
`[0,1]^2`, `rho = 1`, lines `x = 0, 1` carry interior chord 0). Fact 3 needs open chords
(Team B's C2: four unit squares tiling `[0,2]^2` have empty interior chords on `x = 1`). Both
counterexamples are immediate from the definitions; I agree. Monotonicity:
`d lambda/da = (cos a - sin a)(1 - 2h w(a))`; the second factor decreases in `a`, so `lambda` is
increasing-then-decreasing and `min_a lambda(a,h) = min(1, sqrt2 - h)` for `0 < h <= 1`. Correct.

### 1.3 Signed-angle requirement and counterexample C3 — SOUND, with a wording repair

Reproduced exactly (`check_dtl.py` Part 2): `a = 2 atan(1/10)`, one square of signed angle `-a`,
normal angle `+a`, `h = 1`. The unsigned reading gives relative fold 0, `lambda = 1`, so
`rho = 99/100` is "admissible"; the true fold is `2a` and
`lambda(2a,1) = 61839641/104060401 < 99/100`. With `c0 = m_Q + sin(2a)cos(2a) - 1/1000` every lattice
line meets the square in a chord `<= 0.997205 < 1`: the covering step fails.

**Scope of C3 (my addition).** C3 refutes the *covering step* (hence the proof) under the unsigned
reading. It does not show that the *bound* `L >= Phi(|Theta|)` is false for some actual packing.
Indeed, by the container's mirror symmetry `Phi(Theta) = Phi(-Theta)`, so for one-sign angle sets
the unsigned and signed bounds coincide; a counterexample to the bound would need a mixed-sign
packing lying below the one-sign DTL bound (e.g. 17 squares of unsigned tilt about 7.8 deg with
mixed signs at `L < V`), and none is known. Proof of the symmetry: the reflection in the
diagonal `y = x` preserves the container and maps angle `theta` to `pi/2 - theta = -theta`
(mod `pi/2`) and direction `phi` to `pi/2 - phi`, preserving every chord and hence `N` and
admissibility. So whenever the signed set is one-sign (`Theta` or `-Theta` equals the unsigned
set), the unsigned bound is the valid signed bound; in particular no one-square counterexample
exists.
Repair of Team B's wording "the unsigned reading is FALSE": "the unsigned *admissibility / covering*
statement is false (exact counterexample C3), so the unsigned proof is invalid; whether the
unsigned *bound* fails for some packing is open and immaterial". No dependent claim changes.

### 1.4 Delivered `cert_e1_univ.py` Part A — SOUND (Team B's reading confirmed)

Read as text: Part A builds `rel = [19.9]*10 + [16.72] + [19.9]*6`, commented
`|36.62-19.9| = 16.72 ; |39.80-19.9| = 19.9`, i.e. from the unsigned set `{0, 36.62, 39.80}`.
E1's signed classes mod 90 deg are `{0, 36.62, 50.195 = -39.805}` (60-digit data). For the six
`-39.805` squares the true fold relative to `phi = 19.9 deg` is about `30.3 deg` and
`lambda(30.3 deg, 1.035) ~ 0.466 < rho ~ 0.618` (float labels only). So Part A certifies the
one-sign set, not E1's; its "sanity at L_0" is therefore not a negative control. Part B
(universal, `L > 3.535`) is not affected.

### 1.5 "Single-direction DTL cannot certify `L >= 4.0822` universally" — SOUND; it is a proof

Own re-proof. *Riemann lemma:* for `f >= 0` unimodal, zero off `(0,E)`, `int f = A`, `max f = F`,
and any progression of step `rho`, `rho * sum f(t_k) >= A - rho F` (points left of the mode
dominate the integral over the step to their left, points right of it the step to their right;
these steps cover `(0,E)` except one gap of length `<= rho`, where `f <= F`). With `f = S`,
`A = L^2`, `E, F <= sqrt2 L`, at most `E/rho + 1` lines meet `(0,E)`, and `floor(x) > x - 1`:
`N > g := (L^2/h - sqrt2 L)/r - sqrt2 L/h - 1` for every `r > rho`.

*Universal parameters* (`0 < h <= 1`, `rho < r*(h) = min(1, sqrt2 - h)`): for `h >= sqrt2 - 1`,
`h (sqrt2 - h)(g - 16) = 17h^2 - 17 sqrt2 h + L^2 - 2L >= L^2 - 2L - 17/2` (minimum at
`h = sqrt2/2`); for `h <= sqrt2 - 1`, `r* = 1` and `g` is decreasing in `h` (as `L > sqrt2`),
so its minimum is the value at `h = sqrt2 - 1`, covered by the first case. Hence `N >= 17` for
every direction, offset and universally admissible `(h, rho)` whenever `L^2 - 2L >= 17/2`,
i.e. `L >= 1 + sqrt(19/2) = 4.08221...`. The identity is checked exactly in `Q(sqrt2)` at 200
rational points and `L = 40823/10000` satisfies the inequality while `L = 40822/10000` does not
(`check_dtl.py` Part 3). No search is involved.

*Tilt-dependent parameters* (`Theta_spr = {k pi/34}`): every direction has a fold `<= delta = pi/68`
and one `>= pi/4 - delta`, so `h <= 1/cos delta` and `rho < min(1 + delta, sqrt2 - h cos 2delta)`.
With `delta <= 22/476` (`pi < 22/7`) and `k_lo = 1 - 2(22/476)^2 <= cos 2delta`, using the larger
`r` is conservative; `h(sqrt2 - h k)(g - 16) = 17k h^2 - sqrt2(17 + L(1-k))h + L^2 - 2L`, whose
discriminant `2(17 + L(1-k))^2 - 68k(L^2 - 2L)` is `-3.79` at `L = 41/10` and `-0.0168` at
`L = 4091/1000` (exact rationals); the small-`h` regime reduces to the switch point as above.
Monotonicity of `N` in `L` extends this to all larger `L`. So no single-direction DTL argument
(even with parameters depending on the signed tilt set) proves a universal bound `>= 4.091`,
below the area bound `sqrt17 = 4.123`. SOUND. (The number 4.0822 is the limit of this proof
technique for universal parameters; it is not claimed to be DTL's exact reach.)

Not re-derived by me (not load-bearing for the three objects): Team B's part E (diagonal
obstruction, `min N(V) = 18`) and part G (E1 brackets, `L > 3.57`): **UNVERIFIED** here.

**Verdict DTL-DRAFT audit: SOUND**, with one wording repair (1.3). The draft lemma is correct
after the repairs (window shift, open/closed conventions, signed angles).

---

## 2. TEAM-B-R01-DTLCOMMON — SOUND

**Statement.** `F(b) = V w(b) - sin 2b`. If `0 <= eps < pi/4`, `beta2 in [0, pi/4]`,
`F(beta2) < 5 lambda(eps,1)` and `V/cos beta2 < 5`, no admissible 17-packing with `L <= V` has signed
angles with `fold(theta_i - theta0) <= eps` for all `i`, for some `theta0` with `fold theta0 <= beta2`.

**Own proof.** Enlarge the container to `[0,V]^2` (sections only grow). Lines with normal angle
`phi = theta0`, `h = 1`: every `alpha_i <= eps`, so `h <= 1/cos alpha_i` and
`lambda(alpha_i, 1) >= lambda(eps, 1)` (monotone for `h >= 1/2`). Let `beta = fold theta0 <= beta2`,
`sigma = sin beta cos beta`, `E = V w(beta)`; `F' = (cos b - sin b)(V - 2w(b)) >= 0` (as
`V > 2 sqrt2`), so `F(beta) <= F(beta2) < 5 lambda(eps,1)`. If `beta > 0`, pick
`F(beta)/5 < rho < lambda(eps,1)` and `t0 in (max(0, E - sigma - 5rho), sigma)` (nonempty because
`E - 2sigma = F(beta) < 5rho`). In the coordinate `t = c - m_B` the container section is `t/sigma` on
the lower ramp, so line `t0` has `S < 1`; `t_{-1} = t0 - rho < sigma - V/5 < 0`; lines
`t1..t4` have `S <= V/cos beta < 5`, i.e. at most 4 each; `t5 > E - sigma` puts all later lines on
the upper ramp with `S < 1` or outside. So `N(V) <= 16 < 17`, contradicting DTL (Theorem, §1).
If `beta = 0`, `V/5 <= rho < lambda(eps,1)`, `t0 = V - 4rho`: four lines, `N = 16`. QED.
Every quantifier checks: `theta0` exists by hypothesis; `eps` is the quotient metric on
`R/(pi/2)Z`, which is exactly the relative fold seen by lines of normal `theta0`.

**Exact certificates** (`check_dtl.py` Part 4, Pythagorean `beta2 = 2 atan tau_b`, `eps = 2 atan tau_e`):

| `(tau_b, tau_e)` | approx. (deg) | `5 lambda(eps,1) - F(beta2)` | `V < 5 cos beta2` | FC1 bound `2 + 3/w(beta2) < V` |
|---|---|---|---|---|
| `(131/2000, 3/2500)` | (7.4950, 0.1375) | `1.098e-3 > 0` | yes | yes (not covered by FC1) |
| `(42/625, 1/2000)` | (7.6890, 0.0573) | `1.046e-3 > 0` | yes | yes |
| `(681/10000, 1/10000)` | (7.7917, 0.0115) | `1.329e-3 > 0` | yes | yes |
| `(343/5000, 0)` | (7.8487, 0) | `2.689e-4 > 0` | yes | yes |

A sampled replay of the proof's explicit lattice (84 pairs `(instance, beta)`, `beta = k beta2/20`)
gives exact `N(V) <= 16` in every case (max 16). This is a sanity check; the proof is analytic.

**Mandatory negative control.** If all angles are within `eps` of `theta0`, every pair has
`fold(theta_i - theta_j) <= 2 eps`, hence `|sin 2(theta_i - theta_j)| <= sin 4eps_max = 0.00960`.
E1 (60-digit data as exact rationals), Team B's exact rational packing at `L = V` and the E1V
certificate packing all have a pair with `|sin 2(theta_i - theta_j)| = 0.98360`: they lie in no domain.

**Domain removed.** Exactly: packings with `L <= V` whose 17 signed angles lie within `eps` of a
common `theta0` with `F(fold theta0) < 5 lambda(eps,1)` (and `V < 5 cos fold theta0`), for any such
pair; the four rows are certified instances. Beyond FC1 this is a thin tube around the common-tilt
diagonal with `fold theta0` roughly in `(7.45 deg - eps, 7.856 deg)` and radius `eps <= ~0.17 deg`
shrinking to 0 at `b* ~ 7.856 deg`. I agree with Team B's adversary that `coverage_gain`'s phrase
"fold in (7.4516, 7.849] and spread <= 0.1375" overstates the certified set (e.g. fold 7.8 deg,
eps 0.1 deg is not covered); the statement itself is correct. **Complement:** everything else,
in particular every mixed-angle configuration (E1-like classes). Measure: positive in the
17-dimensional tilt space but tiny. Dependencies: none beyond the elementary DTL lemma.

---

## 3. TEAM-B-R01-DTLC and remark P4

### 3.1 Relaxation and witnesses — SOUND (own exact continuum replay)

`R_perp`: (R1) `Q_i subset [0,L]^2`; (R2) `sum_i chi_i(t) <= S(t)` for every real `t` on lines with
normals `(1,0), (0,1), (1,1), (1,-1)`; (R3) the octagons `O_i = Q_i cap sigma_i(Q_i)`
(`sigma_i` = mirror in the horizontal line through the centre, i.e. the square of angle
`-theta_i`) have pairwise disjoint interiors. (R4) anchoring: on each such line the squares whose
octagon interior meets the line admit closed intervals with pairwise disjoint interiors in the
closed section, of lengths equal to their interior chords, each containing the closed octagon chord.

*Soundness direction.* Every admissible packing satisfies R1-R4 (interior chords of distinct
squares are disjoint open subsets of the open section; `O_i subset Q_i`; the actual chords serve
in R4). So a feasible witness blocks every argument all of whose inferences hold for R1-R3
(resp. R1-R4) configurations. `R_perp` is monotone in `L` (same centres, larger container).

*Own continuum argument for R2.* Fix a normal `n`; measure along lines by `u = <x, d>`,
`d = (-n2, n1)` (common factor `|n|`). The closed chord of a convex polygon is continuous on its
support `[a_P, b_P]` and affine between consecutive vertex projections. Let `T` be all vertex
projections of the 17 squares and of `B`. On an open interval of `T` each square is active on the
whole interval or has `chi = 0`, so `G = sum chi_i - S` is affine there and `G <= 0` on it iff
both one-sided limits (sums of closed chords of the active squares minus the closed section) are
`<= 0`. At a breakpoint `t` inside `(a_B, b_B)`: each `chi_i(t)` is at most its right limit
(equal if `t` is interior to its support, `0 <= f_i(a_i)` at its lower support end), and `S` is
continuous there, so `G(t) <= G(t+) <= 0`. Outside `(a_B, b_B)` all terms vanish. My kernel
evaluates exactly these limits.

*R3.* Two convex polygons have disjoint interiors iff `0` is not in `int(P - Q)`, iff some facet
normal `nu` of `P - Q` (an edge normal of `P` or of `-Q`) gives `max_P <.,nu> <= min_Q <.,nu>`
(proof: `x in int P cap int Q` puts a ball around 0 in `P - Q`; conversely disjoint open convex
interiors are weakly separated by a line). The same test with the 4+4 square normals decides
"not a packing" exactly (failure of all normals means the interiors meet).

*R4.* On an open interval between breakpoints (now including octagon vertex projections) the
item set is constant, anchors have positive length and a forced left-to-right order (disjoint
anchors force the order of the intervals containing them), and feasibility is the finite system
`beta_i + sum_{i<j<k} l_j <= alpha_k`, `s0 + sum_{j<k} l_j <= alpha_k`,
`beta_i + sum_{j>i} l_j <= s1`, `s0 + sum l <= s1`, all affine in `t`; so it holds on the interval iff
it holds at both limits, where the greedy leftmost placement decides it exactly. At a breakpoint
the item set is a subset with the limiting data (an item's octagon interior meets the line, so
its interior chord equals the closed chord), and deleting items preserves feasibility.

**Results** (`check_dtlc.py`, 3.4 s):

| Check | Witness 1 (`L = 93/20`) | Witness 2 (`L = 233/50`) |
|---|---|---|
| R1 (min wall clearance) | PASS (3.56e-4) | PASS (3.14e-4) |
| R2 continuum, 4 directions (436 one-sided limits) | PASS; max `G` with `S > 0` is `-4.18e-5` (vertical line) | PASS; `-5.82e-4` |
| R3 (136 octagon pairs) | PASS | PASS |
| R4 anchored | FAIL, min slack `-0.100213` at `n = (0,1)`, `t ~ 3.04481` (as the producer states) | PASS, min slack 0 |
| not a packing, 128 sign variants | 128/128 have an overlapping pair (e.g. (0,8) at stored signs) | 128/128 |
| max index-matched angle difference to E1 | `<= 0.0186 deg` (certified, `arcsin s <= s/sqrt(1-s^2)`, `pi > 3.14159`) | same tilt vector |

Mandatory controls: `e1_rational_at_V.json` and `e1v_certificate.json` (actual packings at `L = V`,
confirmed interior-disjoint by my SAT test) pass R1-R4, as they must. Checker negative controls
(shrinking `L` by `1e-3`, moving square 0 halfway to square 8, overlapping axis squares) are all
rejected. E1 is never excluded: nothing here excludes any configuration.

### 3.2 Structural statements used by the scope (partial)

Theorem 9 (perpendicular concurrent crossings certify only octagon points): own derivation — the
core `K = {v : |<v,u_phi>| in W_1, |<v,u_phi^perp>| in W_2}` is invariant under the reflection
in `R u_phi` (centred windows), so `K subset int R_theta Q` implies
`K subset int R_{2phi-theta} Q = int R_{-theta} Q` for `phi in (pi/4)Z`. SOUND. Theorem 10
(sign-blind rules) follows the same way. Lemma 11, Theorem 12, Proposition 15 and the internal
adversary's non-concurrent offset-rule counterexample were **not re-derived** here (UNVERIFIED);
they only narrow or describe the scope and are not used in 3.3.

### 3.3 Remark P4: step-by-step audit of FC1, RP3, RP4, MP6, MP7 on `R_perp`

Criterion: a method is blocked on a tilt domain `D` containing `theta*` iff each inference it uses
holds for every configuration satisfying R1-R3 with tilts in `D`. Then the witness satisfies all
its premises at `L = 93/20` and no contradiction can be derived, so it cannot prove any `L_* > 93/20`.

| Step | Where | What it uses | Valid on every R_perp configuration? |
|---|---|---|---|
| Inscribed centred axis box of side `1/w(t)` in `Q`; boxes interior-disjoint | FC1 `lem:box`; RP3/RP4 `lem:chain`; MP `lem:chain` | box `subset Q`, and the box is symmetric under the horizontal mirror, so box `subset sigma(Q)`, hence box `subset O` | YES (R3) |
| Centre wall bounds `w/2 <= p <= L - w/2` | FC1, RP, MP | projection of `Q` itself | YES (R1) |
| Interval-graph colouring -> five-chain; separations; pins `P_k^-, P_k^+`; gap bounds `g_1, g_2 <= G`, `g_1 + g_2 <= 2M` | FC1, RP3 (eq. pins), RP4, MP (eq. pins, gapbounds) | boxes + wall bounds + arithmetic | YES |
| Long-chord windows `K_H`, strict `K_R`, `K_J`; endpoint bounds `alpha <= V-1+e_H`, `omega >= 1-e_H` | RP `lem:chord`; MP `lem:window` | the square's *own* chord profile + R1 (not from budgets) | YES |
| Covering: lattice `c + S Z` with generic phase (RP) / four nonuniform probes (MP `lem:cover`) | RP3, RP4, MP | window lengths and endpoints only | YES |
| T-visibility: pinned T centre within `Z` of a probe gives chord `> R` (or `>= H`, `> J`) | RP3, RP4, MP | own profile + pins | YES |
| Capacities `n_j <= 4`/`3`/`2`: "5 chords `>= H` exceed `V`", "`R + 4H = V`", "`3H + H + R = V`", "`2J + 3H = V`" | RP3, RP4, MP | only `sum of interior chords <= V` on an axis line inside `(0,V)` | YES (R2 on normals `(1,0)`, `(0,1)`) |
| Enlarging the container to `V` | RP, MP | monotonicity of R1, R2 in `L` | YES |
| Reflection `x -> V - x` of the same configuration, same chain and same `Q_*` | RP4 | R1, R2 (direction set invariant) and R3 (`tau O(Q) = O(tau Q)`, since `tau sigma_c tau^{-1}` is the horizontal mirror through `tau c`) are invariant; identities kept | YES |
| `Q_*` meets both `x = q_3` and `x = V - q_3`, width `<= sqrt2` | RP4 | own geometry | YES |
| Counting `14 <= sum n_j`, uniqueness of `Q_*`, `N_A <= sum n_j` | RP3, RP4, MP | pure counting | YES |

No step uses the octagon beyond its inscribed box, lines outside the two axis directions, chord
positions, pairwise separation of actual squares, or area. So every inference of FC1, RP3, RP4,
MP6 and MP7 is valid even for the *weaker* relaxation "R1 + R2 on axis lines + disjoint centred
boxes", and a fortiori for `R_perp`. This agrees with Team B's internal adversary; my verdict rests
on the table above. It does not contradict Team A's `RP4_AUDIT_VERDICT.md`: those theorems claim
only domains with all tilts `<= 8.28 deg`, which `theta*` (folds up to 39.81 deg) is not in.

**Verdict on P4: SOUND as a scope statement, with two wording repairs (not objections to any
theorem).**

- **W1 (quantifier).** "a tilt domain containing E1-class tilts" must read "a tilt domain containing
  `theta*` or one of its 128 sign variants". The obstruction is certified for this one vector
  (index-matched within `0.0186 deg` of E1). A domain containing E1's exact tilts but not `theta*`
  (for instance a `0.01 deg` neighbourhood of E1) is not covered between `93/20` and `U`.
- **W2 (object).** "those arguments, unchanged" / "as written" should read "any argument whose
  inferences are of the kinds used by FC1/RP3/RP4/MP6/MP7 (table above)". As written, these
  arguments have hypotheses (`2 + a + 2b > V` with `b <= 1/w(beta)`, `beta <= 8.28 deg`) that are
  false on any domain containing `theta*`, so they make no claim there at all.

Proposed wording: "Every argument all of whose inferences hold for configurations satisfying
R1-R3 (in particular every argument built only from the inference types of FC1, RP3, RP4, MP6/MP7:
centred-box five-chains, own-profile chord windows with wall bounds, containment, per-line
interior-chord sums on axis lines, container reflection) cannot prove a bound `L_* > 93/20` on any
tilt domain containing `theta*` (or a sign variant); with anchored chord positions (R4) the same
holds for `L_* > 233/50`."

**Verdict TEAM-B-R01-DTLC:** witnesses **SOUND** (own continuum replay); scope as repaired in
`claim.json` at `3979743` **SOUND** for FC1/RP3/RP4/MP6/MP7 and four-direction DTL; remark P4
**SOUND with repairs W1, W2**. Domain removed: none (obstruction only). Remaining complement: all
of G; the obstruction blocks only the stated inference class on domains containing `theta*`.

---

## 4. Objections raised (for the run's OBJECTION_LEDGER)

| Id | Object, step | My derivation | Repair / counterexample attempt | Status |
|---|---|---|---|---|
| X-DTL-1 | DTL audit, "unsigned reading is FALSE" | C3 breaks the covering step, not the bound; `Phi(Theta) = Phi(-Theta)`, so one-sign sets give no counterexample to the bound | wording repair in 1.3 | resolved by repair (no dependent claim affected) |
| X-DTLC-1 | P4, "domain containing E1-class tilts" | witness certified only for `theta*` (max offset 0.0186 deg) | W1 | resolved by repair |
| X-DTLC-2 | P4, "arguments as written/unchanged" | hypotheses of RP3/RP4/MP6/MP7 fail on domains containing `theta*` | W2 | resolved by repair |
| X-COMMON-1 | DTLCOMMON `coverage_gain` wording | e.g. fold 7.8 deg with eps 0.1 deg is not covered | "union of certified boxes / region `F(fold theta0) < 5 lambda(eps,1)`" (same as Team B adversary) | resolved by repair |

None of these is load-bearing against a theorem; all verdicts above are final for the audited scope.

## 5. Replay

From the worktree root, Python 3.14 stdlib, no `-O`:

```
/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc.py     # DTLC-REPLAY: ALL EXPECTATIONS MET (~4 s)
/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py      # DTL-CHECKS: ALL EXPECTATIONS MET (<1 s)
/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/tex_structure.py  # TEX-STRUCTURE: OK (2 files)
```

`check_dtlc.py` writes a small summary `check_dtlc_output.json`.
