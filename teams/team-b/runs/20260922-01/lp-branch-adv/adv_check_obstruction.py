"""Items 2-3: independent exact checks of the hosting families O1, O2a, O2b, O3
of lp-branch/DERIVATION.tex, plus an exact counterexample to one proof step
of Theorem 'hosting obstruction' as written (squares outside G_S at P_1).

O3 is re-verified with an EXACT (not interval) bound on
  sigma_k = max_{phi in J_k} w(phi - phi_L):
for |D| <= pi/4, w(D) = cos|D| + sin|D| is increasing in |D|, and
D = phi - phi_L runs monotonically over [D_a, D_b] with D_a <= 0 <= D_b, so the
max is max(w(D_a), w(D_b)), both rational (cos, sin of differences of
rational-t angles are rational).  W_k = max_{J_k} w(phi) is w(t_b) exactly when
t_b <= sqrt2-1 (w increasing in t there: dw/dt = -2(t^2+2t-1)/(1+t^2)^2), and
the rational 14143/10000 >= sqrt2 otherwise.  Centres are regenerated here from
the producer's row offsets rows_q (treated as untrusted data), and every
condition is re-checked pairwise.

Replay:  python adv_check_obstruction.py
Expected last line:  ADV OBSTRUCTION CHECK PASS
"""
import json, os, random, math
from fractions import Fraction as F
from adv_core import (V, rot_from_t, inside_box, interiors_meet, sat_branches, w_cs, fl)

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(HERE, "..", "lp-branch", "common_tilt_rows.json")
CERT = os.path.join(HERE, "..", "lp-branch", "obstruction_certificate.json")
rng = random.Random(4242)
BAD = []


def req(c, m):
    if not c:
        BAD.append(m)
        if len(BAD) < 8:
            print("FAIL:", m)


def wt(t):
    c, s = rot_from_t(t)
    return w_cs(c, s)


def rand_in(a, b, den=10**4):
    r = rng.random()
    if r < 0.2:
        return F(a)
    if r < 0.4:
        return F(b)
    return F(a) + (F(b) - F(a)) * F(rng.randint(0, den), den)


def pairwise_disjoint(centres, tilts, clip=True):
    """exact: all pairs interior-disjoint (SAT test; clipping too if clip)."""
    n = len(centres)
    cs = [rot_from_t(t) for t in tilts]
    for i in range(n):
        for j in range(i + 1, n):
            ok = bool(sat_branches(centres[i], cs[i][0], cs[i][1], centres[j], cs[j][0], cs[j][1]))
            if clip:
                ok2 = not interiors_meet(centres[i], cs[i][0], cs[i][1], centres[j], cs[j][0], cs[j][1])
                req(ok == ok2, "SAT/clip disagreement")
            if not ok:
                return False
    return True


def check_O1():
    h = F(17, 12)
    req(h * h > 2, "O1 (17/12)^2 > 2")
    req(3 * h == F(17, 4) and F(17, 4) <= V, "O1 17/4 <= V")
    # every angle: w^2 = 1 + 2|cs| <= 2 < h^2, so the w x w bounding box of the
    # square fits the h x h cell (analytic; exact spot checks below)
    centres = [(h / 2 + h * i, h / 2 + h * j) for i in range(3) for j in range(3)]
    for trial in range(40):
        tilts = [rand_in(-1, 1) for _ in centres]
        # worst case near 45 deg too
        if trial % 4 == 0:
            tilts = [F(41421, 100000) * rng.choice([1, -1]) for _ in centres]
        for p, t in zip(centres, tilts):
            c, s = rot_from_t(t)
            req(inside_box(p, c, s, F(17, 4)), "O1 containment in [0,17/4]^2")
            # inside own cell
            ci = (p[0] - h / 2, p[1] - h / 2)
            req(all(ci[0] <= x <= ci[0] + h and ci[1] <= y <= ci[1] + h
                    for (x, y) in __import__("adv_core").square_vertices(p, c, s)), "O1 in cell")
        req(pairwise_disjoint(centres, tilts, clip=(trial < 5)), "O1 disjoint")
    print("O1: 3x3 grid, cell 17/12, L = 17/4 <= V: (17/12)^2 = 289/144 > 2 >= w^2; spot checks PASS")


