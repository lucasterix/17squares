"""capcut calibration gate (B-20260925-014 rev 1), exact arithmetic only.

Input (pinned, read-only): teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
(sha256 80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70).
Coordinates and frames are used exactly as given (Fractions); nothing is rounded.

Steps: exact legality recheck (containment + separating axes), exact convex
hull with collinear boundary centres, exact Delaunay triangulation by
empty-circumcircle enumeration (in-circle determinants), tie rule for
cocircular empty polygons = lifting z_i=|p_i|^2 - delta^(i+1) (0<delta<<1),
i.e. fan from the smallest-index vertex of each cocircular Delaunay polygon.
Then S_minus, deleted caps, G_rem components, orientation classes.
Run: python calibrate_v1.py  (never with -O). Writes CALIBRATION.json.
"""
import hashlib, json, os, sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
INP = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'


def fail(msg):
    raise RuntimeError(msg)


raw = open(INP, 'rb').read()
if hashlib.sha256(raw).hexdigest() != SHA:
    # tolerate CRLF checkout only if LF-normalised bytes match
    if hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest() != SHA:
        fail('input sha256 mismatch')
data = json.loads(raw.decode('utf-8'))
L = F(data['L'])
if L != F(11689, 2500):
    fail('L is not V')
P, FR = [], []
for s in data['squares']:
    x, y, c, si = F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])
    if c * c + si * si != 1:
        fail('frame not unit')
    P.append((x, y)); FR.append((c, si))
n = len(P)
if n != 17:
    fail('n != 17')

# ---------- legality (exact) ----------
def corners(i):
    (x, y), (c, s) = P[i], FR[i]
    h = F(1, 2)
    out = []
    for a, b in ((h, h), (-h, h), (-h, -h), (h, -h)):
        out.append((x + a * c - b * s, y + a * s + b * c))
    return out

CORN = [corners(i) for i in range(n)]
for i in range(n):
    for (qx, qy) in CORN[i]:
        if not (0 <= qx <= L and 0 <= qy <= L):
            fail('containment fails for square %d' % i)

def separated(i, j):
    for k in (i, j):
        c, s = FR[k]
        for ax in ((c, s), (-s, c)):
            pi = [ax[0] * X + ax[1] * Y for X, Y in CORN[i]]
            pj = [ax[0] * X + ax[1] * Y for X, Y in CORN[j]]
            if max(pi) <= min(pj) or max(pj) <= min(pi):
                return True
    return False

for i, j in combinations(range(n), 2):
    if not separated(i, j):
        fail('overlap %d %d' % (i, j))

# ---------- orientation classes modulo pi/2 ----------
def canon(c, s):
    for _ in range(4):
        if c > 0 and s >= 0:
            return (c, s)
        c, s = -s, c
    fail('canon')

classes = {}
ocls = []
for i in range(n):
    key = canon(*FR[i])
    if key not in classes:
        classes[key] = 'O%d' % len(classes)
    ocls.append(classes[key])

# ---------- geometry helpers ----------
def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def d2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

def incircle(a, b, c, d):
    # >0 : d strictly inside circumcircle of ccw (a,b,c); 0 cocircular
    m = []
    for p in (a, b, c):
        dx, dy = p[0] - d[0], p[1] - d[1]
        m.append((dx, dy, dx * dx + dy * dy))
    (a1, a2, a3), (b1, b2, b3), (c1, c2, c3) = m
    return a1 * (b2 * c3 - b3 * c2) - a2 * (b1 * c3 - b3 * c1) + a3 * (b1 * c2 - b2 * c1)

for i, j in combinations(range(n), 2):
    if d2(P[i], P[j]) < 1:
        fail('centres closer than 1')

# ---------- hull with collinear boundary centres ----------
boundary = []
for i in range(n):
    on = False
    for j in range(n):
        for k in range(n):
            if len({i, j, k}) < 3:
                continue
            # i on boundary iff exists hull edge line through i: all points weakly on one side of line (i,j)
    boundary.append(False)
