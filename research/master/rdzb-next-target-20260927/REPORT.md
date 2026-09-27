# RR-20260927-130: remaining RDZB targets compared; no new geometry

27 September 2026. Baseline eef29280d57e6103a0ec36225ee01b0b4eb01ece.
Released Team A/B heads remain 844153d3710d2ef0a13649e450917d1ebfd76c18 /
b11d08c9459bd23dac81f1cb670b40ecacc98058. No new delivery or receipt.
This completes the bounded source/metadata step retained after RR129, under
10 CPU seconds and 15 elapsed minutes. No geometric kernel, archive, solver,
previous accepted-bin replay, additional worker or external search was used.

## Einordnung

**Kein belegter zusätzlicher Packungsausschluss.** WB95 bleibt der zuletzt
zugelassene Teilbeweis: mindestens ein Winkel ist größer als 9,5 Grad.
Hier wurden ausschließlich zwei mögliche Fortsetzungen mit ihren exakten
fehlenden Voraussetzungen und Kosten verglichen. Die Aussagen über zusätzliche
Winkelprofile sind bedingt und bleiben Kandidaten; es wurde kein weiterer
Integralbereich verifiziert. Die globalen Schranken bleiben unverändert:
23099/5000 < s17 <= U. Dies ist eine begrenzte Forschungsentscheidung, kein
neuer Beweis oder Durchbruch.

## Exact target comparison

Use the admitted WB density and base integral bound 447/500 through 9.5
degrees (RR129). Two additional reported bins would suffice for a meaningful
rank restriction, rather than repeating the four admitted bins:

| New closed degree bin | Required integral lower bound | Reported independent leaves |
|---|---|---:|
| [19/2,39/4] | 869/1000 | 20366 |
| [39/4,99/10] | 853/1000 | 14753 |

Total: 35119 reported leaves, 1024 fresh roots. The independent original
jobs/source are at 1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb. Exact paths,
thresholds and source digests are retained in TARGET_CHECK.json. The same
WB weight and audited exact kernel as RR129 would be used. The source/weight
snapshots and their identities are already frozen in the WB95 package.

The old cumulative run log adds 137 elapsed seconds for these two jobs.
This is historical reported cost, potentially involving saved progress;
it is not a fresh runtime guarantee. A new P8 plan would require its own
caps and complete fresh root coverage with bound code/weight/thresholds,
no unbound checkpoints and fail-closed output acceptance. The old compressed
execution summaries were NOT opened or used to establish inequalities.

If, and only if, both new bounds are admitted, every square of tilt<=9.9
would have integral at least 853/1000, and every square of tilt<=9.5 would
retain the stronger 447/500. With at most one tilt above9.5, the total
possible deficit is at most

    147/1000 + 8*(53/500) = 199/200 < 1.

The admitted nine-zone implication would then exclude the complete class
max tilt<=9.9 and second-largest tilt<=9.5, for arbitrary k and centres.
This is the pinned profile41 (zero-based); profile40 is a subset. Profile39,
with at most eight exceptional angles and at most three above9.5, also follows:

    3*(147/1000) + 5*(53/500) = 971/1000 < 1.

More generally let k count tilts>1/64 rad and r count tilts>9.5 degrees.
All tilts<=9.9 are below the admitted zone threshold12.5, so j=0. The
conditional necessary inequality would be

    106 min(k,9) + 41 min(r,9) >= 1000.                 (*)

Proof: only min(k,9) terms can contribute; each contributes at most106/1000,
with at most min(r,9) terms receiving the additional41/1000. Near-axis
terms have no deficit by the admitted WB-A lemma. Replacing the actual
nonnegative deficits by these maxima can only increase the sum, which
must be at least one. No reported numerical bound is silently promoted here.

Thus, CONDITIONALLY, max tilt<=9.9 would be impossible for k<=6; k=7 would
require r=7, k=8 would require r>=4, and k>=9 would require r>=2. These are
scope consequences, not presently admitted packing restrictions. They give
concrete prospective consumers, but no team has requested one as a current
load-bearing dependency.

## Larger comparator and limits

The profile34 target, at most seven exceptional angles with maximum<=12
and second-largest<=9.5, needs eight additional WB bins, from9.5 to12.
Their exact endpoints/thresholds are in TARGET_CHECK.json: 79810 reported
leaves and 4096 fresh roots. Historical cumulative cost increments total309
seconds, subject to the same uncertainty. Its conditional deficit is

    167/500 + 6*(53/500) = 97/100 < 1.

The two-bin target is therefore the smaller named option, whereas the
eight-bin comparator reaches12 degrees within k<=7. Neither closes all k=7,
reaches the large-angle E1 configuration or yields a scalar bound. No inference
about the entire remaining37-bin campaign is made from these estimates.

Even the two-bin candidate does NOT raise the universal maximum-angle cutoff
to9.9: nine deficits at147/1000 sum to1323/1000>1. Likewise two at9.75 plus
seven at9.5 yield251/250>1. These are limits of those particular upper-deficit
calculations, not feasible packings or universal ceilings on the method.

## Accepted-scope comparison and checking performed

An ambient angle vector (9.9,9.5,...,9.5) satisfies the admitted WB95 necessary
condition and the older named scalar width/rank screens, by the RR127 strict
9.5-degree estimates and monotonicity. It has k=17 and is outside the C14/C13
hypotheses. Its conditional exclusion would add a pure-angle restriction.
No centres are supplied and total novelty against all accepted positional
geometry remains unknown. The k<=2 and relevant C13 overlaps are preserved.
E1 remains outside all these targets, as in the previously checked profile
comparison. Existing low-angle admissions are not rerun.

check_targets.py reads and hashes only four immutable text blobs: original
job list and spec, consolidated dependency table, and original run log. It
reconciles endpoints/thresholds/counts, the exact selected profile identities,
all displayed rational sums, and the conditional integer consequences(*).
It executes zero geometric calls and opens zero compressed archives.
TARGET_CHECK.json is a reproducible metadata/conditional-arithmetic result,
not a numerical certificate of either new integral bin.

## Decision

The requested comparison is complete. Prefer the two-bin rank target over
a full37-bin sweep IF an explicit P8 resource/relevance decision is made.
Do not authorize or launch it automatically. Preserve the eight-bin target
only as a documented comparator, not a queued escalation. No new worker or
reporting assignment; A012 stays closed, revision8 / queueA57. A030/A031/B016,
B39, SI4/CUT3 gates and independent construction remain unchanged.

Further RDZB geometry stays deferred until a named current consumer or a new
master P8 decision warrants it. A new decision must name the exact useful
scope and complement, all dependencies, code/weight pins, quantitative CPU /
elapsed caps, full fresh coverage and stop rule. Do not repeat this comparison
on unchanged inputs or open old archives simply because another heartbeat
arrives. New substantive team deliveries and independent many-angle proof
mechanisms take precedence. WB95 remains admitted; full RDZB remains candidate.
