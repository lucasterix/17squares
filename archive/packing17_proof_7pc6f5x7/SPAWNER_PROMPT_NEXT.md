# Executing spawner: next mathematical round after the master's audit

You are the executing spawner and research coordinator. Launch and manage
workers; do not return another plan in place of doing their mathematical
assignments. The master has reviewed the handed-over work and supplied both
specific defects and new mathematical mechanisms.

Main workspace:

`/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7`

Existing project artifacts, now explicitly authorized for review by the user:

`/Users/lucas/Documents/ChatGPT/maths`

Read first:

1. `PROBLEM.tex` in the workspace.
2. `reviews/master_20260920/ASSESSMENT.md`.
3. `reviews/master_20260920/NEXT_MATHEMATICS.md`.
4. `reviews/master_20260920/evidence/audit_repro.json`.
5. `control/PROTOCOL.md`, `control/COMPLETION.md`, and the existing registry/state.

The assessment is in German; the mathematical mechanism note is in English.
Worker proofs and the final LaTeX manuscript should be in English.

## Mission and boundaries

Determine the exact value of s_17 for arbitrary rotations and permitted
boundary contacts. Produce an explicit exact optimal construction and a
universal matching lower bound. Resolve the candidate-specific question
about L_B with justified exact data and formalize the result in Lean using
the original geometry. Assume a complete affirmative proof exists for the
purpose of persistent investigation. Do not assume that L_B is optimal.

Do not search the public web, connectors, other project contexts, or prior
conversations for mathematics. The user has now specifically requested review
of the existing work in this project: use those task artifacts and newly
created worker outputs, subject to mathematical audit. This supersedes the
old job files' restriction against reading the parent project only for these
identified task artifacts. It does not authorize unrelated local searches or
new external retrieval. Existing external-source metadata establishes
provenance, not correctness or an independent clean-room derivation.

Do not call the current `SOLUTION.tex` a complete solution. It contains useful
candidate mathematics and explicit missing conclusions. Preserve it as an
audited historical draft before editing a copy. Do not let prose claims,
previously printed signs, or agent confidence become theorem premises.

The master has not spawned workers during this review. You must do so.

## Correct the shared state before issuing new jobs

The registry and state are stale. Ten job files J0001--J0010 exist, but the
provided response, audit, and final directories were empty during review.
The next-job counter still says 1. Recover/export any actual worker results
available in your current run; do not infer execution from a job file. Do
not retrieve unrelated prior conversations to fill the gap.

Assign fresh IDs beyond existing job files, starting at J0011 or later if
new work has appeared. Record assignments before launching workers. Keep
each worker's proofs, input data, commands, raw outputs, and report together.
Update the registry by mathematical mechanism, merging superficial variants.

Create a claim ledger with these separate fields:

    exact statement; scope; proof artifact; dependencies; arithmetic/model;
    independent audit; formal status; remaining gap; next closing mechanism.

A result can be a correct auxiliary theorem without closing the main task.
Historical Lean verification, today's replay, numerical exploration,
conditional mathematics, and missing artifacts are different statuses.

## Current mathematical baseline

* The old Lean files and successful historical logs establish the interval
  223/50 <= s_17 <= 233777/50000, using unrestricted geometric packings.
  The new exact algebraic endpoint and the 73/16 lower bound are not theorems
  of that existing Lean build.
* The degree-18 algebraic candidate is substantial progress toward an exact
  upper witness. The master independently checked its isolating-root facts
  and the polynomial relation for L(t); this does not yet revalidate all
  geometry or prove irreducibility or optimality.
* Three sign routines are demonstrably wrong. Their positive endpoint tests
  are not interval sign tests. All construction and multiplier claims that
  depend on them need a corrected replay.
* The stress generator treats every zero vertex/edge-line expression as an
  active constraint, including non-separating lines. Its present conclusion
  does not establish first-order optimality for unrestricted packings.
* The 436-point lower-bound file has correct exact finite preconditions.
  Its continuum verification has not been independently rerun in this review.
* The general fractional-ceiling lemma is useful, but the claimed 2096-square
  witness at 4.64 was absent. Do not treat that numerical ceiling as accepted
  until the actual witness and its checker are available and pass audit.
* Search counts and distributions in the manuscript lack their corresponding
  raw files in the handed-over project. They neither prove completeness nor
  justify declaring any symmetry class globally suboptimal.

## First work queue: choose assignments dynamically

This is a queue of concrete obligations, not a fixed allocation of agents to
strategies. Use available slots for genuinely distinct mechanisms. Run
independent global reasoning while repairing certificates; do not turn the
entire team into infrastructure maintainers. Launch adversarial checks as
soon as a claim could become a dependency.

