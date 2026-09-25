# Elementary extension of FREE-SQUARE-Q4: rational centre boxes

The frozen proof at a0ae55802a951b1d67e2e1e682f73733371f09f1 is unchanged.
Here is an additional author corollary, also requiring independent audit.

One may add a rational closed axis-parallel box for the moving centre, including
a segment or a point. Add its four constant-normal half-planes to the wall rows.
Their right-hand sides are constant, which belongs to span(1,cos(theta),sin(theta)).
Their normals are wall normals, whose mixed rotating-normal parallelism occurs
only at the chart endpoints. Every step of the support-sector, extreme-point
and FF/RR/FR proof therefore applies without change. The intersection remains
bounded, possibly zero- or one-dimensional; the proof explicitly covers these
cases. The number of added rows is constant. Exact field degree remains <=4.

This does not manufacture a centre box from a token label. A consumer must prove
its box covers all allowed centres. Nor does it turn a fixed-obstacle solver
into a uniform result for obstacles moving through an unbounded domain.

An exact isolated-orientation control: moving unit square centre (2,2), obstacle
unit squares with axis frames at (19/6,2) and (9/8,9/8), container [0,4]^2.
The two obstacles are mutually disjoint and contained. The first obstacle
allows exactly cos(theta)+sin(theta)<=4/3 on 0<=theta<=pi/2: its own axes give
this condition, and if it fails no moving-owned axis can separate, since its
centre projection is <=7/6 while the summed half-width is >7/6.
For the second obstacle, its fixed-owned axes can never separate (centre
projections 7/8<1). The moving-owned southwest normal permits separation exactly
when (3/8)(cos(theta)+sin(theta))>=1/2. The other moving-owned directions have
at most 3/8 projection of the nearest vertex and cannot separate.
Thus the common feasible set is exactly cos(theta)+sin(theta)=4/3, equivalently
7q^2-6q+1=0, q=(3+-sqrt(2))/7. Both frames have irrational coordinates
(4+-sqrt(2))/6, so no rational unit frame works. The square is contained since
its half-width is 2/3. This tests isolated algebraic poses and a zero-dimensional
centre box, not a rational-only approximation.
