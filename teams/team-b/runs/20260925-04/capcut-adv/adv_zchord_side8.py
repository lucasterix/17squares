"""capcut-adv (side-eight perturbation variant): exact randomized falsification attempt for Lemma 1 and Theorem Z.
Point sets with pairwise distance >= 1 (zigzag near-lines, which produce caps),
Delaunay triangulation followed by random legal edge flips (Theorem Z claims ANY
edge-to-edge triangulation), caps deleted, G_rem components computed; whenever
G_rem is disconnected, a Z-chord with (a)-(d) must exist and is checked exactly.
Lemma 1 (obtuse apex) is checked on every cap. Seeded, deterministic, Fractions
only, explicit raises, never -O. This is a test, not a proof."""
import json, os, random, time
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(20260926)
CPU_BUDGET = 10.0
t0 = time.process_time()


def need(c, m):
    if not c:
        raise RuntimeError(m)


def run(P, nflips):
    n = len(P)
    d2 = lambda i, j: (P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2
    cr = lambda i, j, k: (P[j][0] - P[i][0]) * (P[k][1] - P[i][1]) - (P[j][1] - P[i][1]) * (P[k][0] - P[i][0])
    if all(cr(0, 1, k) == 0 for k in range(2, n)):
        return None
    def inc(a, b, c, d):
        m = []
        for p in (a, b, c):
            dx, dy = P[p][0] - P[d][0], P[p][1] - P[d][1]
            m.append((dx, dy, dx * dx + dy * dy))
        (a1, a2, a3), (b1, b2, b3), (c1, c2, c3) = m
        return a1 * (b2 * c3 - b3 * c2) - a2 * (b1 * c3 - b3 * c1) + a3 * (b1 * c2 - b2 * c1)
    tris = []
    for i, j, k in combinations(range(n), 3):
        o = cr(i, j, k)
        if o == 0:
            continue
        t = (i, j, k) if o > 0 else (i, k, j)
        vals = [inc(t[0], t[1], t[2], m) for m in range(n) if m not in t]
        if any(v > 0 for v in vals):
            continue
        if any(v == 0 for v in vals):
            return None  # tie: skip sample
        tris.append(t)
    # hull (with collinear) via edges in one triangle; check Euler
    def edge_map(tr):
        E = {}
        for t in tr:
            for a, c in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                E.setdefault(frozenset((a, c)), []).append(t)
        return E
    E = edge_map(tris)
    bed = [e for e, v in E.items() if len(v) == 1]
    bverts = set(v for e in bed for v in e)
    need(len(tris) == 2 * n - len(bverts) - 2, 'Euler')
    # random legal flips -> arbitrary triangulation
    for _ in range(nflips):
        E = edge_map(tris)
        inner = [e for e, v in E.items() if len(v) == 2]
        e = rng.choice(inner)
        t1, t2 = E[e]
        a, c = tuple(e)
        x = [w for w in t1 if w not in e][0]
        y = [w for w in t2 if w not in e][0]
        # flip allowed iff segment xy crosses ac properly (convex quad)
        if cr(x, y, a) * cr(x, y, c) < 0 and cr(a, c, x) * cr(a, c, y) < 0:
            tris.remove(t1); tris.remove(t2)
            for t in ((x, y, a), (y, x, c)):
                tris.append(t if cr(*t) > 0 else (t[0], t[2], t[1]))
    E = edge_map(tris)
    need(all(cr(*t) > 0 for t in tris), 'orientation')
    bed = set(e for e, v in E.items() if len(v) == 1)
    caps, apex, longe = [], {}, {}
    for e in bed:
        (t,) = E[e]
        oth = [frozenset(f) for f in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if frozenset(f) != e]
        if d2(*tuple(e)) > 2 and all(d2(*tuple(f)) <= 2 for f in oth) and F(cr(*t), 2) < F(1, 2):
            q = [w for w in t if w not in e][0]
            ea, eb = tuple(e)
            dot = (P[ea][0] - P[q][0]) * (P[eb][0] - P[q][0]) + (P[ea][1] - P[q][1]) * (P[eb][1] - P[q][1])
            need(dot < 0, 'LEMMA 1 FAILS %r' % (t,))
            caps.append(t); apex[t] = q; longe[t] = e
    capset = set(caps)
    R = [t for t in tris if t not in capset]
    adj = {}
    for t in R:
        for a, c in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            adj.setdefault(a, set()).add(c); adj.setdefault(c, set()).add(a)
    comp = {}
    for v0 in adj:
        if v0 in comp:
            continue
        comp[v0] = v0; st = [v0]
        while st:
            x = st.pop()
            for y in adj[x]:
                if y not in comp:
                    comp[y] = v0; st.append(y)
    ncomp = len(set(comp.values()))
    res = {'n': n, 'caps': len(caps), 'ncomp': ncomp, 'z': 0}
    if ncomp <= 1:
        return res
    # find Z-chords: interior edge shared by two caps with apex u / v as in (b)
    zs = []
    for e, v in E.items():
        if len(v) == 2 and v[0] in capset and v[1] in capset:
            T, T2 = v
            u, w_ = apex[T], apex[T2]
            if u != w_ and u in e and w_ in e and w_ in longe[T] and u in longe[T2]:
                zs.append((T, T2))
    need(zs, 'THEOREM Z FAILS: disconnected G_rem without Z-chord')
    for T, T2 in zs:
        u, v = apex[T], apex[T2]
        need(1 <= d2(u, v) <= 2, '(a) length')
        w = [x for x in longe[T] if x != v][0]; w2 = [x for x in longe[T2] if x != u][0]
        need(cr(u, v, w) * cr(u, v, w2) < 0, '(b) opposite')
        # (c) K in H1 cap H2, distances, sin^2 alpha
        for (p, q, r) in ((v, w, u), (u, w2, v)):
            s0 = cr(p, q, r)
            need(all(cr(p, q, k) * s0 >= 0 for k in range(n)), '(c) supporting')
            need(s0 * s0 < F(1, 2) * d2(p, q), '(c) dist')
        need(cr(v, u, w) ** 2 < F(1, 2) * d2(u, v) * d2(v, w), '(c) sin alpha')
        need(cr(u, v, w2) ** 2 < F(1, 2) * d2(u, v) * d2(u, w2), '(c) sin beta')
        # (d) each closed side has >= 4 centres
        sa = sum(1 for k in range(n) if cr(u, v, k) * cr(u, v, w) >= 0)
        sb = sum(1 for k in range(n) if cr(u, v, k) * cr(u, v, w2) >= 0)
        need(sa >= 4 and sb >= 4, '(d) four per side %d %d' % (sa, sb))
    res['z'] = len(zs)
    return res


stats = {'samples': 0, 'skipped': 0, 'with_caps': 0, 'disconnected': 0, 'zchords_checked': 0, 'max_caps': 0}
BASE = [(-3, F(-3, 20)), (-1, F(-1, 10)), (0, 0), (1, 0), (2, F(1, 10)), (4, F(3, 20))]
while time.process_time() - t0 < CPU_BUDGET:
    P = [(F(a) + F(rng.randint(-40, 40), 1000), F(b) + F(rng.randint(-40, 40), 1000)) for a, b in BASE]
    if any((P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2 < 1 for i in range(6) for j in range(i)):
        continue
    extra, tries = rng.randint(0, 4), 0
    while len(P) < 6 + extra and tries < 400:
        tries += 1
        x = F(rng.randint(-5000, 6000), 1000); y = F(rng.randint(-2500, 2500), 1000)
        if all((x - a) ** 2 + (y - b) ** 2 >= 1 for a, b in P):
            P.append((x, y))
    r = run(P, rng.randint(0, 12))
    stats['samples'] += 1
    if r is None:
        stats['skipped'] += 1
        continue
    stats['with_caps'] += r['caps'] > 0
    stats['max_caps'] = max(stats['max_caps'], r['caps'])
    stats['disconnected'] += r['ncomp'] > 1
    stats['zchords_checked'] += r['z']
stats['cpu_s'] = round(time.process_time() - t0, 2)
with open(os.path.join(HERE, 'adv_zchord_side8.json'), 'w', newline='\n') as fh:
    json.dump(stats, fh, indent=1)
print(stats)
