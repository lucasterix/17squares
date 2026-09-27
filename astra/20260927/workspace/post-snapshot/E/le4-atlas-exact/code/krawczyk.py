"""Interval Newton (Krawczyk) enclosure of the polished basin data (python-flint arb, 320 bits).
For every variant whose 60-digit polish converged: the active contact system F (vertex-on-face incidences with the face a
separating line, vertex-on-wall incidences; polish.active_set at the float data) has rank r.  Choose r independent rows
(QR with column pivoting of J^T) and r solved variables (QR with pivoting of the selected rows); pin the other 52 - r
variables at their polished rational values.  Krawczyk test on the box Y = y0 + [-eps, eps]^r (eps = 1e-40):
K(Y) = y0 - C G(y0) + (I - C J_G(Y)) (Y - y0) strictly inside Y  =>  a unique exact zero y* of the selected r contact
equations exists in Y (VERIFIZIERT-EXAKT by this primary; the 60-digit residual of the full system is FLOAT evidence
that the dropped, linearly dependent rows vanish there too; they are evaluated on Y and reported).
Output runs/krawczyk.json."""
import sys, json, math, time
from fractions import Fraction as Fr
import numpy as np
import scipy.linalg as sla
from flint import arb, fmpq, arb_mat, ctx

sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import ME, load_atlas
import polish as PO

ctx.prec = 320
PI = arb.pi()
CORN = PO.CORN


def A(q):
    return arb(fmpq(q.numerator, q.denominator))


def F_J_arb(x, eqs, n):
    """x: list of arb (3n+1); returns F (list of arb) and J (list of dict col->arb)"""
    F, J = [], []
    for e in eqs:
        row = {}
        if e[0] == 'W':
            _, i, k, ax, wall = e
            e1, e2 = CORN[k]
            th = x[3 * i + 2]
            c, s = th.cos(), th.sin()
            if ax == 0:
                val = x[3 * i] + (e1 * c - e2 * s) / 2
                d = (-e1 * s - e2 * c) / 2
            else:
                val = x[3 * i + 1] + (e1 * s + e2 * c) / 2
                d = (e1 * c - e2 * s) / 2
            if wall:
                val = val - x[3 * n]
                row[3 * n] = arb(-1)
            row[3 * i + ax] = arb(1)
            row[3 * i + 2] = d
        else:
            _, i, m, j, k = e
            e1, e2 = CORN[k]
            a = x[3 * i + 2] + m * PI / 2
            nx, ny = a.cos(), a.sin()
            tj = x[3 * j + 2]
            c, s = tj.cos(), tj.sin()
            px = x[3 * j] + (e1 * c - e2 * s) / 2 - x[3 * i]
            py = x[3 * j + 1] + (e1 * s + e2 * c) / 2 - x[3 * i + 1]
            val = nx * px + ny * py - arb(1) / 2
            row[3 * j] = nx; row[3 * j + 1] = ny
            row[3 * i] = -nx; row[3 * i + 1] = -ny
            row[3 * j + 2] = nx * (-e1 * s - e2 * c) / 2 + ny * (e1 * c - e2 * s) / 2
            row[3 * i + 2] = -ny * px + nx * py
        F.append(val)
        J.append(row)
    return F, J


def krawczyk(Xp, Lp, eqs, n, eps=Fr(1, 10**40)):
    x0 = []
    for (a, b, t) in Xp:
        x0 += [a, b, t]
    x0.append(Lp)
    N = len(x0)
    # float Jacobian at x0 for the row/column selection
    _, Jf = PO.F_and_J([float(v) for v in x0], eqs, n, PO._FM)
    r = int(np.linalg.matrix_rank(Jf, tol=1e-9))
    _, _, prow = sla.qr(Jf.T, pivoting=True, mode='economic')
    rows = sorted(prow[:r])
    _, _, pcol = sla.qr(Jf[rows, :], pivoting=True, mode='economic')
    cols = sorted(pcol[:r])
    sel = [eqs[k] for k in rows]
    # Krawczyk on the r x r system in the variables `cols`
    y0 = [x0[c] for c in cols]
    xb_point = [A(v) for v in x0]
    Fp, _ = F_J_arb(xb_point, sel, n)
    xbox = list(xb_point)
    for c in cols:
        xbox[c] = arb.union(A(x0[c] - eps), A(x0[c] + eps))
    _, Jb = F_J_arb(xbox, sel, n)
    Jm = arb_mat(r, r)
    for a in range(r):
        for b, c in enumerate(cols):
            Jm[a, b] = Jb[a].get(c, arb(0))
    Jmid = np.array([[float(Jf[rows[a], c]) for c in cols] for a in range(r)])
    Cf = np.linalg.inv(Jmid)
    C = arb_mat(r, r)
    for a in range(r):
        for b in range(r):
            C[a, b] = arb(float(Cf[a, b]))
    G0 = arb_mat(r, 1)
    for a in range(r):
        G0[a, 0] = Fp[a]
    dY = arb_mat(r, 1)
    for a in range(r):
        dY[a, 0] = arb.union(A(-eps), A(eps))
    I = arb_mat(r, r)
    for a in range(r):
        I[a, a] = arb(1)
    K = (C * G0) * (-1) + (I - C * Jm) * dY          # K - y0
    ok = True
    worst = 0.0
    for a in range(r):
        k = K[a, 0]
        inside = (k.upper() < A(eps)) and (k.lower() > A(-eps))
        ok = ok and bool(inside)
        worst = max(worst, float(abs(k).upper()) / float(eps))
    # dropped rows on the box (all variables: solved in the box, pinned exact)
    drop = [eqs[k] for k in range(len(eqs)) if k not in rows]
    Fd, _ = F_J_arb(xbox, drop, n) if drop else ([], None)
    dmax = max((float(abs(v).upper()) for v in Fd), default=0.0)
    return dict(rank=r, neq=len(eqs), nvar=N, pinned=N - r, krawczyk_ok=ok, contraction=worst, dropped=len(drop),
                dropped_max_abs_on_box=dmax, rows=[int(x) for x in rows], cols=[int(x) for x in cols],
                eqs=[list(e) for e in eqs])


if __name__ == '__main__':
    t0 = time.process_time()
    atlas = load_atlas()
    pol = [json.loads(l) for l in open(ME + '/data/polished_0_235.jsonl')]
    rec = json.load(open(ME + '/runs/polish_0_235.json'))['records']
    out = []
    nok = 0
    for k, (v, p, r) in enumerate(zip(atlas, pol, rec)):
        if not r['converged']:
            out.append(dict(idx=k, level=v['level'], skipped='polish not converged'))
            continue
        eqs = PO.active_set(v['P'], v['L'])
        Xp = [tuple(Fr(s) for s in row) for row in p['X']]
        res = krawczyk(Xp, Fr(p['L']), eqs, 17)
        nok += res['krawczyk_ok']
        out.append(dict(idx=k, level=v['level'], key=v['key'], **res))
        if k % 10 == 0 or not res['krawczyk_ok']:
            print(k, v['level'], res, flush=True)
    json.dump(dict(records=out, n_ok=nok, n_conv=sum(r['converged'] for r in rec), cpu_s=time.process_time() - t0),
              open(ME + '/runs/krawczyk.json', 'w'), indent=0)
    print('KRAWCZYK ok %d / %d converged polishes, cpu %.1f' % (nok, sum(r['converged'] for r in rec), time.process_time() - t0))
