# Team B run 20260924-03 — wave 8 (queue revision 8)

Receipt: `../20260924-intake-v8/INTAKE.json`. The session usage limit stopped
h16w-adv, rti-flow, thresh and cons-infl; everything else of waves 5-6 delivered.
`origin/main` `8aa475b` merged at `ae5ed14` (no worker running).

Released before this wave: H16W(21/20) producer commit `cfe8ee4`; WP-2 repair
`b36d461`/`12d1f95` with audit SOUND.

Wave 8 (one resumable workflow; pipeline producer -> non-author check):
- `h16w-adv` on the final 21/20 version (`../20260923-01/prompts/proof-adv.md` +
  `prompts/rev8-notes.md`);
- `rti-flow` resumed (`../20260924-01/prompts/rti-flow.md` + rev-8 notes) ->
  `rti-flow-adv`;
- `thresh` resumed (`../20260924-02/prompts/thresh.md` + rev-8 notes) -> `thresh-adv`;
- `cons-infl` resumed -> `cons-check-cons-infl`;
- NEW `er6-plus` (five-obstacle strengthening; `prompts/er6-plus.md`) ->
  `er6-plus-adv`.

## Construction track record

Delivered: cons-class, cons-lpx, cons-pt with non-author checks — no L < U; all
exact exports feasible and above U. Running: cons-infl (inflation comparator).
Next experiment after cons-infl: an obstacle-first screening batch using the
centre-capacity geometry, only if cons-infl and cons-pt show untested structure
classes; no blocker.
