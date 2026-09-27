# Old ATC tilt-point replay: relevance gate, no new exclusion

- Review RR-20260927-133, 27 September 2026.
- Baseline 06f38f2dba9ba4d0ad3d942988c81c9dd9c36bff; no new released
  Team A/B delivery or receipt.
- Source 1be0956d81204ec5c2e43305dadb2a8391a5b620,
  teams/team-a/runs/20260924-08/{interaction,xaudit-interaction}.
- Retained item: ATC-SI12-POINT-INTEGRATION, originally triaged in RR020.
- Validity: exact scope comparison completed; remaining point/model claims
  remain independently audited candidates, not master-admitted executions.
- Category: no demonstrated additional gain; secondary verification.
  Obligation O4, examination P0/P5/P8, dispatch A014.

## Scope comparison

The original point claim has twelve labelled instances: four SI12 sign
pairs at m0=m1=497689/1280000, cell 0102, and eight SI20 instances in
cells 0101 or 0202. All require the stated constant C14 typing at L<=V,
with exactly three exceptional squares and fourteen near-axis squares.

For actual packings, eight SI20 instances are consequences of the already
accepted C14-SI20-FULL. The SI12 minus/minus instance is also already covered:
its point is precisely the upper closed corner of the admitted ATCBOX77
interval [492689/1280000,497689/1280000] in each angle coordinate. Boundary
contacts and endpoint membership are explicitly included in that theorem.
No geometric replay is needed to obtain these nine corollaries.

The three other labelled SI12 cases (++),(+-),(-+) are not shown here to
follow from an admitted theorem. The last two are related by exchanging
the two equally tilted squares of the same cell. No spatial reflection of
SI12 is used to identify ++ with --. The new SI12 singles theorem retains
cell 0102 with both signs, so it does not close these cases.

This is a comparison with the relevant accepted union, not a global
non-subsumption assertion. Other geometric theorems might cover additional
parts, but no such implication has been established in this review.

Crucially, exclusion of actual SI20 packings does NOT prove emptiness of
the weaker T-only relaxation. The original source makes both claims.
Its alternative model-empty certificate remains separate, even when its
actual-packing corollary is already accepted. SCOPE_CHECK.json keeps this
distinction explicit and does not promote all twelve model statements.

## Completed bounded source review

Read tp_point.py, tp_general.py and the entire independent xa_tp.py, the
original exact claim, full non-author report and its explicit launcher.
Eight immutable source files are pinned, and the five relevant original
producer/auditor pin entries match. The exact comparison reconstructs the
twelve inputs from the eleven-job audit launcher plus its separately stated
minus/minus call; it proves the closed-corner relation with rational numbers.

The three algorithms use necessary single-square anchored slot inequalities
and exact two-square separating-axis tests. The producer refines centre
quadtrees implicated in potentially separated pairs. The auditor instead
bisects the longer side and removes boxes with no possible partner. The
reported invariant retains the centres of every feasible pair in the two
current box unions. Source inspection found no need to change the admitted
ATC lemma or the accepted ATCBOX77 proof.

This is not full standalone point-code admission. Imported geometry/typing
helpers and the exact historical executions/controls have not all been
integrated here. No original search, positive-control campaign, ATCBOX77
certificate, SI20 certificate or SI12 single certificate was rerun. The
non-author report gives historical SI12 times 92/55/130/142 seconds for
--/++/+-/-+; these are source reports, not new measurements or runtime
guarantees. Merely printing EXCLUDED or completing the launcher would not
supply the missing executed-input and analytic integration.

## Decision and reopening condition

Do not spend a new replay on the already implied minus/minus point or on
the eight accepted SI20 packing cases. Defer the full old point algorithm
admission and the remaining three labelled candidates for relevance.
Without a named consumer, two additional sign classes at a single tilt
point do not justify another historical replay campaign while the useful
uniform and many-tilt gaps remain open. This is resource triage, not a
counterexample or a mathematical impossibility result.

Reopen only for a concrete unresolved consumer requiring one of the
unadmitted point/model statements, or a specific correctness objection.
Then identify the exact sign representatives, imported helpers, controls,
complete geometric implication and input-bound bounded execution plan.
No repeat source comparison merely because another heartbeat arrives.
The old interval pilot stays STOPPED; this decision does not authorize
deeper trees, more lines, pair tiling, or another worker.

A014 receives this gate in revision12, queue A59, preserving its other
DEFER conditions and existing candidate dependencies. A007 stays closed
revision25, A030/A031/B016 and B40 are unchanged. The retained item moves
to deferred with these exact inputs and continuation point. No new claim
is admitted, no residual SI12 multiset is closed, and both scalar bounds
remain **23099/5000 < s17 <= U**. Whole k7 and OPT remain open.

## German assessment

**Kein zusätzlicher Packungsausschluss:** Neun der zwölf alten Punktfolgen
für tatsächliche Packungen sind bereits durch angenommene Sätze abgedeckt.
Drei bezeichnete SI12-Punkte bleiben Kandidaten; zwei davon unterscheiden
sich nur durch die Benennung der Quadrate. Deshalb wird die alte Punktprüfung
ohne konkreten neuen Verwendungszweck zurückgestellt. Das spart Wiederholung,
ohne die noch ungeprüfte Aussage über das vereinfachte Modell als bewiesen
auszugeben. Die globale Beweislücke bleibt unverändert.
