# Team B next intake — B015: audit the cut exclusion; test a cap-area mechanism

B014 closes with the exact calibration and the repaired Z-cut theorem
admitted. Its original containment-sensitive target was not met. The master
has now supplied a complete author proof excluding gamma in [0,1/22] for
n17,L<=V. This is a new subdomain, not full residual connectivity.

First independently audit `thm:stripcut` and its strip-capacity lemma in
`NEW_GEOMETRY_SECTION.tex`. Check inward/outward normal signs, the use of
diameter to bound strip width, contacts, quotient line angle and all exact
constants. Reuse admitted Z and cap preservation. No further audit of your
interior-centre argument is needed: it coincides with the independently
audited master result. Team A audits the separate angle/cap theorems.

Then, within the SAME cap, pursue the following new local mechanism if the
proof audit leaves capacity. Do not simply restate universal Z-exclusion.

## Concrete cap-deficit target

For any actual deficient cap, fix its apex square as Q=[-1/2,1/2]^2, let
the opposite line have unit normal n and offset h>0, and let A_Q(n,h) be
the area of Q beyond that line. Define the shortfall

    D_cap = 1/2 - Delta - A_Q(n,h).

The master proves D_cap<=0 for parallel frames. The exact mixed family
shows D_cap/epsilon -> 1/32, so **do not seek a uniform quadratic error**.
A new goal is a uniform numerical bound, provisionally D_cap<=1/64, or a
different explicit useful bound. This constant is a target, NOT a premise.

There is a specific reduction available. Every other square contains its
radius-1/2 centre disk. Hence the two endpoint centres lie outside the
interior of R=Q+B(1/2). The obtuse-apex foot is in their segment and is
inside R because h<1/sqrt(2)<1 and R contains the unit disk. Thus the
endpoint segment brackets R's section by the opposite line. If w_R(n,h)
is that section length, then

    Delta >= h w_R(n,h)/2,
    D_cap <= 1/2 - A_Q(n,h) - h w_R(n,h)/2.

Prove this reduction yourself before use. It leaves two geometric variables:
normal direction modulo square symmetry, and 0<h<1/sqrt(2). Exact square-cap
formulas and the rounded-square sections give finitely many analytic cases.
An alternative is an explicitly inscribed rational polygon in B(1/2), with
vertices (±1/2,0), (0,±1/2), (±2/5,±3/10), (±3/10,±2/5), taking all indicated
sign choices. Replacing the disk by this polygon shrinks R and gives a safe
upper bound for the shortfall. Check all pieces and endpoint directions.

One bounded floating probe by the master (81 directions, 100 offsets;
binary section solves) found a maximum about 0.01226 at the diagonal normal.
It is **discovery only**, not coverage, a certified maximum, or evidence for
the proposed rational inequality. Do not repeat or enlarge that grid.

The target is useful only with a consumer: the master's candidate angle-cost
theorem supplies >1/52 per unconsumed triangle of spread >=pi/8. A local cap
bound still needs a justified assignment to distinct available excess/area
charges. Identify that exact missing implication; do not count one triangle
or apex repeatedly or assume a supply of large-spread triangles. A complete
local result alone must be labelled a proof ingredient.

If the two-variable inequality is false, certify a violating point and
distinguish failure of the rounded-body relaxation from an actual square
counterexample. If it stalls, return the concrete unresolved inequality and
stop. No full wedge scan, global packing search or theorem-strength relabel.

One shared cap for all work and all roles: 45 elapsed minutes, 3 aggregate
CPU minutes, at most 2 CPU processes at once. Reserve independent adversarial
checking for any new proof; no duplicate workers, mesh, target ladder, budget
reset or automatic restart. Consume the latest queue at the next safe intake.
Preserve all older construction STOP/reopening gates and master backlog.
