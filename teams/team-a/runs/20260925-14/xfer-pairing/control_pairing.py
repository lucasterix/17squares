#!/opt/homebrew/bin/python3
"""Fresh exact controls for thm:transfer (A-027 lens 3, xfer-pairing, non-author).

Written without reading or importing the author's check_transfer.py.
All arithmetic is fractions.Fraction; no floats anywhere.
Replay:  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-14/xfer-pairing/control_pairing.py
"""
from fractions import Fraction as F
from itertools import combinations

def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def dot(u, v): return u[0]*v[0] + u[1]*v[1]
def cr(u, v): return u[0]*v[1] - u[1]*v[0]
def l2(a, b): d = sub(a, b); return dot(d, d)
def tri_area(a, b, c): return abs(cr(sub(b, a), sub(c, a))) / 2
def cot_at(v, x, y):
    """cot of angle at vertex v in triangle (v,x,y), exact: dot/|cross|."""
    u, w = sub(x, v), sub(y, v); c = cr(u, w)
    assert c != 0
    return dot(u, w) / abs(c)
def pos(t): return t if t > 0 else F(0)
def p_term(T, e, pts):
    """p(T,e) = (l_e^2-2)_+/4 * cot(opposite angle)."""
    (i, j) = e; k = [v for v in T if v not in e][0]
    return pos(l2(pts[i], pts[j]) - 2) / 4 * cot_at(pts[k], pts[i], pts[j])
def q_val(T, pts):
    a, b, c = T
    return tri_area(pts[a], pts[b], pts[c]) - sum(p_term(T, e, pts) for e in [(a, b), (b, c), (a, c)])
def incircle(a, b, c, d):
    """>0 iff d strictly inside circumcircle of ccw (a,b,c); exact."""
    rows = [(p[0]-d[0], p[1]-d[1], (p[0]-d[0])**2 + (p[1]-d[1])**2) for p in (a, b, c)]
    (a1, a2, a3), (b1, b2, b3), (c1, c2, c3) = rows
    det = a1*(b2*c3 - b3*c2) - a2*(b1*c3 - b3*c1) + a3*(b1*c2 - b2*c1)
    return det if cr(sub(b, a), sub(c, a)) > 0 else -det
def axis_disjoint(pts):
    return all(max(abs(p[0]-q[0]), abs(p[1]-q[1])) >= 1 for p, q in combinations(pts, 2))

def transfer(pts, tris, hull_cycle, name):
    """Regroup sum of areas into E, I, B; verify incidences, Euler, identity."""
    n = len(pts); b = len(hull_cycle)
    bnd = {frozenset((hull_cycle[i], hull_cycle[(i+1) % b])) for i in range(b)}
    inc = {}
    for T in tris:
        a, bb, c = T
        assert cr(sub(pts[bb], pts[a]), sub(pts[c], pts[a])) != 0, "degenerate triangle"
        for e in [(a, bb), (bb, c), (a, c)]:
            inc.setdefault(frozenset(e), []).append(T)
    for e, Ts in inc.items():
        assert len(Ts) == (1 if e in bnd else 2), (name, sorted(e), len(Ts))
    assert bnd <= set(inc), "boundary edge missing"
    f = len(tris)
    assert f == 2*n - b - 2, (name, "Euler", f, 2*n - b - 2)
    hull_area = sum(tri_area(pts[hull_cycle[0]], pts[hull_cycle[i]], pts[hull_cycle[i+1]])
                    for i in range(1, b-1))
    tri_sum = sum(tri_area(*(pts[v] for v in T)) for T in tris)
    assert tri_sum == hull_area, "triangles do not tile the hull"
    E = sum(q_val(T, pts) - F(1, 2) for T in tris)
    I = F(0); B = F(0)
    for e, Ts in inc.items():
        i, j = tuple(e); coef = pos(l2(pts[i], pts[j]) - 2) / 4
        cots = [cot_at(pts[[v for v in T if v not in e][0]], pts[i], pts[j]) for T in Ts]
        if e in bnd: B += coef*cots[0]
        else: I += coef*(cots[0] + cots[1])
    # direct double sum of p(T,e), each triangle-edge incidence exactly once
    P_direct = sum(p_term(T, e, pts) for T in tris for e in [(T[0], T[1]), (T[1], T[2]), (T[0], T[2])])
    assert P_direct == I + B, "regrouping lost or doubled an incidence"
    rhs = n - F(b, 2) - 1 + E + I + B
    assert hull_area == rhs, (name, hull_area, rhs)
    # Delaunay (empty open circumdisk) check, exact
    dl = all(incircle(*(pts[v] for v in T), pts[k]) <= 0 for T in tris for k in range(n) if k not in T)
    print(f"[{name}] n={n} b={b} f={f} area(K)={hull_area} E={E} I={I} B={B} "
          f"identity_exact={hull_area == rhs} delaunay_empty_disks={dl}")
    return dict(E=E, I=I, B=B, area=hull_area, delaunay=dl)

