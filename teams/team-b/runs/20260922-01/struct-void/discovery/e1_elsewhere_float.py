"""DISCOVERY ONLY (floats): locate E1 void outside the four trapezoids (heights .7,.6686,.75,.6686)
and outside all 28 shrunken triangles; split into tau-slivers (Delta_0 minus Delta^-) and the rest."""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import e1_budget_float as B
L = B.L
hb, ht, hl, hr = 0.7, 0.6686, 0.75, 0.6686
def inT(x, y):
    return ((y <= hb and y <= x <= L - y) or (y >= L - ht and L - y <= x <= y) or
            (x <= hl and x <= y <= L - x) or (x >= L - hr and L - x <= y <= x))
def inpoly(p, poly):
    poly = B.orient(poly)
    n = len(poly)
    for k in range(n):
        A = poly[k]; C = poly[(k + 1) % n]
        if (C[0] - A[0]) * (p[1] - A[1]) - (C[1] - A[1]) * (p[0] - A[0]) < 0: return False
    return True
full = []
for i in B.tilted:
    V4 = B.P[i]; xs = [p[0] for p in V4]; ys = [p[1] for p in V4]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lo = V4[ys.index(y0)]; hi = V4[ys.index(y1)]; le = V4[xs.index(x0)]; ri = V4[xs.index(x1)]
    full += [[(x0, y0), lo, le], [(x1, y0), ri, lo], [(x1, y1), hi, ri], [(x0, y1), le, hi]]
N = 500; d = L / N
cells = {}
sl = 0; rest = 0
for a in range(N):
    for b in range(N):
        p = ((a + .5) * d, (b + .5) * d)
        if inT(*p) or any(inpoly(p, P) for P in B.P) or any(inpoly(p, t['T']) for t in B.tri):
            continue
        if any(inpoly(p, T) for T in full):
            sl += d * d; continue
        rest += d * d
        key = (int(p[0] / 0.5), int(p[1] / 0.5))
        cells[key] = cells.get(key, 0) + d * d
print('tau-slivers (Delta_0 minus Delta^-) void ~', round(sl, 4), ' rest ~', round(rest, 4))
for k, v in sorted(cells.items(), key=lambda kv: -kv[1])[:14]:
    print('  box x in [%.1f,%.1f], y in [%.1f,%.1f]: %.4f' % (k[0] * .5, k[0] * .5 + .5, k[1] * .5, k[1] * .5 + .5, v))
