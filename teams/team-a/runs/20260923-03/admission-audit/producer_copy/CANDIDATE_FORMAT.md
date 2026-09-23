# Exact rational candidate format and checking argument

Use a JSON object with `L` and exactly 17 entries in `squares`. Each entry has
`x`, `y`, `cos`, `sin`. Values are integers or strings such as `"-3/5"` or
`"1"`; denominators are positive. Floating-point values and decimal strings
are rejected by this admission format. Each cos/sin pair must satisfy
cos^2+sin^2=1 EXACTLY; positive cos or sin is not assumed. Coordinates describe
centres and rotations of unit squares, not arbitrary quadrilaterals. The file
control_packing_at_V.json is a complete example and a known non-improvement.

For rational t one convenient exact parametrization is
c=(1-t^2)/(1+t^2), s=2t/(1+t^2). Numerical data must first be reconstructed as
actual rational unit squares and checked again; rounding a sine and cosine
independently usually changes the side length and fails the norm check.

    python3 research/master/open-search-20260923/verify_rational_packing.py CANDIDATE.json
    python3 research/master/open-search-20260923/verify_rational_packing.py CANDIDATE.json --require-improvement

Exit 0: requested checks passed. Exit 1: geometric violation, or a feasible
packing fails the requested strict improvement. Exit 2: invalid/unsupported
input or comparison configuration. Standard output is JSON, including input
hash and, when feasible, a separating witness for every pair. No tolerance or
sampling is used. This is an audit-pending prototype, not automatic promotion.

## Geometry justification for the auditor

For centre a and columns u=(c,s), v=(-s,c), the vertices are
a+(epsilon*u+delta*v)/2. The norm identity makes u,v orthonormal. Checking
every vertex against the four closed container half-planes proves containment
of the convex square. On an axis n, the projections are closed intervals;
min(B)-max(A)>=0 or min(A)-max(B)>=0 proves disjoint interiors, allowing touch.
The normals u_i,v_i,u_j,v_j suffice by the convex-polygon separating-axis
criterion. Equivalently, the Minkowski difference of two squares is the
sum of their four edge segments; its edge normals are among those axes. The
origin is outside its interior exactly when one such weak separation holds.
The program recomputes both signed orders and all four axes for every pair.

The reference is the unique root of the archived degree-18 polynomial in
(9351/2000,11689/2500). The program checks unique-root isolation with rational
Sturm arithmetic and compares a rational side to that root. The interpretation
of this root as E1's side uses the separately established construction; this
small comparator does not redo the entire algebraic construction proof.

The rational-certificate lemma covers existence of strict improvements after
arbitrarily small inflation. Exact contact packings at the optimum may require
algebraic data. Such candidates are allowed by the research programme and must
be audited using a separately specified exact or rigorous existence certificate.

## Campaign record

Use campaign.example.json as a template, not as a completed experiment. Include
the original numerical export and a separate exact candidate when available.
Every source/certificate path is relative to the repository at an immutable
commit. Report all wall and pair residuals using a stated sign convention.
`no_improvement_found` is a search outcome; it never means `excluded`.
