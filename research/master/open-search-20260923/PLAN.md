# Outcome-open packing research: plan and operating contract

The primary question is to determine s_17 exactly. The established construction
gives s_17 <= U; equality with U is a testable conjecture, never an assumption.
The user's outcome-open instruction supersedes any earlier requirement to find
only an affirmative proof of that equality. A certified smaller packing is a
valid major result, though it does not by itself determine the new optimum.

## Three persistent tracks

1. **Construction:** seek actual admissible packings with L<U, across different
   arrangements, angles and contact structures. Team B leads a protected search
   family and maintains multiple formulations. Team A audits candidate geometry
   and exact side comparisons. The master does not launch a third spawner.
2. **Lower bounds:** prove universal lower bounds independently of which
   construction wins. Continue weighted points, actual-square geometry and
   structural exclusions, preserving each domain and every dependency.
3. **Closure:** keep an explicit ledger of the complement not excluded by
   accepted results. A proof of the optimum requires an exhaustive argument
   matching a certified construction, at U or a different exact value L_*.

No fixed worker quota is imposed. At each planning boundary the spawner must
record actual constructive work, its resources and next falsifiable experiment,
or a concrete operational blocker and resumption action. Elegant reductions
must not consume all capacity while construction is indefinitely deferred.
Every named mathematical family stays separate from its individual workers.

## First constructive campaign

Before reading detailed E1 contact geometry, an independent exploratory worker
should develop a formulation from PROBLEM.tex and the numerical target alone.
Use several genuinely different seed/transition families, such as:

- dispersed or stratified centres with independently sampled signed angles;
- row, staggered, cluster or block assemblies, with no fixed E1 adjacency;
- insertion/removal/repacking moves that change which squares are neighbours;
- free-centre/free-angle constrained optimization or continuation in side length;
- adaptive contact-branch proposals with full separating-axis validation.

These are starting options, not a fixed assignment of agents. Explain why two
methods retain different information or explore different arrangements. Keep
an E1-neighbourhood track as a labelled local comparison; it cannot substitute
for runs far from E1. Hypothesized contact graphs and angle restrictions are
allowed as search choices but never as universal geometric facts.

Use bounded reproducible batches and checkpoint before resource exhaustion.
Record seed, source commit, objective, constraints, actual run budget, stopping
reason, free/fixed variables, start family and final square data. Maintain a
small diverse pool of best feasible and near-feasible candidates. Cluster
modulo square relabelling and container symmetries, but distinguish this
deduplication from constraints imposed during search. Report distance from E1
using an explicit metric, or describe the independent initialization; never
claim global exploration merely because an optimizer was restarted.

## Discovery, certification and response

Discovery may use floating-point penalties, continuation, stochastic moves and
already available solvers. A solver objective, a picture, a small residual or
a relaxed configuration is never a packing certificate. Validate the geometry
of actual squares, not just their cores, line budgets or selected contact pairs.

When a numerical candidate seems better than U, immediately preserve all
coordinates and angles, the exact decimal export, residuals, seed and software
commit. Attempt rational reconstruction with strict margins; if needed add
only enough container slack to repair feasibility while retaining L<U. If that
fails, keep the numerical candidate pending rather than calling it impossible.
Contact-rich algebraic certificates and rigorous interval existence proofs
remain available; do not force the exact optimum into a rational representation.

The companion rational lemma explains why rational admission is sufficient for
the existence of a strict improvement, not why a finite search must find one.
The exact prototype verifies all 68 vertices and 136 pairs, and compares its
rational L with the unique algebraic root defining U using Sturm arithmetic.
Its independent audit is assigned to A. A candidate needs a non-author check
and master acceptance before the accepted upper-bound ledger changes.

If L<U is certified: preserve U as a historical upper bound, record the new
bound with immutable certificate/audit references, mark the U-optimality
conjecture refuted, and retarget the global closure task. Re-examine any claimed
exclusion contradicted by the candidate. None of this automatically supplies
a matching lower bound or completes Lean formalization.

If a candidate fails: record the exact violating wall/pair or unresolved
existence issue and feed it back into construction. If a search batch finds
nothing: report its attempted domain and budget. It proves no exclusion.

## Immediate deliverables and owners

- **B:** an independent constructive family registry, executable search runner,
  campaign records and actual-square exports from bounded initial batches.
  Search must run; a method proposal alone is insufficient.
- **A:** non-author audit of RATIONAL_CERTIFICATE_LEMMA.tex and the rational
  admission prototype; independent checks on every proposed improvement.
- **Master:** maintain accepted/candidate bounds separately; reconcile incoming
  proofs, audit the admission standard, and keep the exact unresolved complement.

Existing CM9/WP audits and actual-core work continue. No current worker is
interrupted just to consume this update. Read the new queues at the next safe
planning boundary, including a new wave inside an existing long run; record a
fresh intake receipt. Do not wait for an arbitrary run-directory rename.

This checkpoint implements the strategy and tools. It does not report that a
new construction campaign has already run or that a better packing was found.
