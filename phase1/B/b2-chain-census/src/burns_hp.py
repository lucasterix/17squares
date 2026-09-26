"""Burns packing at high precision + interval (Krawczyk) existence certificate for its stressed-core contact system,
and the E1 chain identity at the certified solution.

Steps
 1. BurnsF2 (rational, dilated by ~9.5e-12) -> float contact rows (tol 1e-7) -> max-support KKT stress -> active rows of
    the stressed core (square system expected: 11 squares x 3 + L = 34 unknowns).
 2. mpmath Newton (dps 90) on the active equations (vertex-on-edge, vertex-on-wall) from the F2 point.
 3. Krawczyk test on a box of radius r around the Newton point with mpmath interval arithmetic (mp.iv):
    K(X) = z - Y f(z) + (I - Y J(X)) (X - z)  subset of int X  =>  a unique exact solution z* of the system exists in X.
 4. At z*: L lies in the certified interval; compare with the real root of W^5-11W^4+41W^3-37W^2-81W+19; evaluate the chain
    identity L(c+s) - (3+2c+3s) (c,s from the chain squares' face normal) over the box.
The chain identity is an algebraic consequence of the chain-link equations, which are among the certified equations.
Output: out/burns_hp.json ; exit code 0 iff Krawczyk succeeded."""
import sys, os, json, math
sys.dont_write_bytecode = True
from fractions import Fraction as F
import numpy as np
import mpmath as mp
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from cclib import contact_rows, build_A, e_vec, max_support, verts, pair_sep

PINVAL = {}
MODE = sys.argv[1] if len(sys.argv) > 1 else 'pins'
EV = [(F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2)), (F(-1, 2), F(-1, 2)), (F(1, 2), F(-1, 2))]


def find_rows(P, L, tol=1e-7):
    """float rows with exact combinatorial description: ('wall', i, k, side) or ('pair', a, b, j, k)."""
    n = len(P); V = verts(P); C = P[:, :2]; t = P[:, 2]
    out = []
    for i in range(n):
        for k in range(4):
            if V[i, k, 0] < tol: out.append(('wall', i, k, 'L'))
            if V[i, k, 0] > L - tol: out.append(('wall', i, k, 'R'))
            if V[i, k, 1] < tol: out.append(('wall', i, k, 'B'))
            if V[i, k, 1] > L - tol: out.append(('wall', i, k, 'T'))
    sep = pair_sep(P)
    for i in range(n):
        for j2 in range(i + 1, n):
            if sep[i, j2] > tol: continue
            for a, b in ((i, j2), (j2, i)):
                for jj in range(4):
                    ang = t[b] + jj * math.pi / 2
                    nb = np.array([math.cos(ang), math.sin(ang)]); tb = np.array([-nb[1], nb[0]])
                    if ((V[a] - C[b]) @ nb).min() - 0.5 < -tol: continue
                    for k in range(4):
                        r = V[a, k] - C[b]
                        if abs(nb @ r - 0.5) < tol and abs(tb @ r) <= 0.5 + tol:
                            out.append(('pair', a, b, jj, k))
    return out


