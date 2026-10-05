"""Standalone exact verifier for the 'maximal tilt' charge certificate.

Claim.  Let T = certificate['target'] (rational).  Every packing of 17 closed unit
squares with pairwise disjoint interiors in a square of side L <= T contains a square
whose tilt (angle to the nearest coordinate axis) exceeds 2*atan(tmax).

Method (Kleddamag-type charging, re-weighted).  Rescale so that the container is
4613/1000 and parents have side A = (4613/1000)/T.  The certificate lists the rational
site orbits and rule orbits of Kleddamag's 4.66001 certificate (sha256 checked) with NEW
nonnegative integer weights, and a gapless chain of half-angle intervals [a,b] covering
[0, tmax].  For each interval the verifier checks exactly that the concentric core of
side B at the midpoint angle lies strictly inside every parent with half-angle in [a,b],
computes with Kleddamag's exact integer sweep the minimum charge over a conservative
cover of all legal centres, and takes Gamma = min over intervals.  The global budget M is
recomputed from the weights.  If 17*Gamma > M, seventeen parents with half-angles (mod the
D4 symmetry of the charge) in [0,tmax] cannot exist: their cores would be pairwise
disjoint and carry total charge >= 17*Gamma > M.  A packing in [0,L]^2 with L <= T is a
packing in [0,T]^2.

Requires Kleddamag's global_src (pinned commit 57519bb) via KLEDDAMAG_SRC.
Run without -O.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
KSRC = os.environ.get('KLEDDAMAG_SRC')
if not KSRC:
    raise SystemExit('set KLEDDAMAG_SRC to .../bounds/4.66001/global_src of Kleddamag commit 57519bb')
sys.path.insert(0, KSRC)
from exact_general import expand, geometry
from integer_sweep import accumulate, trig

LNAT = F(4613, 1000)
BASE_SHA = '280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5'

def check_interval(a, b, t, B, A, rden):
    assert t == (a + b) / 2
    cc, ss = trig(t)
    g = []; f = []
    for u in (a, b):
        c0, s0 = trig(u)
        dot = cc * c0 + ss * s0; cross = abs(cc * s0 - ss * c0)
        assert dot > 0 and dot >= cross, 'angle range'
        g.append(dot + cross); f.append(c0 + s0)
    assert A - B * max(g) > 0, 'core not strict'
    r_exact = A * min(f) / 2
    r = F(int(r_exact * rden), rden)
    assert r <= r_exact
    assert B * (cc + ss) / 2 <= r < LNAT / 2, 'parent envelope'
    return LNAT / 2 - r

def main(path, base_cert_path):
    cert = json.load(open(path))
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A
    tmax = F(cert['tmax'])
    # structure must equal the base certificate except for weights
    assert len(cert['point_orbits']) == len(base['point_orbits'])
    for p, q in zip(cert['point_orbits'], base['point_orbits']):
        assert p[0] == q[0] and p[1] == q[1] and type(p[2]) is int and p[2] >= 0
    assert len(cert['threshold_orbits']) == len(base['threshold_orbits'])
    for p, q in zip(cert['threshold_orbits'], base['threshold_orbits']):
        assert {k: v for k, v in p.items() if k != 'weight'} == {k: v for k, v in q.items() if k != 'weight'}
        assert type(p['weight']) is int and p['weight'] >= 0
    c = dict(base); c['point_orbits'] = cert['point_orbits']; c['threshold_orbits'] = cert['threshold_orbits']
    c['budget_units'] = cert['budget_units']
    points, pw, triggers, tw, D = expand(c)      # checks orbits, budget equality and < 2^50
    M = cert['budget_units']
    cursor = F(0); gam = None; t0 = time.time()
    rows = []
    for k, (a, b, t, B) in enumerate(cert['entries']):
        a, b, t, B = F(a), F(b), F(t), F(B)
        assert a == cursor and a < b, 'interval chain'
        H = check_interval(a, b, t, B, A, cert['r_denominator'])
        m, cells, win = accumulate(*geometry(points, pw, triggers, tw, D, t, B, H))
        rows.append((k, int(m), int(cells)))
        gam = int(m) if gam is None else min(gam, int(m))
        cursor = b
    assert cursor == tmax, 'coverage of [0,tmax]'
    ok = 17 * gam > M
    res = dict(status='PASS' if ok else 'FAIL', target=str(T), tmax=str(tmax), intervals=len(rows),
               budget_units=M, minimum_units=gam, surplus=17 * gam - M, seconds=time.time() - t0,
               certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
    print(json.dumps(res, indent=1))
    return ok

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
