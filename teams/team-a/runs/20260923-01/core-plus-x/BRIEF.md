# Brief — core-plus-x (family A-CORE continuation)

Goal: continue the interrupted worker `core-row-geometry` (run 01, commit
`70ac1e4`). Read its `CORE_ROW.md`, `REPORT.md`, `core_geom.py`,
`rcore_check.py`, `kill_plus.py`, `cands/`, `out/`, `runs/*.log`; you may reuse
its code (same team, disclose it) but every new certificate needs your own
check as well. Setting and sources: `../../20260922-01/core-row-geometry/BRIEF.md`.

## What run 01 established (spawner-replayed; Lemmas unaudited)

- `R_core` = pinned conditions (C4, C5) + the three row-`r` cores' x-intervals
  (C1, C2) + joint budgets (JB); Lemmas 1-5 and Proposition 1 (packing =>
  `R_core`).
- PAIR-WITNESS with cores `p = (0, 7/4, 92/25)` satisfies everything except the
  joint row-`C_2` budget: cores alone do not kill it.
- Exact near-miss `NCORE_r1` (`r = 1`, `F <= D`): a 45-degree square at
  `(V/2, V/2)`, a partner of tilt 2.79 deg at `(51881/12500, 18553/12500)`, cores
  `p = (1/100, 101/100, 5353/2000)`; every `R_core` violation `<= eps`. So
  `R_core` is blocked at the `eps` level for interior missing rows.
- `R_core+` (each row-`r` core also has a vertical position `b_i in [rs, rs+d]`
  and the whole open rectangle `(p_i, p_i+s) x (b_i, b_i+s)` is disjoint from
  `int Q_1`, `int Q_2`): `kill_plus.py` certifies NCORE_r1 is killed for every
  `b` (core 3 has no admissible vertical position; SAT gap convex in `b`).
  PAIR-WITNESS is not killed by `R_core+`.
- HEURISTIC: wall rows `r in {0, 3}` never get below penalty ~2e-4.

## Tasks

1. Finish the run-01 record: `claim.json` (`TEAM-A-R02-CORE-FACTS`,
   COMPUTED_RIGOROUS) for the exact facts above, with replay commands.
2. Define `R_core+` completely and prove packing => `R_core+` (the row-`r`
   cores' rectangles lie inside their squares' interiors; disjointness). Add,
   CONDITIONALLY on `TEAM-A-R01-STRUCT` (under adversary audit this run, see
   `../adversary-struct/`), Lemma W's shrunken ranges for the twelve fixed
   cores and the row-`r` cores (`R_core++`); label every use CONDITIONAL.
3. Theorem target A (interior rows): the near-miss family of NCORE_r1 (a
   45-degree square centred at the crossing of the column and row gaps of an
   interior cell, plus a small-tilt partner). Explain the mechanism by which
   the vertical position of one row-`r` core is impossible (the diamond at the
   centre blocks the core's vertical range) and PROVE it for the whole family
   (all tilts of the diamond near 45 deg, all admissible partner placements,
   `r in {1,2}`), with a `Fraction` certificate covering the stated continuum.
4. Theorem target B (wall rows `r in {0, 3}`): the heuristic gap is
   macroscopic (~9e-3 violations). Attempt an exact exclusion of `R_core` (or
   `R_core+`) for wall rows by interval/LP arguments over tilt boxes with exact
   certificates; state the domain covered.
5. Whatever remains feasible: exhibit exact `R_core+` witnesses (rational data,
   all atoms satisfied by your own evaluator) and name the next lost
   information. E1 is outside the class; nothing here excludes it.

Deliverables (this directory only): `CORE_PLUS.md`, exact checkers with JSON,
`REPORT.md`, `claim.json` for candidates (`TEAM-A-R02-CORE-...`). Final reply:
the structured object requested.
