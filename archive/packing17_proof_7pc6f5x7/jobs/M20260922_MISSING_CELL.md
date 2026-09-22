# Research attack: the monotone missing-cell relaxation

Write only to `responses/master22-missing-cell/`. Read the original problem
and the moving-missing-cell theorem in the master's `RESEARCH_LEMMAS.tex`.
The theorem awaits independent audit, which is running separately. Challenge
its assumptions yourself before making it a dependency.

## Exact target

Set V=11689/2500 and s=3937/4000. The master has proved ell(1/64)>s.
The phase interval is I=(V-4s,s)=(3693/5000,3937/4000).
If fifteen packing squares have tilt <=1/64, their centred axis-parallel
s-cores occupy fifteen distinct points of every generic translated 4x4 grid.
The missing indices have the form (kappa(a),lambda(b)), with each index
function nondecreasing and taking values in {0,1,2,3}.

Determine whether the following relaxation has a solution:

* Two unit squares Q1,Q2, contained in [0,V]^2, with disjoint interiors.
* Six ordered thresholds alpha0<=alpha1<=alpha2 and beta0<=beta1<=beta2 in
  closure(I), defining kappa(a)=#{r:a>alpha_r}, lambda(b)=#{r:b>beta_r}.
  Repeated thresholds and thresholds at either endpoint are allowed.
* For every generic (a,b) in I^2 and every k,l in {0,1,2,3}, if
  (a+ks,b+ls) lies in int(Qj), then k=kappa(a) AND l=lambda(b).

This is a necessary condition with twelve continuous parameters, not an
equivalent encoding of all seventeen squares. Original admissibility below
V implies it by enlarging the container to V. A certified infeasibility
result therefore excludes the entire fifteen-near-axis class. Combined with
the second-tilt theorem, it would force at least THREE tilts >1/64 for L<=V.
A feasible relaxation witness proves only that this relaxation is insufficient.

## Required first tests and proof artifacts

Use the master's L=4.67, s=1 pair with centres (69/50,69/50) and
(229/100,229/100), angle pi/4, as a negative control: it passes both separate
chord budgets but fails the simultaneous grid condition at a=17/25,b=99/100.
Do not weaken the new task back to independent x and y budgets.

Rational half-angle parameters give rational square vertices. On a phase
rectangle where kappa and lambda are constant, a forbidden grid hit is an
intersection of its interior with int(Qj)-(ks,ls). Thus a proposed rational
witness can be verified by finitely many exact polygon intersection tests.
Degenerate phase rectangles are skipped only with an explicit coverage proof.
The threshold endpoints and all placement/angle ranges must be covered.

First test the relaxation for an exact witness or an analytically provable
obstruction. If it is feasible, exhibit and certify a witness promptly, then
identify which necessary information about the fifteen cores it loses. Propose
one concrete stronger invariant, with its proof, before assigning further
search to this family. Feasibility of the relaxation is NOT a packing discovery.

If it appears infeasible, derive a finite exhaustive subdivision or analytic
argument. Every numerical search remains exploratory until replayable exact
certificates cover its entire continuous domain. The prior B&B engine's
acceptance predicate is unsound and must not be reused unmodified.

Useful independent strengthening: retain the integer chord-deficit constraints
from the same theorem, actual gap positions on occupied lines, or compatibility
of the near-axis core assignments as the phase varies. Give precise statements;
do not assert that an arbitrary monotone missing-cell pattern is geometrically
realizable. Keep the distinction between necessary and sufficient conditions.
