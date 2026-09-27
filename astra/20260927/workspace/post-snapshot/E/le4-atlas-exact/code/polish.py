"""Interval polish of the atlas basin data.
For every atlas variant (235 configurations, 68 levels):
 (1) active contact system at the float representative (vertex-on-face incidences with the face a separating line,
     vertex-on-wall incidences; tolerance 1e-7);
 (2) FLOAT: simplified Newton with the float pseudo-inverse and residuals in mpmath (60 digits) -> polished data x_pol
     (residual, rank, displacement |x_pol - x_rep| reported);
 (3) EXACT (python-flint arb, 256 bits): the packing s*x_pol (centres scaled about the origin, angles unchanged) in
     [0, s*L_pol]^2 with s = 1 + 10^-30 is verified feasible (all vertices inside, every pair separated by a face
     normal: max_k |n_k.D| - rho > 0, octagon lemma), i.e. an exactly feasible packing at L' = s*L_pol exists within
     ~1e-29 of x_pol; the same for the float representative itself with s = 1 + 10^-9.
Output runs/polish.json (+ data/polished.jsonl with exact rational data of x_pol as strings).
Usage: polish.py [first last]"""
import sys, json, math, time
from fractions import Fraction as Fr
import numpy as np
import mpmath as mp
from flint import arb, fmpq, ctx

sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import ME, load_atlas

mp.mp.dps = 60
ctx.prec = 256
CORN = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
TOL = 1e-7


def verts_f(z, th):
    c, s = math.cos(th), math.sin(th)
    return [np.array([z[0] + 0.5 * (e1 * c - e2 * s), z[1] + 0.5 * (e1 * s + e2 * c)]) for e1, e2 in CORN]


def active_set(P, L):
    n = len(P)
    eqs = []
    for i in range(n):
        for k, V in enumerate(verts_f(P[i, :2], P[i, 2])):
            for ax, wall in ((0, 0), (0, 1), (1, 0), (1, 1)):
                val = V[ax] - (L if wall else 0.0)
                if abs(val) < TOL:
                    eqs.append(('W', i, k, ax, wall))
    for i in range(n):
        for j in range(n):
            if i == j or np.linalg.norm(P[i, :2] - P[j, :2]) > 1.5:
                continue
            th = P[i, 2]
            Vj = verts_f(P[j, :2], P[j, 2])
            for m in range(4):
                a = th + m * math.pi / 2
                nrm = np.array([math.cos(a), math.sin(a)])
                tng = np.array([-math.sin(a), math.cos(a)])
                gaps = [nrm @ (V - P[i, :2]) - 0.5 for V in Vj]
                if min(gaps) < -TOL:        # face m of i is not a separating line
                    continue
                for k, V in enumerate(Vj):
                    if abs(gaps[k]) < TOL and abs(tng @ (V - P[i, :2])) <= 0.5 + 1e-6:
                        eqs.append(('C', i, m, j, k))
    return eqs