for i in range(n):
    for j in range(n):
        if j == i:
            continue
        sides = [orient(P[i], P[j], P[k]) for k in range(n) if k not in (i, j)]
        if all(v >= 0 for v in sides) or all(v <= 0 for v in sides):
            boundary[i] = True
            break
bnd = [i for i in range(n) if boundary[i]]
b = len(bnd)

# ---------- Delaunay by empty circumcircle ----------
faces = set()
for i, j, k in combinations(range(n), 3):
    o = orient(P[i], P[j], P[k])
    if o == 0:
        continue
    tri = (i, j, k) if o > 0 else (i, k, j)
    on = []
    ok = True
    for m in range(n):
        if m in tri:
            continue
        v = incircle(P[tri[0]], P[tri[1]], P[tri[2]], P[m])
        if v > 0:
            ok = False
            break
        if v == 0:
            on.append(m)
    if ok:
        faces.add(frozenset((i, j, k) + tuple(on)))

ties = []
tris = []
for fce in faces:
    vs = sorted(fce)
    if len(vs) == 3:
        a, bb, c = vs
        tris.append((a, bb, c) if orient(P[a], P[bb], P[c]) > 0 else (a, c, bb))
        continue
    # cocircular convex polygon: ccw order, fan from smallest index (lifting rule)
    cx = sum(P[v][0] for v in vs) / len(vs); cy = sum(P[v][1] for v in vs) / len(vs)
    import math
    order = sorted(vs, key=lambda v: math.atan2(float(P[v][1] - cy), float(P[v][0] - cx)))
    r = order.index(min(vs)); order = order[r:] + order[:r]
    ties.append(order)
    for t in range(1, len(order) - 1):
        tri = (order[0], order[t], order[t + 1])
        if orient(*(P[v] for v in tri)) <= 0:
            fail('fan orientation')
        tris.append(tri)
tris.sort()

# ---------- verification of the triangulation ----------
def area2(t):
    return orient(P[t[0]], P[t[1]], P[t[2]])

# hull area via ccw boundary order
hc = (sum(P[v][0] for v in bnd) / b, sum(P[v][1] for v in bnd) / b)
import math
bord = sorted(bnd, key=lambda v: math.atan2(float(P[v][1] - hc[1]), float(P[v][0] - hc[0])))
for t in range(b):
    if orient(P[bord[t]], P[bord[(t + 1) % b]], P[bord[(t + 2) % b]]) < 0:
        fail('boundary order not convex (float angle sort failed)')
hull2 = sum(P[bord[t]][0] * P[bord[(t + 1) % b]][1] - P[bord[(t + 1) % b]][0] * P[bord[t]][1] for t in range(b))
if sum(area2(t) for t in tris) != hull2:
    fail('triangle areas do not sum to hull area')
edges = {}
for t in tris:
    for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        edges.setdefault(frozenset(e), []).append(t)
bedges = sorted(tuple(sorted(e)) for e, ts in edges.items() if len(ts) == 1)
if any(len(ts) > 2 for ts in edges.values()):
    fail('nonmanifold edge')
hull_edges = sorted(tuple(sorted((bord[t], bord[(t + 1) % b]))) for t in range(b))
if bedges != hull_edges:
    fail('boundary edges != hull cycle edges')
if len(tris) != 2 * n - b - 2:
    fail('Euler count fails')
used = set(v for t in tris for v in t)
if used != set(range(n)):
    fail('not all centres used')

# ---------- caps and S_minus ----------
def tri_edges(t):
    return [tuple(sorted(e)) for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]

S_minus = []
caps = []
for e in bedges:
    (t,) = edges[frozenset(e)]
    other = [f for f in tri_edges(t) if f != e]
    area = F(abs(area2(t)), 2)
    if d2(P[e[0]], P[e[1]]) > 2 and all(d2(P[f[0]], P[f[1]]) <= 2 for f in other) and area < F(1, 2):
        apex = [v for v in t if v not in e][0]
        S_minus.append({'edge': list(e), 'triangle': list(t), 'apex': apex,
                        'apex_boundary': boundary[apex],
                        'long_d2': str(d2(P[e[0]], P[e[1]])), 'area': str(area)})
        caps.append(t)
