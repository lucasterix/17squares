"""cdc_check.py -- NON-AUTHOR exact checks of consumer-design (Team A run 20260924-16).
Own code (cdc_geom.py); Fractions only; floats only in printed displays.  Does not import producer code.
Reads the nine actual si20 16-square packings as DATA (the same committed files the author and the atc-pilot used).

Sections (each prints PASS/FAIL lines; final line CDC CHECK PASS / FAIL):
 K1 constants, tilt boxes I_7, I_8, typing boxes Z(I) (Lemma TY direction: f decreasing in w, w increasing in m).
 K2 XR rectangles re-derived; 28 for si12 and si20; aspect ratio < 2; reach beyond anchors.
 K3 ACTUAL PACKINGS (counterexample attempt, soundness direction):
    (a) each of the nine files is an actual admissible 16-square packing in [0,V]^2 (exact SAT, containment);
    (b) tokens: Fix core corners (centre - s/2) and |tilt| <= 1/64 (via |m| <= 1/127 < tan(1/128));
    (c) EVERY XR rectangle lies inside its own token square (closed containment) -- the alternative proof of XR
        (R is inside every realisation of the token), tested on actual data;
    (d) every Fix-eroded OCT token inner body lies inside its actual token square;
    (e) inner-obstacle extension test with each T free: obstacles = 14 token inner bodies, 28 XR rectangles, and
        the other T's OCT inner body over a tilt box of width 1/128 and a centre box of half-width 1/200 around
        its actual pose; the actual free T (and its own OCT relaxation z + K(I)) is feasible, i.e. the test does
        NOT refute a box containing an actual packing.
 K4 INNERWIT78 re-verified: tilts, typing rows (own f), [0,V]^2, T0/T1 disjoint, disjoint from all 14 H* boxes,
    overlap of XR rectangles; the four H* extreme poses are Fix-admissible (so H* bounds every Fix inner body).
 K5 inner bounds: H* widths, excess beyond anchors, IB3 empty erosion, exact inner-square identity
    side^2 = (1+mu^2)/(1+mu)^2 = 1/(1+sin Delta), OCT loss, IB5 squeeze identity.
 K6 TE1 replicated independently (fixed tilt = both endpoints of I_8, actual unit square, sign -1): the window
    [21/10, EX-f/2] x [2s+f/2, EY-f/2] has no XR-feasible centre; the full typing box does (non-vacuity).
Usage: /opt/homebrew/bin/python3 cdc_check.py
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

from cdc_geom import (V, S, D, GAM, EX, EY, HALF, H12, H20, Ibox, fr, fcell, sq, rect, disjoint_int, sep_gap,
                      contains, ccw, xr_rects, oct_poly, erode, hp_vertices)

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.dirname(os.path.dirname(HERE))
FILES = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
               glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
OK = True


def chk(c, msg):
    global OK
    print(("PASS " if c else "FAIL ") + msg)
    OK = OK and bool(c)


# ---------------------------------------------------------------- K1
def k1():
    chk(D == Fr(3693, 5000) and GAM == Fr(1689, 2500), "K1 d = 3693/5000, gamma = 1689/2500")
    I7, I8 = Ibox(7), Ibox(8)
    chk(I7 == (Fr(492689, 1280000), Fr(497689, 1280000)) and I8 == (Fr(497689, 1280000), Fr(502689, 1280000)),
        "K1 I_7, I_8 as in PILOT_CONFIG/PROOF.txt")
    for j in (7, 8):
        lo, hi = Ibox(j)
        chk((hi + 1) ** 2 < 2, "K1 I_%d below sqrt2-1, so w increasing and f_lb = f(m_hi)" % j)


# ---------------------------------------------------------------- K2
def k2():
    for name, H in (("si12", H12), ("si20", H20)):
        R = xr_rects(H)
        chk(len(R) == 28, "K2 %s: %d XR rectangles" % (name, len(R)))
        worst_ratio, reach = Fr(0), Fr(0)
        for (tok, ax, rx, ry) in R:
            wx, wy = rx[1] - rx[0], ry[1] - ry[0]
            short, long_ = min(wx, wy), max(wx, wy)
            worst_ratio = max(worst_ratio, long_ / short)
            if not (short == S - D and long_ < 2 * short):
                chk(False, "K2 %s %s%s shape" % (name, tok, ax))
            # reach beyond the anchor of the token along the long side
            k = tok[1] if ax == 'v' else tok[0]
            g, h = k * S + D, (k + 1) * S
            lo, hi = (ry if ax == 'v' else rx)
            reach = max(reach, g - lo, hi - h)
        chk(worst_ratio < 2, "K2 %s: max aspect ratio %.5f < 2 (union of two squares covers the interior); max reach"
            " beyond anchor %.5f" % (name, float(worst_ratio), float(reach)))


# ---------------------------------------------------------------- K3
def load(fpath):
    w = json.load(open(fpath))
    Ts = []
    for i in range(2):
        m = Fr(w['m'][i])
        Ts.append(((Fr(w['T'][i][0]), Fr(w['T'][i][1])), m, w['signs'][i]))
    toks = {}
    if 'A' in w:
        for key, (x, y, mm) in w['A'].items():
            toks[(int(key[0]), int(key[1]))] = ((Fr(x), Fr(y)), Fr(mm))
    else:
        for key, (x, y) in w['cores'].items():
            toks[(int(key[0]), int(key[1]))] = ((Fr(x), Fr(y)), Fr(0))
    return Ts, toks


def tsquare(z, m, sign):
    return ccw(sq(z, fr(m, sign)))


def tok_square(z, m):
    # signed tilt parameter m (sign carried by m)
    return ccw(sq(z, fr(m, 1)))


M_EPS = Fr(1, 127)


def tok_inner(k, l):
    hp, _ = oct_poly(fr(M_EPS, -1), fr(M_EPS, 1))
    cx = (max(k * S + S / 2, HALF), min(k * S + D + S / 2, V - HALF))
    cy = (max(l * S + S / 2, HALF), min(l * S + D + S / 2, V - HALF))
    return ccw(hp_vertices(erode(hp, (cx, cy))))


def t_inner(z, m, sign, dm, e):
    """OCT inner body of a T square over tilt box [m-dm, m+dm] (same sign) and centre box z +- e."""
    hp, _ = oct_poly(fr(m - dm, sign), fr(m + dm, sign))
    return ccw(hp_vertices(erode(hp, ((-e, e), (-e, e)), shift=z)))


def k3():
    chk(len(FILES) == 9, "K3 nine actual-packing data files found")
    x = Fr(1, 128)
    chk(x / (1 - x * x / 2) < M_EPS, "K3 tan(1/128) < 1/127, so |m| <= 1/127 covers |tilt| <= 1/64 with margin")
    n_rect_in, n_inner_in, n_test = 0, 0, 0
    for fpath in FILES:
        name = os.path.basename(fpath)
        Ts, toks = load(fpath)
        H = {(k, l) for k in range(4) for l in range(4)} - set(toks)
        chk(len(toks) == 14 and H == H20, "K3 %s: 14 tokens, holes %s" % (name, sorted(H)))
        polys = [tsquare(z, m, sg) for (z, m, sg) in Ts] + [tok_square(z, m) for (z, m) in toks.values()]
        box = ccw(rect((Fr(0), V), (Fr(0), V)))
        ok_pack = all(contains(box, P) for P in polys) and all(
            disjoint_int(polys[i], polys[j]) for i in range(16) for j in range(i + 1, 16))
        ok_fix = all(k * S <= z[0] - S / 2 <= k * S + D and l * S <= z[1] - S / 2 <= l * S + D and abs(m) <= M_EPS
                     for (k, l), (z, m) in toks.items())
        chk(ok_pack and ok_fix, "K3a/b %s: actual admissible 16-square packing in [0,V]^2; tokens Fix, |m|<=1/127" % name)
        R = xr_rects(H20)
        for (tok, ax, rx, ry) in R:
            z, m = toks[tok]
            if contains(tok_square(z, m), rect(rx, ry)):
                n_rect_in += 1
            else:
                chk(False, "K3c %s: XR rectangle %s%s NOT inside its token square" % (name, tok, ax))
        for (k, l), (z, m) in toks.items():
            if contains(tok_square(z, m), tok_inner(k, l)):
                n_inner_in += 1
            else:
                chk(False, "K3d %s: token inner body %s not inside actual token" % (name, (k, l)))
        # K3e inner-obstacle extension test, each T free
        obst = [tok_inner(k, l) for (k, l) in toks] + [ccw(rect(rx, ry)) for (_, _, rx, ry) in R]
        for i in range(2):
            zo, mo, so = Ts[1 - i]
            inn_other = t_inner(zo, mo, so, Fr(1, 256), Fr(1, 200))
            other_ok = contains(polys[1 - i], inn_other)
            zi, mi, si = Ts[i]
            Ki, _ = oct_poly(fr(mi - Fr(1, 256), si), fr(mi + Fr(1, 256), si))
            Kpoly = ccw(hp_vertices(erode(Ki, ((Fr(0), Fr(0)), (Fr(0), Fr(0))), shift=zi)))
            free_ok = all(disjoint_int(polys[i], O) for O in obst + [inn_other]) and contains(box, polys[i])
            rel_ok = all(disjoint_int(Kpoly, O) for O in obst + [inn_other]) and contains(polys[i], Kpoly)
            if other_ok and free_ok and rel_ok:
                n_test += 1
            else:
                chk(False, "K3e %s T%d free: other-inner-in %s, free feasible %s, relaxation feasible %s" % (
                    name, i, other_ok, free_ok, rel_ok))
    chk(n_rect_in == 9 * 28, "K3c all %d XR rectangles lie inside their actual token squares (9 packings x 28)" % n_rect_in)
    chk(n_inner_in == 9 * 14, "K3d all %d Fix-eroded OCT token inner bodies lie inside the actual tokens" % n_inner_in)
    chk(n_test == 18, "K3e inner-obstacle extension test (tokens, XR, other-T inner body) keeps all %d actual free T"
        " poses and their OCT relaxations: NO wrong refutation" % n_test)


# ---------------------------------------------------------------- K4
def hstar(k):
    cmin = max(k * S + S / 2, HALF)
    cmax = min(k * S + D + S / 2, V - HALF)
    return (cmax - HALF, cmin + HALF), (cmin, cmax)


def k4():
    Ms = [Fr(388093, 1000000), Fr(502689, 1280000)]
    Zs = [(Fr(2143266, 1000000), Fr(3105171, 1000000)), (Fr(1408515, 1000000), Fr(2392746, 1000000))]
    boxes = [7, 8]
    polys = []
    for i in range(2):
        lo, hi = Ibox(boxes[i])
        f = fcell(Ms[i])
        x, y = Zs[i]
        rows = [x - f / 2 - S, EX - f / 2 - x, y - f / 2 - 2 * S, EY - f / 2 - y]
        P = tsquare(Zs[i], Ms[i], -1)
        polys.append(P)
        chk(lo <= Ms[i] <= hi and min(rows) >= 0 and contains(ccw(rect((Fr(0), V), (Fr(0), V))), P),
            "K4 witness T%d: m in I_%d, typing rows (own f) min slack %.5f, inside [0,V]^2" % (i, boxes[i], float(min(rows))))
    chk(disjoint_int(polys[0], polys[1]), "K4 T0,T1 interiors disjoint (gap %.5f)" % sep_gap(polys[0], polys[1]))
    toks = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H12]
    for i in range(2):
        gaps = [sep_gap(polys[i], ccw(rect(hstar(k)[0], hstar(l)[0]))) for (k, l) in toks]
        allok = all(disjoint_int(polys[i], ccw(rect(hstar(k)[0], hstar(l)[0]))) for (k, l) in toks)
        chk(allok, "K4 T%d disjoint from all 14 H* boxes (min gap %.5f)" % (i, min(gaps)))
        hits = [(t, ax) for (t, ax, rx, ry) in xr_rects(H12) if not disjoint_int(polys[i], ccw(rect(rx, ry)))]
        chk(len(hits) > 0, "K4 T%d overlaps XR rectangles %s (so not an XR/ATC witness)" % (i, hits))
    # H* extreme poses admissible: tilt 0 at (cmin or cmax) in both coords; core corner in Fix; inside [0,V]
    good = True
    for (k, l) in toks:
        (_, cxr), (_, cyr) = hstar(k), hstar(l)
        for cx in cxr:
            for cy in cyr:
                p, q = cx - S / 2, cy - S / 2
                good = good and k * S <= p <= k * S + D and l * S <= q <= l * S + D
                good = good and HALF <= cx <= V - HALF and HALF <= cy <= V - HALF
    chk(good, "K4 the 4 extreme tilt-0 poses per token defining H* are Fix-admissible and inside [0,V]^2")


# ---------------------------------------------------------------- K5
def k5():
    w = {k: hstar(k)[0][1] - hstar(k)[0][0] for k in range(4)}
    chk(w[1] == w[2] == Fr(1307, 5000) and w[0] == w[3] == Fr(10771, 40000), "K5 H* widths 1307/5000, 10771/40000")
    ex = []
    for k in range(4):
        (a, b), _ = hstar(k)
        ex += [k * S + D - a, b - (k + 1) * S]
    chk(max(ex) == Fr(63, 4000) and sorted(set(ex)) == [Fr(63, 8000), Fr(63, 4000)],
        "K5 H* excess beyond anchors: 63/8000 interior, 63/4000 at a wall")
    for j in (7, 8):
        lo, hi = Ibox(j)
        f = fcell(hi)
        Wx, Wy = EX - f - S, EY - f - 2 * S
        allp = True
        for m in (lo, hi):
            c, a = fr(m, -1)
            allp = allp and Wx * abs(c) + Wy * abs(a) > 1 and Wx * abs(a) + Wy * abs(c) > 1
        chk(allp, "K5 IB3 I_%d: Z widths %.5f x %.5f; projections on both T normals > 1 at both endpoints -> erosion"
            " of T over Z(I) is EMPTY" % (j, float(Wx), float(Wy)))
        c0, a0 = fr(lo)
        c1, a1 = fr(hi)
        sinD = a1 * c0 - c1 * a0
        mu = (hi - lo) / (1 + lo * hi)
        l2 = (1 + mu * mu) / (1 + mu) ** 2
        kap = (1 + c0 * c1 + a0 * a1) / 2
        chk(sinD == 2 * mu / (1 + mu * mu) and l2 * (1 + sinD) == 1,
            "K5 I_%d: best centred inner square side^2 = (1+mu^2)/(1+mu)^2 = 1/(1+sin Delta) exactly; loss %.4e;"
            " OCT loss 1-kappa %.4e" % (j, 1 - float(l2) ** 0.5, float(1 - kap)))
    dg = D + GAM
    chk(dg == 2 * V - 4 * S - 4 and dg * dg == Fr(49999041, 25000000) and dg * dg < 2, "K5 IB5 (d+gamma)^2 < 2")


# ---------------------------------------------------------------- K6
def te_empty(K, obstacles, W):
    """Lemma TE decision (own implementation). K, obstacles, W: ccw convex polygons (full-dimensional).
    C-space polygon of O vs z+K is O + (-K); its facets are the edge normals of O and K with h = h_O(n) + h_K(-n)."""
    def facets_of(P):
        out = []
        for i in range(len(P)):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
            out.append((y2 - y1, x1 - x2))
        return out

    def supp(P, n):
        return max(n[0] * x + n[1] * y for (x, y) in P)
    Wf = [(n, supp(W, n)) for n in facets_of(W)]
    Kn = facets_of(K)
    xs, ys = [p[0] for p in W], [p[1] for p in W]
    Pfs = []
    for O in obstacles:
        ns = facets_of(O) + Kn
        fac = [(n, supp(O, n) + supp(K, (-n[0], -n[1]))) for n in ns]
        # exact bounding box of O + (-K)
        bx0 = min(p[0] for p in O) - max(p[0] for p in K)
        bx1 = max(p[0] for p in O) - min(p[0] for p in K)
        by0 = min(p[1] for p in O) - max(p[1] for p in K)
        by1 = max(p[1] for p in O) - min(p[1] for p in K)
        if bx1 <= min(xs) or bx0 >= max(xs) or by1 <= min(ys) or by0 >= max(ys):
            continue  # int(P) misses W: constraint vacuous on W
        Pfs.append(fac)
    lines = list(Wf) + [f for fac in Pfs for f in fac]

    def feasible(z):
        if any(n[0] * z[0] + n[1] * z[1] > h for (n, h) in Wf):
            return False
        for fac in Pfs:
            if all(n[0] * z[0] + n[1] * z[1] < h for (n, h) in fac):
                return False
        return True
    for i in range(len(lines)):
        (a, h1) = lines[i]
        for j in range(i + 1, len(lines)):
            (b, h2) = lines[j]
            det = a[0] * b[1] - a[1] * b[0]
            if det == 0:
                continue
            z = ((h1 * b[1] - a[1] * h2) / det, (a[0] * h2 - h1 * b[0]) / det)
            if feasible(z):
                return z
    return None


def k6():
    R = [ccw(rect(rx, ry)) for (_, _, rx, ry) in xr_rects(H12)]
    for m in Ibox(8):
        K = tsquare((Fr(0), Fr(0)), m, -1)
        f = fcell(m)
        zx, zy = (S + f / 2, EX - f / 2), (2 * S + f / 2, EY - f / 2)
        z = te_empty(K, R, ccw(rect((Fr(21, 10), zx[1]), zy)))
        chk(z is None, "K6 TE1 m=%s: window x>=21/10 of the typing box has NO XR-feasible centre (point statement)" % m)
        z = te_empty(K, R, ccw(rect(zx, zy)))
        chk(z is not None, "K6 TE2 m=%s: full typing box has an XR-feasible centre %s" % (
            m, None if z is None else (round(float(z[0]), 6), round(float(z[1]), 6))))


def k7():
    """Mutations (non-vacuity) and scope probes."""
    # M1: XR rectangles lengthened by 1/20 at both ends must fail containment in some actual token
    bad = 0
    for fpath in FILES:
        Ts, toks = load(fpath)
        for (tok, ax, rx, ry) in xr_rects(H20):
            if ax == 'v':
                ry = (ry[0] - Fr(1, 20), ry[1] + Fr(1, 20))
            else:
                rx = (rx[0] - Fr(1, 20), rx[1] + Fr(1, 20))
            z, m = toks[tok]
            if not contains(tok_square(z, m), rect(rx, ry)):
                bad += 1
    chk(bad > 0, "K7 M1 mutation: rectangles lengthened by 1/20 at both ends escape actual tokens in %d cases (check has teeth)" % bad)
    # M2: TE4-type mutation: without token (2,2)'s rectangles the window x>=21/10 opens at the I_8 upper tilt
    m = Ibox(8)[1]
    R = [ccw(rect(rx, ry)) for (t, _, rx, ry) in xr_rects(H12) if t != (2, 2)]
    K = tsquare((Fr(0), Fr(0)), m, -1)
    f = fcell(m)
    z = te_empty(K, R, ccw(rect((Fr(21, 10), EX - f / 2), (2 * S + f / 2, EY - f / 2))))
    chk(z is not None, "K7 M2 mutation: removing token (2,2) rectangles opens the window at %s" % (
        str(None if z is None else (round(float(z[0]), 6), round(float(z[1]), 6)))))
    # M3: a deliberately UNSOUND 'inner body' (the H* box of each token) must cut some actual T or escape a token
    esc = 0
    for fpath in FILES:
        Ts, toks = load(fpath)
        for (k, l), (z, mm) in toks.items():
            if not contains(tok_square(z, mm), rect(hstar(k)[0], hstar(l)[0])):
                esc += 1
    print("INFO K7 M3: H* boxes (outer bounds, not sound inner bodies) escape actual tokens in %d of 126 cases"
          " (no mutation power on these nine packings; informational)" % esc)
    # S1 scope: witness vs H*(L) when token poses are confined to [0,L]^2 for L in the open-bound range
    Ms = [Fr(388093, 1000000), Fr(502689, 1280000)]
    Zs = [(Fr(2143266, 1000000), Fr(3105171, 1000000)), (Fr(1408515, 1000000), Fr(2392746, 1000000))]
    for L in (Fr(4675, 1000), V, Fr(461300, 99853)):
        def hs(k):
            cmin = max(k * S + S / 2, HALF)
            cmax = min(k * S + D + S / 2, L - HALF)
            return (cmax - HALF, cmin + HALF)
        good = True
        for i in range(2):
            P = tsquare(Zs[i], Ms[i], -1)
            good = good and contains(ccw(rect((Fr(0), L), (Fr(0), L))), P)
            for k in range(4):
                for l in range(4):
                    if (k, l) not in H12:
                        good = good and disjoint_int(P, ccw(rect(hs(k), hs(l))))
        if L >= Fr(4675, 1000):
            chk(good, "K7 S1 witness stays inside [0,L]^2 and H*(L)-disjoint at L = %.6f (H*(L) grows as L falls,"
                " so the corollary holds for every L in [4675/1000, V], which contains U)" % float(L))
        else:
            print("INFO K7 S1 at L = %.6f (lower bound) a per-L test with tokens confined to [0,L]^2: witness"
                  " %s (irrelevant for excluding L <= V or L < U, which must cover L = 4.675)" % (
                      float(L), "survives" if good else "is cut (T0 meets H*(L) of token (1,3))"))


if __name__ == "__main__":
    sec = sys.argv[1:] or ["k1", "k2", "k3", "k4", "k5", "k6", "k7"]
    for s_ in sec:
        globals()[s_]()
    print("CDC CHECK PASS" if OK else "CDC CHECK FAIL")
