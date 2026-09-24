"""sa_s2.py -- si20-closure-audit (own code): exact tests of Lemma S2 (T square versus FULL A square,
12 options, K = (1 + W)/2).  The proof is in REPORT.txt section 2; these are controls, not the proof.

Part A  wt-bound test: for rational tilt boxes [m0,m1] in [1/128, 41422/100000], rational m in the box and
        rational A rotations tau = 2 atan r, |r| <= 1/128 (so |tau| < 1/64), check exactly
        wt(sigma t - tau) = |cos| + |sin| >= W(m0, m1)  (both signs).
Part B  exact contact test: T at rational half-angle m (both signs), A at rational rotation; the A centre
        is placed EXACTLY on the boundary of the Minkowski octagon T0 + A0 along rational unit directions
        (contact, disjoint interiors); the 12-option disjunction must hold (max slack >= 0).  Also the
        box version: K from a box containing m.  Non-vacuity: at 0.99 of the contact distance the
        interiors overlap (checked by SAT) and we count how often all 12 options fail.
Part C  domain ends: m = 1/128 and m = 41422/100000 (beyond 45 deg, harmless over-coverage) and
        m = sqrt2-1 neighbours.
Prints SA S2 PASS or raises.  Deterministic (fixed seed)."""
import json, os, random, sys
from fractions import Fraction as Q
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sa_geom import (cm, am, wm, W_s2, s2_options, square_frame, halfwidth, interiors_disjoint,
                     EPS, MMIN, MMAX)

rng = random.Random(20260924)


def rq(lo, hi, den=10 ** 6):
    lo, hi = Q(lo), Q(hi)
    k = rng.randint(0, den)
    return lo + (hi - lo) * Q(k, den)


def pyth_unit(p, q):
    n = p * p + q * q
    return (Q(p * p - q * q, n), Q(2 * p * q, n))


def rot_from_r(r):
    return (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)


def wt_rel(c, a, sg, ct, st):
    """wt of relative angle sigma t - tau with cos/sin exact."""
    C1, S1 = c, sg * a
    ca = C1 * ct + S1 * st
    sa = S1 * ct - C1 * st
    return abs(ca) + abs(sa)


def partA(n=4000):
    worst = None
    for it in range(n):
        m0 = rq(MMIN, MMAX)
        wdt = Q(rng.choice([1, 2, 4, 8, 64, 1024]), 1024) * Q(1, 8)
        m1 = min(MMAX, m0 + wdt)
        if it % 7 == 0:
            m0, m1 = MMIN, MMIN + wdt
        m = m0 + (m1 - m0) * Q(rng.randint(0, 1000), 1000)
        r = Q(rng.randint(-1000, 1000), 1000) * Q(1, 128)
        ct, st = rot_from_r(r)
        c, a = cm(m), am(m)
        W = W_s2(m0, m1)
        for sg in (1, -1):
            val = wt_rel(c, a, sg, ct, st) - W
            assert val >= 0, ("S2 wt bound violated", m0, m1, m, r, sg)
            if worst is None or val < worst[0]:
                worst = (val, str(m0), str(m1), str(m), str(r), sg)
    return worst


def contact_lambda(fT, fA, n):
    """exact exit parameter of the ray lambda*n from the octagon T0 + A0 (centred squares)."""
    best = None
    for ne in (fT[0], fT[1], fA[0], fA[1]):
        for sgn in (1, -1):
            e = (sgn * ne[0], sgn * ne[1])
            dot = n[0] * e[0] + n[1] * e[1]
            if dot > 0:
                h = halfwidth(fT, e) + halfwidth(fA, e)
                lam = h / dot
                if best is None or lam < best:
                    best = lam
    return best


def partB(n=3000):
    minslack, minslack_box, fails_overlap, tested_overlap = None, None, 0, 0
    for it in range(n):
        if it % 10 == 0:
            m = MMIN
        elif it % 10 == 1:
            m = MMAX
        else:
            m = rq(MMIN, MMAX)
        c, a = cm(m), am(m)
        sg = 1 if it % 2 == 0 else -1
        r = Q(rng.randint(-1000, 1000), 1000) * Q(1, 128)
        if it % 5 == 0:
            r = Q(1, 128) * (1 if it % 4 == 0 else -1)          # extreme rational A rotations
        ct, st = rot_from_r(r)
        fT = ((c, sg * a), (-sg * a, c))
        fA = ((ct, st), (-st, ct))
        p, q = rng.randint(-60, 60), rng.randint(-60, 60)
        if p == 0 and q == 0:
            p = 1
        nvec = pyth_unit(p, q)
        lam = contact_lambda(fT, fA, nvec)
        z = (Q(0), Q(0))
        C = (lam * nvec[0], lam * nvec[1])
        assert interiors_disjoint(z, fT, C, fA)                        # touching, disjoint interiors
        opts = s2_options(c, a, sg, z, C)                                # degenerate box at m
        mx = max(opts.values())
        assert mx >= 0, ("S2 disjunction fails at contact", str(m), sg, str(r), p, q)
        minslack = mx if minslack is None else min(minslack, mx)
        # box version: a box of width 1/256 containing m (clipped to [0, MMAX])
        b0 = max(Q(0), m - Q(1, 512)); b1 = min(MMAX, m + Q(1, 512))
        optsb = s2_options(c, a, sg, z, C, b0, b1)
        mxb = max(optsb.values())
        assert mxb >= 0, ("S2 (box K) fails at contact", str(m), sg)
        minslack_box = mxb if minslack_box is None else min(minslack_box, mxb)
        # non-vacuity: overlap at 0.99 lambda
        C2 = (Q(99, 100) * C[0], Q(99, 100) * C[1])
        assert not interiors_disjoint(z, fT, C2, fA)
        tested_overlap += 1
        if max(s2_options(c, a, sg, z, C2).values()) < 0:
            fails_overlap += 1
    return minslack, minslack_box, fails_overlap, tested_overlap


def partC():
    rows = []
    for m in (MMIN, Q(41421, 100000), Q(41422, 100000), Q(1, 64), Q(2, 5)):
        rows.append((str(m), float(W_s2(m, m)), float(wm(m))))
        # the bound never exceeds the true minimum at tau' = 0 : W <= w  (sanity)
        assert W_s2(m, m) <= wm(m)
    # at m = 1/128 the relative angle can be marginally negative; W still <= 1 + tiny
    return rows


def main():
    wA = partA()
    ms, msb, fo, to = partB()
    rc = partC()
    res = {"partA_min_wt_minus_W": [float(wA[0])] + list(wA[1:]),
           "partB_min_best_slack_point_K": float(ms), "partB_min_best_slack_box_K": float(msb),
           "partB_overlap_all12_fail": fo, "partB_overlap_tested": to, "partC": rc}
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "sa_s2.json"), "w"), indent=1)
    print("Part A: 8000 exact wt checks, min wt - W = %.3e" % float(wA[0]))
    print("Part B: 3000 exact contacts, min best slack %.3e (point K), %.3e (box K);" % (float(ms), float(msb)),
          "overlap at 0.99 contact: all 12 options fail in %d of %d" % (fo, to))
    print("Part C:", rc)
    assert fo > 0, "non-vacuity: overlapping pairs should sometimes violate all options"
    print("SA S2 PASS")


if __name__ == "__main__":
    main()
