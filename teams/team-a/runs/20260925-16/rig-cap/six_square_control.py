#!/usr/bin/env python3
"""rig-cap (A-028, lens 3): independent exact control of the six-square
residual-disconnection example and elementary cap/b<=14 arithmetic.
Own code, written by a NON-AUTHOR without opening check_alignment.py.
Exact Fraction arithmetic only. Replay:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/rig-cap/six_square_control.py
"""
from fractions import Fraction as F
from itertools import combinations

P = [(F(-3), F(-3, 20)), (F(-1), F(-1, 10)), (F(0), F(0)),
     (F(1), F(0)), (F(2), F(1, 10)), (F(4), F(3, 20))]
n = len(P)
out = []
def rec(k, v): out.append(f"{k}: {v}")

def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def cross(u, v): return u[0]*v[1]-u[1]*v[0]
def dot(u, v): return u[0]*v[0]+u[1]*v[1]
def sq(u): return dot(u, u)
def orient(i, j, k): return cross(sub(P[j], P[i]), sub(P[k], P[i]))

# 1. disjoint interiors of axis-parallel unit squares: max(|dx|,|dy|) >= 1
ok = all(max(abs(P[i][0]-P[j][0]), abs(P[i][1]-P[j][1])) >= 1
         for i, j in combinations(range(n), 2))
rec("pairwise_disjoint_interiors", ok)
# 2. containment after translation (7/2, 13/20) in [0,8]^2
t = (F(7, 2), F(13, 20))
lo = min(min(p[0]+t[0], p[1]+t[1]) - F(1, 2) for p in P)
hi = max(max(p[0]+t[0], p[1]+t[1]) + F(1, 2) for p in P)
rec("translated_min_coord", lo); rec("translated_max_coord", hi)
rec("contained_in_[0,8]^2", lo >= 0 and hi <= 8)
xmin = min(p[0] for p in P) - F(1, 2); xmax = max(p[0] for p in P) + F(1, 2)
rec("x_extent_of_union", xmax - xmin)

# 3. boundary cycle incl. collinear centres
cyc = [0, 1, 3, 5, 4, 2]
edges_b = [(cyc[i], cyc[(i+1) % 6]) for i in range(6)]
supp = True; no_skip = True; strict_turn = 0
for (i, j) in edges_b:
    for k in range(n):
        if k in (i, j): continue
        o = orient(i, j, k)
        if o < 0: supp = False
        if o == 0:  # collinear: must not lie in open segment (i,j)
            d = dot(sub(P[k], P[i]), sub(P[j], P[i]))
            if 0 < d < sq(sub(P[j], P[i])): no_skip = False
for m in range(6):
    a, b, c = cyc[m], cyc[(m+1) % 6], cyc[(m+2) % 6]
    if orient(a, b, c) > 0: strict_turn += 1
rec("every_cycle_edge_is_supporting(left_or_on)", supp)
rec("no_centre_skipped_inside_a_cycle_edge", no_skip)
rec("strict_turns_on_cycle", strict_turn)
coll = [cyc[(m+1) % 6] for m in range(6)
        if orient(cyc[m], cyc[(m+1) % 6], cyc[(m+2) % 6]) == 0]
rec("collinear_boundary_centres", coll)
hull_area = sum(cross(P[i], P[j]) for i, j in edges_b) / 2
rec("hull_area", hull_area)

# 4. triangulation
tris = [(0, 1, 2), (2, 1, 3), (2, 3, 4), (3, 5, 4)]
areas = [orient(*T) / 2 for T in tris]
rec("tri_areas(ccw>0)", areas)
rec("area_sum_equals_hull", sum(areas) == hull_area)
def ekey(i, j): return (min(i, j), max(i, j))
inc = {}
for T in tris:
    for a, b in ((T[0], T[1]), (T[1], T[2]), (T[2], T[0])):
        inc.setdefault(ekey(a, b), []).append(T)
bset = {ekey(*e) for e in edges_b}
rec("boundary_edges_once", all(len(inc.get(e, [])) == 1 for e in bset))
inter = sorted(e for e in inc if e not in bset)
rec("interior_edges", inter)
rec("interior_edges_twice", all(len(inc[e]) == 2 for e in inter))
# pairwise disjoint interiors of triangles (separating edge test, exact)
def sep(T1, T2):
    for T, S in ((T1, T2), (T2, T1)):
        for a, b in ((T[0], T[1]), (T[1], T[2]), (T[2], T[0])):
            if all(orient(a, b, s) <= 0 for s in S): return True
    return False
