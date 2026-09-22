# Team A family registry — round 20260922-01

States: active / audit-in-progress / audit-pending / candidate / blocked /
refuted. Families are named for mathematical information, not workers.
Adversary = a worker who did not author the object under audit.

| Family | Current lemma / object | Exact domain | New mechanism | Evidence / commit | State | Adversary | Next falsifiable test | Gap / reopening criterion |
|---|---|---|---|---|---|---|---|---|
| A-RP actual chord windows and reflected probes | master RP3 (`thm:main`, 12 rows) and RP4 (`thm:four`, 13 rows) in `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` | `L <= V`, all tilts `<= beta`, at most 3 (RP3) / 4 (RP4) tilts `> delta`, rows C1-C12 / F1-F13 | long A-chords of adjustable length `H` with true wall insets; shorter spacing making every T visible; reflected grid forcing the same extra square onto two far-apart lines | producer commit `c91f22d4` | audit-in-progress | `rp4-audit-analytic`, `rp4-audit-replay`, `rp4-audit-adversary` | every strict inequality, T endpoint case, same-`Q*` identity under reflection, third-kernel replay, E1 control | promotion only after three independent verdicts, refuter votes on any objection, and master review |
| A-CORE actual exceptional-row core geometry | none yet; target: exclusion of a sub-regime of `F <= D` via the three row-`r` cores' fixed x-intervals across the band `C_r` | fifteen-core class, `lambda = r` constant, `F <= D`, both tilts `> 2.40 deg`, one `> 18.19 deg` | `G_x(Q_j) = proj_x(int Q_j ∩ (R x C_r))` is an open interval; `(0,V) \ (G_x(Q_1) ∪ G_x(Q_2))` must host three disjoint open `s`-intervals compatible with nondecreasing `kappa` | `core-row-geometry/` | active | TBD on first candidate | kills N1, PAIR-WITNESS; behaviour at `s'`; any exact `R_core` witness | blocked if an exact `R_core` witness appears; then name the next lost information |
| A-JOINT joint chord budgets on the pinned relaxation | family C's `R(r,kappa)` at the official scale in `F <= D` | fifteen-core class relaxation (not packings) | analytic positive lower bound on total atom excess, or an exact rational witness | `joint-budget-relaxation/`; inherited `archive/.../r3_20260922/family-C`, `xaudit-family-C` @ `c91f22d4` | active | TBD on first candidate | own evaluator regressions: PAIR-WITNESS fails one atom by `5157563/8400000`; `s'` witness passes; N1 fails 4 atoms | blocked if only optimizer agreement is offered for the `4 eps` bound; reopen only with an analytic mechanism |
| A-STRUCT independent structural invariant | none yet; target: a constraint using information all chord relaxations discard | fifteen-core class | to be stated by the worker immediately with proof | `structural-alternative/` | active | TBD on first candidate | tested against E1 (outside the class), PAIR-WITNESS, N1, `s'` witness, `thm:negative` single square | blocked if it reduces to a renamed chord budget |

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