def F_and_J(x, eqs, n, M):
    """M = numeric module (math-like: cos, sin); x list of 3n+1 numbers; returns F (list) and J (float array)"""
    F = []
    J = np.zeros((len(eqs), 3 * n + 1))
    for r, e in enumerate(eqs):
        if e[0] == 'W':
            _, i, k, ax, wall = e
            e1, e2 = CORN[k]
            th = x[3 * i + 2]
            c, s = M.cos(th), M.sin(th)
            if ax == 0:
                val = x[3 * i] + (e1 * c - e2 * s) / 2
                d = (-e1 * s - e2 * c) / 2
            else:
                val = x[3 * i + 1] + (e1 * s + e2 * c) / 2
                d = (e1 * c - e2 * s) / 2
            if wall:
                val = val - x[3 * n]
                J[r, 3 * n] = -1
            F.append(val)
            J[r, 3 * i + ax] = 1
            J[r, 3 * i + 2] = float(d)
        else:
            _, i, m, j, k = e
            e1, e2 = CORN[k]
            a = x[3 * i + 2] + m * M.pi / 2
            nx, ny = M.cos(a), M.sin(a)
            tj = x[3 * j + 2]
            c, s = M.cos(tj), M.sin(tj)
            px = x[3 * j] + (e1 * c - e2 * s) / 2 - x[3 * i]
            py = x[3 * j + 1] + (e1 * s + e2 * c) / 2 - x[3 * i + 1]
            F.append(nx * px + ny * py - 0.5)
            J[r, 3 * j] = float(nx); J[r, 3 * j + 1] = float(ny)
            J[r, 3 * i] = -float(nx); J[r, 3 * i + 1] = -float(ny)
            J[r, 3 * j + 2] = float(nx * (-e1 * s - e2 * c) / 2 + ny * (e1 * c - e2 * s) / 2)
            J[r, 3 * i + 2] = float(-ny * px + nx * py)
    return F, J


class _FM:
    cos = staticmethod(math.cos); sin = staticmethod(math.sin); pi = math.pi


def polish(P, L):
    n = len(P)
    eqs = active_set(P, L)
    x = [float(v) for v in P.reshape(-1)] + [float(L)]
    F, J = F_and_J(x, eqs, n, _FM)
    res0 = max(abs(v) for v in F) if F else 0.0
    rank = int(np.linalg.matrix_rank(J, tol=1e-9)) if len(eqs) else 0
    # float Newton (min-norm)
    xf = np.array(x)
    for it in range(6):
        F, J = F_and_J(list(xf), eqs, n, _FM)
        step = np.linalg.lstsq(J, np.array(F), rcond=1e-10)[0]
        xf = xf - step
    Jp = np.linalg.pinv(J, rcond=1e-10)
    xm = [mp.mpf(float(v)) for v in xf]
    hist = []
    for it in range(8):
        Fm, _ = F_and_J(xm, eqs, n, mp)
        r = max(abs(v) for v in Fm) if Fm else mp.mpf(0)
        hist.append(float(mp.log10(r)) if r > 0 else -99.0)
        if r < mp.mpf(10) ** -52:
            break
        st = Jp @ np.array([float(v) for v in Fm])   # float step direction (simplified Newton): refine in mp
        # mp-accurate step: Jp applied to the mp residual (Jp entries exact binary64 values)
        stm = [mp.fsum(mp.mpf(float(Jp[a, b])) * Fm[b] for b in range(len(Fm))) for a in range(len(xm))]
        xm = [xm[a] - stm[a] for a in range(len(xm))]
    Fm, _ = F_and_J(xm, eqs, n, mp)
    resf = max(abs(v) for v in Fm) if Fm else mp.mpf(0)
    disp = max(abs(float(xm[a]) - x[a]) for a in range(len(x)))
    return dict(neq=len(eqs), rank=rank, nvar=3 * n + 1, res_rep=res0, res_pol=float(resf), log10_hist=hist,
                disp=disp, L_pol=str(mp.nstr(xm[-1], 40))), xm, eqs


def to_fr(v):
    if isinstance(v, float):
        return Fr(v)
    sg, man, e, bc = mp.mpf(v)._mpf_          # value = (-1)^sg * man * 2^e (man_exp drops the sign)
    q = Fr(int(man)) * (Fr(2) ** int(e))
    return -q if sg else q


def A(q):
    return arb(fmpq(q.numerator, q.denominator))


