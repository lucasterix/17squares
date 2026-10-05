"""Standalone exact verifier for the two-class tilt-profile certificate.

Claim.  Let T = certificate['target'].  Every packing of 17 closed unit squares with
pairwise disjoint interiors in a square of side L <= T has at least two squares whose tilt
(angle to the nearest coordinate axis) exceeds 2*atan(tlo).

Method.  As verify_maxtilt_cert.py (re-weighted Kleddamag 4.66001 system, exact integer
sweep), with two gapless half-angle chains: LOW covers [0, tlo], HIGH covers [tlo, thi]
with thi^2 + 2 thi > 1 (thi > tan(pi/8)).  Gamma_low, Gamma_high are the exact minima.
If at most one square had tilt > 2*atan(tlo), then (after the D4 symmetry of the charge,
square by square) at least 16 cores carry charge >= Gamma_low and the remaining one
>= min(Gamma_low, Gamma_high); so 16*Gamma_low + min(Gamma_low, Gamma_high) > M is a
contradiction with the budget of disjoint cores.  Requires KLEDDAMAG_SRC; run without -O.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
KSRC = os.environ.get('KLEDDAMAG_SRC')
if not KSRC:
    raise SystemExit('set KLEDDAMAG_SRC to .../bounds/4.66001/global_src of Kleddamag commit 57519bb')
sys.path.insert(0, KSRC)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_general import expand, geometry
from integer_sweep import accumulate
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA

def chain_min(entries, start, end, A, rden, data):
    cursor = F(start); gam = None; rows = []
    for k, (a, b, t, B) in enumerate(entries):
        a, b, t, B = F(a), F(b), F(t), F(B)
        assert a == cursor and a < b, 'interval chain'
        H = check_interval(a, b, t, B, A, rden)
        m, cells, win = accumulate(*geometry(*data, t, B, H))
        gam = int(m) if gam is None else min(gam, int(m)); rows.append(int(m))
        cursor = b
    assert cursor == F(end), 'chain end'
    return gam, len(rows)

def main(path, base_cert_path):
    cert = json.load(open(path))
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A
    tlo = F(cert['tlo']); thi = F(cert['thi'])
    assert 0 < tlo < thi and thi * thi + 2 * thi > 1, 'high chain must reach tan(pi/8)'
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
    t0 = time.time()
    g_lo, n_lo = chain_min(cert['low_entries'], 0, tlo, A, cert['r_denominator'], data)
    g_hi, n_hi = chain_min(cert['high_entries'], tlo, thi, A, cert['r_denominator'], data)
    total = 16 * g_lo + min(g_lo, g_hi)
    ok = total > M
    res = dict(status='PASS' if ok else 'FAIL', target=str(T), tlo=str(tlo), thi=str(thi),
               low_intervals=n_lo, high_intervals=n_hi, budget_units=M, gamma_low=g_lo, gamma_high=g_hi,
               surplus=total - M, seconds=time.time() - t0,
               certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
    print(json.dumps(res, indent=1))
    return ok

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
