"""anapt.py -- DISCOVERY ONLY: float analysis of a relaxation point (out/pt_*.json): which true necessary
conditions of an actual packing it violates.  S1 on every A-A pair, T vs full A square (exact SAT with
the A square axis-parallel, i.e. the most favourable A tilt 0 is NOT assumed: we report the SAT gap
for A tilt 0 and the S2 bound), T-T, and the unit-square room for a third square (grid scan)."""
import json
import math
import sys

V = 11689 / 2500
s = 3937 / 4000
pt = json.load(open(sys.argv[1]))


def frame(m, sg):
    c, a = (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)
    return (c, sg * a), (-sg * a, c)


def sq_verts(cx, cy, u, v, h=0.5):
    return [(cx + h * (su * u[0] + sv * v[0]), cy + h * (su * u[1] + sv * v[1])) for su in (1, -1) for sv in (1, -1)]


def sat_gap(P, Q):
    """max over the edge normals of both convex polygons of the separation (>= 0 means disjoint interiors)."""
    best = -1e9
    for poly in (P, Q):
        n = len(poly)
        # vertices in angular order
        cx = sum(p[0] for p in poly) / n
        cy = sum(p[1] for p in poly) / n
        pp = sorted(poly, key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
        for i in range(n):
            ex, ey = pp[(i + 1) % n][0] - pp[i][0], pp[(i + 1) % n][1] - pp[i][1]
            nx, ny = ey, -ex
            L = math.hypot(nx, ny)
            nx, ny = nx / L, ny / L
            a = [nx * p[0] + ny * p[1] for p in P]
            b = [nx * p[0] + ny * p[1] for p in Q]
            best = max(best, max(min(b) - max(a), min(a) - max(b)))
    return best


Ts = []
for i, (c, m, sg) in enumerate(zip(pt["T"], pt["m"], pt["signs"])):
    from fractions import Fraction as F
    mm = float(F(m))
    u, v = frame(mm, sg)
    Ts.append(sq_verts(c[0], c[1], u, v))
A = {k: sq_verts(c[0], c[1], (1, 0), (0, 1)) for k, c in pt["cores"].items()}
print("cells", pt["cells"], "signs", pt["signs"], "m", pt["m"])
print("T centres", [[round(x, 4) for x in t] for t in pt["T"]])
print("core centres", {k: [round(x, 3) for x in c] for k, c in sorted(pt["cores"].items())})
bad = []
ks = sorted(A)
for i, a in enumerate(ks):
    for b in ks[i + 1:]:
        dx = pt["cores"][b][0] - pt["cores"][a][0]
        dy = pt["cores"][b][1] - pt["cores"][a][1]
        sl = max(abs(dx) + abs(dy) / 64, abs(dy) + abs(dx) / 64) - 1
        if sl < 0:
            bad.append(("S1", a, b, round(sl, 4)))
for i, T in enumerate(Ts):
    for k in ks:
        g = sat_gap(T, A[k])
        if g < -1e-9:
            bad.append(("T%d-A(axis)" % i, k, round(g, 4)))
g = sat_gap(Ts[0], Ts[1]) if len(Ts) > 1 else 1
if g < -1e-9:
    bad.append(("T-T", round(g, 4)))
for b in bad:
    print("  violated:", b)
# room for a third unit square of any tilt: points at distance >= 1/2 from all bodies (grid)
def dist_poly(p, poly):
    # distance from point to convex polygon (0 inside)
    n = len(poly)
    cx = sum(q[0] for q in poly) / n
    cy = sum(q[1] for q in poly) / n
    pp = sorted(poly, key=lambda q: math.atan2(q[1] - cy, q[0] - cx))
    inside = True
    dmin = 1e9
    for i in range(n):
        a, b = pp[i], pp[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        cr = ex * (p[1] - a[1]) - ey * (p[0] - a[0])
        if cr < 0:
            inside = False
        t = max(0, min(1, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / (ex * ex + ey * ey)))
        dmin = min(dmin, math.hypot(p[0] - a[0] - t * ex, p[1] - a[1] - t * ey))
    return 0 if inside else dmin
bodies = Ts + [A[k] for k in ks]
room = []
G = 200
for ix in range(G + 1):
    for iy in range(G + 1):
        p = (0.5 + (V - 1) * ix / G, 0.5 + (V - 1) * iy / G)
        if min(dist_poly(p, b) for b in bodies) >= 0.5:
            room.append(p)
print("grid points with room for a disk of radius 1/2 (necessary for a third unit square):", len(room), room[:5])
