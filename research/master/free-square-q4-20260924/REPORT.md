# Complete one-square extension prototype: bounded author validation

The proof at a0ae5580 is still under Team B's independent audit. This separate
package implements its finite construction, with the constant-normal centre-box
extension proved in CENTRE_BOX.md. It does not amend the frozen original proof.

All seven predeclared controls terminated within the 60-second per-control hard
wall timeout. See CONTROL_SUMMARY.json: four positive and three negative exact
decisions, with the most expensive about 15.5 seconds. The isolated quadratic
case is feasible only when 7q^2-6q+1=0, and was retained. Direct vertex/projection
checks of all four positive outputs pass; they do not import the solver, but do
share its author's polynomial sign kernel, so are not an independent audit.

The gate described a three-obstacle disk-versus-square gap; the implemented
orientation_lens control needs only two mutually admissible obstacles. This
reduction of the control does not enlarge the work budget. The new analytic
ORIENTATION_PATH.tex supplies a separate negative oracle: the obstacle frames
have orientation distance Delta with cos(Delta)=4/5, sin(Delta)=3/5, so
R(Delta)=(1+4/sqrt(10))/2 > 9/8. Both obstacle centres are distance 1001/1000
from (2,2). Every point of the prescribed centre box is distance at most
1001/1000+sqrt(2)/20 < 1076/1000 < 9/8 from both. The whole box is forbidden
at every angle, although its centre admits a radius-1/2 disk with strict gaps.

The four-square-block negative has an elementary full oracle. The fixed block
is [0,4]^2. A block-owned separating normal needs L>=5 (negative coordinate
normals are impossible by containment). For a moving-owned unit normal n, set
P=sum of its positive coordinates and w=|n_x|+|n_y|, the moving square's width.
Its centre lies in [w/2,L-w/2]^2. Separation from the block would require
L P-w^2/2 >= 4P+1/2. If P=0 this is impossible; otherwise
L>=4+(1+w^2)/(2P)>=4+(1+w^2)/(2w)>=5. Thus V<5 excludes every separating
branch, including rotating ones.

The isolated_quadratic oracle is also analytic. At centre (2,2) the first
axis obstacle is distance 7/6 horizontally. All separating projections are
at most 7/6, so disjointness is equivalent to w<=4/3, with a horizontal branch
providing sufficiency. The second obstacle has centre offset (-7/8,-7/8).
Its fixed-owned branches fail, and the largest moving-owned projection is
7w/8; disjointness is equivalent to 7w/8>=(1+w)/2, or w>=4/3. Hence w=4/3,
equivalently 7q^2-6q+1=0. Both roots are retained, and direct vertex checks
verify the emitted one. The centres and obstacles are rational and legal.

After the original controls an explicit denominator-sign guard was added.
DENOMINATOR_GUARD_CHECK.json records the targeted isolated-root rerun; no model,
event, or acceptance rule changed. Every emitted rational-function coordinate
denominator must be nonzero at its candidate angle.

Remaining software audit: root multiplicities and coincident representations,
Sturm endpoints, constant/zero rows, sectors and parallel-line boundaries,
mixed-row degree cancellations, degenerate centre boxes, full disjunctions,
and an independently generated negative case. No larger solver campaign is
requested. This is an author prototype, not an admitted solver or a global
17-square certificate. The sixteen-obstacle pose domain remains uncovered.
