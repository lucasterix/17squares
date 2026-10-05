"""Standalone exact verifier for UNTIED explicit-pattern charge certificates.

Setting as verify_classprofile.py (scaling of a packing at side L <= T to side T, then to
Kleddamag's native container), but the weights are NOT tied to D4 orbits: every physical site
and every rule image of Kleddamag's 4.66001 system (sha256 checked) carries its own
nonnegative integer weight.  Sites, rule sets, thresholds, coefficients and winning masks are
taken verbatim from the base certificate; the budget is recomputed:
    M = sum_sites w_s + sum_rules budget_r * w_r,  budget_r = 1 (winning masks) or
    floor(sum coeff / k)  (as in Kleddamag's exact_general.expand).
A class is a union of closed centre boxes (T-units) and covers ALL angles mod 90 deg:
theta in [0,45] is swept on the original geometry, theta in [-45,0) on the mirror image
x -> L - x (sites and box mirrored; the mirror of a placement at -theta is a placement at
+theta with the same covered-site pattern).  Each angle half uses the certificate's chain of
half-angle intervals from 0 to chain_end with chain_end^2 + 2 chain_end > 1.

Claim: sum_k n_k Gamma_k > M; hence no packing has distinct squares with n_k of them in
class k (all k).  Requires KLEDDAMAG_SRC; run without -O.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_box as xb
from exact_general import expand
from boolean_rule import expansion
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA


def base_structure(base):
    """points and trigger images in exact_general.expand order (weights ignored)."""
    b = dict(base)
    pts, pw, trig, tw, D = expand(b)
    return pts, trig, D


def untied_data(base, wsites, wrules):
    pts, trig, D = base_structure(base)
    assert len(wsites) == len(pts) and len(wrules) == len(trig)
    assert all(type(v) is int and v >= 0 for v in wsites) and all(type(v) is int and v >= 0 for v in wrules)
    M = sum(wsites) + sum((1 if rules else sum(coeff) // k) * w for (tri, k, coeff, rules), w in zip(trig, wrules))
    absolute = sum(wsites) + sum(w * sum(abs(a) for _, a in expansion(coeff, k, rules)) for (tri, k, coeff, rules), w in zip(trig, wrules))
    assert absolute < 2 ** 62, 'overflow bound'
    LD = int(LNAT * D)
    data = (pts, list(wsites), trig, list(wrules), D)
    mpts = [(LD - x, y) for x, y in pts]
    mdata = (mpts, list(wsites), trig, list(wrules), D)
    return data, mdata, M


def class_min(cl, entries, chain_end, data, mdata, A, rden):
    gam = None
    for box in cl['boxes']:
        X0, X1, Y0, Y1 = (F(v) for v in box)
        assert X0 <= X1 and Y0 <= Y1
        bn = (A * X0, A * X1, A * Y0, A * Y1)
        bm = (LNAT - A * X1, LNAT - A * X0, A * Y0, A * Y1)      # mirrored box
        for dat, bx in ((data, bn), (mdata, bm)):
            cursor = F(0)
            for (a, b, t, B) in entries:
                a, b, t, B = F(a), F(b), F(t), F(B)
                assert a == cursor and a < b, 'interval chain'
                H = check_interval(a, b, t, B, A, rden)
                m = xb.min_units(dat, t, B, H, bx)
                if m is not None:
                    gam = m if gam is None else min(gam, m)
                cursor = b
            assert cursor == F(chain_end), 'chain end'
    return gam


def main(path, base_cert_path):
    cert = json.load(open(path))
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A
    ce = F(cert['chain_end']); assert ce * ce + 2 * ce > 1, 'chain must reach 45 degrees'
    data, mdata, M = untied_data(base, cert['site_weights'], cert['rule_weights'])
    assert M == cert['budget_units'], 'budget mismatch'
    t0 = time.time(); rows = []; total = 0
    for cl, nk in zip(cert['classes'], cert['profile']):
        g = class_min(cl, cert['entries'], ce, data, mdata, A, cert['r_denominator'])
        rows.append(dict(name=cl['name'], n=nk, gamma=g))
        if nk:
            assert g is not None, 'empty class with positive count'
            total += nk * g
    ok = total > M
    res = dict(status='PASS' if ok else 'FAIL', target=str(T), budget_units=M, classes=rows, sum_n_gamma=total,
               surplus=total - M, seconds=time.time() - t0,
               certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
    print(json.dumps(res, indent=1))
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
