"""rev-b1-b4: extract the full certificate DAG of b4's DP (vendored turnbudget._tb_solve) and RE-EVALUATE it with
independent code (own vertex projections, explicit gap check per propagation link, explicit check of every corner
turn d = al d1 + be d2 with al,be >= 0, own container term m(d)).  Returns the independently recomputed bound.
FLOAT (double precision on float catalogue data)."""
import sys, os, math, json
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'vendor'))
import turnbudget as TB
from multichain import direction_set


def my_verts(P):
    out = []
    for x, y, t in P:
        c, s = math.cos(t), math.sin(t)
        out.append([(x + ex * c - ey * s, y + ex * s + ey * c) for ex, ey in ((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))])
    return out


def setup(P, extra_deg, exact_angle_deg=30.0):
    degs = direction_set(P, extra_deg=extra_deg)
    K = len(degs)
    D = np.stack([np.cos(np.radians(degs)), np.sin(np.radians(degs))], 1)
    D[np.abs(D) < 1e-15] = 0.0
    V = np.array(my_verts(P))
    pr = np.einsum('ikx,dx->dik', V, D)
    a = pr.min(2); b = pr.max(2); w = b - a
    mfac = np.minimum(0, D[:, 0]) + np.minimum(0, D[:, 1])
    wfac = np.abs(D[:, 0]) + np.abs(D[:, 1])
    negk = np.array([int(np.argmin(np.abs(((degs - (x + 180.0)) + 180.0) % 360.0 - 180.0))) for x in degs])
    mk, m1, m2, ma, mb, ok = [], [], [], [], [], []
    for k in range(K):
        for k1 in range(K):
            for k2 in range(k1 + 1, K):
                if k in (k1, k2) or k1 == negk[k2]:
                    continue
                M = np.array([D[k1], D[k2]]).T
                if abs(np.linalg.det(M)) < 1e-9:
                    continue
                al, be = np.linalg.solve(M, D[k])
                if al > 1e-9 and be > 1e-9:
                    cg = float(D[k1] @ D[k2])
                    mk.append(k); m1.append(k1); m2.append(k2); ma.append(al); mb.append(be)
                    ok.append(abs(cg) <= math.cos(math.radians(exact_angle_deg)) + 1e-12)
    arrs = [np.array(mk, np.int64), np.array(m1, np.int64), np.array(m2, np.int64), np.array(ma), np.array(mb), np.array(ok, np.bool_)]
    return degs, D, a, b, w, mfac, wfac, negk, arrs


