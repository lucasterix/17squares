# Worker prompt: rti-flow-adv (non-author adversary for the flow-coupling experiment)

Third pipeline stage of B-20260924-006 after `er6-audit` and `rti` (rti-flow).
The producer's final reply is passed in the workflow prompt. To resume, relaunch
with this text, the producer reply and the RESUME NOTE.

---

You are Team B adversarial worker `rti-flow-adv`. You did NOT author the object, ER6 or RTI. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-01\rti-flow-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md. No git mutations; stdlib Python exact arithmetic; explicit raises; newline='\n'; checkpoint.json; <= 2 processes. AUDIT.md if allowed, else the full audit text in the final reply.

Object: teams/team-b/runs/20260924-01/rti-flow/ (and the pinned inputs it cites: teams/team-b/runs/20260923-01/rti/ families; research/master/new-routes-20260924/NEW_ROUTES.tex flow corollary; teams/team-b/runs/20260924-01/er6-audit/). Do NOT import the producer's code.
Attack: (1) the packing-to-flow implication (every admissible packing with those obstacles induces an integer flow: strip assignment half-open, cell edges from CLOSED intersections, capacities exact); (2) the exact centre region for the moving obstacles along the whole tau-interval (structure constancy or exact subdivision; enclosure directions); (3) re-compute the max flow (or the claimed flow certificate / min-cut) independently at the endpoints and at interior rational tau; (4) the negative controls (E1 at tau = 0 must allow >= 10; E1V/E1R at V); (5) scope: only the named families, not all packings; any "stop the tier" conclusion must be an exact survivor, not a numerical impression. Verdicts per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / OVERSTATED / INCOMPLETE. Final reply under ~600 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
