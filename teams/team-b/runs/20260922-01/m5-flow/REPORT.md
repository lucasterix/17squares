# REPORT — TEAM-B-R01-M5 (worker m5-flow)

Provenance: replaces the stale interim REPORT.md from the first session.
Transcribed by the Team B spawner from the worker's final reply after its
resumed session (report `.md` writes blocked for subagents). Spawner replay:
see "Replay status" at the end.

- Status: candidate. Every result is CONDITIONAL on D1 `lem:chain`, D2
  `lem:chord` and D3 (the `thm:four` framework: phase window, covering by both
  grids, pinned chords, reflection with the same phase) of
  `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` @ c91f22d.
  These are re-derived in Sec. 1 of the proof file but not audited here. (Team A
  audited RP3/RP4 SOUND at `1f4f661`; master acceptance still pending, so the
  dependency stays conditional.) MP6/MP7 are only compared against, never used.
- Domain: 17 closed unit squares, disjoint interiors, boundary contact allowed,
  L <= V = 11689/2500. Unsigned tilts in [0, pi/4], whole continuum. Rows
  F1-F13 use the master's (delta_k, beta_k, H, S).
- Statement: in every row, "all tilts <= beta_k and at most N_k tilts >
  delta_k" is impossible, with N_1 = 12 and N_k = 9 for the other rows.
  - M5: human proof plus exact check, all rows.
  - M6: all rows (exact branch and bound).
  - M7-M9: all rows, via `certify_shave.py`.
  - M10: row F1, `certify_dense.py`.
  - M11-M12: row F1, `certify_dense2.py`.
  Consequence (conditional): at L <= V, all tilts <= 8.28 deg forces at least
  13 tilts > 1/64 rad (row F1).

## New since the interruption

- Shaving: the old bisection search stalled at m = 8 (32 cases undecided after
  2M nodes). `certify_shave.py` trims each coordinate's interval using the same
  box tests as M7; it refutes every case at the first box, for all 13 rows at
  m = 7, 8, 9.
- Exact obstruction at m = 10: the positional system behind M6-M9 is feasible at
  m = 10 (`check_obstruction_m10.py`, exact margin 4e-4); the witness has four
  extras against the left wall and three against the right.
- Dense gap probes: budget checks at fixed points strictly inside each gap
  between adjacent lines refute that witness by 0.0897 and certify m = 10
  (49,610 cases); a wall-aware version certifies m = 11 (156,669 cases) and
  m = 12 (384,724 cases).

## Proof (`M5_THEOREM.tex`, 11 pages, compiles)

- M5: merging both reflected grids gives the line order
  q0 < r3 < q1 < r2 < q2 < r1 < q3 < r0. Exact saturation turns the A squares
  into a b-matching on that path, forcing one extra onto {q0, r3} and a
  different one onto {q3, r0}; the wall bound then squeezes the chain.
- Then the lemmas for the positional refinement, the pair reduction, shaving and
  dense probes.
- Direction of every step: a packing gives a pattern, a pair vector and a
  solution of the relaxed system; each certificate refutes the relaxed system.

## Replay (from `teams/team-b/runs/20260922-01/m5-flow`; exact Fractions; floats only in `discovery/`)

    python certify_m5.py                          # ~5 min; M5 EXACT_PASS: 13 rows; E1 outside all domains; m=6 abstraction: 552 surviving patterns (not excluded)
    python certify_m6.py Fk                        # k = 1..13; M6 EXACT_PASS: Fk
    python certify_refined.py F1 7 c 12            # c = 0..11; all refuted: True
    python certify_shave.py Fk 7 ; python certify_shave.py Fk 8 (F1: F1 8 c 3) ; python certify_shave.py Fk 9 c 2 (F1: F1 9 c 6)   # all refuted: True
    python certify_dense.py F1 10 c 6              # c = 0..5; all refuted: True (49610 cases)
    python certify_dense2.py F1 11 c 12 ; python certify_dense2.py F1 12 c 28   # all refuted: True (156669 / 384724 cases)
    python check_obstruction_m10.py                # M10 OBSTRUCTION OK ... min margin 0.000400 ... exceeds V by 0.089666
    python test_lb_soundness.py                    # LB SOUNDNESS OK: 70976 checks
    python test_dense_soundness.py                 # DENSE SOUNDNESS OK: 1500 trials, D3 facts OK

