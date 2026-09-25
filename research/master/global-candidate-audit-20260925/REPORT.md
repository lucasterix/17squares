# RR-087--090 — Global candidate analytic audit integrated; three scoped results admitted

25 September 2026. Baseline d1f5e1f955842af9975d8473a943edffb052773a.
Team A source/auditor/resolvers: 69c7e7bc3ecc9c718bae25e0c53e235441334c62,
run 20260925-08. Audit delivery a7cd9b8d, resolver delivery e1a55a66.
Read all full reports and the exact checker implementations; no vote-based admission.

## RR-087 — EXT46198 analytic implication sound; full independent sweep still pending

**Validity:** non-author analytic audit and resolver integrated; exact fixed-instance
input checks reproduced by master. **Category:** verification and interface repair;
conditional potential for a small global bound, not yet an admitted scalar change.

Items 1--8 and 10 of A-023 are sound: exact translated index preservation/D4
invariance, physical/unit scaling, closed orientation coverage including the
irrational diagonal endpoint, strict core containment, safe centre-domain direction,
closed-boundary charge extension, two-of-three mass counting, compactness and
independent-kernel use of the NEW domain. Master has read the complete derivations
and replayed the auditor's independently written exact checks unchanged.

**Item 9 is a real reusable-interface defect, not merely a cosmetic code issue.**
The inherited primary scanner defaulted --A to a larger parent side than the new
certificate's A. That shrinks the tested centre domain and is unsafe for a user
who omits --A. The frozen two ranges both explicitly used --A=99853/100000=c.A,
and their output parent_side is the same variable used in the domain calculation.
The independent resolver proved that data flow; master read it and replayed all
fixed-instance checks, including full row ID/threshold/range/command binding.
Thus this defect does not invalidate the actual frozen runs. It must be repaired
before reuse. L parsing also accepted trailing components; the actual frozen L
is valid and exact.

The resolver's corrected scanner is adopted as `scan_bounded_L_guarded.js`:
A comes from c.A, an optional --A must agree, L/A/bound use strict positive rational
syntax, L=A*bound and the counting threshold are checked, and complete requires
success over the requested range. The geometric body (lines 11--34) is byte-identical
to the previously audited body. Master reproduced one sensitive row without --A
and rejected the unsafe A plus four malformed L strings. No full sweep was repeated.
`inputs/resolve/audit46198-item9/check_item9.py` is the exact gate addendum for the
old frozen primary outputs; it verifies parent_side=c.A in both outputs and commands.
Do not reuse the old unguarded entry point as a general certificate interface.

`AUDITED_GEOMETRY.tex` now explicitly proves the concavity/centre-box and upper
semicontinuity boundary lemmas and the compactness step. It compiles cleanly.
This is an updated analytic manuscript, not a completed optimality proof.

**Still required:** full fresh independent 7853-row replay and reconciliation.
The row kernel computes minima but does not itself enforce the global threshold;
every row must be >=999907492 and match the new primary minimum. Full certificate
and kernel hashes, unique row coverage, complete status, actual resource totals
and all failures must be reconciled. The historical primary outputs do not carry
a scanner hash; an independent new complete run also removes reliance on that
execution-provenance assumption. At this team pin no full row output is delivered.
Do not reset the existing run or budget. If capped, preserve the prefix and report
actual completed rows, timing and a concrete remainder before any continuation.

## RR-088 — SHORT-C5 admitted

**Validity:** master accepted after full non-author proof/code review and fresh
unchanged exact replay. **Category:** method obstruction.

The five specified axis-parallel unit squares have exactly C5 at centre-distance
threshold sqrt(5)/2, with no threshold ties. The independent checker verifies
containment, all ten disjointness/distance comparisons, connectivity and the
expected five edges. It is consistent with the accepted SHORT-NEIGHBOUR theorem.
Only general bipartiteness/five-cycle-freeness is refuted; there is no claim that
these five extend to seventeen squares near U, and no new scalar bound.

## RR-089 — EXT-462-FIXED-CHARGE-CEILING admitted with exact scope and data label

**Validity:** master accepted after non-author audit, independent objection
resolution, full code/proof read and fresh exact checks. **Category:** method obstruction.

For the exact frozen centred function at physical side A*4.62, a strictly
contained axis-parallel parent P has C(P)=589901223 and M-17*C(P)=6970106565>0.
Any core, or union of cores, contained in P has charge at most C(P), by nonnegative
site/triple monotonicity. Hence no uniform parent-contained-core certificate using
this function can meet the required per-parent threshold. D4 images have the same
charge, so orientation reduction cannot avoid P. This is one legal parent, not
seventeen packed squares. Other weights, relative sites, rules, non-contained
disjoint charging sets and collective arguments are outside this obstruction.

The TeX wording now explicitly says **contained in the parent**. Source-only
labelling is recorded in SITE_SOURCE_ONLY.json and REPLAY.md without changing the
frozen file. The file's inherited `minimum_units` field is demonstrably false as
its uniform minimum: its own row-zero core at P has charge 396826169<999907492.
Its `bound=231/50` field is **uncertified, not refuted**; neither the auditor nor
this example proves that s17>4.62 is false. The raw data are a site/triple/weight
source only and must never be counted as a successful bound certificate.

## RR-090 — CLEARANCE-TRANSFER admitted in its conditional scope

**Validity:** master accepted after non-author analytic audit and direct master
review. **Category:** proof ingredient with negligible current numerical gain.

A D4-invariant nonnegative charge, uniform old-domain lower charge and projection
clearance g permit centre clamping for any enlargement d with sqrt(2)*d<g.
The transported closed cores stay strictly inside their original parents after
undoing each symmetry, so the charge count contradicts n*Gamma>M. All hypotheses,
especially D4 invariance and parent-contained cores, remain explicit. The new
exact independent data check finds minimum half-clearance 1/(2*10^12) in the
inherited catalogue. This is no material route towards U. It is not a dependency
of EXT46198. The interval-refinement identity is correct as an auxiliary lemma;
finer intervals do not escape the admitted frozen-function obstruction.

## Evidence and next decisions

Four independent small checkers were copied byte-for-byte and freshly run. All
mathematical output fields match their delivered records; only CPU time fields
are ignored where applicable. Source hashes and exact copies are in INPUTS.json;
REPLAYS.json and INTERFACE_PROBES.json state the actual scope. No search, tree,
old EXT461 sweep or full new primary sweep was repeated. Frozen prior packages
and team checkouts remain untouched. External weights retain their attribution
and license; this admission does not claim their discovery.

A-024 closes with revision 2, preserving completed evidence and exact reuse scope.
A-023 revision 2 continues the SAME independent replay/reconciliation under the
SAME limits, adopts the gate addendum and guarded interface, and does not assign
another analytic auditor. This is a next-intake contract, not a worker interruption.
A36 receipt is confirmed at 69c7e7bc; the next A37 receipt is not yet confirmed.
B's released branch remains f90b7b1e6953bf10a6665c488ae0659407641ca0, B29 unchanged.
Older SI4 and other pending master integrations are preserved.

**Accepted bounds remain 461300/99853 < s17 <= U.** The three admissions restrict
unproductive proof directions and validate a conditional lemma; they do not close
the near-U complement. **4.6198 remains a candidate** until complete independent
numerical admission. No optimality breakthrough is claimed.
