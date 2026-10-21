# Independent derivation of the RP3/RP4 mechanism (rp4-audit-analytic)

Producer: `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`,
commit c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6
(sha256 0bb38b66d42f28b9d2129b76dd46820f8cd141c38849f674a14bc0bca3266c02).
Everything below was derived by me from `PROBLEM.tex` and the accepted FC1
(`archive/.../r2_20260922/family-D/FIVE_CHAIN.tex`, with repair D1
`w(t) = |cos t| + |sin t|`). No producer script was run or imported.

Conventions. Squares are closed unit squares `Q_i = a_i + R_theta Q`,
interiors pairwise disjoint, `Q_i` in `[0,L]^2`, boundary contact allowed.
Since `R_{theta+pi/2} Q = R_theta Q`, every rotation has a representative
`theta' in (-pi/4, pi/4]`; the unsigned tilt is `t = |theta'| in [0, pi/4]`.
`w(t) = cos t + sin t = |cos theta| + |sin theta|` is the x- and y-extent of the
square; `w` is increasing on `[0, pi/4]`, `w(0) = 1`, `w(pi/4) = sqrt 2`.
`V = 11689/2500`. A "chord" of a line in a square is the open segment
`line ∩ int(Q)`; chords of distinct squares on one line are pairwise disjoint
open segments (interiors disjoint), each contained in the segment of the line
inside `[0,V]^2`, whose length is at most `V`.

## D1. Inscribed box and five-chain (= FC1, re-derived)

`c + v in Q_i` iff `|n.v| <= 1/2` and `|n_perp.v| <= 1/2`, `n = (cos theta, sin theta)`.
For `v = (±h/2, ±h/2)`, `|n.v| <= (h/2)(|cos theta|+|sin theta|) = 1/2` when
`h = 1/w(t)`. So the closed axis box `B_i` of side `h_i = 1/w(t_i)` centred at
the centre `c_i` lies in `Q_i`; interiors of the `B_i` are pairwise disjoint.
Two open axis boxes meet iff both coordinate projections meet, hence for each
pair: open x-projections disjoint OR open y-projections disjoint.

Interval graph `G` on the open x-projections: greedy colouring by left
endpoints uses at most `omega(G)` colours (all earlier neighbours of an
interval contain points just right of its left endpoint, so they form a
clique with it). A clique is pairwise x-overlapping hence pairwise
y-separated (a y-chain); a colour class is an x-chain. `17 > 4*4` forces a
clique of size `>= 5` or a colour class of size `>= 5`; subsets of chains are
chains. So some coordinate direction (call it the first coordinate) carries
five squares with pairwise disjoint open box projections, ordered
`p_1 < ... < p_5`. Disjoint ordered open intervals give
`p_{j+1} - p_j >= (h_j + h_{j+1})/2`; container: `p_1 >= w_1/2`,
`p_5 <= L - w_5/2 <= V - w_5/2`. Summing:
`V >= L >= (w_1+h_1)/2 + h_2 + h_3 + h_4 + (w_5+h_5)/2`, and
`(w + 1/w)/2 >= 1` (AM-GM). Signed rotations play no role (only `t` enters).

## D2. Types and the interior of the chain (Items 1, 10)

A: `t <= delta`, T: `delta < t <= beta`. For every square `h >= 1/w(beta) >= b`;
for an A square `h >= 1/w(delta) >= a`. If some interior chain member were A,
then `L >= 1 + 1 + a + b + b = 2 + a + 2b > V >= L`: contradiction. So the
three interior members are T. This needs no comparison of `a` and `b`
(the hypothesis `a >= b` is never used; contrast the FF1 gap `sigma >= bmin`,
which arose from bounding a chain with TWO interior A's by `sigma + 2 bmin`;
here one interior A already suffices). Endpoints are unrestricted (A or T).

Pins (no endpoint-type assumption): `p_2 >= (w_1+h_1)/2 + h_2/2 >= 1 + b/2`,
`p_3 >= p_2 + (h_2+h_3)/2 >= 1 + 3b/2`, `p_4 >= 1 + 5b/2`; from the other
end `p_4 <= V - 1 - b/2`, `p_3 <= V - 1 - 3b/2`, `p_2 <= V - 1 - 5b/2`.
With `P_k^- = 1 + (2k-1)b/2`, `P_k^+ = V - 1 - (7-2k)b/2`: `P_k^- <= p_{k+1} <= P_k^+`.
(Only `h >= b` for the three interior squares and end cost `>= 1` are used.)

## D3. Chord profile of a vertical line in a square of tilt t (Item 2)

Centre at the origin, `c = cos t`, `q = sin t`, `0 < t <= pi/4`. Vertices
`R_t(±1/2, ±1/2)`: leftmost `(-(c+q)/2, (c-q)/2)`, top `((c-q)/2, (c+q)/2)`,
rightmost `((c+q)/2, (q-c)/2)`, bottom `(-(c-q)/2, -(c+q)/2)`.
Line `x = u`:
* `|u| <= (c-q)/2`: the line crosses the two edges of direction `(c, q)`
  (normal `(-q, c)`, separation 1): chord `= 1/|(0,1).(-q,c)| = 1/c`.