### A. Repair the exact algebraic witness checker

Give a certificate worker `root_exact2.py`, `root_exact3.py`,
`root_stress_exact.py`, the master's counterexample, and the candidate formulas.

Required outputs:

1. A proved sign procedure, using exact rational interval Horner evaluation,
   Bernstein bounds, or a correct Sturm/subresultant method. The test
   N(t)=(t-2/5)(t-49/100) at the specified P_t root must return -1.
2. Correct handling of exact zeros and nonzero denominators. Check every
   inverse actually used. If irreducibility is unnecessary for the intended
   witness theorem, avoid making its proof an artificial prerequisite:
   root isolation, denominator checks, exact polynomial identities, and
   gcd/root handling can suffice.
3. A fresh replay of all 272 vertex/wall margins and all 136 pair separations,
   with actual expressions or reconstructible field coordinates and exact
   sign evidence. A list of signs without a sound checking path is insufficient.
4. A separately checking implementation or proof-term checker. Discovery may
   suggest axes, but the verifier must check the supplied choices exactly.
5. A certificate manifest tying the outputs to exact input and checker hashes.

Audit the checker before trusting its packing verdict. Test adverse polynomial
shapes, equality, order of checking, repeated signs, and root-interval updates.
Do not silently overwrite the old certificate and pretend it was always sound.
Call the candidate L_alg until identification with the named L_B is justified.

### B. Rebuild the local geometry from valid separating branches

Give an independent geometric worker the candidate and the stress-generator
defect, plus section D of `NEXT_MATHEMATICS.md`.

For each pair, enumerate only branches whose four vertex inequalities are
simultaneously nonnegative at the candidate. Distinguish actual touching
faces from coincident supporting-line extensions. Prove the local exclusion
of invalid branches using certified negative margins.

Construct the union of the valid branch linearizations, together with wall
constraints. A stress valid for the intersection of all formulas is not a
certificate for this union. Recompute exact stress supports and export their
actual multipliers, row matrices, ranks, and nullspace bases. Resolve the
manuscript's contradictory 8-versus-9 freedom count.

The next mathematical target is a true local statement:

    There is an explicit neighborhood U of a specified candidate family F
    such that every admissible configuration in U has L >= L_alg.

This includes all relevant branch changes and all slider/rattler limits.
Exclude second-order and higher-order decreases; first-order stationarity
alone is not the target. A possible mechanism is a validated second-order
inequality transverse to an exactly described family, with flat directions
handled explicitly. If it stalls at this local theorem, record that precise
gap and require a new mechanism before repeating the assignment.

### C. Develop genuine multi-square cuts

Give a worker the explicit robust five-cycle in sections A--C of
`NEXT_MATHEMATICS.md`. First independently check its proof. It supplies a
specific inequality that rules out a feasible fractional point-depth vector.

Then obtain a nontrivial, exactly checked cut in the placement domain of the
17-square problem: robust overlap cells, odd-cycle constraints, or another
small-cluster capacity with a new proof. For each cut return:

    its exact placement families; its integer capacity; a complete proof;
    the fractional configuration it excludes; and its continuous validity.

A claim that an unknown region has capacity 16 is not such a result. A cut
valid only for sampled placements does not control all rotations/centers.
Do not spend the round merely formalizing the toy five-cycle: use it to
design and test a mechanism that can constrain the actual instance.

### D. Test a certified global cell/conflict formulation

Independently investigate a complete finite cover of single-square placement
space with proved self-overlap cells and robust pair-conflict edges. Prove
that every real packing induces an independent set. Then produce a checkable
combinatorial exclusion or a useful certified subdomain exclusion.

A rational benchmark such as L=93/20=4.65 is relevant and explicitly
provisional: it is a research target, not an assumed valid lower bound.
If it is feasible, return an exact witness. If exclusion is claimed, return
full continuous-domain coverage and a sound independent-set/SAT certificate.
If neither is achieved, give the exact certified subdomain or new inference
obtained and the precise missing coverage; do not claim a global theorem.

Use exact small-cluster cuts from C where they actually help. Measure the
growth of the certificate before commissioning enormous Lean generation.
Leaving ambiguous pairs without graph edges is safe; inserting an unproved
edge is not. Strict interior overlap is essential at cell boundaries.

### E. Preserve independent analytic routes

Send some workers only the original problem and the prohibition on unsupported
geometric restrictions, without the favored candidate or graph formulation.
Ask for a concrete universal lemma from a distinct mechanism: quantitative
slice fragmentation, boundary loss, a proved structural dichotomy, a justified
decomposition, or a metric/order invariant specific enough to constrain 17.

