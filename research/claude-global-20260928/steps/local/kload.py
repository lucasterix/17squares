"""Load Kleddamag 4.66001 certificate into the numerical sweep framework."""
import os, sys, json
from fractions import Fraction as F
import numpy as np
KSRC = os.environ.get('KLEDDAMAG_SRC', '/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src')
sys.path.insert(0, KSRC)
from exact_general import expand
from sweep import FeatureSystem, mobius_terms

def load(path=KSRC + '/../certificate.json'):
    c = json.load(open(path))
    points, weights, triggers, tw, D = expand(c)
    A = F(c['A']); Lc = F(c['L'])
    Ln = Lc / A   # normalized container side (4.66001)
    xy = np.array([(float(F(x, D) / A), float(F(y, D) / A)) for x, y in points])
    return c, xy, weights, triggers, tw, float(Ln), A

class GenFS(FeatureSystem):
    def add_rule(self, sites, k, coeffs, masks, fid):
        key = (len(sites), k, tuple(coeffs), tuple(masks))
        if key not in self._cache:
            n = len(sites)
            if masks:
                rule = lambda T, masks=masks: 1 if any(all(((m >> i) & 1) == 0 or i in T for i in range(n)) for m in masks) else 0
            else:
                rule = lambda T, k=k, coeffs=coeffs: 1 if sum(coeffs[i] for i in T) >= k else 0
            self._cache[key] = mobius_terms(n, rule)
        self.imgs.append((tuple(sites), self._cache[key]))
        self.fid.append(fid)

def build(xy, weights, triggers, tw):
    fs = GenFS(xy)
    W = {}
    fid = 0
    for i, w in enumerate(weights):
        if w:
            fs.add_rule((i,), 1, (1,), (), fid); W[fid] = w; fid += 1
    for (tri, k, coeff, rules), w in zip(triggers, tw):
        if w:
            fs.add_rule(tuple(tri), k, tuple(coeff), tuple(rules), fid); W[fid] = w; fid += 1
    return fs, W

if __name__ == '__main__':
    import time
    from sweep import min_charge
    c, xy, weights, triggers, tw, Ln, A = load()
    print('sites', len(xy), 'triggers', len(triggers), 'Ln', Ln)
    fs, W = build(xy, weights, triggers, tw)
    budget = sum(weights) + sum((1 if r else sum(co) // k) * w for (t, k, co, r), w in zip(triggers, tw))
    print('budget', budget, 'cert', c['budget_units'])
    # sample some intervals: entries [a,b,t,B] half-angle tangents
    ents = c['entries']
    mins = []
    t0 = time.time()
    for idx in list(range(0, len(ents), 97)):
        a, b, t, B = [F(x) for x in ents[idx]]
        th = 2 * np.arctan(float(t))
        # parent half extent (conservative min over endpoints) in normalized units
        ths = [2 * np.arctan(float(a)), 2 * np.arctan(float(b))]
        r = min(0.5 * (np.cos(x) + np.sin(x)) for x in ths)
        bn = float(B / A) / 2
        val, p = min_charge(fs, W, Ln, th, bn, r)
        mins.append(val)
        print(idx, 'theta_deg %.4f' % np.degrees(th), 'core half %.6f' % bn, 'min', val, flush=True)
    print('min over sample', min(mins), 'Gamma cert', c['minimum_units'], 'time', time.time() - t0)
