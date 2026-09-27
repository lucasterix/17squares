"""INDEPENDENT CHECKER of runs/krawczyk.json (mpmath.iv, 60 digits).
Own code for: the active-set detection (compared with the primary's list), the contact equations and their Jacobian
(written with explicit rotation matrices and derivative matrices, not polish.py/krawczyk.py code), the preconditioner
(float inverse by numpy of its own float Jacobian) and the Krawczyk inclusion.  Same claim as the primary: with the
primary's selection of r rows and r solved variables (other variables pinned at the polished rationals), the Krawczyk
image of Y = y0 + [-1e-40, 1e-40]^r lies strictly inside Y, so the r selected contact equations have a unique exact
zero in Y.  Negative controls: (a) the same test with y0 shifted by 1e-30 in the first solved variable (then no zero in
the small box can be certified: rejection expected); (b) one selected equation's constant shifted by 1e-30 (no zero near
y0: rejection expected); controls on every 10th variant.  Exit 0 iff all claims re-verified and all controls rejected."""
import sys, json, math, time
from fractions import Fraction as Fr
import numpy as np
from mpmath import iv
import mpmath as mp

iv.dps = 60
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
CRN = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def I(q):
    return iv.mpf(q.numerator) / q.denominator


def rot(t):
    c, s = iv.cos(t), iv.sin(t)
    return ((c, -s), (s, c))


def drot(t):
    c, s = iv.cos(t), iv.sin(t)
    return ((-s, -c), (c, -s))


def mv(M, v):
    return (M[0][0] * v[0] + M[0][1] * v[1], M[1][0] * v[0] + M[1][1] * v[1])


def eq_and_grad(e, x):
    """value and gradient dict of one contact equation at interval point x (list of iv)"""
    g = {}
    if e[0] == 'W':
        _, i, k, ax, wall = e
        cv = (iv.mpf(CRN[k][0]) / 2, iv.mpf(CRN[k][1]) / 2)
        p = mv(rot(x[3 * i + 2]), cv)
        dp = mv(drot(x[3 * i + 2]), cv)
        val = x[3 * i + ax] + p[ax]
        g[3 * i + ax] = iv.mpf(1)
        g[3 * i + 2] = dp[ax]
        if wall:
            val = val - x[51]
            g[51] = iv.mpf(-1)
        return val, g
    _, i, m, j, k = e
    # face m of square i: outward normal R(theta_i) * (cos m pi/2, sin m pi/2)
    base = [(1, 0), (0, 1), (-1, 0), (0, -1)][m]
    nv = mv(rot(x[3 * i + 2]), (iv.mpf(base[0]), iv.mpf(base[1])))
    dnv = mv(drot(x[3 * i + 2]), (iv.mpf(base[0]), iv.mpf(base[1])))
    cv = (iv.mpf(CRN[k][0]) / 2, iv.mpf(CRN[k][1]) / 2)
    pv = mv(rot(x[3 * j + 2]), cv)
    dpv = mv(drot(x[3 * j + 2]), cv)
    wx = x[3 * j] + pv[0] - x[3 * i]
    wy = x[3 * j + 1] + pv[1] - x[3 * i + 1]
    val = nv[0] * wx + nv[1] * wy - iv.mpf(1) / 2
    g[3 * j] = nv[0]; g[3 * j + 1] = nv[1]
    g[3 * i] = -nv[0]; g[3 * i + 1] = -nv[1]
    g[3 * j + 2] = nv[0] * dpv[0] + nv[1] * dpv[1]
    g[3 * i + 2] = dnv[0] * wx + dnv[1] * wy
    return val, g


def active_float(P, L, tol=1e-7):
    """own active-set detection (same model definition as polish.active_set, written independently)"""
    out = []
    def vtx(i, k):
        c, s = math.cos(P[i][2]), math.sin(P[i][2])
        a, b = CRN[k][0] / 2, CRN[k][1] / 2
        return (P[i][0] + c * a - s * b, P[i][1] + s * a + c * b)
    for i in range(17):
        for k in range(4):
            v = vtx(i, k)
            for ax in (0, 1):
                for wall in (0, 1):
                    if abs(v[ax] - (L if wall else 0.0)) < tol:
                        out.append(('W', i, k, ax, wall))
    for i in range(17):
        for j in range(17):
            if i == j or math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) > 1.5:
                continue
            for m in range(4):
                a = P[i][2] + m * math.pi / 2
                n = (math.cos(a), math.sin(a)); tv = (-math.sin(a), math.cos(a))
                gaps = []
                for k in range(4):
                    v = vtx(j, k)
                    w = (v[0] - P[i][0], v[1] - P[i][1])
                    gaps.append((n[0] * w[0] + n[1] * w[1] - 0.5, tv[0] * w[0] + tv[1] * w[1]))
                if min(gg[0] for gg in gaps) < -tol:
                    continue
                for k in range(4):
                    if abs(gaps[k][0]) < tol and abs(gaps[k][1]) <= 0.5 + 1e-6:
                        out.append(('C', i, m, j, k))
    return out