* `(c-q)/2 <= u < (c+q)/2 = w/2`: the line cuts the right tip; with
  `d = w/2 - u`, the lower edge (slope `tan t`) and the upper edge (slope
  `-cot t`) give chord `= d (tan t + cot t) = d/(cq) = (w/2 - u)/(sin t cos t)`.
  Continuity at `u = (c-q)/2`: `q/(cq) = 1/c`.
The profile is even in `u`; for a negative signed tilt the square is the
mirror image, same profile; the y-direction profile is identical by the
square's symmetry. At `t = 0` the chord is `1` for `|u| < 1/2` and `0` at
`|u| = 1/2` (a supporting edge line meets no interior: Correction 9).

Superlevel set. For `0 < H <= 1`: on the plateau `1/c >= 1 >= H`. On the tail,
`(w/2-u)/(cq) >= H` iff `u <= w/2 - Hcq`, and `w/2 - Hcq - (c-q)/2 = q(1 - Hc) >= 0`,
so the threshold lies in the tail. Hence chord `>= H` iff `|u| <= w/2 - Hcq`
(and `|u| < w/2`). With `2cq = 2 sin t cos t = w^2 - 1`:
half-length `(w - H(w^2-1))/2 = ell_H(w)/2`, `ell_H(w) = w - H(w^2-1)`.
For `0 < R < 1` the same computation gives chord `> R` (strict) iff
`|u| < ell_R(w)/2`. At `t = 0`: `ell_H(1) = ell_R(1) = 1`, open interval
`(p-1/2, p+1/2)`, chord exactly 1. So the OPEN interval
`K_H = (p - ell_H/2, p + ell_H/2)` has chord `>= H` at every point, and every
point of `K_R` has chord `> R`.

Endpoints. `w/2 <= p <= V - w/2`; `0 < ell_H(w) <= w` (`H(w^2-1) >= 0` and
`w - (w^2-1) = 1 + w - w^2 > 0` on `[1, sqrt2]`), so `K_H` in `[0,V]`, and
`p - ell_H/2 <= V - (w + ell_H)/2 = V - 1 + e_H(w)`, `e_H(w) = 1 - w + (H/2)(w^2-1)`.

## D4. Monotonicity and convexity (Items 7, 8)

`ell_H'(w) = 1 - 2Hw <= 1 - 2H < 0` for `w >= 1` iff `H > 1/2`.
`H > V/5 > 0.93`; `R = V - 4H >= V - 4 = 0.6756 > 1/2`. Also `R < V/5 < 1`,
`R < H` iff `V < 5H`. So `ell_H`, `ell_R` strictly decrease on `[1, sqrt2]`:
for A squares `ell_H(w(t)) >= ell_H(w(delta)) >= S`; for all squares
`ell_H(w(t)) >= ell_H(w(beta)) >= 2 Z_H` and `ell_R(w(t)) >= ell_R(w(beta)) >= max(S, 2 Z_R)`.
`e_H'' = H > 0`, `e_R'' = R > 0`: convex; on `[1, w(delta)]` the max of `e_H`
is `max(e_H(1), e_H(w(delta))) = max(0, e_H(w(delta)))`. On `(w(delta), w(beta)]`
the sup of `e_R` is `<= max(e_R(w(delta)), e_R(w(beta)))`, and
`e_R(w) - e_H(w) = (R - H)(w^2 - 1)/2 <= 0`, so `e_R(w(delta)) <= e_H(w(delta)) <= E`.
Hence every A interval `K_H` and every T interval `K_R` has left endpoint in
`[0, V - 1 + E]`. (The proof text uses this without writing the one-line
comparison `e_R(w(delta)) <= e_H(w(delta))`; see Item 8.)

## D5. Lattice coverage (Item 3)

Let `K = (alpha, alpha + ell)` with `ell >= S`, `0 <= alpha <= V - 1 + E`,
`alpha` not in `c + S Z`, and `V - 1 + E - 3S < c < S`. Let `m` be the least
lattice point `> alpha`; the previous lattice point is `< alpha` (not `= alpha`),
so `m - alpha < S <= ell` and `m in K`. Write `m = q_{j0} = c + j0 S`.
`j0 >= 0` because `q_{-1} = c - S < 0 <= alpha < m`. `j0 <= 3` because
`q_{j0-1} <= alpha <= V - 1 + E < c + 3S = q_3` forces `j0 - 1 < 3`.
So some `q_j`, `0 <= j <= 3`, lies in `K`. Only the left endpoint's genericity
is used; the producer excludes both endpoints, which is more than enough.
For the reflected packing the same statement is applied to the reflected
intervals `V - K` with the same `c`; in original coordinates this is the
lattice `V - c + S Z`, hence the two genericity conditions. Both exclude only
finitely many `c` in the open window `W`, so a common generic `c` exists.

