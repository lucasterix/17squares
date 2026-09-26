"""Collect the best valid violation-class witnesses per spec from campaign files, inflate them to strict
feasibility (positions and container scaled by f = 1+2e-8, squares keep side 1, so every gap opens by >= ~1e-8),
and write runs/best_witnesses.jsonl (+ tampered negative controls in runs/neg_controls.jsonl).
Usage: bestof.py OUT_PREFIX campfile1 [campfile2 ...]"""
import sys, json, math
import numpy as np
sys.path.insert(0, '.')
from engine_g3 import container_feasible
from run_g3 import in_class

N = 17
F = 1 + 2e-8


def inflate(X, L):
    Y = np.array(X, float)
    Y[:2 * N] *= F
    return Y, L * F


def main():
    pref = sys.argv[1]
    recs = {}
    for fn in sys.argv[2:]:
        for l in open(fn):
            r = json.loads(l)
            if r.get('L') is None or 'X' not in r or 'cls' not in r:
                continue
            recs.setdefault(r['spec'], []).append(r)
    out = open(pref + '_witnesses.jsonl', 'w')
    neg = open(pref + '_negctrl.jsonl', 'w')
    summ = {}
    for spec, rs in sorted(recs.items()):
        rs.sort(key=lambda r: r['L'])
        kept = 0
        for r in rs[:8]:
            Y, Lf = inflate(r['X'], r['L'])
            if not container_feasible(Y, Lf, tol=0.0):
                continue
            if not in_class(r['cls'], r['P'], Y, Lf):
                continue
            w = dict(spec=spec, cls=r['cls'], P=r['P'], L=float(Lf), L_raw=r['L'], seed=r.get('seed', r.get('kind')),
                     tau_sorted=r['tau_sorted'], X=[float(v) for v in Y])
            out.write(json.dumps(w) + '\n')
            if kept == 0:
                summ[spec] = (float(Lf), len(rs))
                # negative controls: (a) overlap by shifting the square with the most neighbours, (b) L shrunk
                Z = Y.copy()
                cx, cy = Z[:N], Z[N:2 * N]
                d = np.hypot(cx[:, None] - cx[None, :], cy[:, None] - cy[None, :]) + np.eye(N) * 9
                i, j = np.unravel_index(np.argmin(d), d.shape)
                Z[i] += 0.02 * (cx[j] - cx[i]) / d[i, j]
                Z[N + i] += 0.02 * (cy[j] - cy[i]) / d[i, j]
                neg.write(json.dumps(dict(w, X=[float(v) for v in Z], tamper='shift 0.02 towards nearest')) + '\n')
                neg.write(json.dumps(dict(w, L=float(Lf) - 1e-4, tamper='container shrunk by 1e-4')) + '\n')
            kept += 1
            if kept >= 3:
                break
    for s, (Lb, n) in summ.items():
        print('%-28s best %.9f (+%.3e over U) from %d valid chains' % (s, Lb, Lb - 4.675530093604551, n))


if __name__ == '__main__':
    main()
