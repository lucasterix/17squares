# Team A family registry — round 20260922-01 (closed 2026-09-23 at the usage limit)

States: active / audit-in-progress / audit-complete / candidate / blocked /
refuted. Families are named for mathematical information, not workers.
Adversary = a worker who did not author the object under audit. Objections
are resolved by proof, repair or counterexample only (`OBJECTION_LEDGER.md`).

| Family | Current lemma / object | Exact domain | New mechanism | Evidence / commit | State | Adversary | Next falsifiable test | Gap / reopening criterion |
|---|---|---|---|---|---|---|---|---|
| A-RP actual chord windows and reflected probes | master RP3 (`thm:main`, 12 rows) and RP4 (`thm:four`, 13 rows) | `L <= V`, all tilts `<= beta`, at most 3 / 4 tilts `> delta`, rows C1-C12 / F1-F13 | long A-chords with true wall insets; shorter spacing making every T visible; reflection forcing the same extra square onto two far-apart lines | producer `c91f22d4`; Team A audits in `rp4-audit-analytic/`, `rp4-audit-replay/`, `rp4-audit-adversary/`, `refute/`; `RP4_AUDIT_VERDICT.md` | **audit-complete: SOUND (three independent verdicts; one wording point resolved by proof, ledger L1); pending master review** | done (three) | master review; Team B cross-audit of DTLC scope remark | `m = 5`: two-grid abstraction saturated and capacity-feasible with twelve A's; needs the second coordinate or actual y-structure |
| A-RP candidate O1 | `TEAM-A-R01-RP4O1`: `thm:main` hypotheses + `max(L_1,L_2) < (V-3S)/2` exclude four T's on all 12 C rows | as `thm:main` rows | reflected pin of the position-2 square lands on `V - q_3`, inside every A window that contains `q_0` | `rp4-audit-adversary/O1_reflected_wall_count.md`, `reflected_wall_count_certificate.py/.json`, `claim.json` | candidate | none yet (next run `adversary-rp4o1`) | Step 5 right-endpoint bound `omega >= 1-E`, strictness `V-q_3 < 1-E`; reflected pin identity | promotion only after adversary + master |
| A-CORE actual exceptional-row core geometry | `R_core` (pinned + three row-`r` x-intervals + joint budgets), Lemmas 1-5, Prop 1 (worker-proved); exact facts on witnesses | fifteen-core class, `lambda = r`, `F <= D` | shadows `G_x(Q_j)` open intervals; three disjoint `s`-intervals must fit in the complement; `R_core+` adds vertical positions | `core-row-geometry/CORE_ROW.md`, `rcore_check.py`, `kill_plus.py`, `cands/`, `out/` | active, interrupted; **`R_core` alone blocked at the `eps` level** (exact near-miss `NCORE_r1`, violations `<= 1.357e-5`); PAIR-WITNESS is an exact `R_core^0` witness (cores alone do not kill it) | none yet for Lemmas 1-5 | `R_core+` (vertical positions) combined with A-STRUCT's Theorem X on `NCORE_r1`-type configurations and on wall rows `r in {0,3}` | reopen `R_core` only with information beyond x-intervals; `R_core+` and Theorem X are that information |
| A-JOINT joint chord budgets on the pinned relaxation | own evaluator `myR.py` (regressions pass); exact LP relaxation `joint_lp.py` over tilt boxes with Farkas certificates (undocumented) | family C's `R` at the official scale, `F <= D` | branch-tree LP with exact Farkas duals per tilt box | `joint-budget-relaxation/` (no `JOINT_BUDGET.md`, no claim) | active, interrupted, undocumented | none (no claim) | does `decide2` over a complete tiling of the angle domain return exact Farkas certificates for every box (rigorous exclusion of `R`) or a feasible point (witness)? | blocked if only fixed-grid infeasibility is offered; the 1161-point scan is COMPUTED, not coverage |
| A-STRUCT full-square insets | `TEAM-A-R01-STRUCT`: Lemma W (W1-W5), Theorem X, Corollary K, Proposition G (worker-proved) | fifteen-core class (also at `s'`) | full squares' widths `w >= 1 > s`, wall containment, same-row separation `sigma_0 = 1 - d/64` | `structural-alternative/STRUCT.md`, `struct_lemma.py`, `struct_tests.json`, `claim.json` | candidate (every known witness violates Theorem X, margins 2.9e-3 to 7.9e-3) | none yet (next run `adversary-struct`; offered to Team B) | W2 case (a) bound; W4(i) probe order = spatial order; W4(ii) closure; Prop G case list vs recursion; `lem:gaps` conventions; `Y_4` chain broken at row `r` | excludes nothing by itself; combine with `R_core+` and joint budgets |

## Blocked / refuted routes inherited (do not reassign)

- Endpoint-phase lemma and any phase-only barrier for distinct columns
  (refuted by the exact PAIR-WITNESS; STATUS correction 6).
- "Both exceptional tilts large" (false; TA1 forces at least one; correction 4).
- Uniform `0.0115` SAT slack (sampled leaf centres only; correction 5).
- `4 eps` atom-excess bound as a lemma (conjecture; requires an analytic
  mechanism covering all placements).
- All-seventeen-rotations-frozen MILP; positive Hessian trace prohibition;
  `4.64` weighted-point cap (corrections 1-3).
- Single-frame box relaxation beyond `7.46 deg` (exact 20-box witness).
- New this round: "kill by cores" as a general mechanism (PAIR-WITNESS is an
  exact counterexample); `R_core` without vertical positions (blocked at `eps`).
