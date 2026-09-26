# e1_control.py -- consistency control: E1 (Bidwell, side U <= T) placed in [0,T]^2 must satisfy sum F <= M
# for ANY valid charge (its 17 cores are disjoint).  FLOAT evaluation of the charge at the E1 cores.
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from design import *
from cp_lp import build_design

E1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'


def e1_cores(T, rows):
    d = json.load(open(E1))
    out = []
    for s in d['squares']:
        x, y, c, sn = s['float']
        phi = math.degrees(math.atan2(sn, c)) % 90.0
        if phi > 45.0:
            x, y, tau = y, x, 90.0 - phi          # diagonal reflection sigma
        else:
            tau = phi
        js = [r['idx'] for r in rows if r['lo_deg'] - 1e-12 <= tau <= r['hi_deg'] + 1e-12]
        j = js[0]
        out.append(dict(i=s['i'], x=x, y=y, tau=tau, j=j))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', required=True)
    ap.add_argument('--w', required=True, help='npz with w (float) or wi (int)')
    ap.add_argument('--ext', default=None)
    a = ap.parse_args()
    T = Fr(a.T)
    des, wK, nK = build_design('split', T, 0.0)
    if a.ext:
        ext = json.load(open(a.ext))
        for item in ext['added']:
            if item[0] == 'pt':
                des, _ = add_point_orbits(des, [(Fr(item[1][0]), Fr(item[1][1]))])
            else:
                _, pts, kind, coeff, k, winsets = item
                des, _ = add_rule_orbits(des, [([(Fr(x), Fr(y)) for (x, y) in pts], kind, tuple(coeff), k, tuple(tuple(W) for W in winsets))])
    z = np.load(a.w)
    w = z['wi'].astype(float) if 'wi' in z.files else z['w']
    assert len(w) == des.norb, (len(w), des.norb)
    M = float(des.Mo @ w)
    rows = interval_chain(2048)
    tot = 0.0
    per = []
    for q in e1_cores(T, rows):
        r = rows[q['j']]
        assert float(r['r']) <= q['x'] <= float(T) - float(r['r']) and float(r['r']) <= q['y'] <= float(T) - float(r['r'])
        F = orbit_rows_fast(des, r['theta'], float(r['B']), np.array([[q['x'], q['y']]]))[0] @ w
        tot += F
        per.append((q['i'], round(q['tau'], 3), round(17 * F / M, 4)))
    print(json.dumps(dict(T=a.T, total_over_M=tot / M, per_square_17F_over_M=per)))


if __name__ == '__main__':
    main()
