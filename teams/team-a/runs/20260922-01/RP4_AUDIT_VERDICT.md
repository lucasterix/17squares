# Team A verdict on master's RP3 (`thm:main`) and RP4 (`thm:four`)

Round `20260922-01`, spawner synthesis, 2026-09-23. Queue task `A-20260922-001`.
Producer: `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` at
immutable commit `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6` (analytic auditor
recorded file sha256 `0bb38b66...266c02`, identical under `git show`).

**Verdict: SOUND (both theorems, all 25 certificate rows), by three independent
Team A adversaries with different methods.** One wording point in the proof of
`thm:four` was raised and resolved by proof (`OBJECTION_LEDGER.md`, L1). This is
Team A's independent analytic audit; it is not master acceptance. Nothing here
changes the unrestricted lower bound 4.5625 or resolves G.

## The three audits (none authored the theorem; no producer code was imported or run as evidence)

| Worker | Method | Result | Replay by spawner 2026-09-23 |
|---|---|---|---|
| `rp4-audit-analytic` | own re-derivation from `PROBLEM.tex` + FC1 before reading the producer's arguments (`DERIVATION.md` D1-D10); own Fraction kernel (Machin pi, alternating Taylor, outward rounding 1e-60) checking every hypothesis of both theorems for all 25 rows, full windows and exact equality with every displayed width; explicit exact chain `A T T T T` at row F1 in both grids; LaTeX structural check | `thm:main` SOUND, `thm:four` SOUND; items 1-7, 9-14 SOUND; item 8 raised as REPAIRABLE (see ledger L1, resolved: not a defect) | `own_kernel_check.py` ALL PASS (433 checks); `chain_example_F1.py` 21/21; `tex_structure_check.py` STRUCTURE OK |
| `rp4-audit-replay` | third rational kernel built differently from both existing ones (pi by Archimedes polygon doubling with integer square roots; sin/cos by argument halving, elementary bounds and exact double-angle doubling); exact polygon-line geometry of `lem:chord`; threshold bisection; E1 control; exhaustive capacity enumeration | 25/25 rows PASS, 6/6 controls rejected with the binding inequality named; every producer constant a valid bound (min slack 5.9e-12, exactly 0 only where `E = 0`); all windows and `S`-intervals reproduced exactly; 171,808 exact chord equalities, 1,288,560 threshold checks, 1,170 wall-inset identities, 0 failures; `thm:four` certifies for `beta <= 8.285599 deg` at `(1/64 rad, H=1)` and `<= 8.207789 deg` at `(4 deg, 1249/1250)`, cannot beyond `8.285600 / 8.207790`; E1 has `L < V` by 6.99e-5, tilts `{0 x10, 36.6238, 39.8050 x6} deg`, outside every domain; unique feasible capacity pattern `Vis={3}, n=(4,3,3,3)` | `replay_rp.py` ROWS PASS 25/25, controls 6/6, JSON identical; `chord_geometry_check.py` VERDICT PASS, JSON identical; `threshold_scan.py`, `e1_control.py`, `capacity_enum.py`, `tex_consistency_check.py` exit 0 |
| `rp4-audit-adversary` | exact formalization of the proof's interval/capacity abstraction and search for step-violating configurations; explicit rational chains with `Q*` at either endpoint; two-chain example; covering edge cases; packing-side near-miss search; hypothesis hygiene | `thm:main` SOUND, `thm:four` SOUND; 6000 random rational configurations never capacity-feasible in both grids, structured single-grid-saturated attack fails in the reflected grid in all 13 rows; reflection margin `2q_3 - V - sqrt2 >= 1.26` every row; no used-but-unlisted hypothesis; `a >= b` (both theorems) and `S <= 1` (`thm:four`) are displayed but unused; best heuristic packing in the F13 angle domain needs `L' = 4.94261`, killed at `V` already by the chain step | `chord_lemma_check.py` 0 failures; `covering_edge_cases.py`, `chain_examples.py`, `e1_control.py`, `near_miss_check.py`, `reflected_wall_count_certificate.py` exit 0 |

Three further workers (`refute/rp4-audit-analytic-f0-l1..l3`) examined the one
objection with three lenses; each supplied a derivation and exact checks
(222 / 428+401 / ALL_PASS). See the ledger.

## What the theorems exclude (conditional on master acceptance)

At `L <= V = 11689/2500`, boundary contact allowed, unsigned tilts mod quarter
turns: no packing has all tilts `<= beta` and at most `m` tilts `> delta` for
`m = 3` on rows C1-C12 and `m = 4` on rows F1-F13 (tables in the producer file).
Corollary: at most four tilts `> 1/64 rad` forces some tilt `> 8.28 deg`; all
tilts `<= 8.20 deg` forces at least five `> 4 deg`; all `<= 8.01 deg` forces at
least five `> 4.5 deg`. The displayed `8.28` has slack `0.0056 deg` inside the
criterion (certified threshold `8.285599`, rounded down). E1 (seven tilts near
40 deg) lies in no domain; the unrestricted bound 4.5625 is unchanged.

## Side result raised by an auditor (candidate, NOT audited)

`TEAM-A-R01-RP4O1` (`rp4-audit-adversary/O1_reflected_wall_count.md`,
`claim.json`): under `thm:main`'s hypotheses plus `max(L_1, L_2) < (V - 3S)/2`,
four T squares are already excluded, on all twelve C rows (so `m = 4` reaches
`(5 deg, 7.46 deg)`), without T-visibility, `Z_H` pins or the unique-extra-square
step. Exact certificate `reflected_wall_count_certificate.py` (replayed: all
C rows certified). Needs a non-author adversary first (attack Step 5 and the
reflected pin identity `V - [P_{4-k}^-, P_{4-k}^+] = [P_k^-, P_k^+]`).

## Exact remaining gap of this family

`m = 5`: with twelve A squares the two-grid capacities `(3,3,3,3)` are exactly
saturated and the abstract pattern "one extra T on `q_0` and `V - q_3`, the other
on `q_3` and `V - q_0`" is capacity-feasible (`3H + 2R < V`, `3H + R < V`), so the
eight probe lines used here cannot exclude five T squares
(`rp4-audit-adversary/REPORT.md`, coverage section). Master's MP6/MP7
(`research/master/adjacent-chord-budgets-20260922/`, commit `4973931`) forces
six or seven T squares by a different mechanism and is queued for Team A audit
(`A-20260922-002`, next run).

Team B's remark P4 (`teams/team-b/runs/20260922-01/PROPOSED_SHARED_EDITS.md` at
`49d4f23`): their relaxation `R_perp` is feasible at `L = 93/20` for tilts within
`0.0187 deg` of E1's, so RP3/RP4 as written cannot prove any bound above `93/20`
on a domain containing E1-class tilts. This is a scope statement consistent with
the theorems' small-tilt domains, not an objection to their validity; Team A will
cross-audit `TEAM-B-R01-DTLC` next run.

## Import disclosure

All three auditors and three refuters read the producer's `.tex`, `.py` and
`.json` files as data only (row parameters, displayed constants). None imported
`certify_chord_core.py`, `certify_four_tilted.py`,
`replay_with_independent_kernel.py` or `verification/kernels/hutton_lagrange.py`.
No web or external mathematical source was used. No TeX engine is installed on
this machine; the LaTeX was checked structurally only.
