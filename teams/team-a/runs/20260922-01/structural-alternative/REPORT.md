# Claim or experiment — structural-alternative (family A-STRUCT)

- Claim ID / approach family: TEAM-A-R01-STRUCT / A-STRUCT (independent structural invariant)
- Producer and immutable base commit: Team A worker `structural-alternative`, baseline `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`
- Status: candidate (proof written in `STRUCT.md`; exact tests in progress — see log)
- Exact domain and quantifiers: fifteen-core class, i.e. the hypotheses of `cor:packing` of
  `archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`
  at `V = 11689/2500`, `s = 3937/4000`, `delta = 1/64`: seventeen unit squares with pairwise disjoint
  interiors (boundary contact allowed) inside `[0,V]^2`, fifteen of them ("near-axis squares") with
  unsigned tilt `t <= 1/64` rad; coordinates transposed so that the missing row `lambda == r` is constant
  (`thm:tokens`). `d = V-4s = 3693/5000`, `gamma = V-4 = 1689/2500`, `I = (d,s)`, `C_k = (ks+d,(k+1)s)`,
  `B = U_i (i+gamma, i+1)`. Chords are open; generic phases exclude every phase at which a probe equals a
  core endpoint. Constants introduced here (all exact rationals):
  `iota := (1-s)/2 = 63/8000` (wall inset), `sigma_0 := 1 - d/64 = 316307/320000` (minimal centre
  separation of two near-axis squares in one row), `delta_0 := sigma_0 - s = 1347/320000 > 0`.

## Exact statement (stated before any computation)

**Lemma W (full-square insets).** Under the hypotheses above, for every near-axis square `S` with
centre `(c_x,c_y)`, width `w = cos t + sin t >= 1` and open core `(p,p+s) x (q,q+s)`, `p = c_x - s/2`,
`q = c_y - s/2`:

- (W1, walls) `p >= (w-s)/2 >= iota` and `p + s <= V - (w-s)/2 <= V - iota`; the same for `q`.
- (W2, same-row / same-column separation) if `S, S'` are two near-axis squares with `|q - q'| <= d`
  (in particular two cores of the same row, or the three row-`r` cores), then `|p - p'| >= sigma_0`;
  if `|p - p'| <= d` then `|q - q'| >= sigma_0`.
- (W3, full rows) for every full row `l != r` and column `k`, the core left coordinate satisfies
  `ks + iota + k*delta_0 <= p_{k,l} <= ks + d - iota - (3-k)*delta_0`; hence that core contains the
  vertical strip `G_k x (q,q+s)` with `G_k := (ks + d - iota - (3-k)delta_0, (k+1)s + iota + k*delta_0)`,
  a strictly larger set than `C_k`.
- (W4, exceptional row) the three row-`r` cores, ordered `p^(1) < p^(2) < p^(3)`, satisfy
  `p^(1) >= iota`, `p^(i+1) - p^(i) >= sigma_0`, `p^(3) + s <= V - iota`; their probe indices satisfy
  `k_1(a) < k_2(a) < k_3(a)` and `{k_1,k_2,k_3,kappa}(a) = {0,1,2,3}` at every generic phase `a`.
- (W5, vertical analogue) for full rows the bottoms `q_{k,l}` satisfy the same chained wall bounds
  along columns through consecutive full rows; in particular every core of a full row `l != r` contains
  the horizontal strip `(p,p+s) x G'_l` with `G'_l` given in `STRUCT.md`, strictly larger than `C_l`.

**Theorem X (extended full lines).** Let `X_4` be the set of `x in (0,V)` such that, by W3–W4 alone
(i.e. as a function of `r` and of the step function `kappa`), the vertical line `{x} x R` is
guaranteed to meet the open cores of the three full-row column cores and of at least one row-`r` core;
let `X_3 := U_k G_k` (three full-row cores guaranteed); `Y_4 := U_{l != r} G'_l`. Then for the two
remaining squares `Q_1, Q_2`: for every `x in X_4` each open vertical chord of `Q_j` lies in one closed
window `[m, m+gamma]`, `m in {0,..,4}`, and the two chord lengths sum to at most `gamma`; for every
`x in X_3` they sum to at most `1+gamma`; for every `y in Y_4` the horizontal chords lie in one window
and sum to at most `gamma`. Consequently the fat intervals `A_j` (vertical chords `> gamma`, length
`f_j = w_j - gamma(w_j^2-1)`) avoid `X_4`, and `A'_j` (horizontal) avoid `Y_4`. `X_4` strictly contains
the classical full set `{a + ks : a in I generic, k != kappa(a)}`, and `Y_4` strictly contains
`U_{l != r} C_l`.

**Proposition G (no gap hiding, with margin).** For every `kappa` and every gap `[ks, ks+d]`,
`k in {1,2,3}`, the set `X_4` contains `(ks, ks+iota)` or `(ks+d-iota, ks+d)`. Hence every component of
`(0,V) \ X_4` contained in a gap has length `<= d - iota`, and no fat interval `A_j` (length
`f_j >= sqrt2 - gamma > d`) fits in it: the margin is `f_j - (d - iota) >= iota + eps > 63/8000`, versus
`eps = sqrt2 - gamma - d = 1.36e-5` for the classical relaxation `R`.

Direction of every implication: actual packing in the class  =>  Lemma W  =>  Theorem X / Prop G.
Nothing here is a packing or excludes the class; these are necessary conditions.

## Proof or certified construction

See `STRUCT.md` (complete proof of W1–W5, X, G). Ingredients: containment of the full square in
`[0,V]^2`; the separating-axis theorem for two unit squares of tilts `<= 1/64` (only the near-horizontal
normal can separate two squares whose centres differ vertically by at most `d`, giving
`|Delta x| >= (1 - d sin t)/cos t >= 1 - d/64`); the chord `>= 1` on every line through an open core;
`lem:gaps` with `E subset [0,V]` (audited repair). The token structure and `kappa` monotonicity are used
as audited inputs (TKPG), nothing from TA1/SC1/R is needed.

## Reproduction

- `/opt/homebrew/bin/python3 struct_lemma.py` → `struct_tests.json` (exact tests of Theorem X / Prop G
  against thm:negative single square, PAIR-WITNESS, N1, the `s'` witness; all `Fraction`).
- `/opt/homebrew/bin/python3 e1_control.py` → `e1_control.json` (E1 negative control: tilt multiset,
  W1/W2 as statements about arbitrary pairs of near-axis squares).
Expected outputs are recorded below once produced.

## Adversarial checks

To be filled: vulnerable steps are (i) the SAT step of W2 (sign/normal bookkeeping), (ii) the claim that
the probe-index order equals the spatial order of the row-`r` cores, (iii) the case analysis of Prop G
over all nondecreasing `kappa`, (iv) generic-phase/closure conventions when passing from "contains every
generic probe" to interval containment.

## Coverage gained and exact remaining gap

To be filled after the tests.

## Log
- [start] read rules, briefs, TOKEN_STRUCTURE.tex, SAME_CELL.tex, family-C and xaudit-C reports,
  master r2 audit (PAIR-WITNESS), E1 data layout. Stated Lemma W / Theorem X / Prop G above before any
  computation.