def main():
    d = json.load(open(os.path.join(ROOT, 'data', 'burns_F2_exact_copy.json')))
    LF = F(d['L'])
    SQ = []
    for s in d['squares']:
        SQ.append((F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])))
    P = np.array([(float(x), float(y), math.atan2(float(si), float(c))) for x, y, c, si in SQ])
    L = float(LF)
    n = 17
    # float stress, core, active rows
    rows = contact_rows(P, L, 1e-7)
    nonvv = np.array([q for q in range(len(rows)) if not rows[q]['vv']], int)
    A = build_A(rows, n, 'full'); e = e_vec(n, 'full')
    lam, pos = max_support(A, e, cols=nonvv)
    core = sorted({i for q in np.where(pos)[0] for i in rows[q]['sq']})
    desc = find_rows(P, L, 1e-7)
    # keep rows whose squares are all in core and that are not vertex-vertex duplicates: take those rows of `desc`
    # whose float gradient matches a positive row
    posg = [rows[q]['g'] for q in np.where(pos)[0]]
    eqs = []
    for dsc in desc:
        sqs = (dsc[1],) if dsc[0] == 'wall' else (dsc[1], dsc[2])
        if not set(sqs) <= set(core): continue
        eqs.append(dsc)
    # unknown ordering
    idx = {}
    for m, i in enumerate(core):
        idx[i] = m
    N = 3 * len(core) + 1
    print('core', core, 'unknowns', N, 'candidate equations', len(eqs))
    mp.mp.dps = 90

    def unpack(z):
        X = {}
        for i in core:
            m = idx[i]
            X[i] = (z[3 * m], z[3 * m + 1], z[3 * m + 2])
        return X, z[N - 1]

    def vert(X, i, k, M):
        x, y, th = X[i]
        c, s = M.cos(th), M.sin(th)
        e_, d_ = EV[k]
        e_ = M.mpf(e_.numerator) / e_.denominator; d_ = M.mpf(d_.numerator) / d_.denominator
        return (x + e_ * c - d_ * s, y + e_ * s + d_ * c)

    def fun(z, M, rowsel):
        X, Lz = unpack(z)
        out = []
        for dsc in rowsel:
            if dsc[0] == 'pin':
                out.append(z[dsc[1]] - (M.mpf(PINVAL[dsc[1]]) if M is not mp else PINVAL[dsc[1]]))
                continue
            if dsc[0] == 'ang':
                _, i, j, kq = dsc
                out.append(X[i][2] - X[j][2] - M.mpf(kq) * M.pi / 2)
                continue
            if dsc[0] == 'wall':
                _, i, k, side = dsc
                vx, vy = vert(X, i, k, M)
                out.append({'L': vx, 'R': vx - Lz, 'B': vy, 'T': vy - Lz}[side])
            else:
                _, a, b, jj, k = dsc
                vx, vy = vert(X, a, k, M)
                xb, yb, thb = X[b]
                ang = thb + jj * M.pi / 2
                out.append(M.cos(ang) * (vx - xb) + M.sin(ang) * (vy - yb) - M.mpf(1) / 2)
        return out

    def jac(z, M, rowsel):
        X, Lz = unpack(z)
        J = [[M.mpf(0)] * N for _ in rowsel]
        for r, dsc in enumerate(rowsel):
            if dsc[0] == 'pin':
                J[r][dsc[1]] = M.mpf(1)
                continue
            if dsc[0] == 'ang':
                _, i, j, kq = dsc
                J[r][3 * idx[i] + 2] = M.mpf(1); J[r][3 * idx[j] + 2] = M.mpf(-1)
                continue
            if dsc[0] == 'wall':
                _, i, k, side = dsc
                m = idx[i]; x, y, th = X[i]
                e_, d_ = EV[k]; e_ = M.mpf(e_.numerator) / e_.denominator; d_ = M.mpf(d_.numerator) / d_.denominator
                c, s = M.cos(th), M.sin(th)
                if side in 'LR':
                    J[r][3 * m] = M.mpf(1); J[r][3 * m + 2] = -e_ * s - d_ * c
                else:
                    J[r][3 * m + 1] = M.mpf(1); J[r][3 * m + 2] = e_ * c - d_ * s
                if side in 'RT':
                    J[r][N - 1] = M.mpf(-1)
            else:
                _, a, b, jj, k = dsc
                ma, mb = idx[a], idx[b]
                xa, ya, tha = X[a]; xb, yb, thb = X[b]
                e_, d_ = EV[k]; e_ = M.mpf(e_.numerator) / e_.denominator; d_ = M.mpf(d_.numerator) / d_.denominator
                ca, sa = M.cos(tha), M.sin(tha)
                ang = thb + jj * M.pi / 2
                nx, ny = M.cos(ang), M.sin(ang)
                vx = xa + e_ * ca - d_ * sa; vy = ya + e_ * sa + d_ * ca
                J[r][3 * ma] = nx; J[r][3 * ma + 1] = ny
                J[r][3 * ma + 2] = nx * (-e_ * sa - d_ * ca) + ny * (e_ * ca - d_ * sa)
                J[r][3 * mb] = -nx; J[r][3 * mb + 1] = -ny
                J[r][3 * mb + 2] = -ny * (vx - xb) + nx * (vy - yb)
        return J

    z0 = []
    for i in core:
        x, y, c, s = SQ[i]
        z0 += [mp.mpf(x.numerator) / x.denominator, mp.mpf(y.numerator) / y.denominator, mp.atan2(mp.mpf(s.numerator) / s.denominator, mp.mpf(c.numerator) / c.denominator)]
    z0.append(mp.mpf(LF.numerator) / LF.denominator)
    # choose an independent subsystem, chain rows first (chain of BurnsF2: corner square 3 -> tilted 14,1,4 -> axis 6 with 8
    # stacked above; found by the C1 scan), then complete to a square system by pinning coordinates (the core has flex)
    chain_pairs = {(3, 14), (14, 3), (14, 1), (1, 14), (1, 4), (4, 1), (4, 6), (6, 4), (6, 8), (8, 6)}
    chain_walls = {(3, 'L'), (3, 'B'), (6, 'R'), (8, 'T')}
    def is_chain(dsc):
        if dsc[0] == 'wall':
            return (dsc[1], dsc[3]) in chain_walls
        return (dsc[1], dsc[2]) in chain_pairs
    eqs.sort(key=lambda dsc: 0 if is_chain(dsc) else 1)
    Jf = np.array([[float(v) for v in row] for row in jac(z0, mp, eqs)])
    sel = []
    for r in range(len(eqs)):
        trial = sel + [r]
        if np.linalg.matrix_rank(Jf[trial], tol=1e-9) == len(trial):
            sel.append(r)
    chain_all = [eqs[r] for r in range(len(eqs)) if is_chain(eqs[r])]
    chain_sel = [eqs[r] for r in sel if is_chain(eqs[r])]
    print('independent equations', len(sel), 'of', len(eqs), 'needed', N, '| chain rows', len(chain_all), 'selected', len(chain_sel))
    angrows = []
    if MODE == 'angles':
        tl = [14, 1, 4]
        for i, j in ((14, 1), (1, 4)):
            ti, tj = float(z0[3 * idx[i] + 2]), float(z0[3 * idx[j] + 2])
            kq = int(round((ti - tj) / (math.pi / 2)))
            angrows.append(('ang', i, j, kq))
        Ja = np.zeros((len(angrows), N))
        for r, (_, i, j, kq) in enumerate(angrows):
            Ja[r, 3 * idx[i] + 2] = 1.0; Ja[r, 3 * idx[j] + 2] = -1.0
        Jsel = np.vstack([Jf[sel], Ja])
        assert np.linalg.matrix_rank(Jsel, tol=1e-9) == Jsel.shape[0], 'angle rows dependent'
    else:
        Jsel = Jf[sel]
    # pins: coordinates completing the rank
    Js = Jsel
    pins = []
    for m in range(N - 1):          # never pin L
        E = np.zeros((1, N)); E[0, m] = 1.0
        trial = np.vstack([Js] + [np.eye(N)[[p]] for p in pins] + [E])
        if np.linalg.matrix_rank(trial, tol=1e-9) == trial.shape[0]:
            pins.append(m)
        if len(sel) + len(angrows) + len(pins) == N:
            break
    print('pins (coordinate indices)', pins)
    rowsel = [eqs[r] for r in sel] + angrows + [('pin', m) for m in pins]
    PINVAL.update({m: z0[m] for m in pins})
    res = dict(core=core, n_unknowns=N, n_candidate_eqs=len(eqs), n_independent=len(sel), n_pins=len(pins),
               chain_rows_total=len(chain_all), chain_rows_selected=len(chain_sel),
               chain_rows=[list(map(str, r)) for r in chain_all])
    if len(sel) + len(angrows) + len(pins) != N:
        res['status'] = 'not square'
        json.dump(res, open(os.path.join(ROOT, 'out', 'burns_hp.json'), 'w'), indent=1, default=str)
        print('system not square; abort'); sys.exit(2)
    # check the dropped equations are consistent at the end
    z = mp.matrix(z0)
    for it in range(12):
        f = mp.matrix(fun(list(z), mp, rowsel)); J = mp.matrix(jac(list(z), mp, rowsel))
        dz = mp.lu_solve(J, -f)
        z = z + dz
        nr = mp.norm(dz)
        print('newton', it, mp.nstr(mp.norm(f), 5), mp.nstr(nr, 5))
        if nr < mp.mpf(10) ** (-85): break
    z = list(z)
    fres = mp.norm(mp.matrix(fun(z, mp, rowsel)))
    fall = max(abs(v) for v in fun(z, mp, eqs))
    X, Lz = unpack(z)
    W = mp.findroot(lambda w: w ** 5 - 11 * w ** 4 + 41 * w ** 3 - 37 * w ** 2 - 81 * w + 19, mp.mpf('4.6776482949651330200108652437555665519'))
    res.update(L=mp.nstr(Lz, 70), residual_selected=mp.nstr(fres, 5), residual_all_candidate_rows=mp.nstr(fall, 5),
               L_minus_quintic_root=mp.nstr(Lz - W, 5))
    print('L* =', mp.nstr(Lz, 60)); print('L* - quintic root =', mp.nstr(Lz - W, 5), ' residual all rows', mp.nstr(fall, 5))
    # chain identity: tilted core squares' face normal in (0,90): theta mod 90
    tl = []
    for i in core:
        th = X[i][2]
        a = mp.fmod(th, mp.pi / 2)
        if a < 0: a += mp.pi / 2
        tl.append((i, a))
    tilted = [(i, a) for i, a in tl if abs(a - mp.pi / 4) < mp.pi / 8]
    angs = sorted(set(mp.nstr(a, 30) for i, a in tilted))
    res['tilted_core_angles_mod90_deg'] = [mp.nstr(mp.degrees(mp.mpf(a)), 25) for a in angs]
    out_id = []
    for i, a in tilted:
        for u_ang in (a, a + mp.pi / 2):
            pass
    # the chain direction: 50.368 deg or 39.632 deg (both face normals); evaluate identity for th = a and 90-a
    a0 = tilted[0][1]
    vals = {}
    for name, th in (('th=a', a0), ('th=90-a', mp.pi / 2 - a0)):
        c, s = mp.cos(th), mp.sin(th)
        vals[name] = mp.nstr(Lz * (c + s) - (3 + 2 * c + 3 * s), 5)
    res['chain_identity_residuals'] = vals
    print('chain identity residuals', vals, 'block angle deg', mp.nstr(mp.degrees(a0), 25))
    # Krawczyk
    iv = mp.iv
    iv.dps = 90
    rad = mp.mpf(10) ** (-70)
    zc = [z[k] for k in range(N)]
    Xbox = [iv.mpf([zc[k] - rad, zc[k] + rad]) for k in range(N)]
    Jc = mp.matrix(jac(zc, mp, rowsel))
    Y = mp.inverse(Jc)
    fz = fun([iv.mpf(v) for v in zc], iv, rowsel)          # interval evaluation at the centre
    JX = jac(Xbox, iv, rowsel)                               # interval Jacobian over the box
    ok = True
    maxw = mp.mpf(0)
    for r in range(N):
        s1 = iv.mpf(zc[r])
        acc = iv.mpf(0)
        for q in range(N):
            acc += iv.mpf(Y[r, q]) * fz[q]
        s1 = s1 - acc
        acc2 = iv.mpf(0)
        for q in range(N):
            m_rq = iv.mpf(1 if r == q else 0)
            yj = iv.mpf(0)
            for l in range(N):
                yj += iv.mpf(Y[r, l]) * JX[l][q]
            acc2 += (m_rq - yj) * (Xbox[q] - iv.mpf(zc[q]))
        K = s1 + acc2
        if not (mp.mpf(K.a) > mp.mpf(Xbox[r].a) and mp.mpf(K.b) < mp.mpf(Xbox[r].b)):
            ok = False
        maxw = max(maxw, mp.mpf(K.b) - mp.mpf(K.a))
    res['krawczyk_radius'] = mp.nstr(rad, 3)
    res['krawczyk_ok'] = bool(ok)
    res['krawczyk_max_width'] = mp.nstr(maxw, 5)
    # interval enclosure of the chain identity over the box
    Liv = Xbox[N - 1]
    i0 = tilted[0][0]
    th_iv = Xbox[3 * idx[i0] + 2]
    # reduce mod pi/2 consistently with a0
    kshift = mp.nint((zc[3 * idx[i0] + 2] - a0) / (mp.pi / 2))
    th_iv = th_iv - iv.mpf(int(kshift)) * iv.pi / 2
    encl = {}
    for name, th in (('th=a', th_iv), ('th=90-a', iv.pi / 2 - th_iv)):
        c, s = iv.cos(th), iv.sin(th)
        v = Liv * (c + s) - (3 + 2 * c + 3 * s)
        encl[name] = [mp.nstr(mp.mpf(v.a), 5), mp.nstr(mp.mpf(v.b), 5)]
    res['chain_identity_enclosure_over_box'] = encl
    res['L_enclosure'] = [mp.nstr(mp.mpf(Liv.a), 60), mp.nstr(mp.mpf(Liv.b), 60)]
    res['block_angle_deg'] = mp.nstr(mp.degrees(a0), 30)
    res['rows_selected'] = [list(map(str, r)) for r in rowsel]
    res['mode'] = MODE
    json.dump(res, open(os.path.join(ROOT, 'out', 'burns_hp_%s.json' % MODE), 'w'), indent=1, default=str)
    print('Krawczyk ok', ok, 'max width', mp.nstr(maxw, 5))
    print('chain identity enclosure', encl)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
