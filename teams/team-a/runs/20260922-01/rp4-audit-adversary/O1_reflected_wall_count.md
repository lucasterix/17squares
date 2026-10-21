# O1 — reflected wall count: thm:main's hypotheses already exclude FOUR type-T squares

Auditor: `rp4-audit-adversary`, round 20260922-01. Object: `thm:main` / `thm:four` of
`research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` @ `c91f22d4`.
Status: candidate (PROVED below by the auditor; exact row certificates
COMPUTED_RIGOROUS in `reflected_wall_count_certificate.json`; needs a non-author
adversary before promotion). Nothing here weakens thm:four; it shows the same
mechanism proves more with fewer hypotheses.

## Statement

Notation as in the producer's file: `V = 11689/2500`, `w(t) = cos t + sin t`,
`ell_H(w) = w - H(w^2-1)`, `e_H(w) = 1 - w + H(w^2-1)/2`, `R = V - 4H`,
`P_k^- = 1 + (2k-1)b/2`, `P_k^+ = V - 1 - (7-2k)b/2` (k = 1,2,3),
`L_1 = V-1+E-3S`, `L_2 = V-1-5b/2-Z-S`, `U_1 = S`, `U_2 = 1+5b/2+Z-3S`.

**Theorem O1.** Let `0 <= delta < beta <= pi/4` and let `H, a, b, S, Z > 0`, `E >= 0`
satisfy the hypotheses (eq:bounds1)-(eq:zonecond) of thm:main. Suppose in addition
```
        max(L_1, L_2)  <  (V - 3S)/2 .                              (O1-extra)
```
Then no packing of seventeen unit squares into a container of side `L <= V` has all
tilts at most `beta` and at most FOUR tilts greater than `delta`.

Conventions: closed squares, pairwise disjoint interiors, boundary contact allowed,
chords are open interior chords, type A = tilt `<= delta`, type T = `delta < tilt <= beta`.

## Proof

Enlarge the container to `[0,V]^2`. Since at most four squares are type T, at least
thirteen are type A.

*Step 1 (chain and pins).* By lem:chain there is a five-chain (in some coordinate
direction, called the first coordinate). As in thm:four's proof, `2+a+2b > V` forces
its three interior members to be type T, whatever the types of its endpoints, and
their centres obey (eq:pins): `P_k^- <= p_{k+1} <= P_k^+` (`k = 1,2,3`), because the two
end contributions `(w+1/w)/2` are at least 1 and each interior box side is at least `b`.

*Step 2 (phase).* Put `W' = (max(L_1,L_2), min(U_1, U_2, (V-3S)/2))`. By (eq:covercond),
(eq:zonecond) and (O1-extra) it is a nonempty open interval. Choose `c` in `W'` so
that no endpoint of any type-A interval `K_H` lies on `c + S Z` (finitely many
exclusions). Put `q_j = c + jS`, `j = 0,...,3`. As in thm:main, (eq:phase3) holds, hence
(eq:pinnear3): `|q_k - p_{k+1}| < Z` for `k = 1,2,3`, so each pinned square has an open
chord `> R` on `q_k` (lem:chord and `Z <= ell_R(w(beta))/2`, `ell_R` decreasing).