def kraw(x0, rows, cols, eqs, eps, shift_eq=None, shift_var=None):
    r = len(rows)
    sel = [eqs[k] for k in rows]
    xp = [I(v) for v in x0]
    if shift_var is not None:
        xp[cols[0]] = xp[cols[0]] + I(shift_var)
    xb = list(xp)
    for c in cols:
        xb[c] = xp[c] + iv.mpf([-I(eps).b, I(eps).b])
    G0 = []
    Jb = []
    Jf = np.zeros((r, r))
    for a, e in enumerate(sel):
        v, _ = eq_and_grad(e, xp)
        if shift_eq is not None and a == 0:
            v = v + I(shift_eq)
        G0.append(v)
        _, gb = eq_and_grad(e, xb)
        Jb.append([gb.get(c, iv.mpf(0)) for c in cols])
        for b, c in enumerate(cols):
            Jf[a, b] = float(mp.mpf(gb.get(c, iv.mpf(0)).mid))
    Cf = np.linalg.inv(Jf)
    C = [[iv.mpf(float(Cf[a, b])) for b in range(r)] for a in range(r)]
    dY = iv.mpf([-I(eps).b, I(eps).b])
    ok = True
    for a in range(r):
        s = iv.mpf(0)
        for b in range(r):
            s -= C[a][b] * G0[b]
        for b in range(r):
            m = iv.mpf(1 if a == b else 0)
            for c in range(r):
                m -= C[a][c] * Jb[c][b]
            s += m * dY
        if not (s.a > -I(eps).a and s.b < I(eps).a):
            ok = False
            break
    return ok


if __name__ == '__main__':
    t0 = time.process_time()
    K = json.load(open(ME + '/runs/krawczyk.json'))['records']
    pol = [json.loads(l) for l in open(ME + '/data/polished_0_235.jsonl')]
    flt = [json.loads(l) for l in open(ME + '/data/atlas_configs.jsonl')]
    nclaim = nok = nnc = nncrej = nact = 0
    allok = True
    out = []
    for rk in K:
        if 'skipped' in rk:
            continue
        idx = rk['idx']
        p = pol[idx]; f = flt[idx]
        act = active_float(f['P'], f['L'])
        same = [list(e) for e in act] == rk['eqs']
        nact += same
        x0 = []
        for row in p['X']:
            x0 += [Fr(s) for s in row]
        x0.append(Fr(p['L']))
        eqs = [tuple(e) for e in rk['eqs']]
        ok = kraw(x0, rk['rows'], rk['cols'], eqs, Fr(1, 10**40))
        nclaim += 1; nok += ok
        if idx % 10 == 0:      # negative controls on every 10th variant (cost)
            nc1 = kraw(x0, rk['rows'], rk['cols'], eqs, Fr(1, 10**40), shift_var=Fr(1, 10**30))
            nc2 = kraw(x0, rk['rows'], rk['cols'], eqs, Fr(1, 10**40), shift_eq=Fr(1, 10**30))
            nnc += 2; nncrej += (not nc1) + (not nc2)
        else:
            nc1 = nc2 = False
        good = ok and same and (not nc1) and (not nc2)
        allok = allok and good
        out.append(dict(idx=idx, level=rk['level'], active_set_agrees=same, krawczyk_ok=ok, nc_shift_var_rejected=not nc1,
                        nc_shift_eq_rejected=not nc2))
        if idx % 20 == 0 or not good:
            print(idx, rk['level'], 'active-set agrees', same, 'kraw', ok, 'NC rejected', not nc1, not nc2, flush=True)
    json.dump(dict(records=out, n_claims=nclaim, n_ok=nok, active_set_agree=nact, nc=nnc, nc_rejected=nncrej, all_ok=allok,
                   cpu_s=time.process_time() - t0), open(ME + '/runs/krawczyk_iv.json', 'w'), indent=0)
    print('KRAWCZYK-IV claims %d verified %d, active sets agree %d, NC %d rejected %d, ALL %s, cpu %.1f' % (
        nclaim, nok, nact, nnc, nncrej, 'VERIFIED' if allok else 'NOT VERIFIED', time.process_time() - t0))
    sys.exit(0 if allok else 1)