def check_O2():
    c4 = V / 4
    t16 = F(47, 500)
    req(t16 * t16 + 2 * t16 - 1 < 0, "O2a in monotone range")
    req(wt(t16) <= c4, "O2a w(47/500) <= V/4")
    print("O2a: w(47/500) = %s <= V/4 = %s (slack %.3e); w(0.09401) <= V/4? %s"
          % (wt(t16), c4, fl(c4 - wt(t16)), wt(F(9401, 100000)) <= c4))
    cen = [(c4 / 2 + c4 * i, c4 / 2 + c4 * j) for i in range(4) for j in range(4)]
    for trial in range(15):
        tilts = [rand_in(-t16, t16) for _ in cen]
        for p, t in zip(cen, tilts):
            c, s = rot_from_t(t)
            req(inside_box(p, c, s, V), "O2a containment")
        req(pairwise_disjoint(cen, tilts, clip=(trial < 3)), "O2a disjoint")
    B = F(17, 12)
    s = (V - B) / 3
    ts = F(4529, 100000)
    req(ts * ts + 2 * ts - 1 < 0, "O2b monotone range")
    req(wt(ts) <= s, "O2b w(4529/100000) <= s")
    print("O2b: s = (V-17/12)/3 = %s; w(4529/100000) <= s: %s; w(4530/100000) <= s: %s"
          % (s, wt(ts) <= s, wt(F(4530, 100000)) <= s))
    cuts = [F(0), B, B + s, B + 2 * s, B + 3 * s]
    req(cuts[-1] == V, "O2b sum")
    mids = [(cuts[k] + cuts[k + 1]) / 2 for k in range(4)]
    cen = [(mids[i], mids[j]) for i in range(4) for j in range(4)]
    for trial in range(15):
        tilts = [rand_in(-ts, ts) for _ in cen]
        tilts[0] = rand_in(-1, 1)  # the universal cell (0,0)
        if trial % 3 == 0:
            tilts[0] = F(41421, 100000)
        for p, t in zip(cen, tilts):
            c, s_ = rot_from_t(t)
            req(inside_box(p, c, s_, V), "O2b containment")
        req(pairwise_disjoint(cen, tilts, clip=(trial < 3)), "O2b disjoint")
    print("O2a/O2b spot checks PASS")


def exact_sigma(ta, tb, tL):
    """max_{t in [ta,tb]} w(phi(t) - phi_L), exact (see module docstring)."""
    cL, sL = rot_from_t(tL)
    vals = []
    for (t, side) in ((ta, -1), (tb, 1)):
        c, s = rot_from_t(t)
        cD = c * cL + s * sL
        sD = s * cL - c * sL
        req(cD > 0 and cD >= abs(sD), "|D| <= pi/4")
        req(side * sD >= 0, "D_a <= 0 <= D_b")
        vals.append(cD + abs(sD))
    return max(vals)


def interval_sigma(ta, tb, tL):
    """The producer's interval enclosure, recomputed here (t >= 0)."""
    ca, sa = rot_from_t(ta)
    cb, sb = rot_from_t(tb)
    cL, sL = rot_from_t(tL)
    cos_lo, cos_hi = cb * cL + sa * sL, ca * cL + sb * sL
    sin_lo, sin_hi = sa * cL - ca * sL, sb * cL - cb * sL
    return max(abs(cos_lo), abs(cos_hi)) + max(abs(sin_lo), abs(sin_hi))


def s_range(q, W, cL, sL):
    """s with s*e1 + q*e2 in [W/2, V-W/2]^2, e1=(cL,sL), e2=(-sL,cL), cL>0, sL>=0."""
    lo_b, hi_b = W / 2, V - W / 2
    lo, hi = (lo_b + q * sL) / cL, (hi_b + q * sL) / cL          # x = s cL - q sL
    if sL > 0:
        lo, hi = max(lo, (lo_b - q * cL) / sL), min(hi, (hi_b - q * cL) / sL)  # y = s sL + q cL
    elif not (lo_b <= q * cL <= hi_b):
        return None
    return (lo, hi) if lo <= hi else None


