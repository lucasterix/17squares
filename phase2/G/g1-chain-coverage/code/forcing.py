"""type-forcing margins of the robust chain certificates (b4 Lemma 3.2, octagon lemma; FLOAT).
For a link j <_d i along a face normal d of square j or i: rho = (1 + omega(alpha-beta))/2, Delta = z_i - z_j,
m = min( min over the (up to 3) axes n of the two squares not parallel to d of (rho - |n.Delta|),  d.Delta + rho ).
m > 0 means disjointness forces the separation along d for every centre difference within m of Delta (angles fixed).
m_link = max(octagon margin, gap along d)  (non-contact links persist while their gap stays positive);
m_cert = min over the links of the traced certificate.  usage: forcing.py <set: basins|catalogue> -> runs/forcing_<set>.json"""
import sys, json, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value, trace_tree
from load_data import basins, catalogue
U = 4.675530093604550951634
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'


def link_margin(P, j, i, deg):
    d = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    al, be = P[j, 2], P[i, 2]
    rho = 0.5 * (1 + abs(math.cos(al - be)) + abs(math.sin(al - be)))
    D = P[i, :2] - P[j, :2]
    terms = [d @ D + rho]
    for ang in (al, al + math.pi / 2, be, be + math.pi / 2):
        n = np.array([math.cos(ang), math.sin(ang)])
        if abs(abs(n @ d) - 1.0) < 1e-9:
            continue          # axis parallel to d
        terms.append(rho - abs(n @ D))
    return min(terms)


def main():
    name = sys.argv[1]
    S = basins() if name == 'basins' else catalogue()
    out = []
    for e in S:
        P, L = normalise(e['sq'])
        r = chain_value(P, L, grid_deg=2.0, crit=False, robust=True, maxsweep=40, conv=1e-10)
        tr = trace_tree(r)
        # a link persists under perturbation if disjointness forces it (octagon margin > 0) or its gap is > 0
        ms = [max(link_margin(P, j, i, deg), g) for (j, i, deg, g) in tr['links']]
        out.append(dict(idx=e['idx'], L=L, c_rob=r['c'], nlinks=len(ms), m_cert=min(ms) if ms else float('nan'),
                        m_med=float(np.median(ms)) if ms else float('nan'), squares=tr['squares']))
    json.dump(out, open(DIR + '/runs/forcing_%s.json' % name, 'w'), indent=0)
    m = np.array([o['m_cert'] for o in out if o['c_rob'] > U and o['L'] - U <= 0.05])
    print(name, 'certificates with c_rob>U, L<=U+0.05:', len(m), 'm_cert quantiles 10/50/90: %.4f %.4f %.4f' % tuple(np.quantile(m, [.1, .5, .9])),
          'min %.4f' % m.min(), 'frac m<0.01: %.3f' % (m < 0.01).mean())


if __name__ == '__main__':
    main()
