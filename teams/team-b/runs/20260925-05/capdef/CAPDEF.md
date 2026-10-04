# CAPDEF -- rounded-square reduction and the cap-deficit inequality (worker capdef, B-20260925-015 rev 1)

Status labels: "PROVED" = full proof below; "PENDING" = not proved; float values are labelled.
1/64 is a target, not a premise. Inputs: thm:zcut and cap set-up of
`research/master/alignment-admission-20260925/` at 7dde34e3.

## 1. Set-up
Q = [-1/2,1/2]^2 is the apex square (centre 0). The long cap edge lies on the line
l = {x : n.x = h}, n a unit vector, 0 < h < 1/sqrt2 (deficient cap: twice area / long side).
Its endpoints p, q are centres of two other squares of the packing. Delta = area(0,p,q).
A_Q(n,h) = area(Q cap {n.x >= h}); D_cap = 1/2 - Delta - A_Q(n,h).
R = Q + B(0,1/2) (rounded square); w_R(n,h) = length of R cap l.

## 2. Reduction (PROVED)
Lemma. D_cap <= F(n,h) := 1/2 - A_Q(n,h) - h * w_R(n,h)/2.

Proof.
(a) p, q are not in int R. Square S_p contains the closed disk B(p,1/2). If p were in int R,
then dist(p,Q) < 1/2, so some x in Q has |x-p| < 1/2; Q is the closure of int Q, so there is
y in int Q with |y-p| < 1/2, and a small open ball around y lies in int Q and in int B(p,1/2)
which is contained in int S_p. This contradicts int Q cap int S_p = empty. Same for q.
Contacts (boundary touching) are allowed: p may lie on the boundary of R.
(b) The foot f = h n of the apex on l lies in the segment [p,q]: the apex angle at 0 is
obtuse (deficient cap), so the angles at p and q are acute, hence the orthogonal projection
of 0 onto line pq lies strictly between p and q.
(c) f is in int R: |f| = h < 1/sqrt2 < 1, and B(0,1) = B(0,1/2) + B(0,1/2) is contained in
Q + B(0,1/2) = R because B(0,1/2) is contained in Q; so f is in the open unit disk, contained in int R.
(d) R is convex, compact, with f in int R. Hence l cap R = [a_-, a_+] with f in its relative interior,
and l cap int R = (a_-, a_+) (a line through an interior point of a convex body meets the interior
exactly in the relative interior of the chord). p and q lie on l on opposite sides of f and
outside (a_-,a_+) by (a); therefore [p,q] contains [a_-,a_+] and |pq| >= w_R(n,h).
(e) Delta = h |pq| / 2 >= h w_R(n,h)/2, which gives the lemma. QED

Remark: the bound is a relaxation. It keeps only (i) Q's own cap and (ii) the two endpoint
centres' exclusion from int R; it forgets the squares' orientations. A violation of F <= c
would therefore NOT by itself give a square counterexample.

## 3. Exact reduction to two variables
By the dihedral symmetry of Q and R (and reflection n -> -n is excluded since h > 0),
n = (c,s) = (cos th, sin th) with 0 <= th <= pi/4. Parametrise l by x = h n + t tau, tau = (-s,c).
- A_Q (PROVED, elementary): for 0 <= h <= (c-s)/2: A_Q = 1/2 - h/c;
  for (c-s)/2 <= h <= (c+s)/2 (th > 0): A_Q = ((c+s)/2 - h)^2 / (2cs); 0 beyond.
- w_R: R = [-1,1]x[-1/2,1/2] U [-1/2,1/2]x[-1,1] U four disks B(k,1/2), k in {+-1/2}^2.
  Since R is convex and is the union of these six convex pieces, l cap R = [t_-, t_+] with
  t_+ = max over pieces of the largest parameter of l cap piece, t_- = min likewise, and by
  central symmetry t_-(h) = -t_+(-h). For a disk: t = tau.k +- sqrt(1/4 - (n.k - h)^2).
  For rectangles: linear expressions. So F is an explicit piecewise-algebraic function with
  finitely many analytic cases (max of six terms, two Q-cap cases).

## 4. Proved sub-families
(i) th = 0 (PROVED): h <= 1/2: A_Q = 1/2 - h, w_R = 2, F = 0.
  1/2 <= h < 1/sqrt2: A_Q = 0, w_R = 1 + 2 sqrt(h - h^2), F = 1/2 - h/2 - h sqrt(h-h^2) <= 0,
  because (1-h)^2/4 <= h^3(1-h) <=> 4h^3 + h - 1 >= 0, increasing, zero at h = 1/2.
