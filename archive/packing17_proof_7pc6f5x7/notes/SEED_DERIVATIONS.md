# Planner-written seed derivations

These are elementary starting arguments, not a solution of the optimization
problem. They have not had an independent agent audit. Audit them before
registering them as accepted dependencies. No proposed optimal value is
asserted here.

## 1. Coordinates without restricting the allowed rotations

The centered unit square is unchanged by a rotation through an integer
multiple of pi/2. Consequently every rotated square can be represented with
an angle in [0,pi/2], with no change to the square as a set. Write

    u_i = (c_i,s_i),       v_i = (-s_i,c_i),
    c_i >= 0, s_i >= 0,    c_i^2+s_i^2 = 1,
    a_i = (x_i,y_i),
    P_i = { alpha u_i + beta v_i : |alpha| <= 1/2, |beta| <= 1/2 }.

Then the placed square is a_i + P_i. Conversely every such (c_i,s_i)
comes from a first-quadrant angle, and u_i,v_i form a positively oriented
orthonormal basis. Thus this representation covers all the allowed squares,
including axis-aligned ones. It does not assert that rotations of different
squares are equal or belong to a finite list.

The four vertices are a_i + (epsilon u_i + eta v_i)/2 for epsilon,eta in
{-1,1}. Each coordinate ranges between its center coordinate minus
(c_i+s_i)/2 and its center coordinate plus (c_i+s_i)/2. Since a square is
the convex hull of its vertices and the container is convex, containment is
equivalent to these four weak inequalities:

    2 x_i       >= c_i+s_i,       2 (L-x_i) >= c_i+s_i,
    2 y_i       >= c_i+s_i,       2 (L-y_i) >= c_i+s_i.

Without quadrant normalization, replace c_i+s_i by |c_i|+|s_i|.

## 2. Exact pair separation, including boundary contact

For a vector w, define the support radius of the centered square by

    h_i(w) = ( |u_i dot w| + |v_i dot w| ) / 2.

For a pair i,j, put d=a_j-a_i. Their interiors are disjoint if and only if
at least one w in {u_i,v_i,u_j,v_j} satisfies

    |d dot w| >= h_i(w)+h_j(w).                      (SAT)

Here is a geometric proof that includes both directions.

The difference body Z=P_i-P_j equals P_i+P_j, since the centered squares
are symmetric. It is the Minkowski sum of the four segments
[-u_i/2,u_i/2], [-v_i/2,v_i/2], [-u_j/2,u_j/2], and [-v_j/2,v_j/2].
It is a compact convex polygon with the origin in its interior.

The interiors of a_i+P_i and a_j+P_j intersect exactly when d belongs to
the interior of Z. For the forward direction write an intersection point
as a_i+p=a_j+q with p,q interior points. Then d=p-q is interior to
P_i-P_j, since small perturbations of p still lie in P_i. For the reverse
direction, if d is interior to Z, there is t with 0<t<1 such that d lies
in tZ: for nonzero d, d/t stays in Z when t is sufficiently close to 1;
for d=0 any such t works. Write d=t(p-q), where p is in P_i and q is in
P_j. The points tp and tq are interior to their squares, because multiplying
their basis coordinates in [-1/2,1/2] by t puts both coordinates strictly
between -1/2 and 1/2. The identity a_i+tp=a_j+tq supplies the intersection.

Every edge of Z has a normal perpendicular to one of the four generating
segments. To see this, maximize the functional z -> w dot z over Z. A
maximizing point is a sum of independent maximizing points of the segments.
If w is perpendicular to none of the generators, each segment has a unique
maximizing endpoint and their sum is unique. Thus a maximizing face with
positive length requires perpendicularity to a generator. In two dimensions
the possible normals are therefore parallel to one of u_i,v_i,u_j,v_j.

A convex polygon with the origin in its interior is the intersection of
its edge supporting half-planes. One direct verification is to take a ray
from the origin through any exterior point z. Its last point z_0 in the
polygon lies on an edge (possibly at a vertex). For that edge choose an
outward normal w and support value h>0. Since z=lambda z_0 with lambda>1,
w dot z=lambda h>h, so z violates that edge's half-plane. Points on the
boundary lie on an edge and attain its support value. Interior points satisfy
every supporting inequality strictly, since a small ball around them is in
the polygon.