def feasible_exact(X, Lq, s):
    """X: list of (x,y,th) Fractions; container side Lq (Fraction); scale s (Fraction): centres s*z, side s*Lq.
    Returns (ok, n_pairs_checked, min certified wall gap lower bound, min certified pair margin lower bound)."""
    n = len(X)
    Ls = A(s * Lq)
    Z = [(A(s * a), A(s * b)) for (a, b, t) in X]
    TH = [A(t) for (a, b, t) in X]
    CS = [(t.cos(), t.sin()) for t in TH]
    ok = True
    mw = None
    for i in range(n):
        c, sn = CS[i]
        for e1, e2 in CORN:
            vx = Z[i][0] + (e1 * c - e2 * sn) / 2
            vy = Z[i][1] + (e1 * sn + e2 * c) / 2
            for g in (vx, vy, Ls - vx, Ls - vy):
                if not (g > 0):
                    ok = False
                lo = float(g.lower())
                mw = lo if mw is None else min(mw, lo)
    npair = 0
    mpm = None
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = Z[j][0] - Z[i][0], Z[j][1] - Z[i][1]
            d2 = dx * dx + dy * dy - 2
            if d2 > 0:
                continue
            npair += 1
            r = TH[i] - TH[j]
            rho = (1 + abs(r.cos()) + abs(r.sin())) / 2
            best = None
            for (c, sn) in (CS[i], CS[j]):
                for (ux, uy) in ((c, sn), (-sn, c)):
                    v = abs(ux * dx + uy * dy) - rho
                    if best is None or float(v.lower()) > float(best.lower()):
                        best = v
            if not (best > 0):
                ok = False
            lo = float(best.lower())
            mpm = lo if mpm is None else min(mpm, lo)
    return ok, npair, mw, mpm


if __name__ == '__main__':
    A_ = load_atlas()
    a0, a1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(A_))
    out = []
    t0 = time.process_time()
    fo = open(ME + '/data/polished_%d_%d.jsonl' % (a0, a1), 'w')
    for idx in range(a0, a1):
        v = A_[idx]
        info, xm, eqs = polish(v['P'], v['L'])
        n = len(v['P'])
        converged = info['res_pol'] < 1e-45
        Xp = [(to_fr(xm[3 * i]), to_fr(xm[3 * i + 1]), to_fr(xm[3 * i + 2])) for i in range(n)]
        Lp = to_fr(xm[-1])
        okp, npair, mwp, mpp = feasible_exact(Xp, Lp, Fr(1) + Fr(1, 10 ** 30))
        Xf = [(Fr(float(v['P'][i, 0])), Fr(float(v['P'][i, 1])), Fr(float(v['P'][i, 2]))) for i in range(n)]
        okf, _, mwf, mpf_ = feasible_exact(Xf, Fr(float(v['L'])), Fr(1) + Fr(1, 10 ** 9))
        rec = dict(idx=idx, level=v['level'], key=v['key'], id0=v['ids'][0], L_rep=v['L'], **info, converged=converged,
                   feas_pol=okp, feas_pol_Lprime=str(float(Lp * (1 + Fr(1, 10 ** 30)))), feas_pol_minwall=mwp, feas_pol_minpair=mpp,
                   feas_rep=okf, feas_rep_Lprime=float(Fr(float(v['L'])) * (1 + Fr(1, 10 ** 9))), feas_rep_minwall=mwf,
                   feas_rep_minpair=mpf_, npair=npair)
        out.append(rec)
        fo.write(json.dumps(dict(idx=idx, key=v['key'], L=str(Lp), X=[[str(a), str(b), str(c)] for (a, b, c) in Xp])) + '\n')
        fo.flush()
        print('%3d %s %-18s neq %3d rank %2d/%d res %.1e -> %.1e disp %.1e  feasEXACT pol %s (L\' %.12f) rep %s' % (
            idx, v['level'], v['ids'][0][:18], info['neq'], info['rank'], info['nvar'], info['res_rep'], info['res_pol'],
            info['disp'], okp, float(Lp), okf), flush=True)
    json.dump(dict(records=out, cpu_s=time.process_time() - t0), open(ME + '/runs/polish_%d_%d.json' % (a0, a1), 'w'), indent=0)
    print('cpu %.1f' % (time.process_time() - t0))
