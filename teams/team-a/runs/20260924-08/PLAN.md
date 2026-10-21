# Team A run 20260924-08: plan (queue revision 12)

Intake: `INTAKE.json`, queue revision 12 at `d17ef22`. Strategy assessment: `research/master/proof-strategy-20260924/REPORT.md` (572c7d7).
Bounds: 461300/99853 < s_17 <= U. Coarse map: classes k = 0..17, where k = #{tilts > 1/64}. C14 is k = 3, C13 is k = 4, E1 is k = 7.

## Reporting headings (from now on)
Bounds; new covered sets / proof ingredients; obstructions; verification / infrastructure. No leaf, agent or report counts as progress, and no percentages.

## Experiment gate
Before any large computation, fill the fields of `templates/EXPERIMENT_GATE.md` in the brief: target, purpose, added information, cheap rejection, pilot limit, success, scale decision, reopening condition. After a no-gain pilot there is no automatic escalation.

## Workers
| Worker | Task | Status |
| --- | --- | --- |
| global-map (+ non-author check) | A-014 part 1 | new |
| interaction (+ adversary) | A-014 part 2: one missing shared-square interaction, or an obstruction | new (pure proof attempt, no pilot) |
| c14-cut3 | A-013 | adopted, running (run 07) |
| si 4 continuation (PID 79260) | A-007 | adopted, running on copies (run 06, work4) |
| c13-t14, area-scope | A-007 C13 / A-012 part 2 | adopted, running (run 06) |
| c14-si20-freedisk | A-007 | adopted, running. SI20 is accepted, so it will be redirected beyond the SI20 orbit or stopped at its return. |

## Gate note for adopted computations
c13-t14 (T14-RC) and the si 4 continuation began before revision 12. Both are bounded:
- si 4 is time-only, estimated at 8-9 CPU hours, with no LP-feasible centre.
- c13-t14 has an explicit theta* <= 17.45 deg and must report its largest certified value and cost.

Neither will be escalated automatically. Any follow-up needs a filled gate.
