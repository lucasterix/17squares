# Fourth watchdog review: pinned summaries and a bounded FC1 comparison

24 September 2026. Baseline main: 833d690885ca82a43e41a81cd81bea33d2e3b92f.
New Team A delivery: f70406c3dcf5c611817251363d11cee0abb18b89.
Team B remains 2aa767005e6283eafeb351d6904dbf6f92c9ecb0; WIP is not a release.
Source commits and file hashes are in PROVENANCE.json.

**No accepted bound changes: 461300/99853 < s17 <= U. No new geometric
exclusion or complete C14/si4 admission.** The useful new conclusion is that
FC1-RANK adds no rejection on the specific 339-point residual collection tested
here, throughout the currently unresolved container-side interval.

## Delivery versus research result

A16 is acknowledged in run 20260924-11. The commit contains intake, a plan,
worker rules, the GM-v2 brief and launch code. GM-v2 and its non-author check
are launched; no finished map/check result is present in this commit. Existing
si4 verification/closure, interaction and C13 work are adopted. Do not read
the launch's future-tense result description as a delivered theorem.

The generated launch RULES still contain obsolete blanket candidate labels
for CM9/WP147/F15, despite the correct current HEAD block. At the next safe
planning boundary, remove that contradiction and defer claim statuses to the
pinned canonical registry. Do not rerun accepted audits or interrupt workers.

## RR-20260924-015: released summary-level checks

Validity: **master accepted only for the finite summary properties checked
below**. Category: **verification / Absicherung**, with infrastructure as a
secondary contribution. This continues RR-20260924-008 and P1/P5 on O4.

The release team-a-c14r2-20260924 contains an uncompressed tar of 802,375,680
bytes, reported SHA256 fcc1dd984cc5da7d18c7dddf0048f9c9fd138151953ecc479814b4fea760de86.
The full tar digest was NOT independently recomputed. Its metadata is saved.
Instead, acquire_summaries.py explicitly fetched just the eight summary members
using byte ranges: 15,396,596 bytes including their tar headers. Every header,
length and raw member digest matches the immutable Git manifests. Offset
calculation is merely a retrieval optimization; mismatched bytes are rejected.
Deterministically compressed copies are in release-inputs/, with both raw and
compressed hashes in ACQUISITION.json. No credentials or signed access URLs
are stored. The offline checking scripts do not access the network.

check_open_membership.py is a fresh master implementation, informed by reading
the producer and independent auditor's code but importing neither. It loads
all 8,606 summary jobs, rejects duplicate keys and mismatched data, reconciles
the six named class lists with the pinned residual ledger, and enumerates all
matching injective assignments rather than trusting a supplied assignment list.

Fresh exact results:

- All 1,017 recorded V/C/U points satisfy the true angular cut. Each relevant
  projection lies strictly in a matching open summary box, including all
  matching repeated-label permutations at its evidence level.
- There are 3,051 single-slot and 912 higher-job assignment checks.
- Each of the 339 U-level points survives every applicable keyed summary job
  of its named orbit and L1/L2 level. L1 excludes coupled jobs; L2 includes them.
- The listed L2 residual boxes reproduce 2,483 removed / 149 reduced / 33,516
  unchanged. The listed L1 side-check boxes reproduce 48 reduced / 560 unchanged.
  Strict versus closed cut endpoint conventions give the same classification
  on these boxes. This does not change the original theorem's strictness.
- Five targeted mutations are rejected: point outside the cut, point inside
  the cut but outside an open leaf, wrong classification count, missing summary,
  and changed compressed bytes.

Exact scope matters: these checks concern the manifest-pinned summaries and
listed residual jobs. No geometric certificate tree was replayed; no certified
box file was scanned for point avoidance. Inferring that open boxes are disjoint
from all certified leaves still requires the separate tiling/coverage evidence.
The complete merged geometric certificate remains a candidate. Points here
are not actual packings or feasible points of the full geometric relaxation.

Decision: retain the closed P1 cut experiment and reuse this now-accessible
snapshot. The next master step is a bounded certified-box/tiling reconciliation
using the already delivered coverage audit, followed by whatever complete
analytic/code/coverage admission is still needed. Do not ask a team to recreate
these summaries or repeat their original audit. Do not use mutable work4 files.

## RR-20260924-016: FC1-RANK on the existing residual points

Validity: **master accepted for this exact finite comparison**. Category:
**no demonstrated additional gain / kein belegter zusätzlicher Gewinn**, a
useful P0/P2 stopping decision relevant to O4. It is not a refutation of FC1-RANK
or of methods that add genuinely new shared-placement constraints.

check_fc1_survivors.py independently reads the pinned U-level points. For each
of the 339 points it proves, by rational arithmetic, that the three exceptional
widths pass the exact CM9/H16-R3/H16W105 rank thresholds and that

    2 + 1/w_1 + 1/w_2 + 1/w_3 < 461300/99853.

These are the three largest widths for ANY permitted near-axis angle completion:
each exceeds 21/20, whereas every one of the fourteen near-axis widths is at
most 1+1/64=65/64. Signs do not change the coordinate widths. Thus FC1-RANK
rejects none of these points for any L in (461300/99853, V], not just at V.
FC1_SURVIVOR_CHECKS.json records exact per-orbit maxima and positive margins.

The collection has 211 L2 sign-class points (constant si12: 137; moving si4: 7;
moving si138: 67) and 128 L1-only side-check points (si111: 8; si120: 48;
si185: 72). These are counts of recorded angular classes, not global progress
percentages or claims that these are the latest residuals after every later
candidate certificate. In particular, si4's newer completion is still awaiting
its own released verification and admission.

The earlier exact FC1 examples outside the three scalar screens remain valid.
Today's more relevant comparison shows they do not translate into removals
of this pre-existing difficult collection. All earlier necessary conditions
remain in force. The joint rank inequality is an additional condition, not a
replacement for the separate rank tests (see review 03's ADDENDUM.md).

Decision: this bounded fixed-collection comparison is now delivered by master.
Team A should not repeat it. Finish the already running compact GM-v2 integration
and its non-author consumer check, preserving their own distinct controls. The
interaction worker should focus on a new necessary shared-centre/orientation/
identity constraint or an exact obstruction to a precisely stated stronger
model. No deeper cut-only search or larger tiling follows from this null result.

## Publication and remaining work

The A17 next-run amendment supplies these frozen results and eliminates a
duplicate comparison; B14 remains unchanged. Preserve all active workers.
Si4, GDEF addenda/FD2, RDZB foundations and the P10 operational repair retain
their previous pending status. The watchdog cursor advances only to the pinned
A delivery actually inspected; later pushes remain for a later review.

Replay, offline, from the repository root:

    python3 -B research/master/watchdog-review-20260924-04/check_open_membership.py
    python3 -B research/master/watchdog-review-20260924-04/check_fc1_survivors.py
    python3 -B research/master/watchdog-review-20260924-04/check_mutations.py

No unchanged accepted full certificate has been rerun. The separately named
acquisition script uses the network only when deliberately invoked to acquire
the pinned release members; it is not part of these proof checks.

German assessment: **Absicherung** der früheren Winkelschnitt-Entscheidung und
**kein belegter zusätzlicher Gewinn** durch FC1-RANK auf dieser konkreten
Restmenge. Wir wissen jetzt genauer, welche günstige Zusatzbedingung dort nicht
ausreicht. Gemeinsame Lageinformation bleibt das nächste mathematische Ziel;
die globale Schrankenlücke ist unverändert.