# ---- Control 1: author's four-square example, recomputed from scratch ----
O, P, D, R = (F(0), F(0)), (F(1), F(-1, 10)), (F(6, 5), F(6, 5)), (F(-1, 10), F(1))
pts = [O, P, D, R]
assert axis_disjoint(pts)
xs = [c[0] for c in pts]; ys = [c[1] for c in pts]
lo = min(min(xs), min(ys)) - F(1, 2); hi = max(max(xs), max(ys)) + F(1, 2)
print("four-square: axis-parallel pairwise disjoint:", axis_disjoint(pts),
      "| bounding box shift", -lo, "side", hi - lo)
assert -lo == F(3, 5) and hi - lo == F(23, 10)
# convex position, ccw hull order O,P,D,R
assert all(cr(sub(pts[(i+1) % 4], pts[i]), sub(pts[(i+2) % 4], pts[(i+1) % 4])) > 0 for i in range(4))
hull_sq = [l2(pts[i], pts[(i+1) % 4]) for i in range(4)]
diag_sq = [l2(O, D), l2(P, R)]
print("hull edge l^2:", hull_sq, " all <=2:", all(h <= 2 for h in hull_sq))
print("diagonal l^2 (OD, PR):", diag_sq, " both >2:", all(d > 2 for d in diag_sq))
assert all(h < 2 for h in hull_sq) and all(d > 2 for d in diag_sq)
print("cot at O in OPR:", cot_at(O, P, R), " cot at D in PDR:", cot_at(D, P, R),
      " sum:", cot_at(O, P, R) + cot_at(D, P, R))
print("cot at P in OPD:", cot_at(P, O, D), " cot at R in ODR:", cot_at(R, O, D),
      " sum:", cot_at(P, O, D) + cot_at(R, O, D))
print("area OPR:", tri_area(O, P, R), " area PDR:", tri_area(P, D, R))
r1 = transfer(pts, [(0, 1, 3), (1, 2, 3)], [0, 1, 2, 3], "4sq Delaunay PR")
assert r1["E"] == F(1271, 4125) and r1["I"] == F(49, 4125) and r1["B"] == 0
assert r1["area"] == F(33, 25) and r1["delaunay"]
print("  q(OPR)-1/2 =", q_val((0, 1, 3), pts) - F(1, 2), " q(PDR)-1/2 =", q_val((1, 2, 3), pts) - F(1, 2))
r1b = transfer(pts, [(0, 1, 2), (0, 2, 3)], [0, 1, 2, 3], "4sq non-Delaunay OD")
print("  (identity holds for any triangulation; I<0 there shows the Delaunay choice is load-bearing)")

# ---- Control 2: B<0 on an actual packing (three axis-parallel squares) ----
pts2 = [(F(0), F(0)), (F(2), F(0)), (F(1), F(1, 2))]
assert axis_disjoint(pts2)
r2 = transfer(pts2, [(0, 1, 2)], [0, 1, 2], "3sq long obtuse hull edge")
assert r2["B"] == F(-3, 8)
print("  hull-only bound n <= |K|+b/2+1 :", 3, "<=", r2["area"] + F(3, 2) + 1)

# ---- Control 3: collinear boundary centres + cocircular points (3x3 grid) ----
pts3 = [(F(i), F(j)) for j in range(3) for i in range(3)]
idx = lambda i, j: 3*j + i
tris3 = []
for i in range(2):
    for j in range(2):
        tris3 += [(idx(i, j), idx(i+1, j), idx(i+1, j+1)), (idx(i, j), idx(i+1, j+1), idx(i, j+1))]
hull3 = [idx(0, 0), idx(1, 0), idx(2, 0), idx(2, 1), idx(2, 2), idx(1, 2), idx(0, 2), idx(0, 1)]
r3 = transfer(pts3, tris3, hull3, "3x3 grid, b counts collinear")
assert r3["E"] == 0 and r3["I"] == 0 and r3["B"] == 0
print("ALL CONTROLS PASS")
