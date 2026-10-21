# Brief — rp4-audit-replay (family A-RP, adversary: exact replay and geometry)

Role: third, independent arithmetic and geometric replay of the master's 25
certificate rows and controls. You did not author them. Do not import
`certify_chord_core.py`, `certify_four_tilted.py`,
`replay_with_independent_kernel.py` or `verification/kernels/hutton_lagrange.py`
(you may read them to learn the row parameters and the JSON layout).

## Target (immutable producer commit c91f22d4)

`research/master/reflected-probes-20260922/` : `CHORD_CORE_THEOREM.tex`
(theorem conditions), `chord_core_certificate.json` (rows C1-C12, controls
N1-N3), `four_tilted_certificate.json` (rows F1-F13, controls N1-N2 and the
oversized-spacing remark).

## Tasks

1. Own rational kernel, constructed differently from both existing kernels
   (Machin/alternating and Hutton/Lagrange). For example: pi by Archimedes
   polygon bounds with integer square roots, or by a different arctan formula
   with a proved remainder; sin/cos by half-angle or by Taylor with an
   explicit remainder you prove. Outward rounding everywhere. Cross-check your
   pi against `3.14159265358979323846 < pi < 3.14159265358979323847`.
2. Replay every row: recompute lower bounds for `a, b, S, Z / Z_H, Z_R` and the
   upper bound `E` from `delta, beta, H`; verify every condition of `thm:main`
   ((eq:bounds1)-(eq:zonecond)) for C-rows and of `thm:four` ((eq:fourchain),
   (eq:visibility), (eq:fourzones), (eq:fourwalls), `W` nonempty with the
   producer's `S`) for F-rows, using YOUR enclosures. Confirm the producer's
   nine-digit lower bounds are truly lower bounds (below your lower enclosure
   or between your bounds) and `E` truly an upper bound. Report per row
   PASS/FAIL and every margin. Verify the five negative controls fail and name
   the binding inequality for each.
3. Exact geometry of `lem:chord`: for at least 20 rational Pythagorean
   rotations (tilts from about 0.5 to 45 degrees, both orientation signs) and
   many rational offsets, compute the open chord of a perpendicular line by
   exact polygon-line intersection and compare with the formula; verify the
   superlevel interval length `w - t(w^2-1)` for `t in {H, R}` of the rows,
   its endpoints, and the wall-inset identity `V - w/2 - ell/2 = V - 1 + e`.
   Treat `t = 0` separately (open projection, chord 0 on the edge lines).
4. Threshold sharpness: exact bisection in `beta` (to 1e-6 degree) for the
   largest `beta` at which `thm:four`'s criterion certifies, for
   `(delta, H) = (1/64 rad, 1)` and `(4 deg, 1249/1250)`, naming the binding
   inequality; same for `thm:main` at `(1/64 rad, 1)`. Round certified
   thresholds DOWN when reporting them as guaranteed.
5. E1 negative control: load `archive/legacy_workspace/candidate_data.json`
   (60-digit decimal strings as exact rationals), compute the 17 folded tilts
   in `[0, 45]` degrees from `cos, sin`, confirm `L_E1 < V`, and confirm E1 lies
   outside every excluded domain of `cor:four` and of the C/F tables. State
   the tilt multiset.
6. Abstract capacity check: enumerate exactly all assignments of 13 A-hits and
   4 T-hits (one pinned T per line 1-3, `Q*` anywhere, multiple hits allowed)
   to four lines under the stated capacity rules and confirm `Q*`'s `> R` chord
   can only be on line 3; write the enumeration result to JSON.

## Deliverables (in this directory only)

`my_kernel.py`, `replay_rp.py` -> `replay_rp.json`, `chord_geometry_check.py`
-> `.json`, `threshold_scan.py` -> `.json`, `e1_control.py` -> `.json`,
`capacity_enum.py` -> `.json`, `REPORT.md` with replay commands and expected
outputs. Final reply: the structured object requested by the spawner.