## Adversarial checks

- E1 has 7 tilts above beta_k in every row (max ~39.8 deg): outside every domain.
  All domains have max tilt <= 8.28 deg, so the DTLC/DTLOFF findings about
  E1-class tilts do not apply.
- `test_dense_soundness.py`: 1,500 random actual configurations; the D3
  consequences hold on all, and no box test refutes an actual point.
- The new pattern generator matches the old enumeration exactly: F1 at
  m = 6, 7, 8 and F13 at m = 8.
- Attack first: (1) D3; (2) M5 Step 2 and the wall lemma; (3) the wall-piece
  lower bounds (`lb_piece`/`lb_chord`), now also used at probe points; (4) the
  pair reduction feeding the gap and dense probes; (5) the monotone pruning in
  the pattern generator.

## Coverage gained and exact remaining gap

New region = M minus (FC1 ∪ RP4 ∪ MP6 ∪ MP7) (full set formula in Sec. 10 of the
proof file). REPAIRED by the analytic adversary (see `claim.json`
`coverage_gain_as_repaired`): the original example "maximum tilt in (8.17, 8.28]
deg with 5-12 tilts > 1/64 rad (entirely new)" is FALSE — tilts 8.18 x1,
1 x4, 0 x12 lie there but RP4 row F6 excludes them. Correct: maximum tilt in
(8.17, 8.28] deg with at least 5 tilts > 4 deg and at most 12 > 1/64 rad; and the
FC1 endpoint is beta* (7.4516 < beta* < 7.4517 deg), not 7.45. Other examples: row F7: maximum in (7.45, 8.16] deg with >= 6 tilts > 4.8
deg, >= 7 > 5.25 deg, <= 9 > 4.1 deg; row F13: maximum in (7.45, 7.76] deg with
>= 7 tilts > 5.25 deg and <= 9 > 4.7 deg.

Coverage-ledger row: TEAM-B-R01-M5 (M5..M12) | candidate, conditional on D1-D3 |
all tilts <= beta_k and <= N_k tilts > delta_k (N_1 = 12, else 9); new part =
minus FC1/RP4/MP6/MP7 | F1 >= 13 tilted with t_max in (7.45, 8.28]; rows F2-F13
>= 10; any tilt > 8.28 | `m5-flow/M5_THEOREM.tex`, `certify_*.py`,
`check_obstruction_m10.py`.

Remaining gap: row F1 with >= 13 tilts > 1/64 rad (float enumeration refutes
all 877,390 cases at m = 13; a float search found no feasible point at m = 15
or 17; none certified; patterns grow ~x2.3 per step, ~1e7 at m = 17; exact
m = 13 would cost ~20 CPU-hours with the current kernel); rows F2-F13 with >= 10
tilts > delta_k; any tilt above 8.28 deg; G unchanged.

Housekeeping: `build/` and `__pycache__/` are build products (not committed).

## Replay status (spawner)

Spawner replay (2026-09-23, this machine): `certify_m5.py` M5 EXACT_PASS (13
rows; 4 min); `certify_m6.py F1` M6 EXACT_PASS (9.5 min); `certify_m6.py F13` M6
EXACT_PASS (1.1 min); `check_obstruction_m10.py` M10 OBSTRUCTION OK (min margin
0.000400; dense probe exceeds V by 0.089666); `test_lb_soundness.py` LB SOUNDNESS
OK (70976 checks). The full replay of the multi-hour certificates
(`certify_dense2.py F1 12 c 28`, 384,724 cases) is delegated to the
computational adversary `m5-flow-adv-comp`, which re-implements the box tests
independently.
