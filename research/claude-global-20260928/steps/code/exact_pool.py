"""Exact class minima of an untied weight system for the 9 standard frame classes
(interior, 4 corners, 4 sides; D = 4/5 at side T; all angles mod 90 via mirror chains) and
exact pattern coverage (all D4 images of every frame pattern).

Usage: python3 exact_pool.py ucert.json [out.json]
The input is an untied certificate (site_weights, rule_weights, entries, chain_end); its own
classes are ignored and replaced by the 9 standard classes."""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_untied import untied_data, class_min
from verify_maxtilt_cert import LNAT, BASE_SHA
from frame_patterns import patterns, d4_images, WALLS

T = F(4675530093604551, 10**15); D = F(4, 5)
def std_classes():
    Ts, Ds, TDs = str(T), str(D), str(T - D)
    return [('interior', [Ds, TDs, Ds, TDs]),
            ('corner_BL', ['0', Ds, '0', Ds]), ('corner_BR', [TDs, Ts, '0', Ds]),
            ('corner_TR', [TDs, Ts, TDs, Ts]), ('corner_TL', ['0', Ds, TDs, Ts]),
            ('side_B', [Ds, TDs, '0', Ds]), ('side_R', [TDs, Ts, Ds, TDs]),
            ('side_T', [Ds, TDs, TDs, Ts]), ('side_L', ['0', Ds, Ds, TDs])]

def pattern_sum(gam, pat):
    cs, sd = pat
    f = len(cs) + sum(sd)
    return (17 - f) * gam['interior'] + sum(gam['corner_' + c] for c in cs) + sum(n * gam['side_' + w] for w, n in zip(WALLS, sd))

def main(path, base_path, out):
    cert = json.load(open(path))
    base_raw = open(base_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA
    base = json.loads(base_raw)
    assert F(cert['target']) == T
    A = LNAT / T
    data, mdata, M = untied_data(base, cert['site_weights'], cert['rule_weights'])
    assert M == cert['budget_units']
    ce = F(cert['chain_end']); assert ce * ce + 2 * ce > 1
    gam = {}; t0 = time.time()
    for name, box in std_classes():
        gam[name] = class_min(dict(boxes=[box]), cert['entries'], ce, data, mdata, A, cert['r_denominator'])
        print(name, gam[name], round(time.time() - t0), flush=True)
    cov = []
    for f in range(0, 17):
        for p in patterns(f):
            best = max((pattern_sum(gam, img) - M, img) for img in d4_images(frozenset(p[0]), dict(zip(WALLS, p[1]))))
            cov.append(dict(f=f, pattern=[list(p[0]), list(p[1])], best_image=[list(best[1][0]), list(best[1][1])],
                            surplus=best[0], excluded=best[0] > 0))
    res = dict(certificate=os.path.basename(path), certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest(),
               budget_units=M, gamma=gam, coverage=cov, seconds=time.time() - t0)
    json.dump(res, open(out, 'w'), indent=1)
    from collections import Counter
    c = Counter((r['f'], r['excluded']) for r in cov)
    print('excluded patterns by f:', {f: c[(f, True)] for f in range(17) if c[(f, True)]})

if __name__ == '__main__':
    main(sys.argv[1], os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json'),
         sys.argv[2] if len(sys.argv) > 2 else sys.argv[1].replace('.json', '_pool.json'))
