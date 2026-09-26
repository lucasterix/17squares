# refpacks.py -- g8: reference packings (E1 exact data evaluated in mpmath; basins from work/probe-structure).
import json, math
import mpmath as mp
mp.mp.dps = 50
E1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'
BAS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'

def kval(coeffs, t0):
    return sum(mp.mpf(mp.fraction(*map(int, c.split('/'))) if '/' in c else int(c)) * t0 ** i for i, c in enumerate(coeffs))

def e1_squares():
    d = json.load(open(E1))
    t0 = mp.mpf(d['t0_float'])
    U = (t0 + 1) * (t0 + 5) / (1 + 2 * t0 - t0 * t0)
    out = []
    for s in d['squares']:
        x = kval(s['x'], t0); y = kval(s['y'], t0)
        rec = dict(i=s['i'], x=float(x), y=float(y))
        for key in ('c', 's', 'cos', 'sin', 'angle', 'theta'):
            if key in s:
                rec[key] = s[key] if not isinstance(s[key], list) else float(kval(s[key], t0))
        out.append(rec)
    return float(U), out

if __name__ == '__main__':
    U, sq = e1_squares()
    print('U', U)
    d = json.load(open(E1))
    print('square keys', list(d['squares'][0].keys()))
    for r in sq:
        print(r)
