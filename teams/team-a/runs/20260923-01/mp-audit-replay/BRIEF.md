# Brief — mp-audit-replay (family A-MP, adversary: exact replay and geometry; queue task A-20260922-002)

Role: third, independent arithmetic and geometric replay of master's MP6/MP7
certificate rows. Do not import `certify.py`, `replay.py`, the producer kernel
in `research/master/reflected-probes-20260922/certify_chord_core.py`, or
`verification/kernels/hutton_lagrange.py` (read them as data only). You may
reuse the kernel you find in `../../20260922-01/rp4-audit-replay/my_kernel.py`
only if you state that you did; better, build your own.

## Target (immutable input commit 4973931e85c626729cc079e8a824467787753a26)

`research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex`
(theorem conditions), `certificate.json` (rows MP6a, MP6b, MP7a, MP7b with
`H = 1`, `R = 1689/2500`, `J = 4189/5000`, `eps = 1/10^6`; controls N6
`beta = 8.18`, N7 `beta = 7.83`, NA `delta = 4.9, beta = 8.17`), `MANIFEST.json`.

## Tasks

1. Own rational kernel with outward rounding; cross-check pi against
   `3.14159265358979323846 < pi < ...847`.
2. For each row recompute lower bounds `a, b, S, L_R, L_J` and upper bound `E`
   from `delta, beta, H`; verify (eq:chain), (eq:A), (eq:T), (eq:gaps),
   (eq:weak) and `M < L_J` (MP6) or `G < L_J` (MP7) with YOUR enclosures;
   confirm the producer's nine-digit constants are valid bounds; reproduce the
   seven named margins of `certificate.json` exactly; verify the three controls
   fail and name the binding inequality.
3. Exact geometry of `lem:window` including BOTH wall bounds: for at least 20
   rational Pythagorean rotations (0.5 to 45 degrees, both signs) verify by
   polygon-line intersection the chord formula, the window `K_h` for
   `h in {H, R, J}`, strictness for `h < 1`, the `t = 0` case, and the identities
   `V - w/2 - ell/2 = V-1+e_h(w)` and `w/2 + ell/2 = 1 - e_h(w)`.
4. Nonuniform coverage lemma: exhaustive exact edge cases (window length
   exactly `S`, endpoints on probes, `q_0 = 1-E-eps`, `q_3 = V-1+E+eps`, gaps
   exactly `< S` by the certificate margins); confirm no genericity is needed.
5. Packing-dependent probes: sample exact pinned centre triples `u_1 < u_2 < u_3`
   at all corners and random interior points of the pin box (eq:pins),
   compute `q_1, q_2`, and verify the three gap inequalities and the T-chord
   distances for each; record the extreme cases.
6. Thresholds by exact bisection: largest `beta` (1e-6 degree) for which the
   six-T criterion holds at `delta = 1/64 rad` and at `delta = 4.8 deg`, and the
   seven-T criterion at `delta = 1/64 rad` and `5.25 deg`; name the binding
   inequality; round certified thresholds down.
7. Capacity enumeration with two-chord drops: enumerate assignments of `N_A`
   A-hits to four lines with capacities `(3,3,3,3)` and middle drops to 2 when
   the adjacent gap is `< L_J`; confirm `N_A <= 11` / `<= 10` exactly and that
   multiple hits only strengthen the bound.
8. E1 control: `L_E1 < V`; tilts; outside both domains. Also Team B's exact
   rational packing at `L = V`
   (`git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`).

Deliverables (this directory only): `my_kernel.py`, `replay_mp.py` -> `.json`,
`window_geometry_check.py` -> `.json`, `coverage_edge_cases.py` -> `.json`,
`probe_dependence.py` -> `.json`, `threshold_scan.py` -> `.json`,
`capacity_enum.py` -> `.json`, `e1_control.py` -> `.json`, `REPORT.md`,
`claim.json` (record). Final reply: the structured object requested.
