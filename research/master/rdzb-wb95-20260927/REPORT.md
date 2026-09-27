# RR-20260927-129: WB95 admitted after complete fresh bounded verification

27 September 2026. Baseline e2f480b595e70662bd62b0c1d80aaa1049f5c091.
No new released Team A/B delivery: A844153d3710d2ef0a13649e450917d1ebfd76c18,
Bb11d08c9459bd23dac81f1cb670b40ecacc98058. WIP is not a release.

## Ergebnis und Einordnung

**RDZB-WB95 — Teilbeweis, master accepted.** Jede Packung von 17
Einheitsquadraten in einem Quadrat mit Seite L<=11689/2500=4.6756 enthält
mindestens ein Quadrat mit unsigned tilt **strictly greater than 9.5 degrees**.
Dies gilt für alle Positionen, beide Vorzeichen, sämtliche Randkontakte und
jede Anzahl gedrehter Quadrate. Die Definition des unsigned tilt sowie der
vollständige Schluss aus den Integralzertifikaten stehen in THEOREM.md.

Zuvor war diese Aussage ein Teil des unzugelassenen RDZB-Kandidaten. Jetzt
sind ihre vier benötigten Integralintervalle frisch, vollständig und mit
gebundenen Eingaben exakt geprüft. Die global gültige notwendige
Winkelbedingung wird gegenüber CM9 verstärkt. Das ist kein neuer skalarer
Schrankenfortschritt und kein globaler Durchbruch:

    23099/5000 < s_17 <= U approximately 4.67553009360455095.

## Immutable evidence and independent scrutiny

The P8 plan, input snapshots and fresh runner were frozen before execution:
6f77f04c1018c8da9160e35b9d2cbc4dc4cb9add, followed by the actual changed-byte
rejection test correction at bb20a95200e6678dbbc4ac470f6af2056203ef6f.
The latter is the exact executed plan/code commit. INPUTS.json pins the
original independent numerical kernel, certifier and WB density to
1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb. The retained input bytes agree
with those original Git blobs. Discovery of the density was heuristic;
its claimed lower integral bounds now rely only on exact verification.

Inherited independent audit: original AUDIT_ZB A1--A5 and the producer's
analytic argument, retained and fully read in RR127. The master reconstructed
that analytic foundation at ab765a8534f0c07ff3bd670f07b9ec65df58de8d
(research/master/rdzb-foundations-20260927/FOUNDATIONS.md). The complete
independent exact numerical source was read in RR128 at
00a0c45ad9d97e9b8da0cc1d55d06e289f226c2e
(research/master/rdzb-code-review-20260927/CODE_ANALYSIS.md).
This admission combines that non-author analytic/method audit, master review,
and an entirely fresh numerical execution. It is not a new independent audit
of the wrapper by a newly spawned reviewer, nor a Lean formalization.

The prior RDZB-EXEC-01 objection concerned unbound historical checkpoints and
report-only acceptance. The new wrapper calls certify_chunk from each complete
root, uses no checkpoints or prior output records, compiles the bound source
bytes, checks density/code hashes, exercises actual modified-input rejection,
and requires complete ordered roots and successful exact inequalities. This
settles the execution obligation for the four named WB bins only. It neither
asserts historical misuse nor retroactively validates the other 37 bins.

## Performed finite verification

One process ran under the predeclared 900 CPU / 1080 elapsed-second caps.
Actual cost: 377.070592 CPU and 379.032132 elapsed seconds. Exit was zero;
RUN.err is empty. No rerun, resume, additional worker or public download.

| Closed angle interval (degrees) | Fresh roots | Exact accepted leaves |
|---|---:|---:|
| [0,6] | 512 | 3943 |
| [6,8] | 512 | 6218 |
| [8,9] | 512 | 15410 |
| [9,19/2] | 512 | 70800 |
| Total | 2048 | 96371 |