rem = [t for t in tris if t not in caps]

# G_rem components (vertex graph of remaining triangles)
adj = {}
for t in rem:
    for f in tri_edges(t):
        adj.setdefault(f[0], set()).add(f[1]); adj.setdefault(f[1], set()).add(f[0])
seen, comps = set(), []
for v in sorted(adj):
    if v in seen:
        continue
    st, comp = [v], []
    seen.add(v)
    while st:
        x = st.pop(); comp.append(x)
        for y in adj[x]:
            if y not in seen:
                seen.add(y); st.append(y)
    comps.append(sorted(comp))
# dual components of remaining triangles (edge adjacency)
dseen, dcomps = set(), []
for t in rem:
    if t in dseen:
        continue
    st, comp = [t], []
    dseen.add(t)
    while st:
        x = st.pop(); comp.append(x)
        for f in tri_edges(x):
            for y in edges[frozenset(f)]:
                if y in rem and y not in dseen:
                    dseen.add(y); st.append(y)
    dcomps.append(sorted(comp))

comp_info = []
for c in comps:
    cl = sorted(set(ocls[v] for v in c))
    mixed_edges = sorted(set(tuple(sorted(f)) for t in rem for f in tri_edges(t)
                             if f[0] in c and ocls[f[0]] != ocls[f[1]]))
    comp_info.append({'vertices': c, 'orientation_classes': cl, 'mixed': len(cl) > 1,
                      'n_mixed_edges': len(mixed_edges), 'mixed_edges': [list(m) for m in mixed_edges]})

# E_T for remaining triangles with all edges <= sqrt2 (then q(T)=area)
ET_short = []
for t in rem:
    if all(d2(P[f[0]], P[f[1]]) <= 2 for f in tri_edges(t)):
        ET_short.append({'triangle': list(t), 'E_T': str(F(abs(area2(t)), 2) - F(1, 2)),
                         'classes': [ocls[v] for v in t]})

out = {
    'input': 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json', 'input_sha256': SHA,
    'L': str(L), 'n': n, 'legality': 'exact: all corners in [0,L]^2; every pair separated by an edge-normal axis',
    'orientation_classes': {v: [str(k[0]), str(k[1])] for k, v in classes.items()},
    'orientation_class_of_centre': ocls,
    'orientation_class_angles_deg_float_info_only': {v: math.degrees(math.atan2(float(k[1]), float(k[0]))) for k, v in classes.items()},
    'boundary_centres_ccw': bord, 'b': b, 'interior_centres': [i for i in range(n) if not boundary[i]],
    'tie_rule': 'lifting z_i=|p_i|^2-delta^(i+1), 0<delta<<1: each cocircular empty polygon is fanned from its smallest index',
    'cocircular_polygons': ties,
    'triangles_ccw': [list(t) for t in tris], 'n_triangles': len(tris),
    'boundary_edges': [list(e) for e in bedges],
    'S_minus': S_minus, 'deleted_caps': [list(t) for t in caps],
    'remaining_triangles': [list(t) for t in rem],
    'G_rem_components': comp_info,
    'G_rem_vertices': sorted(adj), 'centres_not_in_G_rem': [v for v in range(n) if v not in adj],
    'dual_components_of_remaining_triangles': [[list(t) for t in c] for c in dcomps],
    'E_T_all_short_remaining': ET_short,
    'checks': ['sum of triangle areas = hull area', 'boundary edges = hull cycle incl. collinear centres',
               'T = 2n-b-2', 'every edge in <=2 triangles', 'all 17 centres are vertices'],
}
with open(os.path.join(HERE, 'CALIBRATION.json'), 'w', newline='\n') as fh:
    json.dump(out, fh, indent=1)
print('b', b, 'T', len(tris), 'ties', ties)
print('S_minus', [(s['edge'], s['apex'], s['apex_boundary'], s['area']) for s in S_minus])
print('G_rem comps', [(c['vertices'], c['orientation_classes']) for c in comp_info])
print('dual comps', len(dcomps), 'not in G_rem', [v for v in range(n) if v not in adj])
