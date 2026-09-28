"""Final coverage check over frame patterns (f in a range) using
  (a) aggregate tied certificates iv_*_verify.json (class names interior/corner/side[/frame]):
      an aggregate profile (n_int, n_corner, n_side) covers every pattern with the same corner
      count c and side total >= n_side provided Gamma_side >= Gamma_interior (monotonicity);
      a 'frame' aggregate (n_int, n_frame) covers every pattern with f <= n_frame provided
      Gamma_interior >= Gamma_frame (monotonicity in the other direction);
  (b) exact untied pools *_ucert_pool.json (9 standard classes, all D4 images).
Prints uncovered patterns.  Usage: python3 coverage_final.py fmin fmax [exclude_json]"""
import sys, json, glob
from frame_patterns import patterns
fmin, fmax = int(sys.argv[1]), int(sys.argv[2])
EXCL = set(json.dumps(x) for x in json.loads(sys.argv[3])) if len(sys.argv) > 3 else set()
def key(p): return json.dumps([list(p[0]), list(p[1])])
agg = []
for fn in glob.glob('iv_*_verify.json'):
    try:
        v = json.load(open(fn))
    except Exception:
        continue
    if v.get('status') != 'PASS':
        continue
    g = {c['name']: c['gamma'] for c in v['classes']}
    prof = dict(zip([c['name'] for c in v['classes']], v['profile']))
    agg.append((fn, prof, g))
pool = {}
for fn in glob.glob('*_ucert_pool.json'):
    d = json.load(open(fn))
    for r in d['coverage']:
        if r['excluded']:
            pool.setdefault(json.dumps(r['pattern']), (fn, r['surplus']))
unc = []; how = {}
for f in range(fmin, fmax + 1):
    for p in patterns(f):
        k = key(p)
        if k in EXCL:
            continue
        c = len(p[0]); ns = sum(p[1])
        got = None
        for fn, prof, g in agg:
            if set(prof) == {'interior', 'corner', 'side'} or set(prof) == {'interior', 'side'}:
                if prof.get('corner', 0) == c and ns >= prof['side'] and f >= prof.get('corner', 0) + prof['side'] and (ns == prof['side'] or g['side'] >= g['interior']):
                    got = fn; break
            if set(prof) == {'interior', 'frame'}:
                if f <= prof['frame'] and (f == prof['frame'] or g['interior'] >= g['frame']):
                    got = fn; break
        if not got and k in pool:
            got = pool[k][0]
        if got:
            how[k] = got
        else:
            unc.append((f, p))
print('patterns f in [%d,%d]: covered %d, uncovered %d' % (fmin, fmax, len(how), len(unc)))
for u in unc[:80]:
    print('  UNCOVERED', u)
