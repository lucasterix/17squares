"""DISCOVERY ONLY (floats). Not evidence.
Void map of the rational E1 packing at L=V (lp-branch/e1_rational_at_V.json):
 - per tilted square: its axis bounding box, the 4 corner triangles, which squares meet them,
   covered/void area in each triangle;
 - coarse grid void map.
"""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(os.path.dirname(HERE))
D = json.load(open(os.path.join(RUN, 'lp-branch', 'e1_rational_at_V.json')))
from fractions import Fraction as Fr
L = float(Fr(D['L']))
SQ = []
for q in D['squares']:
    x, y, c, s = (float(Fr(q[k])) for k in ('x', 'y', 'cos', 'sin'))
    SQ.append((x, y, c, s))


def verts(x, y, c, s):
    e1 = (c / 2, s / 2); e2 = (-s / 2, c / 2)
    return [(x - e1[0] - e2[0], y - e1[1] - e2[1]), (x + e1[0] - e2[0], y + e1[1] - e2[1]),
            (x + e1[0] + e2[0], y + e1[1] + e2[1]), (x - e1[0] + e2[0], y - e1[1] + e2[1])]


P = [verts(*q) for q in SQ]


def area(poly):
    if len(poly) < 3: return 0.0
    s = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def orient(poly):
    s = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return poly if s > 0 else poly[::-1]


def clip_convex(subj, clipper):
    clipper = orient(clipper)
    out = subj
    m = len(clipper)
    for k in range(m):
        A = clipper[k]; B = clipper[(k + 1) % m]
        inp = out; out = []
        if not inp: break
        def side(p):
            return (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        for j in range(len(inp)):
            Pp = inp[j]; Qq = inp[(j + 1) % len(inp)]
            fP, fQ = side(Pp), side(Qq)
            if fP >= 0: out.append(Pp)
            if (fP < 0 < fQ) or (fQ < 0 < fP):
                t = fP / (fP - fQ)
                out.append((Pp[0] + t * (Qq[0] - Pp[0]), Pp[1] + t * (Qq[1] - Pp[1])))
    return out


def tilt(c, s):
    a = math.degrees(math.atan2(s, c)) % 90
    return min(a, 90 - a)


tilted = [i for i, q in enumerate(SQ) if tilt(q[2], q[3]) > 1]
print('L =', L, ' void total =', L * L - 17)
tot_tri_void = 0
tris = []
for i in tilted:
    V4 = P[i]
    xs = [p[0] for p in V4]; ys = [p[1] for p in V4]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lo = V4[ys.index(y0)]; hi = V4[ys.index(y1)]; le = V4[xs.index(x0)]; ri = V4[xs.index(x1)]
    corners = {'BL': [(x0, y0), lo, le], 'BR': [(x1, y0), ri, lo], 'TR': [(x1, y1), hi, ri], 'TL': [(x0, y1), le, hi]}
    print(f'square {i}: tilt {tilt(SQ[i][2], SQ[i][3]):.2f}  box [{x0:.3f},{x1:.3f}]x[{y0:.3f},{y1:.3f}]')
    for k, T in corners.items():
        A = area(T)
        cov = []
        for j in range(17):
            if j == i: continue
            a = area(clip_convex(P[j], T))
            if a > 1e-9: cov.append((j, round(tilt(SQ[j][2], SQ[j][3]), 1), round(a / A, 3)))
        vd = A - sum(c[2] * A for c in cov)
        tris.append((i, k, T, A, vd, cov))
        print(f'   {k}: area {A:.4f} void {vd:.4f} ({vd / A:.3f})  covered by {cov}')
# grid void map
N = 200
h = L / N
grid = [['.' for _ in range(N)] for _ in range(N)]


def inside(p, poly):
    poly = orient(poly)
    for k in range(4):
        A = poly[k]; B = poly[(k + 1) % 4]
        if (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0]) < 0: return False
    return True


voidcells = 0
for a in range(N):
    for b in range(N):
        p = ((a + .5) * h, (b + .5) * h)
        if not any(inside(p, Pq) for Pq in P):
            voidcells += 1
print('grid void estimate', voidcells * h * h)
