"""Exact checker for the support obstructions (Theorems 4-6 of DERIVATION.tex).

All decisions use fractions.Fraction.  Input common_tilt_rows.json is produced
by discovery_capacity.py (floats + rationalisation, discovery only); every
number used here is re-derived and re-verified exactly.

 O1  3x3 grid, cell 17/12, L = 17/4 <= V: hosts a unit square of ANY angle.
 O2a 4x4 grid, cell V/4: hosts every angle with |tan(fold/2)| <= 47/500.
 O2b columns/rows (17/12, s, s, s), s = (V-17/12)/3: one universal cell and
     15 cells hosting every angle with |tan(fold/2)| <= T_S (below).
 O3  common-tilt robust rows: for each of 90 intervals I_k covering
     t = tan(theta/2) in [0, 41422/100000] (which contains [0, sqrt2-1]),
     m_k explicit rational centres such that unit squares with ANY tilts in
     I_k placed at distinct centres are interior-disjoint and inside [0,V]^2.

Also runs exact randomised spot checks (redundant with the proofs).

Replay:  python check_obstruction.py
Expected final lines:
  O3 min robust capacity over the cover = 14
  OBSTRUCTION CHECK PASS
"""
import json, random
from fractions import Fraction as Fr
import exact_core as X
from exact_core import V, pyth, width, satisfied_branches, contained, vertices, interiors_intersect

rng = random.Random(1717)
FAIL = []


def req(cond, msg):
    if not cond:
        FAIL.append(msg)
        print("FAIL:", msg)


def rand_t(lo, hi, den=10**5):
    a, b = Fr(lo), Fr(hi)
    return a + (b - a) * Fr(rng.randint(0, den), den)


def plus90(t):
    return (t + 1) / (1 - t)


def spot_check_cells(centres, L, t_lo, t_hi, trials, n_sq=17, label=""):
    """Random colourings of 17 squares into len(centres) classes; each class
    stacked at its centre with random tilts in [t_lo,t_hi] (random 90-degree
    representative).  All inter-class pairs must be interior-disjoint (both
    by the branch test and by exact clipping on a subsample)."""
    k = len(centres)
    for tr in range(trials):
        col = [rng.randrange(k) for _ in range(n_sq)]
        ts = []
        for _ in range(n_sq):
            t = rand_t(t_lo, t_hi)
            if rng.random() < 0.3 and t != 1:
                t = plus90(t)  # same square, other representative
            ts.append(t)
        cs = [pyth(t) for t in ts]
        for i in range(n_sq):
            req(contained(centres[col[i]], cs[i][0], cs[i][1], L), "%s containment" % label)
            for j in range(i + 1, n_sq):
                if col[i] == col[j]:
                    continue
                ok = bool(satisfied_branches(centres[col[i]], *cs[i], centres[col[j]], *cs[j]))
                req(ok, "%s branch missing" % label)
                if tr < 3:
                    req(not interiors_intersect(vertices(centres[col[i]], *cs[i]),
                                                vertices(centres[col[j]], *cs[j])),
                        "%s clip overlap" % label)


def w_of_t(t):
    c, s = pyth(t)
    return width(c, s)


def O1():
    h = Fr(17, 12)
    req(h * h > 2, "O1 (17/12)^2 > 2")
    req(3 * h == Fr(17, 4) and Fr(17, 4) <= V, "O1 17/4 <= V")
    # w(theta)^2 = 1 + |sin 2 theta| <= 2 is analytic; exact sample check:
    for _ in range(2000):
        t = Fr(rng.randint(-10**6, 10**6), 10**6)
        req(w_of_t(t) <= h, "O1 w <= 17/12")
    centres = [(h / 2 + h * a, h / 2 + h * b) for a in range(3) for b in range(3)]
    spot_check_cells(centres, Fr(17, 4), -1, 1, 60, label="O1")
    print("O1 universal 3x3 grid (cell 17/12, L=17/4): verified")


def smallest_threshold(bound):
    """Largest rational t = p/10^5 in [0, 1/2] with w(t) <= bound (w increasing on [0, sqrt2-1])."""
    lo, hi = 0, 50000
    req(w_of_t(Fr(0)) <= bound, "threshold base")
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if w_of_t(Fr(mid, 10**5)) <= bound:
            lo = mid
        else:
            hi = mid - 1
    return Fr(lo, 10**5)


def O2():
    c4 = V / 4
    t16 = Fr(47, 500)
    req(w_of_t(t16) <= c4, "O2a w(47/500) <= V/4")
    req(t16 < Fr(41421, 100000), "O2a t16 < sqrt2-1 (monotone range)")
    centres = [(c4 / 2 + c4 * a, c4 / 2 + c4 * b) for a in range(4) for b in range(4)]
    spot_check_cells(centres, V, -t16, t16, 40, label="O2a")
    print("O2a 4x4 grid (cell V/4): hosts |t| <= 47/500, fold tilt <= 2*atan(47/500) ~ 10.74 deg: verified")
    B = Fr(17, 12)
    s = (V - B) / 3
    ts = smallest_threshold(s)
    req(w_of_t(ts) <= s and ts < Fr(41421, 100000), "O2b threshold")
    cuts = [Fr(0), B, B + s, B + 2 * s, B + 3 * s]
    req(cuts[-1] == V, "O2b widths sum to V")
    mids = [(cuts[a] + cuts[a + 1]) / 2 for a in range(4)]
    big = (mids[0], mids[0])
    small = [(mids[a], mids[b]) for a in range(4) for b in range(4) if (a, b) != (0, 0)]
    # the big cell hosts any angle (17/12 >= sqrt 2); small cells host |t|<=ts:
    for _ in range(300):
        t = Fr(rng.randint(-10**6, 10**6), 10**6)
        c_, s_ = pyth(t)
        req(width(c_, s_) <= B, "O2b big cell")
    spot_check_cells(small, V, -ts, ts, 30, n_sq=16, label="O2b-small")
    # one universal square in the big cell against small-cell squares
    for _ in range(200):
        t = Fr(rng.randint(-10**6, 10**6), 10**6)
        cb, sb = pyth(t)
        for c in small:
            tt = rand_t(-ts, ts)
            cc, ss = pyth(tt)
            req(bool(satisfied_branches(big, cb, sb, c, cc, ss)), "O2b big-small")
    print("O2b grid (17/12, s, s, s): one universal cell + 15 cells hosting |t| <= %s (fold <= %.4f deg): verified"
          % (ts, 2 * __import__("math").degrees(__import__("math").atan(float(ts)))))
    return ts