## D6. Pinned chords (Item 4)

For `k = 1, 2, 3` and every `p_{k+1} in [P_k^-, P_k^+]`:
`q_k - p_{k+1} <= q_k - P_k^-  < Z_k` iff `c < P_k^- + Z_k - kS`, and
`p_{k+1} - q_k <= P_k^+ - q_k < Z_k` iff `c > P_k^+ - Z_k - kS`. Both strict,
so `|q_k - p_{k+1}| < Z_k`. With `Z_1 = Z_2 = Z_H <= ell_H(w(t))/2` the chords
of the pinned squares on `q_1, q_2` are `>= H`; with `Z_3 = Z_R <= ell_R(w(t))/2`
the chord on `q_3` is `> R`. Since `H > R` all three are `> R`.
`W = (c_-, c_+)` in eq:phase4 is exactly the conjunction of `c > V-1+E-3S`,
`c < S`, and these six inequalities.

## D7. Capacities with multiplicities (Item 5)

On line `q_j` let `n_j` = number of A squares whose `K_H` contains `q_j`
(each has a chord `>= H` there). All chords on the line are disjoint open
segments in a segment of length `<= V`. `n_j H <= V < 5H` gives `n_j <= 4`.
If one further square has a chord `> R` on `q_j`: `n_j H + R < V = 4H + R`,
so `n_j < 4`, `n_j <= 3`. If in addition a pinned chord `>= H` is present:
`(n_j + 1) H + R < V` gives `n_j <= 2`. With 13 A squares each met by at least
one line, `sum_j n_j >= 13` (multiple hits only increase the sum; nothing is
assumed about their absence). Caps `(4,3,3,3)` sum to 13, so any single extra
`> R` chord of `Q*` on `q_0` (cap 3), `q_1` or `q_2` (cap 2) gives `sum <= 12`:
contradiction. `Q*`'s `K_R` (length `>= S`) contains some `q_j` by D5, so
`Q*` has a chord `> R` on `q_3`. (On `q_3`: `3H + 2R = 2V - 5H <= V`; no
contradiction from `q_3` alone, which is why the reflection is needed.)
With exactly three T's: 14 A squares, `14 <= 13`, contradiction directly.

## D8. Reflection (Item 6, 11)

Reflect the whole packing in `x = V/2` (`x -> V - x`). It is again a packing
in `[0,V]^2` with the same unsigned tilts (signed tilts change sign), the same
types, and the same five squares form a five-chain with reversed order,
`p'_j = V - p_{6-j}`. Its interior members are the same three squares, so
D2 applied to the reflected chain gives `p'_{k+1} in [P_k^-, P_k^+]`
(consistently `V - P_{4-k}^± = P_k^∓`). `Q*` is still the unique fourth T.
D5-D7 with the same `c` (generic for `V - c + S Z`) give: `Q*` has a chord
`> R` on the reflected line `x' = q_3`, i.e. on the original line `x = V - q_3`.
Together with D7 in the original grid, the open x-projection of `Q*`
(length `w(t*) <= sqrt 2`) contains `q_3` and `V - q_3`. But
`q_3 = c + 3S > V - 1 + E >= V - 1`, so `q_3 - (V - q_3) = 2 q_3 - V > V - 2 = 2.6756 > sqrt 2`.
Contradiction. No new chain and no new choice of `Q*` is made after reflection.

## D9. What is implied (Item 9)

`c > c_- >= V - 1 + E - 3S >= V - 4 > 0` (using `S <= 1`, `E >= 0`): `q_0 > 0`.
`q_3 = c + 3S < 4S <= 4 < V`. Neither is load-bearing: the coverage argument
only produces a `q_j` inside some `K` in `[0,V]`; lines outside the container
meet nothing and are harmless in the length count. `c < S` IS load-bearing
(`q_{-1} < 0`) and is part of `W`.

## D10. Hypotheses actually used in thm:four (Item 13)

Used: `H <= 1`; `5H > V`; `R = V - 4H`; `a <= 1/w(delta)`; `b <= 1/w(beta)`;
`2 + a + 2b > V`; `S > 0`; `S <= ell_H(w(delta))`; `S <= ell_R(w(beta))`;
`Z_H <= ell_H(w(beta))/2`; `Z_R <= ell_R(w(beta))/2`;
`E >= max(0, e_H(w(delta)), e_R(w(beta)))`; `W` nonempty; `9/2 < V < 5`
(for `R > 1/2`, `R < 1`, `V - 2 > sqrt2`); `0 <= delta < beta <= pi/4`.
Listed but unused: `a >= b`; `S <= 1` (only makes the harmless `q_0 > 0`,
`q_3 < V` true). Used but unlisted: none beyond one-line consequences of the
listed ones (`e_R(w(delta)) <= e_H(w(delta))` from `R < H`; `w` increasing).
