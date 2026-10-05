"""Unit-Test der Regel-Bahnen (F/schranke): row == row_sparse == Brute-Force == Möbius-Boxen; expand() exakt.
usage: source env.sh; python3 tools/test_rules.py"""
import os, sys, math
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np
import rule_orbits as ro
from kopt import OrbitSystem

rng = np.random.default_rng(1)
TT = float(ro.T)
# kleine synthetische Basis: 40 zufällige Punkt-Bahnen
reg = ro.SiteRegistry([])
base_orbits = []
for _ in range(40):
    X, Y = ro.native(rng.uniform(0.5, TT - 0.5), rng.uniform(0.5, TT - 0.5))
    pts = ro.d4_points(X, Y)
    base_orbits.append(dict(kind='pt', images=[(reg.get(p),) for p in pts], k=1, coeffs=(1,), masks=(), budget=1))
rules = []
for _ in range(25):
    c = rng.uniform(1.0, TT - 1.0, 2)
    n = int(rng.integers(3, 6))
    sites = [tuple(c + rng.normal(0, 0.25, 2)) for _ in range(n)]
    if rng.random() < 0.5:
        # 2-aus-n bzw. Mehrheit bzw. (2,1,1,1)>=3
        if n == 4 and rng.random() < 0.5:
            rules.append(dict(sites=sites, kind='thr', k=3, coeffs=(2, 1, 1, 1)))
        else:
            rules.append(dict(sites=sites, kind='thr', k=int(rng.integers(1, n + 1)), coeffs=(1,) * n))
    else:
        # zufällige schneidende Familie: alle Mengen mit Site 0 plus Mehrheiten
        ms = sorted({m for m in range(1, 2 ** n) if (m & 1) or bin(m).count('1') * 2 > n} & {m for m in range(1, 2 ** n) if (m & 1)})
        ms = [m for m in ms if bin(m).count('1') <= 2][:4]
        rules.append(dict(sites=sites, kind='mask', masks=tuple(ms)))
rule_orbits = [ro.to_orbit(r, reg) for r in rules]
rule_orbits = [o for o in rule_orbits if o is not None]
budget = ro.validate_with_expand(rule_orbits)
print('expand() ok fuer %d Regel-Bahnen, Budget-Einheiten %d' % (len(rule_orbits), budget))
xy = np.array([ro.t_units(X, Y) for X, Y in reg.pts])
orbits = base_orbits + [{k: v for k, v in o.items() if k in ('kind', 'images', 'k', 'coeffs', 'masks', 'budget')} for o in rule_orbits]
S = OrbitSystem(xy, orbits)
assert np.allclose(S.cost, [len(o['images']) * o['budget'] for o in orbits])


def brute(p, b):
    cx, cy, th = p; c, s = math.cos(th), math.sin(th)
    cap = set()
    for i, (x, y) in enumerate(xy):
        u = c * (x - cx) + s * (y - cy); v = -s * (x - cx) + c * (y - cy)
        if abs(u) <= b and abs(v) <= b:
            cap.add(i)
    r = np.zeros(len(orbits))
    for o, ob in enumerate(orbits):
        for im in ob['images']:
            m = [s_ in cap for s_ in im]
            if ob['masks']:
                f = any(all(((mk >> i) & 1) == 0 or m[i] for i in range(len(im))) for mk in ob['masks'])
            else:
                f = sum(cc for cc, mm in zip(ob['coeffs'], m) if mm) >= ob['k']
            r[o] += f
    return r


W = {o: 1.0 + 0.1 * o for o in range(len(orbits))}
Wv = np.array([W[o] for o in range(len(orbits))])
bad = 0; nfire = 0
for t in range(4000):
    r_ = rule_orbits[int(rng.integers(len(rule_orbits)))]
    sx, sy = r_['rule']['sites'][0]
    p = (sx + rng.normal(0, 0.4), sy + rng.normal(0, 0.4), float(rng.uniform(-math.pi / 4, math.pi / 4)))
    b = 0.4997
    r1 = S.row(p, b)
    idx, vals = S.row_sparse(p, b); r2 = np.zeros(len(orbits)); r2[idx] = vals
    r3 = brute(p, b)
    u0, u1, v0, v1, w = S.fs.boxes(p[2], b, W)
    c, s = math.cos(p[2]), math.sin(p[2]); uc = c * p[0] + s * p[1]; vc = -s * p[0] + c * p[1]
    q4 = float(w[(u0 <= uc) & (uc <= u1) & (v0 <= vc) & (vc <= v1)].sum())
    nfire += int(r3[len(base_orbits):].sum() > 0)
    if not (np.array_equal(r1, r2) and np.array_equal(r1, r3) and abs(q4 - float(r1 @ Wv)) < 1e-9):
        bad += 1
        if bad < 5:
            print('ABWEICHUNG', p, r1 @ Wv, r2 @ Wv, r3 @ Wv, q4)
print('Zufallslagen 4000, davon mit feuernder Regel %d, Abweichungen %d' % (nfire, bad))
assert bad == 0
print('TEST OK')
