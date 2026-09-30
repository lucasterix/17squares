"""EXACT containment check: bnb2 node (classes n=1, side T) -> g10 chain certificate box B0 (identity labelling).
Claim checked: for every L in [L_min, T] and every class i, (L/T)*box_i ⊂ [X_i-rx_i, X_i+rx_i] x [Y_i-ry_i, Y_i+ry_i]
and the class angle set ⊂ phi0_i + [elo_i, ehi_i] (mod pi/2), phi0_i = 2 atan(t_i).
Path A: Fractions + python-flint arb (200 bits).  Path B: integer cross-multiplication + mpmath.iv (256 bits).
Usage: g10_contain_exact.py NODE.json CERT.json [L_min]   (NODE.json = {"classes": [...]}); exit 0 PASS, 1 FAIL, 3 disagree"""
import sys, json, math
from fractions import Fraction as F
T = F(4675530093604551, 10**15); THI = F(20711, 50000)


def tang(k):
    return THI if k >= 2486 else F(k, 6000)


def pieces(c):
    a, b = tang(c['k0']), tang(c['k1'])
    wrap45 = len(c['signs']) == 2 and c['k1'] >= 2486 and c['k0'] > 0
    return [(s, a, b, 1 if (wrap45 and s < 0) else 0) for s in c['signs']]


def pathA(classes, B0, LMIN):
    from flint import arb, ctx
    ctx.prec = 200
    hp = arb.pi() / 2
    ok = []
    for i, c in enumerate(classes):
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        X, Y, rx, ry = F(B0['X'][i]), F(B0['Y'][i]), F(B0['rx'][i]), F(B0['ry'][i])
        pos = (X - rx <= x0 * LMIN / T) and (x1 <= X + rx) and (Y - ry <= y0 * LMIN / T) and (y1 <= Y + ry)
        t = F(B0['t'][i]); phi0 = 2 * (arb(t.numerator) / arb(t.denominator)).atan()
        wlo = phi0 + arb(F(B0['elo'][i]).numerator) / arb(F(B0['elo'][i]).denominator)
        whi = phi0 + arb(F(B0['ehi'][i]).numerator) / arb(F(B0['ehi'][i]).denominator)
        ang = True
        for s, a, b, sh in pieces(c):
            ta = 2 * (arb(a.numerator) / arb(a.denominator)).atan(); tb = 2 * (arb(b.numerator) / arb(b.denominator)).atan()
            lo, hi = (ta, tb) if s > 0 else (-tb, -ta)
            lo, hi = lo + sh * hp, hi + sh * hp
            good = False
            for m in range(-2, 3):
                if (wlo <= lo - m * hp) and (hi - m * hp <= whi):
                    good = True; break
            ang = ang and good
        ok.append(pos and ang)
    return ok


def pathB(classes, B0, LMIN):
    from mpmath import iv, mp
    iv.prec = 256
    hp = iv.pi / 2
    ok = []
    for i, c in enumerate(classes):
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        X, Y, rx, ry = F(B0['X'][i]), F(B0['Y'][i]), F(B0['rx'][i]), F(B0['ry'][i])

        def le(p, q):   # p <= q for Fractions via integers
            return p.numerator * q.denominator <= q.numerator * p.denominator
        pos = le(X - rx, x0 * LMIN / T) and le(x1, X + rx) and le(Y - ry, y0 * LMIN / T) and le(y1, Y + ry)
        t = F(B0['t'][i]); phi0 = 2 * iv.atan2(iv.mpf(t.numerator) / t.denominator, iv.mpf(1))
        el, eh = F(B0['elo'][i]), F(B0['ehi'][i])
        wlo = phi0 + iv.mpf(el.numerator) / el.denominator; whi = phi0 + iv.mpf(eh.numerator) / eh.denominator
        ang = True
        for s, a, b, sh in pieces(c):
            ta = 2 * iv.atan2(iv.mpf(a.numerator) / a.denominator, iv.mpf(1)); tb = 2 * iv.atan2(iv.mpf(b.numerator) / b.denominator, iv.mpf(1))
            lo, hi = (ta, tb) if s > 0 else (-tb, -ta)
            lo, hi = lo + sh * hp, hi + sh * hp
            good = False
            for m in range(-2, 3):
                l2, h2 = lo - m * hp, hi - m * hp
                if wlo.b <= l2.a and h2.b <= whi.a:     # certain: upper(window lo) <= lower(lo), upper(hi) <= lower(window hi)
                    good = True; break
            ang = ang and good
        ok.append(pos and ang)
    return ok


def main():
    node = json.load(open(sys.argv[1])); cert = json.load(open(sys.argv[2]))
    LMIN = F(sys.argv[3]) if len(sys.argv) > 3 else F(466001, 100000)
    cls = node['classes']; B0 = cert['B0']
    assert len(cls) == cert['n'] == len(B0['X']) and all(c['n'] == 1 for c in cls)
    a = pathA(cls, B0, LMIN); b = pathB(cls, B0, LMIN)
    res = dict(pathA=all(a), pathB=all(b), n=len(cls), failA=[i for i, v in enumerate(a) if not v], failB=[i for i, v in enumerate(b) if not v])
    print(json.dumps(res))
    sys.exit(3 if res['pathA'] != res['pathB'] else (0 if res['pathA'] else 1))


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        print(json.dumps(dict(error=repr(e)[:200])))
        sys.exit(2)
