"""HEURISTIC float discovery (not evidence). Question: can one unit square T of unsigned tilt t
meet (positive area) exactly the diagonal pair of band boxes B(0,0), B(1,1) of G_per and no other box?
For each t on a grid, maximise min(area(T cap B00), area(T cap B11)) subject to zero area in every other
box, over centres z on a fine grid near the gap-intersection square.  Prints the best value per tilt."""
import math, random
s, d = 3937/4000, 3693/5000
def box(k, l): return (k*s+d, (k+1)*s, l*s+d, (l+1)*s)
BOXES = [(k, l) for k in range(-1, 4) for l in range(-1, 4)]
def clip(P, x0, x1, y0, y1):
    def cl(P, inside, inter):
        out = []
        for i in range(len(P)):
            A, B = P[i-1], P[i]
            ia, ib = inside(A), inside(B)
            if ib:
                if not ia: out.append(inter(A, B))
                out.append(B)
            elif ia: out.append(inter(A, B))
        return out
    def ix(c):
        return lambda A, B: (c, A[1] + (B[1]-A[1])*(c-A[0])/(B[0]-A[0]))
    def iy(c):
        return lambda A, B: (A[0] + (B[0]-A[0])*(c-A[1])/(B[1]-A[1]), c)
    for inside, inter in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                          (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if not P: return 0.0
        P = cl(P, inside, inter)
    if len(P) < 3: return 0.0
    return abs(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))))/2
def sq(x, y, t):
    c, sn = math.cos(t), math.sin(t)
    return [(x+u*c-v*sn, y+u*sn+v*c) for u, v in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def areas(x, y, t):
    P = sq(x, y, t)
    return {b: clip(P, *box(*b)) for b in BOXES}
cx = s + d/2
random.seed(1)
for tdeg in [0, 2, 5, 8, 10, 12, 15, 18, 20, 22, 25, 27.5, 28, 30, 32, 35, 38, 40, 42, 44, -5, -15, -25]:
    t = math.radians(tdeg)
    best = (-1, None)
    for i in range(-40, 41):
        for j in range(-40, 41):
            x, y = cx + i*0.01, cx + j*0.01
            A = areas(x, y, t)
            other = sum(v for b, v in A.items() if b not in ((0, 0), (1, 1)))
            if other > 1e-12: continue
            m = min(A[(0, 0)], A[(1, 1)])
            if m > best[0]: best = (m, (x, y), max(A[(0,0)], A[(1,1)]))
    print(f't={tdeg:6.2f} deg  best min-area over exact-diagonal placements = {best[0]:.3e}  at {best[1]}  (max box {best[2]})')