def check_O3():
    d = json.load(open(ROWS))
    req(F(d["V"]) == V, "O3 V")
    tmax = F(d["t_max"])
    req((1 + tmax) ** 2 >= 2 and tmax <= 1, "t_max >= sqrt2-1")
    claimed = [iv["capacity"] for iv in json.load(open(CERT))["O3"]["intervals"]]
    prev = F(0)
    mine, loose = [], []
    SQ2UP = F(14143, 10000)
    req(SQ2UP * SQ2UP >= 2, "14143/10000 >= sqrt2")
    for k, iv in enumerate(d["intervals"]):
        ta, tb, tL = F(iv["t_a"]), F(iv["t_b"]), F(iv["t_L"])
        req(ta == prev and ta < tb and ta <= tL <= tb, "O3 cover / t_L in J_k")
        prev = tb
        sig = exact_sigma(ta, tb, tL)
        sig_int = interval_sigma(ta, tb, tL)
        req(sig_int >= sig, "producer interval sigma is an upper bound")
        W = wt(tb) if tb * tb + 2 * tb - 1 <= 0 else SQ2UP
        cL, sL = rot_from_t(tL)
        req(cL > 0 and sL >= 0 and cL * cL + sL * sL == 1, "lattice dir")
        e1, e2 = (cL, sL), (-sL, cL)
        qs = [F(q) for q in iv["rows_q"]]
        for r in range(1, len(qs)):
            req(qs[r] - qs[r - 1] >= sig_int, "row gap >= producer sigma")
        pts = []
        for q in qs:
            rg = s_range(q, W, cL, sL)
            if rg is None:
                continue
            lo, hi = rg
            m = (hi - lo) // sig          # floor for Fractions
            for j in range(int(m) + 1):
                sv = lo + j * sig
                pts.append((sv * e1[0] + q * e2[0], sv * e1[1] + q * e2[1]))
        # containment margin and pairwise robust separation, checked directly
        for p in pts:
            req(W / 2 <= p[0] <= V - W / 2 and W / 2 <= p[1] <= V - W / 2, "centre in [W/2,V-W/2]^2")
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                sep = max(abs(dx * e1[0] + dy * e1[1]), abs(dx * e2[0] + dy * e2[1]))
                req(sep >= sig, "robust separation")
        mine.append(len(pts))
        # same count with the producer's (looser) sigma for comparison
        cnt = 0
        for q in qs:
            rg = s_range(q, W, cL, sL)
            if rg is not None:
                cnt += int((rg[1] - rg[0]) // sig_int) + 1
        loose.append(cnt)
        # exact spot checks with real squares (tilts in J_k, endpoints included),
        # and the reflected arrangement (x -> V - x, tilts in -J_k)
        if k % 6 == 0 or k == len(d["intervals"]) - 1:
            tilts = [rand_in(ta, tb) for _ in pts]
            for p, t in zip(pts, tilts):
                c, s = rot_from_t(t)
                req(inside_box(p, c, s, V), "O3 spot containment")
            req(pairwise_disjoint(pts, tilts, clip=(k % 18 == 0)), "O3 spot disjoint")
            rp = [(V - p[0], p[1]) for p in pts]
            rtilts = [-t for t in tilts]
            for p, t in zip(rp, rtilts):
                c, s = rot_from_t(t)
                req(inside_box(p, c, s, V), "O3 reflected containment")
            req(pairwise_disjoint(rp, rtilts, clip=False), "O3 reflected disjoint")
    req(prev == tmax, "cover reaches t_max")
    req(len(mine) == 90, "90 intervals")
    req(all(m >= c for m, c in zip(mine, claimed)), "own counts >= claimed capacities")
    req(loose == claimed, "producer-sigma counts reproduce claimed capacities")
    hist = {c: mine.count(c) for c in sorted(set(mine))}
    print("O3: 90 intervals cover t in [0, %s] contiguously; (1+t_max)^2 >= 2" % tmax)
    print("O3: counts with exact sigma, histogram %s, min %d" % (hist, min(mine)))
    print("O3: counts with producer interval sigma reproduce claimed capacities: %s (min %d)"
          % (loose == claimed, min(loose)))
    # where do the capacity changes occur (float display of fold tilt)
    ch = []
    for k in range(1, 90):
        if claimed[k] != claimed[k - 1]:
            ch.append((round(2 * math.degrees(math.atan(float(F(d["intervals"][k]["t_a"])))), 3),
                       claimed[k - 1], claimed[k]))
    print("O3: claimed capacity changes at fold tilt (deg, float display):", ch)
    return min(mine)


def proof_gap_counterexample():
    """Theorem host's proof places squares outside G_S at P_1; containment can fail."""
    t = F(2, 5)
    c, s = rot_from_t(t)          # (21/29, 20/29), ~43.6 deg, w = 41/29
    P1 = (V / 8, V / 8)           # O2a cell (0,0)
    fails_O2a = not inside_box(P1, c, s, V)
    d = json.load(open(ROWS))
    iv = d["intervals"][0]
    ta, tb, tL = F(iv["t_a"]), F(iv["t_b"]), F(iv["t_L"])
    W = wt(tb)
    cL, sL = rot_from_t(tL)
    q = F(iv["rows_q"][0])
    lo, hi = s_range(q, W, cL, sL)
    P1b = (lo * cL - q * sL, lo * sL + q * cL)
    fails_O3 = not inside_box(P1b, c, s, V)
    ok_centre = inside_box((V / 2, V / 2), c, s, V)
    print("Proof-step counterexample (Theorem host, 'other squares at P_1'): square with t=2/5 "
          "(w=41/29) at P_1=(V/8,V/8) of O2a contained? %s; at first O3 centre of J_1 contained? %s; "
          "at (V/2,V/2) contained? %s" % (not fails_O2a, not fails_O3, ok_centre))
    req(fails_O2a and fails_O3 and ok_centre, "gap demonstration")


def main():
    check_O1()
    check_O2()
    mn = check_O3()
    proof_gap_counterexample()
    print("ADV OBSTRUCTION CHECK", "PASS" if not BAD else "FAIL (%d)" % len(BAD))


if __name__ == "__main__":
    main()