def chord(q, W, cL, sL):
    """Exact s-range with s*e1+q*e2 in [W/2, V-W/2]^2 (cL > 0, sL >= 0)."""
    lo_b, hi_b = W / 2, V - W / 2
    # x = s cL - q sL in [lo_b, hi_b]
    lo = (lo_b + q * sL) / cL
    hi = (hi_b + q * sL) / cL
    if sL > 0:
        lo2 = (lo_b - q * cL) / sL
        hi2 = (hi_b - q * cL) / sL
        lo, hi = max(lo, lo2), min(hi, hi2)
    else:
        if not (lo_b <= q * cL <= hi_b):
            return None
    return (lo, hi) if lo <= hi else None


def O3():
    d = json.load(open("common_tilt_rows.json"))
    req(Fr(d["V"]) == V, "O3 V")
    tmax = Fr(d["t_max"])
    req((1 + tmax) ** 2 >= 2, "O3 t_max >= sqrt2 - 1")
    req(tmax <= 1, "O3 t_max <= 1")
    ivs = d["intervals"]
    prev = Fr(0)
    counts, table = [], []
    for iv in ivs:
        ta, tb, tL = Fr(iv["t_a"]), Fr(iv["t_b"]), Fr(iv["t_L"])
        req(ta == prev and ta < tb, "O3 contiguous cover")
        prev = tb
        C, S = X.cs_interval(ta, tb)
        W = C.hi + S.hi                      # c, s >= 0 on t in [0,1]
        cL, sL = pyth(tL)
        req(cL * cL + sL * sL == 1 and cL > 0 and sL >= 0, "O3 lattice direction")
        cosD = C * cL + S * sL
        sinD = S * cL - C * sL
        sig = max(abs(cosD.lo), abs(cosD.hi)) + max(abs(sinD.lo), abs(sinD.hi))
        req(sig >= 1, "O3 sigma >= 1")
        e1, e2 = (cL, sL), (-sL, cL)
        qs = [Fr(q) for q in iv["rows_q"]]
        pts = []
        for r, q in enumerate(qs):
            if r:
                req(q - qs[r - 1] >= sig, "O3 row gap >= sigma")
            ch = chord(q, W, cL, sL)
            if ch is None:
                continue
            lo, hi = ch
            n = int((hi - lo) / sig) + 1          # floor for nonnegative Fractions
            for jj in range(n):
                s_ = lo + jj * sig
                p = (s_ * e1[0] + q * e2[0], s_ * e1[1] + q * e2[1])
                req(W / 2 <= p[0] <= V - W / 2 and W / 2 <= p[1] <= V - W / 2,
                    "O3 centre in [W/2, V-W/2]^2")
                pts.append((p, s_, r))
        # pairwise robust separation: same row -> |ds| >= sig along e1; different rows -> |dq| >= sig along e2
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                (pa, sa, ra), (pb, sb, rb) = pts[a], pts[b]
                if ra == rb:
                    req(abs(X.dot(e1, (pb[0] - pa[0], pb[1] - pa[1]))) >= sig, "O3 in-row sep")
                else:
                    req(abs(X.dot(e2, (pb[0] - pa[0], pb[1] - pa[1]))) >= sig, "O3 cross-row sep")
        # exact spot check with random tilts from I_k at every centre
        for tr in range(2):
            cs = [pyth(rand_t(ta, tb)) for _ in pts]
            for a in range(len(pts)):
                req(contained(pts[a][0], *cs[a], V), "O3 spot containment")
                for b in range(a + 1, len(pts)):
                    req(bool(satisfied_branches(pts[a][0], *cs[a], pts[b][0], *cs[b])), "O3 spot branch")
        counts.append(len(pts))
        table.append((str(ta), str(tb), len(pts)))
    req(prev == tmax, "O3 cover reaches t_max")
    print("O3 common-tilt robust rows: %d intervals, counts histogram %s"
          % (len(counts), {c: counts.count(c) for c in sorted(set(counts))}))
    print("O3 min robust capacity over the cover =", min(counts))
    return table, min(counts)


def main():
    O1()
    ts = O2()
    table, mn = O3()
    out = {"V": str(V), "O1": {"cell": "17/12", "L": "17/4", "capacity": 9},
           "O2a": {"cell": "V/4", "t_bound": "47/500", "capacity": 16},
           "O2b": {"cells": "17/12,s,s,s with s=(V-17/12)/3", "t_small": str(ts),
                   "capacity": "1 universal + 15 small"},
           "O3": {"intervals": [{"t_a": a, "t_b": b, "capacity": c} for (a, b, c) in table],
                  "min_capacity": mn},
           "status": "PASS" if not FAIL else "FAIL"}
    json.dump(out, open("obstruction_certificate.json", "w"), indent=1)
    print("OBSTRUCTION CHECK", "PASS" if not FAIL else "FAIL (%d)" % len(FAIL))


if __name__ == "__main__":
    main()
