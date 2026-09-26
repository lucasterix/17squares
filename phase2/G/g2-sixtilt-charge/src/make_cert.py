# make_cert.py -- export a class certificate from a fullpass result (integer weights) -> JSON (+ sha256)
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from design import *
from cp_lp import build_design
import certio


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', required=True)
    ap.add_argument('--alpha', type=float, default=20.0)
    ap.add_argument('--mode', default='A')
    ap.add_argument('--alpha_rad', default=None, help='rational alpha in radians (overrides --alpha for the exact class bound)')
    ap.add_argument('--ns', type=int, default=12)
    ap.add_argument('--no_declared', action='store_true')
    ap.add_argument('--wi', required=True, help='npz with integer weights wi (fullpass pass file)')
    ap.add_argument('--ext', default=None, help='cg _ext.json design extension (optional)')
    ap.add_argument('--out', required=True)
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
    z = np.load(a.wi)
    wi = z['wi']
    assert len(wi) == des.norb, (len(wi), des.norb)
    rows = interval_chain(2048)
    ta = math.tan(float(Fr(a.alpha_rad)) / 2) if a.alpha_rad else math.tan(math.radians(a.alpha) / 2)
    if a.mode == 'A':
        js = max(r['idx'] for r in rows if r['lo_deg'] <= a.alpha)
        hi = rows[js + 1]['a']
        u = Fr((ta + float(hi)) / 2).limit_denominator(10 ** 12)
        assert Fr(ta) < u < hi or (float(u) > ta and u < hi)
        info = dict(mode='A', alpha_deg=a.alpha, u_alpha=str(u), n_small=a.ns, n_all=17 - a.ns,
                    meaning='conditioned intervals a_j <= u_alpha (u_alpha >= tan(alpha/2)); ns*Gamma_cond + (17-ns)*Gamma_all > M => every packing of side <= L has >= 18-ns squares with tilt > alpha')
        if a.alpha_rad:
            info['alpha_rad'] = a.alpha_rad
            del info['alpha_deg']
    else:
        js = min(r['idx'] for r in rows if r['hi_deg'] > a.alpha)
        u = rows[js]['a']
        info = dict(mode='B', alpha_deg=a.alpha, u_alpha=str(u), n_small=6, n_all=11,
                    meaning='conditioned intervals b_j > u_alpha (u_alpha <= tan(alpha/2)); 6*Gamma_cond + 11*Gamma_all > M => every packing of side <= L has <= 5 squares with tilt > alpha')
    if (not a.no_declared) and 'mins' in z.files and len(z['mins']) == len(rows) and np.ndim(z['mins']) == 1:
        mins = [int(v) for v in z['mins']]
        cond = [r['idx'] for r in rows if (r['a'] <= u if a.mode == 'A' else r['b'] > u)]
        info['declared_by_designer'] = dict(Gamma_cond=min(mins[j] for j in cond), Gamma_all=min(mins))
    sha, M = certio.export(des, wi, rows, info, a.out, note='g2-sixtilt-charge class certificate, T=%s' % a.T)
    print(json.dumps(dict(out=a.out, sha256=sha, M=M, mode=a.mode, u_alpha=str(u), norb=des.norb, nsites=des.nsites)))


if __name__ == '__main__':
    main()
