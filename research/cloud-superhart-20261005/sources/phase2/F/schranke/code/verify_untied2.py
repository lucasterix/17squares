"""Exact verifier for untied pattern certificates with PER-CLASS angle ranges (tilt classes).

Same as verify_untied.py, but each class may carry its own 'chains': a list of
{"mirror": false|true, "start": t0, "end": t1, "entries": [[a,b,t,B],...]} covering, for the
original (mirror=false) and the mirrored geometry (mirror=true), half-angle tangents
[t0, t1]; a class without 'chains' uses the certificate-wide chain [0, chain_end] for both
mirror states (all angles mod 90).  The class statement (which angles it covers) is given
in the class 'coverage' text; the verifier checks the chains exactly as listed.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_box as xb
from verify_untied import untied_data
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA


def chain_min(entries, start, end, dat, bx, A, rden):
    cursor = F(start); gam = None
    for (a, b, t, B) in entries:
        a, b, t, B = F(a), F(b), F(t), F(B)
        assert a == cursor and a < b, 'interval chain'
        H = check_interval(a, b, t, B, A, rden)
        m = xb.min_units(dat, t, B, H, bx)
        if m is not None:
            gam = m if gam is None else min(gam, m)
        cursor = b
    assert cursor == F(end), 'chain end'
    return gam


def main(path, base_cert_path):
    cert = json.load(open(path))
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A
    ce = F(cert['chain_end']); assert ce * ce + 2 * ce > 1
    data, mdata, M = untied_data(base, cert['site_weights'], cert['rule_weights'])
    assert M == cert['budget_units'], 'budget mismatch'
    t0 = time.time(); rows = []; total = 0
    for cl, nk in zip(cert['classes'], cert['profile']):
        chains = cl.get('chains') or [dict(mirror=False, start='0', end=cert['chain_end'], entries=cert['entries']),
                                      dict(mirror=True, start='0', end=cert['chain_end'], entries=cert['entries'])]
        g = None
        for box in cl['boxes']:
            X0, X1, Y0, Y1 = (F(v) for v in box)
            bn = (A * X0, A * X1, A * Y0, A * Y1); bm = (LNAT - A * X1, LNAT - A * X0, A * Y0, A * Y1)
            for ch in chains:
                m = chain_min(ch['entries'], ch['start'], ch['end'], mdata if ch['mirror'] else data,
                              bm if ch['mirror'] else bn, A, cert['r_denominator'])
                if m is not None:
                    g = m if g is None else min(g, m)
        rows.append(dict(name=cl['name'], n=nk, gamma=g))
        if nk:
            assert g is not None
            total += nk * g
    ok = total > M
    res = dict(status='PASS' if ok else 'FAIL', target=str(T), budget_units=M, classes=rows, sum_n_gamma=total,
               surplus=total - M, seconds=time.time() - t0,
               certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
    print(json.dumps(res, indent=1))
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
