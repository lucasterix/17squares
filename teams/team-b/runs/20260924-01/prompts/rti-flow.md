# Worker prompt: rti (continued) — bipartite strip/cell flow coupling on the RTI survivors

Queue task B-20260924-006 revision 1, second part ("adopt a suitable existing
RTI/geometry worker for one new mechanism: the proved bipartite-flow coupling of
vertical and horizontal centre strips"). The RTI worker's delivery (TEAM-B-R02-RTI,
run 20260923-01) named the missing datum exactly: 2-D cell consistency of the axis
family. Launched by the Team B spawner on 2026-09-24 after the ER6 audit; the
audit's final reply is passed in the workflow prompt. To resume, relaunch with this
text, that reply and the RESUME NOTE.

---

You are Team B worker `rti` (continued role; new directory). Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-01\rti-flow\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md (plus: H16-R3 master-accepted). No git mutations (read master files with `git show origin/main:research/master/new-routes-20260924/<file>`); stdlib Python, exact arithmetic (Fractions or the exact field K of teams/team-b/runs/20260923-01/rti/kfield.py, copied with attribution); explicit raises; newline='\n'; checkpoint.json; <= 2 processes. Report text in the final reply.

Inputs: your earlier delivery teams/team-b/runs/20260923-01/rti/ (RTI.tex, b2_family.py, logs/fo_rays.json, logs/b2_family.json: exact (B2) translation families C(tau) = E1 + tau v, L = U - tau, for levels H1-H4 and family A, on (0, tau0]; along ray H4 the axis cells c14 and c16 fail while their strips stay feasible); the master's NEW_ROUTES.tex (Theorem "Strip capacity of the available-centre set" and Corollary "A further finite coupling": vertical and horizontal centre strips are vertices with their exact capacities; a (vertical strip, horizontal strip) cell whose closed intersection with the centre region is nonempty is an edge of capacity one; every packing induces an integer flow); the ER6 audit (passed in the workflow prompt: use only what it confirms, and respect its repairs).

Task (one mechanism, falsifiable):
1. Implement the exact available-centre region and the bipartite strip/cell max-flow bound for near-axis squares (cores of side 64/65 or the exact core for the stated tilt bound; state it), for a GIVEN set of placed obstacle squares, with your own exact code (you may compare with the master's code but not import it).
2. Apply it to the named survivors: the seven tilted squares of each (B2) family C(tau) (ray H4 first, then H3, H2, H1, family A) at L(tau) = U - tau, for EVERY tau in (0, tau0] (the structure is affine in tau on the interval: prove constancy of the combinatorial structure or subdivide exactly), with obstacles as actual closed squares (and, separately, as 15/16-shrunk robust obstacles with rho as in ER6 if it helps). Ask: is the max flow of near-axis squares >= 10 (the ten axis squares of E1) for every tau? Also run at tau = 0 (E1 itself, must give >= 10 — negative control) and on E1V/E1R at V.
3. Deliver EITHER an exact stronger exclusion (e.g. "for every tau in (0, tau0], the seven squares C(tau) at L(tau) admit at most 9 near-axis squares of tilt <= t", a continuum statement with its exact certificate — this would show the flow coupling kills a family that TI/RTI levels H0-H4 cannot) OR an exact survivor (the flow is >= 10 along the whole family; give the flow certificate) — in which case STOP this tier and state the obstruction precisely; do not rename the missing global bridge.
4. Compare with the two whole-container line counts for the same obstacles (as in the master's comparison) and with your H4 capacities.
State precisely: the domain covered (a one-parameter family of seven-square configurations at L < U, not all packings), what it shows about the local question near E1, and what remains. No claim that all packings contain these obstacles.
Deliverables: RTI_FLOW.tex (compile in %TEMP%), exact checker(s) with PASS lines, claim.json (id TEAM-B-R02-RTIFLOW, status candidate) only for a proved statement, checkpoint.json. Final reply under ~600 words plus the full report text, with what an adversary should attack first.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
