"""Exact uniform radii and per-square allowance table for the handover test (task A3a, part 3).

Reference point: E1 scaled to side T, c_i = T a_i / U (per coordinate a = a_ix or a_iy).
For X = c + d and L in [L_min, U]:  e(X, L) = X L/T + (U-L)/2 - a = d L/T + kappa(L),
    kappa(L) = (U - L)(U/2 - a)/U   (kappa(U) = 0).
A coordinate interval [c - m, c + p] passes the position test iff (e affine in X and in L)
    p <= rho_plus  = min_{L in {L_min, U}} (r - kappa(L)) T/L,
    m <= rho_minus = min_{L in {L_min, U}} (r + kappa(L)) T/L.
Uniform radius rho_unif(r) = min over the 26 core coordinates of min(rho_plus, rho_minus).
Angles: chain slice FULL[k0:k1] passes (g = id) iff sign as E1 and k0 >= K0 = ceil(6000 tan((|psi|-r)/2)),
    k1 <= K1 = floor(6000 tan((|psi|+r)/2)); axis squares: k1 <= floor(6000 tan(r/2)), any signs.
PATH A: arb (400 bits).  PATH B: Fraction intervals.  Exit 0 iff both agree (enclosures overlap, integer
windows identical) and the printed 6-digit values are rounded down below both lower bounds.
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1b
from e1b import iadd, isub, iscal, imul, idiv, tan_lower, tan_upper

T = Fr(4675530093604551, 10 ** 15)
LMIN = Fr(466001, 100000)
RS = (Fr(3, 100), Fr(17, 500))
CORE = e1b.CORE


def floor_dec(v, d=6):
    """exact rational v rounded down to d decimals (returned as Fraction)."""
    return Fr(math.floor(Fr(v) * 10 ** d), 10 ** d)


def path_a():
    from flint import arb, fmpq, ctx
    from e1a import E1A
    A = E1A()
    Tq = arb(fmpq(4675530093604551, 10 ** 15))
    Lm = arb(fmpq(466001, 100000))
    U = A.U
    out = {}
    for r in RS:
        rA = arb(fmpq(r.numerator, r.denominator))
        tab = {}
        unif = None
        for i in CORE:
            x, y, th = A.pose(i)
            row = {}
            for nm, a in (('x', x), ('y', y)):
                kap = (U - Lm) * (U / 2 - a) / U
                p1, p2 = rA * Tq / U, (rA - kap) * Tq / Lm
                m1, m2 = rA * Tq / U, (rA + kap) * Tq / Lm
                pplus = p1 if p1 < p2 else p2
                pminus = m1 if m1 < m2 else m2
                assert (p1 < p2 or p2 < p1) and (m1 < m2 or m2 < m1)
                row[nm] = dict(a=float(a.mid()), c=float((Tq * a / U).mid()), kappa_Lmin=float(kap.mid()),
                               rho_plus=pplus, rho_minus=pminus)
                for v in (pplus, pminus):
                    if unif is None or v < unif:
                        unif = v
            hp = arb.pi() / 2
            k = round(float((th / hp).mid()))
            psi = th - k * hp
            if A.red(A.sq[i]['s']) == 0:
                K0, K1, sg = 0, int(float((6000 * (rA / 2).tan()).floor().mid())), 'any'
                assert not (6000 * (rA / 2).tan()).contains(K1)
            else:
                ap = abs(psi)
                lo, hi = 6000 * ((ap - rA) / 2).tan(), 6000 * ((ap + rA) / 2).tan()
                K0 = int(float(lo.ceil().mid()))
                K1 = int(float(hi.floor().mid()))
                assert lo.ceil().rad() == 0 and hi.floor().rad() == 0
                sg = '+1' if psi > 0 else '-1'
            row['psi_deg'] = float((psi * 180 / arb.pi()).mid())
            row['chain'] = dict(K0=K0, K1=K1, sign=sg)
            tab[i] = row
        out[str(r)] = dict(table=tab, unif=unif)
    return out


def path_b():
    B = e1b.E1B()
    U = B.U
    ta, tb = B.t
    tauB = ((1 - tb) / (1 + tb), (1 - ta) / (1 + ta))
    w = B.enc(B.K['w'])
    out = {}
    for r in RS:
        rho = (tan_lower(r / 2), tan_upper(r / 2))
        tab = {}
        unif = None
        for i in CORE:
            s = B.sq[i]
            row = {}
            for nm in ('x', 'y'):
                a = B.enc(s[nm])
                kap = idiv(imul((U[0] - LMIN, U[1] - LMIN), isub(iscal(U, Fr(1, 2)), a)), U)
                p1 = idiv((r * T, r * T), U)
                p2 = iscal(isub((r, r), kap), T / LMIN)
                m2 = iscal(iadd((r, r), kap), T / LMIN)
                pplus = p1 if p1[1] < p2[0] else (p2 if p2[1] < p1[0] else None)
                pminus = p1 if p1[1] < m2[0] else (m2 if m2[1] < p1[0] else None)
                assert pplus is not None and pminus is not None
                row[nm] = dict(rho_plus=pplus, rho_minus=pminus)
                for v in (pplus, pminus):
                    if unif is None or v[0] < unif[0]:
                        unif = v
            if e1b.kiszero(s['s']):
                K1lo, K1hi = math.floor(6000 * rho[0]), math.floor(6000 * rho[1])
                assert K1lo == K1hi
                row['chain'] = dict(K0=0, K1=K1lo, sign='any')
            else:
                tau, sg = (tauB, '-1') if s['c'] == B.K['c'] else (w, '+1')
                lo_int = ((tau[0] - rho[1]) / (1 + tau[0] * rho[1]), (tau[1] - rho[0]) / (1 + tau[1] * rho[0]))
                hi_int = ((tau[0] + rho[0]) / (1 - tau[0] * rho[0]), (tau[1] + rho[1]) / (1 - tau[1] * rho[1]))
                K0 = (math.ceil(6000 * lo_int[0]), math.ceil(6000 * lo_int[1]))
                K1 = (math.floor(6000 * hi_int[0]), math.floor(6000 * hi_int[1]))
                assert K0[0] == K0[1] and K1[0] == K1[1]
                row['chain'] = dict(K0=K0[0], K1=K1[0], sign=sg)
            tab[i] = row
        out[str(r)] = dict(table=tab, unif=unif)
    return out


def main():
    from flint import arb, fmpq
    pa, pb = path_a(), path_b()
    ok = True
    res = {}
    for r in RS:
        key = str(r)
        ta, tb = pa[key]['table'], pb[key]['table']
        rows = {}
        for i in CORE:
            row = dict(psi_deg=round(ta[i]['psi_deg'], 6), chain=ta[i]['chain'])
            if ta[i]['chain'] != tb[i]['chain']:
                ok = False
            for nm in ('x', 'y'):
                for side in ('rho_plus', 'rho_minus'):
                    va, vb = ta[i][nm][side], tb[i][nm][side]
                    # overlap of arb ball and rational interval
                    blo, bhi = arb(fmpq(vb[0].numerator, vb[0].denominator)), arb(fmpq(vb[1].numerator, vb[1].denominator))
                    if not (va.upper() >= blo and va.lower() <= bhi):
                        ok = False
                    fl = floor_dec(vb[0])
                    if not (fl <= vb[0] and arb(fmpq(fl.numerator, fl.denominator)) <= va.lower()):
                        ok = False
                    row['%s_%s' % (nm, side)] = float(fl)
                row['%s_E1' % nm] = round(ta[i][nm]['a'], 9)
                row['%s_c' % nm] = round(ta[i][nm]['c'], 9)
                row['%s_kappa_Lmin' % nm] = ta[i][nm]['kappa_Lmin']
            rows[i] = row
        ua, ub = pa[key]['unif'], pb[key]['unif']
        blo = arb(fmpq(ub[0].numerator, ub[0].denominator))
        if not (ua.upper() >= blo):
            ok = False
        res[key] = dict(rho_unif_float=float(ua.mid()), rho_unif_floor8=float(floor_dec(ub[0], 8)),
                        rho_unif_floor12=str(floor_dec(ub[0], 12)),
                        rho_unif_B=[str(float(ub[0])), str(float(ub[1]))],
                        schnittstelle_value={'3/100': 0.02389, '17/500': 0.02789}[key],
                        rows=rows)
    json.dump(res, open(os.path.join(HERE, '..', 'logs', 'allowance.json'), 'w'), indent=1, default=str)
    for key, v in res.items():
        print('r =', key, 'rho_unif =', v['rho_unif_float'], 'floor8', v['rho_unif_floor8'], 'B enclosure', v['rho_unif_B'])
    print('ALLOWANCE', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__' and not (len(sys.argv) > 1 and sys.argv[1] == '--regions'):
    sys.exit(main())


def target_regions(dec=6):
    """exact target rectangles [c - rho_minus, c + rho_plus] per core coordinate (path B enclosures),
    rounded INWARD to `dec` decimals (exact rationals); chain windows as in path_b()."""
    B = e1b.E1B()
    U = B.U
    pb = path_b()
    out = {}
    for r in RS:
        tab = pb[str(r)]['table']
        rows = {}
        for i in CORE:
            s = B.sq[i]
            row = {}
            for nm in ('x', 'y'):
                a = B.enc(s[nm])
                c = (T * a[0] / U[1], T * a[1] / U[0])
                rm, rp = tab[i][nm]['rho_minus'], tab[i][nm]['rho_plus']
                lo_hi = c[1] - rm[0]                     # upper end of the enclosure of c - rho_minus
                hi_lo = c[0] + rp[0]                     # lower end of the enclosure of c + rho_plus
                lo = Fr(math.ceil(lo_hi * 10 ** dec), 10 ** dec)
                hi = Fr(math.floor(hi_lo * 10 ** dec), 10 ** dec)
                row[nm] = [str(lo), str(hi)]
            row['chain'] = tab[i]['chain']
            rows[str(i)] = row
        out[str(r)] = rows
    return out


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--regions':
    reg = target_regions()
    json.dump(reg, open(os.path.join(HERE, '..', 'logs', 'target_regions.json'), 'w'), indent=1)
    lines = ['| i | x-region r=3/100 | y-region r=3/100 | x-region r=17/500 | y-region r=17/500 | chain k-window (3/100; 17/500), sign |',
             '|---|---|---|---|---|---|']
    for i in CORE:
        a, b = reg['3/100'][str(i)], reg['17/500'][str(i)]
        f = lambda v: '[%.6f, %.6f]' % (float(Fr(v[0])), float(Fr(v[1])))
        lines.append('| %d | %s | %s | %s | %s | [%d,%d]; [%d,%d], %s |' % (
            i, f(a['x']), f(a['y']), f(b['x']), f(b['y']), a['chain']['K0'], a['chain']['K1'], b['chain']['K0'],
            b['chain']['K1'], a['chain']['sign']))
    open(os.path.join(HERE, '..', 'logs', 'target_regions.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
