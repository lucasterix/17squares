"""Standalone exact verifier for CLASS-PROFILE charge certificates.

Setting.  T = certificate['target'].  A packing of 17 closed unit squares with disjoint
interiors in [0, L]^2, L <= T, is scaled about the origin by lambda = T/L >= 1 and every
square is shrunk back to side 1 about its centre: this gives a packing in [0, T]^2 with the
same angles and all centre coordinates multiplied by lambda.  Classes are therefore stated
at side T; at side L the class thresholds scale by L/T.  Finally everything is scaled by
A = (4613/1000)/T to Kleddamag's native container [0, 4613/1000] with parents of side A.

A class k is given by one representative PIECE: a closed centre box (T-units) and a gapless
chain of half-angle intervals [a,b] (core at the midpoint t, side B, strict inside every
parent of the interval, conservative centre envelope).  The certificate's `classes[k]
['coverage']` text states why every placement of the class is D4-equivalent to a placement
in the piece (the charge is D4-invariant, so Gamma_k = min over the piece is a lower bound
for the charge of every square of class k).

Claim checked: sum_k n_k * Gamma_k > M (budget).  Consequently no packing contains distinct
squares s_1..s_N with n_k of them in class k (for every k): the remaining squares carry
charge >= 0 and the disjoint cores would carry more than the budget allows.

Requires KLEDDAMAG_SRC (Kleddamag commit 57519bb).  Run without -O.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_box as xb
from exact_general import expand
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA


def class_min(cl, data, A, rden):
    X0, X1, Y0, Y1 = (F(v) for v in cl['box'])
    assert X0 <= X1 and Y0 <= Y1
    box_nat = (A * X0, A * X1, A * Y0, A * Y1)
    cursor = F(cl['chain_start']); gam = None; n = 0
    for (a, b, t, B) in cl['entries']:
        a, b, t, B = F(a), F(b), F(t), F(B)
        assert a == cursor and a < b, 'interval chain'
        H = check_interval(a, b, t, B, A, rden)
        m = xb.min_units(data, t, B, H, box_nat)
        if m is not None:
            gam = m if gam is None else min(gam, m)
        cursor = b; n += 1
    assert cursor == F(cl['chain_end']), 'chain end'
    return gam, n


def main(path, base_cert_path):
    cert = json.load(open(path))
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A
    assert len(cert['point_orbits']) == len(base['point_orbits'])
    for p, q in zip(cert['point_orbits'], base['point_orbits']):
        assert p[0] == q[0] and p[1] == q[1] and type(p[2]) is int and p[2] >= 0
    assert len(cert['threshold_orbits']) == len(base['threshold_orbits'])
    for p, q in zip(cert['threshold_orbits'], base['threshold_orbits']):
        assert {k: v for k, v in p.items() if k != 'weight'} == {k: v for k, v in q.items() if k != 'weight'}
        assert type(p['weight']) is int and p['weight'] >= 0
    c = dict(base); c['point_orbits'] = cert['point_orbits']; c['threshold_orbits'] = cert['threshold_orbits']
    c['budget_units'] = cert['budget_units']
    data = expand(c)
    M = cert['budget_units']
    t0 = time.time(); gams = []; rows = []
    for cl in cert['classes']:
        full = F(cl['chain_end']) ** 2 + 2 * F(cl['chain_end']) > 1
        g, n = class_min(cl, data, A, cert['r_denominator'])
        gams.append(g); rows.append(dict(name=cl['name'], intervals=n, gamma=g, reaches_45deg=full))
    prof = cert['profile']
    assert len(prof) == len(gams) and all(type(v) is int and v >= 0 for v in prof)
    total = 0
    for nk, g in zip(prof, gams):
        if nk:
            assert g is not None, 'class with positive count but empty region'
            total += nk * g
    ok = total > M
    res = dict(status='PASS' if ok else 'FAIL', target=str(T), profile=prof, budget_units=M, classes=rows,
               sum_n_gamma=total, surplus=total - M, seconds=time.time() - t0,
               certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
    print(json.dumps(res, indent=1))
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
