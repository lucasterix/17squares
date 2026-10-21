# Brief — adversary-struct (non-author adversary of TEAM-A-R01-STRUCT)

Object: `teams/team-a/runs/20260922-01/structural-alternative/` at producer
commit `70ac1e45082a32f0c9485edf8f0bd673492f723f` (`STRUCT.md`, `REPORT.md`,
`claim.json`, `struct_lemma.py` -> `struct_tests.json`, `e1_control.py`,
`explore_pair*.py`). Read with `git show 70ac1e4:<path>` or from the worktree
(identical). Do not import `struct_lemma.py`; you may read and run it on a copy
for information and must say so. The author was interrupted before finishing
`REPORT.md`; its own list of vulnerable steps is `STRUCT.md` section 6.

Claimed statements (fifteen-core class at `V = 11689/2500`, `s = 3937/4000`,
tilts `<= 1/64` rad, missing row `r` constant; open cores, open chords, generic
phases): Lemma W1 (wall insets `iota = (1-s)/2`), W2 (same-row separation
`sigma_0 = 1 - d/64` via the separating axis), W3 (shrunken full-row core
ranges), W4 (ordered row-`r` cores with probe indices complementary to
`kappa`, closure bounds `L_i, U_i`), W5 (vertical analogue through consecutive
full rows); Theorem X (extended full sets `X_4`, `X_3`, `Y_4`; windowed and
budgeted chords of the two remaining squares); Corollary K (`kappa` never skips
a value; consecutive jumps `>= delta_0` apart); Proposition G (no fat interval
hides in a gap, margin `> iota`). Exact tests: every known relaxation witness
violates Theorem X.

## Attack list (verdict each: SOUND / GAP with exact repair / REFUTED with exact counterexample / UNVERIFIED)

1. W2: re-derive the separating-axis step for two unit squares with tilts
   `<= 1/64`; case (a) uses `|Delta_x| <= V - 1` from both centres in
   `[1/2, V - 1/2]` — is `1/2` the right inset for a tilted square (width `w >= 1`)?
   Case (b): `1 <= |Delta_x| cos t + |Delta_y| sin t` — check the sign/normal
   bookkeeping and that the normal belongs to the square with tilt `t <= 1/64`
   (which square owns the separating normal?). Check `sigma_0` is rounded in the
   safe direction (`(1 - d sin(1/64))/cos(1/64) > 1 - d/64`?).
2. W1: `p >= (w - s)/2 >= iota` needs the core centred at the square's centre
   and `w >= 1`; check both.
3. W3/W5: the chaining `p_k >= iota + k sigma_0` needs the cores of a full row
   ordered by column with pairwise `|Delta q| <= d`; verify from `cor:packing`
   (bottoms in `[ls, ls+d]`); check `G_k` nonempty and strictly larger than
   `C_k`; for W5 check the chain is broken correctly at row `r` and at walls.
4. W4(i): "probe order equals spatial order" — prove or refute: disjoint
   ordered open `s`-intervals containing distinct probes `a + ks` of one generic
   phase have increasing indices. W4(ii): the closure step passes strict
   inequalities to the sup/inf over generic phases (dense in `I`); check
   `m_i`, `M_i` definitions and the recursion for `L_i`, `U_i`.
5. Theorem X (1): on `x in X_4` four near-axis squares have open chords
   `>= 1` at `x` (a line through an OPEN core: chord `>= 1` — from the chord
   profile, `s <= ell(1/64)`), then `lem:gaps` with `E subset [0, V]`; check the
   two remaining squares' chords are open and their relative interiors miss
   the four chords (disjoint interiors). (3) for `Y_4`. (5) strictness claims.
6. Corollary K: the pinning `p^(i) = (i-1)s + a*` at a jump — re-derive from
   W4(ii); does a jump of two force `p^(k+2) - p^(k+1) = s`? Check all patterns.
7. Proposition G: verify the case list for `k = 1, 2, 3` against ALL
   nondecreasing `kappa` (constant patterns and switches at arbitrary `a*`),
   independently of the code's recursion; confirm the margin statement
   `f_j - (d - iota) > iota` and the wall-gap remark.
8. Replay all exact tests with your own Fraction code: `thm:negative` square,
   PAIR-WITNESS both squares, N1, the `s'` witness (at scale `s'`); confirm the
   margins (2.9e-3 to 7.9e-3) and the certificate lines (which cores are
   guaranteed at the displayed `x`).
9. Counterexample attempts: construct two near-axis squares violating W2;
   a full row violating W3; a `kappa` with a skipped value realizable by three
   disjoint `s`-cores (Corollary K says impossible); a configuration where a
   fat interval hides in a gap despite Prop G.
10. E1 control: outside the class (10 near-axis squares); W1/W2 as class-free
    statements must hold on E1's near-axis pairs.
11. State exactly what Theorem X adds beyond TA1 + SC1 + `R` and what it does
    not exclude (the author says: nothing by itself).

Deliverables (this directory only): `AUDIT.md` (verdict table), own checkers
`.py` + `.json`, `REPORT.md`. Final reply: the structured object requested.
