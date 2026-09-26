# e1_actual.py -- g9: E1 consistency control with the ACTUAL cores of E1 (float evaluation, FLOAT).
# For each E1 square (float pose from phase1/shared/e1_exact.json, side U <= T_U): the interval I of the chain
# containing its fundamental-sector orientation, the core (side B_I, orientation theta(t_I), same centre) and its
# charge F (float capture test).  Checks: sum_P F(K_P) <= M (budget) and F(K_P) >= table value of its cell/class.
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from design import load_bundle_design
from common import chain
from stats import e1_poses, pose_cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bundle', required=True)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--n', type=int, nargs='+', default=[6])
    a = ap.parse_args()
    des, w, cert = load_bundle_design(a.bundle)
    rows = chain()
    th = [(math.degrees(2 * math.atan(float(r['a']))), math.degrees(2 * math.atan(float(r['b'])))) for r in rows]
    poses, U = e1_poses()
    T = float(des.T)
    tot = 0.0
    per = []
    for (x, y, ph) in poses:
        d = math.degrees(ph) % 90.0
        if d > 45.0:                       # diagonal reflection: centre (y,x), orientation 90-d
            x, y, d = y, x, 90.0 - d
        I = next(k for k, (lo, hi) in enumerate(th) if lo <= d <= hi)
        r = rows[I]
        F = des.rows(r['theta'], float(r['B']), np.array([[x, y]]))[0] @ w.astype(float)
        per.append(F)
        tot += F
    M = int(cert['budget_units'])
    tb = json.load(open(a.tables))
    out = dict(sum_actual_rel=tot / M, per_square_rel17=[round(17 * f / M, 4) for f in per])
    for n in a.n:
        cc = pose_cells(poses, U, des.T, n)
        cls = tb['n%d' % n]['cls']
        viol = [p for p, (k, c) in enumerate(cc) if cls[c][k] > per[p] + 1e-6 * M]
        out['n%d_table_le_actual_violations' % n] = viol
    out['ok'] = bool(tot <= M * (1 + 1e-9)) and all(not out['n%d_table_le_actual_violations' % n] for n in a.n)
    print(json.dumps(out))
    sys.exit(0 if out['ok'] else 2)


if __name__ == '__main__':
    main()
