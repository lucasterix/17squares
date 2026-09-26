# cp_lp.py -- cutting-plane class LP with EXACT separation (S8 path-A engine).  FLOAT design tool.
# value_UB = LP optimum over the current rows (upper bound for these orbits on the SELECTED intervals)
# value_LB = (ns*Gs + na*Ga)/M for the rounded integer weights, Gs/Ga = EXACT minima over the selected
#            intervals (full quarter envelope = full envelope by C4 symmetry).  Not a certificate until
#            all intervals are checked.
import sys, os, time, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from design import *
from exact_sep import ExactSep, int_weights, quarter_boxes
import lpclass


def build_design(mode, T, pts_spacing, extra=None):
    des, wK = kleddamag_design(mode, Lc=T)
    nK = des.norb
    if pts_spacing > 0:
        L = float(des.Lc)
        reps = []
        n = int(round((L / 2) / pts_spacing))
        for i in range(n + 1):
            for j in range(i, n + 1):
                x = min(i * pts_spacing + pts_spacing / 3, L / 2); y = min(j * pts_spacing + pts_spacing / 3, L / 2)
                if x <= y:
                    reps.append((Fr(x).limit_denominator(10 ** 6), Fr(y).limit_denominator(10 ** 6)))
        des, _ = add_point_orbits(des, reps)
    return des, wK, nK


def select_intervals(rows, alpha, n_small, n_large):
    small = [r['idx'] for r in rows if r['lo_deg'] <= alpha]
    large = [r['idx'] for r in rows if r['lo_deg'] > alpha]
    ss = sorted(set([small[int(round(i * (len(small) - 1) / max(1, n_small - 1)))] for i in range(n_small)])) if small else []
    sl = sorted(set([large[int(round(i * (len(large) - 1) / max(1, n_large - 1)))] for i in range(n_large)])) if large else []
    return small, large, ss, sl


def grid_rows(des, row, h):
    L = float(des.Lc)
    rr = float(row['r']) + 1e-9
    g = np.append(np.arange(rr, L / 2 - 1e-9, h), L / 2)
    C = np.array([[a, b] for a in g for b in g])
    return orbit_rows_fast(des, row['theta'], float(row['B']), C), C


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', default='11689/2500')
    ap.add_argument('--alpha', type=float, default=20.0)
    ap.add_argument('--ns', type=int, default=12)
    ap.add_argument('--na', type=int, default=5)
    ap.add_argument('--mode', default='split')
    ap.add_argument('--pts', type=float, default=0.0)
    ap.add_argument('--nsmall', type=int, default=48)
    ap.add_argument('--nlarge', type=int, default=48)
    ap.add_argument('--h', type=float, default=0.1)
    ap.add_argument('--iters', type=int, default=12)
    ap.add_argument('--boxes', type=int, default=2)
    ap.add_argument('--out', required=True)
    ap.add_argument('--budget_s', type=float, default=3000)
    a = ap.parse_args()
    t00 = time.time()
    T = Fr(a.T)
    des, wK, nK = build_design(a.mode, T, a.pts)
    rows = interval_chain(2048)
    small, large, ss, sl = select_intervals(rows, a.alpha, a.nsmall, a.nlarge)
    log = open(a.out + '.log', 'a')
    def P(*x):
        s = ' '.join(str(v) for v in x)
        print(s, flush=True); log.write(s + '\n'); log.flush()
    P('== cp_lp', vars(a), 'norb', des.norb, 'nsites', des.nsites, 'small', len(small), 'large', len(large))
    Rs, Rl, Ps, Pl = [], [], [], []
    for j in ss + sl:
        F, C = grid_rows(des, rows[j], a.h)
        if j in ss:
            Rs.append(F); Ps.extend([(j, x, y) for x, y in C])
        else:
            Rl.append(F); Pl.extend([(j, x, y) for x, y in C])
    Rs = np.vstack(Rs); Rl = np.vstack(Rl) if Rl else np.zeros((0, des.norb))
    boxes = quarter_boxes(des.Lc, a.boxes)
    hist = []
    best = None
    for it in range(a.iters):
        t0 = time.time()
        res = lpclass.solve(Rs, Rl, des.Mo, ns=a.ns, na=a.na)
        tl = time.time() - t0
        w = res['w']
        scale = 1e12 / max(1e-300, float(des.Mo @ w))
        wi = int_weights(w, scale)
        sep = ExactSep(des, wi)
        M = sep.M
        mins = {}
        newS, newL = [], []
        for j in ss + sl:
            vals = []
            for b in boxes:
                m, c, ce = sep.box_min(rows[j], b)
                if m is None:
                    continue
                vals.append((m, c))
            mj = min(v[0] for v in vals)
            mins[j] = mj
            tgt = res['gs'] if j in ss else res['ga']
            for (m, c) in vals:
                if m / M < tgt * (1 - 1e-7):
                    F = orbit_rows_fast(des, rows[j]['theta'], float(rows[j]['B']), np.array([c]))
                    (newS if j in ss else newL).append(F[0])
                    (Ps if j in ss else Pl).append((j, c[0], c[1]))
        Gs = min(mins[j] for j in ss)
        Gl = min(mins[j] for j in sl) if sl else Gs
        Ga = min(Gs, Gl)
        LB = (a.ns * Gs + a.na * Ga) / M
        argS = min(ss, key=lambda j: mins[j]); argL = min(sl, key=lambda j: mins[j]) if sl else None
        rec = dict(it=it, UB=res['value'], LB=LB, gs=res['gs'] * 17, ga=res['ga'] * 17, Gs=17 * Gs / M, Gl=17 * Gl / M,
                   argS=(argS, round(rows[argS]['lo_deg'], 3)), argL=None if argL is None else (argL, round(rows[argL]['lo_deg'], 3)),
                   newS=len(newS), newL=len(newL), rows=(len(Rs), len(Rl)), t_lp=round(tl, 1), t=round(time.time() - t0, 1))
        P(json.dumps(rec))
        hist.append(rec)
        if best is None or LB > best[0]:
            best = (LB, w.copy(), wi.copy())
            np.savez(a.out + '_best.npz', w=w, wi=wi, LB=LB, UB=res['value'], mins=np.array([[j, mins[j]] for j in ss + sl]))
        np.savez(a.out + '_last.npz', w=w, wi=wi, LB=LB, UB=res['value'], mins=np.array([[j, mins[j]] for j in ss + sl]))
        if newS:
            Rs = np.vstack([Rs, np.array(newS)])
        if newL:
            Rl = np.vstack([Rl, np.array(newL)])
        np.savez(a.out + '_rows.npz', Rs=Rs, Rl=Rl, Ps=np.array(Ps), Pl=np.array(Pl), ds=res['dual_s'], dl=res['dual_l'])
        if not newS and not newL:
            P('converged')
            break
        if time.time() - t00 > a.budget_s:
            P('time budget reached')
            break
    P('== done', round(time.time() - t00, 1), 's; best LB', best[0])


if __name__ == '__main__':
    main()
