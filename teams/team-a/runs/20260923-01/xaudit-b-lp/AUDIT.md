# Team A cross-audit of TEAM-B-R01-LPSUPPORT

- Auditor: Team A worker `xaudit-b-lp`, run 20260923-01, not an author of the claim.
- Object: producer commit `532630f`, `teams/team-b/runs/20260922-01/lp-branch/`
  (DERIVATION.tex blob `809d358`, claim.json blob `395dbc5`). Repair record
  `0369d30` (claim.json blob `aed8d5f` with `statement_as_repaired`; internal audit
  `lp-branch-adv/AUDIT.md` blob `82e1b87`). Read only with `git show`.
- Conventions (PROBLEM.tex): closed unit squares `Q_i = a_i + R_{theta_i} Q`, interiors
  pairwise disjoint, boundary contact allowed, `Q_i ⊆ [0,L]^2`. `V = 11689/2500`.
  `w(phi) = |cos phi| + |sin phi|`, `e1(th) = (cos th, sin th)`, `e2(th) = (-sin th, cos th)`.
- Numbering: DERIVATION.tex shares one counter across theorem/lemma/remark, so
  printed numbers differ from Team B's prose ("Theorem 6", "Theorem 5"); I cite LaTeX labels.
- Independence: all arguments below are my own derivations. My checkers
  (`xa_common.py`, `xa_sat.py`, `xa_hosting.py`, `xa_e1_chain.py`) import no Team B
  code. Team B *data* used as input: the 90 interval endpoints `J_k` (the object of
  claim (b)(ii)) and the rational packing `e1_rational_at_V.json`; both are verified by
  my own code, the O3 positions are rebuilt from scratch. For information only I also
  ran Team B's three checkers on scratch copies (all PASS, committed JSON bytes
  unchanged); that run is not used as evidence.

## Verdict summary

| # | Item | Verdict |
|---|---|---|
| 1 | (a) 8-branch SAT disjunction, threshold `tau` | SOUND |
| 2 | LP/Farkas machinery (`prop:lp`), residual box lemma (`lem:box`), enclosures (`lem:encl`), branch-covering soundness (`thm:cover`) | SOUND |
| 3 | Hosting obstruction (`thm:host`) | SOUND after Team B's repair (original proof had a real gap, confirmed exactly) |
| 4 | (b)(i) `chi(G_S) >= 10`, `|S| >= 45` | SOUND (any target `L0 >= 17/4`) |
| 5 | (b)(ii) `chi >= 15`, `|S| >= 105` on common-tilt boxes | SOUND; capacity `>= 14` on every `J_k` confirmed by independently constructed arrangements |
| 6 | (b)(iii) all 136 pairs near the axis | SOUND |
| 7 | `cor:support`(iv) E1 boxes | SOUND for E1's angle vector; GAP (wording) for "any rigid motion" in DERIVATION.tex |
| 8 | (c) chain leaf | SOUND with the fold-tilt `[0,45°]` repair |
| 9 | Scope / what is blocked | SOUND, removes nothing; two wording clarifications (per-leaf vs union support; "restatement" only for all 136 pairs) |

Overall: **SOUND with wording repairs**. No load-bearing objection remains open.
Exact domain removed from `P(V)`: none (it is an obstruction, not an exclusion).
Complement: unchanged, the whole of `P(V)`.

## 1. SAT disjunction (claim (a)) — SOUND

**Statement.** For angles `theta_i, theta_j`, centres `a_i, a_j`, `d = a_j - a_i`,
`Delta = theta_j - theta_i`, `tau = (1 + w(Delta))/2`,
`N = {e1(th_i), e2(th_i), e1(th_j), e2(th_j)}`:
`int Q_i ∩ int Q_j = ∅  <=>  ∃ n ∈ N, sigma = ±1 : sigma <n, d> >= tau`.

**Own proof.** Let `h_i(u) = max_{z ∈ R_{th_i}Q} <u,z> = (|<u,e1(th_i)>| + |<u,e2(th_i)>|)/2`,
`K = R_{th_i}Q + R_{th_j}Q`, `h_K = h_i + h_j`.

*Threshold.* For `n = e1(th_i)`: `h_i(n) = 1/2`, `h_j(n) = (|cos Delta| + |sin Delta|)/2`,
so `h_K(n) = tau`; the other three normals are identical up to the roles of `i, j`
and the swap `cos <-> sin`.

*(<=).* If `<n,d> >= h_i(n) + h_j(n)` (sign absorbed into `n`, `h` is even), then for
`z ∈ int Q_i`, `z + eps n ∈ Q_i` for small `eps > 0`, so `<n,z> < <n,a_i> + h_i(n)`;
likewise `<n,z'> > <n,a_j> - h_j(n) >= <n,a_i> + h_i(n)` for `z' ∈ int Q_j`. Disjoint.

