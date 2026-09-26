# probe.py -- frozen-weight cell-resolution probe (S2 (d) groundwork), own code (S8).
# Data: Kleddamag v1.1.0 sites/weights (MIT, Copyright (c) 2026 Kleddamag and contributors).
# For target T (parent side A_T = L/T, cores B_I(T) = (A_T - 1e-11)/gmax_I, envelope [r_I(T), L-r_I(T)]^2),
# split the envelope into k x k equal boxes and compute the EXACT minimum charge of the core over
# centres in each closed box (orientation fixed at the interval midpoint; interval I covers all parent
# orientations in [theta(a_I), theta(b_I)]).  Values are frozen-weight exact numbers, not bounds on
# what re-optimised weights could achieve.
import sys, os, json, math, time, argparse
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows
from engine_a import Engine, envelope_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def interval_for_angle(rows, deg):
    u = math.tan(math.radians(deg) / 2)
    for r in rows:
        if float(r['a']) <= u <= float(r['b']):
            return r['idx']
    return rows[-1]['idx']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', required=True)
    ap.add_argument('--angles', default='0,10,21.60,30,36.62,39.63,39.8085,45')
    ap.add_argument('--ks', default='4,8,16')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    cert, sha = load(os.path.join(HERE, 'data', 'certificate.json'))
    S = expand_sites(cert)
    images = parse_rules(cert, S)
    M = budget_and_d4(cert, S, images)['M']
    L = Fr(cert['L'])
    T = Fr(a.T)
    A = L / T
    rows = interval_rows(cert, A=A, recompute_B=True)
    eng = Engine(S, images)
    out = open(a.out, 'w')
    out.write(json.dumps(dict(kind='header', T=str(T), A=str(A), M=M, M_over_17=M / 17)) + '\n')
    for deg in [float(v) for v in a.angles.split(',')]:
        k_int = interval_for_angle(rows, deg)
        row = rows[k_int]
        r = row['r']
        lo, hi = r, L - r
        for k in [int(v) for v in a.ks.split(',')]:
            ts = time.time()
            edges = [lo + (hi - lo) * Fr(i, k) for i in range(k + 1)]
            polys = [envelope_poly(r, L)]
            for iy in range(k):
                for ix in range(k):
                    polys.append(envelope_poly(r, L, box=(edges[ix], edges[ix + 1], edges[iy], edges[iy + 1])))
            mins, info = eng.min_over_polys(row['t'], row['B'], polys)
            box = [mins[1 + iy * k + ix] for iy in range(k) for ix in range(k)]
            rec = dict(kind='probe', angle_deg=deg, interval=k_int, t=str(row['t']), k=k, env_min=mins[0],
                       box_min=box, sec=round(time.time() - ts, 2),
                       env_ratio=mins[0] * 17 / M,
                       box_ratio_median=sorted(box)[len(box) // 2] * 17 / M,
                       box_ratio_min=min(box) * 17 / M, box_ratio_max=max(box) * 17 / M)
            out.write(json.dumps(rec) + '\n')
            out.flush()
    out.close()


if __name__ == '__main__':
    main()
