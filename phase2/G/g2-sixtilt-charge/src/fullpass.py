# fullpass.py -- extend a converged sampled class LP to ALL 2048 intervals (exact separation), then export
# the integer-weight certificate candidate.  FLOAT design tool (the certificate is checked separately).
import sys, os, time, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from design import *
from exact_sep import ExactSep, int_weights, quarter_boxes
from cp_lp import build_design
from cg import Model
import certio


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', required=True)
    ap.add_argument('--alpha', type=float, default=20.0)
    ap.add_argument('--ns', type=int, default=12)
    ap.add_argument('--na', type=int, default=5)
    ap.add_argument('--swap', action='store_true')
    ap.add_argument('--init', required=True, help='_last.npz of a cp2 run (positions)')
    ap.add_argument('--passes', type=int, default=8)
    ap.add_argument('--boxes', type=int, default=1)
    ap.add_argument('--scale', type=float, default=1e12)
    ap.add_argument('--out', required=True)
    ap.add_argument('--budget_s', type=float, default=5400)
    ap.add_argument('--ext', default=None)
    ap.add_argument('--nq', type=int, default=0, help='if >0: only every nq-th interval plus previously violated ones (speed)')
    a = ap.parse_args()
    log = open(a.out + '.log', 'a')
    def P(*x):
        s = ' '.join(str(v) for v in x)
        print(s, flush=True); log.write(s + '\n'); log.flush()
    t00 = time.time()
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
    rows = interval_chain(2048)
    small = set(r['idx'] for r in rows if r['lo_deg'] <= a.alpha)   # class A: a_j <= tan(alpha/2)
    large = set(r['idx'] for r in rows if r['hi_deg'] > a.alpha)    # class B: b_j >  tan(alpha/2)
    cls_s = (lambda j: j in large) if a.swap else (lambda j: j in small)
    if a.ns == 0:
        cls_s = lambda j: False
    model = Model(des, a.ns, a.na)
    z = np.load(a.init)
    pos = z['pos']
    byj = {}
    for (j, x, y) in pos:
        byj.setdefault(int(j), []).append((x, y))
    for j, lst in byj.items():
        C = np.array(lst)
        F = orbit_rows_fast(des, rows[j]['theta'], float(rows[j]['B']), C)
        model.add_rows(F, 's' if cls_s(j) else 'l', [(j, x, y) for x, y in lst])
    P('== fullpass', json.dumps(vars(a)), 'init rows', len(model.pos))
    boxes = quarter_boxes(des.Lc, a.boxes)
    allj = list(range(len(rows)))
    for ps in range(a.passes):
        t0 = time.time()
        res = model.solve()
        w = res['w']
        wi = int_weights(w, a.scale / max(1e-300, float(des.Mo @ w)))
        sep = ExactSep(des, wi)
        M = sep.M
        mins, newrows = {}, []
        for j in allj:
            vals = []
            for b in boxes:
                m, c, ce = sep.box_min(rows[j], b)
                if m is not None:
                    vals.append((m, c))
            mins[j] = min(v[0] for v in vals)
            tgt = res['gs'] if cls_s(j) else res['ga']
            for (m, c) in vals:
                if m / M < tgt * (1 - 1e-7):
                    newrows.append((j, c))
        S = [j for j in allj if cls_s(j)]
        Gs = min(mins[j] for j in S) if S else None
        Ga = min(mins.values())
        LB = ((a.ns * Gs) if S else 0) + a.na * Ga
        rec = dict(pass_=ps, UB=round(res['value'], 7), LBexact_minus_M=int(LB - M), LB=LB / M, M=M,
                   Gs=Gs, Ga=Ga, argS=min(S, key=lambda j: mins[j]) if S else None, argA=min(allj, key=lambda j: mins[j]),
                   new=len(newrows), rows=len(model.pos), t=round(time.time() - t0, 1))
        P(json.dumps(rec))
        np.savez(a.out + '_pass%d.npz' % ps, wi=wi, w=w, mins=np.array([mins[j] for j in allj]), M=M,
                 pos=np.array([(p[0], p[1], p[2]) for p in model.pos]), kind=np.array([p[3] == 's' for p in model.pos]))
        if LB > M and not newrows:
            P('certificate candidate: all intervals, surplus', int(LB - M))
            break
        if LB > M:
            P('certificate candidate (surplus %d) although LP still has violated rows; continuing' % int(LB - M))
        for (j, c) in newrows:
            F = orbit_rows_fast(des, rows[j]['theta'], float(rows[j]['B']), np.array([c]))
            model.add_rows(F, 's' if cls_s(j) else 'l', [(j, c[0], c[1])])
        if time.time() - t00 > a.budget_s:
            P('time budget reached'); break
    P('== done', round(time.time() - t00, 1))


if __name__ == '__main__':
    main()
