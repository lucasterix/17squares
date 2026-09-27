# RR-20260927-123: SI4 cost gate and a finite-catalog selection limit

27 September 2026. Baseline 570e09e009a070e0235ed8da8cdf37521f84cc2b.
No new released A/B commits. This completes the earmarked metadata-only
assessment. **Categories: Absicherung / technical planning, plus a precisely
limited obstruction to improving the frozen catalog by selection alone.**
O4; P0/P2/P8. No geometric tree is executed, no new case is admitted and no
global bound changes: 23099/5000 < s17 <= U.

## Exact accounting of the existing sufficient ledger

Every selected job's root and leaf counts match its pinned summary and
designated A execution record. Each size/digest matches its expected manifest.
These are exact counts of reported artifacts, not new verification of their
geometric correctness and not elapsed-time predictions.

| Kind | Jobs | Reported roots | Reported leaves | Compressed certificate bytes |
|---|---:|---:|---:|---:|
| Singles | 24 | 757 | 10,136 | 42,618 |
| Pairs | 132 | 7,422 | 557,891 | 3,883,258 |
| Triples | 66 | 29,285 | 28,292,106 | 419,789,908 |
| Total | 222 | 37,464 | 28,860,133 | 423,715,784 |

The completed named single/pair chain accounts for 906 of those leaves and
71 roots. All other 220 jobs account for 28,859,227 reported leaves and
37,393 roots. This does not erase existing historical executions or the
partially completed content-binding work; it says only they have not all
received a new full master geometric replay.

125 jobs have fewer than 1000 leaves each; together they contain only 25,413
reported leaves. By contrast, 37 jobs above 100,000 leaves account for
27,565,917. Successively checking tiny jobs would leave the dominant task
essentially intact. No job count is a completion percentage for the packing
problem, and the small recent replay is not a runtime calibration for triples.

## What merely selecting different stored certificates cannot remove

The checker forms the complete catalog of designated reported-complete
decoupled R2/R3 single, pair and triple records in the previously pinned
execution extraction. It preserves the original stream precedence. It then
checks every one of the 2600 signed target multisets for a complete proper
signed submultiset, not merely the jobs selected by the current ledger.

Exactly **66 target keys have no single or pair in this catalog**. Each must
use a triple with the same signed multiset under this particular consumer.
There are 54 keys with one stored option, ten with two and two with three.
Taking the minimum reported leaf weight among each key's options and summing
gives **28,289,042**. Distinct target keys require distinct triple keys, so this
is an exact lower bound on triple leaf weight for any cover using this frozen
catalog and the signed-submultiset rule. The current choice is only 3064
reported leaves above this floor.

This is not a lower bound on proof complexity, runtime, every possible
certificate, a coupled model, combinations of partial jobs, or a new analytic
argument. It does not imply that a large fresh replay is necessary: historical
executions may be reusable after their input and coverage chain is proved.
It does show that relabelling/reselecting the present complete decoupled
records alone cannot eliminate the principal recorded triple workload.

The four largest unsigned triple families account for 25,360,494 leaves:

| Typed cells | Reported leaves |
|---|---:|
| (0e111e11, 0e111e22, 0e111e22) | 8,617,314 |
| (0e001e22, 0e111e11, 0e111e22) | 6,721,478 |
| (0e001e11, 0e111e22, 0e111e22) | 5,413,560 |
| (0e011e22, 0e111e11, 0e111e22) | 4,608,142 |

These identify concrete targets for a genuinely different geometric
constraint. They are not declared impossible without their missing proofs.

## Relevance of the new rectangle candidate

A031's unsigned-cell capacity rule remains audit-pending. Even if admitted,
it removes only **56 reported leaves** from the old sufficient ledger, of
which eight have already been replayed. Its 70 target keys do not intersect
any of the 66 catalog-forced triple targets. Thus the immediate future saving
would be only 48 leaves. Its general correlated-coordinate idea may be useful,
but no major SI4 cost gain follows from its current application. Preserve the
small existing audit brief; do not enlarge it or start another worker.

## Decision and exact continuation

The next step is **provenance before computation**. Read the original round-2
input-stability and kernel-B view records for the largest selected old triple
below, and establish whether the historical full execution is already bound
to its exact certificate, summary and single F-inputs. In particular inspect
the immutable merge manifest, r2_integrity.py, logs/stability.log, kB_views.py
and the relevant original output. Do not infer this link from aggregate
agreement alone. A missing log or binding is recorded as a gap, not repaired
by silently launching a full replay.

Target: mtriples_04_0e001e11-0e111e22-0e111e22_pmp, round-2 pin
cff8876fbd67862d0ec15985aa9881faf0eb2a80, 1036 reported roots and 1,297,044
leaves. The exact digest and execution-record index are in COST_CHECK.json.
This bounded source-chain examination changes the possible integration cost;
rechecking another eight-leaf job does not address that question.

No all-222 campaign, fresh large triple, solver, mesh or new spawner is
authorized by this checkpoint. Any large replay needs a separate P8 decision
with identified remaining input gaps and an explicit numerical budget.
Priority remains A030/B016 and new information for the many-tilt complement.
A007 stays closed with a citation update; A030/A031/B016 retain their inputs,
revisions and caps. Full SI4/C14, k7 and OPT remain open. All prior backlog
and construction STOP gates persist.
