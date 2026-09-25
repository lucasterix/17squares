# RR-085 — CORE-BUDGET-SCOPE admitted; new global-candidate audit has started

25 September 2026. Baseline main a0672b064bfdd28f850aa7e7c3f2162f3f4fe27c.
Non-author source: Team A da99f4fa256101f55eb6d0561d4f8b8f12dee9e5,
`teams/team-a/runs/20260925-06/budget-audit/`.

## Decision and precise gain

**CORE-BUDGET-SCOPE is master accepted. Category: method obstruction / verification.**
The original COREBAR witness at L0=2337/500=4.674 satisfies every generic-phase
owner-count/exceptional-chord budget and every all-line hybrid budget specified
in CORE_BUDGET_SCOPE.tex, in both axes. The hybrid sums have uniform slack
strictly greater than 1/50 vertically and 1/100 horizontally. Full seventeen
square chord sums at x=1 and y=1837/500 instead exceed L0+1/125.

This is a nonpacking model with ten exactly axis-parallel and seven exceptional
squares. It was already excluded by stronger accepted information. Admission
adds a precise limitation of the named relaxation, **no new excluded packing
class, no scalar bound and no claim about the union of all accepted conditions**.
It does not show that all chord methods fail. The actual angle/position-dependent
near-square chords outside their core projections already escape the limitation.
A consumer must demonstrate new information in a named unresolved class before
any further search or densification. No seventeenth-square optimality conclusion.

## What the master checked now

The earlier RR-077 report triage left complete proof/kernel admission pending.
This checkpoint completes it:

1. Read the full original phase/hybrid argument and the complete non-author
   rederivation, including open-interior contacts, generic phase coverage,
   every envelope endpoint, continuum event completeness and precise model scope.
2. Read all of the independent Fraction / Q(sqrt(2)) implementation. Its
   arithmetic sign comparisons are exact; floats only report approximations.
   It constructs its own 61 vertical / 53 horizontal breakpoints, checks values
   and both one-sided limits, and uses the analytically proved affine intervals.
   Three-point affinity checks are controls, not a substitute for that proof.
3. Copied the independent checker unchanged from its immutable source and ran it
   once with fresh output. The result is **byte-identical** to the auditor's
   stored result. Runtime was under one second; no large geometry search.
4. Created a versioned producer checker with an explicit rejection of exceptional
   frames having smaller absolute coordinate z=0. The endpoint-continuity proof
   requires z>0. Every exceptional frame in the pinned input has z>0. The guarded
   checker reproduces the producer result **byte for byte**, and the exact maxima
   and full-chord controls agree with the independent result.
5. Confirmed the original witness hash and kept the admitted COREBAR containment,
   separation and nonpacking facts inherited; no repeated SAT or tree replay.

Replays:

```
python3 research/master/core-budget-admission-20260925/inputs/audit/audit_budget_scope.py
python3 research/master/core-budget-admission-20260925/check_budget_scope_guarded.py
```

These write beside the scripts; use a scratch copy preserving repository-relative
layout to avoid changing frozen output. The independent checker uses read-only
`git show` for its pinned old input blobs and requires the repository history.
No network access, downloads or disabled assertions are needed.

## Repairs and exact acceptance scope

- ATC supplies the owner chord lower bound. It is already a registered dependency;
  the revised manuscript also derives the elementary inequality explicitly.
- L0<U follows from the **E1 root enclosure**, not from the SAT separation checks.
  Add E1 to the dependency list and preserve the distinct provenance.
- The continuum envelope checker explicitly requires z>0 for exceptional frames.
  The independent checker evaluates one-sided limits directly; neither input nor
  any numerical result was changed by this guard.
- The auditor's supplementary small-tilt band experiment is retained with the
  unmodified output but is **not a separately admitted extension here**. The
  accepted statement is the original named phase/hybrid scope and controls.

The full English corrected manuscript is CORE_BUDGET_SCOPE.tex. Old files and
all team evidence remain unchanged. CHECKS.json records the exact reconciliation.

## Fresh push triage — receipt/start only

Team A's new main delivery is d2d6e47f7b915e9981198ed68df6ca8ed267797f.
Its A34 receipt and run 20260925-08 plan report A-023 full independent replay,
non-author analytic audit, and A-024 scope audit started. The copied new
certificate is byte-identical (SHA-256 55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056)
and the unchanged independent kernel is byte-identical (SHA-256
46da35473a7ca416e60ea60ac40dc6fb5af11f9192dfcb1a3bbdebd476a049df).
The actual report, row outputs and reconciliation are not yet delivered.
The fresh run uses two disjoint ranges [0,3927) and [3927,7853), which need not
match the primary split but must cover all IDs once at completion. --spot 0
selects no additional witness spot tests; it does not bypass row minima checks.

The team estimates its full replay may exceed the 100 aggregate CPU-minute cap.
No new cap or reset is authorized here. Retain any incomplete prefixes and
actual resource measurements for a later bounded completion decision. Receipt
and launch are operational information, not proof admission or a new RR result.

B's released branch remains f90b7b1e6953bf10a6665c488ae0659407641ca0. Its changed
-wip branch is not a released research delivery and was not treated as one.

## Next-run instruction

A-020 is already delivered and remains closed: revision 3 instructs citation/reuse
of the now-admitted precise scope, repaired E1 attribution and positive-frame
reuse guard, without another audit. A-023/A-024 continue unchanged under their
existing budgets. No running worker is interrupted and no fresh worker assigned
for this admission. B29 and B-004 rev11 are unchanged.

The accepted interval remains 461300/99853 < s17 <= U. **4.6198 remains a candidate**
until its own full independent replay, analytic audit and master admission.
