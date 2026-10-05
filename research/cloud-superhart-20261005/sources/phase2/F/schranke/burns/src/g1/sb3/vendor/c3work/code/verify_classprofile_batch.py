"""Batch form of verify_classprofile.py for many tied class-profile certificates (B&B leaves).

Each certificate is checked exactly as by verify_classprofile.main (same assertions, same exact
class minima, same claim sum_k n_k Gamma_k > M).  Class minima are cached in memory for
identical (weights, piece) pairs: a piece is identified by its box and its full list of chain
entries, the weights by the SHA-256 of the canonical JSON of point_orbits + threshold_orbits.
Writes <cert>_verify.json (same format as verify_classprofile.py) next to every certificate.
Usage: KLEDDAMAG_SRC=... python3 verify_classprofile_batch.py cert1.json [cert2.json ...]
Run without -O."""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_classprofile import class_min
from exact_general import expand
from verify_maxtilt_cert import LNAT, BASE_SHA


def main(paths, base_cert_path):
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    data_cache = {}; min_cache = {}; allok = True
    for path in paths:
        t0 = time.time()
        cert = json.load(open(path))
        T = F(cert['target']); A = LNAT / T
        assert F(cert['A']) == A
        assert len(cert['point_orbits']) == len(base['point_orbits'])
        for p, q in zip(cert['point_orbits'], base['point_orbits']):
            assert p[0] == q[0] and p[1] == q[1] and type(p[2]) is int and p[2] >= 0
        assert len(cert['threshold_orbits']) == len(base['threshold_orbits'])
        for p, q in zip(cert['threshold_orbits'], base['threshold_orbits']):
            assert {k: v for k, v in p.items() if k != 'weight'} == {k: v for k, v in q.items() if k != 'weight'}
            assert type(p['weight']) is int and p['weight'] >= 0
        wkey = hashlib.sha256(json.dumps([cert['point_orbits'], cert['threshold_orbits'], cert['budget_units'],
                                          cert['r_denominator'], cert['target']], sort_keys=True).encode()).hexdigest()
        if wkey not in data_cache:
            c = dict(base); c['point_orbits'] = cert['point_orbits']; c['threshold_orbits'] = cert['threshold_orbits']
            c['budget_units'] = cert['budget_units']
            data_cache[wkey] = expand(c)
        data = data_cache[wkey]
        M = cert['budget_units']
        gams = []; rows = []
        for cl in cert['classes']:
            pkey = (wkey, hashlib.sha256(json.dumps([cl['box'], cl['chain_start'], cl['chain_end'], cl['entries']]).encode()).hexdigest())
            if pkey not in min_cache:
                min_cache[pkey] = class_min(cl, data, A, cert['r_denominator'])
            g, n = min_cache[pkey]
            full = F(cl['chain_end']) ** 2 + 2 * F(cl['chain_end']) > 1
            gams.append(g); rows.append(dict(name=cl['name'], intervals=n, gamma=g, reaches_45deg=full))
        prof = cert['profile']
        assert len(prof) == len(gams) and all(type(v) is int and v >= 0 for v in prof)
        total = 0
        for nk, g in zip(prof, gams):
            if nk:
                assert g is not None, 'class with positive count but empty region'
                total += nk * g
        ok = total > M
        allok &= ok
        res = dict(status='PASS' if ok else 'FAIL', target=str(T), profile=prof, budget_units=M, classes=rows,
                   sum_n_gamma=total, surplus=total - M, seconds=time.time() - t0,
                   certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
        json.dump(res, open(path.replace('_cert.json', '_verify.json'), 'w'), indent=1)
        print(os.path.basename(path), res['status'], res['surplus'], round(res['seconds']), flush=True)
    return allok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:], os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')) else 1)
