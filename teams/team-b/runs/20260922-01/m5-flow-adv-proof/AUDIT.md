# AUDIT — TEAM-B-R01-M5 (M5..M12), analytic lens

Auditor: Team B internal adversary `m5-flow-adv-proof` (did not author the candidate).
Date: 2026-09-23. Objects at HEAD `cca7218` (m5-flow files unchanged since `fe55849`;
sha256 prefix of committed bytes: M5_THEOREM.tex b2496e258c694a6e, certify_m6.py
ff79ec5f96384cff, certify_dense2.py aeb2bf51f50c9e4a, check_obstruction_m10.py
e6b16ec4dc85521c, claim.json 5383c1ae12cc4180). Dependency: CHORD_CORE_THEOREM.tex @ c91f22d
(sha256 prefix 0bb38b66d42f28b9), treated as conditional; MP6/MP7 read at `4973931`.
Scope: the written proof and the inequalities the certificates test. Replaying the large
certificates is the computational adversary's job; my own scripts are small independent
checks (exact Fractions; floats only for display).

## Overall verdict

**SOUND-WITH-REPAIR.** The mathematics (M5 human proof, the refined relaxation behind M6-M12,
the lower bounds, the pair reduction, the dense probes, the m = 10 obstruction) is sound,
conditional on D1-D3 exactly as declared. I found no gap in a theorem. The only error is in
the coverage bookkeeping (Sec. 10, REPORT.md, claim.json `coverage_gain` and the ledger row):
example (i), "t_max in (8.17, 8.28] deg with 5..12 tilts > 1/64 rad: entirely new", is FALSE.
The FC1 threshold is also slightly inexact. Exact repairs are given under item 6.

| item | object | verdict |
|---|---|---|
| 1 | D3 as used (F1-F4) | SOUND |
| 2 | M5 Steps 1-6, Lemma wall, tail squeeze | SOUND |
| 3 | lb_piece / lb_chord, Lemma radii(iii), open/closed chords, probe points | SOUND (two cosmetic remarks) |
| 4 | pair reduction feeding line, gap and dense probes | SOUND |
| 5 | m = 10 obstruction and its dense-probe refutation | SOUND (stronger than stated: holds at one common phase) |
| 6 | coverage Sec. 10, examples, E1 control | SOUND-WITH-REPAIR (example (i) FALSE; FC1 endpoint) |

## Item 1. D3 as used — SOUND

What M5 takes from thm:four, and where the master's proof provides it:

- (H) is thm:four's hypothesis list verbatim (eq. fourchain, visibility, fourzones, fourwalls,
  phase4). M5 adds its own (N1)-(N5), which are checked numerically, not borrowed.
- F1 (windows K_H for A, K_R for T; length >= S; inside [0,V]; left end <= V-1+E): thm:four
  proof, paragraph "For every type A square use ...". The e_R part of E is used correctly:
  e_R(w) = (w-1)(R(w+1)/2-1) < 0 on (1, sqrt2] because R <= 0.772 < 2/(1+sqrt2), so
  max(0, e_R) = 0 in every row (checked in `indep_rows.py`).
- F2 (one generic c for both lattices c+SZ and V-c+SZ; every window contains some q_j and
  some r_j): thm:four chooses c "so that no endpoint ... lies on either lattice", and then
  "Apply the identical argument, with the same generic phase c, to the reflected packing".
  The reflected packing's window endpoints are V - e, and V - e lies on c+SZ iff e lies on
  V-c+SZ, so one generic c serves both grids. The covering argument (thm:main) only needs
  length >= S, left end >= 0, c < S and c+3S > V-1+E, and these hold for both window types.
