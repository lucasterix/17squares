# Worker prompt: tls — tight-line slot capacity with actual obstacle squares (B-20260924-009, session 1)

Queue task B-20260924-009 revision 1 (master `d17ef22`, queue revision 12; strategy
`research/master/proof-strategy-20260924/REPORT.md`; gate `templates/EXPERIMENT_GATE.md`).
Proposal geometry-1 of the design record `../design-wave11/DESIGN_RESULT.json`
with both judges' required changes. Launched by the Team B spawner on 2026-09-24.
To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B research worker `tls`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\tls\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md, teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md; then `git show origin/main:research/master/proof-strategy-20260924/REPORT.md` and `git show origin/main:templates/EXPERIMENT_GATE.md`. No git mutations; stdlib Python exact arithmetic (Fractions; rational tan(theta/2) rotations), explicit raises; Node for float discovery only; newline='\n'; checkpoint.json; <= 3 processes. Report text in the final reply.

Accepted facts (queue 12): 461300/99853 < s_17 <= U; CM9 (tau1 > 9 deg), F15 (tau3 > 1/64), H16-R3 (tau2 > 5.79 deg), H16W105 (tau3 > 2.9415 deg), SI20, scoped C14. k = #{tilts > 1/64 rad}; C14 is k = 3; E1 has k = 7 (ten axis squares, one at ~36.62 deg, six at ~39.80 deg). Team A works on C13 (k = 4): T12-RC (all four tilts <= 12 deg, candidate) and c13-t14 / PIN' (valid up to 17.45 deg). Count any new coverage ONLY above Team A's certified thresholds, and coordinate through the spawner/master (report it; do not duplicate).

Idea (design proposal geometry-1): for a rational w0 >= cos(1/64)+sin(1/64) (e.g. 10156/10000; well below 1.0958768), put A = w0-(w0^2-1)/2, l = 1+w0-w0^2, T = 2A+3l-L > 0. Tight horizontal quadruples are y_b = A+(b-1)l-s_b with 0 < s1 < s2 < s3 < s4 < T (monotone offsets), likewise vertical.
- Lemma TLS (prove it self-contained from the accepted H16 chord lemma, Lemma A of H16.tex at 370fcae, admitted with H16-R3/H16W105; it is the r = 3 no-disk case of the line-deficit mechanism of the master's DEFICIT_SATURATION.tex, which is under a separate audit — cite, do not depend): for the squares F of width <= w0 and the other closed squares O, for every tight quadruple, |F| <= sum_b sum_sigma floor|sigma| over the components sigma of (0,L) x {y_b} minus the union of O; same vertically.
- Deep-band lemma (valid for every tilt): a square of tilt theta and centre height c has chord > L-4 exactly for |y-c| < lambda(theta)/2 with lambda(theta) = cos+sin-(L-4) sin(2 theta); prove the claimed consequences (every obstacle forces a loss in some window per direction) with exact constants (the judges note the outer margin is not binding and the gap-only one-body threshold is ~1.0301, not 1.02997 — recompute exactly).
- Domino threshold theta_D(L) = arcsin(1/(L-3)) (a heuristic; E1's lone square at 36.62 deg is within 0.02 deg of theta_D(U)).

Session-1 deliverables ONLY (no C13 exclusion claim in this session):
1. Controls first: E1 (exact in K via teams/team-b/runs/20260923-01/rti/kfield.py at 2781838, copied with attribution) and E1V (rational at V) with F = the ten axis squares: min over tight quadruples of the TRUE capacity >= 10 in both directions (record whether = 10); the one-body corollary reproduces its exact threshold; mutation tests.
2. FIRST main deliverable — exact evader test: build exact rational configurations of four actual obstacle squares (two edge-adjacent pairs at tilt 38-45 deg; hole-placed obstacle seeds analogous to Team A's actual 14+2 cross-pair packings `git show origin/codex/team-a:teams/team-a/runs/20260924-01/adversary-rks1/pack16/*.json`; anti-monotone window slivers; perpendicular dominoes) at L in {461300/99853, a rational just below U, V}; check exactly: disjointness, containment, and TRUE capacity (with x-positions) >= 13 for EVERY tight quadruple in BOTH directions simultaneously. Any passing configuration is an exact obstruction: TLS cannot exclude C13 at that tilt profile (a relaxation witness, not a packing). Record the smallest max-tilt at which evaders exist.
3. The deep-band lemma and Lemma TLS written with quantifiers and closed/open conventions (TLS.tex).
4. A discovery-only theta* scan (float, <= 3 Node processes, pinned seeds, deterministic budget) over tilt bands 14-45 deg; every apparent evader re-checked exactly.
5. Explicit k = 7 assessment: what TLS can and cannot say for E1-like clusters (seven tilted squares); state why the blocked single-direction no-go (<= 4.0822) does not transfer (TLS uses 13 narrow squares).

Experiment gate (fill in TLS.tex / REPORT before the scan): target, purpose (applicability to k = 4 and the k = 7 assessment; relation to E1 at equality), added information vs accepted exclusions, cheap rejection (controls, evader test), pilot limit (fixed number of scan starts and evaluations, chosen before running), success, scale decision, reopening condition. Stop rule: if exact evaders exist with tau1 <= 14 deg, TLS adds no coverage beyond Team A — deliver only the lemmas and the obstruction.
Deliverables: TLS.tex (compile in %TEMP%), tls_exact.py (exact chords on rational lines, true capacities, exact event-point enumeration of tight quadruples via a monotone-offset DP in both directions), controls, evader JSONs, scan records, claim.json (candidate) only for proved lemmas, checkpoint.json. Final reply under ~700 words plus the full report text, with what an adversary should attack first.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