*Step 3 (coverage and single-grid capacities).* Every type-A interval
`K_H = (alpha, alpha+l)` has `l >= S`, `0 <= alpha <= V-1+E`; with `c < S` and
`c + 3S > V-1+E` it contains some `q_j`, `0 <= j <= 3` (thm:main's covering argument).
Let `n_j` be the number of type-A intervals containing `q_j`. Then
`sum_j n_j >= 13`. Capacities: `n_0 <= 4` (`5H > V`), and `n_k <= 3` for `k = 1,2,3`
(`4H + R = V` and the pinned chord is strictly longer than `R`).

*Step 4 (the reflected pinned square).* Reflect the packing in the line
`x = V/2`. It is a packing in `[0,V]^2` with the same unsigned tilts, and the
reflected chain (same five squares, reversed order) is a five-chain with the same
three interior squares; the reflected centre of the original position-2 square is
`V - p_2`, and since `p_2 in [P_1^-, P_1^+]`, `V - p_2 in [V - P_1^+, V - P_1^-] = [P_3^-, P_3^+]`.
By (eq:pinnear3) with `k = 3` applied to the reflected packing with the same `c`,
`|q_3 - (V - p_2)| < Z`, i.e. `|(V - q_3) - p_2| < Z`. Hence in the ORIGINAL packing the
square at position 2 has an open chord `> R` on the line `x = V - q_3`. Consequently
at most three type-A squares have a chord `>= H` on `x = V - q_3` (else `4H + R < ` total
`<= V = 4H + R`).

*Step 5 (every A on `q_0` is also on `V - q_3`).* Let `K_H = (alpha, alpha + l)` be a
type-A interval containing `q_0`, so `alpha < q_0 = c`. Its right endpoint is
`p + ell_H(w)/2 >= (w + ell_H(w))/2 = 1 - e_H(w) >= 1 - E` (container: `p >= w/2`;
`e_H(w) <= E` on `[1, w(delta)]` by convexity and (eq:bounds2)). Now
```
   q_0 = c  <  V - c - 3S = V - q_3          (because 2c + 3S < V, from c < (V-3S)/2)
   V - q_3 = V - c - 3S  <  1 - E             (because c > L_1 = V - 1 + E - 3S).
```
So `alpha < q_0 < V - q_3 < 1 - E <= alpha + l`: the point `V - q_3` lies in the open
interval `K_H`, and the square has a chord `>= H` on `x = V - q_3` (lem:chord).

*Step 6 (count).* By Steps 4-5, `n_0 <= 3`. Therefore
`13 <= n_0 + n_1 + n_2 + n_3 <= 3 + 3 + 3 + 3 = 12`, a contradiction. QED

## What was and was not used

Used: (eq:bounds1)-(eq:zonecond) of thm:main, (O1-extra), lem:chain, lem:chord,
reflection symmetry of the SAME chain. Not used: T-visibility `S <= ell_R(w(beta))`,
`Z_H`-pins, uniqueness of the extra square, `sqrt2`-width of `Q*`, any genericity
for the reflected lattice (Step 5 is a direct containment).

## Certified rows (exact rational arithmetic, `reflected_wall_count_certificate.py`)

All twelve C rows satisfy (O1-extra) together with thm:main's window: C1 (1/64 rad,
8.28), C2 (0.5, 8.28), C3 (2, 8.27), C4 (3, 8.24), C5 (4, 8.21), C6 (4.4, 8.20),
C7 (4.5, 8.14), C8 (4.6, 7.99), C9 (4.7, 7.85), C10 (4.8, 7.73), C11 (4.9, 7.60),
C12 (5, 7.46) (degrees unless marked). So, at `L <= V`, "at most four tilts above
delta and all tilts at most beta" is excluded on each of these twelve domains.
Compared with thm:four's table this gains, for four T squares: (4.4, 8.20) vs F10
(4.4, 8.04); (4.5, 8.14) vs F11 (4.5, 8.01); (4.6, 7.99) vs F12 (4.6, 7.97);
(4.7, 7.85) vs F13 (4.7, 7.76); and the new rows (4.8, 7.73), (4.9, 7.60), (5, 7.46)
which thm:four's table does not reach. Corollary: at `L <= V`, if all tilts are at most
`7.46 deg` then at least FIVE tilts exceed `5 deg`; if all tilts are at most `8.14 deg`
then at least five exceed `4.5 deg`.

Every F row also satisfies `2c_+ + 3S < V`, so inside thm:four's own windows the Q*
step is redundant (the contradiction `n_0 <= 3` already arrives at Step 6).

## Negative control

E1 has seven tilts near 40 degrees (`e1_control.json`), so it lies in none of these
domains. The unrestricted lower bound 4.5625 is unchanged: every statement here is a
restricted-angle exclusion at `L <= V`.

## Remaining gap and what m = 5 would need

With five T squares (twelve A's) the two-grid capacities `(3,3,3,3)` are exactly
saturated, and the abstraction admits: both grids saturated, one extra T on
`q_0` (and `V-q_3`), the other on `q_3` (and `V-q_0`) — see REPORT.md (a). Closing
`m = 5` needs information beyond these eight lines (e.g. the second coordinate).