*(=>).* `int Q_i`, `int Q_j` are disjoint nonempty open convex sets, so some `u ≠ 0`
separates them, and by continuity `max_{Q_i}<u,.> <= min_{Q_j}<u,.>`, i.e.
`g(u) := <u,d> - h_K(u) >= 0`. Reduction to an edge normal (different route from
Team B's interior-of-Minkowski-sum argument): `K` is a convex polygon (octagon, or
a square of side 2 when `Delta ≡ 0 mod pi/2`) whose outer edge normals are exactly
`±N` (the edge set of a Minkowski sum of polygons is the union of the edge sets).
Consecutive outer edge normals `n1, n2` make an angle `< pi`; on the closed cone
`{alpha n1 + beta n2 : alpha, beta >= 0}` the support function equals `<., v>` for
the common vertex `v`, hence `g` is linear there. Since these cones cover the plane,
`u = alpha n1 + beta n2` with `alpha + beta > 0` and `0 <= g(u) = alpha g(n1) + beta g(n2)`
forces `g(n) >= 0` for `n = n1` or `n2`, i.e. `<n,d> >= h_K(n) = tau` with `n ∈ ±N`.

*Degenerate cases.* Touching = equality in some branch (admitted, matching the
closed-square convention). `Delta ≡ 0 mod pi/2`: `w(Delta) = 1`, `tau = 1`, `±N` has
4 distinct vectors, labels collapse 8 -> 4; the proof above is unchanged. Change of
representative mod `pi/2` permutes `±N`. No branch is dropped anywhere in the proof.

*Non-redundancy (Delta ≢ 0).* The octagon has 8 edges of length 1. With `m` the
midpoint of the edge with outer normal `n`, `m` lies strictly inside the other seven
supporting half-planes, so `d = (1+eps) m` satisfies exactly the branch `n` for small
`eps > 0`; removing that branch would declare an interior-disjoint pair overlapping.

*Replay (sanity only, not the proof).* `xa_sat.py`: 9000 exact instances (random,
exactly touching, `1 ± 1e-6` perturbations, edge midpoints, 601 parallel pairs incl.
an accidental `t_i = t_j` draw) vs exact Sutherland–Hodgman clipping area:
0 mismatches, every touching instance has an equality branch, 899/899 midpoint
instances satisfy exactly one branch, hull edge counts 8 / 4 as predicted.

## 2. LP machinery — SOUND

- Containment `Q_i ⊆ [0,L]^2 <=> w_i/2 <= x_i, y_i <= L - w_i/2`: `h_i(e_x) = h_i(e_y) = w_i/2`.
- Monotonicity in `L`: only the upper wall rows contain `L`, with coefficient `+1`.
- Farkas for `A a >= b`, `a` free: infeasible iff `∃ y >= 0, A^T y = 0, b^T y > 0`. With the
  upper wall rows written `-x_i >= w_i/2 - V`, `b^T y > 0` is exactly
  `Σ mu tau + Σ lambda w/2 > V (Λ_x + Λ_y)`; I re-derived this sign bookkeeping.
- `lem:box` (residual form): for feasible `a`, `0 <= Σ_k y_k (row_k·a - b_k) = <R,m> + Σ_i <r_i, a_i - m> - y^T b`,
  and the wall rows give `|a_{i,c} - V/2| <= (V - w_i)/2 <= (V-1)/2`; the bound uses the
  weaker `(V-1)/2`, which is the safe direction. It needs the wall rows of every square
  that occurs in the leaf (stated). Enclosure directions: every `b_k` increases in `w`
  and `tau` (the upper-wall constant is `w/2 - V`), so lower enclosures of `w, tau` are the
  right ones; `|r_{i,c}|` needs upper enclosures. Correct as stated in `lem:encl`.
- `thm:cover`: box cover + branch cover + `lem:box` per leaf + `thm:sat` (every packing
  picks a satisfied branch per pair) gives the exclusion. Sound.

## 3. Hosting obstruction (`thm:host`) — SOUND after repair