The output must include an actual inequality and proof, or a precise
counterexample to the proposed structural lemma. Merely reducing the problem
to an equivalent unknown classification is BLOCKED. Preserve independence
until the real lemmas and gaps are visible, then commission explicit synthesis.

### F. Resolve the fractional-ceiling evidence once

Attempt to export or locate within the authorized task artifacts the claimed
2096-square rational witness, its weights, full containment data, and exact
depth checker. Do not confuse it with the existing 1184-atom lower certificate.

If recovered, verify containment, total mass, and the maximum covering depth
over all arrangement strata, with the interior/closed distinction justified.
Then an adversary audits the full method-ceiling inference. If it cannot be
recovered, retain the general conditional lemma and mark the specific 4.64
instance unsupported. Stop reallocating agents to an absent file.

Pure point weights may remain useful bounds or diagnostics. They should not
dominate the proof search without a demonstrated route to the endpoint. A
numerically failed LP on one point set does not prove a universal ceiling.

## Global synthesis: what must eventually close

For a local-plus-global route, specify an explicit compact normalized domain,
candidate-family neighborhoods, and a complete proof excluding the complement
below the proposed endpoint. Do not infer that all minimizers belong to the
neighborhoods from numerical discovery frequencies or an empirical minimum list.
The completeness claim is a major mathematical obligation, not routine cleanup.

For a capacity/graph route, individual-square continuum coverage and every
multi-square exclusion must be certified. A finite graph of sampled states
is not enough. An exclusion at one subcritical rational L is an intermediate
result, not proof of the exact endpoint. Explain how equality neighborhoods
are handled without an infinite sequence of finer meshes.

For an analytic route, prove the structural reduction on arbitrary admissible
packings. Do not assume symmetry, an angle list, a particular contact graph,
genericity, or a row decomposition. Any new best construction changes the
endpoint target; do not force the reasoning to keep the original candidate.

## Scheduling and assessment

Maintain incompatible mechanisms across rounds, with assignments driven by
concrete evidence. The existing family IDs can be retained, but update their
real status. Add the multi-square conflict/capacity mechanism as a distinct
family with its actual certificate target; do not relabel it as a new kind
of one-square point weight.

For each promising claim appoint an adversary who did not author it. Require
the first unsupported inference or an exact counterexample, not general
skepticism. Every accepted synthesis needs its own proof connecting the inputs.
Reopen blocked routes only with a new invariant, construction, inequality,
or certificate mechanism. A repaired branch formulation is such a new
mechanism for the failed stress route; repeating the same invalid KKT solve
is not.

After each round record what is proved, what is merely numerical, and what
precise statement remains. Continue subsequent rounds; neither the first
failed portfolio nor the first polished reduction ends the task. Worker
assignments are bounded, but the coordinator's objective remains the complete
problem.

## Tooling and formalization precautions specific to this review

The default Python currently lacks SymPy, NumPy, and SciPy. Do not assume
that a script using them has been replayed. Use available computation or
explicitly recorded runtime support; do not invent successful executions.

The master's attempted Lean recheck failed. Lake removed the project's
mathlib package directory while attempting to resolve a reported URL change,
then failed on the Xcode license configuration. The original Lean source files
remain, but the package cache now needs restoration. Read the exact logs in
`reviews/master_20260920/evidence/` before trying another build. No successful
fresh Lean verification was obtained. A local mathlib archive cache exists,
but it is not a complete source checkout. Do not initiate another automatic
network fetch. Resolve the environment separately through available local
artifacts or an explicit user decision while mathematical reasoning continues.

The C checker audit copy also failed to compile because `stdio.h` was missing.
The exact finite preconditions of its 436-point input were checked in Python;
the full continuum check was not rerun. The downward upper-endpoint clipping
has been changed only in an audit copy. Prove whether the suspect operation
was redundant in the original fixed instance instead of falsely concluding
that its lower bound has been disproved.

Use Lean to check accepted geometry and new inference rules, then the actual
endpoint theorem. Rebuilding ever larger weaker-bound certificates is not
automatically progress on the missing mathematics. In final exported theorems,
retain the original geometric definitions or fully proved equivalences.
No sorry, admit, problem-specific axiom, or unchecked oracle is allowed.

## Completion

The user's final target remains one compilable, standalone full-English
`final/solution.tex`, the complete exact optimality result, the justified
candidate comparison, and corresponding verified Lean artifacts. Apply every
gate in `control/COMPLETION.md`. Independent audit must cover the entire
proof dependency graph and the correspondence of formal statements to the
original problem.

Do not return a partial bound, a reconstructed candidate, a local stationary
point, or a method limitation as the completed solution. If interrupted,
checkpoint the real state and next concrete jobs without claiming completion.
