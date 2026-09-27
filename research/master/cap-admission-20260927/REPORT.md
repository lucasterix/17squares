# RR-112--113: parallel compensation and its exact mixed-frame limitation admitted

27 September 2026. Baseline 70552874aa382784f5e066dea6c07446b8ef097f.
No new Team A/B commits since RR111. Source delivery remains
844153d3710d2ef0a13649e450917d1ebfd76c18, run 20260925-18.
This checkpoint completes the already earmarked remaining A029 integration.
Bounds unchanged: 23099/5000 < s17 <= U. No complete k7 closure.

## RR-20260927-112: PARALLEL-CAP and its consumer admitted

The complete cost-pcap original non-author report was read, including its
independent derivation, exact local control and the distinct-apex caveat.
The separate adversary-core report was already fully read in RR109; it is
reused by immutable reference, not re-audited. Master reconciled the original
proof against the admitted boundary/apex accounting.

For three parallel packed unit squares with apex edges in [1,sqrt(2)],
opposite edge >sqrt(2), and 0<Delta<1/2, the actual apex-square area A beyond
the opposite line satisfies Delta+A>=1/2. Contacts are included. Bracketing
uses the difference body 2Q, not Q; the open unit disk belongs to 2Q. The
metric deficient-cap lemma makes the apex obtuse, hence both base angles
acute and the foot internal. Both supporting-height cases, the kink of the
concave section function and midpoint integration check out.

The replacement area charge is (A-f_o)_+, never added to the previous charge
for the same square. For selected DISTINCT INTERIOR apices the resulting
boundary contribution is <=f_o, without the old long-edge condition ell>=2m.
Cap excess E_T has already been spent; only E_rem can be used elsewhere.
Sharpness is the complete family p=(1,-v),r=(-v,1),0<v<1. The side-three
four-square control gains exactly 1/8 in one local contribution. Other caps
can share that apex: do not multiply the gain. No global exclusion follows.

The full-English CAP_COMPENSATION.tex includes all admitted dependencies and
an explicit versioned clarification that the unit disk is in 2Q, and that the
cited cap-angle argument is metric. Clean cached compilation completed.
Category: admitted proof ingredient / verification, no scalar gain.
Remaining: mixed frames, boundary/shared apices and complete global allocation.

## RR-20260927-113: CAP-LINEAR-OBSTRUCTION, including interior-apex embedding

The complete cost-linear original report and exact control implementation
were read. The already-read independent core and additions adversaries are
reused. For 0<t<=1/10, c=(1-t^2)/(1+t^2),s=2t/(1+t^2),
x=(2-t)/(2(1-t^2)), use centres 0,(x,-3/4),(-3/4,x) with frames 0,-delta,+delta,
delta=2 atan t. Exact contact identities separate the central pairs; X=Y
strictly separates the outer pair. The cap shortfall is

    S=(1-x)(x-3/4)=t(1-2t)(1-2t+3t^2)/(8(1-t^2)^2)>0.

Its maximum pairwise orientation spread is epsilon=4 atan t, without quotient
wrap, and S/epsilon tends to 1/32. Thus no fixed finite quadratic correction
M epsilon^2 works for all small spreads, and any uniform linear coefficient
must be at least 1/32. This does not prove that coefficient 1/32 is sufficient.
Adding the parallel square at (-1,-1) puts the apex strictly inside the centre
hull, with the unique fan triangulation. The deficient face and shortfall
survive; the other two face areas exceed 1/2. The complete embedding proof
was also checked independently by the additions adversary. It is included
in the versioned English manuscript; it says nothing about 17-square packing.

The unchanged non-author exact control was run and all five rational cases
passed, including SAT, exact clipping, distance hypotheses, ratio brackets
and the four-square embedding. A first raw-output comparison differed only
because the frozen output includes three shell timing lines; a diagnostic
second run reproduced all mathematical lines byte-for-byte after removing
exactly those documented timing lines. No geometry failure occurred.
The script prints ALL PASS rather than using a failing exit status, so the
explicit output verdict and absence of FAIL were checked. The printed label
S/(4t) in [lo,hi] is imprecise: the interval brackets S/epsilon, using the
rational arctangent bounds. Only the display is affected; source, arithmetic
and analytic limit are preserved. Finite controls are not the continuum proof.

Category: admitted method obstruction, no scalar gain. Parallel compensation
cannot be extended by dropping parallelism or adding only a quadratic error.
A linear correction, a stronger local geometry argument, or charges from
other unconsumed triangles remain possible. The new ANGLE-QUADRATIC candidate
is compatible with this obstruction and does not by itself pay a linear loss.

## Decision and next step

A029 integration is now complete; no repeated workers or controls. A030's
new independent rigidity audit remains queued, unchanged, receipt unconfirmed.
B015 remains closed as a delivered pilot. Master next reads its original
CAPDEF_v2.md and capdef-adv/AUDIT.md, then performs one source-preserving
certificate reconciliation if warranted. P1/P2/P3 remain open. No additional
cap pilot is dispatched before that examination. All older backlog is retained.