The support value of Z in direction w is h_i(w)+h_j(w). Applying the
preceding observations to its edge normals shows that d fails to be interior
to Z exactly when at least one of the stated support inequalities fails
strictly, which is (SAT). Parallel generators and coincident edge directions
cause repetitions, not a missing case. Equality in (SAT) permits contact.

For normalized first-quadrant coordinates put

    r_ij = c_i c_j+s_i s_j >= 0,
    k_ij = c_i s_j-s_i c_j,
    T_ij = 1+r_ij+|k_ij|.

For any of the four axes in (SAT), the sum of support radii is T_ij/2.
This follows from u_i dot u_j=v_i dot v_j=r_ij and
v_i dot u_j=-(u_i dot v_j)=k_ij. Thus, with d=(dx,dy), pair separation
is the following disjunction of four exact weak inequalities:

    2 |dx c_i+dy s_i|  >= T_ij,  or
    2 |-dx s_i+dy c_i| >= T_ij,  or
    2 |dx c_j+dy s_j|  >= T_ij,  or
    2 |-dx s_j+dy c_j| >= T_ij.

This is an equivalence for every pair, not a guessed contact condition.

## 3. A full polynomial encoding, not an exclusion proof

For each of the 136 pairs i<j introduce z_ij with

    z_ij >= 0,        z_ij^2 = (c_i s_j-s_i c_j)^2.

These conditions force z_ij=|k_ij|. Replace each inequality 2|A|>=T by
the disjunction 2A>=T or -2A>=T. Together with c_i,s_i>=0,
c_i^2+s_i^2=1, the containment inequalities, and L>0, this gives an exact
finite Boolean combination of polynomial equalities and inequalities over
the rationals. The squared equation for z has degree four after expansion;
the other displayed expressions have degree at most two.

There are 205 real variables if L, all 68 center/orientation coordinates,
and all 136 z variables are included. Other encodings may be smaller. The
pair disjunctions may not be fixed in advance without exhaustive coverage.

Writing this encoding does not evaluate its feasibility threshold. General
decidability, existence of elimination, or a numerical solution of a selected
branch supplies no missing lower bound. A route using it must actually
produce and verify its universal exclusion argument.

## 4. Elementary bounds and attainment

Every unit square has area 1. Intersections of two admissibly packed closed
squares are contained in the union of their boundaries, because a point in
both sets and in neither boundary would be interior to both. A finite union
of line segments has area zero. Finite additivity of polygon area, or Lebesgue
area, therefore gives union area 17. Containment in [0,L]^2 implies

    L^2 >= 17, hence L >= sqrt(17).

At L=5 there is the elementary axis-aligned witness

    a_n = ( (n mod 5)+1/2, floor(n/5)+1/2 ),
    u_n = (1,0), v_n=(0,1),       n=0,...,16.

The squares occupy distinct unit grid cells in [0,5]^2, so have disjoint
interiors. This proves only sqrt(17) <= s_17 <= 5.

For attainment consider the parameter tuples of all feasible normalized
packings with 0<=L<=5. Centers lie in [0,5]^2 and orientation coordinates in
[0,1]^2. Unit-circle equations and containment inequalities are closed.
Pair nonoverlap is a finite union of closed inequality sets by (SAT), hence
is closed. The complete feasible parameter set is therefore a closed subset
of the compact box [0,5] x [0,5]^34 x [0,1]^34. It is nonempty by the grid
witness, so L has a minimum m on it. The area bound makes m positive.

Every feasible side length above 5 is at least m; every feasible side length
at most 5 is at least m by its definition. Thus m=s_17 and a packing attains
it. Keeping that packing fixed embeds it into [0,L]^2 for any L>=m.

This proves existence of a threshold and its attainment, but does not make
its value explicit. Defining L_* to be m would not answer the problem.

## 5. The supplied decimal

The decimal 4.67553009360455 is not given with a certified error interval or
an exact polynomial. It is not an exact definition of L_B. An algebraic
number or packing close to it must not automatically be called Bidwell's
construction. Exact realization, exact comparison, and identification with
the named construction are separate proof obligations.
