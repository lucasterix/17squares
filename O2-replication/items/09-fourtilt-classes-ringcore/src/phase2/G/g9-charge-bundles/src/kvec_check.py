# kvec_check.py -- g9: class-vector exclusion check from an EXACT table (per-interval data, own re-assembly).
#
# Claim checked (exact integers): for a class vector v = (n_0..n_3), sum_kappa S_kappa > M, where S_kappa is the sum of
# the n_kappa smallest UNSIGNED cell values of class kappa over all n*n cells, recomputed here from per_interval:
#   m_kappa(q)  = min over intervals I meeting class kappa of per_interval[I][q]   (null -> 0, a valid lower bound)
#   cell (i,j) -> quadrant representative (C4);  unsigned(i,j) = min(m(i,j), m(j,i)).
# Consequence (tex, Proposition + distinct cells): no packing in [0,T]^2 whose squares carry the classes v (normal-form
# tilt in the closed class ranges) exists.  Also reports the (stronger) min-cost injective assignment bound
# (scipy linear_sum_assignment on exact integer costs, recomputed exactly) for information.
# Exit 0 = excluded (relaxed bound > M), 1 = not excluded, 3 = input error.
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr

CL = [(0.0, 5.0), (5.0, 20.0), (20.0, 34.0), (34.0, 45.0)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tables', required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--kvec', required=True)
    a = ap.parse_args()
    d = json.load(open(a.tables))
    n = a.n
    t = d['n%d' % n]
    M = int(d['M'])
    kv = [int(v) for v in a.kvec.split(',')]
    nU = kv[4] if len(kv) > 4 else 0          # 5th component: squares of UNKNOWN orientation (min over all classes)
    kv = kv[:4]
    per = {int(k): v for k, v in t['per_interval'].items()}
    # interval orientation ranges from the chain (independent recomputation from the bundle is done in verify.py)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from common import chain
    degs = [(r['lo_deg'], r['hi_deg']) for r in chain()]
    h = n // 2
    Qc = [(i, j) for j in range(h) for i in range(h)]

    def rep(i, j):
        for (x, y) in [(i, j), (j, n - 1 - i), (n - 1 - i, n - 1 - j), (n - 1 - j, i)]:
            if x < h and y < h:
                return Qc.index((x, y))
        raise SystemExit(3)
    out = dict(table=os.path.basename(a.tables), n=n, kvec=kv + ([nU] if nU else []), M=M, classes={})
    total = 0
    unsfull = {}
    for kap, nk in enumerate(kv):
        if nk == 0 and nU == 0:
            continue
        lo, hi = CL[kap]
        Is = [I for I, (d0, d1) in enumerate(degs) if d1 >= lo and d0 <= hi]
        missing = [I for I in Is if I not in per]
        if missing:
            print(json.dumps(dict(error='class %d: %d intervals missing in table' % (kap, len(missing)))))
            sys.exit(3)
        m = [min((0 if per[I][q] is None else int(per[I][q])) for I in Is) for q in range(len(Qc))]
        full = [[m[rep(i, j)] for i in range(n)] for j in range(n)]
        uns = [min(full[j][i], full[i][j]) for j in range(n) for i in range(n)]
        unsfull[kap] = uns
        if nk == 0:
            continue
        s = sorted(uns)
        Sk = sum(s[:nk])
        total += Sk
        out['classes'][kap] = dict(n=nk, sum_smallest=Sk, rel=round(Sk / M, 6), min_cell_rel17=round(17 * s[0] / M, 5),
                                   nth_smallest_rel17=round(17 * s[nk - 1] / M, 5))
    if nU > 0:
        allv = [min(unsfull[kap][c] for kap in range(4)) for c in range(n * n)]
        unsfull['U'] = allv
        s = sorted(allv)
        SU = sum(s[:nU])
        total += SU
        out['classes']['U'] = dict(n=nU, sum_smallest=SU, rel=round(SU / M, 6), min_cell_rel17=round(17 * s[0] / M, 5))
    out['relaxed_sum'] = total
    out['relaxed_ratio'] = total / M
    out['excluded'] = bool(total > M)
    # stronger bound: min-cost injective assignment of the 17 labelled squares to distinct cells (information only)
    try:
        from scipy.optimize import linear_sum_assignment
        rows = [kap for kap, nk in enumerate(kv) for _ in range(nk)] + ['U'] * nU
        C = np.array([unsfull[kap] for kap in rows], dtype=np.float64)
        r_, c_ = linear_sum_assignment(C)
        exact = sum(int(unsfull[rows[r]][c]) for r, c in zip(r_, c_))
        out['assignment_sum'] = exact
        out['assignment_ratio'] = exact / M
    except Exception as e:
        out['assignment_error'] = str(e)
    print(json.dumps(out))
    sys.exit(0 if out['excluded'] else 1)


if __name__ == '__main__':
    main()