- F3 (pinned chords in both grids): the original-grid pins are stated in thm:four ("chords
  of length at least H on q_1 and q_2 ... strictly greater than R on q_3"). The reflected
  pins follow from the sentence "Reverse the chain order. The three pinned squares remain the
  same set, their pinning bounds are again (pins) ... Apply the identical argument": the
  reflected positions 2, 3, 4 are P_3, P_2, P_1, so P_3 has chord >= H on r_1, P_2 on r_2,
  and P_1 has chord > R on r_3. I rechecked the pin symmetry: V - P_1^+ = P_3^-.
  Membership r_3 in K_R(P_1) and q_1 in K_R(P_1) follows from |line - centre| < Z <= l(w_beta)/2
  <= l(w_T)/2 and Z_H < Z_R.
- F4 is disjointness of interiors.
- Quantifiers: thm:four's conclusion is about <= 4 T squares, but every step M5 borrows
  (chain and pins, covering, pinned chords, reflection) comes before the T-count enters
  thm:four's proof and does not use it. So F1-F4 hold for every m, as M5 uses them.
  M5's rows are the master's F1-F13 (delta, beta, H, S), and I independently recomputed the
  thm:four constants. With the master's tabulated a, b, E, Z_H, Z_R, my own kernel
  (`indep_rows.py`: Machin pi, bracketing Taylor sums) validates every bound, and the
  recomputed window width equals the master's |W| exactly in all 13 rows.
- Nothing beyond thm:four's hypotheses and proof steps is used. D1-D3 remain unaudited
  here (Team A's RP3/RP4 SOUND verdict is noted, not relied on).

## Item 2. M5 Step 2, wall lemma, tail squeeze — SOUND

Line by line:
- Lemma interleaving: r_{3-j}-q_j = V-2c-3S = d and q_{j+1}-r_{3-j} = S-d. The distances
  3S+d, 3S, 3S, 3S-d are >= 1 by (N2). Windows have length <= 1 (l_h decreasing from
  l_h(1) = 1 for h > 1/2) and are open.
- Lemma cap: capacity table (nH, nR) -> [[4,3,3,2,1],[3,2,2,1,0],[2,1,1,0,-1]], the same for
  H = 1 and H = 0.9759 (it depends only on 5H > V, 4H+R = V, R < H and 2R > H).
- Step 2: sum cap* <= 12 in both cases. Then 12 = N_A <= sum n <= sum cap_actual <= sum cap*
  <= 12 forces n(q_j) = cap_actual = cap*. The optional incidences of pinned squares are
  handled correctly.
- Steps 3-4: I(A) is a consecutive alternating run with exactly one q and one r, so it is an
  adjacent pair. From cap*(q0) = a_1 <= n(r3) <= 3 an extra Y lies on q0, and symmetrically
  an extra X lies on r0. The unit-reduction count then gives J(Y) = {q0, r3} and
  J(X) = {q3, r0}.
- Lemma wall: both cases hold. For y <= r_3: offset <= r_3 - w/2, then mono(ii) with
  0 < r_3 <= rho_3 <= 1. For y > r_3: u < l_R(w)/2 - d and w - l_R(w) = 2Rcs. The mirror
  statement for X uses the same c. Lemma mono(i),(ii): I rederived both derivatives. The
  signs come from uw - (1+cs)/2 <= -(w-1)^2/4 and rho*w - 1 - cs <= -(w-1)^2/2.
- Step 5: the three A chords on r_3 come from n(r_3) = 3. The P_1 offset satisfies
  0 < u_1 < 1/2 because p_2 >= P_1^- > rho_3 >= r_3 and r_3 in K_R(P_1). V-3H-Y_min > 0 is
  forced by the budget, so replacing cos(beta)sin(beta) by kappa >= it lowers u_*, which is
  the safe direction. Step 6 is algebra.

Attempted counter-assignment: `indep_combinatorics.py` enumerates the abstraction using only
the knowledge the written proof uses. Windows are runs of >= 2 consecutive lines without a
pair at distance >= 1 (the four (N2) pairs plus span 2S). Pinned mandatory lines are
included; pinned optional incidences and extras are arbitrary; capacities are exact
rationals; A squares are counted by pair vectors. Result:
- m = 3 and m = 4: no survivor.
- m = 5: 4 survivors, all with caps = (3,...,3), extras J = {q0,r3} and {q3,r0} exactly, and
  n(r3) = n(q3) = 3 for every admissible pair vector. The pinned options are P1 in
  {{r3,q1},{q0,r3,q1}} and P3 in {{r1,q3},{r1,q3,r0}}; neither affects Steps 5-6.
- The producer's m = 6 control count (552) is reproduced.

So no abstract assignment defeats Steps 1-4. Steps 5-6 are valid inequalities, and (N4)/(N5)
hold with the margins below. `indep_rows.py` recomputes, for all 13 rows,
Y_min / u_* / (N5) margin (F1: 0.93823 / 0.46171 / 0.01153; F12, the smallest margin: 0.00975).
These agree with the table in Sec. 5 (M5_THEOREM.tex).

## Item 3. Wall-piece lower bounds — SOUND

- Lemma g: chi_t(u) = min(1/c, (w-2u)/(w^2-1)) for u < 1/2 < w/2. The w-derivative has the
  sign of -(w^2+1-4uw) <= -(w-1)^2, so it holds for every W > 1, not only W <= sqrt2. Every W
  in the code is <= wb_hi < sqrt2 anyway.
- Lemma radii(iii): d/dx (4x-2L)/(4x^2-1) = -4((2x-L)^2+1-L^2)/(4x^2-1)^2 < 0 for |L| < 1.
  There is no cut-off because L - x < 1 - 1/2. For x >= L both arguments of g increase.
- lb_piece, left piece (W(x) <= 2x):
  - If e <= llo and lhi < 1, the offset is <= lhi - x and x -> g(2x, lhi-x) is nonincreasing,
    so the minimum over the endpoints is valid.
  - If a >= lhi, the offset is <= x - llo; valid.
  - Otherwise g(min(wb, 2e), max distance) is valid.
  The mid piece uses W <= w(beta) <= wb_hi. The right piece is the exact mirror image
  (checked term by term).
- lb_chord: the three pieces cover the box. max(v, R) is used only when L is in J(T), and
  then the chord is > R.
- offsets and the J-tests use the correct sides: lRin = l_R(wd_lo)/2 >= l_R(w_T)/2 and
  lRout = l_R(wb_hi)/2 <= l_R(w_T)/2.
- Open vs closed (STATUS correction 9): A windows are open. Every A chord used at a line or
  probe point sits strictly inside K_H(A). At an F2 line this is by genericity. At a midpoint
  or dense probe it holds because K_H(A) is open and contains both lines, hence the closed
  segment between them. T squares have t > delta > 0, so they have no vertical edge, and
  g = 0 once u >= 1/2.
- Probe points strictly inside gaps: they are built as max_c L_k < s < min_c L_{k+1} (asserted
  in `certify_dense.probes`). In dense2 the degenerate "line" [s,s] satisfies the lb_piece
  preconditions exactly as a line interval does.
- `indep_geometry.py` computes chords by exact polygon clipping of squares with Pythagorean
  tilts in (delta, beta]. It confirms Lemma profile (3000 cases), Lemma g (3000), Lemma wall
  with Y_min, including squares touching the wall (3000), and mono(i) with the upper psi
  enclosure (3000). It also runs the producer's `certify_m6.lb_chord` on 5928 random or
  wall-targeted boxes, half of them at degenerate probe lines: no violation. This is
  falsification testing, not a proof.

Cosmetic remarks:
- (R1) The comment in `lb_piece` ("0 then decreasing") misdescribes the function: under
  lhi < 1 and x > 1/2 it is simply nonincreasing. The code is valid either way.
- (R2) Lemma g could say "nonincreasing on (1, infinity)".

## Item 4. Pair reduction — SOUND

Direction check (packing -> relaxation):
- Every I(A) is a consecutive run containing a q and an r, so it contains an adjacent pair.
  Choosing one pair per A gives a with sum = 17 - m.
- The A squares on pairs k-1 and k are distinct and all contain L_k, so
  a_{k-1} + a_k <= n(L_k). Also n(L_k) <= line_cap(pattern): H(n+nH) + R nR <= V, strict if
  nR > 0, from F4 with chords >= H, >= H and > R.
- K_H(A) contains [L_k, L_{k+1}], so every midpoint or dense probe inside the gap sees >= a_k
  chords >= H.
- The certificates enumerate every such a (`pair_avecs`), every pattern, and every phase
  through the LINT intervals, and each test is a necessary condition on every point of a
  box. The pin filter (`pin_ok`) and the monotone pattern pruning (line_cap nonincreasing in
  nR, max_A monotone in caps) only discard impossible cases.
- Shaving discards only closed slices that fail a necessary test.

Nothing runs in the reverse direction.

## Item 5. m = 10 obstruction — SOUND

- `check_obstruction_m10.py` decouples the phase: each test is evaluated with its own worst or
  best line position.
- `indep_obstruction.py` re-verifies the witness in the stronger, stated form: one common
  phase c (three phases in the window), own constants, and every inequality in its
  genuinely-satisfied direction. That means J-membership against l_R(wd_hi)/2 and
  l_R(wb_lo)/2, and the minimal chords bounded above via W_lo = min(wb_lo, 2x, 2(V-x)). All
  hold, with minimum slack 0.000400 (at the pin). The pattern capacities (1,1,3,3,3,3,1,2) and
  a = (0,0,3,0,3,0,1) are admissible.
- So the M6-M9 system genuinely has this solution: the obstruction is real (relaxation only,
  not a packing).
- The refutation is Lemma dense at s in (q0, r3): a_0 = 0, the four left extras have
  g(2x_l, s - x_l) = 1 (so max with R changes nothing), and P_1 adds g(w_beta, p_2 - s). The
  sum exceeds V: by 0.0897 at the producer's fixed probe, and by 0.139 at s = 0.9908 on my
  grid. Every term is a consequence of D1-D3 + F4 + Lemmas g/radii, so the refutation is
  valid.
- Minor (R3): the assertion "the certificates' own B&B cannot refute" passes also when the
  2000-node limit is hit. The statement is nevertheless true, because every box test is
  monotone under box inclusion around a feasible point. Nothing depends on it.

## Item 6. Coverage (Sec. 10) — SOUND-WITH-REPAIR

- Set formula. Transcribed and tested in `indep_coverage.py`. With RP4 = union over k of
  {t_max <= beta_k, n_{delta_k} <= 4}, MP6 = {t_max <= 8.17, n_{4.8} <= 5} (MP6a is contained
  in MP6b) and MP7 = {t_max <= 7.82, n_{5.25} <= 6}, the written "exact difference" is right,
  except for the FC1 endpoint.
- FC1 endpoint (repair). FC1 excludes exactly t_max < beta*, where
  cos beta* + sin beta* = 3/(V-2), and 7.4516 < beta* < 7.4517 deg (exact).
  "(7.4516, beta_k]" should read "[beta*, beta_k]" with beta* ~ 7.45163 deg. The examples'
  "(7.45, ...]" should read the same way.
- **Example (i) is FALSE.** Counterexample (exact): tilts 8.18 deg once, 1 deg four times
  (1 deg > 1/64 rad ~ 0.8952 deg), 0 deg twelve times. Then t_max is in (8.17, 8.28] and
  n_{1/64 rad} = 5, so the example claims this is new. But RP4 row F6 (t_max <= 8.20,
  n_{4 deg} = 1 <= 4) already excludes it, and so do rows F3-F5. The parenthetical "RP4 needs
  at most four tilted squares" conflates n_{delta_j} with n_{1/64 rad}.
- Repaired example (i): t_max in (8.17, 8.28] deg with n_{1/64 rad} <= 12 and n_{delta_j} >= 5
  for every RP4 row j in {F1,...,F6} with beta_j >= t_max. A simple sufficient special case:
  t_max in (8.17, 8.28], n_{4 deg} >= 5 and n_{1/64 rad} <= 12. The same correction applies
  to REPORT.md ("entirely new"), claim.json `coverage_gain` ("every configuration with t_max
  in (8.17, 8.28] deg and 5..12 tilts > 1/64 rad") and the ledger row ("e.g. t_max in
  (8.17, 8.28] with 5..12 tilted").
- Examples (ii) (row F7), (iii) (row F13) and the converse MP6 example are correct, up to the
  FC1 endpoint (checked on concrete multisets against the formula and the set difference).
- E1 control: independently, E1 has 7 tilts > delta_k and 7 > beta_k in every row. So E1 is
  outside M, and outside every domain of M5-M12.

## Remaining gaps (unchanged by this audit)

- All results are conditional on D1-D3 (RP4 framework; master acceptance pending).
- The certificates for M6-M12 are computer-assisted; their replay and re-implementation belong
  to `m5-flow-adv-comp`.
- Uncovered: F1 with m >= 13; rows F2-F13 with m >= 10; t_max > 8.28 deg; G unchanged.

## Replay (from this directory; stdlib Python, exact Fractions)

    python indep_rows.py            # INDEP ROWS OK: 13 rows                       (< 1 s)
    python indep_combinatorics.py   # ... 552 labelled patterns / INDEP COMBINATORICS OK  (~8 min, m=6 control dominates)
    python indep_obstruction.py     # INDEP OBSTRUCTION OK: ... min slack 0.000400; dense probe ... exceeds V by 0.139478
    python indep_geometry.py        # INDEP GEOMETRY OK {'T1': 3000, 'T2': 3000, 'T3': 3000, 'T4': 3000, 'T5': 5928}
    python indep_coverage.py        # C1..C4, INDEP COVERAGE OK

`indep_geometry.py` imports `../m5-flow/certify_m6.py` read-only (T5 tests the producer's
lb_chord). All other scripts import nothing from m5-flow.