*Gap in the producer proof (confirmed).* "Other squares at `P_1`" fails: in O2a,
`P_1 = (V/8, V/8)`, a square with `t = 2/5` has `w = 41/29`, `w/2 = 41/58 > V/8`
(`xa_hosting.py`, exact). *Repair (Team B's, verified):* put every square outside `G_S`
at `(V/2, V/2)`; `w <= sqrt2 < 14143/10000 <= V`, so it is contained at any angle, and
it is in no pair of `S`.

*Own proof of the repaired theorem.* Given a proper colouring `C_1..C_m` of `G_S`
and hosting points `P_r` for the class angles, the configuration `(a, V)` with
`a_i = P_r (i ∈ C_r)` satisfies all 68 wall rows and, for each pair of `S` (joining
different classes, hence interior-disjoint squares), some branch `beta*(i,j)` by
`thm:sat`. If a certificate existed, the sub-box `Theta_m ∋ theta*` has a leaf
`pi ⊆ beta*`, verified by `lem:box`, which says no `(a, theta)` with `theta ∈ Theta_m`
satisfies the leaf at `L = V` — contradicted by `(a, theta*)`.

*Hidden-assumption check (brief attack 2).* The class of certificates is exactly
`thm:cover`: dual weights on wall rows (W) and SAT branch rows (B) of pairs in `S`. That
is an explicit definition, not a hidden assumption. The model argument is stronger
than the format: no sound argument whose premises are only `theta ∈ Theta`,
containment of the squares, and interior-disjointness of the pairs in `S` can
exclude `theta*` (position case splits and nonlinear reasoning included), because
`(a, theta*)` satisfies all premises. Anything that uses non-overlap of pairs outside
`S` (area `17 <= L^2`, chord/line budgets, positional lemmas proved from all
squares) is outside the scope — Team B says so in its remark.

*Clarification (not an error).* The bound is on the **union** `S` of pairs whose
branches are enumerated on the sub-box containing `theta*`. Individual leaves can
have tiny support: the 5-chain leaf (4 pairs) is infeasible on `t ∈ [0,1/100]^5`.
Readers must not read "`>= 45` pairs" as a per-leaf bound.

## 4–6. Counting consequences (claim (b)) — SOUND

Graph fact: if `chi(G) = k`, in a `k`-colouring every two classes are joined by an
edge (else merge them), so `|E| >= C(k,2)` and `|V(G)| >= k`: 45, 105, 136.

- (i) O1: 9 closed cells of side `17/12` tile `[0,17/4]^2`; `(17/12)^2 = 289/144 > 2 >= w^2`,
  so each cell hosts any angle; distinct cells have disjoint interiors. Any `G_S` with
  `chi <= 9` is hosted, so `chi(G_S) >= 10`. Valid for every target `L0 >= 17/4`
  (containment in `[0,17/4]^2`), for every box, even a single angle vector.
- (ii) O3, independently rebuilt. For each of Team B's 90 intervals `J_k = [t_a, t_b]`
  (contiguous from 0, `(1 + t_max)^2 >= 2`, checked) I take `phi_L = 2 atan t_L`,
  `t_L` the midpoint (exact Pythagorean rotation). `sigma = max(w(D_a), w(D_b))`
  with `D = phi - phi_L`, exact rationals at the endpoints; valid because `D` is
  monotone in `phi`, `D_a <= 0 <= D_b`, `cos D >= |sin D|` at both ends (checked), and
  `w` is increasing in `|D|` on `[0, pi/4]`. Then for `phi, psi ∈ J_k` and
  `u ∈ {e1(phi_L), e2(phi_L)}`: `h_phi(u) + h_psi(u) = (w(phi-phi_L) + w(psi-phi_L))/2 <= sigma`.
  Rows `<e2(phi_L), p> = q` with row gaps `>= sigma` chosen by an exact DP on a
  481-point rational grid, points spaced `sigma` along each row inside
  `[W/2, V-W/2]^2`, `W = w(t_b)` (or `14143/10000` past `sqrt2 - 1`). Final check is
  direct and construction-independent: all points contained, every pair has
  `max(|<e1,Δp>|, |<e2,Δp>|) >= sigma`. Result: capacities `{14: 42, 15: 29, 16: 19}`,
  minimum 14 on every `J_k` (never below Team B's figure; 2 intervals higher).
  Hence `chi(G_S) >= 15` when all squares of `G_S` have representatives in one `J_k`;
  `-J_k` by the reflection `x -> V - x` (which maps tilt `phi` to `-phi`).
- (iii) O2a: `w(47/500) = 294791/252209 <= V/4` and `w` increases in `|t|`; 16 cells.
  O2b: `17/12 + 3s = V`, `s = 12221/11250`, `w(4529/100000) <= s < w(4530/100000)`; one
  universal cell plus 15 cells of width `>= s`. If `G_S ≠ K_17` then `chi(G_S) <= 16`
  (non-adjacent pair shares a colour, or `<= 16` vertices); with at most one large
  square, give its class the universal cell. So `G_S = K_17`, `S` = all 136 pairs.

Scope of (ii)/(iii) (repair confirmed): O2b and O3 use the whole `[0,V]^2`, so they
block exclusions with target `L0 >= V` only; O2a still works for `L0 >= 4 w(47/500)
≈ 4.675345`, which is `< U ≈ 4.675530`. Nothing is claimed for `L0 < V` otherwise.

## 7. E1 boxes (`cor:support`(iv)) — SOUND / wording GAP

For a box containing E1's angle vector (or its images under the 8 symmetries of the
container, `theta -> ±theta mod pi/2`, and index permutations) no sound certificate
of any kind exists, because E1 is an actual packing at `U < V`. **GAP:** DERIVATION.tex
says "any rigid motion or reflection of it". A rotation by a generic `psi` maps E1 out
of `[0,V]^2`; its angle vector `theta_E1 + psi` is not known to be realizable, and none
of O1–O3 covers it in general (E1 has 10 axis squares and 7 at 36.6°–39.8°), so that
part is unproved. **Repair:** restrict to the dihedral symmetries of the square and
relabellings. `claim.json` (both versions) does not contain the overclaim.

Negative control: my own exact check of `e1_rational_at_V.json` (blob `961547f`):
exact rotations, all vertices in `[0,V]^2` (min slack 7.48e-6), all 136 pairs satisfy a
branch (min margin 1.495e-5) and have exact clipping area 0; centres agree with the
archive E1 scaled by `V/U` to 4.9e-9. Nothing in the claim excludes it.

## 8. Chain leaf (claim (c)) — SOUND with the fold repair

Necessity: summing the four chain rows gives `<e1(phi), a_5 - a_1> >= 4`, and
`a_r ∈ [w/2, V - w/2]^2` gives `<e1, a_5 - a_1> <= (V - w) w` for `phi ∈ [0, pi/2]`.
Sufficiency: `a_r = (w/2, w/2) + ((r-1)/w)(1,1)` has chain rows equal to 1 and fits iff
`w + 4/w <= V`, i.e. `w^2 - V w + 4 <= 0`; the upper root `≈ 4.08 > sqrt2` is irrelevant,
so the condition is `w >= w* = (V - sqrt(V^2 - 16))/2`, i.e. `phi >= phi* ∈ (7.85613°, 7.85614°)`
for `phi ∈ [0°, 45°]` (exact bracket in `xa_e1_chain.py`). Exact witness at `t = 1/4`
re-checked (5 squares contained, interior-disjoint by clipping). The "`phi >= phi*`"
form needs `phi ∈ [0°, 45°]` (Team B's repair). Consistent with FC1 (7.45° < 7.856°:
a single leaf, not an exclusion).

Toy validation (A), own proof: for `n = e_k(theta_i)`, `|<n,d>| <= w_i (L - (w_i+w_j)/2) <= (L - 1/2 - w_i/2) w_i <= (L - 1/2)^2/2 = 49/50 < 1 <= tau` at `L = 19/10`.

## 9. Scope (brief attack 3)

Blocked relaxation: `R(Theta, S) = {theta ∈ Theta, all wall rows, one SAT branch per pair of S}`
at `L = V` (and, for (i), at `L = 17/4`). Blocked route: branch-covering Farkas
certificates on angle-only boxes whose enumerated pair set `S` has
`chi(G_S) <= 9` (anywhere), `<= 14` (common-tilt boxes), `<= 16` (near-axis boxes).
Reopening criteria listed by Team B: (1) proved branch-class reduction for `>= 3`
normal classes; (2) domains with proved positional restrictions; (3) an angle box
without common-tilt point and provably small hosting capacity plus matching
certificate. No overclaim: it removes nothing from `P(V)`. Wording: "full-support
certificate ... is an equivalent restatement" is exact only for `S` = all 136 pairs
plus all wall rows (`thm:sat` + `lem:cont`); for `45 <= |S| < 136` it is still a
relaxation. The capacities are those of verified arrangements (lower bounds), as
repaired.

## Replay

From this directory, `PYTHONDONTWRITEBYTECODE=1`, `/opt/homebrew/bin/python3`, each < 5 s:

    python3 xa_sat.py                                        # XA SAT CHECK PASS
    python3 xa_hosting.py inputs/obstruction_certificate.532630f.json   # min = 14 ; XA HOSTING CHECK PASS
    python3 xa_e1_chain.py inputs/e1_rational_at_V.532630f.json ../../../../../archive/legacy_workspace/candidate_data.json
                                                             # XA E1/CHAIN/TOY CHECK PASS

`inputs/` holds byte copies from `git show 532630f:...` (git blob ids `33a8bcf`, `961547f`
match the tree). `xa_hosting.py` rewrites `xa_o3_summary.json` deterministically
(sha256 `582504e7...`).
