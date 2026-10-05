"""Exact verification of class-restricted charge certificates built on Kleddamag's
4.66001 site/rule system (re-weighted), using Kleddamag's own exact geometry and
integer sweep (global_src/exact_general.geometry, integer_sweep.accumulate).

Statement verified (example 'max tilt'): for container side T (rational), no packing
of 17 unit squares in [0,T]^2 has all tilts in the half-angle range [0,tmax] (i.e.
tilt <= 2*atan(tmax) mod the D4 symmetry of the charge), because
    17 * Gamma_class > M,
Gamma_class = exact minimum of the integer charge over every parent placement with
half-angle in the covered intervals (strict concentric cores), M = exact budget.

Native units as in Kleddamag: container 4613/1000, parent side A = (4613/1000)/T.
"""
import os, sys, json, time, pickle, hashlib
from fractions import Fraction as F
import numpy as np
KSRC = os.environ.get('KLEDDAMAG_SRC', '/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src')
sys.path.insert(0, KSRC)
from exact_general import expand, geometry
from integer_sweep import accumulate, trig

LNAT = F(4613, 1000)

def integer_weights_from_orbits(c, w_orbit, scale):
    """Round orbit weights (float) DOWN to integers at the given scale; rebuild the
    certificate dict with these weights (point orbits first, then threshold orbits,
    same order as kopt.orbits_from_cert)."""
    cc = json.loads(json.dumps(c))
    npo = len(cc['point_orbits'])
    for i in range(npo):
        x, y, _ = cc['point_orbits'][i]
        cc['point_orbits'][i] = [x, y, int(np.floor(max(w_orbit[i], 0.0) * scale))]
    for j, e in enumerate(cc['threshold_orbits']):
        e['weight'] = int(np.floor(max(w_orbit[npo + j], 0.0) * scale))
    return cc

def budget_of(points, pw, triggers, tw):
    return sum(pw) + sum((1 if rules else sum(coeff) // k) * w for (tri, k, coeff, rules), w in zip(triggers, tw))

def native_interval(a, b, A, den=10**10):
    """exact core data for half-angle interval [a,b] (native units, parent side A)."""
    t = (a + b) / 2
    cc, ss = trig(t)
    g = []; f = []
    for u in (a, b):
        c0, s0 = trig(u)
        dot = cc * c0 + ss * s0; cross = abs(cc * s0 - ss * c0)
        assert dot > 0 and dot >= cross, 'angle range'
        g.append(dot + cross); f.append(c0 + s0)
    gmax = max(g)
    B = F(int(A / gmax * den) - 1, den)
    assert A - B * gmax > 0, 'core not strict'
    r_exact = A * min(f) / 2
    r = F(int(r_exact * den), den)          # rounded down: envelope enlarged (conservative)
    assert r <= r_exact
    assert B * (cc + ss) / 2 <= r < LNAT / 2, 'parent envelope'
    H = LNAT / 2 - r
    return t, B, H

def verify(cert_path, w_orbit, scale, T, intervals, count, extra_classes=(), log_every=50):
    c = json.load(open(cert_path))
    cc = integer_weights_from_orbits(c, w_orbit, scale)
    points, pw, triggers, tw, D = expand_noassert(cc)
    M = budget_of(points, pw, triggers, tw)
    A = LNAT / T
    data = (points, pw, triggers, tw, D)
    t0 = time.time()
    gam = None
    for k, (a, b) in enumerate(intervals):
        t, B, H = native_interval(F(a), F(b), A)
        arrays = geometry(*data, t, B, H)
        m, cells, win = accumulate(*arrays)
        gam = int(m) if gam is None else min(gam, int(m))
        if k % log_every == 0:
            print(f'  interval {k}/{len(intervals)} min so far {gam} t={time.time()-t0:.0f}s', flush=True)
    return dict(M=M, Gamma=gam, count=count, holds=count * gam > M, seconds=time.time() - t0)

def expand_noassert(cc):
    """expand() checks budget==cert budget; patch the stored budget first."""
    points, pw = None, None
    # compute budget consistent with new weights using expand's own conventions
    tmp = json.loads(json.dumps(cc))
    tmp['budget_units'] = 0
    try:
        expand(tmp)
    except Exception as e:
        msg = str(e)
    # re-run with the correct budget: compute via a light re-implementation
    import exact_general as eg
    D = tmp.get('coordinate_denominator', 100000)
    LD = int(F(tmp['L']) * D)
    pts = []; wts = []
    for x, y, w in tmp['point_orbits']:
        oo = sorted({(a, b) for u, v in [(x, y), (y, x)] for a in (u, LD - u) for b in (v, LD - v)})
        pts += oo; wts.extend([w] * len(oo))
    trig_list = []; twl = []
    for entry in tmp['threshold_orbits']:
        group = entry['sets']; w = entry['weight']; k = entry.get('threshold', 2)
        size = len(group[0]); coeff = tuple(entry.get('coefficients', [1] * size))
        rules = tuple(entry.get('winning_masks', ()))
        trig_list.extend([(tri, k, coeff, rules) for tri in group]); twl.extend([w] * len(group))
    tmp['budget_units'] = budget_of(pts, wts, trig_list, twl)
    return expand(tmp)
