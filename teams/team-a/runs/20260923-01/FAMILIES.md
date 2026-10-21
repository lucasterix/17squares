# Team A family registry — run 20260923-01 (launched 2026-09-23; states carried from run 01)

| Family | Current object | Exact domain | State at start of run | Adversary (this run) | Next falsifiable test | Gap / reopening criterion |
|---|---|---|---|---|---|---|
| A-RP actual chord windows and reflected probes | master RP3/RP4 @ `c91f22d4` | rows C1-C12 / F1-F13 at `L <= V` | Team-A-audited SOUND (run 01), pending master review | none needed | master review | `m = 5` saturated abstraction |
| A-RP-O1 reflected wall count | TEAM-A-R01-RP4O1 @ `dc6dba0` | twelve C rows, four T squares | candidate | `adversary-rp4o1` | Step 5 endpoint bound and reflected pin identity | promotion only after adversary + master |
| A-MP adaptive midpoint probes (master MP6/MP7) | `ADJACENT_CHORD_THEOREM.tex` @ `4973931` | all tilts `<= 8.17 / 7.82 deg` at `L <= V` | master-proof-audit-pending; queue `A-20260922-002` | `mp-audit-analytic`, `mp-audit-replay` | both wall bounds; nonuniform coverage; packing-dependent midpoints; two-chord drops | six/seven T squares not excluded at equality; larger maximum tilts |
| A-CORE actual exceptional-row core geometry | `R_core`, `R_core+`; exact facts on PAIR-WITNESS, N1, `s'`, `NCORE_r1` @ `70ac1e4` | fifteen-core class, `F <= D` | `R_core` blocked at `eps`; `R_core+` live | none yet; `core-plus-x` continues and its results get a stage-2 adversary | interior-row near-miss family killed for every vertical position; wall rows | reopen `R_core` only with vertical positions or Theorem X |
| A-JOINT joint chord budgets on the pinned relaxation | `myR.py`, `joint_lp.py` @ `70ac1e4` | family C's `R`, `F <= D` | active, undocumented | `joint-lp-decide` continues; stage-2 adversary for any certificate | complete tiling with exact Farkas certificates, or a witness | blocked if only pointwise infeasibility is offered |
| A-JX joint budgets plus full-square insets (new) | `R ∧ X` (family C's `R` + TEAM-A-R01-STRUCT) | fifteen-core class, `F <= D`, official scale | new; CONDITIONAL on STRUCT | `joint-x-decide`'s statements get a stage-2 non-author adversary | complete tiling with exact Farkas certificates at `> iota` margins, or an exact `R ∧ X` witness | if STRUCT fails its adversary, re-scope to the proved part of Lemma W; blocked if only pointwise infeasibility is offered |
| A-STRUCT full-square insets | TEAM-A-R01-STRUCT @ `70ac1e4` | fifteen-core class | candidate | `adversary-struct` (Team B also offered) | W2, W4(i)/(ii), Prop G cases, `lem:gaps` conventions | excludes nothing alone; combine with `R_core+` |
| Cross-audit of Team B (protocol) | eight objects offered at `49d4f23` | see briefs | scheduled | `xaudit-b-struct`, `xaudit-b-lp`, `xaudit-b-dtl` | per-claim verdicts with own replay | — |

## Blocked / refuted routes (do not reassign)

As in `../20260922-01/FAMILIES.md`, plus: "kill by cores" as a general
mechanism (PAIR-WITNESS is an exact counterexample); `R_core` without vertical
positions (exact `eps`-level near-miss `NCORE_r1`).