The same exact threshold 447/500 was verified in every root. Stored worst
values are strictly above that threshold. Exact root geometry, pass/failure
fields, leaf counts and hashes are retained in run/ROOTS.jsonl; expected
complete geometry is in run/EXPECTED.json. SUMMARY.json binds both files,
all source bytes and the executed wrapper. RUN.out retains execution progress.
These files are records of the fresh computation, not self-validating leaf
trees; the actual complete execution of the audited exact algorithm is the
numerical evidence. A chained hash alone would not establish its inequalities.

verify_fresh.py separately reconciles all 2048 records, rational closed
Cartesian root tiling, input/code hashes, successful leaf guards and totals.
Its output is REPLAY_CHECKS.json. Endpoint enclosure soundness is inherited
from the audited alternating-atan comparison actually used by the fresh
chunks; metadata checking is not misrepresented as a second geometric replay.
SOURCE_SCOPE_CHECKS.json records original-blob agreement and the two wholly
subsumed listed profiles. No previously accepted geometric certificate was
repeated. Existing frozen analytic/source evidence was reused.

## Why the finite computation proves the geometric statement

THEOREM.md gives the full short implication. The band density has total mass
16 in the container. A square of tilt<=9.5 degrees has weighted area at least
447/500. The admitted zone argument shows that at most nine squares can have
weighted area less than one: all their centres belong to nine open cells of
diameter less than one, whereas distinct square centres are at least one apart.
Consequently the sum of their weighted areas is at least

    17 - 9*(1-447/500) = 8023/500 = 16 + 23/500 > 16.

This contradicts disjoint interiors. It includes the angle endpoints and
boundary contacts. There is no assumption of exactly three or four exceptions,
no fixed contact pattern, and no theorem-strength unproved bridge for this
restricted conclusion.

## Relevance, overlap and remaining gap (P0/P5/P8; O4/O5/O6)

CM9, H16-R3, H16W105, F15 and FC1-RANK remain valid and are reused. The uniform
all-9.5-degree ambient angle vector passes those named scalar necessary
conditions (RR127), but is now ruled out for any centres. This proves a
stronger pure-angle restriction; it does not produce an actual packing
witness surviving all other accepted geometry. Total overlap with the union
of every admitted positional theorem is not fully classified. In particular
k<=2 already overlaps accepted exclusions, and k=4 with maximum<=13.5 is
already covered by C13-T135.

At every k, including k=7, the closed low-angle class max(tau_i)<=9.5 is now
excluded. The entire k=7 class is NOT excluded. The known construction E1
has larger angles and remains outside this theorem. The region containing
an angle greater than 9.5 degrees remains the explicit complement of WB95.
No confinement to E1, improvement of U, stronger unrestricted scalar lower
bound, global coverage ratio or optimality follows.

In the pinned 60-profile spec, zero-based orthants 19 and 22 are wholly
subsumed by WB95 (regardless of the weight originally used to prove them).
Low-angle portions of other orthants also follow. Full RDZB remains candidate:
37 other bin obligations and applicable profile-consumer reconciliation are
not admitted here. Do not keep saying that every RDZB numerical exclusion is
still unadmitted, and do not mark all sixty accepted from these four bins.

## Decision and next safe intake

Admit RDZB-WB95 as a separate theorem, using the admitted analytic chain;
keep full RDZB candidate with this accepted subdomain. Close this fresh
four-bin run permanently; reuse it without another scan. A012 stays closed,
revision7 in queue A56, with the exact cutoff and evidence for the next normal
intake. A030/A031/B016, their inputs/caps/priorities and Team B queue39 are
unchanged. Team starts are not inferred from delivery; prior receipts remain
A44/B35. No new worker, automatic wake-up or interruption.

Before any further RDZB computation, identify a named remaining profile with
maximum tilt>9.5 and additional applicability, compare it against admitted
scopes, and state its exact unproved bin obligations and resource estimate.
Only a bounded source/metadata relevance comparison may follow automatically;
new geometry needs its own explicit P8 decision. Do not sweep the remaining
37 bins simply because four passed. New substantive team results, especially
better packings and many-angle constraints, take priority. SI4/CUT3 gates,
construction STOP rules and all other pending/deferred reviews are preserved.