def solve_and_verify(P, L, Bud, extra_deg=(), Lsel=None, tol=1e-7):
    P = np.asarray(P, float)
    degs, D, a, b, w, mfac, wfac, negk, (mk, m1, m2, ma, mb, ok) = setup(P, extra_deg)
    Lsel = L if Lsel is None else Lsel
    p0, p1, ptype, parg, pb1, nsweep = TB._tb_solve(a, w, float(Lsel), mfac, mk, m1, m2, ma, mb, ok, tol, 200, int(Bud), 1.0, 1)
    K, n = a.shape
    best = (-1e9, None)
    for k in range(K):
        kn = negk[k]
        for b1 in range(Bud + 1):
            for b2 in range(Bud + 1 - b1):
                P0 = p0[b1, k] + w[k] + p0[b2, kn]; P1 = p1[b1, k] + p1[b2, kn]
                den = wfac[k] - P1
                for i in range(n):
                    if den[i] > 1e-3 and P0[i] / den[i] > best[0]:
                        best = (P0[i] / den[i], (k, i, b1, b2))
    bd, (k0, i0, b10, b20) = best
    # independent re-evaluation of the DAG
    Vm = my_verts(P)
    memo, state = {}, {}
    stats = dict(prop=0, corner=0, exact=0, base=0, mono=0, min_gap=1e9, max_turn_resid=0.0, min_coef=1e9, cycle=False)
    sqs = set()

    def proj(i, d):
        vals = [d[0] * vx + d[1] * vy for vx, vy in Vm[i]]
        return min(vals), max(vals)

    def ev(lay, k, i):
        key = (lay, k, i)
        if key in memo:
            return memo[key]
        if state.get(key) == 1:
            stats['cycle'] = True
            raise RuntimeError('cycle in certificate DAG at %s' % (key,))
        state[key] = 1
        sqs.add(int(i))
        t = ptype[lay, k, i]
        d = D[k]
        mine = min(0.0, d[0]) + min(0.0, d[1])
        if t == 0:
            stats['base'] += 1
            v = (0.0, 0.0)
        elif t == 1:
            j = int(parg[lay, k, i])
            aj, bj = proj(j, d); ai, bi = proj(i, d)
            gap = ai - bj
            assert gap >= -tol - 1e-12, ('inadmissible link', j, i, degs[k], gap)
            stats['prop'] += 1; stats['min_gap'] = min(stats['min_gap'], gap)
            c0, c1 = ev(lay, k, j)
            v = (c0 + (bj - aj) + min(0.0, gap), c1)
        elif t in (2, 3):
            q = int(parg[lay, k, i]); bb1 = int(pb1[lay, k, i]); bb2 = lay - bb1 - (1 if t == 3 else 0)
            k1, k2, al, be = int(m1[q]), int(m2[q]), float(ma[q]), float(mb[q])
            assert int(mk[q]) == k
            d1, d2 = D[k1], D[k2]
            resid = math.hypot(al * d1[0] + be * d2[0] - d[0], al * d1[1] + be * d2[1] - d[1])
            stats['max_turn_resid'] = max(stats['max_turn_resid'], resid); stats['min_coef'] = min(stats['min_coef'], al, be)
            assert al >= 0 and be >= 0
            m_1 = min(0.0, d1[0]) + min(0.0, d1[1]); m_2 = min(0.0, d2[0]) + min(0.0, d2[1])
            x0, x1 = ev(bb1, k1, i); y0, y1 = ev(bb2, k2, i)
            v0 = al * x0 + be * y0; v1 = al * x1 + be * y1 + al * m_1 + be * m_2 - mine
            if t == 3:
                stats['exact'] += 1
                a1, b1_ = proj(i, d1); a2, b2_ = proj(i, d2); a0, b0 = proj(i, d)
                v0 += 0.5 * (al * (b1_ - a1) + be * (b2_ - a2) - (b0 - a0))
            else:
                stats['corner'] += 1
            v = (v0, v1)
        elif t == 4:
            stats['mono'] += 1
            v = ev(lay - 1, k, i)
        else:
            raise RuntimeError('unknown rule')
        state[key] = 2
        memo[key] = v
        return v

    sys.setrecursionlimit(100000)
    r1 = ev(b10, k0, i0); r2 = ev(b20, int(negk[k0]), i0)
    dvec = D[k0]; dneg = D[int(negk[k0])]
    assert abs(dvec[0] + dneg[0]) < 1e-12 and abs(dvec[1] + dneg[1]) < 1e-12
    ai, bi = proj(i0, dvec)
    Pc0 = r1[0] + (bi - ai) + r2[0]; Pc1 = r1[1] + r2[1]
    wf = abs(dvec[0]) + abs(dvec[1])
    bound_indep = Pc0 / (wf - Pc1)
    # containment check of the stored packing in [0,L]^2 (own vertices)
    allv = np.array([v for sq in Vm for v in sq])
    cont = dict(minx=float(allv[:, 0].min()), miny=float(allv[:, 1].min()), maxx=float(allv[:, 0].max()), maxy=float(allv[:, 1].max()))
    return dict(bound_dp=float(bd), bound_indep=float(bound_indep), L=float(L), dir=float(degs[k0]), center=int(i0),
                squares=sorted(sqs), stats=stats, containment=cont, L_coef=float(Pc1))


def pair_overlap_check(P):
    """Own SAT: max over pairs of min over the 8 normals of -gap (positive = overlap depth)."""
    Vm = my_verts(P)
    worst = -1e9
    n = len(P)
    for i in range(n):
        for j in range(i + 1, n):
            best = -1e9
            for t in (P[i][2], P[j][2]):
                for kk in range(4):
                    ang = t + kk * math.pi / 2
                    d = (math.cos(ang), math.sin(ang))
                    pi_ = [d[0] * x + d[1] * y for x, y in Vm[i]]; pj = [d[0] * x + d[1] * y for x, y in Vm[j]]
                    best = max(best, min(pj) - max(pi_))
            worst = max(worst, -best)
    return worst
