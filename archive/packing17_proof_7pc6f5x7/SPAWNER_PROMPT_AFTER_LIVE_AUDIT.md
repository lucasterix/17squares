# Continue toward the exact optimum after the live mathematical audit

You are the spawner/coordinator. The master has not spawned agents. Continue
the existing research, dynamically assigning independent mathematical tasks.
Use only this task's work, your own reasoning and computation; no web, connected
sources, unrelated conversations, downloads or new literature search.

Read first:

1. `reviews/master_live_audit_20260920/ASSESSMENT.md`
2. `reviews/master_live_audit_20260920/MATHEMATICAL_STEERING.md`
3. `reviews/master_live_audit_20260920/square9_certificate.json`

Paths are relative to this coordination workspace. The source problem and
candidate algebra are in its parent `/Users/lucas/Documents/ChatGPT/maths`.
Snapshot hashes distinguish the audited versions from concurrent edits.

## Immediate corrections to the mathematical state

The old `h2_milp.py` used the wrong Big-M sign and converted failed solver
runs into zero objectives. Its all-17-frozen verdict is invalid. The later
`fix_stress_h2.py` repairs the model and reports square 9 rotating. The master
has now independently certified an actual path for square 9, with exact
separation margins >1/100 from its fourteen noncontact neighbors. Its motion is

    theta9=e, a9=(1+(cos(e)+sin(e))/2,(cos(e)+sin(e))/2), 0<=e<=1/1000.

Do not spend another round trying to prove square 9 frozen. This does not
contradict local optimality. Any proposed certificate must accommodate it.
The small numerical objective for square 5 remains unresolved until exact replay.

Replace the 30-pair model by exact replay of the genuine-contact model: h_ij =
max_branch min_vertex g. Pairs with h_ij>0 impose no local restriction; h_ij=0
gives an OR of its valid zero-gap branches. Current independent files agree on
22 contact pairs, 8192 assignments, or 1024 after deleting square 9's atoms.
Revoke packing implications of the old stress containing nonseparating rows.

Keep the proved ambient trace obstruction, but retract the claim that it rules
out second-order tests on critical cones. A positive ambient trace says nothing
of the needed sign on a proper cone. Do not shut down those research routes.
Keep the general weighted-depth ceiling separate from the numerical 4.64 claim
until the missing fractional witness and its exact verifier are supplied.

## Next concrete local deliverable

Use the master's branchwise translation-affinity lemma. For every remaining
local branch assignment, seek nonnegative exact multipliers lambda, mu, rho
on genuine tight atoms, with no atom involving square 9, satisfying

    sum lambda grad g = e_L,
    sum mu grad g - rho e_L = -s e_theta_j,  s=+1,-1,

for every angle j occurring in that subset of atoms. All identities and signs
must replay in the candidate's number field. Numeric supports are discovery
tools. Save certificates and a complete branch-cover list; a timeout or incomplete
sweep must never print or be accepted as success.

Repair Theorem 3a's multiple-branch hypothesis, strict contraction radius,
mixed-term norm constant and uniform neighborhood bounds. The master's lemma
provides a complete qualitative argument. Derive any claimed numerical radius
separately with exact enclosures. Audit the proof independently of its author.
Even a completed result covers only its stated neighborhood; record the remaining
complement explicitly. Do not let this finite local task absorb the whole team.

## Global work must produce exclusions, not just reductions

Preserve the correct statement: fixed angles AND fixed pair branches give an
LP; the global problem is a finite union of these LPs over continuous angles.
Do not promote the 52-to-17 variable reduction itself to progress on the bound.

Develop the master's robust residual LP certificate on angle boxes. It is
already proved in the companion note and removes the need for exact equilibrium
at every parameter of a box. Search for rational multipliers and certified
interval bounds giving an actual nonzero-width excluded box. Share certificates
across branch completions by using only atoms fixed at a partial-branch node.
The output must include domain, branch coverage, rational multiplier data and
an independent checker. Angle sampling, small residuals and successful floating
optimization are not certificates. Measure which previously unresolved domain
is now excluded; do not repeatedly count the already proved small-tilt regime.

Keep independent global routes alive: structural geometry, continuous placement
conflict/capacity cuts, and other materially different mechanisms. Do not brief
every fresh explorer on the favored local/LP route. Give them the original
statement and only established facts their task needs. Use the existing tilt
and capacity lemmas where they yield a concrete new exclusion, not a restatement
of the global theorem as an unproved capacity claim. A fixed-parameter example
or finite grid cannot discharge continuum coverage.

## Dynamic coordination and acceptance

Maintain a live approach registry grouped by mathematical mechanism, with exact
claim, domain, dependencies, certificate path, independent audit and remaining
gap. Preserve independent proposals early; cross-pollinate once mechanisms and
gaps are explicit. Reassign capacity when a route reaches a theorem-strength
missing lemma. Reopen a blocked route only with a specific new mechanism.

Every round must return a proved lemma, a replayable certificate, a rigorous
counterexample to a proposed sublemma, or the exact failure of a specified
construction. Do not substitute general status reports or optimistic prose.
Keep adversarial review active throughout. Give each worker a unique output
directory; only the coordinator edits the accepted registry and aggregate report.
Inspect current worker outputs before duplicating a task already being done.

Require solver status, primal/dual data, residuals, nonnegativity checks and
coverage counts. Include d=0 feasibility and a known rotating-square case as
model regression tests. Do not label random tests or high-precision decimal
arithmetic COMPUTED_RIGOROUS. Trace every accepted statement in SOLUTION.tex
back to accepted evidence, removing or qualifying invalid earlier claims.

Continue search rounds after failures, with finite reviewable milestones and
new mechanisms. The final target remains a standalone English LaTeX proof of
the unrestricted global optimum, its exact construction and the requested
formalization. Never present local rigidity, a reduction or a conditional
certificate as that proof. Do not claim a complete proof until independent
adversarial audit closes every obligation.

Infrastructure constraint: do not run Lake commands that fetch dependencies.
The earlier review already documented the missing mathlib checkout after a
failed automatic refetch. Use existing local artifacts without network repair.
