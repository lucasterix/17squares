"""HEURISTIC float discovery (not evidence).  Coordinates relative to the gap-intersection centre
c = (s+d/2, s+d/2):  B- = B(0,0) = (-d/2-h,-d/2)^2, B+ = B(1,1) = (d/2,d/2+h)^2,
O1 = B(1,0) = (d/2,d/2+h)x(-d/2-h,-d/2), O2 = B(0,1) (transpose).
T(t,z) meets the open box A with positive area  <=>  z in int(A + T0)  (Minkowski sum, T0 centred square).
T misses int A                                  <=>  z not in int(A + T0).
Feasible set for 'S(T) contains exactly the diagonal pair among these four boxes':
   R = int(B- + T0) cap int(B+ + T0)  minus  (O1 + T0) u (O2 + T0).
Complement of a convex polygon = union of outer closed half-planes of its edges, so R minus two convex
sets = union over edge pairs of convex pieces; we report the largest piece area per tilt."""
import math
s, d = 3937/4000, 3693/5000; h = s - d
def hull_sum(A, B):
    pts = [(a[0]+b[0], a[1]+b[1]) for a in A for b in B]
    pts = sorted(set(pts))
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-15: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 1e-15: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]          # counter-clockwise
def halfplanes(P):                    # inside: a*x+b*y <= c  for ccw polygon
    H = []
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i], P[(i+1) % len(P)]
        a, b = (y1-y0), -(x1-x0); c = a*x0 + b*y0
        H.append((a, b, c))
    return H
def clip(P, a, b, c):
    out = []
    for i in range(len(P)):
        A, B = P[i-1], P[i]
        fa, fb = a*A[0]+b*A[1]-c, a*B[0]+b*B[1]-c
        if fb <= 0:
            if fa > 0: out.append((A[0]+(B[0]-A[0])*fa/(fa-fb), A[1]+(B[1]-A[1])*fa/(fa-fb)))
            out.append(B)
        elif fa <= 0:
            out.append((A[0]+(B[0]-A[0])*fa/(fa-fb), A[1]+(B[1]-A[1])*fa/(fa-fb)))
    return out
def area(P):
    return abs(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))))/2 if len(P) >= 3 else 0.0
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
Bm = rect(-d/2-h, -d/2, -d/2-h, -d/2); Bp = rect(d/2, d/2+h, d/2, d/2+h)
O1 = rect(d/2, d/2+h, -d/2-h, -d/2);   O2 = rect(-d/2-h, -d/2, d/2, d/2+h)
best_overall = []
for i in range(0, 451):
    t = math.radians(i/10)
    c_, s_ = math.cos(t), math.sin(t)
    T0 = [(u*c_-v*s_, u*s_+v*c_) for u, v in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
    R = hull_sum(Bm, T0)
    for (a, b, cc) in halfplanes(hull_sum(Bp, T0)):
        R = clip(R, a, b, cc)
    aR = area(R)
    best = 0.0
    if aR > 0:
        for (a1, b1, c1) in halfplanes(hull_sum(O1, T0)):
            P1 = clip(R, -a1, -b1, -c1)          # outer half-plane of an O1+T0 edge
            if area(P1) <= 0: continue
            for (a2, b2, c2) in halfplanes(hull_sum(O2, T0)):
                best = max(best, area(clip(P1, -a2, -b2, -c2)))
    best_overall.append((i/10, aR, best))
pos = [(t, aR, b) for t, aR, b in best_overall if b > 1e-14]
print('tilts (deg, step 0.1) with area(R)>0:', [t for t, aR, b in best_overall if aR > 1e-14][:3], '...',
      [t for t, aR, b in best_overall if aR > 1e-14][-3:])
print('tilts with a feasible exact-diagonal centre set of positive area:', len(pos))
if pos:
    print('   range', pos[0][0], '..', pos[-1][0], ' max piece area', max(b for _, _, b in pos))
for t, aR, b in best_overall[::25]:
    print(f'  t={t:5.1f}  area(R)={aR:.3e}  best feasible piece={b:.3e}')
