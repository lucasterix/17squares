# locate the physical position of the minimising cell (own code; data Kleddamag v1.1.0, MIT)
import sys, os, math, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/src')
from fractions import Fraction as Fr
from charge_engine import load_bundle
from engine_a import envelope_poly
b = load_bundle()
L = b['L']
out = []
for T, ks in [(Fr(232001, 50000), [1207, 547, 0]), (Fr(4675530093604551, 10**15), [0, 13, 1024, 1790])]:
    from charge_engine import _rows
    rows = _rows(b, T)
    for k in ks:
        r = rows[k]
        m, info = b['eng'].min_over_polys(r['t'], r['B'], [envelope_poly(r['r'], L)])
        slab, cell = info['argmin'][0]
        xg, yg, G = info['xg'], info['yg'], info['G']
        # cell centre in scaled rotated coords -> original coords
        u = Fr(xg[slab] + xg[slab + 1], 2); v = Fr(yg[cell] + yg[cell + 1], 2)
        C, S, R, m_, D = G['C'], G['S'], G['R'], G['m'], b['S']['D']
        K = 2 * D * R * m_
        uu, vv = u / K, v / K           # rotated coordinates (true scale)
        c, s = Fr(C, R), Fr(S, R)
        X = c * uu - s * vv + L / 2; Y = s * uu + c * vv + L / 2
        th = math.degrees(2 * math.atan(float(r['t'])))
        rec = dict(T=float(T), interval=k, theta_deg=round(th, 4), min=m[0], ratio=17 * m[0] / b['M'],
                   centre=(round(float(X), 5), round(float(Y), 5)), r=round(float(r['r']), 5), B=round(float(r['B']), 6))
        out.append(rec); print(rec, flush=True)
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/out/argmin_locations.json', 'w'), indent=1)
