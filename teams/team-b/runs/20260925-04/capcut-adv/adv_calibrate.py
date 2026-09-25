"""capcut-adv: independent exact re-check of the capcut E1V calibration.
Own code (not derived from calibrate_v1.py): SAT with polygon edge normals taken
from corner differences, Andrew monotone-chain hull keeping collinear centres,
Delaunay by explicit exact circumcentres (not the in-circle determinant),
local-Delaunay flip test on every interior edge, cap/S_minus, G_rem, orientation
classes by exact rotation equality. Fractions only; explicit raises; never -O."""
import hashlib, json, os, sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, *(['..'] * 5)))
INP = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
PIN = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'


def need(cond, msg):
    if not cond:
        raise RuntimeError(msg)


raw = open(INP, 'rb').read()
h = hashlib.sha256(raw).hexdigest()
need(h == PIN, 'sha mismatch ' + h)
d = json.loads(raw)
L = F(d['L'])
need(L == F(11689, 2500), 'L')
S = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
n = len(S)
need(n == 17, 'n')
for (_, _, c, s) in S:
    need(c * c + s * s == 1, 'unit frame')


def poly(q):
    x, y, c, s = q
    u = (c / 2, s / 2)
    v = (-s / 2, c / 2)
    return [(x + a * u[0] + b * v[0], y + a * u[1] + b * v[1]) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


PL = [poly(q) for q in S]
for p in PL:
    for (X, Y) in p:
        need(0 <= X <= L and 0 <= Y <= L, 'containment')


def disjoint_interiors(A, B):
    for Pg in (A, B):
        for k in range(4):
            ex, ey = Pg[(k + 1) % 4][0] - Pg[k][0], Pg[(k + 1) % 4][1] - Pg[k][1]
            nx, ny = -ey, ex
            pa = [nx * X + ny * Y for X, Y in A]
            pb = [nx * X + ny * Y for X, Y in B]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return True
    return False


npairs = 0
for i, j in combinations(range(n), 2):
    need(disjoint_interiors(PL[i], PL[j]), 'overlap %d %d' % (i, j))
    npairs += 1
P = [(q[0], q[1]) for q in S]


def d2(i, j):
    return (P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2


def cr(i, j, k):
    return (P[j][0] - P[i][0]) * (P[k][1] - P[i][1]) - (P[j][1] - P[i][1]) * (P[k][0] - P[i][0])


min_d2 = min(d2(i, j) for i, j in combinations(range(n), 2))
need(min_d2 >= 1, 'sep')

# hull, monotone chain, keep collinear centres
idx = sorted(range(n), key=lambda i: P[i])


def chain(seq):
    st = []
    for i in seq:
        while len(st) >= 2 and cr(st[-2], st[-1], i) < 0:
            st.pop()
        st.append(i)
    return st


lo = chain(idx)
up = chain(idx[::-1])
hull = lo[:-1] + up[:-1]
need(len(set(hull)) == len(hull), 'hull dup (collinear chain issue)')
b = len(hull)
for i in range(n):
    on = any(cr(hull[t], hull[(t + 1) % b], i) == 0 and min(P[hull[t]], P[hull[(t + 1) % b]]) <= P[i] <= max(P[hull[t]], P[hull[(t + 1) % b]]) for t in range(b))
    need(on == (i in hull), 'hull membership %d' % i)
    need(all(cr(hull[t], hull[(t + 1) % b], i) >= 0 for t in range(b)), 'convexity %d' % i)
n_collinear_boundary = sum(1 for t in range(b) if cr(hull[t - 1], hull[t], hull[(t + 1) % b]) == 0)


def circ(i, j, k):
    ax, ay = P[i]
    bx, by = P[j]
    cx, cy = P[k]
    D = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / D
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / D
    return ux, uy


tris, ties = [], []
for i, j, k in combinations(range(n), 3):
    if cr(i, j, k) == 0:
        continue
    ux, uy = circ(i, j, k)
    r2 = (P[i][0] - ux) ** 2 + (P[i][1] - uy) ** 2
    inside, onc = False, []
    for m in range(n):
        if m in (i, j, k):
            continue
        dm = (P[m][0] - ux) ** 2 + (P[m][1] - uy) ** 2
        if dm < r2:
            inside = True
            break
        if dm == r2:
            onc.append(m)
    if not inside:
        tris.append((i, j, k) if cr(i, j, k) > 0 else (i, k, j))
        if onc:
            ties.append((i, j, k, tuple(onc)))
need(not ties, 'cocircular empty circle present: %r' % ties)
Ttot = len(tris)
need(Ttot == 2 * n - b - 2, 'Euler')
need(sum(cr(*t) for t in tris) == sum(P[hull[t]][0] * P[hull[(t + 1) % b]][1] - P[hull[(t + 1) % b]][0] * P[hull[t]][1] for t in range(b)), 'area')
E = {}
for t in tris:
    for a, c in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        E.setdefault(frozenset((a, c)), []).append(t)
need(all(len(v) <= 2 for v in E.values()), 'nonmanifold')
bed = sorted(tuple(sorted(e)) for e, v in E.items() if len(v) == 1)
need(bed == sorted(tuple(sorted((hull[t], hull[(t + 1) % b]))) for t in range(b)), 'boundary edges')
for e, v in E.items():
    if len(v) == 2:
        a, c = tuple(e)
        x = [w for w in v[0] if w not in e][0]
        y = [w for w in v[1] if w not in e][0]
        need(cr(a, c, x) * cr(a, c, y) < 0, 'opposite sides')
        ux, uy = circ(*v[0])
        r2 = (P[x][0] - ux) ** 2 + (P[x][1] - uy) ** 2
        need((P[y][0] - ux) ** 2 + (P[y][1] - uy) ** 2 > r2, 'local Delaunay strict')
need(set(w for t in tris for w in t) == set(range(n)), 'all used')


def te(t):
    return [tuple(sorted(p)) for p in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]


info, caps = [], []
for e in bed:
    if d2(*e) > 2:
        (t,) = E[frozenset(e)]
        oth = [f for f in te(t) if f != e]
        area = F(abs(cr(*t)), 2)
        short = all(d2(*f) <= 2 for f in oth)
        info.append({'edge': list(e), 'tri': list(t), 'long_d2': str(d2(*e)), 'other_d2': [str(d2(*f)) for f in oth],
                     'other_d2_float': [float(d2(*f)) for f in oth], 'area': str(area), 'area_float': float(area),
                     'both_other_short': short, 'area_lt_half': area < F(1, 2)})
        if short and area < F(1, 2):
            caps.append(t)
R = [t for t in tris if t not in caps]
adj = {}
for t in R:
    for a, c in te(t):
        adj.setdefault(a, set()).add(c)
        adj.setdefault(c, set()).add(a)
comps, seen = [], set()
for v0 in sorted(adj):
    if v0 in seen:
        continue
    st, cc = [v0], set([v0])
    seen.add(v0)
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                cc.add(y)
                st.append(y)
    comps.append(sorted(cc))


def rots(c, s):
    return {(c, s), (-s, c), (-c, -s), (s, -c)}


reps = []
ocl = []
for i in range(n):
    key = None
    for k, rep in enumerate(reps):
        if (S[rep][2], S[rep][3]) in rots(S[i][2], S[i][3]):
            key = k
            break
    if key is None:
        reps.append(i)
        key = len(reps) - 1
    ocl.append(key)
groups = [sorted(i for i in range(n) if ocl[i] == k) for k in range(len(reps))]
mixed = sorted(set(tuple(sorted(f)) for t in R for f in te(t) if ocl[f[0]] != ocl[f[1]]))
out = {'input_sha256': h, 'pairs_checked': npairs, 'min_centre_d2': str(min_d2), 'b': b, 'hull_ccw': hull,
       'collinear_boundary_centres': n_collinear_boundary,
       'interior': sorted(set(range(n)) - set(hull)), 'n_tri': Ttot, 'cocircular_ties': ties,
       'long_boundary_edges': info, 'caps': [list(t) for t in caps], 'n_R': len(R), 'G_rem_components': comps,
       'orientation_groups': groups, 'n_mixed_edges_in_R': len(mixed), 'mixed_edges': [list(m) for m in mixed],
       'triangles': sorted(tuple(sorted(t)) for t in tris)}
with open(os.path.join(HERE, 'adv_calibration.json'), 'w', newline='\n') as fh:
    json.dump(out, fh, indent=1)
print(json.dumps({k: out[k] for k in out if k not in ('triangles', 'mixed_edges', 'long_boundary_edges')}))
for x in info:
    print(x['edge'], x['tri'], 'other', ['%.4f' % v for v in x['other_d2_float']], 'area %.4f' % x['area_float'], x['both_other_short'], x['area_lt_half'])
