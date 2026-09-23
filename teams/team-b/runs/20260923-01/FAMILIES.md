# Team B family registry — run 20260923-01

States: active / audit-pending / blocked / finished / candidate. Families are
named for mathematical information. Adversary = a worker who did not author the
object. Evidence paths are relative to `teams/team-b/runs/`.

| Family | State | Current object | Blocked scope (precise) | Reopening mechanism | Workers this run |
|---|---|---|---|---|---|
| B-WP weighted unavoidable points | ACTIVE (priority, queue B-20260923-003) | WP147: s_17 >= 147/32 (1848 points); WP-1 repair; standalone proof | pure point-weight certificates cannot exceed 1192/256 = 4.65625 (producer's ceiling witness nu*(149/32) >= 17.0869; UNREVIEWED, not used as a lemma) | line capacities / structural facts added to the weights (hybrid certificates) — only after WP147 closes | `20260922-01/wpoint` (repair), `20260923-01/wp147-adv`, `20260923-01/wp147-guard-review` |
| B-LP translation elimination | BLOCKED (proved obstruction LPSUPPORT; Team A SOUND) | — | pair-supported angle-only certificates on boxes: need >= 45 pairs everywhere, >= 105 near common tilt, all 136 near the axis; none on boxes containing a vector congruent mod pi/2 to a packing's angle vector at L <= V (repaired (iv)) | positional domains supplied by another proved lemma; a proved branch-class reduction for >= 3 normal directions; an angle box with provably small hosting capacity plus a matching certificate | none |
| B-DTL single-direction transversal | BLOCKED (certified no-go <= 1 + sqrt(19/2) ~ 4.0822; Team A SOUND) | DTLCOMMON (thin) | any single-direction lattice/continuum count | none within the family (coupled versions only) | none |
| B-DTLC coupled incidence / probe rules | BLOCKED for container-free two-line rules (DTLC, DTLOFF; Team A SOUND for DTLC); OPEN for container-aware rules | DTLWALL candidate (internal adversary SOUND-WITH-REPAIR, minor) | R_perp feasible at 93/20 and R_off at 93417/20000 (anchored 46731/10000) for E1-class tilts; Team A's repaired P4: no argument valid on R1-R3 proves L > 93/20 on domains meeting E1's fold class | container-aware two-line rules (R_wall): exact witness below U, or a domain certificate with global centre combinatorics | `20260922-01/dtl-wall-adv` (done) |
| B-STRUCT void budget | ACTIVE again (coupling mechanism; local lemmas stopped at 85.0% of E1V's void) | FRAME, HALFVOID, MINRED, VOIDBUDGET (Team A SOUND); VOID2 (internal SOUND-WITH-REPAIR) | local single-contact lemmas: ~0.19 of E1V's void lies between same-orientation squares and cannot be forced locally | a coupling/rigidity mechanism across several contacts — delivered: TRANSINT (candidate; adversary SOUND, wording repairs; the 'first-order reduction' is only a conjectural next step); E1 is TI-tight up to inflation | `20260923-01/void-couple` (done), `20260923-01/void-couple-adv` (done) |
| B-M5 reflected probes m >= 5 (conditional) | FINISHED (queue B-20260922-001 rev 2) | M5..M12 conditional on D1-D3; contained in CM9's domain if CM9 is accepted | new count-only refinements inside the 9-degree cube | only with a concrete use in the > 9 deg domain (reusable: exact m = 10 positional obstruction; dense/wall-aware gap probes) | `20260922-01/m5-flow-adv-comp` (done: SOUND, test-suite repair) |
| B-CM9X actual chord mass beyond 9 degrees | candidate delivered (CM9X; adversary: SOUND except F1, a false scope sentence, withdrawn) | conditional wall constraint for m = 1; unconditional R4D obstruction for m >= 1 | arguments using line capacities in the four directions 0/45/90/135 deg + five-chain + inscribed boxes, for any m >= 1 wide squares | line capacities in ALL directions (the witnesses violate off-axis capacities: exact lines), or actual pairwise non-overlap, e.g. open lemma H16 | `20260923-01/cm9-evade` (done), `20260923-01/cm9-evade-adv` (done) |
| B-XA cross-audits of Team A | ACTIVE | TEAM-A-R02-FIFTEEN (one route) | — | — | `20260923-01/xaudit-a-fifteen` |

Inherited blocked/refuted routes (do not reassign): all-rotations-frozen MILP;
endpoint-phase lemma; Hessian-trace prohibition; 4.64 weighted-point cap as a
closure (the producer's new 4.65625 ceiling witness is unreviewed and not a
lemma); single-frame box relaxation beyond 7.46 deg; CM9's pinned lower profile
applied to unpinned squares (exact axis-parallel counterexample in the master's
replay).