(ii) th = pi/4 (PROVED): c = s = 1/sqrt2, region I empty, A_Q = (1/sqrt2 - h)^2.
  Line x + y = sqrt2 h. Up-left end: the top edge y = 1 is met at x = sqrt2 h - 1, inside
  [-1/2,1/2] iff h >= 1/(2 sqrt2).
  * 1/(2 sqrt2) <= h < 1/sqrt2: t_+ = sqrt2 - h (top edge; by reflection in y=x, t_- = -t_+),
    w_R = 2(sqrt2 - h), F = 1/2 - (1/sqrt2-h)^2 - h(sqrt2 - h) = 0 identically.
  * 0 < h <= 1/(2 sqrt2): exit through the corner arc of B((-1/2,1/2),1/2):
    t_+ = 1/sqrt2 + b, b = sqrt(1/4 - h^2). The exit point has dx = (h-b)/sqrt2 <= 0,
    dy = (h+b)/sqrt2 >= 0 relative to the disk centre, i.e. it is on the outer quarter arc,
    which is part of the boundary of R; convexity gives t_+ exactly. w_R = 2(1/sqrt2 + b).
    F = h(1/sqrt2 - h - b) >= 0 (since h + b <= sqrt2 * sqrt(h^2+b^2) = 1/sqrt2).
    Substituting h = (cos sg - sin sg)/(2 sqrt2), b = (cos sg + sin sg)/(2 sqrt2), sg in [0,pi/4],
    gives F = (cos sg - sin sg)(1 - cos sg)/4, and with t = tan(sg/2) in [0, sqrt2 - 1]:
      1/64 - F = q(t) / (64 (1+t^2)^2),  q(t) = 33 t^4 + 64 t^3 - 30 t^2 + 1.
    q(t) >= r(t) = 64t^3 - 30t^2 + 1 for t >= 0; r'(t) = 12t(16t - 5); min_{t>=0} r = r(5/16) = 3/128 > 0.
    Hence F < 1/64 strictly on the whole th = pi/4 family. (float, not a certificate:
    max F on this family is about 0.0123.) This family shows F > 0 does occur, so the relaxation
    does not give D_cap <= 0.
(iii) Region I, every th in [0,pi/4], 0 < h <= (c-s)/2 (PROVED).
  Sub-body lemma (PROVED): for |rho| <= 1/2 put a = sqrt(1/4 - rho^2). The set
  Q + rho n + [-a,a] tau lies in Q + B(0,1/2) = R, and its section by l (offset h) is the
  Q-section at offset h - rho lengthened by 2a (tau is parallel to l). Hence
      w_R(h) >= len_Q(h - rho) + 2 sqrt(1/4 - rho^2)   whenever |h - rho| <= (c+s)/2,
  where len_Q(u) is the length of Q's section at offset u. Also 1/2 - A_Q(h) = int_0^h len_Q.
  In region I, len_Q = 1/c on [0,h]; rho = 0 gives w_R >= 1/c + 1, so
      F <= h/c - h(1/c + 1)/2 = h(1-c)/(2c) <= (c-s)(1-c)/(4c).
  With t = tan(th/2) in [0, sqrt2-1]:
      1/64 - (c-s)(1-c)/(4c) = p1(t) / (64 (1 - t^4)),  p1(t) = 31t^4 + 64t^3 - 32t^2 + 1,
  and an exact Sturm count shows p1 has no root in [0,1], p1(0) = 1 > 0. Hence F < 1/64 in region I.
  (float, not a certificate: max of (c-s)(1-c)/(4c) is about 0.0143 near th = 0.55.)
All identities are checked in exact Q(sqrt2) arithmetic by `capdef_exact_v1.py`
(the algebra; the geometric case selections are the hand proofs above).

## 5. Unresolved inequality (PENDING)
Remaining domain: region II, (c-s)/2 < h < min((c+s)/2, 1/sqrt2), and region III,
(c+s)/2 <= h < 1/sqrt2 (A_Q = 0), for 0 < th < pi/4. Precisely:
  For all th in (0, pi/4) and h in ((c-s)/2, 1/sqrt2):
      1/2 - A_Q(th,h) - h (t_+(th,h) + t_+(th,-h))/2 <= 1/64,
  with A_Q, t_+ as in Section 3 (max over the six pieces).
Not proved: time cap reached. The sub-body lemma gives, in region III, the sufficient
two-variable inequality 1/2 - (h/2)(len_Q(h-rho) + 2 sqrt(1/4-rho^2)) <= 1/64 for a suitable
choice rho(th,h); at th = 0 with rho = h - 1/2 it is exactly the th = 0 computation, but no
uniform choice was proved. Two explicit instances of the sub-body lemma, both PROVED upper bounds
for F (truth of "min <= 1/64" on regions II/III is UNKNOWN, not checked):
  G0 = int_0^h len_Q - (h/2)(len_Q(h) + 1)                       (rho = 0, h < (c+s)/2),
  G1 = int_0^h len_Q - h/(2c) - h sqrt(1/4 - h^2)                (rho = h, h <= 1/2),
where int_0^h len_Q = 1/2 - A_Q. G1 is exact at th = pi/4 for h <= 1/(2 sqrt2); G0 alone gives only
F <= (1 - (c+s)/2)/2 near the Q-corner, which is too weak, so arcs of the rounded corner must be used. Unverified hand observation (labelled, NOT a result): if at offset h
the up-left end is on the top edge and at offset -h on the top-left arc, then at h = (c-s)/2
the formula gives F = (c-s)(1-c)/(8c), which is small; the positive part at th = pi/4 comes from
h near 0.13 where both ends are on arcs. The next step is the finite case split in th, h by
which piece realises t_+(h) and t_+(-h) (at most 6 x 6 x 2 cases, most empty), each an exact
one- or two-variable algebraic inequality, OR the inscribed rational polygon of the prompt
(vertices (+-1/2,0),(0,+-1/2),(+-2/5,+-3/10),(+-3/10,+-2/5)) replacing the disk, which makes every
piece linear and F piecewise quadratic in h for fixed th. Neither route was executed.
No violating point is known; no square counterexample is claimed.