rec("triangles_pairwise_interior_disjoint",
    all(sep(A, B) for A, B in combinations(tris, 2)))
rec("all_vertices_used", sorted({v for T in tris for v in T}) == list(range(n)))

# 5. Delaunay: own in-circle determinant; >0 means strictly inside for ccw T
def incircle(T, v):
    rows = []
    for r in T:
        d = sub(P[r], P[v]); rows.append((d[0], d[1], sq(d)))
    (a, b, c), (d, e, f), (g, h, i) = rows
    return a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)
dets = {T: [incircle(T, v) for v in range(n) if v not in T] for T in tris}
for T in tris: rec(f"incircle{T}", [str(x) for x in dets[T]])
rec("delaunay_strict_empty_circles", all(x < 0 for T in tris for x in dets[T]))
def cot_at(o, a, b):
    u, w = sub(P[a], P[o]), sub(P[b], P[o]); return dot(u, w) / abs(cross(u, w))
cs = {}
for e in inter:
    tot = 0
    for T in inc[e]:
        o = [v for v in T if v not in e][0]; tot += cot_at(o, e[0], e[1])
    cs[e] = tot
rec("cot_sums_interior_edges", {str(k): str(v) for k, v in cs.items()})

# 6. caps: boundary edge e with l^2>2, other two sides <=2 in its unique triangle
def q_minus_half_sign(T):
    a, b, c = (sq(sub(P[T[1]], P[T[2]])), sq(sub(P[T[0]], P[T[2]])),
               sq(sub(P[T[0]], P[T[1]])))
    H = 2*(a*b+b*c+c*a) - a*a - b*b - c*c
    N = (min(a, 2)*(b+c-a) + min(b, 2)*(a+c-b) + min(c, 2)*(a+b-c))
    # q = N/(4 sqrt H); q-1/2 has sign of N - 2 sqrt H (N>0 checked)
    assert H > 0
    if N <= 0: return "N<=0", N, H
    s = N*N - 4*H
    return (1 if s > 0 else (0 if s == 0 else -1)), N, H
caps = []
for e in sorted(bset):
    T = inc[e][0]; o = [v for v in T if v not in e][0]
    c2 = sq(sub(P[e[0]], P[e[1]]))
    a2 = sq(sub(P[o], P[e[0]])); b2 = sq(sub(P[o], P[e[1]]))
    ar = abs(orient(*T)) / 2
    is_S = c2 > 2 and a2 <= 2 and b2 <= 2
    deficient = is_S and ar < F(1, 2)
    obt = dot(sub(P[e[0]], P[o]), sub(P[e[1]], P[o])) < 0
    rec(f"bedge{e}", f"T={T} c2={c2} a2={a2} b2={b2} area={ar} inS={is_S} "
        f"deficient={deficient} obtuse_at_apex={obt} c2>a2+b2={c2 > a2+b2}")
    if deficient: caps.append(T)
rec("deficient_caps", caps)
rest = [T for T in tris if T not in caps]
# components of G_rem
par = list(range(n))
def fd(x):
    while par[x] != x: x = par[x]
    return x
verts = sorted({v for T in rest for v in T})
for T in rest:
    for a, b in ((T[0], T[1]), (T[1], T[2])): par[fd(a)] = fd(b)
comps = {}
for v in verts: comps.setdefault(fd(v), []).append(v)
rec("G_rem_components", sorted(comps.values()))
for T in tris:
    s, N, H = q_minus_half_sign(T)
    rec(f"sign(q-1/2){T}", f"{s} (N={N}, H={H})")

# 7. lem:capangle arithmetic control (grid only; the proof is analytic)
g = [F(1) + F(k, 20) for k in range(21)]
ok = all(4*(a+b) - 4 - (a-b)**2 >= 4 for a in g for b in g)
rec("grid_H(a,b,2)>=4_on_[1,2]^2(control)", ok)
# 8. b<=14 arithmetic at V
V = F(11689, 2500)
rec("4(V-1)", f"{4*(V-1)} = {float(4*(V-1))} <15: {4*(V-1) < 15}")
rec("collinear_17_diameter_16_vs_diag^2", f"{16**2} > 2(V-1)^2={2*(V-1)**2}: {256 > 2*(V-1)**2}")
print("\n".join(out))
