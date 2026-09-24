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

## Wave 8 results and wave 9 (2026-09-24, after a session restart)

Queue check: `origin/main` `8aa475b`, revision 8, unchanged. Delivered and
committed: h16w-adv SOUND on H16W(21/20) (`a8a2e15`, F1 decimal repair), Team A
cross-audit SOUND (`8603ff1`, recorded `165bda5`); ER6PLUS with adversary SOUND
(`55fc512`); RTIFLOW with adversary SOUND (`3250031`; all gain from strip
capacity, flow coupling adds nothing — the RTI/flow tier stops here); cons-infl
with check (`2617990`; no L < U). thresh failed on a network error (ENOTFOUND).

Wave 9 (new workflow, the old run cannot be resumed across sessions):
- `thresh` resumed (`../20260924-02/prompts/thresh.md` + rev-8 notes) -> `thresh-adv`;
- `h16w` wording repair F1/N1/N2 (`prompts/h16w-f1.md`) -> non-author diff check.

## Construction track record

Eight formulations delivered, no L < U. Next falsifiable experiment: an
obstacle-first screening batch using the ER6/ER6PLUS centre-capacity geometry
(vary frames/positions of 3-6 tilted obstacles, keep configurations whose
centre capacity still hosts the remaining squares, then solve actual placement and
exact admission), to be designed after thresh; the free route stays available
(cons-pt/cons-infl runners). No blocker.

Wave 9 launched as workflow run `wf_0aae2e67-893`.
